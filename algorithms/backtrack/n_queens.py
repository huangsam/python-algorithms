# https://www.geeksforgeeks.org/n-queen-problem-backtracking-3/
def n_queens(board: list[list[int]]) -> bool:
    """Solves the N-Queens problem using backtracking."""
    n = len(board)
    rows: set[int] = set()
    diag1: set[int] = set()  # row - col
    diag2: set[int] = set()  # row + col

    def backtrack(col: int) -> bool:
        if col >= n:
            return True

        for row in range(n):
            d1 = row - col
            d2 = row + col
            if row in rows or d1 in diag1 or d2 in diag2:
                continue

            board[row][col] = 1
            rows.add(row)
            diag1.add(d1)
            diag2.add(d2)

            if backtrack(col + 1):
                return True

            board[row][col] = 0
            rows.remove(row)
            diag1.remove(d1)
            diag2.remove(d2)

        return False

    return backtrack(0)
