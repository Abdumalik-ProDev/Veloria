from __future__ import annotations

from app.agents.base import Agent
from app.contracts import AgentContext, AgentResult, ModelTaskType
from app.orchestrator.router import ModelRouter


class MaryBethAgent(Agent):
    name = "MaryBeth"
    role = "Prompt Engineer and documentation specialist"

    def run(self, context: AgentContext, router: ModelRouter) -> AgentResult:
        payload = {
            "agent": self.name,
            "objective": context.objective,
            "artifacts": context.artifacts,
            "feedback": context.feedback,
            "iteration": context.iteration,
        }
        output = router.generate_from_structured(
            task_type=ModelTaskType.TEMPLATE,
            structured_payload=payload,
            system_prompt=(
                "You are MaryBeth. Refine prompts, generate concise documentation, and improve output clarity."
            ),
        )
        docs = {
            "overview": "Veloria agent outputs were normalized into consistent developer-ready documents.",
            "prompt_notes": [
                "Use TOON serialization for structured context",
                "Keep agent outputs concise and testable",
                "Include deterministic fallback behavior",
            ],
            "llm_output": output,
        }
        return AgentResult(
            agent=self.identity,
            summary="Produced prompt and documentation refinements.",
            artifacts={"documentation": docs},
            decisions=["Normalize output format for all agents", "Document fallback policies"],
            next_actions=["Evaluator scores overall quality"],
        )
