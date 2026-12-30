# Implementation status

## Delivered: backend foundation and reliability

- [x] Python package and CLI entry point
- [x] FastAPI backend and health/chat/conversation endpoints
- [x] Ollama local provider and OpenAI-compatible cloud provider
- [x] Hybrid routing and explicit cloud-only mode
- [x] SQLite conversation history
- [x] One-time approval ledger; decisions do not execute actions
- [x] Unit, provider, and API tests
- [x] GitHub Actions CI for Python 3.11, 3.12, and 3.13

## Delivered: dashboard source

- [x] React/Vite dashboard under frontend/
- [x] Overview with backend status and conversation/approval counts
- [x] Chat workspace wired to the FastAPI chat endpoint
- [x] Conversation history browser
- [x] Approval center wired to approval ledger endpoints
- [x] Provider preference selector for auto, cloud, and local routing
- [x] Vite development proxy for local FastAPI API
- [x] Approval boundary notice; approval decisions do not execute external actions

## Not yet implemented

- [ ] Hosted public deployment
- [ ] Authentication and authorization for remote access
- [ ] Actual tool execution adapters
- [ ] Voice input and text-to-speech
- [ ] Packaged Windows desktop client / installer
- [ ] Automated frontend build/test job in GitHub Actions

## Verification

Dashboard source has been committed to the feature branch. A successful frontend build and backend test run must still be confirmed by CI or a real runtime. Do not describe unchecked items as verified.
