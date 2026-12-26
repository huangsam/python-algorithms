# https://www.geeksforgeeks.org/given-array-strings-find-strings-can-chained-form-circle/
# https://www.geeksforgeeks.org/find-array-strings-can-chained-form-circle-set-2/
def can_chain(words: list[str]) -> bool:
    first_map: dict[str, set[str]] = {}
    for word in words:
        ch = word[0]
        if ch not in first_map:
            first_map[ch] = set()
        first_map[ch].add(word)
    seen: set[str] = set()

    def helper(cur_word: str) -> bool:
        if len(words) == len(seen):
            return True
        if cur_word in seen:
            return False
        seen.add(cur_word)
        lch = cur_word[-1]
        if lch not in first_map:
            return False
        for next_word in first_map[lch]:
            if helper(next_word):
                return True
        return False

    return helper(words[0])
