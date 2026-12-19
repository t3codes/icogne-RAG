# Security Policy

## Supported versions

Security fixes are currently applied to the `main` branch. Until the first tagged release, no compatibility promise is made for untagged commits.

## Reporting a vulnerability

Do not open a public issue for a suspected vulnerability. Use GitHub's private vulnerability reporting for this repository when available. If it is unavailable, contact the repository maintainers privately through the GitHub account `t3codes` and include reproduction steps, impact, affected commit, and a proposed mitigation if known.

Please do not include secrets, personal data, or production documents in a report. We will acknowledge reports as soon as practical and coordinate disclosure after a fix is available.

## Security principles

The design treats retrieved documents as untrusted data, applies authorization at retrieval time, keeps secrets out of the repository, and records security-relevant decisions in tests and documentation. These principles are not a claim that the system is secure before the corresponding implementation and tests land.
