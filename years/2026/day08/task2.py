from math import isqrt


def step_needed(char_pos: int, seed_length: int) -> int:
    """Returns the step that generates char on char_pos"""
    if char_pos < seed_length:
        return 0
    return (isqrt(8 * (char_pos - seed_length) + 1) + 1) // 2


def step_start(step: int, seed_length: int) -> int:
    """Returns start char position for this step."""
    return (step - 1) * (step) // 2 + seed_length


def last_char_needed_for_step(step: int) -> int:
    """Returns index of last char needed for this step."""
    return step + step - 2


def resolve_char(pos: int, seed: str) -> str:
    seed_length = len(seed)
    if pos < seed_length:
        return seed[pos]
    step = step_needed(pos, seed_length)
    position_in_step = pos - step_start(step, seed_length)
    last_source_index = last_char_needed_for_step(step)
    return resolve_char(last_source_index - position_in_step, seed)


def solve(input_data: str) -> int | str:
    seed, start, length = (line.split(": ")[1] for line in input_data.splitlines())
    start = int(start) - 1 + 100000000000000
    end = start + int(length)

    return "".join([resolve_char(i, seed) for i in range(start, end)])
