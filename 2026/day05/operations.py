from __future__ import annotations

from abc import ABC, abstractmethod

import math

# https://adventofcode.com/2026/day/5
class Operation(ABC):
    raw_button: str
    max_digits: int

    def __init__(self, raw_button: str, max_digits: int = 1):
        super().__init__()
        self.raw_button = raw_button
        self.max_digits = max_digits

    @abstractmethod
    def _compute(self, input_number: int) -> int:
        ...

    def compute(self, input_number: int) -> int:
        result = self._compute(input_number)
        if self.max_digits and result // (10**(self.max_digits)) > 0:
            return input_number
        return result

    def __str__(self):
        return self.raw_button

    def __repr__(self):
        return f"{self.__class__.__name__}({self.raw_button})"

    def __hash__(self):
        return hash(self.__repr__())

    @classmethod
    def operation_factory(cls, raw_button: str, max_digits = None):
        raw_button = raw_button.strip()
        if raw_button.startswith("["):
            raw_button = raw_button[1:]
        if raw_button.endswith("]"):
            raw_button = raw_button[:-1]

        if raw_button.startswith("*"):
            return Multiply(raw_button, max_digits)

        if raw_button.startswith("/"):
            return Divide(raw_button, max_digits)

        if raw_button == "oct":
            return Octane(raw_button, max_digits)

        if raw_button == "bksp":
            return Backspace(raw_button, max_digits)

        if "->" in raw_button:
            return Replace(raw_button, max_digits)

        return Append(raw_button, max_digits)

class Append(Operation):
    number: int

    def __init__(self, raw_button, max_digits):
        super().__init__(raw_button, max_digits)
        self.number = int(raw_button)

    def _compute(self, input_number):
        return (input_number*10) + self.number

class Multiply(Operation):
    number: int

    def __init__(self, raw_button, max_digits):
        super().__init__(raw_button, max_digits)
        self.number = int(raw_button[1:])

    def _compute(self, input_number):
        return input_number * self.number

class Divide(Operation):
    number: int

    def __init__(self, raw_button, max_digits):
        super().__init__(raw_button, max_digits)
        self.number = int(raw_button[1:])

    def _compute(self, input_number):
        return input_number // self.number

class Replace(Operation):
    old: int
    new: int

    def __init__(self, raw_button, max_digits):
        super().__init__(raw_button, max_digits)
        self.old, self.new = raw_button.split("->", 1)

    def _compute(self, input_number):
        return int(str(input_number).replace(self.old, self.new))

class Octane(Operation):
    past_results: dict[int, int]

    def __init__(self, raw_button, max_digits):
        super().__init__(raw_button, max_digits)
        self.past_results = {}

    def _compute(self, input_number):
        if input_number < 8:
            return input_number
        if input_number in self.past_results:
            return self.past_results[input_number]

        exp = int(math.log(input_number, 8))
        power_res = (8**exp)
        curr_result = input_number//power_res
        next_number = input_number - (power_res*curr_result)
        result = self._compute(next_number) + curr_result * (10**exp)
        self.past_results[input_number] = result
        return result

class Backspace(Operation):

    def _compute(self, input_number):
        return input_number // 10
