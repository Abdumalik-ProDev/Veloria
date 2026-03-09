from __future__ import annotations

from app.agents.base import Agent
from app.contracts import AgentContext, AgentResult, EvaluationResult, ModelTaskType
from app.orchestrator.router import ModelRouter


class EvaluatorAgent(Agent):
    name = "Evaluator"
    role = "Quality assurance agent"

    def run(self, context: AgentContext, router: ModelRouter) -> AgentResult:
        payload = {
            "agent": self.name,
            "objective": context.objective,
            "artifacts": list(context.artifacts.keys()),
            "feedback": context.feedback,
            "iteration": context.iteration,
            "max_iterations": context.max_iterations,
        }
        llm_output = router.generate_from_structured(
            task_type=ModelTaskType.EVALUATION,
            structured_payload=payload,
            system_prompt=(
                "You are an evaluator. Score quality 0-100 and recommend improvements in security, performance, and clarity."
            ),
        )

        score = self._score(context)
        threshold = int(context.constraints.get("threshold", 80))
        passed = score >= threshold

        feedback = []
        if "architecture" not in context.artifacts:
            feedback.append("Architecture artifact is missing.")
        if "backend_plan" not in context.artifacts:
            feedback.append("Backend plan is missing.")
        if "ui_plan" not in context.artifacts:
            feedback.append("UI plan is missing.")
        if "documentation" not in context.artifacts:
            feedback.append("Documentation artifact is missing.")

        if not feedback and not passed:
            feedback.append("Quality target not reached; refine security and implementation depth.")

        improvement_tasks = []
        if not passed:
            improvement_tasks = [
                "Harden security posture for generated services",
                "Improve optimization plan and system observability",
                "Clarify implementation steps and acceptance checks",
            ]

        evaluation = EvaluationResult(
            score=score,
            threshold=threshold,
            passed=passed,
            feedback=feedback,
            improvement_tasks=improvement_tasks,
        )

        return AgentResult(
            agent=self.identity,
            summary="Quality evaluation completed.",
            artifacts={
                "evaluation": evaluation.model_dump(),
                "llm_output": llm_output,
            },
            issues=feedback,
            next_actions=improvement_tasks,
        )

    def _score(self, context: AgentContext) -> int:
        score = 50
        expected = ["architecture", "backend_plan", "ui_plan", "documentation"]
        for key in expected:
            if key in context.artifacts:
                score += 10
        if context.feedback and context.iteration > 1:
            score += min(10, len(context.feedback) * 2)
        return max(0, min(100, score))
