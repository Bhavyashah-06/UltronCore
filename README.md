# ULTRON AI

A modular hybrid AI assistant foundation with a responsive React command-center dashboard. ULTRON combines optional local inference through Ollama with configurable cloud AI providers, SQLite conversation history, and an explicit approval ledger for proposed sensitive actions.

> Current milestone: FastAPI backend, hybrid provider routing, conversation persistence, approval ledger, responsive dashboard, and GitHub Actions checks. Hosted deployment, authentication, long-term personal memory, voice, and real automation adapters remain future work.

## Implemented

- Hybrid provider routing: local Ollama, OpenAI-compatible cloud APIs, or automatic local-first fallback.
- SQLite-backed conversation history.
- FastAPI endpoints for health, chat, conversation history, and approval requests.
- One-time approval/rejection records. Approval records do not execute actions.
- React/Vite dashboard: system overview, AI workspace, conversation history, and approval center.
- Approval creation and one-time decisions from the dashboard.
- Responsive desktop and mobile layouts.
- GitHub Actions: Python tests across Python 3.11–3.13 and frontend production build.

## GitHub-only contribution

You can browse the source and contribute through GitHub without downloading or installing ULTRON. Dashboard source is in `frontend/`; backend is in `src/ultron/`.

## Optional local development

Requirements: Python 3.11+, Node.js 20+, and npm. Ollama is optional; cloud mode requires a provider API key.

### Backend

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
```

Set `ULTRON_PROVIDER=cloud` and your own `ULTRON_CLOUD_API_KEY` in `.env` for cloud-only mode. Never commit credentials. Provider usage may incur charges.

Start the API:

```powershell
ultron
```

API docs: http://127.0.0.1:8000/docs

### Dashboard

```powershell
cd frontend
npm install
npm run dev
```

Open http://127.0.0.1:5173. Vite proxies `/api` requests to http://127.0.0.1:8000. Set `ULTRON_API_PROXY` if the backend runs elsewhere.

## API endpoints

- `GET /api/health`
- `POST /api/chat`
- `GET /api/conversations`
- `GET /api/conversations/{conversation_id}`
- `GET /api/approvals`
- `POST /api/approvals`
- `POST /api/approvals/{approval_id}/decision`

## Safety and limitations

Keep credentials out of source control. Do not execute model-generated commands directly. Require a fresh explicit approval for each consequential action. Current approval decisions update the ledger only; they do not perform external actions.

The current memory implementation stores conversation messages in SQLite. It does not yet provide a personal profile or semantic long-term memory. The dashboard is source code, not a hosted public service.

See `docs/architecture.md` and `docs/IMPLEMENTATION-STATUS.md`.
