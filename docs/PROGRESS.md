# Project progress

The repository now contains a CPU-only, deterministic local implementation.

- [x] Bootstrap governance, Apache-2.0 license, ignore rules, bilingual README
- [x] Tooling: pyproject, Makefile, Ruff, mypy, pytest, pre-commit, CI, Docker files
- [x] SQLite WAL evidence ledger with immutable versions and content-addressed chunks
- [x] Text/Markdown parser, sanitization, quarantine flags, configurable chunking
- [x] Deterministic hybrid lexical retrieval with temporal and fail-closed role filters
- [x] Fake structured generation, literal citation validation, receipts and verification
- [x] CLI demo, ingest, query, verify, gaps and bench commands
- [x] Optional FastAPI adapter for health, ingest, query and receipts
- [x] Contract tests for idempotency, temporal versions, RBAC, citations and guardrails
- [ ] Optional Qdrant/Redis integrations
- [ ] Golden-set benchmark and calibrated quality metrics

`make check` is the acceptance gate. No quality metric is reported until a golden set is supplied.
