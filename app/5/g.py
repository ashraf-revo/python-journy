from abc import ABC
from abc import abstractmethod
from typing import Generic, TypeVar

N = TypeVar("N", int, float)


def get_max(x: N, y: N) -> N:
    return x if x > y else y


print(get_max(1, 2))
print(get_max(2.0, 1))


class Animal(ABC):
    @abstractmethod
    def speak(self): ...


TX = TypeVar("TX", bound=Animal)


class Cat(Animal):
    def speak(self):
        print("Meow")


class Dog(Animal):
    def speak(self):
        print("Woof")


def speak(a: TX):
    print(a.speak())


E = TypeVar("E")


