from __future__ import annotations

from app.agents.base import Agent
from app.agents.prompt_library import ANNA_SYSTEM_PROMPT
from app.contracts import AgentContext, AgentResult, ModelTaskType
from app.orchestrator.router import ModelRouter
from app.workspace.stack_resolver import FRONTEND_STACK_PROFILES, resolve_frontend_stack


class AnnaAgent(Agent):
    name = "Anna"
    role = "Frontend Software Engineer"

    def run(self, context: AgentContext, router: ModelRouter) -> AgentResult:
        architecture = context.artifacts.get("architecture", {})
        frontend_stack = architecture.get("frontend_selected") or resolve_frontend_stack(
            context.constraints.get("frontend_stack"),
            objective=context.objective,
        )
        frontend_profile = FRONTEND_STACK_PROFILES.get(frontend_stack, {})

        payload = {
            "agent": self.name,
            "project": context.project_id,
            "objective": context.objective,
            "frontend_default": "Next.js",
            "selected_frontend_stack": frontend_stack,
            "constraints": context.constraints,
            "iteration": context.iteration,
            "supported_frontend_frameworks": list(FRONTEND_STACK_PROFILES.keys()),
        }
        output = router.generate_from_structured(
            task_type=ModelTaskType.CODEGEN,
            structured_payload=payload,
            system_prompt=ANNA_SYSTEM_PROMPT,
        )
        ui_plan = {
            "framework": frontend_stack,
            "profile": frontend_profile,
            "component_strategy": ["design tokens", "accessible primitives", "feature modules"],
            "accessibility": ["semantic HTML", "focus states", "keyboard navigation", "contrast validation"],
            "quality_gates": ["a11y lint pass", "responsive layout checks", "performance budget checks"],
            "llm_output": output,
        }
        return AgentResult(
            agent=self.identity,
            summary="Generated UI architecture and accessibility strategy.",
            artifacts={"ui_plan": ui_plan},
            decisions=[f"Use frontend framework: {frontend_stack}", "Embed accessibility checks in component design"],
            next_actions=["MaryBeth normalizes docs and prompts"],
        )
