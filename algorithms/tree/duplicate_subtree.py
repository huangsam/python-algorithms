# https://www.geeksforgeeks.org/check-binary-tree-contains-duplicate-subtrees-size-2/
from algorithms.collections.tree import TreeNode


def duplicate_subtree(root: TreeNode | None) -> bool:
    _, _, answer = _duplicate_subtree_work(root)
    return answer


def _duplicate_subtree_work(root: TreeNode | None) -> tuple[str, set[str], bool]:
    if root is None:
        return "", set(), False

    left_post, left_seen, left_dup = _duplicate_subtree_work(root.left)
    right_post, right_seen, right_dup = _duplicate_subtree_work(root.right)

    seq = left_post + right_post + str(root.value)
    seen = left_seen | right_seen | {seq}
    dup = left_dup or right_dup or any(len(post_seq) > 1 for post_seq in left_seen & right_seen)

    return seq, seen, dup
