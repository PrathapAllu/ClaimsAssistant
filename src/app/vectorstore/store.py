from typing import List, Optional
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

    def add(records) -> list[VectorRecord]:
        raise NotImplementedError

