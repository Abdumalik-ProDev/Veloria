from __future__ import annotations

from app.mcp.mcp_client import MCPClient


class StitchMCP:
    def __init__(self, base_url: str | None) -> None:
        self.client = MCPClient(base_url)

    def generate_ui_from_design(self, prompt: str) -> dict:
        return self.client.call("generate_ui_from_design", {"prompt": prompt})

    def convert_figma_to_code(self, design_ref: str, framework: str = "nextjs") -> dict:
        return self.client.call("convert_figma_to_code", {"design_ref": design_ref, "framework": framework})

    def retrieve_design_tokens(self, design_ref: str) -> dict:
        return self.client.call("retrieve_design_tokens", {"design_ref": design_ref})
