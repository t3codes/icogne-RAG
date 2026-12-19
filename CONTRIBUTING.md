# Contributing to icogne

Thank you for contributing. Technical documentation and source code use English; the project also maintains a Brazilian Portuguese README.

## Before opening a change

Read the roadmap and relevant architectural decision records under `docs/`. Keep changes scoped to one step when possible, add tests for behavior, and document non-trivial decisions in an ADR.

## Development rules

Use Python 3.11 or newer. Run `make check` before committing when the tooling is available. Do not commit `.env` files, credentials, models, local data, generated secrets, or files larger than 5 MB. Integration tests that require external services must be marked separately from unit tests.

## Commits and pull requests

Use Conventional Commits in English, for example `feat(ledger): add immutable evidence records`. Include the roadmap step in the commit body. Pull requests should explain the change, tests run, risks, and any follow-up work. Never rewrite published history or use force-pushes.
