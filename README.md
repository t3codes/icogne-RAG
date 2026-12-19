# icogne

<p align="center">
  <img src="docs/assets/icogne-logo.png" alt="Logo do icogne" width="764">
</p>

> RAG with a receipt: every answer shows where it came from, which version, and how certain it is.

[Leia em português (Brasil)](README.pt-BR.md)

## Status

The local deterministic implementation is available in version 0.1.0. It is suitable for CPU smoke tests and development; optional model and vector-service adapters are not required.

## Thesis

icogne is a self-hosted RAG system built around a versioned, immutable evidence ledger. Search indexes are derived and rebuildable; answers will carry verifiable evidence and version metadata. This repository does not claim that any individual capability is unprecedented: the intended contribution is their integration over the same versioned record, measured with reproducible ablations.

## Non-goals for the initial release

icogne is not a generic RAG framework, a SaaS multi-tenant platform, a model-training project, or a replacement for formal guarantees. The first release targets a single-node SQLite ledger and a static receipt viewer rather than a full web interface.

## Development

The roadmap, architecture decisions, security model, and operational guidance live under `docs/`. See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution rules and [SECURITY.md](SECURITY.md) for vulnerability reporting.

## Documentation

- [Documentation index in Portuguese](docs/README.md)
- [Integration with an AI provider or agent](docs/integration.md)
- [RAG techniques used by icogne](docs/rag-techniques.md)
- [Architecture](docs/architecture.md)
- [Security](docs/security.md)
- [Operations](docs/operations.md)
- [Evaluation](docs/evaluation.md)

## License

Apache License 2.0. See [LICENSE](LICENSE).
