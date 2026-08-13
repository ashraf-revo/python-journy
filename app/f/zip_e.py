from typing import Iterator

names = ["ashraf", "aheed", "ali"]
ages = list(range(3))


print(names)
print(ages)


z: Iterator[tuple[str, int]] = zip(names, ages)

print(z)
for name, age in z:
    print(f"{name} is {age} years old")
    print(name, age)

d = dict(z)

print(d)



# Sliding window with zip
def sliding_window(iterable, size):
    """Create overlapping windows of given size"""
    iterators = [iter(iterable)] * size
    return zip(*iterators)

data = [1, 2, 3, 4, 5, 6, 7]
windows = list(sliding_window(data, 3))
print(windows)