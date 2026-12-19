# Marco 1 — Concluído

## Objetivo

Entregar o ledger local, o parser, a recuperação determinística, os recibos, a CLI e os testes de contrato.

## Critério de aceitação

`pytest`, `make check` e `icogne demo` passam sem rede nem GPU.

## Status

**Concluído.** Todas as entregas do Marco 1 estão implementadas e verificadas:

- [x] Governança, licença Apache-2.0, regras de ignorar, README bilíngue
- [x] Ferramentas: pyproject, Makefile, Ruff, mypy, pytest, pre-commit, Docker
- [x] Ledger SQLite WAL com versões imutáveis e chunks endereçados por conteúdo
- [x] Parser de texto/Markdown, sanitização, flags de quarentena, chunking configurável
- [x] Recuperação lexical determinística com filtros temporais e RBAC fail-closed
- [x] Geração estruturada determinística, validação de citações literais, recibos e verificação
- [x] CLI: `demo`, `ingest`, `query`, `verify`, `gaps`, `bench`
- [x] Adapter opcional FastAPI para health, ingest, query e receipts
- [x] Testes de contrato para idempotência, versões temporais, RBAC, citações e guardrails

Extensões futuras (Qdrant/Redis, golden-set benchmark, métricas calibradas) são pontos de extensão opcionais, não bloqueadores da versão 1.0.0.
