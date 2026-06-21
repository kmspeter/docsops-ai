from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.schemas.jobs import JobListItem, JobListResponse
from app.db.models.job_log import JobLog
from app.db.session import get_db


router = APIRouter(
    prefix="/jobs",
    tags=["jobs"],
)


@router.get("", response_model=JobListResponse)
def list_jobs(
    status: str | None = Query(default=None),
    job_type: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> JobListResponse:
    query = db.query(JobLog)

    if status:
        query = query.filter(JobLog.status == status)

    if job_type:
        query = query.filter(JobLog.job_type == job_type)

    total = query.count()

    jobs = (
        query.order_by(JobLog.started_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    items = [
        JobListItem(
            job_log_id=job.id,
            job_type=job.job_type,
            status=job.status,
            started_at=job.started_at,
            finished_at=job.finished_at,
            message=job.message,
            metadata_json=job.metadata_json,
        )
        for job in jobs
    ]

    return JobListResponse(
        items=items,
        total=total,
        limit=limit,
        offset=offset,
        status=status,
        job_type=job_type,
    )