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
        self.coordinates = self._get_coordinates(catalog, already_requested | {self.name})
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
    def get_derived_locations(self) -> Iterable[Location]: ...

    @abstractmethod
    def has_already_requested(self, already_requested: set[str]): ...

    @abstractmethod
    def anonymous_hash(self) -> int: ...

    @abstractmethod
    def __hash__(self) -> int: ...


class PointLocation(Location):
    SENTENCE = " is at "
    x: int
    y: int

    def __init__(self, raw_string: str):
        super().__init__()
        if not self.is_raw_string_allowed(raw_string):
            raise ValueError("Cannot parse Point Location Object")
        self.name, raw_location = raw_string.split(self.SENTENCE, 1)
        self.x, self.y = (int(i) for i in raw_location.split(","))

    def _get_coordinates(self, *args, **kwargs):
        return (self.x, self.y)

    def get_derived_locations(self) -> Iterable[Location]:
        return []

    def compare(self, value: PointLocation):
        return self.x == value.x and self.y == value.y

    def anonymous_hash(self) -> int:
        return hash((self.__class__.__name__, self.x, self.y))

    def __hash__(self) -> int:
        return hash((self.__class__.__name__, self.name, self.x, self.y))

    @classmethod
    def is_raw_string_allowed(cls, raw_string: str):
        return cls.SENTENCE in raw_string

    def __str__(self) -> str:
        return f"{self.name}({self.x},{self.y})"

    def has_already_requested(self, already_requested: set[str]):
        return False


class RelativeLocation(Location):
    NAME_SPLIT = " is "
    RELATIVE_SPLIT = " from "

    relative_name: str
    x_increment: int
    y_increment: int

    def __init__(self, raw_string: str):
        super().__init__()
        if not self.is_raw_string_allowed(raw_string):
            raise ValueError("Cannot parse Relative Location Object")
        self.name, raw_relative = raw_string.split(self.NAME_SPLIT, 1)
        raw_increment, self.relative_name = raw_relative.split(self.RELATIVE_SPLIT, 1)
        self.x_increment, self.y_increment = (int(i) for i in raw_increment.split(",", 1))

    def _get_coordinates(self, catalog: LocationCatalog, already_requested: set[str]):
        start_coordinates = catalog.get_coordinates(self.relative_name, already_requested)
        return (start_coordinates[0] + self.x_increment, start_coordinates[1] + self.y_increment)

    def get_derived_locations(self) -> Iterable[Location]:
        raw_string = f"{self.relative_name} is {-self.x_increment},{-self.y_increment} from {self.name}"
        yield RelativeLocation(raw_string)

    def compare(self, value: RelativeLocation):
        return (
            self.relative_name == value.relative_name
            and self.x_increment == value.x_increment
            and self.y_increment == value.y_increment
        )

    def anonymous_hash(self) -> int:
        return hash((self.__class__.__name__, self.relative_name, self.x_increment, self.y_increment))

    def __hash__(self) -> int:
        return hash((self.__class__.__name__, self.name, self.relative_name, self.x_increment, self.y_increment))

    def has_already_requested(self, already_requested: set[str]):
        return self.relative_name in already_requested

    @classmethod
    def is_raw_string_allowed(cls, raw_string: str):
        return cls.NAME_SPLIT in raw_string and cls.RELATIVE_SPLIT in raw_string

    def __str__(self) -> str:
        return f"{self.name}([{self.x_increment},{self.y_increment}] from {self.relative_name})"


