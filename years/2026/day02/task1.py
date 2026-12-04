waypoints = {
    "r": 0,
    "o": 1,
    "y": 2,
    "g": 3,
    "b": 4,
    "v": 5,
}


def solve(input_data: str) -> int | str:
    current_waypoint = 0
    distance = 0
    for color in input_data.strip():
        next_waypoint = waypoints[color]
        distance += (next_waypoint - current_waypoint) % 6 or 6
        current_waypoint = next_waypoint
    return distance
