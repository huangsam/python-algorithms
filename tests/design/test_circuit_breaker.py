import pytest

from algorithms.design.circuit_breaker import CircuitBreaker, CircuitBreakerOpenError, CircuitState


class FakeClock:
    def __init__(self, now: float = 0.0) -> None:
        self.now = now

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


@pytest.mark.design
def test_circuit_breaker_trips_recovers_and_closes() -> None:
    clock = FakeClock()
    cb = CircuitBreaker(failure_threshold=2, recovery_timeout=10.0, success_threshold=2, clock=clock)

    assert cb.state == CircuitState.CLOSED
    cb.record_failure()
    assert cb.state == CircuitState.CLOSED
    cb.record_failure()
    assert cb.state == CircuitState.OPEN
    assert cb.allow_request() is False

    clock.advance(9.9)
    assert cb.state == CircuitState.OPEN

    clock.advance(0.1)
    assert cb.state == CircuitState.HALF_OPEN
    assert cb.allow_request() is True

    cb.record_success()
    assert cb.state == CircuitState.HALF_OPEN
    cb.record_success()
    assert cb.state == CircuitState.CLOSED


@pytest.mark.design
def test_circuit_breaker_half_open_failure_reopens() -> None:
    clock = FakeClock()
    cb = CircuitBreaker(failure_threshold=1, recovery_timeout=5.0, clock=clock)

    cb.record_failure()
    assert cb.state == CircuitState.OPEN

    clock.advance(5.0)
    assert cb.state == CircuitState.HALF_OPEN
    cb.record_failure()
    assert cb.state == CircuitState.OPEN
    assert cb.allow_request() is False


@pytest.mark.design
def test_circuit_breaker_call_wrapper() -> None:
    clock = FakeClock()
    cb = CircuitBreaker(failure_threshold=1, recovery_timeout=5.0, clock=clock)

    def fail() -> None:
        raise ValueError("boom")

    with pytest.raises(ValueError, match="boom"):
        cb.call(fail)
    assert cb.state == CircuitState.OPEN

    with pytest.raises(CircuitBreakerOpenError):
        cb.call(lambda: "ok")

    clock.advance(5.0)
    assert cb.call(lambda: "ok") == "ok"
    assert cb.state == CircuitState.CLOSED
