import re

type UNRESOLVED = Relative | Between


class Relative:
    def __init__(self, diff_x: int, diff_y: int, origin: str):
        self.diff_x = diff_x
        self.diff_y = diff_y
        self.origin = origin

    def resolve(self, coordinates: dict[str, tuple[int, int] | UNRESOLVED]) -> tuple[int, int] | None:
        origin = coordinates.get(self.origin)

        if isinstance(origin, tuple):
            return (origin[0] + self.diff_x, origin[1] + self.diff_y)
        return None


class Between:
    def __init__(self, first: str, second: str):
        self.first = first
        self.second = second

    def resolve(self, coordinates: dict[str, tuple[int, int] | UNRESOLVED]) -> tuple[int, int] | None:
        first, second = coordinates.get(self.first), coordinates.get(self.second)
        if isinstance(first, tuple) and isinstance(second, tuple):
            return ((first[0] + second[0]) // 2, (first[1] + second[1]) // 2)
        return None


def solve(input_data: str) -> int | str:
    coordinates: dict[str, tuple[int, int] | UNRESOLVED] = {}
    for instruction in input_data.splitlines():
        if match := re.fullmatch(r"(?P<location>[A-Z]+) is at (?P<x>[+-]?[0-9]+),(?P<y>[+-]?[0-9]+)", instruction):
            coordinates[match["location"]] = (int(match["x"]), int(match["y"]))
        elif match := re.fullmatch(
            r"(?P<location>[A-Z]+) is (?P<x>[+-][0-9]+),(?P<y>[+-][0-9]+) from (?P<origin>[A-Z]+)", instruction
        ):
            node = Relative(int(match["x"]), int(match["y"]), match["origin"])
            coordinates[match["location"]] = node.resolve(coordinates) or node

        elif match := re.fullmatch(
            r"(?P<location>[A-Z]+) is between (?P<first>[A-Z]+) and (?P<second>[A-Z]+)", instruction
        ):
            node = Between(match["first"], match["second"])
            coordinates[match["location"]] = node.resolve(coordinates) or node

    while not isinstance(coordinates["SHOVEL"], tuple):
        for location, value in coordinates.items():
            if not isinstance(value, tuple):
                coordinates[location] = value.resolve(coordinates) or value

    return f"{coordinates['SHOVEL'][0]},{coordinates['SHOVEL'][1]}"
