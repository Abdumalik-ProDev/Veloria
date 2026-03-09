from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from celery.result import AsyncResult

from app.config.settings import get_settings
from app.contracts import MemoryResponse, ProjectRequest, StatusResponse, TaskRequest
from app.memory.project_memory import ProjectMemory
from app.queue.task_queue import analyze_repository, celery_app, generate_project, index_memory, run_agent_task

settings = get_settings()
app = FastAPI(title=settings.app_name)


def enqueue_generate_project(payload: dict) -> Any:
    return generate_project.delay(payload)


def enqueue_run_agent_task(payload: dict) -> Any:
    return run_agent_task.delay(payload)


def enqueue_index_memory(project_id: str, items: list[dict]) -> Any:
    return index_memory.delay(project_id, items)


def enqueue_analyze_repository(path: str) -> Any:
    return analyze_repository.delay(path)


@app.post("/task")
def create_task(request: TaskRequest) -> JSONResponse:
    if request.task_type == "generate_project":
        task = enqueue_generate_project(request.payload)
    elif request.task_type == "index_memory":
        task = enqueue_index_memory(request.project_id or "default", request.payload.get("items", []))
    elif request.task_type == "analyze_repository":
        task = enqueue_analyze_repository(request.payload.get("path", "."))
    else:
        task = enqueue_run_agent_task(request.model_dump())
    return JSONResponse({"task_id": task.id, "state": "queued"})


@app.post("/project")
def create_project(request: ProjectRequest) -> JSONResponse:
    task = enqueue_generate_project(request.model_dump())
    return JSONResponse({"task_id": task.id, "state": "queued", "project": request.name})


@app.get("/status", response_model=StatusResponse)
def get_status(task_id: str = Query(..., description="Celery task id")) -> StatusResponse:
    async_result = AsyncResult(task_id, app=celery_app)
    state = async_result.state

    response = StatusResponse(task_id=task_id, state=state, progress=0)
    if state == "SUCCESS":
        payload = async_result.result or {}
        score = None
        if isinstance(payload, dict):
            collaboration = payload.get("collaboration", payload)
            score = collaboration.get("score") if isinstance(collaboration, dict) else None
        response.progress = 100
        response.score = score
    elif state == "FAILURE":
        response.errors = [str(async_result.result)]
    else:
        response.progress = 25
    return response


@app.get("/memory", response_model=MemoryResponse)
def get_memory(
    project_id: str = Query(...),
    query: str | None = Query(default=None),
    top_k: int = Query(default=5, ge=1, le=50),
) -> MemoryResponse:
    memory = ProjectMemory()
    try:
        if query:
            items = memory.query(project_id=project_id, query_text=query, top_k=top_k)
        else:
            items = memory.list_project_memory(project_id=project_id, limit=top_k)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=503, detail=f"Memory backend unavailable: {exc}") from exc

    return MemoryResponse(project_id=project_id, items=items)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}
