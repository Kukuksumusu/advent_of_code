from bisect import bisect_left
from itertools import product


def solve_original(input_data: str) -> int | str:
    forest = []
    for line in input_data.splitlines():
        forest.append([c == "#" for c in line])
    height, width = len(forest), len(forest[0])
    squares = 0
    for x, y in product(range(width - 1), range(height - 1)):
        if not forest[y][x]:
            continue
        for side in range(1, min(width - x, height - y)):
            if all([forest[y + side][x], forest[y][x + side], forest[y + side][x + side]]):
                squares += 1

    return squares


def has_tree(row: list[int], position: int) -> bool:
    index = bisect_left(row, position)
    return index < len(row) and row[index] == position


def solve(input_data: str) -> int | str:
    forest = []
    for line in input_data.splitlines():
        forest.append([e for e, c in enumerate(line) if c == "#"])
    height = len(forest)
    squares = 0
    for y in range(height - 1):
        for i in range(len(forest[y]) - 1):
            for j in range(i + 1, len(forest[y])):
                top_left, top_right = forest[y][i], forest[y][j]
                edge_len = top_right - top_left
                bottom_y = y + edge_len
                if bottom_y >= height:
                    break
                bottom_row = forest[bottom_y]
                if has_tree(bottom_row, top_left) and has_tree(bottom_row, top_right):
                    squares += 1
    return squares
