from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from collections import defaultdict
from collections.abc import Iterable

_logger = logging.getLogger(__name__)


class Location(ABC):
    name: str
    coordinates: tuple[int, int] | None

    def __init__(self) -> None:
        super().__init__()
        self.coordinates = None

    def __repr__(self) -> str:
        return str(self)

    def get_coordinates(self, catalog: LocationCatalog, already_requested: set[str]) -> tuple[int, int]:
        if self.coordinates:
            return self.coordinates
        self.coordinates = self._get_coordinates(catalog, already_requested)
        return self.coordinates

    def __eq__(self, value: object):
        if not isinstance(self, value.__class__):
            return False
        return self.compare(value)

    @abstractmethod
    def compare(self, value): ...

    @abstractmethod
    def _get_coordinates(self, catalog: LocationCatalog, already_requested: set[str]) -> tuple[int, int]: ...

    @abstractmethod
    def get_derived_locations(self, name: str) -> Iterable[tuple[str, Location]]: ...

    @abstractmethod
    def has_already_requested(self, already_requested: set[str]): ...

    @abstractmethod
    def __hash__(self) -> int: ...

    @classmethod
    @abstractmethod
    def factory(cls, raw_string) -> tuple[str, Location]: ...


class PointLocation(Location):
    SENTENCE = " is at "
    x: int
    y: int

    def __init__(self, x: int, y: int):
        super().__init__()
        self.x, self.y = x, y

    @classmethod
    def factory(cls, raw_string) -> tuple[str, Location]:
        if not cls.is_raw_string_allowed(raw_string):
            raise ValueError("Cannot parse Point Location Object")
        name, raw_location = raw_string.split(cls.SENTENCE, 1)
        x, y = (int(i) for i in raw_location.split(","))
        return name, cls(x,y)

    def _get_coordinates(self, *args, **kwargs):
        return (self.x, self.y)

    def get_derived_locations(self, name: str) -> Iterable[tuple[str, Location]]:
        return []

    def compare(self, value: PointLocation):
        return self.x == value.x and self.y == value.y

    def __hash__(self) -> int:
        return hash((self.__class__.__name__, self.x, self.y))

    @classmethod
    def is_raw_string_allowed(cls, raw_string: str):
        return cls.SENTENCE in raw_string

    def __str__(self) -> str:
        return f"Point({self.x},{self.y})"

    def has_already_requested(self, already_requested: set[str]):
        return False


class RelativeLocation(Location):
    NAME_SPLIT = " is "
    RELATIVE_SPLIT = " from "

    relative_name: str
    x_increment: int
    y_increment: int

    def __init__(self, relative_name: str, x_increment: int, y_increment):
        super().__init__()
        self.relative_name = relative_name
        self.x_increment, self.y_increment = x_increment, y_increment

    @classmethod
    def factory(cls, raw_string: str) -> tuple[str, Location]:
        if not cls.is_raw_string_allowed(raw_string):
            raise ValueError("Cannot parse Relative Location Object")
        name, raw_relative = raw_string.split(cls.NAME_SPLIT, 1)
        raw_increment, relative_name = raw_relative.split(cls.RELATIVE_SPLIT, 1)
        x_increment, y_increment = (int(i) for i in raw_increment.split(",", 1))
        return name, cls(relative_name, x_increment, y_increment)

    def _get_coordinates(self, catalog: LocationCatalog, already_requested: set[str]):
        start_coordinates = catalog._get_coordinates(self.relative_name, already_requested)
        return (start_coordinates[0] + self.x_increment, start_coordinates[1] + self.y_increment)

    def get_derived_locations(self, name) -> Iterable[tuple[str, Location]]:
        raw_string = f"{self.relative_name} is {-self.x_increment},{-self.y_increment} from {name}"
        return [self.factory(raw_string)]

    def compare(self, value: RelativeLocation):
        return (
            self.relative_name == value.relative_name
            and self.x_increment == value.x_increment
            and self.y_increment == value.y_increment
        )

    def anonymous_hash(self) -> int:
        return hash((self.__class__.__name__, self.relative_name, self.x_increment, self.y_increment))

    def __hash__(self) -> int:
        return hash((self.__class__.__name__, self.relative_name, self.x_increment, self.y_increment))

    def has_already_requested(self, already_requested: set[str]):
        return self.relative_name in already_requested

    @classmethod
    def is_raw_string_allowed(cls, raw_string: str):
        return cls.NAME_SPLIT in raw_string and cls.RELATIVE_SPLIT in raw_string

    def __str__(self) -> str:
        return f"Relative([{self.x_increment},{self.y_increment}] from {self.relative_name})"


class InverseMedianLocation(Location):
    def __init__(self, original: str, other: str) -> None:
        super().__init__()
        self.original = original
        self.other = other

    @classmethod
    def factory(cls, raw_string: str) -> tuple[str, Location]:
        raise ValueError("Should be created from a string")

    def _get_coordinates(self, catalog: LocationCatalog, already_requested: set[str]) -> tuple[int, int]:
        original_coord = catalog._get_coordinates(self.original, already_requested)
        other_coord = catalog._get_coordinates(self.other, already_requested)

        x = 2 * original_coord[0] - other_coord[0]
        y = 2 * original_coord[1] - other_coord[1]
        return x, y

    def get_derived_locations(self, name) -> Iterable[tuple[str, Location]]:
        return [MedianLocation.factory(f"{self.original} is between {name} and {self.other}")]

    def compare(self, value: InverseMedianLocation):
        return self.original == value.original and self.other == value.other

    def has_already_requested(self, already_requested: set[str]):
        return bool(already_requested.intersection({self.original, self.other}))

    def __hash__(self) -> int:
        return hash((self.__class__.__name__, self.original, self.other))

    def __str__(self) -> str:
        return f"InverseMedian({self.original} - {self.other})"


