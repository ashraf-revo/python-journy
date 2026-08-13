from typing import NotRequired, Required, TypedDict


class User(TypedDict):
    name: str
    email: str
    phone: Required[str]
    gender: NotRequired[str]


u: User = {"email": "john@example.com", "name": "w", "phone": "w"}

print(u)

print(u["email"])

print(u["name"])



type JSON = dict[str, JSON] | list[JSON] | str | int | float | bool | None
