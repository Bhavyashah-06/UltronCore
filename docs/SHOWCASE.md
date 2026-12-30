# ULTRON MVP — Recruiter & Developer Walkthrough

This guide demonstrates only capabilities present in the current repository.

## 1. What to show

1. Open the Overview page and point out the live API connection indicator and SQLite-backed conversation count.
2. Open AI Workspace. Select a provider route:
   - **Cloud only** uses the configured OpenAI-compatible endpoint.
   - **Local only** uses the configured Ollama endpoint.
   - **Hybrid auto** tries local inference first and falls back to cloud only when a cloud key is configured.
3. Send a prompt and show the provider's real response.
4. Open Memory & History. Reopen the saved conversation to demonstrate persistence.
5. Open Approval Center. Create a clearly labelled proposed action, then record a decision. Explain that the ledger records the decision only; it does not execute the proposed action.

## 2. Suggested live demo prompt

> Explain how a hybrid AI routing layer can choose between local and cloud language models. Compare latency, privacy, reliability and cost, then suggest a sensible default strategy for a student-built personal AI assistant.

Follow with a second question in the same conversation to demonstrate retained chat context.

## 3. Demo prerequisites

A live AI response requires:
- The FastAPI service running and reachable by the browser.
- A configured provider that is reachable.
- For cloud mode, a valid provider API key supplied as a server-side environment variable.
- For local mode, an Ollama server and configured model.

The dashboard can be inspected as source on GitHub without running either service. A static frontend alone cannot produce AI responses because chat is served by the backend.

## 4. What to say to reviewers

"ULTRON is a personal AI operator MVP. I built a modular FastAPI backend, a React dashboard, hybrid local/cloud model routing, SQLite conversation persistence and a one-time human approval ledger. The design separates recording approval from actually executing external actions. Connected-app execution, authentication and hosted deployment are planned next."

## 5. Honest limitations

- No public hosted demo is currently provided.
- Approval decisions do not trigger external actions.
- No connected-app integrations, voice interface, multi-user identity management or semantic personal memory yet. The optional HTTP Basic gate is only for a protected single-reviewer demo.
- CI is configured, but describe tests/build as passing only after the latest GitHub Actions run is green.

## 6. Submission checklist

- [ ] Latest GitHub Actions run is green.
- [ ] Confirm the dashboard production build succeeds.
- [ ] Confirm API health and cloud chat with a test key in a private environment.
- [ ] Confirm conversation history survives API restart.
- [ ] Confirm approval records allow only one decision and never execute actions.
- [ ] Capture genuine screenshots of the running dashboard (never mock live telemetry).
- [ ] Remove secrets from logs, screenshots and repository history.
