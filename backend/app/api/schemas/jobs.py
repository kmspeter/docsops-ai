from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel


class JobListItem(BaseModel):
    job_log_id: str
    job_type: str
    status: str
    started_at: datetime
    finished_at: datetime | None
    message: str | None
    metadata_json: dict[str, Any] | None


class JobListResponse(BaseModel):
    items: list[JobListItem]
    total: int
    limit: int
    offset: int
    status: str | None
    job_type: str | None