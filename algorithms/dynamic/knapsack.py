Item = tuple[int, int]
ItemList = list[Item]
ItemCache = dict[Item, int]


def knapsack_binary_rec(weight: int, items: ItemList) -> int:
    picked: set[int] = set()
    cache: ItemCache = {}

    def helper(rem_weight: int, n: int) -> int:
        result = 0
        if n == 0 or rem_weight == 0:
            return 0
        if (n, rem_weight) in cache:
            return cache[(n, rem_weight)]
        for ix, _val in enumerate(items):
            if ix in picked:
                continue
            iw, iv = items[ix]
            if iw <= rem_weight:
                picked.add(ix)
                used = iv + helper(rem_weight - iw, n - 1)
                not_used = helper(rem_weight, n - 1)
                result = max(result, used, not_used)
                picked.remove(ix)
            else:
                not_used = helper(rem_weight, n - 1)
                result = max(result, not_used)
        cache[(n, rem_weight)] = result
        return result

    return helper(weight, len(items))


# https://www.geeksforgeeks.org/0-1-knapsack-problem-dp-10/
def knapsack_binary_dp(weight: int, items: ItemList) -> int:
    N = len(items) + 1
    W = weight + 1
    value = [[0] * W for _ in range(N)]
    for i in range(1, N):
        for j in range(1, W):
            iw, iv = items[i - 1]
            not_used = value[i - 1][j]
            if iw <= j:
                used = iv + value[i - 1][j - iw]
                value[i][j] = max(used, not_used)
            else:
                value[i][j] = not_used
    return value[-1][-1]


# https://www.geeksforgeeks.org/unbounded-knapsack-repetition-items-allowed/
def knapsack_infinite(weight: int, items: ItemList) -> int:
    value = [0] * (weight + 1)
    for i in range(1, weight + 1):
        for iw, iv in items:
            if iw <= i:
                value[i] = max(value[i], iv + value[i - iw])
    return value[-1]
