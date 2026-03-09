from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class ModelTaskType(str, Enum):
    ARCHITECTURE = "architecture"
    PLANNING = "planning"
    EVALUATION = "evaluation"
    CODEGEN = "codegen"
    TEMPLATE = "template"


class AgentIdentity(BaseModel):
    name: str
    role: str


class AgentContext(BaseModel):
    request_id: str
    project_id: str | None = None
    objective: str
    constraints: dict[str, Any] = Field(default_factory=dict)
    iteration: int = 1
    max_iterations: int = 3
    shared_memory: dict[str, Any] = Field(default_factory=dict)
    artifacts: dict[str, Any] = Field(default_factory=dict)
    feedback: list[str] = Field(default_factory=list)


class AgentResult(BaseModel):
    agent: AgentIdentity
    summary: str
    artifacts: dict[str, Any] = Field(default_factory=dict)
    decisions: list[str] = Field(default_factory=list)
    issues: list[str] = Field(default_factory=list)
    next_actions: list[str] = Field(default_factory=list)


class EvaluationResult(BaseModel):
    score: int
    threshold: int
    passed: bool
    feedback: list[str] = Field(default_factory=list)
    improvement_tasks: list[str] = Field(default_factory=list)


class CollaborationRunResult(BaseModel):
    request_id: str
    project_id: str | None = None
    iterations: int
    passed: bool
    score: int
    threshold: int
    results: list[AgentResult] = Field(default_factory=list)
    evaluation: EvaluationResult


class TaskRequest(BaseModel):
    task_type: str
    project_id: str | None = None
    payload: dict[str, Any] = Field(default_factory=dict)


class ProjectRequest(BaseModel):
    name: str
    description: str
    backend_stack: str = "FastAPI"
    frontend_stack: str = "Next.js"
    constraints: dict[str, Any] = Field(default_factory=dict)


class StatusResponse(BaseModel):
    task_id: str
    state: str
    progress: int = 0
    score: int | None = None
    errors: list[str] = Field(default_factory=list)


class MemoryItem(BaseModel):
    id: str
    project_id: str
    kind: str
    content: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class MemoryResponse(BaseModel):
    project_id: str
    items: list[MemoryItem] = Field(default_factory=list)
