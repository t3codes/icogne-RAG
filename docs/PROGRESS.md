# Progresso do projeto — Versão 1.0.0

O icogne está **completo e estável** na versão 1.0.0. Todas as funcionalidades do Marco 1 foram entregues e verificadas.

## Marco 1 — Concluído ✅

- [x] Governança, licença Apache-2.0, regras de ignorar, README bilíngue
- [x] Ferramentas: pyproject, Makefile, Ruff, mypy, pytest, pre-commit, arquivos Docker
- [x] Ledger SQLite WAL com versões imutáveis e chunks endereçados por conteúdo
- [x] Parser de texto/Markdown, sanitização, flags de quarentena, chunking configurável
- [x] Recuperação lexical determinística com filtros temporais e RBAC fail-closed
- [x] Geração estruturada determinística, validação de citações literais, recibos e verificação
- [x] CLI completa: `demo`, `ingest`, `query`, `verify`, `gaps`, `bench`
- [x] Adapter opcional FastAPI para health, ingest, query e receipts
- [x] Testes de contrato para idempotência, versões temporais, RBAC, citações e guardrails
- [x] Autenticação por API key nos endpoints da API
- [x] Comandos `gaps` e `bench` implementados com funcionalidade real
- [x] Suporte opcional a PostgreSQL via `ICOGNE_DATABASE_URL` e extra `database`
- [x] Pipeline de CI com GitHub Actions (ruff, mypy, pytest)

## Extensões futuras (opcionais)

Os itens abaixo são pontos de extensão, não bloqueadores da versão 1.0.0:

- [ ] Integração opcional com Qdrant (busca vetorial)
- [ ] Integração opcional com Redis (cache)
- [ ] Golden-set benchmark e métricas de qualidade calibradas
- [ ] Adapter de LLM externo para geração real
- [ ] Interface web completa
- [ ] Deploy contínuo (CD) com GitHub Actions

`make check` é o portão de aceitação. Nenhuma métrica de qualidade é reportada até que um golden set seja fornecido.
