import re


def solve(input_data: str) -> int | str:
    equations: list[dict[str, float]] = []
    results: list[tuple[float, float]] = []
    locations = set()
    for instruction in input_data.splitlines():
        if match := re.fullmatch(r"(?P<location>[A-Z]+) is at (?P<x>[+-]?[0-9]+),(?P<y>[+-]?[0-9]+)", instruction):
            equations.append({match["location"]: 1})
            results.append((int(match["x"]), int(match["y"])))
            locations.add(match["location"])
        elif match := re.fullmatch(
            r"(?P<location>[A-Z]+) is (?P<x>[+-][0-9]+),(?P<y>[+-][0-9]+) from (?P<origin>[A-Z]+)", instruction
        ):
            equations.append({match["location"]: 1, match["origin"]: -1})
            results.append((int(match["x"]), int(match["y"])))
            locations.add(match["location"])
            locations.add(match["origin"])

        elif match := re.fullmatch(
            r"(?P<location>[A-Z]+) is between (?P<first>[A-Z]+) and (?P<second>[A-Z]+)", instruction
        ):
            equations.append({match["location"]: 1, match["first"]: -0.5, match["second"]: -0.5})
            results.append((0, 0))
            locations.add(match["location"])
            locations.add(match["first"])
            locations.add(match["second"])

    import numpy as np

    locations = {location: e for e, location in enumerate(locations)}
    matrix = [np.zeros(len(locations)) for _ in range(len(equations))]
    for i in range(len(equations)):
        for loc, val in equations[i].items():
            matrix[i][locations[loc]] = val
    solution, *_ = np.linalg.lstsq(np.array(matrix), np.array(results))

    return f"{round(solution[locations['X']][0])},{round(solution[locations['X']][1])}"
