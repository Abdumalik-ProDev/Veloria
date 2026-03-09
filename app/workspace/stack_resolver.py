from __future__ import annotations

from typing import Any


BACKEND_STACK_PROFILES: dict[str, dict[str, Any]] = {
    "FastAPI": {
        "language": "Python",
        "runtime": "ASGI",
        "strengths": ["rapid API development", "great typing support", "async-ready"],
    },
    "Spring Boot": {
        "language": "Java",
        "runtime": "JVM",
        "strengths": ["enterprise architecture", "mature ecosystem", "strong security tooling"],
    },
    "Gin": {
        "language": "Go",
        "runtime": "native",
        "strengths": ["high throughput", "simple deployment", "small runtime footprint"],
    },
    "Actix Web": {
        "language": "Rust",
        "runtime": "native",
        "strengths": ["low latency", "memory safety", "high concurrency"],
    },
    "Django": {
        "language": "Python",
        "runtime": "WSGI/ASGI",
        "strengths": ["batteries included", "admin tooling", "mature auth patterns"],
    },
    "NestJS": {
        "language": "TypeScript",
        "runtime": "Node.js",
        "strengths": ["modular architecture", "developer productivity", "typed APIs"],
    },
}

FRONTEND_STACK_PROFILES: dict[str, dict[str, Any]] = {
    "Next.js": {
        "language": "TypeScript/JavaScript",
        "style": "React full-stack",
    },
    "React": {
        "language": "TypeScript/JavaScript",
        "style": "SPA",
    },
    "Vue": {
        "language": "TypeScript/JavaScript",
        "style": "component-driven",
    },
    "SvelteKit": {
        "language": "TypeScript/JavaScript",
        "style": "compiler-first",
    },
}

_BACKEND_ALIASES = {
    "fastapi": "FastAPI",
    "python": "FastAPI",
    "spring": "Spring Boot",
    "springboot": "Spring Boot",
    "spring-boot": "Spring Boot",
    "java": "Spring Boot",
    "gin": "Gin",
    "go": "Gin",
    "golang": "Gin",
    "actix": "Actix Web",
    "actix-web": "Actix Web",
    "rust": "Actix Web",
    "django": "Django",
    "nestjs": "NestJS",
    "nest": "NestJS",
}

_FRONTEND_ALIASES = {
    "next": "Next.js",
    "nextjs": "Next.js",
    "next.js": "Next.js",
    "react": "React",
    "vite": "React",
    "vue": "Vue",
    "nuxt": "Vue",
    "svelte": "SvelteKit",
    "sveltekit": "SvelteKit",
}


def _tokenize(value: str) -> list[str]:
    normalized = (
        value.strip()
        .lower()
        .replace("/", " ")
        .replace(",", " ")
        .replace("(", " ")
        .replace(")", " ")
    )
    return [token for token in normalized.split() if token]


def _resolve_from_aliases(value: str | None, aliases: dict[str, str], default: str) -> str:
    if not value:
        return default
    for token in _tokenize(value):
        if token in aliases:
            return aliases[token]

    lowered = value.strip().lower()
    for alias, canonical in aliases.items():
        if alias in lowered:
            return canonical
    return default


def resolve_backend_stack(value: str | None, objective: str | None = None, default: str = "FastAPI") -> str:
    primary = _resolve_from_aliases(value, _BACKEND_ALIASES, default)
    if primary != default or not objective:
        return primary

    objective_choice = _resolve_from_aliases(objective, _BACKEND_ALIASES, default)
    return objective_choice


def resolve_frontend_stack(value: str | None, objective: str | None = None, default: str = "Next.js") -> str:
    primary = _resolve_from_aliases(value, _FRONTEND_ALIASES, default)
    if primary != default or not objective:
        return primary

    objective_choice = _resolve_from_aliases(objective, _FRONTEND_ALIASES, default)
    return objective_choice
