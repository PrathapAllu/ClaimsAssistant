from pathlib import Path
from pydantic import ValidationError

import pytest

from src.app.config.settings import Settings


def test_defaults() -> None:
    settings = Settings()
    assert settings.model_name == "qwen3-0.6b"
    assert settings.golden_path == "eval/golden.yaml"
    assert settings.max_steps == 5

def test_env_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CLAIMS_MAX_STEPS", "10")
    settings = Settings()
    assert settings.max_steps == 10

def test_bad_value(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CLAIMS_MAX_STEPS", "not-an-int")
    with pytest.raises(ValidationError):
        Settings()