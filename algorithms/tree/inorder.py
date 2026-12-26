from collections import deque
from typing import Any

from algorithms.collections.tree import TreeNode


def inorder_recursive(root: TreeNode | None) -> list[Any]:
    """Performs recursive inorder traversal of a binary tree."""
    if root is None:
        return []
    result = inorder_recursive(root.left)
    result.append(root.value)
    result.extend(inorder_recursive(root.right))
    return result


# https://www.geeksforgeeks.org/inorder-tree-traversal-without-recursion/
def inorder_iterative(root: TreeNode) -> list[Any]:
    """Performs iterative inorder traversal of a binary tree."""
    visited: list[Any] = []
    c: TreeNode | None = root
    s: deque[TreeNode] = deque()
    while c is not None or len(s) > 0:
        while c is not None:
            s.append(c)
            c = c.left
        c = s.pop()
        visited.append(c.value)
        c = c.right
    return visited
