from abc import ABC, abstractmethod
from pydantic import BaseModel


class LLMResponse(BaseModel):
    text: str
    input_tokens: int
    output_tokens: int
    latency_ms: float

class LLMClient(ABC):
    @abstractmethod
    def generate(
        self, 
        prompt: str, 
        temperature: float = 0.0, 
        max_tokens: int = 256
    ) -> LLMResponse:
        """Generate a response from the LLM."""
        pass
