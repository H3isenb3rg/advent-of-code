from __future__ import annotations

import pathlib

from locations import LocationCatalog, parse_location_object, Location
from collections import defaultdict


# https://adventofcode.com/2026/day/7
def get_input():
    # return pathlib.Path("example1.txt").read_text().strip().splitlines()
    return pathlib.Path("input1.txt").read_text().strip().splitlines()


def parse_catalog():
    raw_input_strings = get_input()
    all_locations = {parse_location_object(string) for string in raw_input_strings}

    # Second pass to extract derivate locations
    for l in set(all_locations):
        for derived_location in l.get_derived_locations():
            if derived_location not in all_locations:
                all_locations.add(derived_location)

    # Check overlaps
    overlaps = get_overlaps(all_locations)
    # Rename overlapping

    return LocationCatalog(all_locations)


def part1():
    catalog = parse_catalog()
    shovel = catalog.get_coordinates("SHOVEL", set())
    print(shovel)


def part2():
    catalog = parse_catalog()
    x = catalog.get_coordinates("X", set())
    print(x)


part2()
