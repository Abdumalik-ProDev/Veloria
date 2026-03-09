from __future__ import annotations

from pathlib import Path
from typing import Any

from celery import Celery

from app.config.settings import get_settings
from app.contracts import AgentContext, ProjectRequest, TaskRequest
from app.memory.project_memory import ProjectMemory
from app.orchestrator.collaboration_loop import CollaborationLoop
from app.orchestrator.planner import PlanningEngine
from app.workspace.project_builder import ProjectBuilder
from app.workspace.stack_resolver import resolve_backend_stack, resolve_frontend_stack

settings = get_settings()

celery_app = Celery("veloria", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
)


@celery_app.task(name="generate_project")
def generate_project(project_payload: dict[str, Any]) -> dict[str, Any]:
    request = ProjectRequest.model_validate(project_payload)
    builder = ProjectBuilder(workspace_root=settings.workspace_root)
    workspace_result = builder.build(request)

    context = PlanningEngine().create_context(request)
    backend_stack = resolve_backend_stack(request.backend_stack, objective=request.description)
    frontend_stack = resolve_frontend_stack(request.frontend_stack, objective=request.description)
    context.constraints = {
        **request.constraints,
        "threshold": settings.evaluator_threshold,
        "backend_stack": backend_stack,
        "frontend_stack": frontend_stack,
    }
    loop = CollaborationLoop(
        threshold=settings.evaluator_threshold,
        max_iterations=settings.evaluator_max_iterations,
    )
    loop_result = loop.run(context)

    memory_error = None
    try:
        memory = ProjectMemory()
        memory.index(
            request.name,
            [
                {
                    "kind": "architecture",
                    "content": str(loop_result.evaluation.model_dump()),
                    "metadata": {"score": loop_result.score, "passed": loop_result.passed},
                }
            ],
        )
    except Exception as exc:  # noqa: BLE001
        memory_error = str(exc)

    result = {
        "workspace": workspace_result,
        "collaboration": loop_result.model_dump(),
    }
    if memory_error:
        result["memory_error"] = memory_error
    return result


@celery_app.task(name="run_agent_task")
def run_agent_task(task_payload: dict[str, Any]) -> dict[str, Any]:
    request = TaskRequest.model_validate(task_payload)
    context = AgentContext(
        request_id=f"task-{request.task_type}",
        project_id=request.project_id,
        objective=request.payload.get("objective", request.task_type),
        constraints={
            "threshold": settings.evaluator_threshold,
            "backend_stack": resolve_backend_stack(
                request.payload.get("backend_stack"),
                objective=request.payload.get("objective", request.task_type),
            ),
            "frontend_stack": resolve_frontend_stack(
                request.payload.get("frontend_stack"),
                objective=request.payload.get("objective", request.task_type),
            ),
        },
    )
    loop = CollaborationLoop(
        threshold=settings.evaluator_threshold,
        max_iterations=settings.evaluator_max_iterations,
    )
    result = loop.run(context)
    return result.model_dump()


@celery_app.task(name="index_memory")
def index_memory(project_id: str, items: list[dict[str, Any]]) -> dict[str, Any]:
    memory = ProjectMemory()
    ids = memory.index(project_id, items)
    return {"project_id": project_id, "indexed": len(ids), "ids": ids}


@celery_app.task(name="analyze_repository")
def analyze_repository(path: str) -> dict[str, Any]:
    root = Path(path)
    if not root.exists():
        return {"path": path, "exists": False}

    files = [str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()]
    code_files = [f for f in files if f.endswith((".py", ".ts", ".tsx", ".js", ".jsx"))]
    return {
        "path": path,
        "exists": True,
        "file_count": len(files),
        "code_file_count": len(code_files),
        "sample_files": files[:20],
    }
