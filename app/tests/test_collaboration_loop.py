from types import MethodType

from app.contracts import AgentContext
from app.orchestrator.collaboration_loop import CollaborationLoop


def test_collaboration_passes_first_iteration() -> None:
    loop = CollaborationLoop(threshold=80, max_iterations=3)
    loop.router.generate_from_structured = lambda **_: "ok"
    context = AgentContext(request_id="r1", project_id="p1", objective="Build architecture")

    result = loop.run(context)

    assert result.passed is True
    assert result.iterations == 1
    assert result.score >= 80


def test_collaboration_fails_then_passes() -> None:
    loop = CollaborationLoop(threshold=80, max_iterations=3)
    loop.router.generate_from_structured = lambda **_: "ok"
    context = AgentContext(request_id="r2", project_id="p2", objective="Build architecture")

    call_count = {"n": 0}

    def fake_score(self, _context):
        call_count["n"] += 1
        return 70 if call_count["n"] == 1 else 85

    loop.evaluator._score = MethodType(fake_score, loop.evaluator)

    result = loop.run(context)

    assert result.passed is True
    assert result.iterations == 2
    assert result.score == 85


def test_collaboration_stops_on_max_iterations() -> None:
    loop = CollaborationLoop(threshold=90, max_iterations=3)
    loop.router.generate_from_structured = lambda **_: "ok"
    context = AgentContext(request_id="r3", project_id="p3", objective="Build architecture")

    def fake_score(self, _context):
        return 50

    loop.evaluator._score = MethodType(fake_score, loop.evaluator)

    result = loop.run(context)

    assert result.passed is False
    assert result.iterations == 3
    assert result.score == 50
