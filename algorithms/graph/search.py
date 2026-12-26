from collections import deque
from typing import Any

from algorithms.collections.graph import Graph


def bfs(graph: Graph, root: Any) -> list[Any]:
    dq = deque([root])
    visited = set()
    scanned = []
    while len(dq) > 0:
        node = dq.pop()
        if id(node) in visited:
            continue
        visited.add(id(node))
        for child in graph.get_children(node):
            if id(child) not in visited:
                dq.appendleft(child)
        scanned.append(node)
    return scanned


def dfs(graph: Graph, root: Any) -> list[Any]:
    dq = deque([root])
    visited = set()
    scanned = []
    while len(dq) > 0:
        node = dq.pop()
        if id(node) in visited:
            continue
        visited.add(id(node))
        for child in graph.get_children(node):
            if id(child) not in visited:
                dq.append(child)
        scanned.append(node)
    return scanned
