import pytest

from algorithms.design.snowflake_id import (
    DEFAULT_EPOCH_MS,
    MAX_SEQUENCE,
    MAX_WORKER_ID,
    SnowflakeIDGenerator,
)


class FakeClockMs:
    def __init__(self, now_ms: int = DEFAULT_EPOCH_MS + 1000) -> None:
        self.now_ms = now_ms

    def __call__(self) -> int:
        return self.now_ms

    def advance(self, delta_ms: int) -> None:
        self.now_ms += delta_ms


@pytest.mark.design
def test_snowflake_monotonic_and_round_trip() -> None:
    clock = FakeClockMs(DEFAULT_EPOCH_MS + 5000)
    gen = SnowflakeIDGenerator(worker_id=42, clock_ms=clock)

    id1 = gen.next_id()
    id2 = gen.next_id()
    clock.advance(1)
    id3 = gen.next_id()

    assert id1 < id2 < id3
    assert gen.parse_id(id1) == (DEFAULT_EPOCH_MS + 5000, 42, 0)
    assert gen.parse_id(id2) == (DEFAULT_EPOCH_MS + 5000, 42, 1)
    assert gen.parse_id(id3) == (DEFAULT_EPOCH_MS + 5001, 42, 0)


@pytest.mark.design
def test_snowflake_sequence_overflow_waits_for_next_ms() -> None:
    calls = 0
    base = DEFAULT_EPOCH_MS + 1000

    def stepping_clock() -> int:
        nonlocal calls
        calls += 1
        # Stay on ``base`` through the first MAX_SEQUENCE + 2 calls, then advance.
        return base if calls <= MAX_SEQUENCE + 2 else base + 1

    gen = SnowflakeIDGenerator(worker_id=1, clock_ms=stepping_clock)
    ids = [gen.next_id() for _ in range(MAX_SEQUENCE + 2)]

    assert len(set(ids)) == MAX_SEQUENCE + 2
    assert gen.parse_id(ids[0]) == (base, 1, 0)
    assert gen.parse_id(ids[MAX_SEQUENCE]) == (base, 1, MAX_SEQUENCE)
    assert gen.parse_id(ids[-1]) == (base + 1, 1, 0)


@pytest.mark.design
def test_snowflake_clock_rollback_and_validation() -> None:
    clock = FakeClockMs(DEFAULT_EPOCH_MS + 2000)
    gen = SnowflakeIDGenerator(worker_id=0, clock_ms=clock)
    gen.next_id()

    clock.advance(-5)
    with pytest.raises(RuntimeError, match="backwards"):
        gen.next_id()

    with pytest.raises(ValueError):
        SnowflakeIDGenerator(worker_id=-1)
    with pytest.raises(ValueError):
        SnowflakeIDGenerator(worker_id=MAX_WORKER_ID + 1)
