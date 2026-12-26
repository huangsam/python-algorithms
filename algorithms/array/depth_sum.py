from collections import deque
from typing import TypeAlias

NestedInt: TypeAlias = int | list["NestedInt"]


def depth_sum(a: list[NestedInt], weight: int = 1) -> int:
    result = 0
    for el in a:
        if isinstance(el, int):
            result += el * weight
        else:
            result += depth_sum(el, weight + 1)
    return result


def depth_sum_stack(a: list[NestedInt]) -> int:
    result = 0
    stack: deque[tuple[list[NestedInt], int]] = deque([(a, 1)])
    while stack:
        cur_list, cur_weight = stack.pop()
        for el in cur_list:
            if isinstance(el, int):
                result += el * cur_weight
            else:
                stack.append((el, cur_weight + 1))
    return result
