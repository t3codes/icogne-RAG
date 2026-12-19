# Avaliação

## Abordagem

O icogne contém **testes de contrato**, não métricas de qualidade fabricadas. Uma avaliação em produção deve fornecer um *golden set* com IDs de chunks relevantes e referências, e então calcular:

- `recall@k`
- `MRR`
- `nDCG`
- taxa de suporte de citações
- risco de abstenção
- taxa de erro de cache

O comando `make bench` (ou `icogne bench --questions arquivo.json`) executa um benchmark operacional simples: mede tempo, número de hits, abstenção e verificação dos recibos. Ele não calcula métricas de qualidade como `recall@k` ou `MRR` sem um golden set, evitando relatórios fabricados.

## Como avaliar

1. Monte um conjunto de perguntas com respostas esperadas e chunks de referência.
2. Execute as perguntas contra o icogne com os mesmos papéis e instantes temporais usados na produção.
3. Compare os chunks recuperados com o golden set.
4. Verifique os recibos gerados para confirmar que cada citação aponta para um chunk válido no ledger.

## Não há garantia formal

Nenhum classificador isolado deve ser tratado como prova de segurança ou qualidade. Ataques com documentos envenenados, vazamento entre papéis e citações inventadas devem ser cobertos por testes de segurança dedicados.
