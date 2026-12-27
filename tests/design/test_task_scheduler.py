import pytest

from algorithms.design.task_scheduler import TaskScheduler


class FakeClock:
    def __init__(self, now: float = 0.0) -> None:
        self.now = now

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


@pytest.mark.design
def test_task_scheduler_order_and_delay() -> None:
    clock = FakeClock()
    scheduler = TaskScheduler(clock=clock)
    events: list[str] = []

    scheduler.schedule(lambda: events.append("late"), delay=5.0)
    scheduler.schedule(lambda: events.append("first"), delay=1.0)
    scheduler.schedule(lambda: events.append("second"), delay=1.0)

    assert scheduler.next_run_delay() == pytest.approx(1.0)
    assert scheduler.run_pending() == 0

    clock.advance(1.0)
    assert scheduler.run_pending() == 2
    assert events == ["first", "second"]
    assert scheduler.next_run_delay() == pytest.approx(4.0)

    clock.advance(4.0)
    assert scheduler.run_pending() == 1
    assert events == ["first", "second", "late"]
    assert scheduler.next_run_delay() is None


@pytest.mark.design
def test_task_scheduler_periodic_and_cancel() -> None:
    clock = FakeClock()
    scheduler = TaskScheduler(clock=clock)
    runs = 0

    def tick() -> None:
        nonlocal runs
        runs += 1

    task_id = scheduler.schedule(tick, delay=2.0, interval=3.0)
    clock.advance(2.0)
    assert scheduler.run_pending() == 1
    assert runs == 1

    clock.advance(3.0)
    assert scheduler.run_pending() == 1
    assert runs == 2

    assert scheduler.cancel(task_id) is True
    assert scheduler.cancel(task_id) is False
    clock.advance(10.0)
    assert scheduler.run_pending() == 0
    assert runs == 2


@pytest.mark.design
def test_task_scheduler_self_cancel_and_validation() -> None:
    clock = FakeClock()
    scheduler = TaskScheduler(clock=clock)
    runs = 0
    task_id = 0

    def run_once_then_cancel() -> None:
        nonlocal runs
        runs += 1
        scheduler.cancel(task_id)

    task_id = scheduler.schedule(run_once_then_cancel, delay=0.0, interval=1.0)
    assert scheduler.run_pending() == 1
    assert runs == 1

    clock.advance(5.0)
    assert scheduler.run_pending() == 0
    assert runs == 1

    with pytest.raises(ValueError):
        scheduler.schedule(lambda: None, delay=-1.0)
    with pytest.raises(ValueError):
        scheduler.schedule(lambda: None, interval=0.0)
