# Implementation status

## Delivered: backend foundation

- [x] Python package and CLI entry point
- [x] FastAPI health, chat, conversation-history and approval endpoints
- [x] Ollama local provider and OpenAI-compatible cloud provider
- [x] Hybrid routing and explicit cloud-only mode
- [x] SQLite conversation history
- [x] One-time approval/rejection ledger; decisions do not execute actions
- [x] Backend unit, provider and API tests

## Delivered: dashboard

- [x] Responsive React/Vite command-center interface
- [x] Overview with API status, conversation count and approval count
- [x] AI chat wired to FastAPI with provider selection
- [x] Conversation history browser and search by conversation ID
- [x] Approval center with create, approve and reject ledger operations
- [x] Explicit notice that approval records do not execute external actions
- [x] Optional HTTP Basic gate for hosted single-reviewer demos; health probe exempted for host monitoring
- [x] Mobile navigation and responsive layouts

## Project presentation

- [x] Public-facing README with architecture, API surface and limitations
- [x] Recruiter/developer showcase walkthrough
- [x] Security and deployment caveats

## Automated verification

- [x] Python CI matrix for Python 3.11, 3.12 and 3.13
- [x] Frontend production build job in GitHub Actions
- [ ] Confirm CI results for the latest branch commit

## Not yet implemented

- [ ] Hosted public deployment
- [x] Optional single-reviewer HTTP Basic gate for demo access
- [ ] Production multi-user authentication, granular authorization and rate limiting
- [ ] Long-term personal profile and semantic memory
- [ ] Actual tool execution adapters
- [ ] Voice input and text-to-speech
- [ ] Packaged Windows desktop client / installer
- [ ] Production deployment hardening

## Verification policy

A committed source file is not proof that it runs. Mark build and test checks complete only after GitHub Actions reports success. Current approval decisions update the ledger only; they do not perform external actions.
