from __future__ import annotations

import importlib.util
import json
import os
import sqlite3
import time
import uuid
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from .config import canonical_json, sha256_text

HAS_POSTGRES = importlib.util.find_spec("psycopg2") is not None

SCHEMA_SQLITE = '''
CREATE TABLE IF NOT EXISTS documents (doc_id TEXT PRIMARY KEY, source TEXT NOT NULL, title TEXT, created_at REAL NOT NULL);
CREATE TABLE IF NOT EXISTS versions (doc_version TEXT PRIMARY KEY, doc_id TEXT NOT NULL, content_hash TEXT NOT NULL, valid_from REAL NOT NULL, valid_to REAL, supersedes TEXT, tombstone INTEGER NOT NULL DEFAULT 0, quarantine INTEGER NOT NULL DEFAULT 0, metadata TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS chunks (chunk_id TEXT PRIMARY KEY, doc_version TEXT NOT NULL, doc_id TEXT NOT NULL, start_offset INTEGER NOT NULL, end_offset INTEGER NOT NULL, text TEXT NOT NULL, parent_id TEXT, section TEXT, access_roles TEXT NOT NULL, quarantined INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS receipts (receipt_id TEXT PRIMARY KEY, created_at REAL NOT NULL, payload TEXT NOT NULL, receipt_hash TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS conflicts (conflict_id TEXT PRIMARY KEY, left_chunk TEXT NOT NULL, right_chunk TEXT NOT NULL, kind TEXT NOT NULL, confidence REAL NOT NULL, status TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS cache_entries (entry_id TEXT PRIMARY KEY, cache_key TEXT UNIQUE NOT NULL, question TEXT NOT NULL, answer TEXT NOT NULL, chunk_ids TEXT NOT NULL, roles_hash TEXT NOT NULL, config_hash TEXT NOT NULL, created_at REAL NOT NULL, valid INTEGER NOT NULL DEFAULT 1);
CREATE INDEX IF NOT EXISTS idx_versions_doc ON versions(doc_id, valid_to);
CREATE INDEX IF NOT EXISTS idx_chunks_version ON chunks(doc_version);
'''

SCHEMA_POSTGRES = SCHEMA_SQLITE


