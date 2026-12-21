---
name: reverse-engineer-api
description: Understand and document APIs for authorized integration using public documentation, schemas, and authorized test samples.
---

# Reverse Engineer API

Use this skill when the user needs to understand an API for a legitimate integration but official documentation is incomplete.

## Workflow

1. Confirm that the user is authorized to access the API and its test data.
2. Start with official docs, OpenAPI schemas, SDKs, and public examples.
3. Use user-provided request/response samples from authorized systems to infer endpoints, parameters, and schemas.
4. Validate assumptions with small read-only requests and document the evidence.
5. Redact credentials, cookies, tokens, and personal data from all artifacts.

## Safety

- Do not bypass authentication, hidden access controls, rate limits, or platform terms of service.
- Do not target systems or data the user is not authorized to access.
- Prefer official integration paths when they become available.
