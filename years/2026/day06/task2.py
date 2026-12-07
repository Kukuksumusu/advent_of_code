from collections import defaultdict, deque
from itertools import product
from math import isqrt


def distance(grid: dict[int, set[int]], start: int, end: int) -> int:
    queue = deque([(start, 0)])
    visited: set[int] = set()
    while queue:
        light, steps = queue.popleft()
        if light == end:
            return steps
        for neighbor in grid[light]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, steps + 1))
    raise ValueError("No path found")


def get_real_diff_from_local(
    target_diff_local: tuple[int, int],
    local_diffs: list[tuple[int, int]],
    real_diffs: list[tuple[int, int]],
) -> tuple[int, int]:
    for x_axis, y_axis in ((0, 1), (1, 0)):
        for x_sign, y_sign in product((1, -1), repeat=2):
            transformed_diffs = [(diff[x_axis] * x_sign, diff[y_axis] * y_sign) for diff in local_diffs]
            if transformed_diffs == real_diffs:
                return target_diff_local[x_axis] * x_sign, target_diff_local[y_axis] * y_sign

    raise ValueError("No grid orientation found")


def solve(input_data: str, *, is_test: bool = False) -> int | str:
    grid: dict[int, set[int]] = defaultdict(set)
    for row in input_data.splitlines():
        start, ends = row.split("-")
        start = int(start)
        ends = [int(x) for x in ends.split(",")]
        for end in ends:
            grid[start].add(end)
            grid[end].add(start)
    if is_test:
        coords = {
            1: (11, 20),
            2: (10, 22),
            3: (12, 20),
        }
        target_id = 7
    else:
        coords = {
            1: (47, 30),
            2: (29, 59),
            3: (56, 35),
        }
        target_id = 2026

    corners = [x for x in grid if len(grid[x]) == 2]
    grid_edge_len = isqrt(len(grid)) - 1
    if distance(grid, corners[0], corners[1]) == grid_edge_len:
        corner_1, corner_2 = corners[0], corners[1]
    else:
        corner_1, corner_2 = corners[0], corners[2]

    local_coords = {}
    # assume corner_1 = (0,0), corner_2 = (grid_edge_len, 0)
    for light in [*coords, target_id]:
        # (x, y) from (0, 0) -> x + y = dist_from_corner_1
        dist_from_corner_1 = distance(grid, corner_1, light)
        # (x, y) from (grid_edge_len, 0) -> (grid_edge_len - x) + y = dist_from_corner_2
        dist_from_corner_2 = distance(grid, corner_2, light)
        # 2 * x = dist_from_corner_1 - dist_from_corner_2 + grid_edge_len -> solve for x
        x = (dist_from_corner_1 - dist_from_corner_2 + grid_edge_len) // 2
        # x + y = dist_from_corner_1 -> solve for y
        y = dist_from_corner_1 - x
        local_coords[light] = (x, y)

    local_diffs = [(local_coords[1][0] - local_coords[x][0], local_coords[1][1] - local_coords[x][1]) for x in [2, 3]]
    real_diffs = [(coords[1][0] - coords[x][0], coords[1][1] - coords[x][1]) for x in [2, 3]]

    target_diff = get_real_diff_from_local(
        (local_coords[target_id][0] - local_coords[1][0], local_coords[target_id][1] - local_coords[1][1]),
        local_diffs,
        real_diffs,
    )
    x = coords[1][0] + target_diff[0]
    y = coords[1][1] + target_diff[1]
    return f"{x},{y}"
