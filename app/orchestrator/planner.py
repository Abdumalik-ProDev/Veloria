from __future__ import annotations

import uuid

from app.contracts import AgentContext, ProjectRequest
from app.workspace.stack_resolver import resolve_backend_stack, resolve_frontend_stack


class PlanningEngine:
    """Builds initial run context for the collaboration loop."""

    def create_context(self, request: ProjectRequest) -> AgentContext:
        backend_stack = resolve_backend_stack(request.backend_stack, objective=request.description)
        frontend_stack = resolve_frontend_stack(request.frontend_stack, objective=request.description)
        return AgentContext(
            request_id=str(uuid.uuid4()),
            project_id=request.name,
            objective=request.description,
            constraints={**request.constraints, "backend_stack": backend_stack, "frontend_stack": frontend_stack},
        )
