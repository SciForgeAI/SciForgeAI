# Security Policy

## Reporting a vulnerability
Please open a private security report (preferred) or email the maintainer listed in the repository.
Do not file public issues for security vulnerabilities.

## Scope
- Remote code execution risks in tool execution and sandboxes
- Secret handling for API keys and tokens
- Supply chain risks (dependency pinning, CI checks)

## Practices
- Tools should be designed as capability-limited adapters.
- Avoid storing secrets in the repository; use environment variables and secret managers.
