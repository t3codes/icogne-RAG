# Changelog

## 1.0.0 — Estável e completa

- Ledger de evidências versionado e imutável em SQLite WAL
- Ingestão de documentos (texto e Markdown) com sanitização e chunking hierárquico
- Recuperação lexical determinística com filtros temporais (`as_of`) e RBAC fail-closed
- Recibos verificáveis com hash SHA-256 em JSON canônico
- CLI completa: `ingest`, `query`, `verify`, `demo`, `gaps`, `bench`
- API opcional FastAPI: `/v1/health`, `/v1/ingest`, `/v1/query`, `/v1/receipts/{id}`
- Testes de contrato para idempotência, versões temporais, RBAC, recibos e guardrails
- Dockerfile e docker-compose para implantação local
- Documentação completa em português (arquitetura, segurança, operações, avaliação, integração, técnicas RAG, ADR)

## 0.1.0

- Adicionado ledger de evidências determinístico, ingestão, recuperação, recibos, CLI, API opcional, docs e testes.
