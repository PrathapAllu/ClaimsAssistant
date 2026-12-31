import pytest

from src.app.config import Settings
from src.app.llm.retry import retry


class HTTPError(Exception):
    def __init__(self, status_code):
        super().__init__(f"HTTP {status_code}")
        self.status_code = status_code


def test_retries_then_succeeds():
    settings = Settings(base_delay_s=0, max_retries=3)
    calls = {"n": 0}

    def fn():
        calls["n"] += 1
        if calls["n"] < 3:
            raise TimeoutError("timeout")
        return "ok"

    assert retry(fn, settings) == "ok"
    assert calls["n"] == 3


def test_gives_up():
    settings = Settings(base_delay_s=0, max_retries=3)
    calls = {"n": 0}

    def fn():
        calls["n"] += 1
        raise TimeoutError("timeout")

    with pytest.raises(TimeoutError):
        retry(fn, settings)
    assert calls["n"] == 4


def test_no_retry_on_bad_request():
    settings = Settings(base_delay_s=0, max_retries=3)
    calls = {"n": 0}

    def fn():
        calls["n"] += 1
        raise HTTPError(400)

    with pytest.raises(HTTPError):
        retry(fn, settings)
    assert calls["n"] == 1