class MedianLocation(Location):
    BETWEEN_SPLIT = " is between "
    AND_SPLIT = " and "

    between_1: str
    between_2: str

    def __init__(self, between_1: str, between_2: str):
        super().__init__()
        self.between_1, self.between_2 = between_1, between_2

    @classmethod
    def factory(cls, raw_string: str):
        if not cls.is_raw_string_allowed(raw_string):
            raise ValueError("Cannot parse Median Location Object")
        name, raw_between = raw_string.split(cls.BETWEEN_SPLIT, 1)
        between_1, between_2 = raw_between.split(cls.AND_SPLIT, 1)
        return name, cls(between_1, between_2)

    @classmethod
    def is_raw_string_allowed(cls, raw_string: str):
        return cls.BETWEEN_SPLIT in raw_string and cls.AND_SPLIT in raw_string

    def _get_coordinates(self, catalog: LocationCatalog, already_requested: set[str]) -> tuple[int, int]:
        coordinates_1 = catalog._get_coordinates(self.between_1, already_requested)
        coordinates_2 = catalog._get_coordinates(self.between_2, already_requested)

        return ((coordinates_1[0] + coordinates_2[0]) // 2, (coordinates_1[1] + coordinates_2[1]) // 2)

    def get_derived_locations(self, name: str) -> Iterable[tuple[str, Location]]:
        return [
            (self.between_1, InverseMedianLocation(name, self.between_2)),
            (self.between_2, InverseMedianLocation(name, self.between_1)),
        ]

    def compare(self, value: MedianLocation):
        return hash(self) == hash(value)

    def has_already_requested(self, already_requested: set[str]):
        return bool(already_requested.intersection({self.between_1, self.between_2}))

    def __hash__(self):
        sorted_betweens = sorted([self.between_1, self.between_2])
        return hash((self.__class__.__name__, sorted_betweens[0], sorted_betweens[1]))

    def __str__(self) -> str:
        return f"Median({self.between_1} - {self.between_2})"


class LocationCatalog:
    coordinates: dict[str, tuple[int,int]]
    catalog: dict[str, set[Location]]

    def __init__(self) -> None:
        self.all_locations = set()
        self.coordinates = {}
        self.catalog = defaultdict(set)

    def add_new_raw_string(self, raw_string: str):
        name, location = parse_location_object(raw_string)
        self.add_new_node(name, location)

    def add_new_coordinates(self, name: str, new_coordinates: tuple[int,int]):
        if curr_coordinates := self.coordinates.get(name):
            if curr_coordinates != new_coordinates:
                pass
        else:
            self.coordinates[name] = new_coordinates

    def add_new_node(self, name: str, location: Location):
        if isinstance(location, PointLocation):
            pass
        self.catalog[name].add(location)

        # Expand Derived nodes from new location
        for derived_name, derived_loc in location.get_derived_locations(name):
            self.catalog[derived_name].add(derived_loc)

    def normalize_nodes(self):
        self.fill_coordinates()

        for overlap_set in self.get_overlaps():
            for curr_name in overlap_set:
                curr_name_coordinates = self.coordinates.get(curr_name)
                for item_name in overlap_set - {curr_name}:
                    self.catalog[item_name].update(self.catalog[curr_name])

                    # Update Coordinates
                    if curr_name_coordinates:
                        self.add_new_coordinates(item_name, curr_name_coordinates)

    def fill_coordinates(self):
        for name, location_items in self.catalog.items():
            for loc in location_items:
                if isinstance(loc, PointLocation):
                    coordinates = loc._get_coordinates()
                    if curr_coordinates := self.coordinates.get(name):
                        if coordinates != curr_coordinates:
                            pass
                    else:
                        self.coordinates[name] = coordinates

    def get_coordinates(self, loc_name: str, already_requested: set[str]):
        if coordinates := self.coordinates.get(loc_name):
            return coordinates
        result = self._get_coordinates(loc_name, already_requested)
        self.coordinates[loc_name] = result
        return result

    def _get_coordinates(self, loc_name: str, already_requested: set[str]):
        if loc_name not in self.catalog:
            raise ValueError(f"{loc_name} -> not in catalog")

        if loc_name in already_requested:
            raise ValueError(f"{loc_name} already requested")

        for location in self.catalog[loc_name]:
            if location.has_already_requested(already_requested):
                continue
            try:
                return location.get_coordinates(self, already_requested | {loc_name})
            except Exception as e:
                _logger.exception(e.args[0], exc_info=False)
        raise ValueError(f"Could not find any available item of {loc_name}: {self.catalog[loc_name]}")

    def get_overlaps(self):
        overlaps: dict[Location, set[str]] = defaultdict(set)
        for name, locations in self.catalog.items():
            for l in locations:
                overlaps[l].add(name)

        return [s for s in overlaps.values() if len(s) > 1]


LOCATION_CLASSES = (PointLocation, RelativeLocation, MedianLocation)


def parse_location_object(raw_string: str) -> tuple[str, Location]:
    for loc_class in LOCATION_CLASSES:
        if loc_class.is_raw_string_allowed(raw_string):
            return loc_class.factory(raw_string)
    raise ValueError("Could not parse any location object from string")
