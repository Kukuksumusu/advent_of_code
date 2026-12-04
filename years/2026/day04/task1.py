def is_solvable_for_offset(code: str, index: int, seq_len: int) -> bool:
    candidate_char = code[index]
    for code_char in code[index + seq_len :: seq_len]:
        if candidate_char == "?":
            candidate_char = code_char
        elif code_char not in ("?", candidate_char):
            return False
    return True


def solve(input_data: str) -> int | str:
    res = 0
    for code in input_data.splitlines():
        for seq_len in range(1, len(code)):
            if all(is_solvable_for_offset(code, offset, seq_len) for offset in range(seq_len)):
                res += seq_len
                break
        else:
            # no sequence shorter than code itself
            res += len(code)
    return res
