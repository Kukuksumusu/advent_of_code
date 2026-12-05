from abc import ABC, abstractmethod
from collections import deque
from re import findall


class Operation(ABC):
    @abstractmethod
    def execute(self, current_number: int) -> int:
        raise NotImplementedError


class Number(Operation):
    def __init__(self, value: str):
        self.value = value

    def execute(self, current_number: int) -> int:
        return int(f"{current_number}{self.value}")


class Times(Operation):
    def __init__(self, value: str):
        self.value = int(value)

    def execute(self, current_number: int) -> int:
        return current_number * self.value


class Div(Operation):
    def __init__(self, value: str):
        self.value = int(value)

    def execute(self, current_number: int) -> int:
        return current_number // self.value


class Replace(Operation):
    def __init__(self, value: str):
        self.to_replace, self.replace_with = value.split("->")

    def execute(self, current_number: int) -> int:
        return int(str(current_number).replace(self.to_replace, self.replace_with))


class Oct(Operation):
    def execute(self, current_number):
        return int(f"{current_number:o}")


class Bcksp(Operation):
    def execute(self, current_number):
        return current_number // 10


def parse_button(button: str) -> Operation:
    if button.isdigit():
        return Number(button)
    if button.startswith("*"):
        return Times(button[1:])
    if button.startswith("/"):
        return Div(button[1:])
    if "->" in button:
        return Replace(button)
    if button == "oct":
        return Oct()
    if button == "bksp":
        return Bcksp()
    raise ValueError("Unknown button")


def solve(input_data: str) -> int | str:
    buttons = findall(r"\[([^\]]+)\]", input_data)
    operations = [parse_button(b) for b in buttons]
    reachable_numbers = {0}
    numbers_to_try: deque[tuple[int, int]] = deque()
    numbers_to_try.append((0, 1))
    while numbers_to_try:
        current, press_number = numbers_to_try.popleft()
        for op in operations:
            new_number = op.execute(current)
            if new_number in reachable_numbers:
                continue
            reachable_numbers.add(new_number)
            if press_number < 3:
                numbers_to_try.append((new_number, press_number + 1))
    return sum(reachable_numbers)
