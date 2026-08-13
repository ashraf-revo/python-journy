from dataclasses import dataclass
from typing import Any

numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
from operator import mul
from itertools import starmap

print(numbers)
squares = list(map(lambda it: it**2, numbers))


print(squares)


merged = list(map(mul, numbers, squares))


print(merged)


print(list(starmap(mul, [(1, 2), (2, 3)])))


str.upper("welcome")


words = [" me  ", "you"]


print(list(map(str.strip, words)))


@dataclass()
class DataPoint:
    x: int
    y: int


t = [(1, 2), (2, 3)]


print(list(starmap(DataPoint, t)))


def compose(*funcs):
    def wrapper(x: Any) -> Any:
        clone = x
        for func in funcs:
            clone = func(clone)
        return clone

    return wrapper


transformer = compose(lambda x: x * 10, lambda x: x + 1)


print(list(map(transformer, [1, 2, 3])))





