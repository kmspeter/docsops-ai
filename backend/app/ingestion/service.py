from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from app.api.schemas.ingest import IngestRunRequest
from app.db.models.document import Document
from app.db.models.document_version import DocumentVersion
from app.db.models.job_log import JobStatus
from app.db.models.source import Source
from app.ingestion.collector import URLCollector
from app.ingestion.fetcher import HTMLFetcher
from app.ingestion.parser import DocumentParser, ParsedDocument
from app.jobs.logger import JobLogger


class IngestionService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.url_collector = URLCollector()
        self.fetcher = HTMLFetcher()
        self.parser = DocumentParser()
        self.job_logger = JobLogger(db)

    def run(self, request: IngestRunRequest) -> dict[str, Any]:
        job_log = self.job_logger.start(
            job_type="ingest",
            metadata={
                "source_type": request.source_type,
                "limit_per_source": request.limit_per_source,
            },
        )

        stats: dict[str, Any] = {
            "sources": [],
            "created_documents": 0,
            "updated_documents": 0,
            "created_versions": 0,
            "skipped_unchanged": 0,
            "skipped_low_quality": 0,
            "failed_urls": 0,
            "errors": [],
        }

        try:
            sources = self.load_sources(request.source_type)

            if not sources:
                job_log = self.job_logger.finish(
                    job_log=job_log,
                    status=JobStatus.FAILED.value,
                    message="No sources found.",
                    metadata=stats,
                )
                return self.build_response(job_log.id, job_log.status, job_log.message, stats)

            for source in sources:
                source_summary = self.process_source(
                    source=source,
                    limit_per_source=request.limit_per_source,
                    stats=stats,
                )
                stats["sources"].append(source_summary)

            status = self.determine_status(stats)
            message = self.build_message(stats)

            job_log = self.job_logger.finish(
                job_log=job_log,
                status=status,
                message=message,
                metadata=stats,
            )

            return self.build_response(job_log.id, job_log.status, job_log.message, stats)

        except Exception as exc:
            self.db.rollback()

            stats["errors"].append(f"{type(exc).__name__}: {exc}")

            job_log = self.job_logger.fail(
                job_log=job_log,
                message=f"Ingest job failed: {type(exc).__name__}: {exc}",
                metadata=stats,
            )

            return self.build_response(job_log.id, job_log.status, job_log.message, stats)

    def load_sources(self, source_type: str | None) -> list[Source]:
        query = self.db.query(Source).order_by(Source.type.asc())

        if source_type:
            query = query.filter(Source.type == source_type)

        return query.all()

    def process_source(
        self,
        source: Source,
        limit_per_source: int,
        stats: dict[str, Any],
    ) -> dict[str, Any]:
        discovery_result = self.url_collector.discover(
            source_type=source.type,
            base_url=source.base_url,
        )

        urls = discovery_result.urls[:limit_per_source]

        source_summary = {
            "source_type": source.type,
            "discovered": len(discovery_result.urls),
            "collected": 0,
            "failed": 0,
        }

        for url in urls:
            try:
                collected = self.process_url(
                    source=source,
                    url=url,
                    stats=stats,
                )

                if collected:
                    source_summary["collected"] += 1
                else:
                    source_summary["failed"] += 1

            except Exception as exc:
                source_summary["failed"] += 1
                stats["failed_urls"] += 1
                stats["errors"].append(f"{url} - {type(exc).__name__}: {exc}")

        return source_summary

    def process_url(
        self,
        source: Source,
        url: str,
        stats: dict[str, Any],
    ) -> bool:
        fetch_result = self.fetcher.fetch(url)

        if not fetch_result.is_success or fetch_result.html is None:
            stats["failed_urls"] += 1
            stats["errors"].append(
                f"{url} - fetch_failed status={fetch_result.status_code} error={fetch_result.error}"
            )
            return False

        canonical_url = self.url_collector.normalize_url(fetch_result.final_url or url) or url

        parsed = self.parser.parse(
            url=canonical_url,
            html=fetch_result.html,
        )

        if parsed.is_low_quality:
            stats["skipped_low_quality"] += 1
            stats["errors"].append(
                f"{canonical_url} - low_quality char_count={parsed.char_count}"
            )
            return False

        document, created = self.upsert_document(
            source=source,
            parsed=parsed,
        )

        if created:
            stats["created_documents"] += 1
        else:
            stats["updated_documents"] += 1

        version_created = self.upsert_document_version(
            document=document,
            parsed=parsed,
        )

        if version_created:
            stats["created_versions"] += 1
        else:
            stats["skipped_unchanged"] += 1

        self.db.commit()

        return True

    def upsert_document(
        self,
        source: Source,
        parsed: ParsedDocument,
    ) -> tuple[Document, bool]:
        now = datetime.utcnow()

        document = (
            self.db.query(Document)
            .filter(Document.url == parsed.url)
            .first()
        )

        if document is None:
            document = Document(
                source_id=source.id,
                title=parsed.title,
                url=parsed.url,
                category=source.type,
                last_seen_at=now,
            )
            self.db.add(document)
            self.db.flush()
            return document, True

        document.source_id = source.id
        document.title = parsed.title
        document.category = source.type
        document.last_seen_at = now
        document.updated_at = now

        self.db.add(document)
        self.db.flush()

        return document, False

    def upsert_document_version(
        self,
        document: Document,
        parsed: ParsedDocument,
    ) -> bool:
        existing_version = (
            self.db.query(DocumentVersion)
            .filter(DocumentVersion.document_id == document.id)
            .filter(DocumentVersion.content_hash == parsed.content_hash)
            .first()
        )

        if existing_version is not None:
            document.latest_version_id = existing_version.id
            self.db.add(document)
            self.db.flush()
            return False

        version = DocumentVersion(
            document_id=document.id,
            content_hash=parsed.content_hash,
            raw_text=parsed.raw_text,
            normalized_text=parsed.normalized_text,
            version_label=None,
            published_at=None,
            collected_at=datetime.utcnow(),
        )

        self.db.add(version)
        self.db.flush()

        document.latest_version_id = version.id
        self.db.add(document)
        self.db.flush()

        return True

    def determine_status(self, stats: dict[str, Any]) -> str:
        collected_count = sum(source["collected"] for source in stats["sources"])
        failed_count = stats["failed_urls"] + stats["skipped_low_quality"]

        if collected_count == 0:
            return JobStatus.FAILED.value

        if failed_count > 0 or stats["errors"]:
            return JobStatus.PARTIAL_SUCCESS.value

        return JobStatus.SUCCESS.value

    def build_message(self, stats: dict[str, Any]) -> str:
        collected_count = sum(source["collected"] for source in stats["sources"])
        discovered_count = sum(source["discovered"] for source in stats["sources"])

        return (
            f"Discovered {discovered_count} URLs. "
            f"Collected {collected_count} documents. "
            f"Created {stats['created_documents']} documents. "
            f"Created {stats['created_versions']} versions. "
            f"Skipped unchanged {stats['skipped_unchanged']}. "
            f"Failed {stats['failed_urls']} URLs."
        )

    def build_response(
        self,
        job_log_id: str,
        status: str,
        message: str,
        stats: dict[str, Any],
    ) -> dict[str, Any]:
        return {
            "job_log_id": job_log_id,
            "status": status,
            "message": message,
            "sources": stats["sources"],
            "created_documents": stats["created_documents"],
            "updated_documents": stats["updated_documents"],
            "created_versions": stats["created_versions"],
            "skipped_unchanged": stats["skipped_unchanged"],
            "skipped_low_quality": stats["skipped_low_quality"],
            "failed_urls": stats["failed_urls"],
            "errors": stats["errors"],
        }