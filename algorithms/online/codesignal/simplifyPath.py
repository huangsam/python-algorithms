def simplifyPath(path: str) -> str:
    tokens = path.split("/")
    simple: list[str] = []
    for token in tokens:
        if token == "." or len(token) == 0:
            continue
        elif token == "..":
            if len(simple) > 0:
                simple.pop()
            continue
        simple.append(token)
    return "/" + "/".join(simple)
