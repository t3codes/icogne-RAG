from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Settings:
    ledger_path: Path = Path("data/ledger.db")
    database_url: str | None = None
    chunk_size: int = 500
    chunk_overlap: int = 50
    min_score: float = 0.05
    conflict_policy: str = "warn"
    api_key: str = "icogne-dev-key"
    app_version: str = "1.0.0"
    config_hash: str = field(init=False)

    def __post_init__(self) -> None:
        payload = {
            "chunk_size": self.chunk_size,
            "chunk_overlap": self.chunk_overlap,
            "min_score": self.min_score,
            "conflict_policy": self.conflict_policy,
        }
        object.__setattr__(self, "config_hash", sha256_text(canonical_json(payload)))

    @classmethod
    def from_env(cls) -> Settings:
        return cls(
            ledger_path=Path(os.getenv("ICOGNE_LEDGER_PATH", "data/ledger.db")),
            database_url=os.getenv("ICOGNE_DATABASE_URL"),
            chunk_size=int(os.getenv("ICOGNE_CHUNK_SIZE", "500")),
            chunk_overlap=int(os.getenv("ICOGNE_CHUNK_OVERLAP", "50")),
            min_score=float(os.getenv("ICOGNE_MIN_SCORE", "0.05")),
            conflict_policy=os.getenv("ICOGNE_CONFLICT_POLICY", "warn"),
            api_key=os.getenv("ICOGNE_API_KEY", "icogne-dev-key"),
        )
