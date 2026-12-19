# icogne

> RAG com recibo: cada resposta mostra de onde veio, de qual versão e com que grau de certeza.

[Read in English](README.md)

## Status

O projeto está no bootstrap (Marco 0, passo 0.1). O roteiro de implementação será entregue incrementalmente, sempre com verificação verde, commit e push a cada passo.

## Tese

O icogne é um sistema RAG auto-hospedável construído sobre um *evidence ledger* (registro de evidências) versionado e imutável. Os índices de busca são derivados e reconstruíveis; as respostas terão evidências verificáveis e metadados de versão. O repositório não afirma que nenhuma capacidade isolada seja inédita: a contribuição pretendida é a integração delas sobre o mesmo registro versionado, medida por ablações reproduzíveis.

## Não objetivos iniciais

O icogne não é um framework genérico de RAG, uma plataforma SaaS multi-tenant, um projeto de treinamento de modelos nem substitui garantias formais. A primeira versão terá um ledger SQLite em um único nó e um visualizador estático de recibos, não uma interface web completa.

## Desenvolvimento

O roteiro, as decisões de arquitetura, o modelo de segurança e as orientações operacionais ficam em `docs/`. Consulte [CONTRIBUTING.md](CONTRIBUTING.md) para as regras de contribuição e [SECURITY.md](SECURITY.md) para reportar vulnerabilidades.

## Licença

Apache License 2.0. Consulte [LICENSE](LICENSE).