class Ledger:
    def __init__(self, path: str | Path = "data/ledger.db", database_url: str | None = None) -> None:
        self.database_url = database_url or os.getenv("ICOGNE_DATABASE_URL")
        self.path = Path(path)
        self.use_postgres = bool(self.database_url) and HAS_POSTGRES
        self._db_conn: Any = None

        if self.use_postgres:
            self._init_postgres()
        else:
            self._init_sqlite()

    def _init_sqlite(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._db_conn = sqlite3.connect(str(self.path))
        self._db_conn.row_factory = sqlite3.Row
        self._db_conn.execute("PRAGMA journal_mode=WAL")
        self._db_conn.executescript(SCHEMA_SQLITE)
        self._db_conn.commit()

    def _init_postgres(self) -> None:
        import psycopg2

        self._db_conn = psycopg2.connect(self.database_url)
        self._db_conn.autocommit = True
        cur = self._db_conn.cursor()
        try:
            for statement in SCHEMA_POSTGRES.split(";"):
                if statement.strip():
                    cur.execute(statement)
        finally:
            cur.close()

    def close(self) -> None:
        if self._db_conn is not None:
            self._db_conn.close()

    def _execute(self, query: str, params: tuple = (), fetch: str = "none") -> Any:
        """Executa query adaptando para SQLite ou PostgreSQL."""
        if self.use_postgres:
            pg_query = query.replace("?", "%s")
            cur = self._db_conn.cursor()
            try:
                cur.execute(pg_query, params)
                if fetch == "one":
                    return cur.fetchone()
                if fetch == "all":
                    return cur.fetchall()
                return None
            finally:
                cur.close()
        cur = self._db_conn.execute(query, params)
        if fetch == "one":
            return cur.fetchone()
        if fetch == "all":
            return cur.fetchall()
        return cur

    def _commit(self) -> None:
        if not self.use_postgres:
            self._db_conn.commit()

    def _insert_ignore(self, table: str, columns: str, placeholders: str, values: tuple) -> None:
        if self.use_postgres:
            query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders}) ON CONFLICT DO NOTHING"
        else:
            query = f"INSERT OR IGNORE INTO {table} ({columns}) VALUES ({placeholders})"
        self._execute(query, values)

    def ingest(self, doc_id: str, source: str, text: str, chunks: Iterable[dict[str, Any]], *, title: str = "", roles: list[str] | None = None, quarantined: bool = False) -> str:
        roles_json = canonical_json(sorted(roles or []))
        content_hash = sha256_text(text)
        existing = self._execute(
            "SELECT doc_version FROM versions WHERE doc_id=? AND content_hash=?",
            (doc_id, content_hash), fetch="one",
        )
        if existing:
            return str(existing[0])
        now = time.time()
        previous = self._execute(
            "SELECT doc_version FROM versions WHERE doc_id=? AND valid_to IS NULL ORDER BY valid_from DESC LIMIT 1",
            (doc_id,), fetch="one",
        )
        version = sha256_text(f"{doc_id}:{content_hash}")

        self._insert_ignore("documents", "doc_id, source, title, created_at", "?,?,?,?", (doc_id, source, title, now))
        if previous:
            self._execute("UPDATE versions SET valid_to=? WHERE doc_version=?", (now, previous[0]))
        self._execute(
            "INSERT INTO versions VALUES (?,?,?,?,?,?,?,?,?)",
            (version, doc_id, content_hash, now, None, previous[0] if previous else None, 0, int(quarantined), "{}"),
        )
        for c in chunks:
            self._insert_ignore(
                "chunks",
                "chunk_id, doc_version, doc_id, start_offset, end_offset, text, parent_id, section, access_roles, quarantined",
                "?,?,?,?,?,?,?,?,?,?",
                (c["chunk_id"], version, doc_id, c["start"], c["end"], c["text"], c.get("parent_id"), c.get("section", ""), roles_json, int(quarantined)),
            )
        self._commit()
        return version

    def search_rows(self, as_of: float | None = None, roles: list[str] | None = None) -> list[dict[str, Any]]:
        roles = roles or []
        rows = self._execute(
            "SELECT c.*, v.valid_from, v.valid_to FROM chunks c JOIN versions v ON c.doc_version=v.doc_version "
            "WHERE c.quarantined=0 AND (? IS NOT NULL OR v.valid_to IS NULL) "
            "AND (? IS NULL OR (v.valid_from<=? AND (v.valid_to IS NULL OR v.valid_to>?))) "
            "ORDER BY c.start_offset",
            (as_of, as_of, as_of, as_of), fetch="all",
        )

        if self.use_postgres:
            rows = [dict(r) for r in rows]

        if not roles:
            return [r for r in rows if json.loads(r["access_roles"]) == []]
        return [r for r in rows if not json.loads(r["access_roles"]) or set(roles).intersection(json.loads(r["access_roles"]))]

    def add_receipt(self, payload: dict[str, Any]) -> tuple[str, str]:
        rid = payload.get("receipt_id", str(uuid.uuid4()))
        payload = {**payload, "receipt_id": rid}
        digest = sha256_text(canonical_json(payload))
        self._execute(
            "INSERT INTO receipts VALUES (?,?,?,?)",
            (rid, time.time(), canonical_json(payload), digest),
        )
        self._commit()
        return rid, digest

    def get_receipt(self, rid: str) -> dict[str, Any] | None:
        row = self._execute("SELECT payload FROM receipts WHERE receipt_id=?", (rid,), fetch="one")
        if row is None:
            return None
        payload = row["payload"] if self.use_postgres else row[0]
        parsed: dict[str, Any] = json.loads(payload)
        return parsed

    def verify_receipt(self, receipt: dict[str, Any]) -> dict[str, Any]:
        checked, failures = 0, []
        for claim in receipt.get("answer", {}).get("claims", []):
            for evidence in claim.get("evidence", []):
                row = self._execute("SELECT text FROM chunks WHERE chunk_id=?", (evidence.get("chunk_id"),), fetch="one")
                quote = evidence.get("quote", evidence.get("quote_span", ""))
                checked += 1
                if row is None:
                    failures.append(evidence.get("chunk_id"))
                    continue
                chunk_text = row["text"] if self.use_postgres else row[0]
                if quote not in str(chunk_text):
                    failures.append(evidence.get("chunk_id"))
        return {"verified": not failures, "checked": checked, "failures": failures}

    @property
    def db(self) -> Any:
        """Compatibilidade: retorna a conexão ativa (SQLite ou PostgreSQL)."""
        return self._db_conn
