---
name: api-anything
description: Safely integrate, test, and debug APIs using official documentation and user-authorized credentials.
---

# API Anything

Use this skill when the user wants to call, integrate, test, or debug an API.

## Workflow

1. Identify the API, base URL, authentication method, and intended operation.
2. Read the official documentation or OpenAPI schema before constructing requests.
3. Start with a read-only or sandbox request; use writes only with explicit authorization.
4. Record exact status codes and errors, and avoid blind retries.
5. Redact tokens, cookies, private keys, and personal data from logs and reports.

## Safety

- Never print or commit secrets.
- Do not bypass authentication, security controls, rate limits, or terms of service.
- Keep test services on authenticated loopback unless the user explicitly requests otherwise and it is safe.
