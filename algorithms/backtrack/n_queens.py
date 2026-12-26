# https://www.geeksforgeeks.org/n-queen-problem-backtracking-3/
def n_queens(board: list[list[int]]) -> bool:
    """Solves the N-Queens problem using backtracking."""

    def is_safe(row: int, col: int) -> bool:
        for i in range(len(board)):
            if board[row][i] == 1:
                return False

        # Check upper diagonal
        for i, j in zip(range(row, -1, -1), range(col, -1, -1), strict=False):
            if board[i][j] == 1:
                return False

        # Check lower diagonal
        for i, j in zip(range(row, len(board), 1), range(col, -1, -1), strict=False):
            if board[i][j] == 1:
                return False

        return True

    def backtrack(col: int) -> bool:
        if col >= len(board):
            return True

        # Try all rows in current column
        for row in range(len(board)):
            if is_safe(row, col):
                board[row][col] = 1
                if backtrack(col + 1):
                    return True
                board[row][col] = 0
        return False

    return backtrack(0)
