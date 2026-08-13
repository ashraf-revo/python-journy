from typing import Any, Literal, TypeVar, Callable

I = TypeVar("I")  # noqa
O = TypeVar("O")  # noqa


def apply(i: I, f: Callable[[I], O]) -> O:
    return f(i)


print(apply(1, lambda x: x + 1))

print(apply("hello", lambda x: x.upper()))


def parse(json_str: str) -> Any | list | dict:
    import json

    return json.loads(json_str)


j_object = """
    {
        "name":"ashraf"
    }

"""


j_array = f"""
[
    {j_object}
]
"""


print(type(parse(j_object)))
print(type(parse(j_array)))

from typing import Optional  # noqa: E402


def clone(s: str) -> Optional[str]:
    if s:
        return s
    return None


Status = Literal["pending", "active", "closed", "banned"]
Levels = Literal["warn", "info"]


def set_log_level(levels: Levels):
    print(levels)


set_log_level("warn")


ConfigKeys = Literal["name", "age", "email"]


class Config:
    def __init__(self, c: dict[str, str]) -> None:
        self._c = c

    def get_config(self, key: ConfigKeys) -> str:
        return self._c[key]
