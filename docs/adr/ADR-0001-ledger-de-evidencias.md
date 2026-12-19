# ADR-0001: Usar um ledger de evidências imutável

## Status

Aceito

## Decisão

O SQLite em modo WAL é a fonte de verdade. Índices de busca e caches são derivados e reconstruíveis. Versões de documentos nunca são sobrescritas; uma reingestão fecha o intervalo de vigência da versão anterior e cria uma nova versão.

## Consequências

- O sistema é reproduzível e suporta consultas temporais e recibos.
- O armazenamento cresce até que políticas de retenção ou remoção (tombstone) sejam adicionadas.
- Bancos de dados vetoriais externos permanecem opcionais.
