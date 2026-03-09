from __future__ import annotations

from app.orchestrator.router import ModelRouter


class LocalEmbeddings:
    """Local embeddings adapter routed through configured model provider."""

    def __init__(self) -> None:
        self.router = ModelRouter()

    def embed(self, text: str) -> list[float]:
        return self.router.embed(text)
