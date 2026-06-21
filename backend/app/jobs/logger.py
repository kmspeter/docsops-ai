from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from app.db.models.job_log import JobLog, JobStatus


class JobLogger:
    def __init__(self, db: Session) -> None:
        self.db = db

    def start(self, job_type: str, metadata: dict[str, Any] | None = None) -> JobLog:
        job_log = JobLog(
            job_type=job_type,
            status=JobStatus.RUNNING.value,
            started_at=datetime.utcnow(),
            message="Job started.",
            metadata_json=metadata or {},
        )

        self.db.add(job_log)
        self.db.commit()
        self.db.refresh(job_log)

        return job_log

    def finish(
        self,
        job_log: JobLog,
        status: str,
        message: str,
        metadata: dict[str, Any] | None = None,
    ) -> JobLog:
        job_log.status = status
        job_log.finished_at = datetime.utcnow()
        job_log.message = message
        job_log.metadata_json = metadata or {}

        self.db.add(job_log)
        self.db.commit()
        self.db.refresh(job_log)

        return job_log

    def fail(
        self,
        job_log: JobLog,
        message: str,
        metadata: dict[str, Any] | None = None,
    ) -> JobLog:
        return self.finish(
            job_log=job_log,
            status=JobStatus.FAILED.value,
            message=message,
            metadata=metadata,
        )