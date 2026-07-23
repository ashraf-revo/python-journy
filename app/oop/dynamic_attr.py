from typing import Any


class DynamicProfile:
    def __init__(self, name):
        self.name = name

    def __getattr__(self, item):
        return "Guest User"
    def __getattribute__(self, name: str, /) -> Any:

        return super().__getattribute__(name)
t1 = DynamicProfile("Alice")


print(t1.w)


