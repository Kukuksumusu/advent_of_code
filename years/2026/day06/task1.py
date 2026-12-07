from collections import defaultdict


def solve(input_data: str) -> int | str:
    grid: dict[int, set[int]] = defaultdict(set)
    for row in input_data.splitlines():
        start, ends = row.split("-")
        start = int(start)
        ends = [int(x) for x in ends.split(",")]
        for end in ends:
            grid[start].add(end)
            grid[end].add(start)

    while len(grid) > 1:
        for border_light in [light for light, connections in grid.items() if len(connections) < 4]:
            neighbours = grid.pop(border_light)
            for neighbour in neighbours:
                grid[neighbour].discard(border_light)
    return next(iter(grid))
