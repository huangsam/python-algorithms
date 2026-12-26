def permutations(content: str, r: int | None = None) -> list[str]:
    rval = r if r is not None else len(content)
    if rval == 0:
        return []

    result: list[str] = []
    path: list[str] = []
    used: set[int] = set()

    def backtrack() -> None:
        if len(path) == rval:
            result.append("".join(path))
            return
        for ix, char in enumerate(content):
            if ix in used:
                continue
            path.append(char)
            used.add(ix)
            backtrack()
            used.remove(ix)
            path.pop()

    backtrack()
    return sorted(result)


def combinations(content: str, r: int | None = None) -> list[str]:
    rval = r if r is not None else len(content)
    if rval == 0:
        return []

    result: list[str] = []
    path: list[str] = []

    def backtrack(start: int) -> None:
        if len(path) == rval:
            result.append("".join(path))
            return
        for ix in range(start, len(content)):
            path.append(content[ix])
            backtrack(ix + 1)
            path.pop()

    backtrack(0)
    return sorted(result)
