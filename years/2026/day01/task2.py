from collections import Counter
from heapq import nsmallest
from math import prod


def solve(input_data: str) -> int | str:
    counts = Counter(int(item_id) for item_id in input_data.splitlines())
    return prod(nsmallest(3, counts, key=counts.__getitem__))
