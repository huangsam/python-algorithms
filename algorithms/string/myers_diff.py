from typing import Any


def myers_diff(source: list | str, destination: list | str) -> list[tuple[str, Any]]:
    """Compute the minimal edit sequence using Myers Diff algorithm."""
    n, m = len(source), len(destination)
    frontier = {1: 0}
    trace: list[dict[int, int]] = []

    def backtrack() -> list[tuple[str, Any]]:
        x, y = n, m
        script: list[tuple[str, Any]] = []

        # Invariant: (x, y) sits on the d-edit path; trace[d - 1] holds the previous frontier.
        for d in range(len(trace) - 1, -1, -1):
            k = x - y
            prev_frontier = trace[d - 1] if d > 0 else {1: 0}

            if k == -d or (k != d and prev_frontier[k - 1] < prev_frontier[k + 1]):
                prev_k = k + 1
            else:
                prev_k = k - 1

            prev_x = prev_frontier[prev_k]
            prev_y = prev_x - prev_k

            while x > prev_x and y > prev_y:
                script.append(("keep", source[x - 1]))
                x, y = x - 1, y - 1

            # Invariant: after rewinding the snake, x > prev_x is a delete; otherwise an insert.
            if d > 0:
                if x > prev_x:
                    script.append(("delete", source[x - 1]))
                else:
                    script.append(("insert", destination[y - 1]))
                x, y = prev_x, prev_y

        return script[::-1]

    # Invariant: frontier[k] is the furthest x reached on diagonal k = x - y using at most d edits.
    for d in range(n + m + 1):
        v_copy = frontier.copy()
        for k in range(-d, d + 1, 2):
            if k == -d or (k != d and v_copy[k - 1] < v_copy[k + 1]):
                x = v_copy[k + 1]
            else:
                x = v_copy[k - 1] + 1
            y = x - k

            while x < n and y < m and source[x] == destination[y]:
                x, y = x + 1, y + 1
            frontier[k] = x

            if x >= n and y >= m:
                trace.append(frontier.copy())
                return backtrack()
        trace.append(frontier.copy())
    return []
