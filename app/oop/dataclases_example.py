import sys
from dataclasses import dataclass, field

import time
from typing import Optional


@dataclass(slots=True, frozen=True)
class Person:
    name: str
    email: str

    def greeting(self):
        return f"Hello, my name is {self.name} and my email is {self.email}"


ashraf1 = Person("Ashraf", "ashraf@example.com")
ashraf2 = Person("Ashraf", "ashraf@example.com")

print(ashraf1.greeting())
print(ashraf2.greeting())
print(sys.getsizeof(ashraf1))
print(sys.getsizeof(ashraf2))
print(ashraf1 == ashraf2)

print(repr(ashraf1))
print(repr(ashraf2))


class Test:
    def __init__(self, x, y) -> None:
        self.x = x
        self.y = y

    def __hash__(self) -> int:
        return hash(self.x)

    def __eq__(self, value: object, /) -> bool:
        if not isinstance(value, Test):
            return False
        return self.x == value.x




t1 = Test(1, 2)
t2 = Test(1, 3)

print(t1 == t2)


@dataclass(slots=True, frozen=True, kw_only=True, eq=False)
class Tuser:
    username: str
    email: str

    def __hash__(self) -> int:
        return hash(self.username)


t1 = Tuser(username="ashraf", email="email")
t2 = Tuser(username="ashraf", email="email,")
print(hash(t1) == hash(t2))

print(hash("ashraf"))


### customize data class using field


def random_password_generator():

    return "random"


def current_time():
    return time.time()


@dataclass()
class Phone:
    number: str
    type: Optional[str] = field(default="mobile")


@dataclass(slots=True, frozen=True)
class Student:
    name: str
    age: int
    password: str = field(default_factory=random_password_generator, repr=False)
    created_at: float = field(default_factory=current_time)
    phones: list[Phone] = field(default_factory=list)


us = Student("ashraf", 10, phones=[Phone("9090909"), Phone("9090909", "home")])
print(us)
