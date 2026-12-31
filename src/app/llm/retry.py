import random
import time


def _status_code(exc):
    status = getattr(exc, "status_code", None)
    if status is None:
        status = getattr(exc, "status", None)
    if status is None:
        response = getattr(exc, "response", None)
        if response is not None:
            status = getattr(response, "status_code", None)
    return status


def _is_transient(exc):
    if isinstance(exc, (TimeoutError, ConnectionError)):
        return True
    status = _status_code(exc)
    if status is not None:
        return status == 429 or 500 <= status < 600
    return False


def retry(callable, settings):
    last_exc = None
    for attempt in range(settings.max_retries + 1):
        try:
            return callable()
        except Exception as exc:
            last_exc = exc
            if attempt >= settings.max_retries or not _is_transient(exc):
                raise
            delay = settings.base_delay_s * (2 ** attempt)
            time.sleep(delay + random.uniform(0, delay))
    raise last_exc
