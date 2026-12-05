import re


def count_xmas(line):
    return len(re.findall(r"XMAS", line)) + len(re.findall(r"XMAS", line[::-1]))


def solve(input_data: str) -> int | str:
    res = 0
    lines = input_data.splitlines()
    size = len(lines)
    for i in range(size):
        res += count_xmas(lines[i])
        res += count_xmas("".join([x[i] for x in lines]))
        line1, line2, line3, line4 = [], [], [], []
        for j in range(size - i):
            line1.append(lines[i + j][j])
            line2.append(lines[j][i + j])
            line3.append(lines[size - (i + j) - 1][j])
            line4.append(lines[j + i][size - 1 - j])
        res += count_xmas("".join(line1))
        if i != 0:
            res += count_xmas("".join(line2))
        res += count_xmas("".join(line3))
        if i != 0:
            res += count_xmas("".join(line4))

    return res
