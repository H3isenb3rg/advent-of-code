from __future__ import annotations

import pathlib

PLACEHOLDER = "?"

# https://adventofcode.com/2026/day/4
def get_input():
    # return pathlib.Path("example1.txt").read_text().strip().splitlines()
    return pathlib.Path("input1.txt").read_text().strip().splitlines()


s = [{(2, "B"), (4, "G")}, {(1, "V")}, {(1, "V")}]


class Barcode:
    raw_barcode: str
    chars: list[tuple[int, str]]
    chars_set: set[str]

    def __init__(self, raw_barcode: str) -> None:
        self.raw_barcode = raw_barcode
        self.chars = []
        self.chars_set = set()
        for i, c in enumerate(raw_barcode.strip()):
            self.chars.append((i, c))
            if c != PLACEHOLDER:
                self.chars_set.add(c)

    def _is_valid_program(self, program: set[tuple[int, str]]):
        """
        O(N)
        """
        encounters = set()
        for p in program:
            if p[0] in encounters:
                return False
            encounters.add(p[0])
        return True

    def extract_instructions(self):
        if len(self.chars_set) <= 0:
            return 1
        for slice_len in range(len(self.chars_set), len(self.raw_barcode)):
            slices = [
                {(t[0] - i, t[1]) for t in self.chars[i : i + slice_len] if t[1] != PLACEHOLDER}
                for i in range(0, len(self.chars), slice_len)
            ]
            merged = set().union(*slices)
            if self._is_valid_program(merged):
                return slice_len
        return len(self.raw_barcode)


def part1():
    res = 0
    raw_input = get_input()
    for i, raw_barcode in enumerate(raw_input, start=1):
        barcode = Barcode(raw_barcode)
        print(f"{i/len(raw_input)}) {raw_barcode}", end=" -> ")
        program_len = barcode.extract_instructions()
        print(program_len)
        res += program_len
    print(res)

def part2():
    raw_input = "".join(get_input())
    res = Barcode(raw_input).extract_instructions()
    print(res)

part2()
