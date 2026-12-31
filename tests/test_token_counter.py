import pytest

from src.app.config.settings import Settings
from src.app.cost.token_counter import TokenCounter
from src.app.eval.golden_set import GoldenSet


def test_count_empty():
    counter = TokenCounter(Settings())
    assert counter.count("") == 0


def test_cost_calculation():
    counter = TokenCounter(Settings())
    result = counter.cost(800, 200, 2.50, 10.0)
    assert result == pytest.approx(0.004)


def test_triple_text_scales_tokens():
    s = Settings()
    counter = TokenCounter(s)
    q = GoldenSet.load(s).items[0].question
    one = counter.count(q)
    three = counter.count(" ".join([q] * 3))
    print(one, three)
    assert 3 * one - 3 <= three <= 3 * one + 3


def test_context_window_guard():
    counter = TokenCounter(Settings())
    with pytest.raises(ValueError):
        counter.check_context(801, 200, limit=1000)