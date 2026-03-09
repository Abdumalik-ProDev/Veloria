from app.workspace.stack_resolver import resolve_backend_stack, resolve_frontend_stack


def test_resolve_backend_stack_from_alias() -> None:
    assert resolve_backend_stack("spring") == "Spring Boot"
    assert resolve_backend_stack("go") == "Gin"
    assert resolve_backend_stack("actix-web") == "Actix Web"


def test_resolve_backend_stack_from_objective() -> None:
    assert resolve_backend_stack(None, objective="Need high-throughput go microservice") == "Gin"
    assert resolve_backend_stack(None, objective="Enterprise java APIs") == "Spring Boot"


def test_resolve_frontend_stack_aliases() -> None:
    assert resolve_frontend_stack("next") == "Next.js"
    assert resolve_frontend_stack("react vite") == "React"
    assert resolve_frontend_stack(None, objective="Build a vue dashboard") == "Vue"
