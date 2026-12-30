"""Command-line entry point."""

from __future__ import annotations

import uvicorn

from ultron.config import Settings


def main() -> None:
    settings = Settings.from_env()
    uvicorn.run("ultron.api:app", host=settings.host, port=settings.port, reload=False)
