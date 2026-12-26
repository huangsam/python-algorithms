import heapq


def kthLargestElement(nums: list[int], k: int) -> int:
    h: list[int] = []
    for num in nums:
        heapq.heappush(h, num)
        if len(h) > k:
            heapq.heappop(h)
    popped = heapq.heappop(h)
    return popped
