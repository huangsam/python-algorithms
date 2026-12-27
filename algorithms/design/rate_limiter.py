import time
from collections import deque
from collections.abc import Callable


class TokenBucketRateLimiter:
    """Rate limiter using the token bucket algorithm.

    Tokens accumulate continuously up to ``capacity`` at ``refill_rate`` tokens
    per second. Each allowed request consumes ``tokens`` from the bucket.
    """

    def __init__(
        self,
        capacity: float,
        refill_rate: float,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        if refill_rate <= 0:
            raise ValueError("refill_rate must be positive")
        self.capacity = float(capacity)
        self.refill_rate = float(refill_rate)
        self._clock = clock
        self._tokens = float(capacity)
        self._last_refill = self._clock()

    def allow(self, tokens: float = 1.0) -> bool:
        """Attempt to consume ``tokens`` and return whether the request is allowed."""
        if tokens <= 0:
            raise ValueError("tokens must be positive")
        self._refill()
        if self._tokens >= tokens:
            self._tokens -= tokens
            return True
        return False

    @property
    def available_tokens(self) -> float:
        """Return the current token balance after applying any pending refill."""
        self._refill()
        return self._tokens

    def _refill(self) -> None:
        now = self._clock()
        elapsed = max(0.0, now - self._last_refill)
        if elapsed > 0:
            self._tokens = min(self.capacity, self._tokens + elapsed * self.refill_rate)
            self._last_refill = now


class SlidingWindowRateLimiter:
    """Rate limiter using a sliding window log of request timestamps.

    Tracks timestamps for each key within the trailing ``window_seconds`` and
    allows at most ``max_requests`` requests per key in that window.
    """

    def __init__(
        self,
        max_requests: int,
        window_seconds: float,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if max_requests <= 0:
            raise ValueError("max_requests must be positive")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be positive")
        self.max_requests = max_requests
        self.window_seconds = float(window_seconds)
        self._clock = clock
        self._requests: dict[str, deque[float]] = {}

    def allow(self, key: str = "default") -> bool:
        """Return whether a request for ``key`` is allowed in the current window."""
        now = self._clock()
        cutoff = now - self.window_seconds
        timestamps = self._requests.setdefault(key, deque())
        while timestamps and timestamps[0] <= cutoff:
            timestamps.popleft()
        if len(timestamps) < self.max_requests:
            timestamps.append(now)
            return True
        return False


def main() -> None:
    now = 0.0

    def fake_clock() -> float:
        return now

    limiter = TokenBucketRateLimiter(capacity=3, refill_rate=1.0, clock=fake_clock)
    for i in range(4):
        print(f"t={now:.1f}s request {i + 1}: allowed={limiter.allow()}")
    now = 2.0
    print(f"t={now:.1f}s after refill: allowed={limiter.allow()}, remaining={limiter.available_tokens:.1f}")


if __name__ == "__main__":
    main()
