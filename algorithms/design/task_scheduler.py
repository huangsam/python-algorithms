import heapq
import time
from collections.abc import Callable
from dataclasses import dataclass, field


@dataclass(order=True)
class _ScheduledTask:
    run_at: float
    seq: int
    task_id: int = field(compare=False)
    func: Callable[[], object] = field(compare=False)
    interval: float | None = field(compare=False, default=None)


class TaskScheduler:
    """Priority-queue scheduler for delayed and periodic tasks.

    Uses a min-heap ordered by ``(run_at, seq)`` so tasks run in due-time order
    with FIFO tie-breaking. Cancellation uses lazy deletion via a set of
    cancelled IDs to keep ``cancel()`` O(1).
    """

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._heap: list[_ScheduledTask] = []
        self._cancelled: set[int] = set()
        self._active: set[int] = set()
        self._next_id = 1
        self._seq = 0

    def schedule(
        self,
        func: Callable[[], object],
        delay: float = 0.0,
        interval: float | None = None,
    ) -> int:
        """Schedule ``func`` to run after ``delay`` seconds.

        If ``interval`` is provided, the task repeats every ``interval`` seconds
        after each execution until cancelled.
        """
        if delay < 0:
            raise ValueError("delay must be non-negative")
        if interval is not None and interval <= 0:
            raise ValueError("interval must be positive")

        task_id = self._next_id
        self._next_id += 1
        self._active.add(task_id)
        self._push(self._clock() + delay, task_id, func, interval)
        return task_id

    def cancel(self, task_id: int) -> bool:
        """Cancel a scheduled task; return True if it was active."""
        if task_id not in self._active:
            return False
        self._active.remove(task_id)
        self._cancelled.add(task_id)
        return True

    def next_run_delay(self) -> float | None:
        """Return seconds until the next active task is due, or None if empty."""
        self._discard_cancelled_top()
        if not self._heap:
            return None
        return max(0.0, self._heap[0].run_at - self._clock())

    def run_pending(self) -> int:
        """Execute all tasks due at or before the current time and return count."""
        now = self._clock()
        executed = 0

        # Invariant: a heap entry is runnable iff task_id is not in _cancelled (lazy deletion).
        while self._heap:
            self._discard_cancelled_top()
            if not self._heap or self._heap[0].run_at > now:
                break

            task = heapq.heappop(self._heap)
            task.func()
            executed += 1

            # A task may cancel itself during execution.
            if task.task_id in self._cancelled:
                self._cancelled.discard(task.task_id)
                continue

            if task.interval is not None:
                self._push(task.run_at + task.interval, task.task_id, task.func, task.interval)
            else:
                self._active.discard(task.task_id)

        return executed

    def _push(
        self,
        run_at: float,
        task_id: int,
        func: Callable[[], object],
        interval: float | None,
    ) -> None:
        self._seq += 1
        heapq.heappush(self._heap, _ScheduledTask(run_at, self._seq, task_id, func, interval))

    def _discard_cancelled_top(self) -> None:
        while self._heap and self._heap[0].task_id in self._cancelled:
            task = heapq.heappop(self._heap)
            self._cancelled.discard(task.task_id)


def main() -> None:
    now = 0.0
    scheduler = TaskScheduler(clock=lambda: now)
    scheduler.schedule(lambda: print(f"t={now}: once"), delay=2.0)
    heartbeat = scheduler.schedule(lambda: print(f"t={now}: tick"), delay=1.0, interval=1.0)

    for t in (1.0, 2.0, 3.0):
        now = t
        scheduler.run_pending()
    scheduler.cancel(heartbeat)
    now = 4.0
    print(f"t={now}: ran {scheduler.run_pending()} tasks")


if __name__ == "__main__":
    main()
