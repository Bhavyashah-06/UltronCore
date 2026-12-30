from ultron.config import Settings
from ultron.providers import ProviderError
from ultron.router import ChatRouter


class FakeLocal:
    def __init__(self, result=None, error=None):
        self.result = result
        self.error = error

    def chat(self, messages):
        if self.error:
            raise self.error
        return self.result


class FakeCloud:
    def __init__(self, result="cloud answer"):
        self.result = result

    def chat(self, messages):
        return self.result


def test_auto_prefers_local():
    router = ChatRouter(Settings())
    router.local = FakeLocal(result="local answer")
    router.cloud = FakeCloud()
    result = router.chat([{"role": "user", "content": "hello"}])
    assert result.reply == "local answer"
    assert result.provider == "ollama"


def test_auto_falls_back_to_cloud_when_configured():
    router = ChatRouter(Settings(cloud_api_key="test-key"))
    router.local = FakeLocal(error=ProviderError("offline"))
    router.cloud = FakeCloud("cloud fallback")
    result = router.chat([{"role": "user", "content": "hello"}])
    assert result.reply == "cloud fallback"
    assert result.provider == "cloud"


def test_auto_does_not_fallback_without_cloud_key():
    router = ChatRouter(Settings())
    router.local = FakeLocal(error=ProviderError("offline"))
    router.cloud = FakeCloud()
    try:
        router.chat([{"role": "user", "content": "hello"}])
    except ProviderError as exc:
        assert "cloud fallback is not configured" in str(exc)
    else:
        raise AssertionError("Expected ProviderError")


def test_explicit_cloud_mode():
    router = ChatRouter(Settings(cloud_api_key="test-key"))
    router.local = FakeLocal(error=AssertionError("local should not run"))
    router.cloud = FakeCloud("cloud answer")
    result = router.chat([], preference="cloud")
    assert result.provider == "cloud"
