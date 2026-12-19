from __future__ import annotations

from pathlib import Path
from typing import Any

from .config import Settings
from .ingest import chunk_id, chunk_text
from .ledger import Ledger
from .retrieval import Agent


def create_app(ledger_path: str | Path = "data/ledger.db") -> Any:
    from fastapi import FastAPI, HTTPException
    from pydantic import BaseModel
    ledger = Ledger(ledger_path); settings = Settings(ledger_path=Path(ledger_path)); agent = Agent(ledger, settings.config_hash)
    app = FastAPI(title="icogne", version=settings.app_version)
    class Query(BaseModel): question: str; roles: list[str] = []; as_of: float | None = None; k: int = 5
    class Ingest(BaseModel): doc_id: str; text: str; source: str = "api"; roles: list[str] = []
    @app.get("/v1/health")
    def health() -> dict[str, str]: return {"status": "ok", "mode": "deterministic-local"}
    @app.post("/v1/ingest")
    def ingest(req: Ingest) -> dict[str, str]:
        version = ""; pieces = chunk_text(req.text, settings.chunk_size, settings.chunk_overlap)
        version = ledger.ingest(req.doc_id, req.source, req.text, [{"chunk_id": chunk_id(req.doc_id, "pending", s, t), "start": s, "end": e, "text": t} for s,e,t,_ in pieces], roles=req.roles)
        return {"doc_version": version}
    @app.post("/v1/query")
    def query(req: Query) -> dict[str, Any]:
        result = agent.query(req.question, roles=req.roles, as_of=req.as_of, k=req.k); rid, digest = ledger.add_receipt(result["receipt"]); result["receipt_id"], result["receipt_hash"] = rid, digest; return result
    @app.get("/v1/receipts/{receipt_id}")
    def receipt(receipt_id: str) -> dict[str, Any]:
        item = ledger.get_receipt(receipt_id)
        if item is None: raise HTTPException(404, "receipt not found")
        return item
    return app
