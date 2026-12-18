from collections import Counter, defaultdict
from itertools import product

type Coord = tuple[int, int]

with open("input/day_06.txt", "r") as file:
    day_6 = file.read().split("\n")


def load_data() -> defaultdict[str, list[str]]:
    data: defaultdict[str, list[str]] = defaultdict(list)
    for entry in day_6:
        left, rest = entry.split("-")
        for e in rest.split(","):
            data[left].append(e)
            data[e].append(left)

    return data


data = load_data()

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

del data

data = load_data()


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


nodes = ["1", "2", "3"]
final = "2026"
dists = [search(node, final) for node in nodes]
coords: list[Coord] = [(47, 30), (29, 59), (56, 35)]

dim = 200

bounds = [k for k, v in data.items() if len(v) == 2]


def identify(node: str, nodes: list[str], coords: list[Coord]) -> list[Coord]:
    dists = [search(node, node_) for node_ in nodes]
    candidates: list[Coord] = []
    for i in range(1, dim + 1):
        for j in range(1, dim + 1):
            if all(
                dist == l1_dist(coord, (i, j)) for coord, dist in zip(coords, dists)
            ):
                candidates.append((i, j))

    return candidates


bound_candidates = [identify(bound, nodes, coords) for bound in bounds]

for quadruplet in product(*bound_candidates):
    if all(
        all(
            sum(quadruplet[i][k] == quadruplet[j][k] for j in range(4)) == 2
            for k in range(2)
        )
        for i in range(len(quadruplet))
    ):
        break
else:
    raise ValueError("No solution")

bound_candidates = quadruplet

nodes += bounds
coords += bound_candidates
dists += [search(node, final) for node in bounds]

candidates = [
    (i, j)
    for i in range(1, 201)
    for j in range(1, 201)
    if all(dist == l1_dist(coord, (i, j)) for coord, dist in zip(coords, dists))
]

print(candidates)
