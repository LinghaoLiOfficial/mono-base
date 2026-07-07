import pytest

from monobase.common import RetryConfig, get_retry, run_with_retry


def test_run_with_retry_retries_retryable_exception():
    calls = 0

    def flaky():
        nonlocal calls
        calls += 1
        if calls < 3:
            raise TimeoutError("temporary failure")
        return "ok"

    result = run_with_retry(
        flaky,
        exception=TimeoutError,
        config=RetryConfig(max_attempts=3, wait_seconds=0),
    )

    assert result == "ok"
    assert calls == 3


def test_run_with_retry_does_not_retry_unmatched_exception():
    calls = 0

    def failed():
        nonlocal calls
        calls += 1
        raise ValueError("permanent failure")

    with pytest.raises(ValueError):
        run_with_retry(
            failed,
            exception=TimeoutError,
            config=RetryConfig(max_attempts=3, wait_seconds=0),
        )

    assert calls == 1


def test_get_retry_returns_retrying_executor():
    calls = 0
    retrying = get_retry(TimeoutError, max_attempts=2, wait_seconds=0)

    def failed():
        nonlocal calls
        calls += 1
        raise TimeoutError("still failing")

    with pytest.raises(TimeoutError):
        retrying(failed)

    assert calls == 2


def test_retry_config_validates_values():
    with pytest.raises(ValueError):
        RetryConfig(max_attempts=0)

    with pytest.raises(ValueError):
        RetryConfig(wait_seconds=-1)
