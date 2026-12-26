def lcs_rec(astr: str, bstr: str) -> int:
    def helper(aind: int, bind: int) -> int:
        if aind < 0 or bind < 0:
            return 0

        if astr[aind] == bstr[bind]:
            match = 1 + helper(aind - 1, bind - 1)
            return match

        alcs = helper(aind - 1, bind)
        blcs = helper(aind, bind - 1)
        return max(alcs, blcs)

    return helper(len(astr) - 1, len(bstr) - 1)


# https://algorithms.tutorialhorizon.com//dynamic-programming-longest-common-subsequence/
def lcs_dp(astr: str, bstr: str) -> int:
    alen, blen = len(astr), len(bstr)
    matches = [[0] * (blen + 1) for _ in range(alen + 1)]
    for i in range(1, alen + 1):
        for j in range(1, blen + 1):
            if astr[i - 1] == bstr[j - 1]:
                matches[i][j] = 1 + matches[i - 1][j - 1]
            else:
                alcs = matches[i - 1][j]
                blcs = matches[i][j - 1]
                matches[i][j] = max(alcs, blcs)
    return matches[-1][-1]
