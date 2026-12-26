from typing import Any


# https://en.wikipedia.org/wiki/Merge_sort
def sort(a: list[Any]) -> None:
    n = len(a)
    # create new array
    b = [0 for i in range(n)]
    mergesort_topdown(a, b, n)


def mergesort_topdown(a: list[Any], b: list[Any], n: int) -> None:
    copy_array(a, 0, n, b)
    split_merge_topdown(b, 0, n, a)


def split_merge_topdown(b: list[Any], begin: int, end: int, a: list[Any]) -> None:
    if end - begin < 2:
        return
    middle = (end + begin) // 2
    # sort left into B
    split_merge_topdown(a, begin, middle, b)
    # sort right into B
    split_merge_topdown(a, middle, end, b)
    # merge resulting runs from B into A
    merge(b, begin, middle, end, a)


def merge(a: list[Any], left: int, right: int, end: int, b: list[Any]) -> None:
    i, j = left, right
    # while elements in left or right runs
    for k in range(left, end):
        # left run head exists and is <= existing right run head
        if i < right and (j >= end or a[i] <= a[j]):
            b[k] = a[i]
            i += 1
        else:
            b[k] = a[j]
            j += 1


def copy_array(a: list[Any], begin: int, end: int, b: list[Any]) -> None:
    for k in range(begin, end):
        b[k] = a[k]
