import functools
import logging
import operator
import random
import string
from functools import cache, partial, reduce


# def power(x: int, n: int) -> int:
#     return x**n


times_two = partial(lambda x, n: x**n, n=2)

print(times_two(3))
print(times_two(4))
print(times_two(5))

logger = logging.getLogger(__name__)


def log_fun_call(fun):

    @functools.wraps(fun)
    def log_fun(*args, **kwargs):
        result = fun(*args, **kwargs)
        return result

    return log_fun


@log_fun_call
def libs(x: int, y: int):
    return x + y


libs(1, 2)


#
#
@functools.lru_cache(maxsize=30)
def fibonacci(n):
    if n < 2:
        return n
    print(f"loop {n}")
    return fibonacci(n - 1) + fibonacci(n - 2)


print(fibonacci(30))


fibonacci.cache_clear()

mem = {1: 1, 2: 2}
n = 30

for i in range(3, n):
    mem[i] = mem[i - 1] + mem[i - 2]
print(mem[n - 1])


@cache
def random_str():
    lng = string.ascii_letters + string.digits
    return "".join(random.choices(lng, k=10))


print(random_str())
print(random_str())

result = reduce(operator.mul, [1, 2, 3, 4, 5, 6, 7, 8, 9])
print(result)

class Company:
    def __init__(self, name, domain):
        self.name = name
        self.domain = domain


class Person:
    def __init__(self, name,company, age):
        self.name = name
        self.company = company
        self.age = age


persons = [
    Person("ashraf",Company("alx","sx"), 18),
    Person("ahmed",Company("alx","sx"), 18),
]

names = list(map(operator.attrgetter("name"), persons))
ages = list(map(operator.attrgetter( "age"), persons))
company = list(map(operator.attrgetter( "company.name"), persons))


print(names)
print(ages)
print(company)


print(operator.attrgetter( "company.name")(persons[0]))