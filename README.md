# ULTRON AI

A modular hybrid AI assistant foundation for Windows and the web. ULTRON combines optional local inference through Ollama with configurable cloud AI providers, persistent conversation history, and an explicit approval ledger for proposed sensitive actions.

> **Current milestone:** backend foundation with automated API and provider tests. The React dashboard, desktop client, voice interaction, and real automation adapters remain planned work.

## What is implemented

- Hybrid provider routing: local Ollama, OpenAI-compatible cloud APIs, or automatic local-first fallback.
- SQLite-backed conversation history.
- FastAPI endpoints for health, chat, conversation history, and approval requests.
- One-time approval/rejection records. Approval records do **not** execute actions.
- Unit tests for routing, persistence, approval transitions, cloud provider behavior, and API endpoints.
- GitHub Actions CI for Python 3.11, 3.12, and 3.13.

## Requirements

- Python 3.11 or newer.
- For cloud mode: an API key for an OpenAI-compatible provider.
- Optional for local mode: Ollama running locally with a model pulled, for example `ollama pull qwen2.5:3b`.

**You do not need Ollama or a local model to use cloud mode.** ULTRON is a source-code repository; running the backend is optional when simply browsing or contributing to the GitHub project.

## Run on Windows

PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
Copy-Item .env.example .env
```

Configure the provider in `.env` as described below, then start the API:

```powershell
ultron
```

If PowerShell blocks activation, run the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m ultron
```

The API starts at `http://127.0.0.1:8000`; interactive API documentation is at `http://127.0.0.1:8000/docs`.

## Configuration

Edit `.env` (never commit it). Choose one of these modes:

### Cloud only — no Ollama required

```dotenv
ULTRON_PROVIDER=cloud
ULTRON_CLOUD_BASE_URL=https://api.openai.com/v1
ULTRON_CLOUD_API_KEY=replace_with_your_own_key
ULTRON_CLOUD_MODEL=gpt-4o-mini
```

The cloud endpoint and model must be supported by the provider associated with your key. API usage may incur charges according to that provider's pricing.

### Hybrid — local first, cloud fallback

```dotenv
ULTRON_PROVIDER=auto
ULTRON_OLLAMA_URL=http://127.0.0.1:11434
ULTRON_OLLAMA_MODEL=qwen2.5:3b
ULTRON_CLOUD_BASE_URL=https://api.openai.com/v1
ULTRON_CLOUD_API_KEY=replace_with_your_own_key
ULTRON_CLOUD_MODEL=gpt-4o-mini
```

In `auto` mode ULTRON tries Ollama first, then uses the cloud provider if local inference fails and a cloud key is configured. If you do not want to use Ollama, select `cloud` explicitly.

### Configuration reference

| Variable | Default | Purpose |
|---|---|---|
| `ULTRON_PROVIDER` | `auto` | `auto`, `local`, or `cloud` |
| `ULTRON_OLLAMA_URL` | `http://127.0.0.1:11434` | Ollama server |
| `ULTRON_OLLAMA_MODEL` | `qwen2.5:3b` | Local model |
| `ULTRON_CLOUD_BASE_URL` | `https://api.openai.com/v1` | OpenAI-compatible API base |
| `ULTRON_CLOUD_API_KEY` | empty | Cloud provider credential |
| `ULTRON_CLOUD_MODEL` | `gpt-4o-mini` | Cloud model name |
| `ULTRON_DATABASE_PATH` | `data/ultron.db` | SQLite database path |
| `ULTRON_HOST` | `127.0.0.1` | API bind address |
| `ULTRON_PORT` | `8000` | API port |

## API examples

Health: `GET /api/health`

Chat:

```json
{
  "message": "Explain recursion with a simple example.",
  "provider": "auto"
}
```

Send this body to `POST /api/chat`.

Create an approval request with `POST /api/approvals`:

```json
{
  "action": "send_email",
  "description": "Send the reviewed email to the specified recipient."
}
```

Decide once with `POST /api/approvals/{approval_id}/decision`:

```json
{
  "decision": "approved"
}
```

This milestone records the decision only. It does not send email or perform any external action.

## Tests and continuous integration

Run the test suite locally:

```powershell
python -m pytest
```

GitHub Actions runs the test suite on pushes to `main` and `feature/**` branches, and on pull requests targeting `main`. The workflow uses mocked provider/API behavior and does not require Ollama, a cloud account, or a real API key.

See [docs/architecture.md](docs/architecture.md) and [docs/IMPLEMENTATION-STATUS.md](docs/IMPLEMENTATION-STATUS.md).

## Security principles

- Bind the API to localhost by default.
- Keep credentials in local environment configuration, never in source control.
- Do not execute model-generated commands directly.
- Require a fresh, explicit approval for each consequential action.
- An approval is scoped to the exact pending action and cannot authorize later actions.

## Project status

This repository contains historical documentation and artifacts from earlier experiments. The MVP backend under `src/ultron` is the maintained implementation path for this branch. Older security assessment documents should not be treated as evidence that the features described there are present in this MVP.