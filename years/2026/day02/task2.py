from collections import Counter


def solve(input_data: str) -> int | str:
    color_counts = Counter(input_data.strip())
    distance = 6 * color_counts["r"]
    # The previous color is five steps forward. Each skipped color reduces that distance by one.
    # hence the distance is 5 - skipped
    skipped = 0
    for color in reversed("oygbv"):
        if color_counts[color] == 0:
            skipped += 1
            continue
        distance += 5 - skipped
        skipped = 0
        distance += 6 * (color_counts[color] - 1)
    return distance
