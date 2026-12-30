# Security & Deployment Notes

## Current trust boundary

The current MVP exposes FastAPI endpoints for health, chat, conversation history and approval records. An optional HTTP Basic gate protects the dashboard and application endpoints when both demo credentials are configured; `/api/health` remains public for hosting health checks. This is a single-reviewer demo control, not production-grade multi-user authentication or granular authorization. Treat the service as a demo, not a production multi-user service.

## Before any public deployment

Do not expose this API publicly until all of the following are implemented and reviewed:

- Authentication and authorization for every non-public endpoint.
- Rate limiting and abuse controls, especially for provider-cost-generating chat requests.
- CORS policy restricted to the intended frontend origin.
- Request size and resource limits.
- Secure secret management; provider keys must remain server-side and must never be placed in frontend variables or committed to Git.
- Persistent, access-controlled storage and a backup/retention policy.
- HTTPS, security headers, dependency scanning and operational monitoring.
- A clear privacy notice and deletion policy for stored conversations.

## Approval ledger

Approval records are state records only. The current application does not have an execution adapter. A future execution layer must bind authorization to the exact action payload, destination and parameters shown to the user; require a fresh confirmation for each consequential operation; prevent replay; and report the actual result.

## Existing deployment configuration

Review deployment manifests before using them. A manifest copied from another project or referencing a different app entry point, Dockerfile, environment-variable names or health route must not be treated as a working ULTRON deployment configuration.

## Hosted demo protection

The optional `ULTRON_DEMO_USERNAME` and `ULTRON_DEMO_PASSWORD` settings enable a browser-native HTTP Basic authentication gate across the dashboard and API. Set both to strong, unique secrets in the hosting provider; do not commit them. Basic authentication must be used only over HTTPS. This is a simple single-reviewer demo gate, not multi-user identity management or production authorization.

The included Render free-service blueprint uses ephemeral storage. Conversation and approval records may disappear after a restart, spin-down or deploy. Do not use it for sensitive or important personal data.

## Safe demo setup

Use a private development environment and a test API key with appropriate spending limits. Never paste secrets into GitHub issues, PR comments, screenshots or chat transcripts.
