Move = tuple[int, str, str]


# https://www.geeksforgeeks.org/c-program-for-tower-of-hanoi/
def hanoi3(n: int, src: str = "A", dst: str = "C", piv: str = "B") -> list[Move]:
    moves: list[Move] = []

    def solve(k: int, s: str, d: str, p: str) -> None:
        if k == 0:
            return
        solve(k - 1, s, p, d)
        moves.append((k, s, d))
        solve(k - 1, p, d, s)

    solve(n, src, dst, piv)
    return moves


# https://www.geeksforgeeks.org/recursive-tower-hanoi-using-4-pegs-rods/
def hanoi4(n: int, src: str = "A", dst: str = "D", piv1: str = "B", piv2: str = "C") -> list[Move]:
    moves: list[Move] = []

    def solve(k: int, s: str, d: str, p1: str, p2: str) -> None:
        if k == 0:
            return
        if k == 1:
            moves.append((1, s, d))
            return
        solve(k - 2, s, p1, d, p2)
        moves.append((k - 1, s, p2))
        moves.append((k, s, d))
        moves.append((k - 1, p2, d))
        solve(k - 2, p1, d, s, p2)

    solve(n, src, dst, piv1, piv2)
    return moves
