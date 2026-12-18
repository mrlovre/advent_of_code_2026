from collections import Counter

with open("input/day_02.txt") as file:
    command: str = file.read()


letter_to_num = {c: i for i, c in enumerate("roygbv")}
sequence = [letter_to_num[c] for c in command]
counter = Counter(sequence)
longest_sequence = sum(
    [[i] * counter[i] for i, c in zip([0, 5, 4, 3, 2, 1], "roygbv")], []
)


def make_steps(seq: list[int]) -> list[int]:
    steps: list[int] = []
    prev_num = 0

    for num in seq:
        steps.append((num - prev_num + 6) % 6)
        prev_num = num

    return steps


result = sum([step if step != 0 else 6 for step in make_steps(sequence)])
result_longest = sum([step if step != 0 else 6 for step in make_steps(longest_sequence)])


print(result)
print(result_longest)
