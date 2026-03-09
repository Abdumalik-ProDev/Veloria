from __future__ import annotations

from typing import Any

import httpx


class MCPClient:
    def __init__(self, base_url: str | None) -> None:
        self.base_url = (base_url or "").rstrip("/")

    def call(self, method: str, params: dict[str, Any]) -> dict[str, Any]:
        if not self.base_url:
            return {
                "ok": False,
                "error": "MCP base URL is not configured",
                "method": method,
                "params": params,
            }

        payload = {
            "jsonrpc": "2.0",
            "id": "veloria",
            "method": method,
            "params": params,
        }

        try:
            with httpx.Client(timeout=30.0) as client:
                response = client.post(self.base_url, json=payload)
                response.raise_for_status()
                body = response.json()
                if "error" in body:
                    return {"ok": False, "error": body["error"]}
                return {"ok": True, "result": body.get("result")}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc)}
