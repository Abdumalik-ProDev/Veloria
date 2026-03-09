from __future__ import annotations

import os
from pathlib import Path

from git import Actor, Repo


class GitTools:
    def init_repo(self, path: str) -> str:
        repo_path = Path(path)
        repo_path.mkdir(parents=True, exist_ok=True)
        repo = Repo.init(repo_path)
        return str(repo.working_tree_dir)

    def create_branch(self, path: str, branch_name: str) -> str:
        repo = Repo(path)
        repo.git.checkout("-b", branch_name)
        return branch_name

    def auto_commit(self, path: str, message: str) -> str:
        repo = Repo(path)
        repo.git.add(A=True)
        if not repo.is_dirty(untracked_files=True):
            return "no_changes"
        author_name = os.getenv("GIT_AUTHOR", "Veloria")
        author_email = os.getenv("GIT_AUTHOR_EMAIL", "veloria@local")
        actor = Actor(author_name, author_email)
        commit = repo.index.commit(message, author=actor, committer=actor)
        return commit.hexsha

    def diff_summary(self, path: str) -> str:
        repo = Repo(path)
        return repo.git.diff("--stat")

    def generate_commit_message(self, path: str) -> str:
        summary = self.diff_summary(path)
        summary = summary.strip() or "no file changes"
        return f"Veloria auto-commit: {summary.splitlines()[0]}"
