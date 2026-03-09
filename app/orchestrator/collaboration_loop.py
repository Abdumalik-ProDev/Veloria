from __future__ import annotations

from typing import Iterable

from app.agents.anna import AnnaAgent
from app.agents.evaluator import EvaluatorAgent
from app.agents.marybeth import MaryBethAgent
from app.agents.sadie import SadieAgent
from app.agents.selene import SeleneAgent
from app.contracts import AgentContext, AgentResult, CollaborationRunResult, EvaluationResult
from app.orchestrator.router import ModelRouter


class CollaborationLoop:
    def __init__(self, threshold: int = 80, max_iterations: int = 3) -> None:
        self.threshold = threshold
        self.max_iterations = max_iterations
        self.router = ModelRouter()

        self.selene = SeleneAgent()
        self.sadie = SadieAgent()
        self.anna = AnnaAgent()
        self.marybeth = MaryBethAgent()
        self.evaluator = EvaluatorAgent()

    def run(self, context: AgentContext) -> CollaborationRunResult:
        context.constraints.setdefault("threshold", self.threshold)
        context.max_iterations = self.max_iterations

        all_results: list[AgentResult] = []
        final_eval = EvaluationResult(score=0, threshold=self.threshold, passed=False)

        for i in range(1, self.max_iterations + 1):
            context.iteration = i
            iteration_results = self._run_iteration(context)
            all_results.extend(iteration_results)

            eval_result = iteration_results[-1]
            eval_payload = eval_result.artifacts.get("evaluation", {})
            final_eval = EvaluationResult.model_validate(eval_payload)

            if final_eval.passed:
                return CollaborationRunResult(
                    request_id=context.request_id,
                    project_id=context.project_id,
                    iterations=i,
                    passed=True,
                    score=final_eval.score,
                    threshold=final_eval.threshold,
                    results=all_results,
                    evaluation=final_eval,
                )

            context.feedback = final_eval.feedback + final_eval.improvement_tasks

        return CollaborationRunResult(
            request_id=context.request_id,
            project_id=context.project_id,
            iterations=self.max_iterations,
            passed=False,
            score=final_eval.score,
            threshold=final_eval.threshold,
            results=all_results,
            evaluation=final_eval,
        )

    def _run_iteration(self, context: AgentContext) -> list[AgentResult]:
        sequence: Iterable = [self.selene, self.sadie, self.anna, self.marybeth, self.evaluator]
        results: list[AgentResult] = []
        for agent in sequence:
            result = agent.run(context, self.router)
            context.artifacts.update(result.artifacts)
            context.shared_memory[agent.name] = {
                "summary": result.summary,
                "decisions": result.decisions,
                "issues": result.issues,
            }
            results.append(result)
        return results