class InverseMedianLocation(Location):
    def __init__(self, name: str, original: str, other: str) -> None:
        super().__init__()
        self.name = name
        self.original = original
        self.other = other

    def _get_coordinates(self, catalog: LocationCatalog, already_requested: set[str]) -> tuple[int, int]:
        original_coord = catalog.get_coordinates(self.original, already_requested)
        other_coord = catalog.get_coordinates(self.other, already_requested)

        x = 2 * original_coord[0] - other_coord[0]
        y = 2 * original_coord[1] - other_coord[1]
        return x, y

    def get_derived_locations(self) -> Iterable[Location]:
        return [MedianLocation(f"{self.original} is between {self.name} and {self.other}")]

    def compare(self, value: InverseMedianLocation):
        return self.original == value.original and self.other == value.other

    def has_already_requested(self, already_requested: set[str]):
        return bool(already_requested.intersection({self.original, self.other}))

    def anonymous_hash(self) -> int:
        return hash((self.__class__.__name__, self.original, self.other))

    def __hash__(self) -> int:
        return hash((self.__class__.__name__, self.name, self.original, self.other))

    def __str__(self) -> str:
        return f"{self.name}(Inverse Median {self.original}-{self.other})"


class MedianLocation(Location):
    BETWEEN_SPLIT = " is between "
    AND_SPLIT = " and "

    between_1: str
    between_2: str

    def __init__(self, raw_string: str):
        super().__init__()
        if not self.is_raw_string_allowed(raw_string):
            raise ValueError("Cannot parse Median Location Object")
        self.name, raw_between = raw_string.split(self.BETWEEN_SPLIT, 1)
        self.between_1, self.between_2 = raw_between.split(self.AND_SPLIT, 1)

    def _get_coordinates(self, catalog: LocationCatalog, already_requested: set[str]) -> tuple[int, int]:
        coordinates_1 = catalog.get_coordinates(self.between_1, already_requested)
        coordinates_2 = catalog.get_coordinates(self.between_2, already_requested)

        return ((coordinates_1[0] + coordinates_2[0]) // 2, (coordinates_1[1] + coordinates_2[1]) // 2)

    def get_derived_locations(self) -> Iterable[Location]:
        yield InverseMedianLocation(self.between_1, self.name, self.between_2)
        yield InverseMedianLocation(self.between_2, self.name, self.between_1)

    def compare(self, value: MedianLocation):
        return self.between_1 == value.between_1 and self.between_2 == value.between_2

    def anonymous_hash(self):
        return hash((self.__class__.__name__, self.between_1, self.between_2))

    def __hash__(self):
        return hash((self.__class__.__name__, self.name, self.between_1, self.between_2))

    def has_already_requested(self, already_requested: set[str]):
        return bool(already_requested.intersection({self.between_1, self.between_2}))

    @classmethod
    def is_raw_string_allowed(cls, raw_string: str):
        return cls.BETWEEN_SPLIT in raw_string and cls.AND_SPLIT in raw_string

    def __str__(self) -> str:
        return f"{self.name}(Between {self.between_1} and {self.between_2})"


class LocationCatalog:
    all_locations: set[Location]
    catalog: dict[str, list[Location]]

    def __init__(self, all_locations: Iterable[Location]) -> None:
        self.all_locations = set(all_locations)
        self.catalog = defaultdict(list)
        for l in self.all_locations:
            self.catalog[l.name].append(l)

        overlaps = self.get_overlaps()


    def get_coordinates(self, loc_name: str, already_requested: set[str]):
        if loc_name not in self.catalog:
            raise ValueError(f"{loc_name} -> not in catalog")

        for c in self.catalog[loc_name]:
            if c.name in already_requested or c.has_already_requested(already_requested):
                continue
            try:
                return c.get_coordinates(self, already_requested | {loc_name})
            except Exception as e:
                _logger.exception(e.args[0], exc_info=False)
        raise ValueError(f"Could not find any available item of {loc_name}")

    def get_overlaps(self):
        overlaps = defaultdict(list)
        for l in self.all_locations:
            overlaps[l.anonymous_hash()].append(l)

        return {o: i for o,i in overlaps.items() if len(i)>1}


LOCATION_CLASSES = (PointLocation, RelativeLocation, MedianLocation)


def parse_location_object(raw_string: str) -> Location:
    for loc_class in LOCATION_CLASSES:
        if loc_class.is_raw_string_allowed(raw_string):
            return loc_class(raw_string)
    raise ValueError("Could not parse any location object from string")
