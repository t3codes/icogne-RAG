# icogne

<p align="center">
  <img src="assets/icogne-logo.png" alt="Logo do icogne" width="764">
</p>

> RAG com recibo: cada resposta mostra de onde veio, de qual versão e com que grau de certeza.

[Voltar ao README da raiz](../README.md)

## Status

A implementação determinística local está disponível na versão 0.1.0. Ela é adequada para testes rápidos em CPU e desenvolvimento; adaptadores opcionais de modelos e serviços vetoriais não são obrigatórios.

## Tese

O icogne é um sistema RAG auto-hospedável construído sobre um *evidence ledger* (registro de evidências) versionado e imutável. Os índices de busca são derivados e reconstruíveis; as respostas carregarão evidências verificáveis e metadados de versão. Este repositório não afirma que nenhuma capacidade individual seja inédita: a contribuição pretendida é a integração delas sobre o mesmo registro versionado, medida por ablações reproduzíveis.

## Não objetivos da versão inicial

O icogne não é um framework genérico de RAG, uma plataforma SaaS multi-tenant, um projeto de treinamento de modelos nem um substituto para garantias formais. A primeira versão tem como alvo um ledger SQLite em um único nó e um visualizador estático de recibos, em vez de uma interface web completa.

## Desenvolvimento

O roteiro, as decisões de arquitetura, o modelo de segurança e as orientações operacionais ficam em `docs/`. Consulte o [guia de contribuição](../CONTRIBUTING.md) para regras de contribuição e a [política de segurança](../SECURITY.md) para reportar vulnerabilidades.

## Documentação

- [Índice da documentação em português](README.md)
- [Integração com provedor de IA ou agente](integration.md)
- [Técnicas de RAG usadas pelo icogne](rag-techniques.md)
- [Arquitetura](architecture.md)
- [Segurança](security.md)
- [Operações](operations.md)
- [Avaliação](evaluation.md)

## Licença

Apache License 2.0. Consulte a [licença](../LICENSE).
