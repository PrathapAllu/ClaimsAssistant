import tiktoken
from src.app.config.settings import Settings


class TokenCounter:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.enc = tiktoken.get_encoding("o200k_base")

    def count(self, text: str) -> int:
        return len(self.enc.encode(text))

    def cost(
        self,
        input_tokens: int,
        output_tokens: int,
        in_price: float,
        out_price: float,
    ) -> float:
        return (input_tokens * in_price + output_tokens * out_price) / 1_000_000

    def check_context(self, input_tokens: int, max_output: int, limit: int) -> None:
        total = input_tokens + max_output
        if total > limit:
            raise ValueError(f"Context window exceeded: {total} > {limit}")