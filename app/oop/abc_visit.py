import math
from abc import ABC, abstractmethod


class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...

    def describe(self) -> str:
        return f"{self.__class__.__name__}: {self.area()}"


class Circle(Shape):
    def __init__(self, radius: float) -> None:
        self.radius = radius

    def area(self) -> float:
        return math.pi * self.radius**2


shape = Circle(2)

print(shape.describe())


###


class DatabaseConnection(ABC):
    def __init__(self, db_url: str) -> None:
        self.db_url = db_url

    @property
    @abstractmethod
    def type(self) -> str: ...

    @abstractmethod
    def connect(self) -> None:
        pass

    @abstractmethod
    def disconnect(self) -> None:
        pass


class MySQLConnection(DatabaseConnection):
    def __init__(self, db_url: str) -> None:
        super().__init__(db_url)

    @property
    def type(self) -> str:
        return "MYSQL"

    def connect(self) -> None:
        print("Connecting to MySQL database...")

    def disconnect(self) -> None:
        print("Disconnecting from MySQL database...")


print(type(int))

print(isinstance(int,type))
print(issubclass(int,type))