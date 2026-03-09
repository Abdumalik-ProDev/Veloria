from __future__ import annotations

import argparse
import json

import uvicorn

from app.config.settings import get_settings
from app.contracts import AgentContext
from app.orchestrator.collaboration_loop import CollaborationLoop


def run_api(host: str, port: int) -> None:
    uvicorn.run("app.api.server:app", host=host, port=port, reload=False)


def run_collaboration(objective: str, project_id: str) -> None:
    settings = get_settings()
    context = AgentContext(
        request_id=f"manual-{project_id}",
        project_id=project_id,
        objective=objective,
        constraints={"threshold": settings.evaluator_threshold},
    )
    loop = CollaborationLoop(
        threshold=settings.evaluator_threshold,
        max_iterations=settings.evaluator_max_iterations,
    )
    result = loop.run(context)
    print(json.dumps(result.model_dump(), indent=2))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Veloria v3")
    sub = parser.add_subparsers(dest="command", required=True)

    api_parser = sub.add_parser("api", help="Run FastAPI server")
    api_parser.add_argument("--host", default=get_settings().api_host)
    api_parser.add_argument("--port", type=int, default=get_settings().api_port)

    loop_parser = sub.add_parser("run-loop", help="Run collaboration loop once")
    loop_parser.add_argument("--objective", required=True)
    loop_parser.add_argument("--project-id", default="demo-project")

    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.command == "api":
        run_api(args.host, args.port)
    elif args.command == "run-loop":
        run_collaboration(args.objective, args.project_id)


if __name__ == "__main__":
    main()
