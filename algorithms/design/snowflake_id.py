import time
from collections.abc import Callable

DEFAULT_EPOCH_MS = 1704067200000  # 2024-01-01T00:00:00Z
WORKER_ID_BITS = 10
SEQUENCE_BITS = 12

MAX_WORKER_ID = (1 << WORKER_ID_BITS) - 1
MAX_SEQUENCE = (1 << SEQUENCE_BITS) - 1

WORKER_ID_SHIFT = SEQUENCE_BITS
TIMESTAMP_SHIFT = WORKER_ID_BITS + SEQUENCE_BITS


class SnowflakeIDGenerator:
    """64-bit time-ordered unique ID generator (Snowflake layout).

    Bit layout (signed 64-bit positive integer):
    - 41 bits: milliseconds since ``epoch_ms``
    - 10 bits: ``worker_id`` (0..1023)
    - 12 bits: per-millisecond ``sequence`` (0..4095)
    """

    def __init__(
        self,
        worker_id: int,
        epoch_ms: int = DEFAULT_EPOCH_MS,
        clock_ms: Callable[[], int] | None = None,
    ) -> None:
        if not 0 <= worker_id <= MAX_WORKER_ID:
            raise ValueError(f"worker_id must be between 0 and {MAX_WORKER_ID}")
        self.worker_id = worker_id
        self.epoch_ms = epoch_ms
        self._clock_ms = clock_ms or (lambda: time.time_ns() // 1_000_000)
        self._last_timestamp = -1
        self._sequence = 0

    def next_id(self) -> int:
        """Generate the next unique, monotonically increasing 64-bit ID."""
        timestamp = self._clock_ms()
        if timestamp < self._last_timestamp:
            raise RuntimeError(f"Clock moved backwards by {self._last_timestamp - timestamp} ms")

        # Invariant: timestamp >= _last_timestamp; sequence resets on a new ms or waits on wraparound.
        if timestamp == self._last_timestamp:
            self._sequence = (self._sequence + 1) & MAX_SEQUENCE
            if self._sequence == 0:
                timestamp = self._wait_next_ms(self._last_timestamp)
        else:
            self._sequence = 0

        self._last_timestamp = timestamp
        return ((timestamp - self.epoch_ms) << TIMESTAMP_SHIFT) | (self.worker_id << WORKER_ID_SHIFT) | self._sequence

    def parse_id(self, snowflake_id: int) -> tuple[int, int, int]:
        """Decode a Snowflake ID into ``(timestamp_ms, worker_id, sequence)``."""
        sequence = snowflake_id & MAX_SEQUENCE
        worker_id = (snowflake_id >> WORKER_ID_SHIFT) & MAX_WORKER_ID
        timestamp = (snowflake_id >> TIMESTAMP_SHIFT) + self.epoch_ms
        return timestamp, worker_id, sequence

    def _wait_next_ms(self, last_timestamp: int) -> int:
        timestamp = self._clock_ms()
        while timestamp <= last_timestamp:
            timestamp = self._clock_ms()
        return timestamp


def main() -> None:
    gen = SnowflakeIDGenerator(worker_id=7)
    ids = [gen.next_id() for _ in range(3)]
    for sid in ids:
        print(f"ID={sid} parsed={gen.parse_id(sid)}")


if __name__ == "__main__":
    main()
