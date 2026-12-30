# ULTRON MVP architecture

## Runtime

The current backend is a Python package under `src/ultron`.

- **FastAPI** exposes HTTP endpoints intended for future desktop and web clients.
- **ChatRouter** chooses Ollama, a cloud-compatible API, or local-first fallback.
- **ConversationStore** persists user and assistant messages in SQLite.
- **ApprovalStore** records one-time decisions for proposed actions.

## Provider policy

- `local`: use only the configured Ollama model.
- `cloud`: use only the configured OpenAI-compatible endpoint and API key. This mode does not require Ollama or a local model.
- `auto`: try Ollama first; fall back to cloud only when a cloud API key exists.

Cloud mode can be selected with `ULTRON_PROVIDER=cloud`. Configure `ULTRON_CLOUD_BASE_URL`, `ULTRON_CLOUD_API_KEY`, and `ULTRON_CLOUD_MODEL` in the local `.env` file. Never commit credentials. API usage may incur charges from the chosen provider.

Provider errors are returned as service-unavailable responses by the API. Secrets are read from environment variables and are never returned by API endpoints.

## Testing strategy

- Provider tests replace the HTTP transport boundary with deterministic fake responses.
- API integration tests use a fake chat router and a temporary SQLite database.
- The GitHub Actions workflow runs the full test suite on Python 3.11, 3.12, and 3.13.
- CI does not require Ollama, cloud credentials, or live provider network calls.

## Approval boundary

An approval request contains an action identifier and a human-readable description. The decision endpoint transitions a pending record once to approved or rejected. It does not execute the action. A future tool executor must re-check the approved record, bind it to the exact action payload, enforce expiry and replay protection, and report its outcome.

## Planned next milestones

1. React web dashboard consuming this API.
2. Windows desktop client consuming this API.
3. Authentication and explicit CORS policy before any non-local deployment.
4. Tool registry and isolated execution adapters behind the approval boundary.
5. Voice input/output and accessibility improvements.
