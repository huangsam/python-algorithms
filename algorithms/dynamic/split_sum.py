from algorithms.constants import MAX_INT

IndexCache = dict[tuple[int, int, int], int]


# https://www.geeksforgeeks.org/painters-partition-problem/
def split_sum(arr: list[int], k: int) -> int:
    right = len(arr)
    cache: IndexCache = {}

    def helper(rem_k: int, left: int) -> int:
        if (rem_k, left, right) in cache:
            return cache[(rem_k, left, right)]
        if rem_k == 1:
            result = cache[(rem_k, left, right)] = sum(arr[left:right])
            return result
        result = MAX_INT
        for i in range(left + 1, right):
            lval = cache[(rem_k, left, i)] = sum(arr[left:i])
            rval = cache[(rem_k - 1, i, right)] = helper(rem_k - 1, i)
            result = min(result, max(lval, rval))
        return result

    return helper(k, 0)
