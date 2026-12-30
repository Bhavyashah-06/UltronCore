from fastapi.testclient import TestClient

from ultron.config import Settings
from ultron.router import ChatResult
from ultron.api import create_app


class FakeRouter:
    def chat(self, messages, preference=None):
        assert messages[-1]["role"] == "user"
        return ChatResult(reply="Test response from ULTRON", provider="fake")


def make_client(tmp_path):
    settings = Settings(database_path=str(tmp_path / "ultron-test.db"))
    return TestClient(create_app(settings=settings, router=FakeRouter()))


def test_health_endpoint_returns_service_status(tmp_path):
    client = make_client(tmp_path)

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["service"] == "ultron-api"


def test_chat_endpoint_persists_user_and_assistant_messages(tmp_path):
    client = make_client(tmp_path)

    response = client.post("/api/chat", json={"message": "Hello ULTRON"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["reply"] == "Test response from ULTRON"
    assert payload["provider"] == "fake"
    assert payload["conversation_id"]

    history = client.get(f"/api/conversations/{payload['conversation_id']}")
    assert history.status_code == 200
    assert [item["role"] for item in history.json()] == ["user", "assistant"]


def test_approval_endpoints_record_one_time_decision(tmp_path):
    client = make_client(tmp_path)

    created = client.post(
        "/api/approvals",
        json={"action": "send_email", "description": "Send the reviewed email."},
    )
    assert created.status_code == 201
    approval_id = created.json()["id"]

    decided = client.post(
        f"/api/approvals/{approval_id}/decision",
        json={"decision": "approved"},
    )
    assert decided.status_code == 200
    assert decided.json()["status"] == "approved"

    repeated = client.post(
        f"/api/approvals/{approval_id}/decision",
        json={"decision": "approved"},
    )
    assert repeated.status_code == 409
