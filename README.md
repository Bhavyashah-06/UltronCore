# ULTRON — Personal AI Operator

ULTRON is a modular personal AI assistant MVP built around a simple principle:

**Think → Analyze → Prepare → Ask → Execute**

The current MVP focuses on the first four stages: conversational assistance, saved conversation history, hybrid model routing, and a human-controlled approval ledger. It deliberately does **not** execute external actions yet.

> **Project status:** MVP in development. Backend and React dashboard are implemented. Automated CI is configured; check the [latest workflow results](https://github.com/Bhavyashah-06/UltronCore/actions) before treating a build as verified. A hosted public demo is not yet available.

[![ULTRON CI](https://github.com/Bhavyashah-06/UltronCore/actions/workflows/ci.yml/badge.svg?branch=feature%2Fultron-mvp)](https://github.com/Bhavyashah-06/UltronCore/actions/workflows/ci.yml)

## What works today

- **Hybrid AI routing** — choose local Ollama, an OpenAI-compatible cloud provider, or automatic local-first routing with cloud fallback when configured.
- **Real AI chat API** — send prompts to the selected configured provider through FastAPI.
- **Conversation persistence** — user and assistant messages are stored in SQLite and can be reopened through the API and dashboard.
- **Human approval ledger** — create a proposed-action record and record one approval or rejection. Decisions are one-time and scoped to that record; they do not execute the action.
- **Demo access gate** — optional HTTP Basic authentication protects the dashboard and application APIs when both demo credentials are configured; the health probe remains public for hosting checks.
- **React command-center dashboard** — live API status, chat workspace, provider selector, conversation history, and approval center.
- **Automated checks** — GitHub Actions runs Python tests on Python 3.11–3.13 and builds the frontend.

## Architecture

```mermaid
flowchart LR
  U[User] --> UI[React Dashboard]
  UI --> API[FastAPI]
  API --> R[Hybrid Chat Router]
  R --> L[Ollama Provider]
  R --> C[OpenAI-compatible Cloud Provider]
  API --> DB[(SQLite Conversation Store)]
  API --> A[Approval Ledger]
  A -. records decisions only .-> U
```

| Layer | Technology | Responsibility |
|---|---|---|
| Frontend | React 18, Vite, lucide-react | Command-center UI |
| API | FastAPI, Pydantic | Health, chat, history and approval endpoints |
| AI providers | Ollama + OpenAI-compatible API | Local/cloud inference |
| Routing | Python | Local-first automatic routing or explicit provider choice |
| Persistence | SQLite | Conversation messages and approval records |
| Quality | pytest + GitHub Actions | Backend tests and frontend production build |

## Repository layout

- `src/ultron/` — backend package, providers, routing, API, SQLite stores
- `frontend/` — React/Vite dashboard
- `tests/` — backend unit and API integration tests
- `docs/architecture.md` — architecture notes
- `docs/IMPLEMENTATION-STATUS.md` — delivered, pending and future capabilities
- `docs/SHOWCASE.md` — truthful walkthrough and demo checklist
- `docs/SECURITY.md` — deployment and credential safety notes

## Browse on GitHub

You can inspect the source, tests, architecture and implementation status directly on GitHub without installing anything:

- [Frontend source](frontend/)
- [Backend source](src/ultron/)
- [Tests](tests/)
- [Architecture](docs/architecture.md)
- [Implementation status](docs/IMPLEMENTATION-STATUS.md)
- [Showcase walkthrough](docs/SHOWCASE.md)

## Hosted demo (optional)

A single-container deployment can serve both the React dashboard and FastAPI API. The repository includes a [Dockerfile](Dockerfile) and a [Render Blueprint](render.yaml) targeting the `feature/ultron-mvp` branch.

To prepare a hosted demo:
1. Create a Render account and start a Blueprint deployment using this repository and the `feature/ultron-mvp` branch.
2. Supply `ULTRON_CLOUD_API_KEY`, `ULTRON_DEMO_USERNAME`, and `ULTRON_DEMO_PASSWORD` as private environment secrets in Render. Use a restricted provider key with a spending limit.
3. Keep `ULTRON_PROVIDER=cloud`; the hosted demo does not need Ollama.
4. Deploy manually after reviewing the blueprint and its free-instance limitations.

The dashboard and application APIs are protected by HTTP Basic authentication when both demo credentials are set; `/api/health` is intentionally public for the hosting health probe. The gate is a lightweight single-reviewer demo control, not production identity management. The free Render filesystem is ephemeral: SQLite conversations and approval records can be lost when the service restarts, sleeps or redeploys. This is a demonstration deployment, not durable production hosting. Never deploy without setting both demo credentials and a cloud API key.

A deployment is not live merely because the manifest exists. The public URL should be shared only after the host reports a successful deploy and the health/chat checks pass.

## Run locally (optional)

This section is for contributors who choose to run the project. Ollama is optional; cloud mode needs an API key from a compatible provider. **Never commit API keys or other secrets.**

### Backend

Requirements: Python 3.11+.

```bash
python -m venv .venv
# Activate the virtual environment for your operating system
python -m pip install -e ".[dev]"
```

Copy `.env.example` to `.env`, then configure one of these modes:

- `ULTRON_PROVIDER=cloud` and `ULTRON_CLOUD_API_KEY=...` for cloud-only mode.
- `ULTRON_PROVIDER=local` for Ollama-only mode.
- `ULTRON_PROVIDER=auto` for local-first routing with cloud fallback when a cloud key is configured.

Start the API:

```bash
ultron
```

API docs: http://127.0.0.1:8000/docs

### Dashboard

Requirements: Node.js 20+ and npm.

```bash
cd frontend
npm install
npm run dev
```

Open http://127.0.0.1:5173. The Vite development server proxies `/api` requests to http://127.0.0.1:8000.

## API surface

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | API health |
| POST | `/api/chat` | Chat with a configured provider |
| GET | `/api/conversations` | List saved conversations |
| GET | `/api/conversations/{conversation_id}` | Read one conversation |
| GET | `/api/approvals` | List approval records |
| POST | `/api/approvals` | Create a proposed-action record |
| POST | `/api/approvals/{approval_id}/decision` | Record a one-time decision |

## Safety and current limitations

- Approval records are **not** an execution engine. Approving a record does not send an email, submit an application, run a command or call an external service.
- SQLite currently stores conversation messages; personal-profile memory and semantic retrieval are not implemented.
- The optional Basic-auth gate is intended only for a small, single-reviewer demo. Multi-user authentication, granular authorization, rate limiting, abuse controls and production hardening are not implemented. Keep the demo password enabled, use HTTPS, and use a restricted provider key with a spending limit.
- Hosted deployment, voice, connected-app adapters and a packaged desktop client are future work.
- AI responses can be inaccurate; review important information.

See [Security notes](docs/SECURITY.md) and [Implementation status](docs/IMPLEMENTATION-STATUS.md).

## Built by

**Bhavya Manish Shah** · Computer Science & Engineering

ULTRON is an evolving engineering project. The repository and this README distinguish implemented functionality from planned work so reviewers can evaluate it accurately.
