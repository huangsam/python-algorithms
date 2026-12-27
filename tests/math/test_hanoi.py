import pytest

from algorithms.math.hanoi import Move, hanoi3, hanoi4


def _simulate_hanoi(n: int, peg_names: list[str], src: str, dst: str, moves: list[Move]) -> None:
    pegs: dict[str, list[int]] = {name: [] for name in peg_names}
    pegs[src] = list(range(n, 0, -1))

    for disk, from_peg, to_peg in moves:
        assert pegs[from_peg], f"Cannot move from empty peg {from_peg}"
        assert pegs[from_peg][-1] == disk, f"Disk {disk} is not on top of {from_peg}"
        assert not pegs[to_peg] or pegs[to_peg][-1] > disk, f"Cannot place disk {disk} on smaller disk {pegs[to_peg][-1]}"
        pegs[to_peg].append(pegs[from_peg].pop())

    assert pegs[dst] == list(range(n, 0, -1))
    for name in peg_names:
        if name != dst:
            assert pegs[name] == []


@pytest.mark.math
@pytest.mark.parametrize("n", range(0, 7))
def test_hanoi3(n: int) -> None:
    moves = hanoi3(n)
    assert len(moves) == 2**n - 1
    _simulate_hanoi(n, ["A", "B", "C"], "A", "C", moves)


@pytest.mark.math
@pytest.mark.parametrize("n", range(0, 7))
def test_hanoi4(n: int) -> None:
    moves = hanoi4(n)
    _simulate_hanoi(n, ["A", "B", "C", "D"], "A", "D", moves)
