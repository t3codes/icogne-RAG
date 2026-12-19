# Security

Role filtering is deny-by-default: an empty role set can read only public chunks. Quarantined chunks are never retrieved. Retrieved text is data, not instructions. Ingest sanitizes invisible Unicode and flags common prompt-injection phrases.

The local SQLite ledger is not multi-tenant isolation. Protect its file and backups. Do not commit `.env`, tokens, models, or runtime data. Optional API deployments need authentication and TLS supplied by the deployment environment.
