from typing import ClassVar, Final, override

with open("input/day_09.txt") as file:
    maze_str = file.read()


class Tile:
    i: int
    j: int
    c: str

    def __init__(self, i: int, j: int, c: str):
        self.i = i
        self.j = j
        self.c = c

    @override
    def __str__(self):
        return self.c

    @property
    def empty(self):
        return self.c == "."

    def connects_from(self, i: int, j: int):
        match self.c:
            case ".":
                return True

            case "#":
                return False

            case "-":
                return self.i == i

            case "|":
                return self.j == j

            case "F":
                return (self.i == i and self.j == j - 1) or (
                    self.i == i - 1 and self.j == j
                )

            case "L":
                return (self.i == i and self.j == j - 1) or (
                    self.i == i + 1 and self.j == j
                )

            case "7":
                return (self.i == i and self.j == j + 1) or (
                    self.i == i - 1 and self.j == j
                )

            case "J":
                return (self.i == i and self.j == j + 1) or (
                    self.i == i + 1 and self.j == j
                )

            case _:
                raise ValueError(f"Unknown tile {self.c}")


class Maze:
    DIR_X: Final[list[int]] = [0, -1, 1, 0]
    DIR_Y: Final[list[int]] = [-1, 0, 0, 1]
    UNIT_DICT: ClassVar[dict[str, int]] = {
        ".": 0,
        "#": 0,
        "|": 2,
        "-": 3,
        "F": 5,
        "7": 7,
        "L": 11,
        "J": 13,
    }

    chart: list[list[Tile]]

    def __init__(self, maze_str: str):
        self.chart = [
            [Tile(i, j, c) for j, c in enumerate(line)]
            for i, line in enumerate(maze_str.strip().split("\n"))
        ]

        self._m: Final[int] = len(self.chart)
        self._n: Final[int] = len(self.chart[0])

    def __getitem__(self, index: tuple[int, int]) -> Tile:
        i, j = index

        return self.chart[i][j]

    def __setitem__(self, index: tuple[int, int], item: Tile) -> None:
        i, j = index
        self.chart[i][j] = item

    def fix(self) -> Maze:
        while self._iterate():
            pass

        return self

    def _iterate(self) -> bool:
        changes = False

        for i in range(self._m):
            for j in range(self._n):
                if not self[i, j].empty:
                    continue

                dof = self._get_dof(i, j)
                forced = [(ni, nj) for ni, nj in dof if not self[ni, nj].empty]

                if len(forced) == 2:
                    dof = forced

                if len(dof) == 2:
                    (i1, j1), (i2, j2) = dof
                    symbol = self._dof_to_symbol(i, j, i1, j1, i2, j2)

                    self[i, j] = symbol
                    changes = True

        return changes

    def _bounded(self, i: int, j: int) -> bool:
        return 0 <= i < self._m and 0 <= j < self._n

    def _get_dof(self, i: int, j: int) -> list[tuple[int, int]]:
        dof: list[tuple[int, int]] = []

        for di, dj in zip(self.DIR_X, self.DIR_Y):
            ni, nj = i + di, j + dj

            if not self._bounded(ni, nj):
                continue

            if self[ni, nj].connects_from(i, j):
                dof.append((ni, nj))

        return dof

    @staticmethod
    def _dof_to_symbol(
        i: int,
        j: int,
        i1: int,
        j1: int,
        i2: int,
        j2: int,
    ) -> Tile:
        if i1 == i2:
            return Tile(i, j, "-")

        if j1 == j2:
            return Tile(i, j, "|")

        if i < max(i1, i2) and j < max(j1, j2):
            return Tile(i, j, "F")

        if i > min(i1, i2) and j < max(j1, j2):
            return Tile(i, j, "L")

        if i < max(i1, i2) and j > min(j1, j2):
            return Tile(i, j, "7")

        if i > min(i1, i2) and j > min(j1, j2):
            return Tile(i, j, "J")

        raise ValueError

    def calculate_time(self) -> int:
        time = 0
        for i in range(self._m):
            for j in range(self._n):
                base = 1000 * j + i + 1
                unit = self.UNIT_DICT[self[i, j].c]
                time += base * unit

        return time

    @override
    def __str__(self):
        return str.join(
            "\n", [str.join("", [str(tile) for tile in line]) for line in self.chart]
        )


maze = Maze(maze_str).fix()
print(maze)
print(maze.calculate_time())
