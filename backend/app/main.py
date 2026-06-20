from fastapi import FastAPI
from sqlalchemy import text

from app.api.routes.ingest import router as ingest_router
from app.db.session import SessionLocal


app = FastAPI(
    title="DocsOps AI",
    description="Agentic Support Workflow Backend for public product documentation.",
    version="0.1.0",
)

app.include_router(ingest_router)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "docsops-ai",
        "version": "0.1.0",
    }


@app.get("/health/db")
def db_health_check() -> dict[str, str]:
    with SessionLocal() as db:
        db.execute(text("SELECT 1"))

    return {
        "status": "ok",
        "database": "connected",
    }