class Vector:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self) -> str:
        return f"Vector({self.x}, {self.y})"

    def __str__(self) -> str:
        return f"Vector({self.x}, {self.y})"

    def __eq__(self, value: object, /) -> bool:
        if isinstance(value, Vector):
            return self.x == value.x and self.y == value.y
        return False

    def __le__(self, other):
        return 2