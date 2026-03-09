from __future__ import annotations

from app.agents.base import Agent
from app.agents.prompt_library import SADIE_SYSTEM_PROMPT
from app.contracts import AgentContext, AgentResult, ModelTaskType
from app.orchestrator.router import ModelRouter
from app.workspace.stack_resolver import BACKEND_STACK_PROFILES, resolve_backend_stack


class SadieAgent(Agent):
    name = "Sadie"
    role = "Backend Software Engineer"

    def run(self, context: AgentContext, router: ModelRouter) -> AgentResult:
        architecture = context.artifacts.get("architecture", {})
        backend_stack = architecture.get("backend_selected") or resolve_backend_stack(
            context.constraints.get("backend_stack"),
            objective=context.objective,
        )
        backend_profile = BACKEND_STACK_PROFILES.get(backend_stack, {})

        payload = {
            "agent": self.name,
            "project": context.project_id,
            "objective": context.objective,
            "architecture": architecture,
            "iteration": context.iteration,
            "selected_backend_stack": backend_stack,
            "supported_backend_frameworks": list(BACKEND_STACK_PROFILES.keys()),
            "quality_focus": ["security", "performance", "reliability", "operability"],
        }
        output = router.generate_from_structured(
            task_type=ModelTaskType.CODEGEN,
            structured_payload=payload,
            system_prompt=SADIE_SYSTEM_PROMPT,
        )
        backend_plan = {
            "framework": backend_stack,
            "language": backend_profile.get("language", "unknown"),
            "runtime": backend_profile.get("runtime", "unknown"),
            "strengths": backend_profile.get("strengths", []),
            "datastores": ["PostgreSQL", "Redis", "ChromaDB"],
            "infrastructure": ["Docker", "Celery", "Git automation"],
            "quality_gates": ["security review", "load baseline", "API contract checks"],
            "llm_output": output,
        }
        return AgentResult(
            agent=self.identity,
            summary="Produced backend and infrastructure generation plan.",
            artifacts={"backend_plan": backend_plan},
            decisions=[
                f"Use backend framework: {backend_stack}",
                "Support FastAPI/Spring Boot/Gin/Actix Web plus extended stack options",
                "Use Celery with Redis",
                "Use local-first Docker deployment",
            ],
            next_actions=["Anna generates frontend architecture", "MaryBeth formats outputs"],
        )
