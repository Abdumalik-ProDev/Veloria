from __future__ import annotations

from app.mcp.mcp_client import MCPClient


class PencilMCP:
    def __init__(self, base_url: str | None) -> None:
        self.client = MCPClient(base_url)

    def generate_ui_from_design(self, document_id: str, node_id: str | None = None) -> dict:
        return self.client.call("generate_ui_from_design", {"document_id": document_id, "node_id": node_id})

    def convert_figma_to_code(self, document_id: str, framework: str = "nextjs") -> dict:
        return self.client.call("convert_figma_to_code", {"document_id": document_id, "framework": framework})

    def retrieve_design_tokens(self, document_id: str) -> dict:
        return self.client.call("retrieve_design_tokens", {"document_id": document_id})
