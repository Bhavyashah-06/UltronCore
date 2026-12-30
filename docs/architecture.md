# ULTRON MVP architecture

## Runtime

The current backend is a small Python package under `src/ultron`.

- **FastAPI** exposes HTTP endpoints used by future desktop and web clients.
- **ChatRouter** chooses Ollama, a cloud-compatible API, or local-first fallback.
- **ConversationStore** persists user and assistant messages in SQLite.
- **ApprovalStore** records one-time decisions for proposed actions.

## Provider policy

- `local`: use only the configured Ollama model.
- `cloud`: use only the configured OpenAI-compatible endpoint and API key.
- `auto`: try Ollama first; fall back to cloud only when a cloud API key exists.

Provider errors are returned as service-unavailable responses by the API. Secrets are read from environment variables and are never returned by API endpoints.

## Approval boundary

An approval request contains an action identifier and a human-readable description. The decision endpoint transitions a pending record once to approved or rejected. It does not execute the action. A future tool executor must re-check the approved record, bind it to the exact action payload, enforce expiry and replay protection, and report its outcome.

## Planned next milestones

1. Desktop and web clients consuming this API.
2. Authentication and explicit CORS policy before any non-local deployment.
3. Tool registry and isolated execution adapters behind the approval boundary.
4. Voice input/output and accessibility improvements.
