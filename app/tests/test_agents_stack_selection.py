from app.agents.anna import AnnaAgent
from app.agents.sadie import SadieAgent
from app.contracts import AgentContext


class _FakeRouter:
    def generate_from_structured(self, **kwargs):
        return "ok"


def test_sadie_uses_architecture_selected_backend() -> None:
    context = AgentContext(
        request_id="r1",
        project_id="p1",
        objective="Build service",
        constraints={"backend_stack": "FastAPI"},
        artifacts={"architecture": {"backend_selected": "Spring Boot"}},
    )
    result = SadieAgent().run(context, _FakeRouter())
    assert result.artifacts["backend_plan"]["framework"] == "Spring Boot"


def test_anna_uses_constraint_frontend_stack() -> None:
    context = AgentContext(
        request_id="r2",
        project_id="p2",
        objective="Build frontend",
        constraints={"frontend_stack": "React"},
        artifacts={},
    )
    result = AnnaAgent().run(context, _FakeRouter())
    assert result.artifacts["ui_plan"]["framework"] == "React"
