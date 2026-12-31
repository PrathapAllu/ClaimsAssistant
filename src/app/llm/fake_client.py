from src.app.llm.client import LLMClient, LLMResponse
from src.app.cost.token_counter import TokenCounter
from src.app.config import Settings

class FakeLLMClient(LLMClient):
    
    def __init__(self, canned: dict[str, str]):
        self.canned = canned
        self.counter = TokenCounter(Settings())

    def generate(
        self, 
        prompt: str, 
        temperature: float = 0.0, 
        max_tokens: int = 256
    ) -> LLMResponse:
        text = self.canned.get(prompt, "I don't know")
        return LLMResponse(
            text=text,
            input_tokens=self.counter.count(prompt),
            output_tokens=self.counter.count(text),
            latency_ms=0.0
        )