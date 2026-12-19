from __future__ import annotations

import json
import sqlite3
import time
import uuid
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from .config import canonical_json, sha256_text

SCHEMA = '''
CREATE TABLE IF NOT EXISTS documents (doc_id TEXT PRIMARY KEY, source TEXT NOT NULL, title TEXT, created_at REAL NOT NULL);
CREATE TABLE IF NOT EXISTS versions (doc_version TEXT PRIMARY KEY, doc_id TEXT NOT NULL, content_hash TEXT NOT NULL, valid_from REAL NOT NULL, valid_to REAL, supersedes TEXT, tombstone INTEGER NOT NULL DEFAULT 0, quarantine INTEGER NOT NULL DEFAULT 0, metadata TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS chunks (chunk_id TEXT PRIMARY KEY, doc_version TEXT NOT NULL, doc_id TEXT NOT NULL, start_offset INTEGER NOT NULL, end_offset INTEGER NOT NULL, text TEXT NOT NULL, parent_id TEXT, section TEXT, access_roles TEXT NOT NULL, quarantined INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS receipts (receipt_id TEXT PRIMARY KEY, created_at REAL NOT NULL, payload TEXT NOT NULL, receipt_hash TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS conflicts (conflict_id TEXT PRIMARY KEY, left_chunk TEXT NOT NULL, right_chunk TEXT NOT NULL, kind TEXT NOT NULL, confidence REAL NOT NULL, status TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS cache_entries (entry_id TEXT PRIMARY KEY, cache_key TEXT UNIQUE NOT NULL, question TEXT NOT NULL, answer TEXT NOT NULL, chunk_ids TEXT NOT NULL, roles_hash TEXT NOT NULL, config_hash TEXT NOT NULL, created_at REAL NOT NULL, valid INTEGER NOT NULL DEFAULT 1);
CREATE INDEX IF NOT EXISTS idx_versions_doc ON versions(doc_id, valid_to);
CREATE INDEX IF NOT EXISTS idx_chunks_version ON chunks(doc_version);
'''

class Ledger:
    def __init__(self, path: Path | str = "data/ledger.db") -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript(SCHEMA)
        self.db.commit()

    def close(self) -> None:
        self.db.close()

    def ingest(self, doc_id: str, source: str, text: str, chunks: Iterable[dict[str, Any]], *, title: str = "", roles: list[str] | None = None, quarantined: bool = False) -> str:
        roles_json = canonical_json(sorted(roles or []))
        content_hash = sha256_text(text)
        existing = self.db.execute("SELECT doc_version FROM versions WHERE doc_id=? AND content_hash=?", (doc_id, content_hash)).fetchone()
        if existing:
            return str(existing[0])
        now = time.time()
        previous = self.db.execute("SELECT doc_version FROM versions WHERE doc_id=? AND valid_to IS NULL ORDER BY valid_from DESC LIMIT 1", (doc_id,)).fetchone()
        version = sha256_text(f"{doc_id}:{content_hash}")
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO documents VALUES (?,?,?,?)", (doc_id, source, title, now))
            if previous:
                self.db.execute("UPDATE versions SET valid_to=? WHERE doc_version=?", (now, previous[0]))
            self.db.execute("INSERT INTO versions VALUES (?,?,?,?,?,?,?,?,?)", (version, doc_id, content_hash, now, None, previous[0] if previous else None, 0, int(quarantined), "{}"))
            for c in chunks:
                self.db.execute("INSERT OR IGNORE INTO chunks VALUES (?,?,?,?,?,?,?,?,?,?)", (c["chunk_id"], version, doc_id, c["start"], c["end"], c["text"], c.get("parent_id"), c.get("section", ""), roles_json, int(quarantined)))
        return version

    def search_rows(self, as_of: float | None = None, roles: list[str] | None = None) -> list[sqlite3.Row]:
        roles = roles or []
        rows = self.db.execute("SELECT c.*, v.valid_from, v.valid_to FROM chunks c JOIN versions v ON c.doc_version=v.doc_version WHERE c.quarantined=0 AND (? IS NOT NULL OR v.valid_to IS NULL) AND (? IS NULL OR (v.valid_from<=? AND (v.valid_to IS NULL OR v.valid_to>?))) ORDER BY c.start_offset", (as_of, as_of, as_of, as_of)).fetchall()
        if not roles:
            return [r for r in rows if json.loads(r["access_roles"]) == []]
        return [r for r in rows if not json.loads(r["access_roles"]) or set(roles).intersection(json.loads(r["access_roles"]))]

    def add_receipt(self, payload: dict[str, Any]) -> tuple[str, str]:
        rid = payload.get("receipt_id", str(uuid.uuid4()))
        payload = {**payload, "receipt_id": rid}
        digest = sha256_text(canonical_json(payload))
        with self.db:
            self.db.execute("INSERT INTO receipts VALUES (?,?,?,?)", (rid, time.time(), canonical_json(payload), digest))
        return rid, digest

    def get_receipt(self, rid: str) -> dict[str, Any] | None:
        row = self.db.execute("SELECT payload FROM receipts WHERE receipt_id=?", (rid,)).fetchone()
        return json.loads(row[0]) if row else None

    def verify_receipt(self, receipt: dict[str, Any]) -> dict[str, Any]:
        checked, failures = 0, []
        for claim in receipt.get("answer", {}).get("claims", []):
            for evidence in claim.get("evidence", []):
                row = self.db.execute("SELECT text FROM chunks WHERE chunk_id=?", (evidence.get("chunk_id"),)).fetchone()
                quote = evidence.get("quote", evidence.get("quote_span", ""))
                checked += 1
                if not row or quote not in row[0]: failures.append(evidence.get("chunk_id"))
        return {"verified": not failures, "checked": checked, "failures": failures}
