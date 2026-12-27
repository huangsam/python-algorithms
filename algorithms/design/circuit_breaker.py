import time
from collections.abc import Callable
from enum import Enum, auto
from typing import TypeVar

T = TypeVar("T")


class CircuitState(Enum):
    """Lifecycle states of a circuit breaker."""

    CLOSED = auto()
    OPEN = auto()
    HALF_OPEN = auto()


class CircuitBreakerOpenError(RuntimeError):
    """Raised when a call is rejected because the circuit breaker is open."""


class CircuitBreaker:
    """Circuit breaker state machine (CLOSED -> OPEN -> HALF_OPEN).

    Trips from ``CLOSED`` to ``OPEN`` once consecutive failures reach
    ``failure_threshold``. After ``recovery_timeout`` seconds, it transitions
    to ``HALF_OPEN`` and permits probe calls. Reaching ``success_threshold``
    consecutive probe successes closes the circuit; any probe failure reopens
    it immediately.
    """

    def __init__(
        self,
        failure_threshold: int = 3,
        recovery_timeout: float = 30.0,
        success_threshold: int = 1,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if failure_threshold <= 0:
            raise ValueError("failure_threshold must be positive")
        if recovery_timeout < 0:
            raise ValueError("recovery_timeout must be non-negative")
        if success_threshold <= 0:
            raise ValueError("success_threshold must be positive")
        self.failure_threshold = failure_threshold
        self.recovery_timeout = float(recovery_timeout)
        self.success_threshold = success_threshold
        self._clock = clock
        self._state = CircuitState.CLOSED
        self._failure_count = 0
        self._success_count = 0
        self._opened_at: float | None = None

    @property
    def state(self) -> CircuitState:
        """Return the current state, promoting OPEN to HALF_OPEN after timeout."""
        if self._state == CircuitState.OPEN and self._opened_at is not None:
            if self._clock() - self._opened_at >= self.recovery_timeout:
                self._state = CircuitState.HALF_OPEN
                self._success_count = 0
        return self._state

    def allow_request(self) -> bool:
        """Return whether a request is allowed to proceed in the current state."""
        return self.state != CircuitState.OPEN

    def call(self, func: Callable[[], T]) -> T:
        """Execute ``func`` under circuit-breaker protection."""
        if not self.allow_request():
            raise CircuitBreakerOpenError("Circuit breaker is OPEN")
        try:
            result = func()
        except Exception:
            self.record_failure()
            raise
        self.record_success()
        return result

    def record_success(self) -> None:
        """Record a successful call and update breaker state."""
        state = self.state
        if state == CircuitState.HALF_OPEN:
            self._success_count += 1
            if self._success_count >= self.success_threshold:
                self._reset()
        elif state == CircuitState.CLOSED:
            self._failure_count = 0

    def record_failure(self) -> None:
        """Record a failed call and update breaker state."""
        state = self.state
        if state == CircuitState.HALF_OPEN:
            self._trip()
        elif state == CircuitState.CLOSED:
            self._failure_count += 1
            if self._failure_count >= self.failure_threshold:
                self._trip()

    def _trip(self) -> None:
        self._state = CircuitState.OPEN
        self._opened_at = self._clock()
        self._failure_count = 0
        self._success_count = 0

    def _reset(self) -> None:
        self._state = CircuitState.CLOSED
        self._opened_at = None
        self._failure_count = 0
        self._success_count = 0


def main() -> None:
    now = 0.0
    cb = CircuitBreaker(failure_threshold=2, recovery_timeout=5.0, clock=lambda: now)

    for _ in range(2):
        cb.record_failure()
    print(f"After 2 failures: {cb.state.name}")
    print(f"Allow at t={now}: {cb.allow_request()}")
    now = 5.0
    print(f"State at t={now}: {cb.state.name}")
    cb.record_success()
    print(f"After probe success: {cb.state.name}")


if __name__ == "__main__":
    main()
