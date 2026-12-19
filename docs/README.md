# icogne

> RAG com recibo: cada resposta mostra de onde veio, de qual versão e com que grau de certeza.

[Voltar ao README da raiz](../README.md) · [README em português da raiz](../README.pt-BR.md)

![Logo do icogne](assets/icogne-logo.png)

## Status

A implementação determinística local está disponível na versão 0.1.0. Ela é adequada para testes em CPU e desenvolvimento; adaptadores opcionais de modelos e serviços vetoriais não são obrigatórios.

## Tese

O icogne é um sistema RAG auto-hospedável construído sobre um *evidence ledger* (registro de evidências) versionado e imutável. Os índices de busca são derivados e reconstruíveis; as respostas carregam evidências verificáveis e metadados de versão. O repositório não afirma que nenhuma capacidade isolada seja inédita: a contribuição pretendida é a integração delas sobre o mesmo registro versionado, medida por ablações reproduzíveis.

## Documentação principal

- [Tutorial de integração com provedor de IA ou agente](integration.md)
- [Técnicas usadas neste RAG](rag-techniques.md)
- [Arquitetura](architecture.md)
- [Segurança](security.md)
- [Operações](operations.md)
- [Avaliação](evaluation.md)
- [Trabalhos relacionados](related-work.md)
- [Progresso do projeto](PROGRESS.md)

## Não objetivos da versão inicial

O icogne não é um framework genérico de RAG, uma plataforma SaaS multi-tenant, um projeto de treinamento de modelos nem substitui garantias formais. A primeira versão usa um ledger SQLite em um único nó e uma base local determinística, sem exigir uma interface web completa.

## Desenvolvimento

Consulte o [guia de contribuição](../CONTRIBUTING.md), a [política de segurança](../SECURITY.md) e o [README da raiz](../README.md). Para instalar e testar:

```bash
pip install -e ".[dev]"
make check
pytest
```

## Licença

Apache License 2.0. Consulte [LICENSE](../LICENSE).
