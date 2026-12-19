from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request, status

from .config import Settings, sha256_text
from .ingest import chunk_id, chunk_text
from .ledger import Ledger
from .retrieval import Agent


def verify_api_key(request: Request, expected: str | None = None) -> None:
    api_key = expected or os.getenv("ICOGNE_API_KEY", "icogne-dev-key")
    auth = request.headers.get("authorization")
    if not auth or not auth.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key inválida ou ausente. Use o header: Authorization: Bearer <ICOGNE_API_KEY>",
        )
    token = auth.split(" ", 1)[1]
    if token != api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key inválida.",
        )


def create_app(ledger_path: str | Path | None = None) -> Any:
    settings = Settings.from_env()
    path = ledger_path if ledger_path is not None else settings.ledger_path
    ledger = Ledger(path, database_url=settings.database_url)
    agent = Agent(ledger, settings.config_hash)
    app = FastAPI(title="icogne", version=settings.app_version)

    @app.get("/v1/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "mode": "deterministic-local"}

    @app.post("/v1/ingest")
    async def ingest(request: Request) -> dict[str, str]:
        verify_api_key(request, settings.api_key)
        body = await request.json()
        doc_id = body["doc_id"]
        text = body["text"]
        source = body.get("source", "api")
        roles = body.get("roles", [])
        version_seed = sha256_text(text)
        pieces = chunk_text(text, settings.chunk_size, settings.chunk_overlap)
        version = ledger.ingest(
            doc_id,
            source,
            text,
            [
                {"chunk_id": chunk_id(doc_id, version_seed, s, t), "start": s, "end": e, "text": t}
                for s, e, t, _ in pieces
            ],
            roles=roles,
        )
        return {"doc_version": version}

    @app.post("/v1/query")
    async def query(request: Request) -> dict[str, Any]:
        verify_api_key(request, settings.api_key)
        body = await request.json()
        question = body["question"]
        roles = body.get("roles", [])
        as_of = body.get("as_of")
        k = body.get("k", 5)
        result = agent.query(question, roles=roles, as_of=as_of, k=k)
        rid, digest = ledger.add_receipt(result["receipt"])
        result["receipt_id"], result["receipt_hash"] = rid, digest
        return result

    @app.get("/v1/receipts/{receipt_id}")
    def receipt(request: Request, receipt_id: str) -> dict[str, Any]:
        verify_api_key(request, settings.api_key)
        item = ledger.get_receipt(receipt_id)
        if item is None:
            raise HTTPException(404, "receipt not found")
        return item

    return app
