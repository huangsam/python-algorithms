#
# Definition for binary tree:
# class Tree:
#   def __init__(self, x):
#     self.value = x
#     self.left = None
#     self.right = None


from typing import Any


def leafSumFound(t: Any, s: int, prev_val: int) -> bool:
    if t is None:
        return False
    cur_val = t.value + prev_val
    if t.left is None and t.right is None:
        return bool(cur_val == s)
    left_found = leafSumFound(t.left, s, cur_val)
    right_found = leafSumFound(t.right, s, cur_val)
    return left_found or right_found


def hasPathWithGivenSum(t: Any, s: int) -> bool:
    if t is None and s == 0:
        return True
    return leafSumFound(t, s, 0)
