from __future__ import annotations

import subprocess
from pathlib import Path


class CodeSearchTool:
    def search(self, pattern: str, root: str = ".") -> str:
        root_path = Path(root)
        if not root_path.exists():
            return ""
        proc = subprocess.run(
            ["rg", "--line-number", pattern, str(root_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        return proc.stdout.strip()
