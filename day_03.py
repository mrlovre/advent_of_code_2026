from bisect import bisect_left
from typing import NamedTuple

with open("input/day_03.txt") as file:
    chart = [line.rstrip("\n") for line in file]


class Entry(NamedTuple):
    loc: int
    distances: list[int]


class Row(NamedTuple):
    loc: int
    entries: list[Entry]


def find_entry(entries: list[Entry], loc: int) -> Entry | None:
    index = bisect_left(entries, loc, key=lambda entry: entry.loc)
    if index < len(entries) and entries[index].loc == loc:
        return entries[index]
    return None


pairs: list[Row] = []
for row_loc, row in enumerate(chart):
    row_pairs: list[Entry] = []
    for i, col in enumerate(row):
        if col == "#":
            for row_pair in row_pairs:
                row_pair.distances.append(i - row_pair.loc)

            row_pairs.append(Entry(i, []))

    if row_pairs:
        pairs.append(Row(row_loc, row_pairs))

total = 0
entries_by_row = dict(pairs)

for row_loc, row_pairs in pairs:
    for row_pair in row_pairs:
        for dist in row_pair.distances:
            if (
                (target_row := entries_by_row.get(row_loc + dist)) is not None
                and (matching_entry := find_entry(target_row, row_pair.loc)) is not None
                and dist in matching_entry.distances
            ):
                total += 1

print(total)


class Chart:
    chart: list[str]

    def __init__(self, chart: list[str]):
        self.chart = chart

    @property
    def size(self):
        return len(self.chart)

    def inside(self, i: int, j: int) -> bool:
        return 0 <= i < self.size and 0 <= j < self.size

    def __getitem__(self, ij: tuple[int, int]) -> str:
        i, j = ij
        return self.chart[i][j]


chart = Chart(chart)

total = 0

for i1 in range(chart.size):
    for j1 in range(chart.size):
        if chart[i1, j1] == "#":
            for i2 in range(i1, chart.size):
                for j2 in range(j1 + 1, chart.size):
                    if i1 == i2 and j1 == j2:
                        continue

                    if chart[i2, j2] == "#":
                        diri, dirj = i2 - i1, j2 - j1

                        i3 = i1 - dirj
                        j3 = j1 + diri

                        if chart.inside(i3, j3) and chart[i3, j3] == "#":
                            i4 = i3 + diri
                            j4 = j3 + dirj

                            if chart.inside(i4, j4) and chart[i4, j4] == "#":
                                total += 1

                                # print(f"({i1}, {j1}) - ({i2}, {j2}) - ({i4}, {j4}) - ({i3}, {j3})")

print(total)
