from enum import Enum, auto, unique


@unique
class Color(Enum):
    """Basic enum for colors."""

    RED = 1
    GREEN = 2
    BLUE = 3
    YELLOW = 4

    def rgb(self) -> tuple:
        """Return RGB values for the color."""
        rgb_map = {
            Color.RED: (255, 0, 0),
            Color.GREEN: (0, 255, 0),
            Color.BLUE: (0, 0, 255),
            Color.YELLOW: (255, 255, 0),
        }
        return rgb_map[self]

    def hex(self) -> str:
        r, g, b = self.rgb()
        return f"#{r:02x}{g:02x}{b:02x}"


# Usage
print(Color.RED)  # Color.RED
print(Color.RED.name)  # RED
print(Color.RED.value)  # 1
print(Color["GREEN"])  # Color.GREEN
print(Color(2))  # Color.GREEN

print(Color.RED.rgb())  # (255, 0, 0)
print(Color.BLUE.hex())  # #0000ff

# Enums are singletons
print(Color.RED is Color.RED)  # True
print(Color.RED == Color.RED)  # True
print(Color.RED != Color.BLUE)  # True

# Iteration
for color in Color:
    print(f"{color.name}: {color.hex()}")


# Auto-assigned values
class Status(Enum):
    PENDING = auto()
    ACTIVE = auto()
    COMPLETED = auto()
    FAILED = auto()


print(list(Status))  # [<Status.PENDING: 1>, <Status.ACTIVE: 2>, ...]


class Priority(Enum):
    LOW = ("low", 1)
    HIGH = ("high", 2)

    def __init__(self, name, level) -> None:
        self._name = name
        self._level = level

    @property
    def name(self):
        return self._name

    @property
    def level(self):
        return self._level


print(Priority.LOW)
print(Priority.HIGH)