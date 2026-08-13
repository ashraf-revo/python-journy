# Python Type System — Complete Deep Dive

## Table of Contents
1. [Foundation: Why Types Matter](#1-foundation)
2. [Basic Type Annotations](#2-basic-types)
3. [Union, Optional, Literal](#3-union-optional-literal)
4. [TypeVar & Generics](#4-typevar-generics)
5. [Generic Classes](#5-generic-classes)
6. [Protocol (Structural Typing)](#6-protocol)
7. [ParamSpec (Callable Generics)](#7-paramspec)
8. [Annotated](#8-annotated)
9. [TypedDict](#9-typeddict)
10. [NewType, TypeAlias, Self, Never](#10-special-types)
11. [mypy & pyright](#11-type-checkers)
12. [Pydantic (Runtime Validation)](#12-pydantic)

---

## 1. Foundation: Why Types Matter <a name="1-foundation"></a>

```python
# Without types - runtime errors
def process_data(data):
    return data.split(",")  # 💥 Fails if data is not a string

process_data(123)  # AttributeError: 'int' object has no attribute 'split'


# With types - caught early by type checkers
def process_data(data: str) -> list[str]:
    return data.split(",")

process_data(123)  # ⚠️ Type checker error BEFORE running!
```

**Benefits:**
- Catch bugs before runtime
- Better IDE autocompletion
- Self-documenting code
- Safer refactoring

---

## 2. Basic Type Annotations <a name="2-basic-types"></a>

### Primitive Types

```python
# Basic annotations
name: str = "Alice"
age: int = 30
height: float = 5.9
is_active: bool = True
data: bytes = b"hello"
nothing: None = None


# Function annotations
def greet(name: str) -> str:
    return f"Hello, {name}"

def add(a: int, b: int) -> int:
    return a + b

# No return
def log(message: str) -> None:
    print(message)
```

### Collection Types

```python
from typing import List, Dict, Set, Tuple

# Old style (Python 3.8)
names: List[str] = ["Alice", "Bob"]
scores: Dict[str, int] = {"Alice": 95, "Bob": 87}
unique_ids: Set[int] = {1, 2, 3}
point: Tuple[int, int] = (10, 20)

# Modern style (Python 3.9+) - PREFERRED
names: list[str] = ["Alice", "Bob"]
scores: dict[str, int] = {"Alice": 95, "Bob": 87}
unique_ids: set[int] = {1, 2, 3}
point: tuple[int, int] = (10, 20)
```

### Callable (Function Types)

```python
from typing import Callable

# A function that takes str and returns int
def apply_transform(
    value: str,
    transform: Callable[[str], int]
) -> int:
    return transform(value)

# Usage
result = apply_transform("123", int)  # 123
result = apply_transform("abc", len)  # 3


# More complex: function taking multiple args, returning str
Processor = Callable[[str, int, bool], str]

def process(data: str, count: int, flag: bool) -> str:
    return f"{data * count}" if flag else data

def use_processor(proc: Processor) -> None:
    print(proc("hi", 3, True))  # "hihihi"
```

### Any vs Unknown

```python
from typing import Any, reveal_type  # reveal_type is for type checkers

# Any - OPT OUT of type checking (dangerous!)
def process_any(data: Any) -> None:
    data.any_method()  # No error, even if data doesn't have this method
    data + 123         # No error
    # ⚠️ Any propagates - infects everything it touches!


# Use Any sparingly - only for:
# 1. Legacy code integration
# 2. Truly dynamic data (JSON parsing, etc.)
# 3. Temporary migration from untyped code


# Better: be explicit when you must use Any
def parse_json(raw: str) -> Any:
    import json
    return json.loads(raw)  # We genuinely don't know the structure
```

---

## 3. Union, Optional, Literal <a name="3-union-optional-literal"></a>

### Union

```python
from typing import Union

# Value can be one of several types
def process_id(user_id: Union[int, str]) -> str:
    return f"ID: {user_id}"

process_id(123)      # "ID: 123"
process_id("abc123") # "ID: abc123"

# Modern syntax (Python 3.10+) - PREFERRED
def process_id(user_id: int | str) -> str:
    return f"ID: {user_id}"


# Union with multiple types
def parse_value(value: int | str | float | None) -> str:
    if value is None:
        return "null"
    return str(value)


# Narrowing - type checkers understand control flow
def handle_union(value: int | str) -> int:
    if isinstance(value, int):
        # Here, value is narrowed to int
        return value * 2
    else:
        # Here, value is narrowed to str
        return len(value)
```

### Optional

```python
from typing import Optional

# Optional[X] is exactly Union[X, None]
def find_user(user_id: int) -> Optional[dict]:
    """Returns user dict or None if not found."""
    if user_id == 1:
        return {"id": 1, "name": "Alice"}
    return None

# Modern syntax
def find_user(user_id: int) -> dict | None:
    if user_id == 1:
        return {"id": 1, "name": "Alice"}
    return None


# ⚠️ COMMON MISTAKE: Forgetting to handle None
def get_user_name(user_id: int) -> str:
    user = find_user(user_id)
    return user["name"]  # ERROR! user might be None


# ✅ CORRECT: Handle the None case
def get_user_name(user_id: int) -> str:
    user = find_user(user_id)
    if user is None:
        return "Unknown"
    return user["name"]


# ✅ CORRECT: Assert if you're sure it's not None
def get_user_name(user_id: int) -> str:
    user = find_user(user_id)
    assert user is not None, f"User {user_id} not found"
    return user["name"]


# ✅ CORRECT: Raise exception
def get_user_name(user_id: int) -> str:
    user = find_user(user_id)
    if user is None:
        raise ValueError(f"User {user_id} not found")
    return user["name"]
```

### Literal

```python
from typing import Literal

# Restrict to specific values
def set_log_level(level: Literal["DEBUG", "INFO", "WARNING", "ERROR"]) -> None:
    print(f"Log level set to {level}")

set_log_level("INFO")     # ✅ OK
set_log_level("INVALID")  # ❌ Type error!


# Multiple literal types
Status = Literal["pending", "active", "closed", "banned"]

def update_status(user_id: int, new_status: Status) -> None:
    ...


# Combining literals
Direction = Literal["north", "south", "east", "west"]
def move(direction: Direction, steps: int) -> None:
    ...


# Literal with types
def configure(
    mode: Literal["production", "development", "test"],
    port: Literal[80, 443, 8080, 3000],
    debug: bool
) -> dict:
    return {"mode": mode, "port": port, "debug": debug}

configure("production", 443, False)  # ✅
configure("staging", 5000, True)     # ❌ Both wrong!


# ADVANCED: Literal narrowing with overloads
from typing import overload

@overload
def get_config(key: Literal["host"]) -> str: ...
@overload
def get_config(key: Literal["port"]) -> int: ...
@overload
def get_config(key: str) -> Any: ...

def get_config(key: str) -> Any:
    config = {"host": "localhost", "port": 8080}
    return config.get(key)

host: str = get_config("host")  # Type checker knows it's str
port: int = get_config("port")  # Type checker knows it's int
```

---

## 4. TypeVar & Generics <a name="4-typevar-generics"></a>

### Basic TypeVar

```python
from typing import TypeVar

# TypeVar creates a placeholder for a type
T = TypeVar('T')  # Can be any type

# The same T must be used consistently
def first_element(items: list[T]) -> T:
    """Return first element, preserving the type."""
    if not items:
        raise ValueError("Empty list")
    return items[0]

# Type checker infers:
# first_element([1, 2, 3]) -> int
# first_element(["a", "b"]) -> str
# first_element([1.0, 2.0]) -> float


# Type safety example
numbers: list[int] = [1, 2, 3]
result: int = first_element(numbers)  # ✅ Correct type

strings: list[str] = ["a", "b"]
result: str = first_element(strings)  # ✅ Correct type

# But this would be an error if we tried:
# result: int = first_element(strings)  # ❌ str is not int
```

### Constrained TypeVar

```python
from typing import TypeVar

# TypeVar with constraints - T must be one of these types
Comparable = TypeVar('Comparable', int, float, str)

def find_max(a: Comparable, b: Comparable) -> Comparable:
    """Works with int, float, or str - but all must be the same type."""
    return a if a > b else b

find_max(1, 2)        # int
find_max(1.0, 2.0)    # float
find_max("a", "b")    # str
find_max(1, "a")      # ❌ Error! Can't mix types


# Another example
Number = TypeVar('Number', int, float, complex)

def add(a: Number, b: Number) -> Number:
    return a + b
```

### Bounded TypeVar

```python
from typing import TypeVar

# Bounded TypeVar - T must be a subclass of the bound type
class Animal:
    def speak(self) -> str:
        return "..."

class Dog(Animal):
    def speak(self) -> str:
        return "Woof!"

class Cat(Animal):
    def speak(self) -> str:
        return "Meow!"

# T must be Animal or a subclass of Animal
A = TypeVar('A', bound=Animal)

def make_speak(animal: A) -> A:
    print(animal.speak())
    return animal  # Return same type we received

dog = Dog()
returned_dog: Dog = make_speak(dog)  # ✅ Type preserved!

cat = Cat()
returned_cat: Cat = make_speak(cat)  # ✅ Type preserved!


# Practical example: Repository pattern
class Entity:
    id: int

class User(Entity):
    name: str

class Product(Entity):
    price: float

E = TypeVar('E', bound=Entity)

class Repository(Generic[E]):  # We'll cover Generic next
    def find_by_id(self, id: int) -> E | None:
        ...
    
    def save(self, entity: E) -> E:
        ...

user_repo = Repository[User]()
user: User | None = user_repo.find_by_id(1)
```

### Multiple TypeVars

```python
from typing import TypeVar

K = TypeVar('K')
V = TypeVar('V')

def get_or_default(
    mapping: dict[K, V],
    key: K,
    default: V
) -> V:
    return mapping.get(key, default)

# Type checker infers both K and V
result: int = get_or_default({"a": 1, "b": 2}, "a", 0)
result: str = get_or_default({1: "x", 2: "y"}, 1, "default")


# Transform function with input/output types
T = TypeVar('T')
R = TypeVar('R')

def transform(
    value: T,
    func: Callable[[T], R]
) -> R:
    return func(value)

result: int = transform("hello", len)  # str -> int
result: str = transform(42, str)       # int -> str
result: list[int] = transform("abc", list)  # str -> list
```

---

## 5. Generic Classes <a name="5-generic-classes"></a>

### Basic Generic Class

```python
from typing import Generic, TypeVar

T = TypeVar('T')

class Stack(Generic[T]):
    """A type-safe stack implementation."""
    
    def __init__(self) -> None:
        self._items: list[T] = []
    
    def push(self, item: T) -> None:
        self._items.append(item)
    
    def pop(self) -> T:
        if not self._items:
            raise IndexError("pop from empty stack")
        return self._items.pop()
    
    def peek(self) -> T | None:
        return self._items[-1] if self._items else None
    
    def is_empty(self) -> bool:
        return not self._items

# Usage - type is inferred from constructor or specified explicitly
int_stack: Stack[int] = Stack()
int_stack.push(1)
int_stack.push(2)
value: int = int_stack.pop()  # Type checker knows it's int
# int_stack.push("string")    # ❌ Error!

str_stack: Stack[str] = Stack()
str_stack.push("hello")
# str_stack.push(123)         # ❌ Error!
```

### Generic with Multiple Type Parameters

```python
from typing import Generic, TypeVar

K = TypeVar('K')
V = TypeVar('V')

class Pair(Generic[K, V]):
    """A pair of related values with different types."""
    
    def __init__(self, key: K, value: V) -> None:
        self.key = key
        self.value = V
    
    def __repr__(self) -> str:
        return f"Pair({self.key!r}, {self.value!r})"

# Usage
pair1: Pair[str, int] = Pair("age", 30)
pair2: Pair[int, str] = Pair(1, "Alice")

# Type-safe access
key: str = pair1.key
value: int = pair1.value
```

### Generic Methods

```python
from typing import Generic, TypeVar, Type

T = TypeVar('T')
S = TypeVar('S')

class Container(Generic[T]):
    def __init__(self, value: T) -> None:
        self._value = value
    
    def get(self) -> T:
        return self._value
    
    # Method with its own TypeVar (independent of class TypeVar)
    def transform(self, func: Callable[[T], S]) -> 'Container[S]':
        return Container(func(self._value))
    
    # Method using class TypeVar
    def set(self, value: T) -> None:
        self._value = value

# Usage
container: Container[int] = Container(42)
transformed: Container[str] = container.transform(str)  # int -> str
result: str = transformed.get()
```

### Inheritance with Generics

```python
from typing import Generic, TypeVar

T = TypeVar('T')

class BaseRepository(Generic[T]):
    def __init__(self) -> None:
        self._items: list[T] = []
    
    def add(self, item: T) -> None:
        self._items.append(item)
    
    def get_all(self) -> list[T]:
        return self._items.copy()

class User:
    def __init__(self, name: str) -> None:
        self.name = name

# Inherit with specific type
class UserRepository(BaseRepository[User]):
    def find_by_name(self, name: str) -> User | None:
        for user in self._items:
            if user.name == name:
                return user
        return None

repo = UserRepository()
repo.add(User("Alice"))
users: list[User] = repo.get_all()
alice: User | None = repo.find_by_name("Alice")


# Inherit preserving generic
class CachedRepository(BaseRepository[T], Generic[T]):
    def __init__(self) -> None:
        super().__init__()
        self._cache: dict[int, T] = {}
    
    def add(self, item: T) -> None:
        super().add(item)
        self._cache[id(item)] = item

cached_repo: CachedRepository[User] = CachedRepository()
```

### Generic Protocols (Advanced)

```python
from typing import Protocol, TypeVar, Iterable

T = TypeVar('T')
R = TypeVar('R')

class Mappable(Protocol[T]):
    """Protocol for things that can be mapped over."""
    
    def map(self, func: Callable[[T], R]) -> 'Mappable[R]':
        ...

class Filterable(Protocol[T]):
    """Protocol for things that can be filtered."""
    
    def filter(self, predicate: Callable[[T], bool]) -> 'Filterable[T]':
        ...

# A type that is both Mappable and Filterable
class Pipeline(Generic[T]):
    def __init__(self, items: Iterable[T]) -> None:
        self._items = list(items)
    
    def map(self, func: Callable[[T], R]) -> 'Pipeline[R]':
        return Pipeline(func(item) for item in self._items)
    
    def filter(self, predicate: Callable[[T], bool]) -> 'Pipeline[T]':
        return Pipeline(item for item in self._items if predicate(item))
    
    def to_list(self) -> list[T]:
        return self._items

# Chaining works with type inference
result: list[int] = (
    Pipeline([1, 2, 3, 4, 5])
    .filter(lambda x: x > 2)      # Pipeline[int]
    .map(lambda x: x * 2)         # Pipeline[int]
    .to_list()                     # list[int]
)
# Result: [6, 8, 10]
```

---

## 6. Protocol (Structural Typing) <a name="6-protocol"></a>

### What is Protocol?

```python
from typing import Protocol

# Protocol defines a "shape" - any class with these methods matches
class Drawable(Protocol):
    def draw(self) -> str:
        ...

# This class matches Drawable (has draw method)
class Circle:
    def draw(self) -> str:
        return "○"

# This class also matches Drawable
class Square:
    def draw(self) -> str:
        return "□"

# This class does NOT match (wrong signature)
class Point:
    def draw(self, color: str) -> str:  # Different signature!
        return "•"

def render(shape: Drawable) -> None:
    print(shape.draw())

render(Circle())   # ✅ Works - Circle is structurally a Drawable
render(Square())   # ✅ Works - Square is structurally a Drawable
render(Point())    # ❌ Error! Point doesn't match the protocol
```

### Protocol vs ABC (Abstract Base Class)

```python
from abc import ABC, abstractmethod
from typing import Protocol

# ABC - Nominal typing (must explicitly inherit)
class DrawableABC(ABC):
    @abstractmethod
    def draw(self) -> str:
        ...

class CircleABC(DrawableABC):  # Must inherit
    def draw(self) -> str:
        return "○"

class SquareABC:  # ❌ Doesn't inherit, won't work with DrawableABC
    def draw(self) -> str:
        return "□"


# Protocol - Structural typing (just needs the right shape)
class DrawableProtocol(Protocol):
    def draw(self) -> str:
        ...

class CircleProto:  # No inheritance needed
    def draw(self) -> str:
        return "○"

class SquareProto:  # No inheritance needed
    def draw(self) -> str:
        return "□"

def render_abc(shape: DrawableABC) -> None: ...
def render_proto(shape: DrawableProtocol) -> None: ...

render_abc(CircleABC())  # ✅
render_abc(SquareABC())  # ❌ Not a DrawableABC
render_proto(CircleProto())  # ✅
render_proto(SquareProto())  # ✅


# WHEN TO USE WHICH?
# ABC: When you want to enforce inheritance, share code, use isinstance()
# Protocol: When you care about interface, not inheritance (like Go interfaces)
```

### Protocol with Attributes

```python
from typing import Protocol, runtime_checkable

class Named(Protocol):
    name: str  # Must have a 'name' attribute

class Person:
    def __init__(self, name: str) -> None:
        self.name = name

class Company:
    def __init__(self, name: str) -> None:
        self.name = name

class Product:
    def __init__(self, title: str) -> None:
        self.title = title  # Has 'title', not 'name'

def greet(entity: Named) -> str:
    return f"Hello, {entity.name}!"

greet(Person("Alice"))   # ✅
greet(Company("Acme"))   # ✅
greet(Product("Widget")) # ❌ No 'name' attribute


# Runtime checking with @runtime_checkable
@runtime_checkable
class Sized(Protocol):
    def __len__(self) -> int: ...

print(isinstance([1, 2, 3], Sized))  # True
print(isinstance("hello", Sized))   # True
print(isinstance(42, Sized))        # False
# ⚠️ Only checks for method existence, not signature!
```

### Callback Protocols

```python
from typing import Protocol, Callable

# Protocol for callable objects
class Handler(Protocol):
    def __call__(self, event: str) -> bool:
        ...

class EventHandler:
    def __call__(self, event: str) -> bool:
        print(f"Handling: {event}")
        return True

def simple_handler(event: str) -> bool:
    print(f"Simple: {event}")
    return True

# Lambda also works
lambda_handler: Handler = lambda e: (print(f"Lambda: {e}"), True)[1]

def register(handler: Handler) -> None:
    handler("test_event")

register(EventHandler())  # ✅
register(simple_handler)  # ✅
register(lambda_handler)  # ✅
```

### Read-Only and Mutable Protocols

```python
from typing import Protocol

class ReadOnlyMapping(Protocol):
    def __getitem__(self, key: str) -> int: ...
    def __contains__(self, key: str) -> bool: ...
    def get(self, key: str, default: int = 0) -> int: ...

class MutableMapping(Protocol):
    def __getitem__(self, key: str) -> int: ...
    def __setitem__(self, key: str, value: int) -> None: ...
    def __delitem__(self, key: str) -> None: ...

def read_config(config: ReadOnlyMapping) -> int:
    return config.get("timeout", 30)

def update_config(config: MutableMapping, key: str, value: int) -> None:
    config[key] = value

# dict matches both
d = {"timeout": 60}
read_config(d)           # ✅
update_config(d, "timeout", 90)  # ✅
```

---

## 7. ParamSpec (Callable Generics) <a name="7-paramspec"></a>

### Basic ParamSpec

```python
from typing import ParamSpec, TypeVar, Callable

# ParamSpec captures the full parameter specification of a callable
P = ParamSpec('P')
R = TypeVar('R')

def log_execution(
    func: Callable[P, R],
    *args: P.args,
    **kwargs: P.kwargs
) -> R:
    """Decorator that logs function calls."""
    print(f"Calling {func.__name__} with args={args}, kwargs={kwargs}")
    result = func(*args, **kwargs)
    print(f"Returned: {result}")
    return result

# Usage - parameters are preserved
def add(a: int, b: int) -> int:
    return a + b

def greet(name: str, greeting: str = "Hello") -> str:
    return f"{greeting}, {name}!"

result1: int = log_execution(add, 1, 2)           # ✅
result2: str = log_execution(greet, "Alice")       # ✅ (greeting has default)
result3: str = log_execution(greet, "Bob", "Hi")   # ✅
# log_execution(add, "a", "b")  # ❌ Wrong types for add!
```

### Proper Decorator with ParamSpec

```python
from typing import ParamSpec, TypeVar, Callable, Type, cast
from functools import wraps

P = ParamSpec('P')
R = TypeVar('R')

def retry(
    max_attempts: int = 3,
    delay: float = 1.0
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Decorator that retries a function on failure."""
    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            last_error: Exception | None = None
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_error = e
                    if attempt < max_attempts - 1:
                        import time
                        time.sleep(delay)
            raise last_error  # type: ignore
        return wrapper
    return decorator

@retry(max_attempts=3, delay=0.5)
def fetch_data(url: str, timeout: int = 30) -> dict:
    # Simulated network call
    return {"url": url, "data": "success"}

# Type checker knows the signature!
result: dict = fetch_data("https://api.example.com", timeout=60)
# fetch_data(123)  # ❌ Error! url must be str
```

### ParamSpec with Concatenate

```python
from typing import ParamSpec, Concatenate, Callable, TypeVar

P = ParamSpec('P')
R = TypeVar('R')

# Concatenate adds parameters before the captured ones
def with_context(
    func: Callable[Concatenate[str, P], R]
) -> Callable[P, R]:
    """Decorator that prepends a context string."""
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        context = f"[Context:{id(wrapper)}]"
        return func(context, *args, **kwargs)
    return wrapper

@with_context
def process(ctx: str, data: str, flag: bool = False) -> str:
    return f"{ctx} processing {data} (flag={flag})"

# The 'ctx' parameter is hidden - caller doesn't provide it
result: str = process("hello", flag=True)
# Result: "[Context:...] processing hello (flag=True)"
```

### Advanced: Preserving Bound Methods

```python
from typing import ParamSpec, TypeVar, Callable, Any

P = ParamSpec('P')
R = TypeVar('R')

def trace_methods(cls: type) -> type:
    """Class decorator that traces all method calls."""
    for name, method in vars(cls).items():
        if callable(method) and not name.startswith('_'):
            setattr(cls, name, trace(method))
    return cls

def trace(func: Callable[P, R]) -> Callable[P, R]:
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print(f"→ {func.__name__}")
        result = func(*args, **kwargs)
        print(f"← {func.__name__}")
        return result
    return wrapper

@trace_methods
class Calculator:
    def add(self, a: int, b: int) -> int:
        return a + b
    
    def multiply(self, a: int, b: int) -> int:
        return a * b

calc = Calculator()
result: int = calc.add(2, 3)  # Type checker knows self, a, b are required
```

---

## 8. Annotated <a name="8-annotated"></a>

### Basic Annotated

```python
from typing import Annotated

# Annotated adds metadata to a type without changing it
def process(
    name: Annotated[str, "The user's name"],
    age: Annotated[int, "Must be positive", "min:0"],
    active: Annotated[bool, "Account status"] = True
) -> None:
    ...

# The type is still str/int/bool - metadata is for tools/readers
```

### Practical Use Cases

```python
from typing import Annotated, get_args, get_origin
import inspect

# 1. Validation constraints
PositiveInt = Annotated[int, "gt:0"]
NonEmptyStr = Annotated[str, "min_length:1"]
EmailStr = Annotated[str, "pattern:^[^@]+@[^@]+\\.[^@]+$"]

def create_user(
    name: NonEmptyStr,
    age: PositiveInt,
    email: EmailStr
) -> None:
    ...


# 2. Framework metadata (FastAPI example-style)
Query = lambda desc, default=...: Annotated[... , desc, default]

def get_users(
    skip: Annotated[int, Query("Number to skip", 0)],
    limit: Annotated[int, Query("Max results", 100)],
    search: Annotated[str | None, Query("Search term", None)] = None
) -> list[dict]:
    ...


# 3. Custom validators
def validate_gt_0(value: int) -> int:
    if value <= 0:
        raise ValueError("Must be positive")
    return value

PositiveInt = Annotated[int, validate_gt_0]


# 4. Accessing metadata at runtime
def get_metadata(annotation: Any) -> list[Any]:
    """Extract metadata from Annotated type."""
    if get_origin(annotation) is Annotated:
        return list(get_args(annotation)[1:])
    return []

name_meta = get_metadata(Annotated[str, "required", "max:100"])
print(name_meta)  # ['required', 'max:100']
```

### Annotated with Generic Types

```python
from typing import Annotated, Generic, TypeVar

T = TypeVar('T')

# Metadata on generic types
Validated = Annotated  # Alias for readability

def get_item(
    items: Validated[list[T], "non_empty"],
    index: Validated[int, "ge:0", "lt:len(items)"]
) -> T:
    return items[index]


# Annotated in dataclasses
from dataclasses import dataclass

@dataclass
class Config:
    host: Annotated[str, "Server hostname"]
    port: Annotated[int, "1-65535"]
    debug: Annotated[bool, "Enable debug mode"] = False

# You can extract metadata for documentation, validation, etc.
```

### Building a Mini Validation Framework

```python
from typing import Annotated, Any, get_args, get_origin

def gt(min_val: float):
    """Greater than validator."""
    def validator(value: Any) -> Any:
        if value <= min_val:
            raise ValueError(f"Must be > {min_val}, got {value}")
        return value
    return validator

def between(min_val: float, max_val: float):
    """Range validator."""
    def validator(value: Any) -> Any:
        if not (min_val <= value <= max_val):
            raise ValueError(f"Must be between {min_val} and {max_val}")
        return value
    return validator

def validate_value(value: Any, annotation: Any) -> Any:
    """Validate a value against an Annotated type."""
    if get_origin(annotation) is not Annotated:
        return value
    
    base_type, *validators = get_args(annotation)
    
    # Type check
    if not isinstance(value, base_type):
        raise TypeError(f"Expected {base_type}, got {type(value)}")
    
    # Run validators
    for validator in validators:
        if callable(validator):
            value = validator(value)
    
    return value

# Usage
Age = Annotated[int, between(0, 150)]
Score = Annotated[float, between(0.0, 100.0), gt(0)]

age = validate_value(25, Age)      # ✅
score = validate_value(85.5, Score) # ✅
# validate_value(-1, Age)          # ❌ ValueError
# validate_value("abc", Age)       # ❌ TypeError
```

---

## 9. TypedDict <a name="9-typeddict"></a>

### Basic TypedDict

```python
from typing import TypedDict

class User(TypedDict):
    name: str
    age: int
    email: str

# Usage - it's still a dict, but with type checking
user: User = {
    "name": "Alice",
    "age": 30,
    "email": "alice@example.com"
}

# Type-safe access
name: str = user["name"]
age: int = user["age"]

# Missing key - type error
# user2: User = {"name": "Bob"}  # ❌ Missing 'age' and 'email'

# Wrong type - type error
# user3: User = {"name": "Charlie", "age": "thirty", "email": "c@test"}  # ❌


# Functional syntax
UserFunc = TypedDict('UserFunc', name=str, age=int, email=str)
```

### Optional and Required Keys

```python
from typing import TypedDict, Required, NotRequired

# Python 3.11+ syntax
class User(TypedDict):
    name: Required[str]      # Must be present (default)
    age: Required[int]       # Must be present
    email: str               # Required by default
    phone: NotRequired[str]  # Optional
    website: NotRequired[str]  # Optional

user1: User = {
    "name": "Alice",
    "age": 30,
    "email": "alice@test.com"
}  # ✅ phone and website not required

user2: User = {
    "name": "Bob",
    "age": 25,
    "email": "bob@test.com",
    "phone": "555-1234"
}  # ✅


# For Python 3.10 and earlier
from typing import TypedDict, total_ordering

class PartialUser(TypedDict, total=False):
    phone: str
    website: str

class UserLegacy(TypedDict):
    name: str
    age: int
    email: str

# Inherit to combine
class FullUser(UserLegacy, PartialUser):
    pass
```

### Nested TypedDict

```python
from typing import TypedDict

class Address(TypedDict):
    street: str
    city: str
    country: str
    postal_code: str

class Company(TypedDict):
    name: str
    address: Address

class Employee(TypedDict):
    name: str
    company: Company
    skills: list[str]

# Deeply nested structure
employee: Employee = {
    "name": "Alice",
    "company": {
        "name": "Acme Corp",
        "address": {
            "street": "123 Main St",
            "city": "Springfield",
            "country": "USA",
            "postal_code": "62701"
        }
    },
    "skills": ["Python", "TypeScript", "SQL"]
}

# Type-safe nested access
country: str = employee["company"]["address"]["country"]
```

### TypedDict with Operations

```python
from typing import TypedDict

class User(TypedDict):
    name: str
    age: int

def process_user(user: User) -> None:
    # Reading - always works
    print(user["name"])
    
    # Writing - also typed
    user["age"] = user["age"] + 1  # ✅
    # user["age"] = "thirty"        # ❌ Wrong type
    
    # Check if key exists
    if "name" in user:
        name: str = user["name"]
    
    # Get with default (returns str | int here, be careful!)
    # value = user.get("name", "Unknown")  # Type: str | int
    
    # Better: be explicit
    name = user.get("name")
    if name is not None:
        print(name)  # Type narrowed to str


# Merging TypedDicts
def merge_users(u1: User, u2: User) -> User:
    return {**u1, **u2}  # u2 values override u1


# TypedDict as function return
def get_user(id: int) -> User | None:
    if id == 1:
        return {"name": "Alice", "age": 30}
    return None
```

### TypedDict vs dataclass vs Pydantic

```python
from typing import TypedDict
from dataclasses import dataclass

# TypedDict - for dict-like data (JSON, API responses)
class UserDict(TypedDict):
    name: str
    age: int

user_dict = UserDict(name="Alice", age=30)  # Still a dict
user_dict["name"] = "Bob"  # Mutable
# UserDict(name="Alice", age="30")  # ❌ Type error but runtime ok


# dataclass - for objects with behavior
@dataclass
class UserDataclass:
    name: str
    age: int
    
    def is_adult(self) -> bool:
        return self.age >= 18

user_dc = UserDataclass(name="Alice", age=30)  # Real object
user_dc.name = "Bob"  # Mutable
# UserDataclass(name="Alice", age="30")  # ❌ TypeError at runtime!


# WHEN TO USE WHICH?
# TypedDict: JSON parsing, API responses, dictionaries with known structure
# dataclass: Internal objects with methods, type validation at runtime
# Pydantic: External data validation, serialization, settings management
```

---

## 10. Special Types: NewType, TypeAlias, Self, Never <a name="10-special-types"></a>

### NewType

```python
from typing import NewType

# Create distinct types that are semantically different but runtime identical
UserId = NewType('UserId', int)
ProductId = NewType('ProductId', int)
OrderId = NewType('OrderId', int)

# These are all ints at runtime, but different types for the checker
def get_user(user_id: UserId) -> dict:
    return {"id": user_id, "name": "Alice"}

def get_product(product_id: ProductId) -> dict:
    return {"id": product_id, "name": "Widget"}

# Usage
uid = UserId(123)  # Create a UserId
user = get_user(uid)  # ✅
# get_product(uid)    # ❌ Error! UserId is not ProductId

pid = ProductId(456)
product = get_product(pid)  # ✅
# get_user(pid)       # ❌ Error!


# NewType can be chained
ValidatedUserId = NewType('ValidatedUserId', UserId)

def validate_user_id(uid: UserId) -> ValidatedUserId:
    if uid <= 0:
        raise ValueError("Invalid user ID")
    return ValidatedUserId(uid)

def get_validated_user(uid: ValidatedUserId) -> dict:
    return {"id": uid, "validated": True}

raw_id = UserId(123)
validated = validate_user_id(raw_id)
get_validated_user(validated)  # ✅
# get_validated_user(raw_id)   # ❌ Not validated!


# PRACTICAL USE CASE: Prevent mixing up similar primitives
Meters = NewType('Meters', float)
Seconds = NewType('Seconds', float)
MetersPerSecond = NewType('MetersPerSecond', float)

def speed(distance: Meters, time: Seconds) -> MetersPerSecond:
    return MetersPerSecond(distance / time)

d = Meters(100.0)
t = Seconds(9.58)
s = speed(d, t)  # ✅ Makes sense
# speed(Seconds(100.0), Meters(9.58))  # ❌ Nonsensical but would work without types
```

### TypeAlias

```python
from typing import TypeAlias

# Explicitly declare type aliases (Python 3.12+)
# Makes intent clear vs. regular variable assignment

# Old way (ambiguous - is this a type or a value?)
UserID = int
UserName = str

# New way (explicit)
UserID: TypeAlias = int
UserName: TypeAlias = str

# Complex types
JSON: TypeAlias = dict[str, 'JSON'] | list['JSON'] | str | int | float | bool | None
Headers: TypeAlias = dict[str, str]
Handler: TypeAlias = Callable[[Request], Response]
Result: TypeAlias = Success | Error


# Python 3.12+ new syntax
type UserID = int
type UserName = str
type Headers = dict[str, str]

# Generic type aliases (3.12+)
type Mapping[K, V] = dict[K, V]
type Pair[T] = tuple[T, T]
type Matrix[T] = list[list[T]]


# Recursive type
type JSON = dict[str, JSON] | list[JSON] | str | int | float | bool | None
```

### Self

```python
from typing import Self

# Self refers to the class type - enables fluent interfaces

class Builder:
    def __init__(self) -> None:
        self._name: str = ""
        self._age: int = 0
    
    def set_name(self, name: str) -> Self:
        self._name = name
        return self  # Type checker knows this returns Builder
    
    def set_age(self, age: int) -> Self:
        self._age = age
        return self
    
    def build(self) -> dict:
        return {"name": self._name, "age": self._age}

# Fluent chaining
result = (Builder()
    .set_name("Alice")
    .set_age(30)
    .build())


# Self with inheritance
class Animal:
    def set_name(self, name: str) -> Self:
        self.name = name
        return self

class Dog(Animal):
    def set_breed(self, breed: str) -> Self:
        self.breed = breed
        return self

# Without Self, this would return Animal, not Dog
dog = Dog().set_name("Rex").set_breed("Labrador")  # ✅ Returns Dog


# Comparison methods
class Version:
    def __init__(self, major: int, minor: int) -> None:
        self.major = major
        self.minor = minor
    
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Version):
            return NotImplemented
        return self.major == other.major and self.minor == other.minor
    
    def __lt__(self, other: Self) -> bool:  # Self ensures same type
        return (self.major, self.minor) < (other.major, other.minor)
```

### Never

```python
from typing import Never

# Never represents a type that can never be instantiated
# Used for functions that never return (always raise/exit)

def assert_never(value: Never) -> Never:
    """Helper for exhaustive checking."""
    raise AssertionError(f"Unexpected value: {value}")

def raise_error(msg: str) -> Never:
    raise ValueError(msg)

def exit_program() -> Never:
    import sys
    sys.exit(1)


# Exhaustive checking with unions
from typing import Literal

Status = Literal["pending", "active", "closed"]

def handle_status(status: Status) -> str:
    match status:
        case "pending":
            return "Waiting..."
        case "active":
            return "Running"
        case "closed":
            return "Done"
        case _:
            # If we add a new status later, this will error
            assert_never(status)


# Type narrowing example
def process(value: int | str | None) -> int:
    if value is None:
        raise_error("Value is None")
    elif isinstance(value, int):
        return value
    elif isinstance(value, str):
        return len(value)
    else:
        assert_never(value)  # Unreachable, but helps type checker


# Never as impossible type in generics
def first_or_raise(items: list[T]) -> T:
    """Returns first item or raises. Never is for empty list case."""
    if not items:
        raise_error("Empty list")
    return items[0]
```

---

## 11. Type Checkers: mypy & pyright <a name="11-type-checkers"></a>

### Setting up mypy

```bash
# Install
pip install mypy

# Basic usage
mypy my_script.py
mypy my_package/
mypy --strict my_script.py
```

### mypy Configuration (mypy.ini)

```ini
[mypy]
# Strictness levels
strict = True
# Or configure individually:
python_version = 3.11
warn_return_any = True
warn_unused_configs = True
disallow_untyped_defs = True
disallow_any_generics = True
disallow_subclassing_any = True
disallow_untyped_calls = True
disallow_untyped_decorators = True
check_untyped_defs = True

# Error formatting
show_error_codes = True
show_column_numbers = True
show_error_context = True
pretty = True

# Warnings
warn_redundant_casts = True
warn_unused_ignores = True
warn_no_return = True
warn_unreachable = True

# Imports
ignore_missing_imports = False

# Per-module settings
[mypy-tests.*]
disallow_untyped_defs = False
ignore_errors = True

[mypy-third_party.*]
ignore_missing_imports = True
```

### Common mypy Errors and Fixes

```python
# ERROR: Incompatible types
def add(a: int, b: int) -> int:
    return a + b

add(1, "2")  # error: Argument 2 to "add" has incompatible type "str"; expected "int"

# FIX: Ensure correct types
add(1, 2)


# ERROR: Returning Any from function
import json

def parse(data: str) -> dict:
    return json.loads(data)  # error: Returning Any from function

# FIX: Be explicit about return type
from typing import Any
def parse(data: str) -> dict[str, Any]:
    return json.loads(data)


# ERROR: Item "None" of "Optional[str]" has no attribute "upper"
name: str | None = get_name()
print(name.upper())  # error

# FIX: Handle None case
if name is not None:
    print(name.upper())


# ERROR: Argument 1 to "func" has incompatible type; expected "Animal"
class Dog:
    def speak(self) -> str: return "Woof"

def make_speak(animal: Animal) -> None: ...

make_speak(Dog())  # error if Animal is ABC and Dog doesn't inherit

# FIX: Either inherit from ABC or use Protocol
class Dog(Animal):  # Inherit
    ...

# OR
class Animal(Protocol):  # Use Protocol
    def speak(self) -> str: ...


# ERROR: Too many arguments
def greet(name: str) -> str:
    return f"Hello, {name}"

greet("Alice", "Bob")  # error: Too many arguments

# FIX: Remove extra arguments or add *args if intentional
```

### Type: Ignore Comments

```python
# Use sparingly! Always add a reason.
result = some_untyped_library()  # type: ignore[no-any-return]

# Specific error codes
x = int("not a number")  # type: ignore[arg-type]  # Library guarantees valid input

# For a block
# mypy: disable-error-code="union-attr"
value = maybe_none.attribute
# mypy: enable-error-code="union-attr"

# For entire file (at top)
# mypy: disable-error-code="no-any-return,union-attr"
```

### Setting up pyright

```bash
# Install via npm
npm install -g pyright

# Or via pip (wrapper)
pip install pyright

# Usage
pyright my_script.py
pyright --watch my_package/  # Watch mode
```

### pyright Configuration (pyrightconfig.json)

```json
{
  "include": [
    "src"
  ],
  "exclude": [
    "**/node_modules",
    "**/__pycache__",
    "tests"
  ],
  "ignore": [
    "src/old_code.py"
  ],
  "pythonVersion": "3.11",
  "pythonPlatform": "Linux",
  "typeCheckingMode": "strict",
  "venvPath": ".",
  "venv": ".venv",
  "reportMissingImports": "error",
  "reportMissingTypeStubs": "error",
  "reportUnusedImport": "error",
  "reportUnusedClass": "warning",
  "reportUnusedFunction": "warning",
  "reportUnusedVariable": "error",
  "reportDuplicateImport": "error",
  "reportPrivateUsage": "error",
  "reportUnnecessaryIsInstance": "error",
  "reportUnnecessaryComparison": "error"
}
```

### mypy vs pyright Comparison

```python
# Feature differences example

# 1. Type narrowing
def example1(x: int | str) -> int:
    if isinstance(x, int):
        return x  # Both handle this well
    return len(x)  # Both handle this well


# 2. Protocol matching
class Proto(Protocol):
    def method(self) -> int: ...

class Impl:
    def method(self) -> int: ...  # Both recognize this matches

class BadImpl:
    def method(self, x: int) -> int: ...  # Different signature

# Both catch this error


# 3. Literal type narrowing
def example3(x: Literal["a", "b", "c"]) -> str:
    match x:
        case "a":
            return "A"
        case "b":
            return "B"
        # pyright: might warn about missing "c"
        # mypy: might not catch without --warn-unreachable
        case _:
            return "?"


# 4. Complex generics - pyright often more precise
from typing import TypeVar

T = TypeVar('T')

def first(items: list[T]) -> T | None:
    return items[0] if items else None

result = first([1, 2, 3])
# pyright: int | None (more precise about list contents)
# mypy: int | None (same here, but may differ in complex cases)


# WHEN TO USE WHICH?
# mypy: 
#   - More mature ecosystem
#   - Better integration with some tools (pre-commit, etc.)
#   - More documentation/tutorials available
# pyright:
#   - Generally faster
#   - Sometimes more precise type inference
#   - Better VS Code integration (Pylance)
#   - Active development by Microsoft
```

### VS Code Integration

```json
// .vscode/settings.json
{
  "python.analysis.typeCheckingMode": "strict",
  "python.analysis.autoImportCompletions": true,
  "python.analysis.diagnosticSeverityOverrides": {
    "reportUnusedImport": "error",
    "reportUnusedVariable": "error",
    "reportMissingImports": "error"
  },
  "python.analysis.extraPaths": ["src"],
  "python.analysis.stubPath": "stubs"
}
```

---

## 12. Pydantic (Runtime Validation) <a name="12-pydantic"></a>

### Basic Models

```python
from pydantic import BaseModel, Field

class User(BaseModel):
    name: str
    age: int
    email: str

# Validation happens at runtime
user = User(name="Alice", age=30, email="alice@example.com")
print(user.name)  # "Alice"
print(user.age)   # 30

# Type coercion
user = User(name="Alice", age="30", email="alice@example.com")
print(user.age)   # 30 (string coerced to int)

# Validation errors
from pydantic import ValidationError

try:
    User(name="Alice", age="thirty", email="alice@example.com")
except ValidationError as e:
    print(e)
    # age: value is not a valid integer


# With field constraints
class User(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    age: int = Field(ge=0, le=150)
    email: str = Field(pattern=r"^[^@]+@[^@]+\.[^@]+$")

try:
    User(name="", age=200, email="invalid")
except ValidationError as e:
    print(e.errors())
    # [
    #   {'loc': ('name',), 'msg': 'String should have at least 1 character', ...},
    #   {'loc': ('age',), 'msg': 'Input should be less than or equal to 150', ...},
    #   {'loc': ('email',), 'msg': 'String should match pattern...', ...}
    # ]
```

### Advanced Field Types

```python
from pydantic import BaseModel, Field, EmailStr, HttpUrl, constr, conint
from datetime import datetime
from decimal import Decimal
from typing import Optional
from enum import Enum

# pip install email-validator for EmailStr
class Status(str, Enum):
    PENDING = "pending"
    ACTIVE = "active"
    CLOSED = "closed"

class Product(BaseModel):
    # String constraints
    name: constr(min_length=1, max_length=200)
    sku: constr(pattern=r"^[A-Z]{2}-\d{4}$")
    
    # Numeric constraints
    price: Decimal = Field(gt=0, decimal_places=2)
    quantity: conint(ge=0)
    discount_percent: float = Field(ge=0, le=100, default=0)
    
    # Special types
    email: EmailStr
    website: HttpUrl
    
    # Optional with default
    description: Optional[str] = None
    
    # Enums
    status: Status = Status.PENDING
    
    # Datetime (auto-parsed from strings)
    created_at: datetime
    
    # Nested models
    class Category(BaseModel):
        id: int
        name: str
    
    category: Category

# Usage
product = Product(
    name="Widget",
    sku="AB-1234",
    price="19.99",  # String coerced to Decimal
    quantity=100,
    email="info@example.com",
    website="https://example.com",
    created_at="2024-01-15T10:30:00",  # String parsed to datetime
    category={"id": 1, "name": "Widgets"}
)
```

### Nested Models and Lists

```python
from pydantic import BaseModel, Field, validator
from typing import Optional

class Address(BaseModel):
    street: str
    city: str
    country: str = Field(default="USA")
    postal_code: str

class Company(BaseModel):
    name: str
    address: Address
    departments: list[str] = Field(default_factory=list)

class Employee(BaseModel):
    name: str
    email: str
    company: Optional[Company] = None
    skills: list[str] = Field(default_factory=list)
    tags: set[str] = Field(default_factory=set)

# Nested creation
emp = Employee(
    name="Alice",
    email="alice@example.com",
    company={
        "name": "Acme",
        "address": {
            "street": "123 Main St",
            "city": "Springfield",
            "postal_code": "62701"
        },
        "departments": ["Engineering", "Sales"]
    },
    skills=["Python", "TypeScript"],
    tags=["senior", "remote"]
)

# Access nested
print(emp.company.address.city)  # "Springfield"
print(emp.skills[0])  # "Python"
```

### Validators

```python
from pydantic import BaseModel, field_validator, model_validator

class User(BaseModel):
    name: str
    age: int
    password: str
    confirm_password: str
    
    # Field validator - runs after type conversion
    @field_validator('name')
    @classmethod
    def name_must_contain_space(cls, v: str) -> str:
        if ' ' not in v:
            raise ValueError('must contain a space')
        return v.title()  # Transform the value
    
    @field_validator('password')
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError('must be at least 8 characters')
        if not any(c.isupper() for c in v):
            raise ValueError('must contain uppercase')
        if not any(c.isdigit() for c in v):
            raise ValueError('must contain digit')
        return v
    
    # Model validator - access multiple fields
    @model_validator(mode='after')
    def passwords_match(self) -> 'User':
        if self.password != self.confirm_password:
            raise ValueError('passwords do not match')
        return self
    
    @model_validator(mode='before')
    @classmethod
    def normalize_input(cls, data: Any) -> Any:
        # Runs before any validation
        if isinstance(data, dict):
            data = {k: v.strip() if isinstance(v, str) else v 
                    for k, v in data.items()}
        return data

# Test
user = User(
    name="alice smith",
    age=30,
    password="Secure123",
    confirm_password="Secure123"
)
print(user.name)  # "Alice Smith" (transformed by validator)
```

### Config and Custom Types

```python
from pydantic import BaseModel, ConfigDict, GetCoreSchemaHandler
from pydantic_core import core_schema
from typing import Any

# Model configuration
class User(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,      # Strip whitespace from strings
        str_min_length=1,               # Minimum string length
        validate_default=True,          # Validate default values
        extra='forbid',                 # Forbid extra fields
        frozen=True,                    # Make immutable
        populate_by_name=True,          # Allow field names or aliases
    )
    
    name: str
    age: int

# Custom types
class Color:
    def __init__(self, hex_value: str) -> None:
        self.hex = hex_value
    
    @classmethod
    def __get_pydantic_core_schema__(
        cls, source_type: Any, handler: GetCoreSchemaHandler
    ) -> core_schema.CoreSchema:
        return core_schema.with_info_plain_validator_function(
            cls.validate
        )
    
    @classmethod
    def validate(cls, value: Any, _info: core_schema.ValidationInfo) -> 'Color':
        if isinstance(value, Color):
            return value
        if isinstance(value, str) and value.startswith('#') and len(value) == 7:
            return cls(value)
        raise ValueError('Invalid color format')

class Theme(BaseModel):
    primary: Color
    secondary: Color

theme = Theme(primary="#ff0000", secondary="#00ff00")
print(theme.primary.hex)  # "#ff0000"
```

### JSON Serialization

```python
from pydantic import BaseModel
from datetime import datetime
from enum import Enum

class Status(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"

class User(BaseModel):
    name: str
    created_at: datetime
    status: Status
    tags: list[str]

user = User(
    name="Alice",
    created_at=datetime(2024, 1, 15, 10, 30),
    status=Status.ACTIVE,
    tags=["admin", "developer"]
)

# To JSON string
json_str = user.model_dump_json()
# {"name":"Alice","created_at":"2024-01-15T10:30:00","status":"active","tags":["admin","developer"]}

# To dict
data = user.model_dump()
# {'name': 'Alice', 'created_at': datetime(...), 'status': <Status.ACTIVE: 'active'>, ...}

# To dict with JSON-compatible types
data = user.model_dump(mode='json')
# {'name': 'Alice', 'created_at': '2024-01-15T10:30:00', 'status': 'active', ...}

# Exclude certain fields
data = user.model_dump(exclude={'tags'})
data = user.model_dump(exclude={'created_at', 'status'})

# Include only certain fields
data = user.model_dump(include={'name', 'status'})

# Parse from JSON
user2 = User.model_validate_json(json_str)

# Parse from dict
user3 = User.model_validate(data)
```

### Settings Management

```python
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        case_sensitive=False,
    )
    
    # Automatically read from environment variables
    database_url: str
    redis_url: str = "redis://localhost:6379"
    secret_key: str
    debug: bool = False
    max_connections: int = 10
    allowed_hosts: list[str] = ["localhost"]
    
    @property
    def is_production(self) -> bool:
        return not self.debug

# Load from .env file and environment
settings = Settings(
    database_url="postgresql://...",
    secret_key="..."
)
# Or automatically from .env:
# DATABASE_URL=postgresql://...
# SECRET_KEY=...
# DEBUG=true

print(settings.database_url)
print(settings.is_production)
```

### Combining Pydantic with Type Hints

```python
from pydantic import BaseModel, Field
from typing import Annotated, Optional

# Use Annotated with Pydantic for clean code
from pydantic import BeforeValidator

def to_upper(v: str) -> str:
    return v.upper()

class User(BaseModel):
    # Annotated + Pydantic
    name: Annotated[str, Field(min_length=1, max_length=100)]
    email: Annotated[str, Field(pattern=r"^[\w.-]+@[\w.-]+\.\w+$")]
    status: Annotated[str, BeforeValidator(to_upper)] = "ACTIVE"
    age: Annotated[int, Field(ge=0, le=150)]

# Works with TypedDict for input/output separation
from typing import TypedDict

class UserInput(TypedDict):
    name: str
    email: str
    age: int

class UserOutput(TypedDict):
    id: int
    name: str
    email: str
    age: int
    status: str

class UserService:
    def create(self, data: UserInput) -> UserOutput:
        # Validate with Pydantic
        user = User(**data)
        # Save to database...
        return UserOutput(
            id=1,
            name=user.name,
            email=user.email,
            age=user.age,
            status=user.status
        )
```

### Pydantic v2 Performance Tips

```python
from pydantic import BaseModel, ConfigDict, Field
from typing import Literal

# 1. Use strict mode for known-good data
class StrictUser(BaseModel):
    model_config = ConfigDict(strict=True)  # No coercion
    
    name: str
    age: int

StrictUser(name="Alice", age=30)  # ✅
# StrictUser(name="Alice", age="30")  # ❌ No coercion!

# 2. Use Literal for fixed values
class Config(BaseModel):
    mode: Literal["development", "production", "test"]
    version: Literal["1", "2"]

# 3. Avoid complex validators when possible - use Field constraints
# BAD
class Bad(BaseModel):
    age: int
    
    @field_validator('age')
    @classmethod
    def validate_age(cls, v):
        if v < 0 or v > 150:
            raise ValueError('Invalid age')
        return v

# GOOD - faster
class Good(BaseModel):
    age: int = Field(ge=0, le=150)

# 4. Use model_rebuild for forward references
class Node(BaseModel):
    value: int
    children: list['Node'] = []

Node.model_rebuild()  # Resolve forward reference
```

---

## Summary: When to Use What

```
┌─────────────────────────────────────────────────────────────────┐
│                    PYTHON TYPE SYSTEM                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  STATIC TYPE CHECKING (mypy/pyright)                           │
│  ├── Basic types: int, str, list[T], dict[K,V]                 │
│  ├── Union/Optional: int | str, str | None                     │
│  ├── Literal: Literal["a", "b", "c"]                           │
│  ├── TypeVar: Generic functions and classes                    │
│  ├── Protocol: Structural typing (duck typing with types)      │
│  ├── TypedDict: Typed dictionaries                             │
│  ├── NewType: Distinct types with same runtime                 │
│  └── ParamSpec: Generic callables (decorators)                 │
│                                                                 │
│  RUNTIME VALIDATION (Pydantic)                                 │
│  ├── BaseModel: Validate external data                         │
│  ├── Field: Constraints and metadata                           │
│  ├── Validators: Custom validation logic                       │
│  └── Settings: Configuration management                        │
│                                                                 │
│  METADATA                                                       │
│  └── Annotated: Attach metadata to types                       │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│  USE CASES:                                                     │
│                                                                 │
│  • Internal Python code → Type hints + mypy/pyright            │
│  • External data (API, JSON, config) → Pydantic                │
│  • Public library → Type hints + runtime checks                │
│  • Configuration files → Pydantic Settings                     │
│  • Callbacks/decorators → ParamSpec                            │
│  • Duck typing → Protocol                                      │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

Would you like me to dive deeper into any specific topic, provide more examples for a particular concept, or create a practical project that combines these features?