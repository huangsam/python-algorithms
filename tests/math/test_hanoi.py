import pytest

from algorithms.math.hanoi import Move, hanoi_3, hanoi_4, hanoi_k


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
def test_hanoi_3(n: int) -> None:
    moves = hanoi_3(n)
    assert len(moves) == 2**n - 1
    _simulate_hanoi(n, ["A", "B", "C"], "A", "C", moves)


@pytest.mark.math
@pytest.mark.parametrize("n", range(0, 7))
def test_hanoi_4(n: int) -> None:
    moves = hanoi_4(n)
    _simulate_hanoi(n, ["A", "B", "C", "D"], "A", "D", moves)


@pytest.mark.math
@pytest.mark.parametrize("k", [3, 4, 5, 6])
@pytest.mark.parametrize("n", range(0, 7))
def test_hanoi_k(k: int, n: int) -> None:
    pegs = [chr(ord("A") + i) for i in range(k)]
    moves = hanoi_k(n, pegs)
    _simulate_hanoi(n, pegs, pegs[0], pegs[-1], moves)
    if k == 3:
        assert len(moves) == 2**n - 1
    elif k == 4:
        assert len(moves) <= len(hanoi_4(n))


@pytest.mark.math
def test_hanoi_k_requires_three_pegs() -> None:
    with pytest.raises(ValueError, match="at least 3 pegs"):
        hanoi_k(3, ["A", "B"])
