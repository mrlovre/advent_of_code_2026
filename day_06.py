from collections import Counter, defaultdict

with open("input/day_06.txt", "r") as file:
    day_6 = file.read().split("\n")

data: defaultdict[str, list[str]] = defaultdict(list)
for entry in day_6:
    left, rest = entry.split("-")
    for e in rest.split(","):
        data[left].append(e)
        data[e].append(left)


data_copy = data.copy()


while len(data) > 1:
    counts: Counter[str] = Counter()

    for k, v in data.items():
        counts += Counter(v)

    # print(counts)
    # print(data)
    # print()

    for k, v in counts.items():
        if v < 4:
            rights = data[k]
            del data[k]

            for r in rights:
                data[r].remove(k)

                if len(data[r]) == 0 and counts[r] < 4 and len(data) == 0:
                    del data[r]


# print(data)
print(next(iter(data.keys())))

# %%
data: defaultdict[str, list[str]] = defaultdict(list)
for entry in day_6:
    left, rest = entry.split("-")
    for e in rest.split(","):
        data[left].append(e)
        data[e].append(left)


def search(init: str, final: str) -> int:
    visited: set[str] = set()

    queue = [init]
    step = -1
    while queue:
        step += 1
        next_queue: list[str] = []

        for curr in queue:
            if curr in visited:
                continue

            if curr == final:
                return step

            next_queue += data[curr]

            visited.add(curr)

        queue = next_queue

    raise ValueError("No solution")


def l1_dist(coord1: tuple[int, int], coord2: tuple[int, int]) -> int:
    return abs(coord1[0] - coord2[0]) + abs(coord1[1] - coord2[1])


dist_1 = search("1", "2026")
dist_2 = search("2", "2026")
dist_3 = search("3", "2026")

dists = [dist_1, dist_2, dist_3]

coord_1: tuple[int, int] = (47, 30)
coord_2: tuple[int, int] = (29, 59)
coord_3: tuple[int, int] = (56, 35)

coords: list[tuple[int, int]] = [coord_1, coord_2, coord_3]

dim = 200

bounds = [k for k, v in data.items() if len(v) == 2]

candidates = [
    (i, j)
    for i in range(1, 201)
    for j in range(1, 201)
    if all(
        dist == l1_dist(coord, (i, j))
        for coord, dist in zip(coords, dists)
    )
]

for corner in bounds:
    d1 = search(corner, "1")
    d2 = search(corner, "2")
    d3 = search(corner, "3")
    target = search(corner, "2026")

    for sx, sy in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
        def relative_dist(coord):
            return (
                sx * (coord[0] - coord_1[0])
                + sy * (coord[1] - coord_1[1])
            )

        if relative_dist(coord_2) != d2 - d1:
            continue
        if relative_dist(coord_3) != d3 - d1:
            continue

        candidates = [
            c for c in candidates
            if relative_dist(c) == target - d1
        ]
        break

print(candidates)