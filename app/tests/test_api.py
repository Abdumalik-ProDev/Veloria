import json

import app.api.server as server
from app.contracts import ProjectRequest, TaskRequest


class _DummyTask:
    def __init__(self, task_id: str):
        self.id = task_id


def test_post_task(monkeypatch) -> None:
    monkeypatch.setattr(server, "enqueue_run_agent_task", lambda payload: _DummyTask("task-123"))
    response = server.create_task(
        TaskRequest(task_type="run_agent_task", project_id="p1", payload={"objective": "x"})
    )

    assert response.status_code == 200
    assert json.loads(response.body)["task_id"] == "task-123"


def test_post_project(monkeypatch) -> None:
    monkeypatch.setattr(server, "enqueue_generate_project", lambda payload: _DummyTask("project-123"))
    response = server.create_project(
        ProjectRequest(
            name="my_project",
            description="build it",
            backend_stack="FastAPI",
            frontend_stack="Next.js",
        )
    )

    assert response.status_code == 200
    assert json.loads(response.body)["task_id"] == "project-123"


def test_get_status(monkeypatch) -> None:
    class DummyResult:
        state = "SUCCESS"
        result = {"collaboration": {"score": 88}}

    monkeypatch.setattr(server, "AsyncResult", lambda task_id, app=None: DummyResult())
    response = server.get_status(task_id="abc")
    assert response.state == "SUCCESS"
    assert response.score == 88


def test_get_memory_query(monkeypatch) -> None:
    class DummyMemory:
        def query(self, project_id, query_text, top_k=5):
            return [
                {
                    "id": "1",
                    "project_id": project_id,
                    "kind": "architecture",
                    "content": "ctx",
                    "metadata": {},
                }
            ]

        def list_project_memory(self, project_id, limit=5):
            return []

    monkeypatch.setattr(server, "ProjectMemory", DummyMemory)
    response = server.get_memory(project_id="p1", query="architecture", top_k=5)
    assert response.project_id == "p1"
    assert len(response.items) == 1
