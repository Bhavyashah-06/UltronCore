import pytest

from ultron import providers
from ultron.providers import CloudProvider, ProviderError


def test_cloud_provider_extracts_assistant_message(monkeypatch):
    captured = {}

    def fake_post_json(url, payload, headers, timeout):
        captured["url"] = url
        captured["payload"] = payload
        captured["headers"] = headers
        return {"choices": [{"message": {"content": "Cloud response"}}]}

    monkeypatch.setattr(providers, "_post_json", fake_post_json)
    client = CloudProvider(
        "https://api.example.test/v1/", "test-secret", "test-model"
    )
    reply = client.chat([{"role": "user", "content": "Hello"}])

    assert reply == "Cloud response"
    assert captured["url"] == "https://api.example.test/v1/chat/completions"
    assert captured["payload"]["model"] == "test-model"
    assert captured["headers"]["Authorization"] == "Bearer test-secret"


def test_cloud_provider_requires_api_key():
    client = CloudProvider("https://api.example.test/v1", "", "test-model")

    with pytest.raises(ProviderError, match="ULTRON_CLOUD_API_KEY is empty"):
        client.chat([{"role": "user", "content": "Hello"}])


def test_cloud_provider_rejects_empty_assistant_content(monkeypatch):
    monkeypatch.setattr(
        providers,
        "_post_json",
        lambda *args, **kwargs: {"choices": [{"message": {"content": "  "}}]},
    )
    client = CloudProvider("https://api.example.test/v1", "test-secret", "test-model")

    with pytest.raises(ProviderError, match="empty response"):
        client.chat([{"role": "user", "content": "Hello"}])
