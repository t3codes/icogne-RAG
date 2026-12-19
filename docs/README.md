# Documentação do icogne

<p align="center">
  <img src="assets/icogne-logo.png" alt="Logo do icogne" width="764">
</p>

> RAG com recibo: cada resposta mostra de onde veio, de qual versão e com que grau de certeza.

[Voltar ao README da raiz](../README.pt-BR.md)

## Status

**Versão 1.0.0 — estável e completa.**

O icogne é um sistema RAG auto-hospedado construído sobre um *evidence ledger* (registro de evidências) versionado e imutável. Os índices de busca são derivados e reconstruíveis; as respostas carregam evidências verificáveis e metadados de versão.

Este repositório não afirma que nenhuma capacidade individual seja inédita: a contribuição pretendida é a integração delas sobre o mesmo registro versionado, medida com ablações reproduzíveis.

## Não é um

- Não é um framework genérico de RAG.
- Não é uma plataforma SaaS multi-tenant.
- Não é um projeto de treinamento de modelos.
- Não é um substituto para garantias formais.

A versão atual entrega um ledger SQLite em nó único, um sistema de recibos verificáveis, CLI completa e API opcional.

## Desenvolvimento

O roteiro, as decisões de arquitetura, o modelo de segurança e as orientações operacionais ficam em `docs/`. Consulte o [guia de contribuição](../CONTRIBUTING.md) para regras de contribuição e a [política de segurança](../SECURITY.md) para reportar vulnerabilidades.

## Documentação

- [Índice da documentação](README.md)
- [Arquitetura](architecture.md)
- [Segurança](security.md)
- [Operações](operations.md)
- [Avaliação](evaluation.md)
- [Integração com provedor de IA ou agente](integration.md)
- [Técnicas de RAG usadas pelo icogne](rag-techniques.md)
- [Trabalhos relacionados](related-work.md)
- [Registro de decisões de arquitetura (ADR)](adr/ADR-0001-ledger-de-evidencias.md)

## Licença

Apache License 2.0. Consulte a [licença](../LICENSE).
