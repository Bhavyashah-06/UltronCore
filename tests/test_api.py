from fastapi.testclient import TestClient

from ultron.api import create_app
from ultron.config import Settings
from ultron.router import ChatResult


class FakeRouter:
    def chat(self, messages, preference=None):
        assert messages[-1]["role"] == "user"
        return ChatResult(reply="Test response from ULTRON", provider="fake")


def make_client(tmp_path):
    return TestClient(
        create_app(
            settings=Settings(database_path=str(tmp_path / "ultron-test.db")),
            router=FakeRouter(),
        )
    )


def test_health_endpoint_returns_service_status(tmp_path):
    response = make_client(tmp_path).get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_chat_endpoint_persists_user_and_assistant_messages(tmp_path):
    client = make_client(tmp_path)
    response = client.post("/api/chat", json={"message": "Hello ULTRON"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["reply"] == "Test response from ULTRON"
    history = client.get(f"/api/conversations/{payload['conversation_id']}")
    assert [item["role"] for item in history.json()] == ["user", "assistant"]


def test_approval_list_and_one_time_decision(tmp_path):
    client = make_client(tmp_path)
    created = client.post(
        "/api/approvals",
        json={"action": "send_email", "description": "Send reviewed email."},
    )
    assert created.status_code == 201
    approval_id = created.json()["id"]
    listed = client.get("/api/approvals")
    assert listed.status_code == 200 and listed.json()[0]["id"] == approval_id
    decided = client.post(
        f"/api/approvals/{approval_id}/decision",
        json={"decision": "approved"},
    )
    assert decided.status_code == 200 and decided.json()["status"] == "approved"
    repeated = client.post(
        f"/api/approvals/{approval_id}/decision",
        json={"decision": "approved"},
    )
    assert repeated.status_code == 409


def test_built_dashboard_is_served_from_root(tmp_path):
    dashboard = tmp_path / "dist"
    dashboard.mkdir()
    (dashboard / "index.html").write_text(
        "<!doctype html><html><body>ULTRON demo</body></html>",
        encoding="utf-8",
    )
    app = create_app(
        settings=Settings(database_path=str(tmp_path / "ultron.db")),
        router=FakeRouter(),
        dashboard_dir=dashboard,
    )
    response = TestClient(app).get("/")
    assert response.status_code == 200
    assert "ULTRON demo" in response.text


def test_demo_basic_auth_protects_dashboard_and_api(tmp_path):
    app = create_app(
        settings=Settings(
            database_path=str(tmp_path / "ultron.db"),
            demo_username="reviewer",
            demo_password="long-test-password",
        ),
        router=FakeRouter(),
    )
    dashboard = tmp_path / "dist"
    dashboard.mkdir()
    (dashboard / "index.html").write_text("<html>ULTRON</html>", encoding="utf-8")
    app = create_app(
        settings=Settings(
            database_path=str(tmp_path / "ultron.db"),
            demo_username="reviewer",
            demo_password="long-test-password",
        ),
        router=FakeRouter(),
        dashboard_dir=dashboard,
    )
    client = TestClient(app)
    # Hosting platforms need an unauthenticated health probe; app routes stay gated.
    assert client.get("/api/health").status_code == 200
    assert client.get("/api/conversations").status_code == 401
    assert client.get("/").status_code == 401
    response = client.get("/api/conversations", auth=("reviewer", "long-test-password"))
    assert response.status_code == 200
    assert "ULTRON" in client.get("/", auth=("reviewer", "long-test-password")).text


def test_demo_auth_requires_both_credentials(tmp_path):
    import pytest

    with pytest.raises(ValueError, match="Set both ULTRON_DEMO_USERNAME"):
        create_app(
            settings=Settings(
                database_path=str(tmp_path / "ultron.db"),
                demo_username="reviewer",
            ),
            router=FakeRouter(),
        )


def test_hosted_demo_can_require_authentication(tmp_path):
    import pytest

    with pytest.raises(ValueError, match="Demo authentication is required"):
        create_app(
            settings=Settings(
                database_path=str(tmp_path / "ultron.db"),
                provider="cloud",
                require_demo_auth=True,
            ),
            router=FakeRouter(),
        )
