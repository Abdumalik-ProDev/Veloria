from __future__ import annotations

from app.mcp.mcp_client import MCPClient


class FigmaMCP:
    def __init__(self, base_url: str | None) -> None:
        self.client = MCPClient(base_url)

    def generate_ui_from_design(self, file_id: str, screen_id: str | None = None) -> dict:
        return self.client.call("generate_ui_from_design", {"file_id": file_id, "screen_id": screen_id})

    def convert_figma_to_code(self, file_id: str, framework: str = "nextjs") -> dict:
        return self.client.call("convert_figma_to_code", {"file_id": file_id, "framework": framework})

    def retrieve_design_tokens(self, file_id: str) -> dict:
        return self.client.call("retrieve_design_tokens", {"file_id": file_id})
