from functools import partial, reduce
from itertools import tee
from typing import Iterable, List, Callable, TypeVar

number = [2, 3, 4]


sum_ = reduce(lambda x, y: x + y, number)
print(sum_)

times_ = reduce(lambda x, y: x * y, number)
print(times_)


max_ = reduce(lambda it1, it2: it1 if it1 > it2 else it2, number)
print(max_)


pairs = reduce(lambda x, y: (x, y), number)
print(pairs)


nested = [[1, 2], [3, 4]]

flatten = reduce(lambda acc, x: acc + x, nested, [])

print(flatten)


people = [
    {"name": "Alice", "city": "NYC"},
    {"name": "Bob", "city": "LA"},
    {"name": "Charlie", "city": "NYC"},
    {"name": "Diana", "city": "LA"},
    {"name": "Eve", "city": "Chicago"},
]



def g(acc: dict[str, list[dict[str, str]]], person: dict[str, str], key):
    city = person[key]
    if city in acc:
        acc[city].append(person)
    else:
        acc[city] = [person]
    return acc


d = reduce(partial(g, key="city"), people, {})

print(d)

T = TypeVar("T")
K = TypeVar("K")

def group_by(
    iterable: Iterable[T], key_func: Callable[[T], K]
) -> dict[K, list[T]]:

    return reduce(
        lambda acc, item: {**acc, key_func(item): acc.get(key_func(item), []) + [item]},
        iterable,
        {},
    )


by = group_by(people, lambda it: it["city"])
print(by)


def pipeline(iterable: List[int], *key_func):

    return reduce(lambda acc, f: f(acc), key_func, iterable)


numbers = [1, 2, 3, 4, 5, 6]

print(
    pipeline(
        numbers,
        lambda it: filter(lambda x: x > 3, it),
        lambda it: map(lambda x: x**2, it),
        list,
    )
)


pairs = [("a", 1), ("b", 2), ("c", 3), ("a", 4)]  # Note: duplicate key 'a'


print(reduce(lambda acc, it: {**acc, it[0]: acc.get(it[0], []) + [it[1]]}, pairs, {}))


class Statistics:
    def __init__(self):
        self.total = 0
        self.sum = 0
        self.min = float("inf")
        self.max = float("-inf")

    def add(self, x):
        self.total += 1
        self.sum += x
        self.min = min(self.min, x)
        self.max = max(self.max, x)
        return self

    def __add__(self, other):
        return self.add(other)

    def __repr__(self):
        return f"(total={self.total}, sum={self.sum}, min={self.min}, max={self.max})"


print(numbers)
statistics = reduce(lambda acc, it: acc + it, numbers, Statistics())

print(statistics)




