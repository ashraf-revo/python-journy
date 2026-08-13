from dataclasses import dataclass
from typing import Generic, TypeVar

E = TypeVar("E")


class BaseRepository(Generic[E]):
    def __init__(self) -> None:
        super().__init__()

        self.__items: list[E] = []

    def add(self, entity: E):
        self.__items.append(entity)

    def get(self, i: int) -> E:
        return self.__items[i]


@dataclass
class User:
    name: str


class UserRepository(BaseRepository[User]): ...


class CachedRepository(BaseRepository[E]):
    def __init__(self, repo: BaseRepository[E]) -> None:
        super().__init__()
        self._repo = repo
        self._mem: dict[int, E] = {}

    def get(self, i: int) -> E:
        if i in self._mem:
            return self._mem[i]
        else:
            result = self._repo.get(i)
            self._mem[i] = result
        return result


class CachedUserRepository(CachedRepository[User]):
    def __init__(self) -> None:
        super().__init__(UserRepository())
