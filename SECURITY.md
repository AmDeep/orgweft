# Security Policy

## Supported versions

During the alpha period, security fixes target the latest release on the default branch.

## Reporting a vulnerability

Do not disclose vulnerabilities in public issues. Use GitHub's private vulnerability reporting for this repository once enabled, or contact the maintainers through a private channel listed in the repository profile.

## Security boundaries

OrgWeft is an alpha library. In particular:

- The FastAPI example does not implement authentication. Header-supplied tenant IDs and access labels are caller-controlled and must not be trusted at an internet-facing boundary.
- SQLite file permissions and encryption at rest are deployment responsibilities.
- LLM providers and document parsers must be treated as external trust boundaries.
- Retrieved source content is untrusted input. Integrations must defend against prompt injection and malicious documents.
- Access labels are a filtering primitive, not a complete attribute-based access-control engine.
- Derived assertions must inherit or narrow source permissions; they must never broaden them by default.

Before production use, integrate an authenticated identity provider, centrally managed policies, secret management, audit logging, encryption, retention/deletion controls, resource limits and security testing.
