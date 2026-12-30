# Implementation status

## Delivered in the MVP foundation and reliability milestone

- [x] Python package and CLI entry point
- [x] FastAPI backend
- [x] Ollama chat provider (optional runtime dependency)
- [x] OpenAI-compatible cloud chat provider
- [x] Local-first hybrid routing and explicit cloud-only mode
- [x] SQLite conversation history
- [x] One-time approval decision ledger (records decisions only; does not execute actions)
- [x] Unit tests for routing, memory, and approval transitions
- [x] Cloud provider tests using mocked HTTP responses (no API key required for tests)
- [x] API integration tests for health, chat persistence, and approval endpoints
- [x] GitHub Actions workflow for Python 3.11, 3.12, and 3.13

## Not yet implemented

- [ ] React web dashboard
- [ ] PySide6 desktop client
- [ ] Speech recognition and text-to-speech
- [ ] Actual tool execution adapters
- [ ] Authentication for remote access
- [ ] Packaged Windows installer

## Verification note

The test workflow has been added to the repository, but its successful execution must be confirmed from the GitHub Actions run results. Do not describe unchecked items as completed project features.