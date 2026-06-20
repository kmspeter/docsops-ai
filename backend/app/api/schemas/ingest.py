from pydantic import BaseModel, Field


class IngestRunRequest(BaseModel):
    source_type: str | None = Field(
        default=None,
        description="Optional source type filter: docs, troubleshooting, migration, changelog",
    )
    limit_per_source: int = Field(
        default=5,
        ge=1,
        le=50,
        description="Maximum number of URLs to ingest per source",
    )


class IngestSourceSummary(BaseModel):
    source_type: str
    discovered: int
    collected: int
    failed: int


class IngestRunResponse(BaseModel):
    job_log_id: str
    status: str
    message: str
    sources: list[IngestSourceSummary]
    created_documents: int
    updated_documents: int
    created_versions: int
    skipped_unchanged: int
    skipped_low_quality: int
    failed_urls: int
    errors: list[str]