from __future__ import annotations

from app.agents.base import Agent
from app.agents.prompt_library import SELENE_SYSTEM_PROMPT
from app.contracts import AgentContext, AgentResult, ModelTaskType
from app.orchestrator.router import ModelRouter
from app.workspace.stack_resolver import (
    BACKEND_STACK_PROFILES,
    FRONTEND_STACK_PROFILES,
    resolve_backend_stack,
    resolve_frontend_stack,
)


class SeleneAgent(Agent):
    name = "Selene"
    role = "Chief Architect and Orchestration Intelligence"

    def run(self, context: AgentContext, router: ModelRouter) -> AgentResult:
        backend_stack = resolve_backend_stack(
            context.constraints.get("backend_stack"),
            objective=context.objective,
        )
        frontend_stack = resolve_frontend_stack(
            context.constraints.get("frontend_stack"),
            objective=context.objective,
        )

        payload = {
            "agent": self.name,
            "objective": context.objective,
            "iteration": context.iteration,
            "constraints": context.constraints,
            "existing_artifacts": list(context.artifacts.keys()),
            "feedback": context.feedback,
            "backend_framework_catalog": list(BACKEND_STACK_PROFILES.keys()),
            "frontend_framework_catalog": list(FRONTEND_STACK_PROFILES.keys()),
            "selected_backend_stack": backend_stack,
            "selected_frontend_stack": frontend_stack,
        }
        output = router.generate_from_structured(
            task_type=ModelTaskType.ARCHITECTURE,
            structured_payload=payload,
            system_prompt=SELENE_SYSTEM_PROMPT,
        )
        architecture = {
            "system_layers": ["api", "orchestrator", "agents", "memory", "workspace", "queue", "tools"],
            "task_graph": [
                "plan_architecture",
                "generate_backend",
                "generate_ui",
                "generate_docs",
                "evaluate",
            ],
            "backend_selected": backend_stack,
            "frontend_selected": frontend_stack,
            "backend_profile": BACKEND_STACK_PROFILES.get(backend_stack, {}),
            "frontend_profile": FRONTEND_STACK_PROFILES.get(frontend_stack, {}),
            "llm_output": output,
        }
        return AgentResult(
            agent=self.identity,
            summary="Created architecture and execution plan.",
            artifacts={"architecture": architecture},
            decisions=[
                "Use clean modular architecture",
                "Use bounded evaluator loop",
                "Route architecture work to large model",
                f"Select backend stack: {backend_stack}",
                f"Select frontend stack: {frontend_stack}",
            ],
            next_actions=["Sadie generates backend services", "Anna generates UI architecture"],
        )
