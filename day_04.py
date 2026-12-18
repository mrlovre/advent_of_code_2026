from typing import Optional

with open("input/day_04.txt") as file:
    lines = [line.strip() for line in file]

COLORS = "roybgv"


def solve(line: str) -> int:
    print(line)

    for period in range(1, len(line) + 1):
        print(f"Probing period {period}")
        is_period = True

        for i in range(period):
            print(f"  starting at {i} to {len(line)} step {period}")
            prev: Optional[str] = None

            for k in range(i, len(line), period):
                print(f"    {k}")
                curr = line[k]

                if curr != "?" and curr != prev and prev is not None:
                    is_period = False
                    print(f"      mismatch: prev is {prev}, curr is {curr}")
                    print()
                    break

                if prev is None and curr != "?":
                    prev = curr
                    print(f"      set prev to {prev}")

                if not is_period:
                    break

        if is_period:
            print(f"Found period {period}")
            print()
            return period

        print()

    raise AssertionError("Unreachable")


print(sum(solve(line) for line in lines))

print(solve(str.join("", lines)))