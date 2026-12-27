Move = tuple[int, str, str]


# https://www.geeksforgeeks.org/c-program-for-tower-of-hanoi/
def hanoi_3(n: int, src: str = "A", dst: str = "C", piv: str = "B") -> list[Move]:
    moves: list[Move] = []

    def solve(k: int, s: str, d: str, p: str) -> None:
        if k == 0:
            return
        # Invariant: top k - 1 disks sit on p, freeing disk k to move s -> d.
        solve(k - 1, s, p, d)
        moves.append((k, s, d))
        solve(k - 1, p, d, s)

    solve(n, src, dst, piv)
    return moves


# https://www.geeksforgeeks.org/recursive-tower-hanoi-using-4-pegs-rods/
def hanoi_4(n: int, src: str = "A", dst: str = "D", piv1: str = "B", piv2: str = "C") -> list[Move]:
    moves: list[Move] = []

    def solve(k: int, s: str, d: str, p1: str, p2: str) -> None:
        if k == 0:
            return
        if k == 1:
            moves.append((1, s, d))
            return
        # Invariant: top k - 2 disks sit on p1, so k - 1 and k can move via p2 -> d.
        solve(k - 2, s, p1, d, p2)
        moves.append((k - 1, s, p2))
        moves.append((k, s, d))
        moves.append((k - 1, p2, d))
        solve(k - 2, p1, d, s, p2)

    solve(n, src, dst, piv1, piv2)
    return moves


# https://en.wikipedia.org/wiki/Tower_of_Hanoi#Frame%E2%80%93Stewart_algorithm
def hanoi_k(n: int, pegs: list[str]) -> list[Move]:
    """Solve Tower of Hanoi for k >= 3 pegs using the Frame-Stewart algorithm."""
    if len(pegs) < 3:
        raise ValueError("hanoi_k requires at least 3 pegs")
    if n == 0:
        return []

    memo: dict[tuple[int, int], tuple[int, int]] = {}

    def best_split(count: int, num_pegs: int) -> tuple[int, int]:
        if count <= 1:
            return count, count
        if num_pegs == 3:
            return (1 << count) - 1, count - 1
        key = (count, num_pegs)
        if key in memo:
            return memo[key]

        best_moves = float("inf")
        best_m = 1
        for m in range(1, count):
            top_moves, _ = best_split(m, num_pegs)
            bottom_moves, _ = best_split(count - m, num_pegs - 1)
            total = 2 * top_moves + bottom_moves
            if total < best_moves:
                best_moves = total
                best_m = m

        result = (int(best_moves), best_m)
        memo[key] = result
        return result

    moves: list[Move] = []

    def solve(disks: list[int], src: str, dst: str, aux: list[str]) -> None:
        # Invariant: disks is ordered smallest -> largest so disks[:m] are the top m disks.
        count = len(disks)
        if count == 0:
            return
        if count == 1:
            moves.append((disks[0], src, dst))
            return

        num_pegs = 2 + len(aux)
        _, m = best_split(count, num_pegs)
        top = disks[:m]
        bottom = disks[m:]
        pivot = aux[0]
        rest_aux = aux[1:]

        # Invariant: pivot holds smaller top disks, so bottom uses the remaining k - 1 pegs.
        solve(top, src, pivot, [dst, *rest_aux])
        solve(bottom, src, dst, rest_aux)
        solve(top, pivot, dst, [src, *rest_aux])

    solve(list(range(1, n + 1)), pegs[0], pegs[-1], pegs[1:-1])
    return moves
