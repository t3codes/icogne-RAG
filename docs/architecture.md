# Arquitetura

## Visão geral

O icogne é um sistema RAG local e determinístico construído sobre um **ledger de evidências versionado e imutável** em SQLite (modo WAL) por padrão, com PostgreSQL opcional via `ICOGNE_DATABASE_URL`. A fonte de verdade é o banco de dados; os índices de busca e caches são vistas derivadas, reconstruíveis a qualquer momento a partir do ledger sem perda de proveniência.

## Componentes principais

| Componente | Responsabilidade |
|---|---|
| **Ledger** (`src/icogne/ledger.py`) | Armazena documentos, versões imutáveis, chunks, recibos, conflitos e entradas de cache em SQLite WAL ou PostgreSQL. |
| **Ingestão** (`src/icogne/ingest.py`) | Faz parse de texto e Markdown, remove Unicode invisível, detecta instruções suspeitas e cria chunks hierárquicos com sobreposição configurável. |
| **Recuperação** (`src/icogne/retrieval.py`) | Aplica filtros temporais (`as_of`) e de papel de acesso (RBAC fail-closed) antes da pontuação lexical determinística. |
| **Geração** (`src/icogne/retrieval.py`) | Gerador determinístico local que emite claims estruturadas com citações literais. |
| **API** (`src/icogne/api.py`) | FastAPI com endpoints `/v1/health`, `/v1/ingest`, `/v1/query` e `/v1/receipts/{id}`. |
| **CLI** (`src/icogne/cli.py`) | Comandos `ingest`, `query`, `verify`, `demo`, `gaps` e `bench`. |

## Modelo de dados

- **Documentos:** identificados por `doc_id`, com `source`, `title` e `created_at`.
- **Versões:** imutáveis, com `valid_from`, `valid_to` opcional, `supersedes`, `tombstone` e `quarantine`. Uma nova ingestão fecha o intervalo de vigência da versão anterior e cria uma nova versão.
- **Chunks:** endereçados por conteúdo via SHA-256 de `doc_id`, versão, posição e texto. Carregam `start_offset`, `end_offset`, `text`, `parent_id`, `section`, `access_roles` e estado de quarentena.
- **Recibos:** hash SHA-256 em JSON canônico do payload da resposta, permitindo verificação posterior de cada citação.
- **Conflitos:** registrados entre chunks relacionados, com tipo, confiança e status.
- **Cache:** entradas indexadas por chave de cache, com `config_hash` e hash de papéis para invalidação quando a permissão ou a configuração mudar.

## Fluxo de consulta

1. O usuário envia uma pergunta com papéis de acesso (`roles`) e, opcionalmente, um instante temporal (`as_of`).
2. O ledger retorna apenas chunks não quarentenados, vigentes no instante informado e compatíveis com os papéis do usuário.
3. O retriever pontua cada chunk com busca lexical determinística e devolve os `k` melhores.
4. O gerador produz uma resposta com claims e citações literal dos chunks recuperados.
5. Um recibo é gravado no ledger com hash SHA-256 e pode ser verificado posteriormente.

## Pontos de extensão

Provedores pesados (vetores, embeddings, LLMs externos, Redis) são pontos de extensão. Um futuro adapter Qdrant pode reconstruir seu índice a partir da tabela `chunks`; um adapter Redis pode implementar armazenamento de cache sem alterar a semântica dos recibos.
