from typing import Generator


def generator() -> Generator[int, None, None]:
    print("execute")
    yield 1
    print("after execute")


def container():
    yield from generator()


g = container()


print(next(g))


for i in container():
    print(i)


def reverse() -> Generator[int, int, int]:
    prev = 0

    while True:
        prev = yield prev
        if prev < 0:
            return -10


g = reverse()


next(g)
print(g.send(1))
print(g.send(2))
print(g.send(3))
print(g.send(4))
try:
    print(g.send(-1))
except StopIteration as e:
    print(e.value)
