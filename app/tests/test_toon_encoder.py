from app.serialization.toon_encoder import to_toon


def test_toon_encoder_scalars_and_lists() -> None:
    payload = {
        "project": "Veloria",
        "models": ["qwen3.5:9b", "qwen3.5:4b"],
        "enabled": True,
    }

    encoded = to_toon(payload)

    assert "enabled: true" in encoded
    assert "models[2]: qwen3.5:9b,qwen3.5:4b" in encoded
    assert "project: Veloria" in encoded


def test_toon_encoder_object_rows_and_determinism() -> None:
    payload = {
        "agents": [
            {"name": "Selene", "role": "Architect"},
            {"name": "Sadie", "role": "Backend"},
        ],
        "project": "Veloria",
    }

    encoded1 = to_toon(payload)
    encoded2 = to_toon(payload)

    assert encoded1 == encoded2
    assert "agents[2]{name,role}:" in encoded1
    assert "  Selene,Architect" in encoded1
    assert "  Sadie,Backend" in encoded1
