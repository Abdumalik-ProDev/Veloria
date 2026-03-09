# Veloria v1

Veloria v1 is a local, Dockerized, multi-agent autonomous AI software engineering platform.

Local model runtimes: **Ollama** (default) or **vLLM** (configurable via `MODEL_PROVIDER`).

## Core Capabilities

- Multi-agent collaboration loop
- Autonomous project generation
- Workspace scaffolding engine
- Vector database memory (ChromaDB)
- MCP integrations (Figma, Pencil.dev, Google Stitch)
- Git automation (GitPython)
- Redis + Celery task queue processing
- Multi-step planning and evaluation loops
- FastAPI interface

## Agent System

- `Selene`: chief architecture + stack orchestration across FastAPI, Spring Boot, Gin, Actix Web, and more
- `Sadie`: backend software engineering across polyglot service frameworks
- `Anna`: frontend software engineering and UI architecture
- `MaryBeth`: prompt/documentation optimization
- `Evaluator`: scoring, QA feedback, and improvement tasks

Workflow:
```
          User
            │
            ▼
    CLI / API Interface
            │
            ▼
    Prompt Engineering (Mary Beth)
            │
            ▼
    Multi-Step Planner
            │
            ▼
        Task Queue
            │
            ▼
    Agent Collaboration Loop
    │
    ├─────────────┬────────────┬─┐
    ▼             ▼            ▼
    Selene        Sadie      Anna
    Architecture  Backend     UI
    │             │            │
    └─────┬───────┴──────┬───────┘
          ▼              ▼
    Workspace Engine   MCP Tools
                    │
                    ▼
              Git Integration
                    │
                    ▼
              Vector Memory
                    │
                    ▼
      Documentation + Evaluation
                    │
                    ▼
                  User
```

## Repository Layout

```text
veloria/
  app/
    agents/
    orchestrator/
    workspace/
    memory/
    tools/
    mcp/
    queue/
    serialization/
    api/
    config/
  main.py
```

## Dependency Management (`uv`)

```bash
uv sync
```

Equivalent dependency additions used in this project:

```bash
uv add fastapi
uv add chromadb
uv add redis
uv add celery
uv add gitpython
uv add pydantic
uv add httpx
uv add uvicorn
```

## Environment

```bash
cp .env.example .env
```

Required defaults:

- `VELORIA_MODEL_LARGE=qwen3.5:9b`
- `VELORIA_MODEL_SMALL=qwen3.5:4b`
- `VECTOR_DB=chromadb`
- `REDIS_URL=redis://redis:6379`
- `GIT_AUTHOR=Veloria`

To use vLLM instead of Ollama:

- `MODEL_PROVIDER=vllm`
- `VLLM_BASE_URL=http://localhost:8002`
- `VLLM_API_KEY=EMPTY`
- `MODEL_TIMEOUT_SECONDS=12`
- `MODEL_RETRIES=1`

## Run with Docker

```bash
docker compose up --build
```

```bash
Swagger UI: http://localhost:8001/docs
```

```bash
ReDoc: http://localhost:8001/redoc
```
```bash
OpenAPI JSON: http://localhost:8001/openapi.json
```

If host port `11434` is already in use, set `OLLAMA_HOST_PORT` in `.env` (default is `11435` in this repo).

Services:

- `veloria-core` (FastAPI)
- `veloria-worker` (Celery worker)
- `redis`
- `vector-db` (Chroma)
- `ollama`

Optional model pull:

```bash
docker exec -it veloria-ollama ollama pull qwen3.5:9b
docker exec -it veloria-ollama ollama pull qwen3.5:4b
```

## API

- `POST /task`
- `POST /project`
- `GET /status?task_id=...`
- `GET /memory?project_id=...&query=...`
- `GET /health`

Example project request:

```bash
curl -X POST http://localhost:8001/project \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my_project",
    "description": "Build a SaaS starter",
    "backend_stack": "FastAPI",
    "frontend_stack": "Next.js",
    "constraints": {"threshold": 80}
  }'
```

## TOON Serialization Example

Input structure:

```python
payload = {
  "project": "Veloria",
  "models": ["qwen3.5:9b", "qwen3.5:4b"],
  "agents": [
    {"name": "Selene", "role": "Architect"},
    {"name": "Sadie", "role": "Backend"},
    {"name": "Anna", "role": "UI"},
    {"name": "MaryBeth", "role": "Prompt"}
  ]
}
```

TOON output (`serialization/toon_encoder.py`):

```text
agents[4]{name,role}:
  Selene,Architect
  Sadie,Backend
  Anna,UI
  MaryBeth,Prompt
models[2]: qwen3.5:9b,qwen3.5:4b
project: Veloria
```

## Example Agent Workflow (CLI)

```bash
uv run python main.py run-loop \
  --project-id demo \
  --objective "Generate a full-stack project architecture"
```

## Example Workspace Generation

A generated project appears under:

```text
workspace/my_project/
  backend/
  frontend/
  docker/
  tests/
  docs/
```

with Git initialized and initial commit attempted automatically.

Frontend generation supports `Next.js` (default) and `React` (Vite-style scaffold) via `frontend_stack`.

Backend generation supports `FastAPI` (default), `Spring Boot`, `Gin`, and `Actix Web`, with additional routing awareness for `NextJS`.