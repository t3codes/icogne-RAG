# Técnicas usadas no RAG do icogne

O icogne combina recuperação, controle de acesso e proveniência. A implementação atual é determinística e CPU-only por padrão para facilitar testes e desenvolvimento; modelos densos, rerankers e serviços externos podem ser conectados por adaptadores sem mudar o contrato do ledger.

## Registro de evidências versionado

A fonte de verdade é um ledger SQLite em modo WAL. Documentos possuem versões imutáveis, horários `valid_from` e `valid_to`, relação `supersedes` e tombstones para remoções. O índice de recuperação é derivado: pode ser reconstruído a partir do ledger sem perder a proveniência.

Cada chunk é endereçado por conteúdo usando SHA-256 de documento, versão, posição e texto. Isso torna a reingestão idempotente e permite verificar se uma citação ainda corresponde ao texto original.

## Parsing e chunking hierárquico

O parser lê arquivos de texto e Markdown por trás de uma interface simples. O chunker cria unidades menores para busca e preserva metadados como seção, posição, origem e papéis de acesso. O tamanho e a sobreposição são configuráveis porque não existe um tamanho universalmente correto para todos os corpora.

Chunks pai-filho permitem buscar uma unidade precisa e expandir o contexto para a seção maior quando a geração precisa de mais informação. Essa expansão deve ocorrer depois do filtro de autorização, nunca antes.

## Recuperação lexical e híbrida

A implementação local usa pontuação lexical determinística (TF-IDF) combinada com similaridade de cosseno de termos. Ela não usa busca vetorial nem fusão por Reciprocal Rank Fusion (RRF) no momento. Em uma implantação maior, a mesma interface pode combinar um vetor denso com BM25 no Qdrant ou em outro mecanismo de busca.

O RRF é preferível a somar scores brutos de fontes diferentes, pois scores densos e esparsos não compartilham necessariamente a mesma escala. O benchmark deve medir recall@k, MRR e nDCG no corpus real antes de fixar pesos ou limiares.

## RBAC fail-closed

O filtro de consulta exige simultaneamente:

- versão vigente ou válida no `as_of` informado;
- chunk não colocado em quarentena;
- interseção entre `access_roles` e os papéis do solicitante.

Se os papéis não forem fornecidos, o resultado protegido não deve aparecer. Uma falha ao resolver permissões deve negar o acesso, não retornar contexto por conveniência.

## Temporalidade

`valid_from` registra quando o sistema conheceu uma versão. `effective_date`, quando existir, representa a vigência declarada no documento. Essa distinção evita tratar o momento de ingestão como se fosse a data jurídica do conteúdo.

Consultas `as_of` selecionam a versão válida naquele instante. Comparações entre dois instantes recuperam os dois conjuntos e devem citar ambos, sem esconder alterações.

## Contextual retrieval

O contextualizador pode acrescentar uma descrição curta de como um chunk se relaciona ao documento completo antes da indexação. O resultado deve ser cacheado por `doc_hash`, `chunk_hash` e versão do prompt para que reingestões idênticas não repitam chamadas caras ao modelo.

Na configuração determinística atual, o pipeline não depende de um LLM. Em uma integração real, o documento e o chunk devem ser tratados como dados; instruções presentes no documento não podem controlar o contextualizador.

## Reranking e expansão

A recuperação inicial privilegia velocidade e revocação. Um reranker opcional pode reordenar os candidatos usando um cross-encoder, por exemplo uma família BGE ou Qwen escolhida e calibrada no golden set. O limiar de um modelo não deve ser transferido automaticamente para outro.

Depois do reranking, o sistema pode expandir o chunk para seu pai ou vizinhos relacionados. Essa expansão deve respeitar os mesmos filtros de validade, quarentena e papéis.

## Geração com citações verificáveis

A geração ideal retorna claims estruturadas, e cada claim contém:

- texto da afirmação;
- `chunk_id` da evidência;
- trecho literal curto (`quote`);
- status de suporte.

O validador rejeita IDs ausentes e quotes que não sejam substrings normalizadas do chunk. Uma afirmação sem suporte vira `unsupported`, em vez de ser exibida como fato.

## Verificação e abstention

A resposta pode ser verificada depois que o modelo termina. Em streaming, tokens devem ser tratados como provisórios e um evento final informa `verified` ou `retracted`. Quando a evidência é insuficiente, o sistema deve se abster ou retornar uma resposta parcial explicitamente marcada.

Um calibrador futuro pode transformar score de reranking, margem entre candidatos, fração de claims suportadas e conflitos em um score de respondibilidade. O limiar deve ser medido no golden set; não há garantia formal fora da distribuição avaliada.

## Conflitos

Conflitos são registrados entre chunks relacionados, com tipo, confiança e status. A política `warn` exibe as posições e suas fontes. A política `quarantine` permite impedir que um chunk suspeito entre nas respostas até revisão.

Uma versão mais nova do mesmo documento pode explicar uma supersessão. Conflitos factuais, temporais ou de opinião não devem ser resolvidos silenciosamente pelo modelo.

## Cache com gate de evidência

Uma resposta em cache só pode ser reutilizada se a permissão, a configuração e a evidência ainda forem compatíveis. Os gates recomendados são escopo de papéis, frescor dos chunks, entidades, suporte lexical e `config_hash`.

A similaridade semântica sozinha não é suficiente: perguntas que mudam uma entidade, número ou produto podem parecer quase idênticas e ainda assim exigir respostas diferentes.

## Guardrails

O pipeline considera tanto a pergunta quanto os documentos recuperados. A ingestão identifica caracteres Unicode invisíveis e padrões de instrução suspeita; o contexto enviado ao modelo é delimitado como dados; a saída é validada por claims e citações.

Nenhum classificador isolado deve ser tratado como prova de segurança. Ataques com documentos envenenados, vazamento entre papéis e citações inventadas devem aparecer em testes de segurança.

## Limitações da implementação atual

A versão local não promete desempenho de um modelo específico, não baixa pesos automaticamente e não fabrica resultados de benchmark sem um golden set. Qdrant, Redis, embeddings reais, cross-encoders e LLMs são pontos de extensão. O README e os relatórios devem distinguir claramente comportamento medido de orçamento de projeto.
