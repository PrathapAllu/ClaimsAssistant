import pytest

from src.app.llm.client import LLMClient
from src.app.llm.fake_client import FakeLLMClient


def test_fake_returns_canned():
    client = FakeLLMClient({"Hi": "Hello there"})
    assert client.generate("Hi").text == "Hello there"


def test_fake_unknown_prompt():
    client = FakeLLMClient({"Hi": "Hello there"})
    assert client.generate("Unknown").text == "I don't know"


def test_cannot_instantiate_abstract():
    with pytest.raises(TypeError):
        LLMClient()