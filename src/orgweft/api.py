"""Optional FastAPI app factory. Header-based scope is for local demos only."""

from __future__ import annotations

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from orgweft import __version__
from orgweft.context import ContextCompiler
from orgweft.ingest import IngestionPipeline
from orgweft.models import AccessContext
from orgweft.storage import SQLiteStore


class IngestRequest(BaseModel):
    source_uri: str
    text: str = Field(min_length=1)
    source_type: str = "text"
    title: str | None = None
    access_labels: set[str] = Field(default_factory=lambda: {"public"})


class ContextRequest(BaseModel):
    query: str = Field(min_length=1)
    token_budget: int = Field(default=1500, ge=1, le=20000)


def create_app(db_path: str = ".orgweft/orgweft.sqlite3") -> FastAPI:
    app = FastAPI(title="OrgWeft API", version=__version__, description="Alpha development API")
    store = SQLiteStore(db_path)
    app.state.orgweft_store = store

    def access_context(tenant: str, labels: str) -> AccessContext:
        allowed = {label.strip() for label in labels.split(",") if label.strip()}
        return AccessContext(tenant_id=tenant, allowed_labels=allowed or {"public"})

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "orgweft", "version": __version__}

    @app.post("/events")
    def ingest(request: IngestRequest, x_tenant_id: str = Header(default="default")):
        try:
            result = IngestionPipeline(store).ingest_text(
                request.text, source_uri=request.source_uri, source_type=request.source_type,
                title=request.title, tenant_id=x_tenant_id,
                access_labels=request.access_labels,
            )
            return {"source_id": result.source.source_id, "event_id": result.event.event_id,
                    "inserted": result.inserted}
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/context")
    def context(request: ContextRequest,
                x_tenant_id: str = Header(default="default"),
                x_access_labels: str = Header(default="public")):
        access = access_context(x_tenant_id, x_access_labels)
        bundle = ContextCompiler(store).compile(request.query, access=access,
                                                 token_budget=request.token_budget)
        return bundle.model_dump(mode="json")

    @app.get("/stats")
    def stats(x_tenant_id: str = Header(default="default")):
        return store.stats(tenant_id=x_tenant_id)

    return app


def main() -> None:
    import argparse
    import os
    import uvicorn

    parser = argparse.ArgumentParser(description="Run the OrgWeft local development API")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--db", default=os.getenv("ORGWEFT_DB_PATH", ".orgweft/orgweft.sqlite3"))
    args = parser.parse_args()
    uvicorn.run(create_app(args.db), host=args.host, port=args.port)
