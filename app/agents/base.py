from __future__ import annotations

from abc import ABC, abstractmethod

from app.contracts import AgentContext, AgentIdentity, AgentResult
from app.orchestrator.router import ModelRouter


class Agent(ABC):
    name: str
    role: str

    @property
    def identity(self) -> AgentIdentity:
        return AgentIdentity(name=self.name, role=self.role)

    @abstractmethod
    def run(self, context: AgentContext, router: ModelRouter) -> AgentResult:
        raise NotImplementedError
