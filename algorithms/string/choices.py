def permutations(content: str, r: int | None = None):
    rval = r if r is not None else len(content)
    if rval == 0:
        return []

    result = []
    path = []
    used = set()

    def backtrack():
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


def combinations(content: str, r: int | None = None):
    rval = r if r is not None else len(content)
    if rval == 0:
        return []

    result = []
    path = []

    def backtrack(start: int):
        if len(path) == rval:
            result.append("".join(path))
            return
        for ix in range(start, len(content)):
            path.append(content[ix])
            backtrack(ix + 1)
            path.pop()

    backtrack(0)
    return sorted(result)
