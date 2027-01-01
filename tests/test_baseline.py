from pathlib import Path

from src.app.eval.baseline import BaselineRunner
from src.app.eval.golden_set import QAItem
from src.app.llm.fake_client import FakeLLMClient


def _items() -> list[QAItem]:
    return [
        QAItem(
            id="q1",
            question="What is covered?",
            expected_answer="Sudden pipe bursts are covered.",
            source="Policy section 4.2",
        ),
        QAItem(
            id="q2",
            question="What is excluded?",
            expected_answer="Flood damage is excluded.",
            source="Policy section 5.1",
        ),
    ]


def test_all_correct():
    items = _items()
    client = FakeLLMClient({
        item.question: f"THE POLICY SAYS: {item.expected_answer.lower().rstrip('.')}!"
        for item in items
    })
    runner = BaselineRunner(client)

    results = runner.run(items)

    assert runner.score(results) == 1.0


def test_all_wrong():
    runner = BaselineRunner(FakeLLMClient({}))
    results = runner.run(_items())

    assert runner.score(results) == 0.0


def test_partial_score():
    items = _items()
    runner = BaselineRunner(FakeLLMClient({
        items[0].question: items[0].expected_answer,
        items[1].question: "I don't know",
    }))

    assert runner.score(runner.run(items)) == 0.5


def test_wrong_coverage_polarity_scores_zero():
    items = _items()
    runner = BaselineRunner(FakeLLMClient({
        items[1].question: "Flood damage is covered.",
    }))

    assert runner.score(runner.run([items[1]])) == 0.0


def test_results_saved(tmp_path: Path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    runner = BaselineRunner(FakeLLMClient({}))
    results = runner.run(_items())

    runner.save_results(results)

    assert Path("eval/baseline_results.json").is_file()
