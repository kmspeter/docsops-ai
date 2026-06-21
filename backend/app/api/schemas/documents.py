from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class DocumentListItem(BaseModel):
    document_id: str
    source_type: str | None
    title: str | None
    url: str
    url_is_canonical: bool
    latest_version_id: str | None
    last_seen_at: datetime | None


class DocumentListResponse(BaseModel):
    items: list[DocumentListItem]
    total: int
    limit: int
    offset: int
    category: str | None
    non_canonical_count: int


class LatestVersionResponse(BaseModel):
    version_id: str
    content_hash: str
    char_count: int
    collected_at: datetime
    normalized_text_preview: str


class DocumentDetailResponse(BaseModel):
    document_id: str
    source_type: str | None
    title: str | None
    url: str
    url_is_canonical: bool
    latest_version_id: str | None
    last_seen_at: datetime | None
    created_at: datetime
    updated_at: datetime
    latest_version: LatestVersionResponse | None