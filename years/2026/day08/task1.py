def extend_seed(seed: str, step: int) -> str:
    return f"{seed}{seed[step - 1 : (2 * step) - 1][::-1]}"


def solve(input_data: str) -> int | str:
    seed, start, length = (line.split(": ")[1] for line in input_data.splitlines())
    start, length = int(start) - 1, int(length)
    step = 1
    while len(seed) < start + length:
        seed = extend_seed(seed, step)
        step += 1
    return seed[start : start + length]
