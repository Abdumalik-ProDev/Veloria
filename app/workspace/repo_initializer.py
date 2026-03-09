from __future__ import annotations

from app.tools.git_tools import GitTools


class RepoInitializer:
    def __init__(self) -> None:
        self.git = GitTools()

    def initialize(self, path: str) -> dict[str, str]:
        repo_path = self.git.init_repo(path)
        commit_msg = self.git.generate_commit_message(path)
        commit_hash = self.git.auto_commit(path, commit_msg)
        return {
            "repo_path": repo_path,
            "initial_commit": commit_hash,
            "message": commit_msg,
        }
