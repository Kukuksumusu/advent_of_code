from bisect import bisect_left, bisect_right


def has_tree(row: list[int], position: int) -> bool:
    index = bisect_left(row, position)
    return index < len(row) and row[index] == position


def solve(input_data: str) -> int | str:
    forest = []
    for line in input_data.splitlines():
        forest.append([e for e, c in enumerate(line) if c == "#"])
    height = len(forest)
    squares = 0
    for y_top_left in range(height - 1):
        for x_top_left in range(len(forest[y_top_left])):
            left_col = forest[y_top_left][x_top_left]
            top_left = (y_top_left, left_col)
            # The row offset cannot push the bottom-left corner past column zero.
            last_top_right_row = min(height - 1, y_top_left + left_col)
            for y_top_right in range(y_top_left, last_top_right_row + 1):
                for x_top_right in range(bisect_right(forest[y_top_right], left_col), len(forest[y_top_right])):
                    top_right = (y_top_right, forest[y_top_right][x_top_right])
                    diff = (top_right[0] - top_left[0], top_right[1] - top_left[1])
                    bottom_left = (top_left[0] + diff[1], top_left[1] - diff[0])
                    bottom_right = (bottom_left[0] + diff[0], bottom_left[1] + diff[1])

                    if bottom_right[0] >= height:
                        break
                    if has_tree(forest[bottom_right[0]], bottom_right[1]) and has_tree(
                        forest[bottom_left[0]], bottom_left[1]
                    ):
                        squares += 1
    return squares
