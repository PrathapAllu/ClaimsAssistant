import hashlib
import math
from typing import List

from src.app.config.settings import Settings


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na == 0 or nb == 0:
        return 1.0 if (na == 0 and nb == 0) else 0.0
    return dot / (na * nb)


class FakeEmbedder:
    def __init__(self, settings=None):
        self.settings = settings or Settings()
        self.dim = self.settings.embed_dim
        self.model_name = getattr(self.settings, "embed_model", "fake-hash-v1")

    def _embed_one(self, text: str) -> List[float]:
        vec = [0.0] * self.dim
        tokens = text.lower().split()
        if not tokens:
            return vec
        for tok in tokens:
            h = int(hashlib.md5(tok.encode()).hexdigest(), 16)
            idx = h % self.dim
            sign = 1.0 if (h // self.dim) % 2 == 0 else -1.0
            vec[idx] += sign
        # add bigrams for relatedness
        for i in range(len(tokens) - 1):
            bigram = tokens[i] + "_" + tokens[i + 1]
            h = int(hashlib.md5(bigram.encode()).hexdigest(), 16)
            idx = h % self.dim
            sign = 1.0 if (h // self.dim) % 2 == 0 else -1.0
            vec[idx] += sign * 0.5
        norm = math.sqrt(sum(x * x for x in vec))
        if norm:
            vec = [x / norm for x in vec]
        return vec

    def embed(self, texts):
        return [self._embed_one(t) for t in texts]
