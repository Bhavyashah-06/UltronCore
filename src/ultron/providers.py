"""Small HTTP clients for Ollama and OpenAI-compatible chat APIs."""

from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class ProviderError(RuntimeError):
    """Raised when an AI provider cannot return a valid response."""


def _post_json(url: str, payload: dict, headers: dict[str, str], timeout: float) -> dict:
    body = json.dumps(payload).encode("utf-8")
    request = Request(url, data=body, headers={"Content-Type": "application/json", **headers})
    try:
        with urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:500]
        raise ProviderError(f"Provider returned HTTP {exc.code}: {detail}") from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise ProviderError(f"Could not reach AI provider: {exc}") from exc
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ProviderError("AI provider returned invalid JSON.") from exc


class OllamaProvider:
    def __init__(self, base_url: str, model: str, timeout: float = 90.0):
        self.url = f"{base_url.rstrip('/')}/api/chat"
        self.model = model
        self.timeout = timeout

    def chat(self, messages: list[dict[str, str]]) -> str:
        data = _post_json(
            self.url,
            {"model": self.model, "messages": messages, "stream": False},
            {},
            self.timeout,
        )
        try:
            content = data["message"]["content"]
        except (KeyError, TypeError) as exc:
            raise ProviderError("Ollama response did not contain message content.") from exc
        if not isinstance(content, str) or not content.strip():
            raise ProviderError("Ollama returned an empty response.")
        return content.strip()


class CloudProvider:
    def __init__(self, base_url: str, api_key: str, model: str, timeout: float = 90.0):
        self.url = f"{base_url.rstrip('/')}/chat/completions"
        self.api_key = api_key
        self.model = model
        self.timeout = timeout

    def chat(self, messages: list[dict[str, str]]) -> str:
        if not self.api_key:
            raise ProviderError("Cloud provider is selected but ULTRON_CLOUD_API_KEY is empty.")
        data = _post_json(
            self.url,
            {"model": self.model, "messages": messages, "stream": False},
            {"Authorization": f"Bearer {self.api_key}"},
            self.timeout,
        )
        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderError("Cloud response did not contain message content.") from exc
        if not isinstance(content, str) or not content.strip():
            raise ProviderError("Cloud provider returned an empty response.")
        return content.strip()
