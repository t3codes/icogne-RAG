from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from icogne.config import Settings
from icogne.ingest import chunk_id, chunk_text
from icogne.ledger import Ledger
from icogne.retrieval import Agent

ledger = Ledger(Path("data/ledger.db"))
settings = Settings(ledger_path=Path("data/ledger.db"))
agent = Agent(ledger, settings.config_hash)

app = FastAPI(title="icogne", version=settings.app_version)

API_KEY = os.getenv("ICOGNE_API_KEY", "icogne-dev-key")
security = HTTPBearer(auto_error=False)


def verify_api_key(credentials: HTTPAuthorizationCredentials | None) -> None:
    if credentials is None or credentials.credentials != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key inválida ou ausente. Use o header: Authorization: Bearer <ICOGNE_API_KEY>",
        )


@app.get("/v1/health")
def health() -> dict[str, str]:
    return {"status": "ok", "mode": "deterministic-local"}


@app.post("/v1/ingest")
async def ingest(request: Request) -> dict[str, str]:
    auth = request.headers.get("authorization")
    credentials = None
    if auth and auth.startswith("Bearer "):
        credentials = type("Credentials", (), {"credentials": auth.split(" ", 1)[1]})()
    verify_api_key(credentials)

    body = await request.json()
    doc_id = body["doc_id"]
    text = body["text"]
    source = body.get("source", "api")
    roles = body.get("roles", [])
    pieces = chunk_text(text, settings.chunk_size, settings.chunk_overlap)
    version = ledger.ingest(
        doc_id,
        source,
        text,
        [
            {"chunk_id": chunk_id(doc_id, "pending", s, t), "start": s, "end": e, "text": t}
            for s, e, t, _ in pieces
        ],
        roles=roles,
    )
    return {"doc_version": version}


@app.post("/v1/query")
async def query(request: Request) -> dict[str, Any]:
    auth = request.headers.get("authorization")
    credentials = None
    if auth and auth.startswith("Bearer "):
        credentials = type("Credentials", (), {"credentials": auth.split(" ", 1)[1]})()
    verify_api_key(credentials)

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
def receipt(receipt_id: str) -> dict[str, Any]:
    item = ledger.get_receipt(receipt_id)
    if item is None:
        raise HTTPException(404, "receipt not found")
    return item
