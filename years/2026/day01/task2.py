from collections import defaultdict
from heapq import nsmallest
from math import prod


def solve(input_data: str) -> int | str:
    counts = defaultdict(int)
    for item_id in input_data.splitlines():
        counts[int(item_id)] += 1
    return prod(nsmallest(3, counts, key=counts.get))
