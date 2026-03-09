from app.config.settings import get_settings
from app.contracts import ModelTaskType
from app.orchestrator.router import ModelRouter


def test_model_router_policy(monkeypatch) -> None:
    monkeypatch.setenv("VELORIA_MODEL_LARGE", "large-model")
    monkeypatch.setenv("VELORIA_MODEL_SMALL", "small-model")
    get_settings.cache_clear()

    router = ModelRouter()

    assert router.pick_model(ModelTaskType.ARCHITECTURE) == "large-model"
    assert router.pick_model(ModelTaskType.EVALUATION) == "large-model"
    assert router.pick_model(ModelTaskType.CODEGEN) == "small-model"


def test_generate_from_structured_uses_toon(monkeypatch) -> None:
    get_settings.cache_clear()
    router = ModelRouter()

    captured = {}

    def fake_generate(model: str, prompt: str, system: str | None = None) -> str:
        captured["model"] = model
        captured["prompt"] = prompt
        captured["system"] = system
        return "ok"

    monkeypatch.setattr(router.ollama, "generate", fake_generate)

    result = router.generate_from_structured(
        task_type=ModelTaskType.ARCHITECTURE,
        structured_payload={"b": 2, "a": 1, "items": ["x", "y"]},
        system_prompt="sys",
    )

    assert result == "ok"
    assert "TOON:" in captured["prompt"]
    assert "a: 1" in captured["prompt"]
    assert "b: 2" in captured["prompt"]
    assert "items[2]: x,y" in captured["prompt"]
