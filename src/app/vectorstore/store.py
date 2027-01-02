import math
from typing import List, Optional, Union

from pydantic import BaseModel


class VectorRecord(BaseModel):
    chunk_id: str
    text: str
    vector: List[float]
    model_name: str
    dim: int
    source: Optional[str] = None
    page: Optional[int] = None
    section: Optional[str] = None


class InMemoryVectorStore:
    def __init__(self, model_name: str, dim: int):
        self.model_name = model_name
        self.dim = dim
        self._records: List[VectorRecord] = []

    def add(self, records: Union[VectorRecord, List[VectorRecord]]) -> None:
        items = records if isinstance(records, (list, tuple)) else [records]
        for record in items:
            if record.dim != self.dim:
                raise ValueError(f"dim mismatch: {record.dim} != {self.dim}")
            if record.model_name != self.model_name:
                raise ValueError(
                    f"model_name mismatch: {record.model_name} != {self.model_name}"
                )
            self._records.append(record)

    def search(self, query_vector: List[float], k: int = 5) -> List[VectorRecord]:
        if len(query_vector) != self.dim:
            raise ValueError(
                f"query dim mismatch: {len(query_vector)} != {self.dim}"
            )

        def cosine(a, b):
            dot = sum(x * y for x, y in zip(a, b))
            na = math.sqrt(sum(x * x for x in a))
            nb = math.sqrt(sum(x * x for x in b))
            if na == 0 or nb == 0:
                return 1.0 if (na == 0 and nb == 0) else 0.0
            return dot / (na * nb)

        scored = sorted(
            self._records,
            key=lambda r: cosine(r.vector, query_vector),
            reverse=True,
        )
        return scored[:k]
