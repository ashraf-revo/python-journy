from typing import NewType, TypedDict


UserId = NewType("UserId", int)
Email = NewType("Email", dict[str, str])
Phone = NewType("Phone", str)



class User(TypedDict):
    id: UserId
    name: str
    email: Email
    phone: Phone


u = User(id=UserId(1), name="w", email=Email({"value": ""}), phone=Phone("w"))


def get_user(id: UserId) -> User | None:
    if id == u["id"]:
        return u
    else:
        return None
