from abc import ABC, abstractmethod
from collections import defaultdict
from collections.abc import Callable, Iterable
from fractions import Fraction
from typing import ClassVar, Optional, Self, override

type Scalar = int | Fraction
type Coord = tuple[Scalar, Scalar]


class Equation:
    """A weighted sum of named locations equal to the coordinate (x, y)."""

    def __init__(self, terms: list[tuple[str, int]], offset: Coord = (0, 0)):
        self.terms: dict[str, Fraction] = {}
        for name, coefficient in terms:
            self.terms[name] = self.terms.get(name, Fraction(0)) + coefficient
        self.terms = {name: value for name, value in self.terms.items() if value}
        self.x: Fraction = Fraction(offset[0])
        self.y: Fraction = Fraction(offset[1])

    def normalize(self, pivot: str) -> None:
        divisor = self.terms[pivot]
        self.terms = {name: value / divisor for name, value in self.terms.items()}
        self.x /= divisor
        self.y /= divisor

    def eliminate(self, pivot: str, other: Equation) -> None:
        if pivot not in self.terms:
            return

        factor = self.terms[pivot]
        for name, coefficient in other.terms.items():
            value = self.terms.get(name, 0) - factor * coefficient
            if value:
                self.terms[name] = value
            else:
                del self.terms[name]
        self.x -= factor * other.x
        self.y -= factor * other.y


def solve_equations(equations: Iterable[Equation]) -> dict[str, Coord]:
    basis: dict[str, Equation] = {}
    for equation in equations:
        for pivot, row in basis.items():
            equation.eliminate(pivot, row)
        if not equation.terms:
            if equation.x or equation.y:
                raise ValueError("Inconsistent location clues")
            continue

        pivot = next(iter(equation.terms))
        equation.normalize(pivot)
        for row in basis.values():
            row.eliminate(pivot, equation)
        basis[pivot] = equation

    # A row with only its pivot left fixes that location independently of every free variable.
    return {
        name: (
            row.x.numerator if row.x.is_integer() else row.x,
            row.y.numerator if row.y.is_integer() else row.y,
        )
        for name, row in basis.items()
        if len(row.terms) == 1
    }


def coerce[T](x: Optional[T], /, default: T) -> T:
    if x is None:
        return default

    return x


class Location(ABC):
    all_locations: ClassVar[defaultdict[str, list[Location]]] = defaultdict(list)
    all_coords: ClassVar[dict[str, Coord]] = {}
    _needs_resolution: ClassVar[bool] = False
    subclasses: ClassVar[list[type[Location]]] = []
    name: str

    def __init__(self, name: str) -> None:
        self.name = name
        Location.all_locations[name].append(self)
        Location._needs_resolution = True

    def __init_subclass__(cls):
        Location.subclasses.append(cls)

    @classmethod
    def from_string(cls, string: str) -> Location:
        for subclass in cls.subclasses:
            if subclass.can_parse(string):
                return subclass.parse(string)

        raise ValueError("Could not parse location")

    @classmethod
    def _resolve_loc(cls, loc: str) -> list[Location]:
        return Location.all_locations[loc]

    @staticmethod
    @abstractmethod
    def can_parse(string: str) -> bool: ...

    @classmethod
    @abstractmethod
    def parse(cls, string: str) -> Self: ...

    @classmethod
    def is_final(cls, name: str) -> bool:
        return cls.coordinates(name) is not None

    @classmethod
    def coordinates(cls, name: str) -> Optional[Coord]:
        if Location._needs_resolution:
            Location.all_coords = solve_equations(
                clue.equation()
                for clues in Location.all_locations.values()
                for clue in clues
            )
            Location._needs_resolution = False
        return Location.all_coords.get(name)

    @abstractmethod
    def equation(self) -> Equation: ...

    @staticmethod
    def halfpoint(coord_1: Coord, coord_2: Coord) -> Coord:
        return (
            Fraction(coord_1[0] + coord_2[0], 2),
            Fraction(coord_1[1] + coord_2[1], 2),
        )

    @staticmethod
    def relative_coords(coord_1: Coord, coord_2: Coord) -> Coord:
        return (
            coord_1[0] + coord_2[0],
            coord_1[1] + coord_2[1],
        )

    @staticmethod
    def negative(coord: Coord) -> Coord:
        return -coord[0], -coord[1]

    @override
    @abstractmethod
    def __str__(self) -> str: ...


class ExactLocation(Location):
    x: int
    y: int

    def __init__(self, name: str, x: int, y: int) -> None:
        super().__init__(name)
        self.x = x
        self.y = y

    @override
    @staticmethod
    def can_parse(string: str) -> bool:
        return "is at" in string

    @override
    @classmethod
    def parse(cls, string: str) -> Self:
        name, coords = string.split(" is at ")
        x, y = coords.split(",")
        return cls(name, int(x), int(y))

    @override
    def equation(self) -> Equation:
        return Equation([(self.name, 1)], (self.x, self.y))

    @override
    def __str__(self) -> str:
        return f"{self.name} is at {self.x},{self.y}"


class BetweenLocation(Location):
    dep_1: str
    dep_2: str

    def __init__(self, name: str, dep_1: str, dep_2: str) -> None:
        super().__init__(name)

        self.dep_1 = dep_1
        self.dep_2 = dep_2

    @override
    @staticmethod
    def can_parse(string: str) -> bool:
        return "is between" in string

    @override
    @classmethod
    def parse(cls, string: str) -> Self:
        name, rest = string.split(" is between ")
        dep_1, dep_2 = rest.split(" and ")

        return cls(name, dep_1, dep_2)

    @override
    def equation(self) -> Equation:
        return Equation([(self.name, 2), (self.dep_1, -1), (self.dep_2, -1)])

    @override
    def __str__(self) -> str:
        loc_1 = coerce(Location.coordinates(self.dep_1), "(?,?)")
        loc_2 = coerce(Location.coordinates(self.dep_2), "(?,?)")

        return f"{self.name} is between {self.dep_1}{loc_1} and {self.dep_2}{loc_2}"


class RelativeLocation(Location):
    dep: str
    rel: Coord

    def __init__(self, name: str, dep: str, rel: Coord) -> None:
        super().__init__(name)
        self.dep = dep
        self.rel = rel

    @staticmethod
    @override
    def can_parse(string: str) -> bool:
        return "from" in string

    @classmethod
    @override
    def parse(cls, string: str) -> Self:
        name, rest = string.split(" is ")
        coords, dep = rest.split(" from ")
        x, y = coords.split(",")

        return cls(name, dep, (int(x), int(y)))

    @override
    def equation(self) -> Equation:
        return Equation([(self.name, 1), (self.dep, -1)], self.rel)

    @override
    def __str__(self) -> str:
        loc = coerce(Location.coordinates(self.dep), "(?,?)")
        return f"{self.name} is {self.rel} from {self.dep}({loc})"


if __name__ == "__main__":
    with open("input/day_07.txt") as file:
        instructions = [Location.from_string(line) for line in file.read().splitlines()]

    print(*instructions, sep="\n")
    for target in ("SHOVEL", "X"):
        coord = Location.coordinates(target)
        print(target, coord if coord is not None else "unresolved")
