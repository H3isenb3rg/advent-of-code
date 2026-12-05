from __future__ import annotations

import pathlib
from typing import Iterable

from operations import Operation

# https://adventofcode.com/2026/day/5
def get_input():
    # return pathlib.Path("example1.txt").read_text().strip().split()
    return pathlib.Path("input1.txt").read_text().strip().split()

def part1():
    raw_input = get_input()
    operations = [Operation.operation_factory(o) for o in raw_input]

    explorer = ResultsExplorer(operations)
    explorer.explore_numbers_max_presses(0, 3)
    print(sum(explorer.results))

def part2():
    raw_input = get_input()
    operations = [Operation.operation_factory(o, 4) for o in raw_input]

    explorer = ResultsExplorer(operations)
    explorer.explore_numbers(0)
    print(sum(explorer.results))

class ResultsExplorer:
    operations: set[Operation]
    results = set[int]

    def __init__(self, operations: Iterable[Operation]):
        self.operations = set(operations)
        self.results = set()

    def explore_numbers_max_presses(self, input_number: int, total_presses: int):
        if total_presses <= 0:
            return

        for op in self.operations:
            result = op.compute(input_number)
            self.results.add(result)
            if result != input_number:
                self.explore_numbers_max_presses(result, total_presses-1)

    def explore_numbers(self, input_number: int):
        """Same solution as above but recursion is not feasible."""
        to_explore = {input_number}
        while to_explore:
            curr_number = to_explore.pop()
            for op in self.operations:
                result = op.compute(curr_number)
                if result in self.results:
                    continue  # Number already explored
                self.results.add(result)
                to_explore.add(result)

part2()
