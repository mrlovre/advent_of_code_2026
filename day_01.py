import operator as op
from collections import Counter
from functools import reduce

with open("input/day_01.txt") as file:
    numbers = [int(line) for line in file]

counter = Counter(numbers)
most_product = reduce(op.mul, sorted(counter.keys(), key=lambda x: counter[x], reverse=True)[:3])
least_product = reduce(op.mul, sorted(counter.keys(), key=lambda x: counter[x], reverse=False)[:3])


print(most_product)
print(least_product)