from dataclasses import dataclass
from functools import partial


number = [1, 2, 3, 4, 5, 6]


def is_even(it):
    return it % 2 == 0


event_numbers = list(filter(is_even, number))
print(event_numbers)


def is_prime(n):
    if n < 2:
        return False
    return all([n % i != 0 for i in range(2, int(n**0.5) + 1)])


prime_under_50 = list(filter(is_prime, range(50)))

print(prime_under_50)


def filter_by_threshold(data, threshold, comparison="gt"):

    mapping = {
        "gt": lambda it1, t: it1 > t,
        "lt": lambda it1, t: it1 < t,
        "eq": lambda it1, t: it1 == t,
        "gte": lambda it1, t: it1 >= t,
    }
    f = partial(mapping[comparison], t=threshold)
    return list(filter(f, data))


print(filter_by_threshold(number, 3))
print(filter_by_threshold(number, 3, comparison="lt"))


mixed = [0, 1, "", "hello", None, [], [1, 2], False, True]
truthy = list(filter(None, mixed))
print(f"Truthy values: {truthy}")


@dataclass
class Employee:
    name: str
    dept: str
    salary: int
    experience: int


employees = [Employee("ashraf", "Engineer", 312, 8)]

senior_engineers = list(
    filter(
        lambda it: it.salary > 300 and it.dept == "Engineer" and it.experience > 5,
        employees,
    )
)

print(senior_engineers)