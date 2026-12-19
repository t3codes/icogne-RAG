# icogne

<p align="center">
  <img src="docs/assets/icogne-logo.png" alt="Logo do icogne" width="764">
</p>

> RAG com recibo: cada resposta mostra de onde veio, de qual versão e com que grau de certeza.


## Status

**Versão 1.0.0 — estável e completa.**

O icogne é um sistema RAG auto-hospedado, determinístico e pronto para uso local. Todas as funcionalidades do Marco 1 estão entregues: ledger de evidências versionado e imutável, ingestão de documentos, recuperação lexical com filtros temporais e de controle de acesso, recibos verificáveis, interface de linha de comando e API opcional.

Não é um framework genérico de RAG, não é uma plataforma SaaS multi-tenant e não é um projeto de treinamento de modelos. É um sistema RAG local completo para uso imediato em CPU, sem dependência de GPU nem de serviços externos obrigatórios.

## O que o icogne faz

| Funcionalidade | Descrição |
|---|---|
| **Ledger de evidências versionado** | Armazena documentos, versões imutáveis, chunks endereçados por conteúdo e recibos com hash SHA-256 em SQLite (modo WAL) ou, opcionalmente, PostgreSQL. |
| **Ingestão segura** | Parse de texto e Markdown, remoção de Unicode invisível, detecção de instruções suspeitas, chunking hierárquico com sobreposição configurável. |
| **Recuperação determinística** | Busca lexical com pontuação tipo TF-IDF, fusão de scores, filtros temporais (`as_of`) e de papel de acesso (RBAC fail-closed). |
| **Recibos verificáveis** | Cada resposta gera um recibo com hash SHA-256 em JSON canônico, permitindo verificar se as citações correspondem ao texto original no ledger. |
| **CLI completa** | `ingest`, `query`, `verify`, `demo`, `gaps`, `bench`. |
| **API opcional** | FastAPI com endpoints `/v1/health`, `/v1/ingest`, `/v1/query`, `/v1/receipts/{id}`, protegidos por API key (exceto `/v1/health`). |
| **Testes de contrato** | Cobertura para idempotência, versões temporais, RBAC, verificação de recibos e guardrails. |

## Começando

### Pré-requisitos

Python 3.11 ou superior.

### Instalação

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,api]"
```

### Uso rápido (CLI)

```bash
# Ingerir um documento
icogne ingest ./meu-documento.md --doc-id doc-001 --roles public

# Fazer uma pergunta
icogne query "Qual é o prazo da política?" --roles public --k 5

# Verificar um recibo
icogne verify recibo.json

# Executar demonstração integrada
icogne demo
```

### Como iniciar o sistema

Com o ambiente virtual ativo e as dependências instaladas (`pip install -e ".[dev,api]"`), na raiz do repositório:

```bash
# Opção 1: servidor local (SQLite em data/ledger.db)
make up
# ou diretamente:
uvicorn icogne.api:create_app --factory --host 127.0.0.1 --port 8000

# Opção 2: Docker Compose (API + PostgreSQL)
make up-docker
```

O servidor fica em `http://127.0.0.1:8000`. Verifique o serviço:

```bash
curl http://127.0.0.1:8000/v1/health
```

Endpoints disponíveis:

- `GET /v1/health` — status do serviço (público)
- `POST /v1/ingest` — ingestão de texto via API
- `POST /v1/query` — consulta com recibo
- `GET /v1/receipts/{receipt_id}` — busca de recibo por ID

Os endpoints protegidos exigem o header `Authorization: Bearer <ICOGNE_API_KEY>` (padrão: `icogne-dev-key`):

```bash
curl -s http://127.0.0.1:8000/v1/query \
  -H 'Authorization: Bearer icogne-dev-key' \
  -H 'Content-Type: application/json' \
  -d '{"question": "Qual é o prazo da política?", "roles": ["public"], "k": 5}'
```

O uso de PostgreSQL é opcional: defina `ICOGNE_DATABASE_URL` e instale o extra `database` (`pip install -e ".[api,database]"`). Sem essa variável, o sistema usa SQLite.

## Arquitetura

A fonte de verdade é o ledger em SQLite (modo WAL) por padrão, com PostgreSQL opcional via `ICOGNE_DATABASE_URL`. Documentos apontam para versões imutáveis com `valid_from`, `valid_to` e `supersedes`. Os chunks têm IDs determinísticos (SHA-256), papéis de acesso e estado de quarentena. A recuperação é uma visão derivada sobre as linhas do ledger, o que torna o índice reconstruível a qualquer momento sem perda de proveniência.

## Segurança

- Filtro de papel de acesso com **negação por padrão** (deny-by-default).
- Chunks em quarentena nunca são recuperados.
- Sanitização de Unicode invisível e detecção de frases tipo injeção de prompt durante a ingestão.
- Texto recuperado é tratado como **dados**, nunca como instrução.
- O ledger SQLite local não oferece isolamento multi-tenant por si só; proteja o arquivo e seus backups.

## Documentação

- [Arquitetura](docs/architecture.md)
- [Segurança](docs/security.md)
- [Operações](docs/operations.md)
- [Avaliação](docs/evaluation.md)
- [Integração com provedor de IA ou agente](docs/integration.md)
- [Técnicas de RAG usadas pelo icogne](docs/rag-techniques.md)
- [Trabalhos relacionados](docs/related-work.md)
- [Registro de decisões de arquitetura (ADR)](docs/adr/ADR-0001-ledger-de-evidencias.md)

## Contribuindo

Veja [CONTRIBUTING.md](CONTRIBUTING.md) para regras de contribuição e [SECURITY.md](SECURITY.md) para reporte de vulnerabilidades.

## Licença

Apache License 2.0. Veja [LICENSE](LICENSE).
