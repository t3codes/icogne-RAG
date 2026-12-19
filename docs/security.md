# Segurança

## Modelo de segurança

O icogne adota um modelo de **negação por padrão** (deny-by-default) e trata todo texto recuperado como **dados, nunca como instrução**.

### Controle de acesso (RBAC)

- Um conjunto vazio de papéis pode ler apenas chunks públicos (`access_roles` vazio).
- Chunks com papéis definidos só são retornados se houver interseção entre os papéis do solicitante e os papéis do chunk.
- Se os papéis não forem fornecidos, o resultado protegido não aparece.
- Uma falha ao resolver permissões nega o acesso; nunca retorna contexto por conveniência.

### Quarentena

- Chunks colocados em quarentena nunca são recuperados, independentemente dos papéis ou do instante temporal.

### Sanitização na ingestão

- Caracteres Unicode invisíveis são removidos durante o parse.
- Padrões de instrução suspeita (ex.: `ignore previous`, `system prompt`, `developer message`, `jailbreak`) são detectados e sinalizados.
- Documentos sinalizados são colocados em quarentena na ingestão via CLI.

### Contexto como dados

- O contexto enviado a qualquer modelo externo é delimitado como dados, nunca como instrução.
- Instruções presentes dentro de documentos recuperados não podem controlar o gerador nem o contextualizador.

### Ledger local

- O ledger SQLite local **não oferece isolamento multi-tenant** por si só.
- Proteja o arquivo do ledger e seus backups contra acesso não autorizado.
- Não committe arquivos `.env`, tokens, modelos, dados de runtime ou segredos gerados.

### API opcional

- Os endpoints `/v1/ingest`, `/v1/query` e `/v1/receipts/{id}` exigem `Authorization: Bearer <ICOGNE_API_KEY>`; `/v1/health` é público.
- A API precisa de TLS fornecido pelo ambiente de implantação; o icogne não impõe camada de rede por conta própria.

## Verificação de recibos

Cada resposta gera um recibo com hash SHA-256 em JSON canônico. O recibo pode ser verificado com `icogne verify <arquivo>`, que confere se cada `chunk_id` citado existe no ledger e se a `quote` é uma substring literal do texto original. Qualquer alteração no texto citado ou no hash invalida a verificação.
