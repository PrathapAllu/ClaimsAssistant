from src.app.config.settings import Settings
from src.app.vectorstore.embedding_service import FakeEmbedder, cosine


def make(dim: int = 64) -> FakeEmbedder:
    return FakeEmbedder(Settings(embed_dim=dim))


def test_deterministic():
    e = make()
    assert e.embed(["water damage claim"]) == e.embed(["water damage claim"])


def test_self_similarity_is_one():
    v = make().embed(["water damage claim"])[0]
    assert abs(cosine(v, v) - 1.0) < 1e-9


def test_related_closer_than_unrelated():
    a, b, c = make().embed(
        ["claim deductible water damage", "water damage claim", "quarterly revenue forecast"]
    )
    assert cosine(a, b) > cosine(a, c)


def test_dimension():
    assert len(make(16).embed(["hello"])[0]) == 16


def test_empty_text():
    assert len(make().embed([""])[0]) == 64