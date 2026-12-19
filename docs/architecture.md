# Architecture

The source of truth is SQLite in WAL mode. Documents point to immutable versions. Versions have `valid_from`, optional `valid_to`, and `supersedes`. Chunks carry deterministic IDs, roles and quarantine state. Retrieval is a derived view over ledger rows.

Ingestion parses text and Markdown, removes invisible Unicode, flags instruction-like text, and creates overlapping chunks. Query applies temporal and role filters before scoring. The fake generator emits claims with literal quotes. Receipt hashes use canonical JSON.

Heavy providers are extension points. A future Qdrant adapter can rebuild its index from `chunks`; a Redis adapter can implement cache storage without changing receipt semantics.
