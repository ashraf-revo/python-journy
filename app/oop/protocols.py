from typing import Protocol, runtime_checkable, Any, TypeVar, Callable


@runtime_checkable
class Writable(Protocol):
    def write(self, data: str): ...


@runtime_checkable
class Closable(Protocol):
    def close(self): ...


class FileManager:
    def __init__(self, path: str):
        self.path = path
        self._file = open(path, "w")

    def write(self, data: str):
        self._file.write(data)

    def close(self):
        self._file.close()


def close(file: Closable):
    file.close()


def write(file: Writable, data: str):
    file.write(data)


f = FileManager("test.txt")
write(f, "data")
close(f)


print(isinstance(f, FileManager))
print(isinstance(f, Writable))
print(isinstance(f, Closable))


class Point(Protocol):
    x: int
    y: int


class ImplecitPoint:
    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y


def distance(from_point: Point, to_point: Point) -> Point:
    return ImplecitPoint(to_point.x - from_point.x, to_point.y - from_point.y)


p1 = ImplecitPoint(1, 2)
p2 = ImplecitPoint(10, 2)

d = distance(p1, p2)
print(d.x)
print(d.y)


T = TypeVar("T", contravariant=True)


class Handler(Protocol[T]):
    def __call__(self, t: T) -> None: ...


def handler(func: Callable[[T], Any], value: T) -> None:
    return func(value)
