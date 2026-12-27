import pytest

from algorithms.design.rate_limiter import SlidingWindowRateLimiter, TokenBucketRateLimiter


class FakeClock:
    def __init__(self, now: float = 0.0) -> None:
        self.now = now

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


@pytest.mark.design
def test_token_bucket_burst_and_refill() -> None:
    clock = FakeClock()
    limiter = TokenBucketRateLimiter(capacity=3, refill_rate=1.0, clock=clock)

    assert limiter.allow() is True
    assert limiter.allow() is True
    assert limiter.allow() is True
    assert limiter.allow() is False

    clock.advance(1.5)
    assert limiter.available_tokens == pytest.approx(1.5)
    assert limiter.allow(1.0) is True
    assert limiter.allow(1.0) is False

    # Refill is capped at capacity.
    clock.advance(10.0)
    assert limiter.available_tokens == pytest.approx(3.0)


@pytest.mark.design
def test_token_bucket_validation() -> None:
    with pytest.raises(ValueError):
        TokenBucketRateLimiter(capacity=0, refill_rate=1.0)
    with pytest.raises(ValueError):
        TokenBucketRateLimiter(capacity=1, refill_rate=0)
    limiter = TokenBucketRateLimiter(capacity=2, refill_rate=1.0)
    with pytest.raises(ValueError):
        limiter.allow(0)


@pytest.mark.design
def test_sliding_window_per_key_and_expiry() -> None:
    clock = FakeClock()
    limiter = SlidingWindowRateLimiter(max_requests=2, window_seconds=10.0, clock=clock)

    assert limiter.allow("user-a") is True
    clock.advance(3.0)
    assert limiter.allow("user-a") is True
    assert limiter.allow("user-a") is False
    # Independent key is unaffected.
    assert limiter.allow("user-b") is True

    # At t=10.0 the first user-a request (t=0.0) expires, freeing one slot.
    clock.advance(7.0)
    assert limiter.allow("user-a") is True
    assert limiter.allow("user-a") is False


@pytest.mark.design
def test_sliding_window_validation() -> None:
    with pytest.raises(ValueError):
        SlidingWindowRateLimiter(max_requests=0, window_seconds=1.0)
    with pytest.raises(ValueError):
        SlidingWindowRateLimiter(max_requests=1, window_seconds=-1.0)
