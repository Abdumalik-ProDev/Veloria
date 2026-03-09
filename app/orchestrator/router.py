from __future__ import annotations

import json
import time
from typing import Any

import httpx

from app.config.settings import get_settings
from app.contracts import ModelTaskType
from app.serialization.toon_encoder import to_toon


class OllamaClient:
    def __init__(self, base_url: str, timeout: float = 60.0, retries: int = 2) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.retries = retries

    def generate(self, model: str, prompt: str, system: str | None = None) -> str:
        payload: dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "stream": False,
        }
        if system:
            payload["system"] = system

        last_error: Exception | None = None
        for attempt in range(self.retries + 1):
            try:
                with httpx.Client(timeout=self.timeout) as client:
                    response = client.post(f"{self.base_url}/api/generate", json=payload)
                    response.raise_for_status()
                    return response.json().get("response", "")
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                if attempt < self.retries:
                    time.sleep(0.5 * (attempt + 1))

        raise RuntimeError(f"Ollama generation failed after retries: {last_error}")

    def embed(self, model: str, text: str) -> list[float]:
        payload = {
            "model": model,
            "input": text,
        }
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(f"{self.base_url}/api/embeddings", json=payload)
            response.raise_for_status()
            body = response.json()
            embeddings = body.get("embeddings")
            if isinstance(embeddings, list) and embeddings and isinstance(embeddings[0], list):
                return embeddings[0]
            if isinstance(body.get("embedding"), list):
                return body["embedding"]
            raise RuntimeError("Unexpected embeddings response format")


class VLLMClient:
    def __init__(self, base_url: str, api_key: str = "EMPTY", timeout: float = 60.0, retries: int = 2) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout
        self.retries = retries

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.api_key}"}

    def generate(self, model: str, prompt: str, system: str | None = None) -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "temperature": 0.2,
        }

        last_error: Exception | None = None
        for attempt in range(self.retries + 1):
            try:
                with httpx.Client(timeout=self.timeout) as client:
                    response = client.post(
                        f"{self.base_url}/v1/chat/completions",
                        json=payload,
                        headers=self._headers(),
                    )
                    response.raise_for_status()
                    body = response.json()
                    choices = body.get("choices", [])
                    if choices:
                        return choices[0].get("message", {}).get("content", "")
                    return ""
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                if attempt < self.retries:
                    time.sleep(0.5 * (attempt + 1))

        raise RuntimeError(f"vLLM generation failed after retries: {last_error}")

    def embed(self, model: str, text: str) -> list[float]:
        payload: dict[str, Any] = {
            "model": model,
            "input": text,
        }
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(
                f"{self.base_url}/v1/embeddings",
                json=payload,
                headers=self._headers(),
            )
            response.raise_for_status()
            body = response.json()
            data = body.get("data", [])
            if data:
                embedding = data[0].get("embedding")
                if isinstance(embedding, list):
                    return embedding
            raise RuntimeError("Unexpected vLLM embeddings response format")


class ModelRouter:
    def __init__(self) -> None:
        settings = get_settings()
        self.settings = settings
        self.ollama = OllamaClient(
            base_url=settings.ollama_base_url,
            timeout=settings.model_timeout_seconds,
            retries=settings.model_retries,
        )
        self.vllm = VLLMClient(
            base_url=settings.vllm_base_url,
            api_key=settings.vllm_api_key,
            timeout=settings.model_timeout_seconds,
            retries=settings.model_retries,
        )

    def pick_model(self, task_type: ModelTaskType) -> str:
        if task_type in {ModelTaskType.ARCHITECTURE, ModelTaskType.PLANNING, ModelTaskType.EVALUATION}:
            return self.settings.model_large
        return self.settings.model_small

    def generate_from_structured(
        self,
        *,
        task_type: ModelTaskType,
        structured_payload: dict[str, Any],
        system_prompt: str,
    ) -> str:
        model = self.pick_model(task_type)
        toon_payload = to_toon(structured_payload)
        prompt = (
            "Structured context is encoded in TOON format.\n"
            "Use this context to produce concise output.\n\n"
            f"TOON:\n{toon_payload}"
        )
        try:
            if self.settings.model_provider.lower() == "vllm":
                return self.vllm.generate(model=model, prompt=prompt, system=system_prompt)
            return self.ollama.generate(model=model, prompt=prompt, system=system_prompt)
        except Exception:  # noqa: BLE001
            # Local fallback preserves runtime operability when model service is unavailable.
            return json.dumps(
                {
                    "model": model,
                    "task_type": task_type.value,
                    "fallback": True,
                    "summary": "Model unavailable, generated deterministic fallback output.",
                }
            )

    def embed(self, text: str, model: str | None = None) -> list[float]:
        selected_model = model or self.settings.model_small
        try:
            if self.settings.model_provider.lower() == "vllm":
                return self.vllm.embed(model=selected_model, text=text)
            return self.ollama.embed(model=selected_model, text=text)
        except Exception:  # noqa: BLE001
            # Small deterministic fallback vector for offline behavior.
            return [0.001] * 256
