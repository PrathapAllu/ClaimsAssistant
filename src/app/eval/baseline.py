import json
import re
from pathlib import Path
from typing import Iterable

from .golden_set import QAItem
from src.app.llm.client import LLMClient


def _norm(text: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9 ]", "", text.lower()).split())


class BaselineRunner:
    def __init__(self, client: LLMClient):
        self.client = client

    def run(self, items: Iterable[QAItem]) -> list[dict]:
        results = []
        for item in items:
            response = self.client.generate(item.question, temperature=0.0)
            results.append({
                "id": item.id,
                "question": item.question,
                "expected_answer": item.expected_answer,
                "answer": response.text,
                "input_tokens": response.input_tokens,
                "output_tokens": response.output_tokens,
                "latency_ms": response.latency_ms,
            })
        return results

    def score(self, results: list[dict]) -> float:
        correct_count = 0
        scored_count = 0
        for result in results:
            expected_answer = result.get("expected_answer")
            answer = result.get("answer")
            if not isinstance(expected_answer, str) or not expected_answer.strip():
                continue
            scored_count += 1
            if isinstance(answer, str) and _norm(expected_answer) in _norm(answer):
                correct_count += 1
        return correct_count / scored_count if scored_count else 0.0

    def save_results(
        self,
        results: list[dict],
        path: str | Path = Path("eval/baseline_results.json"),
    ) -> None:
        output_path = Path(path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(results, indent=2) + "\n",
            encoding="utf-8",
        )
