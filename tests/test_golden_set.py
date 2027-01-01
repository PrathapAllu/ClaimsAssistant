from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from src.app.config.settings import Settings
from src.app.chunking.chunker import _to_blocks
from src.app.eval.golden_set import GoldenSet, QAItem


def test_loads_items():
    """Golden set should load exactly 5 items."""
    settings = Settings()
    golden = GoldenSet.load(settings)
    items = golden.get_items()

    assert len(items) == 10


def test_policy_sample_matches_golden_sources():
    policy = Path("eval/policy_sample.md").read_text(encoding="utf-8")
    settings = Settings()
    golden = GoldenSet.load(settings)
    sections = {
        section for _, section, _, _ in _to_blocks(policy)
    }

    assert 3000 <= len(policy) <= 4000
    assert policy.count("<!-- page:") == 3
    assert sum(line.startswith("## ") for line in policy.splitlines()) >= 4
    for item in golden.items:
        assert item.expected_answer.strip()
        assert all(
            source.strip() in sections for source in item.source.split(";")
        )


def test_missing_field(tmp_path: Path):
    """Missing required field (source) should raise ValidationError."""
    bad_yaml = tmp_path / "bad_golden.yaml"
    bad_data = [
        {
            "id": "q1",
            "question": "Is water damage covered?",
            "expected_answer": "Yes, sudden bursts are covered.",
            # "source" is intentionally missing
        }
    ]
    bad_yaml.write_text(yaml.dump(bad_data), encoding="utf-8")

    # Temporarily point settings to the bad file
    settings = Settings()
    settings.golden_path = str(bad_yaml)

    with pytest.raises(ValidationError):
        GoldenSet.load(settings)