from src.app.config.settings import Settings
from src.app.cost.token_counter import TokenCounter


def test_count_empty():
    counter = TokenCounter(Settings())
    assert counter.count("") == 0


def test_cost_calculation():
    counter = TokenCounter(Settings())
    result = counter.cost(800, 200, 2.50, 10.0)
    assert result == 0.004