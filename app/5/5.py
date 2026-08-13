from dataclasses import dataclass
from typing import Callable, Protocol, TypeVar, Generic, Iterator, Any

T = TypeVar("T")


class BaseRepository(Generic[T]):
    def __init__(self) -> None:
        super().__init__()
        self.items: list[T] = []

    def add_item(self, item: T) -> None:
        self.items.append(item)

    def __iter__(self) -> Iterator[T]:
        return iter(self.items)

    def __next__(self) -> T:
        return next(self)


class DefaultRepository(BaseRepository[T], Generic[T]):
    pass


@dataclass(frozen=True, slots=True, kw_only=True)
class User:
    name: str
    pass


w: DefaultRepository[User] = DefaultRepository()

w.add_item(User(name="welcome"))


class UserRepository(BaseRepository[User]):
    pass


users: BaseRepository[User] = UserRepository()

users.add_item(User(name="welcome"))


for i, u in enumerate(users):
    print(f"index={i}, for {u}")


M = TypeVar("M", covariant=True)
R = TypeVar("R")


class Pipeline(Generic[M]):
    def __init__(self, items: list[M]) -> None:
        self.items = items

    def map(self, f: Callable[[M], R]) -> "Pipeline[R]":
        items = [f(item) for item in self.items]
        return Pipeline(items)

    def filter(self, f: Callable[[M], bool]) -> "Pipeline[M]":
        items = [item for item in self.items if f(item)]
        return Pipeline(items)


pipeline = Pipeline([1, 2, 3, 4]).map(lambda x: x + 1).filter(lambda x: x % 2 == 0)

print(pipeline.items)


class Drawable(Protocol):
    def draw(self):
        pass


class Point:
    def draw(self):
        pass


def draw(i: Drawable):
    i.draw()


draw(Point())


class Named(Protocol):
    name: str


class Company:
    def __init__(self, name: str):
        self.name = name


class Userx:
    def __init__(self, name: str):
        self.name = name


def show(i: Named):
    print(i.name)


c = Company("welcome")
show(c)


class StrHandler(Protocol):
    def __call__(self, message: str) -> Any: ...


class StrPrintable:
    def __call__(self, message: str) -> Any:
        print(message)


def str_handle(i: StrPrintable, message: str):
    i(message)


str_handle(StrPrintable(), "welcome")