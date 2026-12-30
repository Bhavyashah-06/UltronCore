"""FastAPI application exposing the ULTRON MVP backend and optional dashboard."""
from __future__ import annotations

from pathlib import Path
import base64
import binascii
import secrets

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from ultron.approvals import ApprovalStore
from ultron.config import Settings
from ultron.memory import ConversationStore
from ultron.providers import ProviderError
from ultron.router import ChatRouter


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=20_000)
    conversation_id: str | None = None
    provider: str | None = None


class ApprovalRequest(BaseModel):
    action: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=1, max_length=2_000)


class ApprovalDecision(BaseModel):
    decision: str


def create_app(
    settings: Settings | None = None,
    router: ChatRouter | None = None,
    dashboard_dir: str | Path | None = None,
) -> FastAPI:
    settings = settings or Settings.from_env()
    if bool(settings.demo_username) != bool(settings.demo_password):
        raise ValueError("Set both ULTRON_DEMO_USERNAME and ULTRON_DEMO_PASSWORD, or leave both unset")
    if settings.require_demo_auth and not (settings.demo_username and settings.demo_password):
        raise ValueError("Demo authentication is required; configure ULTRON_DEMO_USERNAME and ULTRON_DEMO_PASSWORD")

    memory = ConversationStore(settings.database_path)
    approvals = ApprovalStore(settings.database_path)
    chat_router = router or ChatRouter(settings)
    app = FastAPI(
        title="ULTRON AI API",
        version="0.2.0",
        description="Hybrid AI assistant backend with persistent memory and approval records.",
    )
    app.state.memory, app.state.approvals, app.state.chat_router = memory, approvals, chat_router

    @app.middleware("http")
    async def demo_basic_auth(request, call_next):
        # Optional browser-native password gate for public demo deployments.
        if settings.demo_username and settings.demo_password and request.url.path != "/api/health":
            authorization = request.headers.get("authorization", "")
            valid = False
            if authorization.startswith("Basic "):
                try:
                    decoded = base64.b64decode(authorization[6:], validate=True).decode("utf-8")
                    username, password = decoded.split(":", 1)
                    valid = (
                        secrets.compare_digest(username, settings.demo_username)
                        and secrets.compare_digest(password, settings.demo_password)
                    )
                except (ValueError, UnicodeDecodeError, binascii.Error):
                    valid = False
            if not valid:
                from fastapi.responses import JSONResponse
                return JSONResponse(
                    {"detail": "Demo login required."},
                    status_code=401,
                    headers={"WWW-Authenticate": 'Basic realm="ULTRON Demo"'},
                )
        return await call_next(request)

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "ultron-api", "version": "0.2.0"}

    @app.post("/api/chat")
    def chat(request: ChatRequest) -> dict[str, str]:
        conversation_id = request.conversation_id
        history = memory.get_messages(conversation_id) if conversation_id else []
        messages = [
            {
                "role": "system",
                "content": (
                    "You are ULTRON, a helpful personal AI assistant. Be accurate and clear. "
                    "Never claim to have performed an external action unless a separate approved "
                    "execution tool actually reports success."
                ),
            }
        ]
        messages.extend(
            {"role": item["role"], "content": item["content"]} for item in history[-20:]
        )
        messages.append({"role": "user", "content": request.message})
        try:
            result = chat_router.chat(messages, request.provider)
        except (ProviderError, ValueError) as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        conversation_id = memory.add_message(conversation_id, "user", request.message)
        memory.add_message(conversation_id, "assistant", result.reply)
        return {
            "conversation_id": conversation_id,
            "reply": result.reply,
            "provider": result.provider,
        }

    @app.get("/api/conversations")
    def conversations() -> list[dict]:
        return memory.list_conversations()

    @app.get("/api/conversations/{conversation_id}")
    def conversation(conversation_id: str) -> list[dict]:
        return memory.get_messages(conversation_id)

    @app.get("/api/approvals")
    def list_approvals() -> list[dict]:
        return approvals.list_all()

    @app.post("/api/approvals", status_code=201)
    def create_approval(request: ApprovalRequest) -> dict[str, str]:
        try:
            return approvals.create(request.action, request.description)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @app.post("/api/approvals/{approval_id}/decision")
    def decide_approval(approval_id: str, request: ApprovalDecision) -> dict:
        try:
            return approvals.decide(approval_id, request.decision)
        except ValueError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc

    built_dashboard = (
        Path(dashboard_dir)
        if dashboard_dir is not None
        else Path(__file__).resolve().parents[2] / "frontend" / "dist"
    )
    if built_dashboard.is_dir():
        app.mount(
            "/",
            StaticFiles(directory=str(built_dashboard), html=True),
            name="dashboard",
        )

    return app


app = create_app()
