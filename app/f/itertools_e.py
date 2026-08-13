import string
from itertools import (
    count,
    groupby,
    repeat,
    takewhile,
    islice,
    cycle,
    permutations,
    combinations,
    combinations_with_replacement,
    product,
    tee,
    accumulate,
)
from operator import mul

print("before define count")
# counter is infinite sequence generator

c = count(1)
print("after define count")


# islice equal to limit , take iterable and iterate over it for n times
print(list(islice(c, 10)))


cycle_colors = ['red', 'green', 'blue']
# infinite cycle loops
for e in islice(cycle(cycle_colors), 10):
    print(e)


print(", ".join(repeat("hi Ashraf ",3)))



# permutations - all orderings
perms = list(permutations([1, 2, 3,4], 2))
print(f"Permutations (2 of 3): {perms}")

# combinations - order doesn't matter
combs = list(combinations([1, 2, 3, 4], 2))
print(f"Combinations (2 of 4): {combs}")


# combinations_with_replacement - can pick same element
combs_wr = list(combinations_with_replacement([1, 2, 3,4], 2))
print(f"Comb w/ replacement: {combs_wr}")


colors = ['red', 'blue']
sizes = ['S', 'M', 'L']
cartesian = list(product(colors, sizes))
print(f"Cartesian product: {cartesian}")



sorted_data = [
    {"name": "Alice", "dept": "Eng"},
    {"name": "Bob", "dept": "Eng"},
    {"name": "Charlie", "dept": "Mkt"},
    {"name": "Diana", "dept": "Mkt"},
    {"name": "Eve", "dept": "Eng"},
]

sorted_data=sorted(sorted_data, key=lambda it:it["dept"])

print(f"Sorted data: {sorted_data}")

grouped_data = groupby(sorted_data, key=lambda it: it["dept"])


for key,value in grouped_data:
    print(f"{key}: {list(value)}")


numbers = [1, 2, 3, 4, 5, 6]


print(string.ascii_letters+string.digits+string.hexdigits)

print(string.__doc__)



running_sum = list(accumulate(numbers))
running_product = list(accumulate(numbers, mul))

print(running_sum)
print(running_product)



print(",".join(repeat("welcome",28)))