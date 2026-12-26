from collections.abc import Iterator, Sequence
from typing import TypeVar

T = TypeVar("T")


# https://www.geeksforgeeks.org/power-set/
def power_set(items: Sequence[T]) -> Iterator[list[T]]:
    N = len(items)
    # run 2 ** N possible combinations
    for i in range(2**N):
        combo = []
        for j in range(N):
            # test bit j of value i
            if (i >> j) & 1 == 1:
                combo.append(items[j])
        yield combo
