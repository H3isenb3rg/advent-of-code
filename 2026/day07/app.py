from __future__ import annotations

import pathlib

from locations import LocationCatalog


# https://adventofcode.com/2026/day/7
def get_input():
    # return pathlib.Path("example1.txt").read_text().strip().splitlines()
    return pathlib.Path("input1.txt").read_text().strip().splitlines()


def parse_catalog():
    raw_input_strings = get_input()
    catalog = LocationCatalog()
    for raw_string in raw_input_strings:
        catalog.add_new_raw_string(raw_string)

    catalog.normalize_nodes()

    return catalog


def part1():
    catalog = parse_catalog()
    shovel = catalog._get_coordinates("SHOVEL", set())
    print(shovel)


def part2():
    catalog = parse_catalog()
    x = catalog._get_coordinates("X", set())
    print(x)


part2()
