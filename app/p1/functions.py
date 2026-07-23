"""
Python is first-class function

1. assign a function to a variable
2. pass a function as an argument
3. return a function

"""

import time


def add(a, b):
    return a + b


add_func = add


def do_add(add_fun, a, b):
    return add_fun(a, b)


def get_add():
    return add_func


## Closure function , a function that has inner function that has access to the outer function's scope and return the inner function


def outer():
    x = 1

    def inner():
        return x

    return inner


## Partial function, a function that returns a new function with some arguments already set

from functools import partial

new_add = partial(add, 1)
print(new_add(1))


# Lambda: one line anonemnos function
from typing import Callable

times10: Callable[[int], int] = lambda x: x * 10

print(times10(10))


# Decorators add extra behavior on top of a function


def timer(func):
    def inner(*args, **kwargs):
        print("Timer strt")
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        print(f"Time taken: {end - start}")
        return result

    return inner


@timer
def execute(name: str, amount):
    time.sleep(amount)
    print(f"Hello {name}")


execute("Ashraf", 2)
