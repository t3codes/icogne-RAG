# Changelog

## 1.0.0 — Estável e completa

- Ledger de evidências versionado e imutável em SQLite WAL
- Ingestão de documentos (texto e Markdown) com sanitização e chunking hierárquico
- Recuperação lexical determinística com filtros temporais (`as_of`) e RBAC fail-closed
- Recibos verificáveis com hash SHA-256 em JSON canônico
- CLI completa: `ingest`, `query`, `verify`, `demo`, `gaps`, `bench`
- API opcional FastAPI: `/v1/health`, `/v1/ingest`, `/v1/query`, `/v1/receipts/{id}`
- Autenticação por API key (`X-API-Key` ou `Authorization: Bearer`) nos endpoints da API
- Testes de contrato: idempotência, versões temporais, RBAC (vários papéis), recibos (sucesso e falha), quarentena, guardrails, CLI gaps/bench
- Dockerfile e docker-compose para implantação local
- Documentação completa em português (arquitetura, segurança, operações, avaliação, integração, técnicas RAG, ADR, progresso)
- Gerador determinístico com mensagens em português e citações exatas (verificação de recibo rigorosa)

## 0.1.0

- Adicionado ledger de evidências determinístico, ingestão, recuperação, recibos, CLI, API opcional, docs e testes.
