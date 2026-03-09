from __future__ import annotations

from typing import Any

import httpx


class WebSearchTool:
    """Minimal external search adapter with pluggable endpoint.

    If no endpoint is configured or request fails, returns deterministic empty result.
    """

    def __init__(self, endpoint: str | None = None) -> None:
        self.endpoint = endpoint

    def search(self, query: str) -> list[dict[str, Any]]:
        if not self.endpoint:
            return []
        try:
            with httpx.Client(timeout=10.0) as client:
                response = client.get(self.endpoint, params={"q": query})
                response.raise_for_status()
                body = response.json()
                if isinstance(body, list):
                    return body
                if isinstance(body, dict):
                    return body.get("results", [])
        except Exception:  # noqa: BLE001
            return []
        return []
