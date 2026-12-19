# Operações

## Execução local

```bash
# Instalar dependências
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,api]"

# Executar demonstração integrada
icogne demo

# Verificar qualidade antes de releases
make check
```

## Via Docker

```bash
docker-compose up --build
```

A API fica exposta na porta `8000` e usa o PostgreSQL definido no `docker-compose.yml` (serviço `postgres`). Sem `ICOGNE_DATABASE_URL`, o ledger SQLite é persistido no volume `./data`.

## Banco de dados

- Por padrão, o ledger é um arquivo SQLite em modo WAL (`data/ledger.db`).
- Mantenha `data/` em armazenamento persistente.
- Faça backup do arquivo SQLite respeitando os arquivos WAL (`-shm`, `-wal`).
- O caminho do ledger pode ser alterado pela variável `ICOGNE_LEDGER_PATH`.
- Opcionalmente, defina `ICOGNE_DATABASE_URL` (ex.: `postgresql://icogne:icogne@postgres:5432/icogne`) e instale o extra `database` para usar PostgreSQL. O `docker-compose.yml` sobe PostgreSQL e a API já apontando para ele.

## Variáveis de ambiente

| Variável | Padrão | Descrição |
|---|---|---|
| `ICOGNE_LEDGER_PATH` | `data/ledger.db` | Caminho do banco SQLite |
| `ICOGNE_DATABASE_URL` | vazio | URL do PostgreSQL opcional; quando vazio, usa SQLite |
| `ICOGNE_CHUNK_SIZE` | `500` | Tamanho dos chunks |
| `ICOGNE_CHUNK_OVERLAP` | `50` | Sobreposição entre chunks |
| `ICOGNE_MIN_SCORE` | `0.05` | Pontuação mínima para recuperação |
| `ICOGNE_CONFLICT_POLICY` | `warn` | Política de conflitos (`warn` ou `quarantine`) |
| `ICOGNE_API_KEY` | `icogne-dev-key` | Chave de autenticação para endpoints da API |

Perfis prontos estão em `profiles/local.env` e `profiles/demo.env`.

## Autenticação na API

Os endpoints `/v1/ingest`, `/v1/query` e `/v1/receipts/{id}` exigem autenticação via header:

```bash
curl -H 'Authorization: Bearer <ICOGNE_API_KEY>' \
  -X POST http://127.0.0.1:8000/v1/query \
  -H 'Content-Type: application/json' \
  -d '{"question": "...", "roles": ["public"]}'
```

O endpoint `/v1/health` é público e não requer autenticação.

## Checklist operacional

- [ ] `make check` passa (ruff, mypy, pytest).
- [ ] `icogne demo` executa sem rede ou GPU.
- [ ] Backups do ledger são feitos periodicamente.
- [ ] Arquivos `.env` e segredos não estão versionados.
