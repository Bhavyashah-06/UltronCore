# ULTRON AI

A modular, hybrid AI assistant foundation for Windows and the web. ULTRON combines local inference through Ollama with configurable cloud AI providers, persistent conversation history, and an explicit approval ledger for sensitive actions.

> **Current milestone:** backend foundation. The desktop and web interfaces, voice interaction, and real automation adapters are planned follow-up milestones and are not yet represented as completed features.

## What works in this foundation

- Hybrid provider routing: local Ollama, OpenAI-compatible cloud APIs, or automatic local-first fallback.
- SQLite-backed conversation history.
- FastAPI endpoints for health, chat, conversation history, and approval requests.
- One-time approval/rejection records. Approval records do **not** execute actions; tool execution will be added behind this boundary in a later milestone.
- Automated tests for routing, persistence, and approval state transitions.

## Requirements

- Python 3.11 or newer
- Optional: [Ollama](https://ollama.com/) running locally with a model pulled, for example `ollama pull qwen2.5:3b`
- Optional: an API key for an OpenAI-compatible cloud provider

## Run on Windows

PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
Copy-Item .env.example .env
ultron
```

If PowerShell blocks activation, run the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m ultron
```

The API starts at `http://127.0.0.1:8000`. Interactive API documentation is available at `http://127.0.0.1:8000/docs`.

## Configuration

Edit `.env` (never commit it):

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

In `auto` mode ULTRON tries Ollama first, then uses the cloud provider if local inference fails and a cloud key is configured. Set `ULTRON_PROVIDER=cloud` to force cloud inference.

## API examples

Health:

```http
GET /api/health
```

Chat:

```json
POST /api/chat
{
  "message": "Explain recursion with a simple example.",
  "provider": "auto"
}
```

Create an approval request:

```json
POST /api/approvals
{
  "action": "send_email",
  "description": "Send the reviewed email to the specified recipient."
}
```

Decide once:

```json
POST /api/approvals/{approval_id}/decision
{
  "decision": "approved"
}
```

This milestone records the decision only. It does not send email or perform any external action.

## Development

```powershell
pytest
```

See [docs/architecture.md](docs/architecture.md) and [docs/IMPLEMENTATION-STATUS.md](docs/IMPLEMENTATION-STATUS.md).

## Security principles

- Bind the API to localhost by default.
- Keep credentials in local environment configuration, never in source control.
- Do not execute model-generated commands directly.
- Require a fresh, explicit approval for each consequential action.
- An approval is scoped to the exact pending action and cannot authorize later actions.

## Project status

This repository contains historical documentation and artifacts from earlier experiments. The MVP backend under `src/ultron` is the maintained implementation path for this branch. Older security assessment documents should not be treated as evidence that the features described there are present in this MVP.
