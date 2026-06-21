from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.schemas.ingest import IngestRunRequest, IngestRunResponse
from app.db.session import get_db
from app.ingestion.service import IngestionService


router = APIRouter(
    prefix="/ingest",
    tags=["ingest"],
)


@router.post("/run", response_model=IngestRunResponse)
def run_ingest(
    request: IngestRunRequest,
    db: Session = Depends(get_db),
) -> IngestRunResponse:
    service = IngestionService(db)
    result = service.run(request)
    return IngestRunResponse(**result)