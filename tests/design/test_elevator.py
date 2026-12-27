import pytest

from algorithms.design.elevator import Elevator


def _assert_served(requests: set[tuple[int, int]], visited: list[int]) -> None:
    for src, dst in requests:
        if src == dst:
            continue
        assert src in visited
        s_idx = visited.index(src)
        assert any(level == dst for level in visited[s_idx + 1 :])


@pytest.mark.design
@pytest.mark.parametrize(
    "start, requests, expected",
    [
        (5, set(), []),
        (5, {(5, 5)}, []),
        (5, {(1, 9)}, [1, 9]),
        (5, {(7, 4), (4, 8)}, [7, 4, 8]),
        (5, {(4, 8), (7, 4), (6, 3), (8, 9), (1, 2)}, [8, 9, 7, 6, 4, 3, 1, 2, 4, 8]),
    ],
)
def test_elevator_move(start: int, requests: set[tuple[int, int]], expected: list[int]) -> None:
    elevator = Elevator(current_level=start, requests=requests)
    visited = elevator.move()
    assert visited == expected
    assert not elevator.pending
    assert not elevator.dropoffs
    _assert_served(requests, visited)
