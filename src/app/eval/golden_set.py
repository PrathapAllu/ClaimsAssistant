from pathlib import Path
from typing import List

import yaml
from pydantic import BaseModel, Field

from src.app.config.settings import Settings


class QAItem(BaseModel):
    id: str
    question: str
    expected_answer: str
    source: str


class GoldenSet(BaseModel):
    items: List[QAItem] = Field(default_factory=list)

    @classmethod
    def load(cls, settings: Settings) -> "GoldenSet":
        path = Path(settings.golden_path)
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        items_data = data if isinstance(data, list) else data.get("items", [])
        return cls(items=[QAItem(**item) for item in items_data])

    def get_items(self) -> List[QAItem]:
        return self.items