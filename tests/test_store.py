import pytest

from src.app.vectorstore.embedding_service import FakeEmbedder
from src.app.vectorstore.store import InMemoryVectorStore, VectorRecord


def make_record(embedder, chunk_id, text, model_name="fake-hash-v1"):
    vec = embedder.embed([text])[0]
    return VectorRecord(
        chunk_id=chunk_id,
        text=text,
        vector=vec,
        model_name=model_name,
        dim=len(vec),
        source="claims.pdf",
        page=1,
        section="Terms",
    )


def test_top_result_is_expected():
    embedder = FakeEmbedder()
    store = InMemoryVectorStore("fake-hash-v1", embedder.dim)
    store.add([
        make_record(embedder, "a", "quarterly revenue forecast"),
        make_record(embedder, "b", "water damage claim deductible"),
    ])
    results = store.search(embedder.embed(["water damage claim"])[0], 2)
    assert results[0].chunk_id == "b"


def test_k_limits_results():
    embedder = FakeEmbedder()
    store = InMemoryVectorStore("fake-hash-v1", embedder.dim)
    store.add([
        make_record(embedder, f"c{i}", f"text number {i}")
        for i in range(5)
    ])
    assert len(store.search(embedder.embed(["text number 2"])[0], 3)) == 3


def test_mismatched_model_raises():
    embedder = FakeEmbedder()
    store = InMemoryVectorStore("fake-hash-v1", embedder.dim)
    record = make_record(embedder, "a", "hello", model_name="other-model")
    with pytest.raises(ValueError):
        store.add(record)
