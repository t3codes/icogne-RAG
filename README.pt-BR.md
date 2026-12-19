# icogne

<p align="center">
  <img src="docs/assets/icogne-logo.png" alt="Logo do icogne" width="764">
</p>

> RAG with a receipt: every answer shows where it came from, which version, and how certain it is.

[Leia em português (Brasil)](README.pt-BR.md)


## Status

A implementação determinística local está disponível na versão 0.1.0.
Ela é adequada para testes básicos em CPU e desenvolvimento; adaptadores
opcionais de modelos e serviços vetoriais não são necessários.

## Tese

icogne é um sistema RAG auto-hospedável construído em torno de um
registro de evidências versionado e imutável. Os índices de busca são
derivados e podem ser reconstruídos; as respostas terão evidências
verificáveis e metadados de versão. Este repositório não afirma que
qualquer funcionalidade individual seja inédita: a contribuição
pretendida é a integração dessas funcionalidades sobre o mesmo registro
versionado, avaliada por meio de ablações reproduzíveis.

## Fora do escopo da versão inicial

icogne não é um framework RAG genérico, uma plataforma SaaS
multi-tenant, um projeto de treinamento de modelos ou um substituto para
garantias formais. A primeira versão tem como objetivo um registro
SQLite de nó único e um visualizador estático de comprovantes, em vez de
uma interface web completa.

## Desenvolvimento

O roteiro, as decisões de arquitetura, o modelo de segurança e as
orientações operacionais estão disponíveis no diretório `docs/`.
Consulte [CONTRIBUTING.md](CONTRIBUTING.md) para conhecer as regras de
contribuição e [SECURITY.md](SECURITY.md) para reportar
vulnerabilidades.

## Documentação

-   [Índice da documentação em português](docs/README.md)
-   [Integração com um provedor de IA ou agente](docs/integration.md)
-   [Técnicas de RAG utilizadas pelo icogne](docs/rag-techniques.md)
-   [Arquitetura](docs/architecture.md)
-   [Segurança](docs/security.md)
-   [Operações](docs/operations.md)
-   [Avaliação](docs/evaluation.md)

## Licença

Licença Apache 2.0. Consulte [LICENSE](LICENSE).
