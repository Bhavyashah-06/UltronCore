"""Hybrid local/cloud model selection."""

from __future__ import annotations

from dataclasses import dataclass

from ultron.config import Settings
from ultron.providers import CloudProvider, OllamaProvider, ProviderError


@dataclass(frozen=True, slots=True)
class ChatResult:
    reply: str
    provider: str


class ChatRouter:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.local = OllamaProvider(settings.ollama_url, settings.ollama_model)
        self.cloud = CloudProvider(
            settings.cloud_base_url, settings.cloud_api_key, settings.cloud_model
        )

    def chat(self, messages: list[dict[str, str]], preference: str | None = None) -> ChatResult:
        mode = (preference or self.settings.provider).lower()
        if mode not in {"auto", "local", "cloud"}:
            raise ValueError("provider must be auto, local, or cloud")
        if mode == "local":
            return ChatResult(self.local.chat(messages), "ollama")
        if mode == "cloud":
            return ChatResult(self.cloud.chat(messages), "cloud")
        try:
            return ChatResult(self.local.chat(messages), "ollama")
        except ProviderError as local_error:
            if not self.settings.cloud_api_key:
                raise ProviderError(
                    f"Local inference failed and cloud fallback is not configured: {local_error}"
                ) from local_error
            return ChatResult(self.cloud.chat(messages), "cloud")
