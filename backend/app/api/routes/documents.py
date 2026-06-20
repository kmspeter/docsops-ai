from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.schemas.documents import (
    DocumentDetailResponse,
    DocumentListItem,
    DocumentListResponse,
    LatestVersionResponse,
)
from app.db.models.document import Document
from app.db.models.document_version import DocumentVersion
from app.db.session import get_db


router = APIRouter(
    prefix="/documents",
    tags=["documents"],
)


def is_canonical_url(url: str) -> bool:
    return not url.endswith("/")


@router.get("", response_model=DocumentListResponse)
def list_documents(
    category: str | None = Query(default=None),
    source_type: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> DocumentListResponse:
    if category and source_type and category != source_type:
        raise HTTPException(
            status_code=400,
            detail="category and source_type must match when both are provided.",
        )

    filter_value = category or source_type

    query = db.query(Document)

    if filter_value:
        query = query.filter(Document.category == filter_value)

    total = query.count()
    non_canonical_count = query.filter(Document.url.like("%/")).count()

    documents = (
        query.order_by(Document.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    items = [
        DocumentListItem(
            document_id=document.id,
            source_type=document.category,
            title=document.title,
            url=document.url,
            url_is_canonical=is_canonical_url(document.url),
            latest_version_id=document.latest_version_id,
            last_seen_at=document.last_seen_at,
        )
        for document in documents
    ]

    return DocumentListResponse(
        items=items,
        total=total,
        limit=limit,
        offset=offset,
        category=filter_value,
        non_canonical_count=non_canonical_count,
    )


@router.get("/{document_id}", response_model=DocumentDetailResponse)
def get_document(
    document_id: str,
    db: Session = Depends(get_db),
) -> DocumentDetailResponse:
    document = db.query(Document).filter(Document.id == document_id).first()

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    latest_version = load_latest_version(db=db, document=document)

    latest_version_response = None

    if latest_version is not None:
        normalized_text = latest_version.normalized_text or ""

        latest_version_response = LatestVersionResponse(
            version_id=latest_version.id,
            content_hash=latest_version.content_hash,
            char_count=len(normalized_text),
            collected_at=latest_version.collected_at,
            normalized_text_preview=normalized_text[:2000],
        )

    return DocumentDetailResponse(
        document_id=document.id,
        source_type=document.category,
        title=document.title,
        url=document.url,
        url_is_canonical=is_canonical_url(document.url),
        latest_version_id=document.latest_version_id,
        last_seen_at=document.last_seen_at,
        created_at=document.created_at,
        updated_at=document.updated_at,
        latest_version=latest_version_response,
    )


def load_latest_version(
    db: Session,
    document: Document,
) -> DocumentVersion | None:
    if document.latest_version_id:
        latest_version = (
            db.query(DocumentVersion)
            .filter(DocumentVersion.id == document.latest_version_id)
            .first()
        )

        if latest_version is not None:
            return latest_version

    return (
        db.query(DocumentVersion)
        .filter(DocumentVersion.document_id == document.id)
        .order_by(DocumentVersion.collected_at.desc())
        .first()
    )