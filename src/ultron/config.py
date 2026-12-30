"""Application configuration with optional .env loading."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _load_env_file(path: Path = Path(".env")) -> None:
    """Load simple KEY=VALUE entries without overriding real environment variables."""
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


@dataclass(frozen=True, slots=True)
class Settings:
    provider: str = "auto"
    ollama_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen2.5:3b"
    cloud_base_url: str = "https://api.openai.com/v1"
    cloud_api_key: str = ""
    cloud_model: str = "gpt-4o-mini"
    database_path: str = "data/ultron.db"
    host: str = "127.0.0.1"
    port: int = 8000

    @classmethod
    def from_env(cls, load_file: bool = True) -> "Settings":
        if load_file:
            _load_env_file()
        provider = os.getenv("ULTRON_PROVIDER", "auto").lower().strip()
        if provider not in {"auto", "local", "cloud"}:
            raise ValueError("ULTRON_PROVIDER must be auto, local, or cloud")
        return cls(
            provider=provider,
            ollama_url=os.getenv("ULTRON_OLLAMA_URL", cls.ollama_url).rstrip("/"),
            ollama_model=os.getenv("ULTRON_OLLAMA_MODEL", cls.ollama_model),
            cloud_base_url=os.getenv("ULTRON_CLOUD_BASE_URL", cls.cloud_base_url).rstrip("/"),
            cloud_api_key=os.getenv("ULTRON_CLOUD_API_KEY", ""),
            cloud_model=os.getenv("ULTRON_CLOUD_MODEL", cls.cloud_model),
            database_path=os.getenv("ULTRON_DATABASE_PATH", cls.database_path),
            host=os.getenv("ULTRON_HOST", cls.host),
            port=int(os.getenv("ULTRON_PORT", str(cls.port))),
        )
