# Phase 3 — Object-Oriented Python: Advanced Learning Tutorials

## Table of Contents
1. Classes
2. Inheritance
3. Multiple Inheritance
4. MRO (Method Resolution Order)
5. Mixins
6. Protocols
7. Abstract Base Classes
8. Metaclasses
9. Descriptors
10. Properties
11. Slots
12. Dataclasses
13. NamedTuple
14. Frozen Objects
15. Enums
16. Singleton Implementation

---

# 1. Classes

## 1.1 Understanding Python Classes

Python classes are blueprints for creating objects. Unlike Java, Python uses a more flexible approach with dynamic typing and duck typing.

## 1.2 Basic Class Structure

```python
class Person:
    """A simple Person class demonstrating basic class structure."""
    
    # Class attribute (shared by all instances)
    species = "Homo sapiens"
    
    def __init__(self, name: str, age: int):
        """Initialize a new Person instance."""
        # Instance attributes (unique to each instance)
        self.name = name
        self.age = age
        self._private_attr = "I'm protected by convention"
        self.__very_private = "I'm name-mangled"
    
    def greet(self) -> str:
        """Instance method."""
        return f"Hello, I'm {self.name}"
    
    @classmethod
    def from_birth_year(cls, name: str, birth_year: int) -> 'Person':
        """Alternative constructor using class method."""
        age = 2024 - birth_year
        return cls(name, age)
    
    @staticmethod
    def is_adult(age: int) -> bool:
        """Static method - doesn't need instance or class."""
        return age >= 18


# Usage
person1 = Person("Alice", 30)
person2 = Person.from_birth_year("Bob", 1995)

print(person1.greet())           # Hello, I'm Alice
print(person2.greet())           # Hello, I'm Bob
print(Person.is_adult(30))       # True
print(Person.species)            # Homo sapiens
```

## 1.3 Class Body Execution

Python executes the class body when the class is defined:

```python
import sys

class Tracer:
    """Demonstrates that class body is executed at definition time."""
    
    print("1. Class body starts executing")
    
    class_level_var = []
    print(f"2. class_level_var created: {class_level_var}")
    
    def __init__(self):
        print("4. __init__ called when instance created")
    
    print("3. Class body finished executing")

print("Outside class definition")
t = Tracer()
```

Output:
```
1. Class body starts executing
2. class_level_var created: []
3. Class body finished executing
Outside class definition
4. __init__ called when instance created
```

## 1.4 Instance vs Class Attributes (Common Pitfall)

```python
class Dangerous:
    """Common mistake: mutable class attribute."""
    items = []  # Shared by ALL instances!
    
    def add_item(self, item):
        self.items.append(item)  # Modifies shared list!


class Safe:
    """Correct approach: initialize in __init__."""
    def __init__(self):
        self.items = []  # Each instance gets its own list
    
    def add_item(self, item):
        self.items.append(item)


# Demonstrating the problem
d1 = Dangerous()
d2 = Dangerous()

d1.add_item("apple")
d2.add_item("banana")

print(d1.items)  # ['apple', 'banana'] - UNEXPECTED!
print(d2.items)  # ['apple', 'banana'] - UNEXPECTED!

# Safe approach
s1 = Safe()
s2 = Safe()

s1.add_item("apple")
s2.add_item("banana")

print(s1.items)  # ['apple'] - Correct!
print(s2.items)  # ['banana'] - Correct!
```

## 1.5 Dunder Methods (Magic Methods)

```python
class Vector:
    """Comprehensive example of dunder methods."""
    
    def __init__(self, x: float = 0, y: float = 0):
        self.x = x
        self.y = y
    
    # Representation
    def __repr__(self) -> str:
        """Unambiguous representation for developers."""
        return f"Vector({self.x}, {self.y})"
    
    def __str__(self) -> str:
        """Readable representation for users."""
        return f"({self.x}, {self.y})"
    
    # Comparison operators
    def __eq__(self, other) -> bool:
        if not isinstance(other, Vector):
            return NotImplemented
        return self.x == other.x and self.y == other.y
    
    def __lt__(self, other) -> bool:
        if not isinstance(other, Vector):
            return NotImplemented
        return (self.x ** 2 + self.y ** 2) < (other.x ** 2 + other.y ** 2)
    
    def __hash__(self) -> int:
        return hash((self.x, self.y))
    
    # Arithmetic operators
    def __add__(self, other):
        if not isinstance(other, Vector):
            return NotImplemented
        return Vector(self.x + other.x, self.y + other.y)
    
    def __sub__(self, other):
        if not isinstance(other, Vector):
            return NotImplemented
        return Vector(self.x - other.x, self.y - other.y)
    
    def __mul__(self, scalar):
        if not isinstance(scalar, (int, float)):
            return NotImplemented
        return Vector(self.x * scalar, self.y * scalar)
    
    def __rmul__(self, scalar):
        """Called when left operand doesn't support multiplication."""
        return self.__mul__(scalar)
    
    # Unary operators
    def __neg__(self):
        return Vector(-self.x, -self.y)
    
    def __abs__(self):
        return (self.x ** 2 + self.y ** 2) ** 0.5
    
    # Container protocol
    def __len__(self):
        return 2
    
    def __getitem__(self, index):
        if index == 0:
            return self.x
        elif index == 1:
            return self.y
        raise IndexError("Vector index out of range")
    
    # Boolean conversion
    def __bool__(self):
        return self.x != 0 or self.y != 0
    
    # Context manager
    def __enter__(self):
        print(f"Entered context with vector {self}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        print(f"Exiting context with vector {self}")
        return False


# Usage examples
v1 = Vector(3, 4)
v2 = Vector(1, 2)

print(repr(v1))          # Vector(3, 4)
print(str(v1))           # (3, 4)
print(v1 + v2)           # (4, 6)
print(v1 * 2)            # (6, 8)
print(2 * v1)            # (6, 8) - uses __rmul__
print(abs(v1))           # 5.0
print(v1[0], v1[1])      # 3 4
print(bool(v1))          # True
print(bool(Vector()))    # False

# Can be used in sets (because __hash__ is defined)
vectors = {v1, v2, Vector(3, 4)}
print(vectors)           # {Vector(3, 4), Vector(1, 2)}

# Context manager usage
with Vector(5, 6) as v:
    print(f"Inside: {v}")
```

## 1.6 Callable Objects

```python
class Multiplier:
    """Make instances callable."""
    
    def __init__(self, factor: float):
        self.factor = factor
    
    def __call__(self, x: float) -> float:
        return x * self.factor
    
    def __call__(self, *args):
        """Overloaded to handle multiple arguments."""
        if len(args) == 1:
            return args[0] * self.factor
        return tuple(x * self.factor for x in args)


# Usage
double = Multiplier(2)
triple = Multiplier(3)

print(double(5))           # 10
print(triple(5))           # 15
print(double(1, 2, 3))     # (2, 4, 6)

# Useful for creating configurable functions
class ConfigurableValidator:
    def __init__(self, min_val=0, max_val=100):
        self.min_val = min_val
        self.max_val = max_val
    
    def __call__(self, value):
        if not self.min_val <= value <= self.max_val:
            raise ValueError(f"{value} not in range [{self.min_val}, {self.max_val}]")
        return True


validate_age = ConfigurableValidator(0, 120)
validate_percentage = ConfigurableValidator(0, 100)

validate_age(25)           # OK
validate_percentage(50)    # OK
# validate_age(150)        # Raises ValueError
```

## 1.7 Dynamic Attribute Access

```python
class DynamicAttributes:
    """Demonstrates dynamic attribute handling."""
    
    def __init__(self):
        self._data = {}
    
    def __getattr__(self, name):
        """Called when attribute not found through normal means."""
        if name.startswith('get_'):
            attr_name = name[4:]
            return lambda: self._data.get(attr_name)
        raise AttributeError(f"'{type(self).__name__}' has no attribute '{name}'")
    
    def __setattr__(self, name, value):
        """Intercept all attribute assignments."""
        if name == '_data':
            # Use object.__setattr__ to avoid infinite recursion
            object.__setattr__(self, name, value)
        else:
            self._data[name] = value
    
    def __delattr__(self, name):
        """Intercept attribute deletion."""
        if name in self._data:
            del self._data[name]
        else:
            raise AttributeError(f"'{type(self).__name__}' has no attribute '{name}'")
    
    def __dir__(self):
        """Customize dir() output."""
        return list(self._data.keys())


# Usage
obj = DynamicAttributes()
obj.name = "Alice"
obj.age = 30

print(obj.name)           # Alice
print(obj.get_name())     # Alice (dynamically created method!)
print(dir(obj))           # ['name', 'age']
```

---

# 2. Inheritance

## 2.1 Basic Inheritance

```python
class Animal:
    """Base class demonstrating inheritance patterns."""
    
    def __init__(self, name: str, age: int):
        self.name = name
        self.age = age
    
    def speak(self) -> str:
        raise NotImplementedError("Subclasses must implement speak()")
    
    def __str__(self):
        return f"{self.__class__.__name__}(name='{self.name}', age={self.age})"


class Dog(Animal):
    """Subclass with method override."""
    
    def __init__(self, name: str, age: int, breed: str):
        # Call parent's __init__
        super().__init__(name, age)
        self.breed = breed
    
    def speak(self) -> str:
        return f"{self.name} says: Woof!"
    
    def fetch(self, item: str) -> str:
        return f"{self.name} fetches the {item}"


class Cat(Animal):
    """Subclass with different initialization pattern."""
    
    def __init__(self, name: str, age: int, indoor: bool = True):
        super().__init__(name, age)
        self.indoor = indoor
    
    def speak(self) -> str:
        return f"{self.name} says: Meow!"
    
    def purr(self) -> str:
        return f"{self.name} purrs softly..."


# Usage
dog = Dog("Buddy", 5, "Golden Retriever")
cat = Cat("Whiskers", 3)

print(dog)                 # Dog(name='Buddy', age=5)
print(dog.speak())         # Buddy says: Woof!
print(dog.fetch("ball"))   # Buddy fetches the ball

print(cat)                 # Cat(name='Whiskers', age=3)
print(cat.speak())         # Whiskers says: Meow!
print(cat.purr())          # Whiskers purrs softly...
```

## 2.2 Super() Deep Dive

```python
class Base:
    def __init__(self):
        print("Base.__init__")
        self.base_value = "base"
    
    def method(self):
        print("Base.method")
        return "base"


class Middle(Base):
    def __init__(self):
        print("Middle.__init__ start")
        super().__init__()  # Calls Base.__init__
        print("Middle.__init__ end")
        self.middle_value = "middle"
    
    def method(self):
        print("Middle.method start")
        result = super().method()  # Calls Base.method
        print("Middle.method end")
        return f"middle -> {result}"


class Child(Middle):
    def __init__(self):
        print("Child.__init__ start")
        super().__init__()  # Calls Middle.__init__
        print("Child.__init__ end")
        self.child_value = "child"
    
    def method(self):
        print("Child.method start")
        result = super().method()  # Calls Middle.method
        print("Child.method end")
        return f"child -> {result}"


# Observe the order
child = Child()
"""
Child.__init__ start
Middle.__init__ start
Base.__init__
Middle.__init__ end
Child.__init__ end
"""

print(child.method())
"""
Child.method start
Middle.method start
Base.method
Middle.method end
Child.method end
child -> middle -> base
"""
```

## 2.3 Super() with Arguments

```python
class Person:
    def __init__(self, name, age):
        self.name = name
        self.age = age
    
    def introduce(self):
        return f"I'm {self.name}, {self.age} years old"


class Employee(Person):
    def __init__(self, name, age, employee_id, department):
        # Pass only the relevant arguments to parent
        super().__init__(name, age)
        self.employee_id = employee_id
        self.department = department
    
    def introduce(self):
        # Extend parent's method
        base_intro = super().introduce()
        return f"{base_intro}, working in {self.department}"


class Manager(Employee):
    def __init__(self, name, age, employee_id, department, team_size):
        super().__init__(name, age, employee_id, department)
        self.team_size = team_size
        self.direct_reports = []
    
    def add_report(self, employee: Employee):
        self.direct_reports.append(employee)
    
    def introduce(self):
        base_intro = super().introduce()
        return f"{base_intro}, managing {self.team_size} people"


# Usage
emp = Employee("Alice", 30, "E001", "Engineering")
mgr = Manager("Bob", 45, "M001", "Engineering", 5)

print(emp.introduce())  # I'm Alice, 30 years old, working in Engineering
print(mgr.introduce())  # I'm Bob, 45 years old, managing 5 people, working in Engineering

mgr.add_report(emp)
print(f"Reports: {[e.name for e in mgr.direct_reports]}")
```

## 2.4 Method Resolution with Inheritance

```python
class A:
    def method(self):
        print("A.method")
        return "A"
    
    def only_in_a(self):
        return "Only in A"


class B(A):
    def method(self):
        print("B.method")
        # Call parent method
        result = super().method()
        return f"B -> {result}"
    
    def only_in_b(self):
        return "Only in B"


class C(A):
    def method(self):
        print("C.method")
        result = super().method()
        return f"C -> {result}"


class D(B, C):
    def method(self):
        print("D.method")
        result = super().method()
        return f"D -> {result}"


d = D()
print(d.method())
print(d.only_in_a())  # Inherited from A
print(d.only_in_b())  # Inherited from B
```

---

# 3. Multiple Inheritance

## 3.1 Basic Multiple Inheritance

```python
class Flyable:
    """Mixin for flying behavior."""
    
    def fly(self) -> str:
        return f"{self.__class__.__name__} takes to the sky!"
    
    def land(self) -> str:
        return f"{self.__class__.__name__} lands safely."


class Swimmable:
    """Mixin for swimming behavior."""
    
    def swim(self) -> str:
        return f"{self.__class__.__name__} swims through the water!"
    
    def dive(self, depth: int) -> str:
        return f"{self.__class__.__name__} dives to {depth} meters."


class Walkable:
    """Mixin for walking behavior."""
    
    def walk(self) -> str:
        return f"{self.__class__.__name__} walks on land."
    
    def run(self) -> str:
        return f"{self.__class__.__name__} runs fast!"


class Duck(Flyable, Swimmable, Walkable):
    """Duck inherits from multiple classes."""
    
    def __init__(self, name: str):
        self.name = name
    
    def __str__(self):
        return self.name


class Penguin(Swimmable, Walkable):
    """Penguin can swim and walk but not fly."""
    
    def __init__(self, name: str):
        self.name = name
    
    def __str__(self):
        return self.name


class Eagle(Flyable, Walkable):
    """Eagle can fly and walk but not swim."""
    
    def __init__(self, name: str):
        self.name = name
    
    def __str__(self):
        return self.name


# Usage
donald = Duck("Donald")
print(donald.fly())    # Duck takes to the sky!
print(donald.swim())   # Duck swims through the water!
print(donald.walk())   # Duck walks on land.

penguin = Penguin("Pingu")
print(penguin.swim())  # Penguin swims through the water!
print(penguin.walk())  # Penguin walks on land.
# penguin.fly()       # AttributeError!

eagle = Eagle("Aquila")
print(eagle.fly())     # Eagle takes to the sky!
print(eagle.walk())    # Eagle walks on land.
```

## 3.2 Diamond Problem

```python
class A:
    def method(self):
        print("A.method")
        return "A"


class B(A):
    def method(self):
        print("B.method")
        result = super().method()
        return f"B({result})"


class C(A):
    def method(self):
        print("C.method")
        result = super().method()
        return f"C({result})"


class D(B, C):
    def method(self):
        print("D.method")
        result = super().method()
        return f"D({result})"


# Check MRO
print(D.__mro__)
# (<class 'D'>, <class 'B'>, <class 'C'>, <class 'A'>, <class 'object'>)

d = D()
print(d.method())
"""
D.method
B.method
C.method
A.method
D(B(C(A)))
"""

# Without super(), A.method would be called twice!
```

## 3.3 Cooperative Multiple Inheritance

```python
class LoggedMixin:
    """Mixin that adds logging to method calls."""
    
    def log(self, message: str):
        print(f"[LOG] {message}")
    
    def method_with_log(self):
        self.log("Starting method_with_log")
        result = self.actual_method()
        self.log(f"Finished method_with_log: {result}")
        return result


class ValidatedMixin:
    """Mixin that adds validation."""
    
    def validate(self, value):
        if value < 0:
            raise ValueError("Value must be non-negative")
        return True


class Processor(LoggedMixin, ValidatedMixin):
    """Class using multiple mixins."""
    
    def __init__(self):
        self.data = []
    
    def actual_method(self):
        return "Processed!"
    
    def add_data(self, value):
        self.validate(value)  # From ValidatedMixin
        self.data.append(value)
        self.log(f"Added {value}")  # From LoggedMixin


# Usage
proc = Processor()
proc.add_data(10)       # [LOG] Added 10
proc.add_data(20)       # [LOG] Added 20
# proc.add_data(-5)     # Raises ValueError
print(proc.method_with_log())
```

---

# 4. MRO (Method Resolution Order)

## 4.1 Understanding MRO

```python
class O:  # object
    pass

class A(O):
    def method(self):
        print("A")
        super().method()

class B(O):
    def method(self):
        print("B")
        super().method()

class C(A, B):
    def method(self):
        print("C")
        super().method()

# Examine MRO
print("C.__mro__:")
for cls in C.__mro__:
    print(f"  {cls}")

print("\nC.__mro__ tuple:", C.__mro__)
print("C.mro():", C.mro())
```

Output:
```
C.__mro__:
  <class 'C'>
  <class 'A'>
  <class 'B'>
  <class 'object'>
C.__mro__ tuple: (<class 'C'>, <class 'A'>, <class 'B'>, <class 'object'>)
C.mro(): [<class 'C'>, <class 'A'>, <class 'B'>, <class 'object'>]
```

## 4.2 C3 Linearization Algorithm

```python
# Complex hierarchy to demonstrate C3 linearization
class X: pass
class Y: pass
class Z: pass
class A(X, Y): pass
class B(Y, Z): pass
class C(A, B): pass

print("C.__mro__:")
for i, cls in enumerate(C.__mro__):
    print(f"  {i}: {cls}")

# If we change order, it might fail
try:
    class Bad(B, A):  # This would cause an error
        pass
except TypeError as e:
    print(f"\nCannot create Bad(B, A): {e}")
# TypeError: Cannot create a consistent method resolution order (MRO)
```

## 4.3 Using MRO Programmatically

```python
class Base:
    def who_am_i(self):
        return f"I am {self.__class__.__name__}"


class A(Base):
    def who_am_i(self):
        return f"A -> {super().who_am_i()}"


class B(Base):
    def who_am_i(self):
        return f"B -> {super().who_am_i()}"


class C(A, B):
    def who_am_i(self):
        return f"C -> {super().who_am_i()}"


def trace_mro(cls, method_name='who_am_i'):
    """Trace which class provides a method in the MRO."""
    print(f"\nTracing '{method_name}' for {cls.__name__}:")
    print(f"MRO: {[c.__name__ for c in cls.__mro__]}")
    
    for i, c in enumerate(cls.__mro__):
        if method_name in c.__dict__:
            print(f"  Method found at index {i}: {c.__name__}")
            print(f"  Defined in: {c}")
            return c
    print("  Method not found!")
    return None


# Usage
trace_mro(C)
c = C()
print(c.who_am_i())  # C -> A -> B -> I am C
```

## 4.4 Super() and MRO Interaction

```python
class Base:
    def __init__(self):
        print(f"Base.__init__ called")
        print(f"  super() points to: {super().__class__}")
        super().__init__()


class A(Base):
    def __init__(self):
        print(f"A.__init__ called")
        print(f"  super() points to: {super().__class__}")
        super().__init__()


class B(Base):
    def __init__(self):
        print(f"B.__init__ called")
        print(f"  super() points to: {super().__class__}")
        super().__init__()


class C(A, B):
    def __init__(self):
        print(f"C.__init__ called")
        print(f"  super() points to: {super().__class__}")
        super().__init__()


print("Creating C():")
print("=" * 40)
c = C()
```

Output:
```
Creating C():
========================================
C.__init__ called
  super() points to: <class 'super'>
A.__init__ called
  super() points to: <class 'super'>
B.__init__ called
  super() points to: <class 'super'>
Base.__init__ called
  super() points to: <class 'super'>
```

## 4.5 Practical MRO Debugging

```python
def analyze_mro(cls):
    """Comprehensive MRO analysis tool."""
    print(f"\n{'='*50}")
    print(f"MRO Analysis for: {cls.__name__}")
    print(f"{'='*50}")
    
    # Show MRO
    print(f"\nMRO Chain:")
    for i, c in enumerate(cls.__mro__):
        arrow = " → " if i < len(cls.__mro__) - 1 else ""
        print(f"  [{i}] {c.__name__}{arrow}")
    
    # Show all methods and where they come from
    print(f"\nMethod Sources:")
    methods = {}
    for c in reversed(cls.__mro__):  # Reverse to see overrides
        for name, value in c.__dict__.items():
            if callable(value) and not name.startswith('_'):
                methods[name] = c.__name__
    
    for name, source in methods.items():
        print(f"  {name}: defined in {source}")
    
    # Check for potential issues
    print(f"\nPotential Issues:")
    issues = []
    
    # Check for method hiding
    for name in methods:
        count = sum(1 for c in cls.__mro__ if name in c.__dict__)
        if count > 1:
            issues.append(f"'{name}' is overridden {count-1} time(s)")
    
    if issues:
        for issue in issues:
            print(f"  ⚠ {issue}")
    else:
        print(f"  ✓ No issues found")


class Vehicle:
    def move(self): pass
    def stop(self): pass

class Car(Vehicle):
    def move(self): pass
    def honk(self): pass

class Boat(Vehicle):
    def move(self): pass
    def anchor(self): pass

class AmphibiousVehicle(Car, Boat):
    def move(self): pass

analyze_mro(AmphibiousVehicle)
```

---

# 5. Mixins

## 5.1 Understanding Mixins

Mixins are small classes that provide specific functionality to be inherited by other classes. They should not be used standalone.

```python
class JsonSerializableMixin:
    """Mixin to add JSON serialization capability."""
    
    import json
    
    def to_json(self) -> str:
        """Convert instance to JSON string."""
        import json
        return json.dumps(self.to_dict())
    
    @classmethod
    def from_json(cls, json_str: str):
        """Create instance from JSON string."""
        import json
        data = json.loads(json_str)
        return cls.from_dict(data)
    
    def to_dict(self) -> dict:
        """Convert instance to dictionary. Override in subclasses."""
        raise NotImplementedError
    
    @classmethod
    def from_dict(cls, data: dict):
        """Create instance from dictionary. Override in subclasses."""
        raise NotImplementedError


class ValidationMixin:
    """Mixin to add validation capability."""
    
    _validators = {}
    
    def validate(self) -> bool:
        """Run all validators and return True if all pass."""
        errors = self.get_validation_errors()
        if errors:
            raise ValueError(f"Validation failed: {errors}")
        return True
    
    def get_validation_errors(self) -> dict:
        """Return dict of field: error_message for invalid fields."""
        errors = {}
        for field, validators in self._validators.items():
            value = getattr(self, field, None)
            for validator in validators:
                try:
                    validator(value)
                except ValueError as e:
                    errors[field] = str(e)
        return errors
    
    def is_valid(self) -> bool:
        """Check if instance is valid without raising exception."""
        return len(self.get_validation_errors()) == 0
    
    @classmethod
    def add_validator(cls, field: str, validator):
        """Add a validator for a field."""
        if field not in cls._validators:
            cls._validators[field] = []
        cls._validators[field].append(validator)


# Helper validators
def not_empty(value):
    if not value:
        raise ValueError("cannot be empty")

def min_length(n):
    def validator(value):
        if len(value) < n:
            raise ValueError(f"must be at least {n} characters")
    return validator

def in_range(min_val, max_val):
    def validator(value):
        if not min_val <= value <= max_val:
            raise ValueError(f"must be between {min_val} and {max_val}")
    return validator


class User(JsonSerializableMixin, ValidationMixin):
    """User class with JSON and validation capabilities."""
    
    _validators = {
        'username': [not_empty, min_length(3)],
        'age': [in_range(0, 120)]
    }
    
    def __init__(self, username: str, age: int, email: str):
        self.username = username
        self.age = age
        self.email = email
    
    def to_dict(self) -> dict:
        return {
            'username': self.username,
            'age': self.age,
            'email': self.email
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            username=data['username'],
            age=data['age'],
            email=data['email']
        )


# Usage
user = User("john_doe", 30, "john@example.com")

# JSON serialization
json_str = user.to_json()
print(f"JSON: {json_str}")

# Deserialization
new_user = User.from_json(json_str)
print(f"Restored: {new_user.username}")

# Validation
valid_user = User("alice", 25, "alice@example.com")
print(f"Is valid: {valid_user.is_valid()}")  # True
valid_user.validate()  # No exception

invalid_user = User("", 150, "")
print(f"Errors: {invalid_user.get_validation_errors()}")
# {'username': ['cannot be empty', 'must be at least 3 characters'], 'age': ['must be between 0 and 120']}
```

## 5.2 Logging Mixin

```python
import logging
from functools import wraps
from typing import Any

class LoggingMixin:
    """Mixin that adds method call logging."""
    
    _log_level = logging.DEBUG
    _logger_name = None
    
    @property
    def logger(self) -> logging.Logger:
        name = self._logger_name or f"{self.__class__.__module__}.{self.__class__.__name__}"
        return logging.getLogger(name)
    
    def log_method_call(self, method_name: str, *args, **kwargs):
        self.logger.log(self._log_level, 
            f"Calling {method_name} with args={args}, kwargs={kwargs}")
    
    def log_method_return(self, method_name: str, result: Any):
        self.logger.log(self._log_level,
            f"{method_name} returned: {result}")
    
    def log_exception(self, method_name: str, exc: Exception):
        self.logger.error(f"{method_name} raised: {exc}")


def logged(cls):
    """Class decorator to add logging to all public methods."""
    
    for name, method in list(cls.__dict__.items()):
        if callable(method) and not name.startswith('_'):
            original_method = method
            
            @wraps(original_method)
            def wrapper(self, *args, _method_name=name, **kwargs):
                self.log_method_call(_method_name, *args, **kwargs)
                try:
                    result = original_method(self, *args, **kwargs)
                    self.log_method_return(_method_name, result)
                    return result
                except Exception as e:
                    self.log_exception(_method_name, e)
                    raise
            
            setattr(cls, name, wrapper)
    
    return cls


# Setup logging
logging.basicConfig(level=logging.DEBUG, format='%(name)s - %(message)s')


@logged
class Calculator(LoggingMixin):
    """Calculator with automatic logging."""
    
    def add(self, a, b):
        return a + b
    
    def divide(self, a, b):
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b


# Usage
calc = Calculator()
calc.add(5, 3)
calc.divide(10, 2)
try:
    calc.divide(10, 0)
except ValueError:
    pass
```

## 5.3 Timestamp Mixin

```python
from datetime import datetime
from typing import Optional

class TimestampMixin:
    """Mixin to add creation and modification timestamps."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._created_at = datetime.now()
        self._updated_at = self._created_at
    
    @property
    def created_at(self) -> datetime:
        return self._created_at
    
    @property
    def updated_at(self) -> datetime:
        return self._updated_at
    
    def touch(self):
        """Update the modification timestamp."""
        self._updated_at = datetime.now()
    
    def age(self) -> float:
        """Return age in seconds since creation."""
        return (datetime.now() - self._created_at).total_seconds()


class SoftDeleteMixin:
    """Mixin to add soft delete functionality."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._deleted_at: Optional[datetime] = None
        self._is_deleted = False
    
    def soft_delete(self):
        """Mark as deleted without removing."""
        self._deleted_at = datetime.now()
        self._is_deleted = True
    
    def restore(self):
        """Restore a soft-deleted instance."""
        self._deleted_at = None
        self._is_deleted = False
    
    @property
    def is_deleted(self) -> bool:
        return self._is_deleted
    
    @property
    def deleted_at(self) -> Optional[datetime]:
        return self._deleted_at


class Document(TimestampMixin, SoftDeleteMixin):
    """Document with timestamps and soft delete."""
    
    def __init__(self, title: str, content: str):
        super().__init__()
        self.title = title
        self.content = content
    
    def update_content(self, new_content: str):
        self.content = new_content
        self.touch()  # From TimestampMixin


# Usage
import time

doc = Document("My Doc", "Initial content")
print(f"Created: {doc.created_at}")
print(f"Is deleted: {doc.is_deleted}")

time.sleep(0.1)
doc.update_content("Updated content")
print(f"Updated: {doc.updated_at}")
print(f"Age: {doc.age():.2f} seconds")

doc.soft_delete()
print(f"Is deleted: {doc.is_deleted}")
print(f"Deleted at: {doc.deleted_at}")

doc.restore()
print(f"Is deleted: {doc.is_deleted}")
```

## 5.4 Representation Mixin

```python
class ReprMixin:
    """Mixin to provide automatic __repr__ based on __init__ parameters."""
    
    def __repr__(self) -> str:
        attrs = []
        for key, value in self.__dict__.items():
            if not key.startswith('_'):
                attrs.append(f"{key}={value!r}")
        return f"{self.__class__.__name__}({', '.join(attrs)})"


class EqMixin:
    """Mixin to provide automatic __eq__ and __hash__ based on specified attributes."""
    
    _eq_attributes: tuple = ()
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, self.__class__):
            return NotImplemented
        return all(
            getattr(self, attr) == getattr(other, attr)
            for attr in self._eq_attributes
        )
    
    def __hash__(self) -> int:
        return hash(tuple(getattr(self, attr) for attr in self._eq_attributes))


class ComparisonMixin:
    """Mixin to add comparison operators based on a key attribute."""
    
    _compare_key: str = None
    
    def _get_compare_value(self):
        if self._compare_key is None:
            raise NotImplementedError("Define _compare_key")
        return getattr(self, self._compare_key)
    
    def __lt__(self, other):
        if not isinstance(other, self.__class__):
            return NotImplemented
        return self._get_compare_value() < other._get_compare_value()
    
    def __le__(self, other):
        if not isinstance(other, self.__class__):
            return NotImplemented
        return self._get_compare_value() <= other._get_compare_value()
    
    def __gt__(self, other):
        if not isinstance(other, self.__class__):
            return NotImplemented
        return self._get_compare_value() > other._get_compare_value()
    
    def __ge__(self, other):
        if not isinstance(other, self.__class__):
            return NotImplemented
        return self._get_compare_value() >= other._get_compare_value()


class Product(ReprMixin, EqMixin, ComparisonMixin):
    _eq_attributes = ('sku',)
    _compare_key = 'price'
    
    def __init__(self, sku: str, name: str, price: float):
        self.sku = sku
        self.name = name
        self.price = price


# Usage
p1 = Product("SKU001", "Widget", 9.99)
p2 = Product("SKU001", "Widget Pro", 19.99)  # Same SKU
p3 = Product("SKU002", "Gadget", 14.99)

print(p1)                    # Product(sku='SKU001', name='Widget', price=9.99)
print(p1 == p2)              # True (same SKU)
print(p1 == p3)              # False

print(p1 < p3)               # True (9.99 < 14.99)
print(p3 > p2)               # False (14.99 < 19.99)

products = [p2, p1, p3]
print(sorted(products))      # Sorted by price
```

---

# 6. Protocols

## 6.1 Introduction to Protocols (Structural Subtyping)

Protocols enable structural subtyping (duck typing with static type checking).

```python
from typing import Protocol, runtime_checkable, Any

# Define protocols
class Drawable(Protocol):
    def draw(self) -> str:
        ...


class Resizable(Protocol):
    def resize(self, factor: float) -> None:
        ...


class Movable(Protocol):
    def move(self, x: float, y: float) -> None:
        ...


class Saveable(Protocol):
    def save(self, path: str) -> bool:
        ...


# Classes that satisfy protocols without inheriting
class Circle:
    def __init__(self, radius: float):
        self.radius = radius
    
    def draw(self) -> str:
        return f"Drawing circle with radius {self.radius}"


class Rectangle:
    def __init__(self, width: float, height: float):
        self.width = width
        self.height = height
    
    def draw(self) -> str:
        return f"Drawing rectangle {self.width}x{self.height}"
    
    def resize(self, factor: float) -> None:
        self.width *= factor
        self.height *= factor
    
    def move(self, x: float, y: float) -> None:
        self.x = x
        self.y = y
    
    def save(self, path: str) -> bool:
        print(f"Saving rectangle to {path}")
        return True


class Triangle:
    def __init__(self, base: float, height: float):
        self.base = base
        self.height = height
    
    def draw(self) -> str:
        return f"Drawing triangle with base {self.base}"


# Functions that use protocols
def render(shape: Drawable) -> None:
    """Accepts anything that has a draw method."""
    print(shape.draw())


def scale_and_save(obj: Resizable & Saveable, factor: float, path: str) -> None:
    """Accepts anything that is both Resizable and Saveable."""
    obj.resize(factor)
    obj.save(path)


# Usage
circle = Circle(5)
rectangle = Rectangle(10, 20)
triangle = Triangle(8, 6)

render(circle)      # Works - Circle has draw()
render(rectangle)   # Works - Rectangle has draw()
render(triangle)    # Works - Triangle has draw()

scale_and_save(rectangle, 2.0, "output.txt")  # Works
# scale_and_save(circle, 2.0, "output.txt")  # Type error - Circle not Resizable
```

## 6.2 Runtime Checkable Protocols

```python
from typing import Protocol, runtime_checkable, Iterable

@runtime_checkable
class Closeable(Protocol):
    def close(self) -> None:
        ...


@runtime_checkable
class SizedIterable(Protocol, Iterable):
    """Protocol that is both Sized and Iterable."""
    def __len__(self) -> int:
        ...


# Test classes
class File:
    def close(self) -> None:
        print("File closed")


class Connection:
    def close(self) -> None:
        print("Connection closed")


class NotCloseable:
    def do_something(self) -> None:
        pass


# Runtime checks
file = File()
connection = Connection()
not_closeable = NotCloseable()

print(isinstance(file, Closeable))           # True
print(isinstance(connection, Closeable))     # True
print(isinstance(not_closeable, Closeable))  # False

# Works with built-in types too
print(isinstance([1, 2, 3], SizedIterable))  # True
print(isinstance("hello", SizedIterable))    # True
print(isinstance(123, SizedIterable))        # False


def safe_close(obj: Any) -> bool:
    """Safely close an object if it supports closing."""
    if isinstance(obj, Closeable):
        obj.close()
        return True
    return False


safe_close(file)           # File closed
safe_close(not_closeable)  # Returns False
```

## 6.3 Protocol with Attributes

```python
from typing import Protocol, Any

class HasName(Protocol):
    """Protocol for objects with a 'name' attribute."""
    name: str


class HasCoordinates(Protocol):
    """Protocol for objects with x, y coordinates."""
    x: float
    y: float


class NamedPoint(HasName, HasCoordinates):
    """Explicitly implements both protocols."""
    def __init__(self, name: str, x: float, y: float):
        self.name = name
        self.x = x
        self.y = y


class ImplicitPoint:
    """Implicitly implements HasCoordinates (structural typing)."""
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y


def get_name(obj: HasName) -> str:
    return obj.name


def distance(p1: HasCoordinates, p2: HasCoordinates) -> float:
    return ((p1.x - p2.x) ** 2 + (p1.y - p2.y) ** 2) ** 0.5


# Usage
named = NamedPoint("Origin", 0, 0)
implicit = ImplicitPoint(3, 4)

print(get_name(named))          # Origin
print(distance(named, implicit))  # 5.0
```

## 6.4 Callback Protocol

```python
from typing import Protocol, Callable, TypeVar

T = TypeVar('T')

class Handler(Protocol[T]):
    """Protocol for handler callables."""
    def __call__(self, value: T) -> bool:
        ...


class DataProcessor:
    """Processor that accepts any callable matching the Handler protocol."""
    
    def __init__(self):
        self._handlers: list[Handler] = []
    
    def add_handler(self, handler: Handler) -> None:
        self._handlers.append(handler)
    
    def process(self, data: list[T]) -> list[T]:
        results = []
        for item in data:
            accepted = True
            for handler in self._handlers:
                if not handler(item):
                    accepted = False
                    break
            if accepted:
                results.append(item)
        return results


# Different handler implementations
def is_positive(n: int) -> bool:
    return n > 0


def is_even(n: int) -> bool:
    return n % 2 == 0


class LessThan:
    """Handler class that's callable."""
    def __init__(self, limit: int):
        self.limit = limit
    
    def __call__(self, n: int) -> bool:
        return n < self.limit


# Usage
processor = DataProcessor()
processor.add_handler(is_positive)
processor.add_handler(is_even)
processor.add_handler(LessThan(50))

data = [-2, -1, 0, 1, 2, 3, 4, 50, 48, 100]
result = processor.process(data)
print(result)  # [2, 4, 48]
```

## 6.5 Protocol Inheritance

```python
from typing import Protocol

class Readable(Protocol):
    def read(self, size: int = -1) -> bytes:
        ...


class Writable(Protocol):
    def write(self, data: bytes) -> int:
        ...


class Seekable(Protocol):
    def seek(self, offset: int, whence: int = 0) -> int:
        ...

    def tell(self) -> int:
        ...


class ReadableWritable(Readable, Writable, Protocol):
    """Protocol that combines Readable and Writable."""
    pass


class FullStream(ReadableWritable, Seekable, Protocol):
    """Complete stream protocol with all capabilities."""
    pass


class MyFileStream:
    """Implements FullStream without explicit inheritance."""
    
    def __init__(self, filename: str):
        self.filename = filename
        self._position = 0
    
    def read(self, size: int = -1) -> bytes:
        print(f"Reading {size} bytes from {self.filename}")
        return b"sample data"
    
    def write(self, data: bytes) -> int:
        print(f"Writing {len(data)} bytes to {self.filename}")
        return len(data)
    
    def seek(self, offset: int, whence: int = 0) -> int:
        self._position = offset
        return self._position
    
    def tell(self) -> int:
        return self._position


def copy_stream(source: Readable, dest: Writable, size: int = 4096) -> int:
    """Copy from any readable to any writable."""
    total = 0
    while True:
        data = source.read(size)
        if not data:
            break
        written = dest.write(data)
        total += written
    return total


# Usage
source = MyFileStream("input.txt")
dest = MyFileStream("output.txt")
copied = copy_stream(source, dest)
print(f"Copied {copied} bytes")
```

---

# 7. Abstract Base Classes

## 7.1 Basic ABC Usage

```python
from abc import ABC, abstractmethod

class Shape(ABC):
    """Abstract base class for shapes."""
    
    @abstractmethod
    def area(self) -> float:
        """Calculate and return the area."""
        pass
    
    @abstractmethod
    def perimeter(self) -> float:
        """Calculate and return the perimeter."""
        pass
    
    def describe(self) -> str:
        """Concrete method available to all subclasses."""
        return f"{self.__class__.__name__}: area={self.area():.2f}, perimeter={self.perimeter():.2f}"


class Circle(Shape):
    def __init__(self, radius: float):
        self.radius = radius
    
    def area(self) -> float:
        import math
        return math.pi * self.radius ** 2
    
    def perimeter(self) -> float:
        import math
        return 2 * math.pi * self.radius


class Rectangle(Shape):
    def __init__(self, width: float, height: float):
        self.width = width
        self.height = height
    
    def area(self) -> float:
        return self.width * self.height
    
    def perimeter(self) -> float:
        return 2 * (self.width + self.height)


# Cannot instantiate abstract class
try:
    shape = Shape()  # TypeError!
except TypeError as e:
    print(f"Cannot instantiate Shape: {e}")

# Can instantiate concrete subclasses
circle = Circle(5)
rectangle = Rectangle(4, 6)

print(circle.describe())      # Circle: area=78.54, perimeter=31.42
print(rectangle.describe())   # Rectangle: area=24.00, perimeter=20.00
```

## 7.2 Abstract Properties and Class Methods

```python
from abc import ABC, abstractmethod, abstractproperty

class DatabaseConnector(ABC):
    """Abstract base class for database connectors."""
    
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        self._connected = False
    
    @abstractproperty
    def db_type(self) -> str:
        """Return the type of database."""
        pass
    
    @property
    @abstractmethod
    def is_connected(self) -> bool:
        """Check if connected to database."""
        pass
    
    @abstractmethod
    def connect(self) -> None:
        """Establish connection to database."""
        pass
    
    @abstractmethod
    def disconnect(self) -> None:
        """Close connection to database."""
        pass
    
    @abstractmethod
    def execute(self, query: str) -> list:
        """Execute a query and return results."""
        pass
    
    @classmethod
    @abstractmethod
    def create_from_env(cls) -> 'DatabaseConnector':
        """Factory method to create connector from environment."""
        pass
    
    def query(self, sql: str) -> list:
        """Template method with common logic."""
        if not self.is_connected:
            self.connect()
        return self.execute(sql)


class PostgreSQLConnector(DatabaseConnector):
    
    @property
    def db_type(self) -> str:
        return "PostgreSQL"
    
    @property
    def is_connected(self) -> bool:
        return self._connected
    
    def connect(self) -> None:
        print(f"Connecting to PostgreSQL: {self.connection_string}")
        self._connected = True
    
    def disconnect(self) -> None:
        print("Disconnecting from PostgreSQL")
        self._connected = False
    
    def execute(self, query: str) -> list:
        print(f"Executing on PostgreSQL: {query}")
        return [{"result": "mock_data"}]
    
    @classmethod
    def create_from_env(cls) -> 'PostgreSQLConnector':
        import os
        conn_str = os.environ.get("POSTGRES_URL", "postgresql://localhost/default")
        return cls(conn_str)


class MySQLConnector(DatabaseConnector):
    
    @property
    def db_type(self) -> str:
        return "MySQL"
    
    @property
    def is_connected(self) -> bool:
        return self._connected
    
    def connect(self) -> None:
        print(f"Connecting to MySQL: {self.connection_string}")
        self._connected = True
    
    def disconnect(self) -> None:
        print("Disconnecting from MySQL")
        self._connected = False
    
    def execute(self, query: str) -> list:
        print(f"Executing on MySQL: {query}")
        return [{"result": "mock_data"}]
    
    @classmethod
    def create_from_env(cls) -> 'MySQLConnector':
        import os
        conn_str = os.environ.get("MYSQL_URL", "mysql://localhost/default")
        return cls(conn_str)


# Usage
pg = PostgreSQLConnector("postgresql://db.example.com/mydb")
print(f"Database type: {pg.db_type}")
results = pg.query("SELECT * FROM users")
pg.disconnect()

mysql = MySQLConnector.create_from_env()
print(f"Database type: {mysql.db_type}")
```

## 7.3 Registration with ABCs

```python
from abc import ABC, abstractmethod

class Plugin(ABC):
    """ABC with registration support."""
    
    @abstractmethod
    def execute(self, data: dict) -> dict:
        """Process data and return result."""
        pass
    
    @abstractmethod
    def name(self) -> str:
        """Return plugin name."""
        pass


# Register existing class without inheritance
class ExternalPlugin:
    def execute(self, data: dict) -> dict:
        data['processed_by'] = 'external'
        return data
    
    def name(self) -> str:
        return "ExternalPlugin"


# Register as virtual subclass
Plugin.register(ExternalPlugin)

# Now it's recognized as a Plugin
print(isinstance(ExternalPlugin(), Plugin))  # True
print(issubclass(ExternalPlugin, Plugin))    # True


# Plugin manager
class PluginManager:
    def __init__(self):
        self._plugins: dict[str, Plugin] = {}
    
    def register_plugin(self, plugin: Plugin) -> None:
        if not isinstance(plugin, Plugin):
            raise TypeError(f"{type(plugin)} is not a registered Plugin")
        self._plugins[plugin.name()] = plugin
    
    def get_plugin(self, name: str) -> Plugin:
        return self._plugins.get(name)
    
    def list_plugins(self) -> list[str]:
        return list(self._plugins.keys())


manager = PluginManager()
manager.register_plugin(ExternalPlugin())
print(f"Plugins: {manager.list_plugins()}")  # ['ExternalPlugin']
```

## 7.4 ABC with __subclasshook__

```python
from abc import ABC, abstractmethod

class ContainerLike(ABC):
    """ABC that can recognize container-like objects."""
    
    @classmethod
    def __subclasshook__(cls, C):
        """Custom hook to determine if a class is considered a subclass."""
        if cls is ContainerLike:
            if any("__contains__" in B.__dict__ for B in C.__mro__):
                return True
        return NotImplemented
    
    @abstractmethod
    def __contains__(self, item) -> bool:
        pass


# These classes are automatically recognized as ContainerLike
class MyList:
    def __contains__(self, item):
        return False


class MySet:
    def __contains__(self, item):
        return False


class NotAContainer:
    pass


print(issubclass(MyList, ContainerLike))      # True
print(issubclass(MySet, ContainerLike))       # True
print(issubclass(list, ContainerLike))        # True (built-in list has __contains__)
print(issubclass(NotAContainer, ContainerLike))  # False


def process_container(container: ContainerLike, item):
    """Accepts anything that behaves like a container."""
    if item in container:
        return f"Found {item}"
    return f"{item} not found"


my_list = MyList()
print(process_container(my_list, "test"))  # Works!
```

## 7.5 Complex ABC Hierarchy

```python
from abc import ABC, abstractmethod
from typing import Generic, TypeVar

T = TypeVar('T')
R = TypeVar('R')

class Source(ABC, Generic[T]):
    """Abstract data source."""
    
    @abstractmethod
    def get(self) -> T:
        """Get a single item."""
        pass
    
    @abstractmethod
    def get_many(self, count: int) -> list[T]:
        """Get multiple items."""
        pass


class Sink(ABC, Generic[T]):
    """Abstract data sink."""
    
    @abstractmethod
    def put(self, item: T) -> None:
        """Put a single item."""
        pass
    
    @abstractmethod
    def put_many(self, items: list[T]) -> None:
        """Put multiple items."""
        pass


class Transformer(ABC, Generic[T, R]):
    """Abstract transformer."""
    
    @abstractmethod
    def transform(self, item: T) -> R:
        """Transform a single item."""
        pass
    
    def transform_many(self, items: list[T]) -> list[R]:
        """Transform multiple items."""
        return [self.transform(item) for item in items]


class Pipeline(Source[R], Sink[T], ABC, Generic[T, R]):
    """Abstract pipeline combining source, sink, and transformer."""
    
    def __init__(self, source: Source[T], transformer: Transformer[T, R]):
        self._source = source
        self._transformer = transformer
        self._buffer: list[R] = []
    
    def get(self) -> R:
        if not self._buffer:
            self._process_batch()
        return self._buffer.pop(0)
    
    def get_many(self, count: int) -> list[R]:
        while len(self._buffer) < count:
            self._process_batch()
        result = self._buffer[:count]
        self._buffer = self._buffer[count:]
        return result
    
    def put(self, item: T) -> None:
        result = self._transformer.transform(item)
        self._buffer.append(result)
    
    def put_many(self, items: list[T]) -> None:
        self._buffer.extend(self._transformer.transform_many(items))
    
    def _process_batch(self) -> None:
        """Process a batch from the source."""
        items = self._source.get_many(10)
        self.put_many(items)


# Concrete implementations
class ListSource(Source[T]):
    def __init__(self, items: list[T]):
        self._items = list(items)
        self._index = 0
    
    def get(self) -> T:
        if self._index >= len(self._items):
            raise StopIteration
        item = self._items[self._index]
        self._index += 1
        return item
    
    def get_many(self, count: int) -> list[T]:
        result = self._items[self._index:self._index + count]
        self._index += count
        return result


class PrintSink(Sink[T]):
    def put(self, item: T) -> None:
        print(f"Sink received: {item}")
    
    def put_many(self, items: list[T]) -> None:
        for item in items:
            self.put(item)


class DoubleTransformer(Transformer[int, int]):
    def transform(self, item: int) -> int:
        return item * 2


class ToStringTransformer(Transformer[int, str]):
    def transform(self, item: int) -> str:
        return f"Number: {item}"


# Usage
source = ListSource([1, 2, 3, 4, 5])
transformer = ToStringTransformer(DoubleTransformer())
pipeline = Pipeline(source, transformer)

print(pipeline.get_many(3))
# ['Number: 2', 'Number: 4', 'Number: 6']
```

---

# 8. Metaclasses

## 8.1 Understanding Metaclasses

Metaclasses are "classes of classes" - they control how classes are created.

```python
# The default metaclass is 'type'
print(type(int))       # <class 'type'>
print(type(str))       # <class 'type'>
print(type(object))    # <class 'type'>

class MyClass:
    pass

print(type(MyClass))   # <class 'type'>
print(type(MyClass())) # <class '__main__.MyClass'>

# Everything is an object
print(isinstance(MyClass, type))      # True
print(isinstance(type, type))         # True
print(isinstance(object, type))       # True
print(isinstance(type, object))       # True
```

## 8.2 Basic Metaclass

```python
class Meta(type):
    """A simple metaclass."""
    
    def __new__(mcs, name, bases, namespace, **kwargs):
        print(f"Meta.__new__ called:")
        print(f"  mcs: {mcs}")
        print(f"  name: {name}")
        print(f"  bases: {bases}")
        print(f"  namespace keys: {list(namespace.keys())}")
        
        # Modify the class before it's created
        namespace['added_by_metaclass'] = "I was added by the metaclass!"
        
        # Call the parent __new__ to actually create the class
        return super().__new__(mcs, name, bases, namespace)
    
    def __init__(cls, name, bases, namespace, **kwargs):
        print(f"Meta.__init__ called for {name}")
        super().__init__(name, bases, namespace)
    
    def __call__(cls, *args, **kwargs):
        print(f"Meta.__call__ called - creating instance of {cls.__name__}")
        instance = cls.__new__(cls, *args, **kwargs)
        cls.__init__(instance, *args, **kwargs)
        return instance


class MyClass(metaclass=Meta):
    def __init__(self, value):
        self.value = value

print("\nCreating class definition...")
# Meta.__new__ and __init__ are called here

print("\nCreating instance...")
obj = MyClass(42)
# Meta.__call__ is called here

print(f"Instance value: {obj.value}")
print(f"Added attribute: {obj.added_by_metaclass}")
```

## 8.3 Metaclass for Singleton Pattern

```python
class SingletonMeta(type):
    """Metaclass that implements the Singleton pattern."""
    
    _instances: dict = {}
    
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            # First time - create instance
            instance = super().__call__(*args, **kwargs)
            cls._instances[cls] = instance
        return cls._instances[cls]


class DatabaseConnection(metaclass=SingletonMeta):
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        print(f"New connection created: {connection_string}")
    
    def query(self, sql: str):
        print(f"Executing: {sql}")


# Usage
db1 = DatabaseConnection("postgresql://localhost/db1")
db2 = DatabaseConnection("postgresql://localhost/db2")  # Ignored!

print(f"db1 is db2: {db1 is db2}")  # True
print(f"db1 connection string: {db1.connection_string}")  # postgresql://localhost/db1
```

## 8.4 Metaclass for Validation

```python
class ValidatedMeta(type):
    """Metaclass that enforces type annotations at class creation."""
    
    def __new__(mcs, name, bases, namespace, **kwargs):
        # Get type hints from the class
        hints = namespace.get('__annotations__', {})
        
        # Create __init__ wrapper if there's an __init__
        original_init = namespace.get('__init__')
        
        if original_init and hints:
            def validated_init(self, *args, **kwargs):
                # Map arguments to parameter names
                import inspect
                sig = inspect.signature(original_init)
                params = list(sig.parameters.keys())[1:]  # Skip 'self'
                
                # Build kwargs dict from args and kwargs
                bound_args = {}
                for i, arg in enumerate(args):
                    if i < len(params):
                        bound_args[params[i]] = arg
                bound_args.update(kwargs)
                
                # Validate types
                for param_name, value in bound_args.items():
                    if param_name in hints:
                        expected_type = hints[param_name]
                        if not isinstance(value, expected_type):
                            raise TypeError(
                                f"Expected {param_name} to be {expected_type}, "
                                f"got {type(value).__name__}"
                            )
                
                # Call original __init__
                original_init(self, *args, **kwargs)
            
            namespace['__init__'] = validated_init
        
        return super().__new__(mcs, name, bases, namespace)


class Person(metaclass=ValidatedMeta):
    def __init__(self, name: str, age: int, scores: list[float]):
        self.name = name
        self.age = age
        self.scores = scores


# Valid usage
p = Person("Alice", 30, [95.5, 87.3])

# Invalid usage - raises TypeError
try:
    p_invalid = Person("Bob", "thirty", [90, 85])  # age should be int
except TypeError as e:
    print(f"Validation error: {e}")
```

## 8.5 Metaclass for Method Tracing

```python
class TracingMeta(type):
    """Metaclass that adds tracing to all methods."""
    
    def __new__(mcs, name, bases, namespace, **kwargs):
        # Don't trace the metaclass itself
        if name == 'object' or not bases:
            return super().__new__(mcs, name, bases, namespace)
        
        # Wrap all methods
        for attr_name, attr_value in list(namespace.items()):
            if callable(attr_value) and not attr_name.startswith('__'):
                namespace[attr_name] = mcs._wrap_method(attr_name, attr_value)
        
        return super().__new__(mcs, name, bases, namespace)
    
    @staticmethod
    def _wrap_method(name, method):
        def wrapper(self, *args, **kwargs):
            print(f"  → {name} called with args={args}, kwargs={kwargs}")
            result = method(self, *args, **kwargs)
            print(f"  ← {name} returned: {result}")
            return result
        return wrapper


class Calculator(metaclass=TracingMeta):
    def add(self, a, b):
        return a + b
    
    def multiply(self, a, b):
        return a * b
    
    def factorial(self, n):
        if n <= 1:
            return 1
        return n * self.factorial(n - 1)


# Usage
calc = Calculator()
print("Calling add:")
calc.add(5, 3)
"""
Calling add:
  → add called with args=(5, 3), kwargs={}
  ← add returned: 8
"""

print("\nCalling factorial:")
calc.factorial(5)
"""
Calling factorial:
  → factorial called with args=(5,), kwargs={}
  → factorial called with args=(4,), kwargs={}
  → factorial called with args=(3,), kwargs={}
  → factorial called with args=(2,), kwargs={}
  → factorial called with args=(1,), kwargs={}
  ← factorial returned: 1
  ← factorial returned: 2
  ← factorial returned: 6
  ← factorial returned: 24
  ← factorial returned: 120
"""
```

## 8.6 Metaclass for Attribute Access Control

```python
class ReadOnlyMeta(type):
    """Metaclass that makes certain attributes read-only after __init__."""
    
    def __new__(mcs, name, bases, namespace, **kwargs):
        readonly_attrs = namespace.pop('_readonly_', set())
        
        # Create the class
        cls = super().__new__(mcs, name, bases, namespace)
        cls._readonly_attrs = readonly_attrs
        
        # Store original __setattr__
        cls._original_setattr = cls.__setattr__
        
        # Replace __setattr__ with our version
        def controlled_setattr(self, attr, value):
            if attr in self._readonly_attrs and hasattr(self, attr):
                raise AttributeError(
                    f"'{attr}' is read-only and cannot be modified"
                )
            self._original_setattr(attr, value)
        
        cls.__setattr__ = controlled_setattr
        
        return cls


class ImmutableConfig(metaclass=ReadOnlyMeta):
    _readonly_ = {'host', 'port', 'debug'}
    
    def __init__(self, host: str, port: int, debug: bool = False):
        self.host = host
        self.port = port
        self.debug = debug


# Usage
config = ImmutableConfig("localhost", 8080, True)

print(config.host)   # localhost
print(config.port)   # 8080

try:
    config.host = "example.com"  # Raises AttributeError
except AttributeError as e:
    print(f"Error: {e}")
```

## 8.7 Metaclass for Interface Enforcement

```python
class InterfaceMeta(type):
    """Metaclass that enforces interface implementation."""
    
    def __new__(mcs, name, bases, namespace, **kwargs):
        cls = super().__new__(mcs, name, bases, namespace)
        
        # Check if this is a concrete class (not an interface)
        is_interface = namespace.get('_is_interface', False)
        
        if not is_interface:
            # Find all interface base classes
            for base in bases:
                if hasattr(base, '_required_methods'):
                    for method_name in base._required_methods:
                        if method_name not in namespace:
                            raise NotImplementedError(
                                f"{name} must implement '{method_name}' "
                                f"required by {base.__name__}"
                            )
        
        return cls


def interface(cls):
    """Decorator to mark a class as an interface."""
    cls._is_interface = True
    cls._required_methods = {
        name for name, value in cls.__dict__.items()
        if callable(value) and not name.startswith('_')
    }
    # Remove method implementations (they're just signatures)
    for method_name in cls._required_methods:
        delattr(cls, method_name)
    return cls


@interface
class Repository:
    def get(self, id): ...
    def save(self, entity): ...
    def delete(self, id): ...
    def find_all(self): ...


class UserRepository(Repository, metaclass=InterfaceMeta):
    def get(self, id):
        return {"id": id, "name": "User"}
    
    def save(self, entity):
        print(f"Saving: {entity}")
    
    def delete(self, id):
        print(f"Deleting: {id}")
    
    def find_all(self):
        return []


# This would fail:
try:
    class IncompleteRepository(Repository, metaclass=InterfaceMeta):
        def get(self, id):
            pass
        # Missing save, delete, find_all
except NotImplementedError as e:
    print(f"Interface error: {e}")
```

---

# 9. Descriptors

## 9.1 Understanding Descriptors

Descriptors are objects that implement `__get__`, `__set__`, or `__delete__` methods.

```python
class SimpleDescriptor:
    """A basic descriptor."""
    
    def __init__(self, name):
        self.name = name
    
    def __get__(self, obj, objtype=None):
        print(f"__get__ called: name={self.name}, obj={obj}, objtype={objtype}")
        if obj is None:
            return self
        return obj.__dict__.get(self.name, f"default_{self.name}")
    
    def __set__(self, obj, value):
        print(f"__set__ called: name={self.name}, obj={obj}, value={value}")
        obj.__dict__[self.name] = value
    
    def __delete__(self, obj):
        print(f"__delete__ called: name={self.name}, obj={obj}")
        del obj.__dict__[self.name]


class MyClass:
    attr = SimpleDescriptor('attr')
    
    def __init__(self, attr):
        self.attr = attr


# Usage
obj = MyClass("initial")
# __set__ called: name=attr, obj=<MyClass object>, value=initial

value = obj.attr
# __get__ called: name=attr, obj=<MyClass object>, objtype=<class 'MyClass'>

obj.attr = "new value"
# __set__ called: name=attr, obj=<MyClass object>, value=new value

del obj.attr
# __delete__ called: name=attr, obj=<MyClass object>

# Access from class (not instance)
print(MyClass.attr)
# __get__ called: name=attr, obj=None, objtype=<class 'MyClass'>
# Returns the descriptor itself
```

## 9.2 Validated Descriptor

```python
class Validated:
    """Descriptor that validates values on assignment."""
    
    def __init__(self, validator, default=None):
        self.validator = validator
        self.default = default
        self.name = None
    
    def __set_name__(self, owner, name):
        """Called automatically when descriptor is assigned to a class attribute."""
        self.name = name
    
    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        return obj.__dict__.get(self.name, self.default)
    
    def __set__(self, obj, value):
        if not self.validator(value):
            raise ValueError(f"Invalid value for {self.name}: {value}")
        obj.__dict__[self.name] = value


# Validator functions
def is_positive(value):
    return isinstance(value, (int, float)) and value > 0

def is_email(value):
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return isinstance(value, str) and bool(re.match(pattern, value))

def is_in_range(min_val, max_val):
    def validator(value):
        return isinstance(value, (int, float)) and min_val <= value <= max_val
    return validator

def is_one_of(*options):
    def validator(value):
        return value in options
    return validator


class User:
    age = Validated(is_in_range(0, 120))
    email = Validated(is_email)
    score = Validated(is_positive, default=0)
    status = Validated(is_one_of('active', 'inactive', 'pending'), default='pending')
    
    def __init__(self, age, email):
        self.age = age
        self.email = email


# Usage
user = User(25, "user@example.com")
print(user.age)      # 25
print(user.score)    # 0 (default)
print(user.status)   # pending (default)

user.score = 95
user.status = 'active'

try:
    user.age = 150  # Invalid!
except ValueError as e:
    print(f"Error: {e}")

try:
    user.email = "invalid-email"  # Invalid!
except ValueError as e:
    print(f"Error: {e}")
```

## 9.3 Typed Descriptor

```python
from typing import Any, Type, get_type_hints

class Typed:
    """Descriptor that enforces type checking."""
    
    def __init__(self, expected_type: Type, default=None):
        self.expected_type = expected_type
        self.default = default
        self.name = None
    
    def __set_name__(self, owner, name):
        self.name = f"_{name}"
    
    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        return getattr(obj, self.name, self.default)
    
    def __set__(self, obj, value):
        if value is not None and not isinstance(value, self.expected_type):
            raise TypeError(
                f"Expected {self.expected_type.__name__} for {self.name[1:]}, "
                f"got {type(value).__name__}"
            )
        setattr(obj, self.name, value)


def typed_class(cls):
    """Class decorator that automatically creates Typed descriptors from annotations."""
    
    hints = get_type_hints(cls)
    
    for name, type_hint in hints.items():
        if not name.startswith('_') and not callable(getattr(cls, name, None)):
            # Check if it's already a descriptor
            existing = cls.__dict__.get(name)
            if not hasattr(existing, '__get__'):
                descriptor = Typed(type_hint)
                descriptor.__set_name__(cls, name)
                setattr(cls, name, descriptor)
    
    return cls


@typed_class
class Product:
    name: str
    price: float
    quantity: int
    tags: list
    
    def __init__(self, name, price, quantity, tags):
        self.name = name
        self.price = price
        self.quantity = quantity
        self.tags = tags


# Usage
p = Product("Widget", 9.99, 100, ["sale", "featured"])
print(p.name, p.price, p.quantity, p.tags)

try:
    p.price = "free"  # TypeError!
except TypeError as e:
    print(f"Error: {e}")
```

## 9.4 Lazy Descriptor

```python
import functools

class LazyProperty:
    """Descriptor that computes value only once (cached property)."""
    
    def __init__(self, func):
        self.func = func
        self.name = func.__name__
        functools.update_wrapper(self, func)
    
    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        
        # Check if already computed
        cache_name = f"_lazy_{self.name}"
        if not hasattr(obj, cache_name):
            # Compute and cache
            value = self.func(obj)
            setattr(obj, cache_name, value)
        
        return getattr(obj, cache_name)
    
    def __set__(self, obj, value):
        raise AttributeError(f"'{self.name}' is a read-only lazy property")


class DataProcessor:
    """Class with expensive computations."""
    
    def __init__(self, data: list):
        self.data = data
    
    @LazyProperty
    def total(self):
        print("Computing total...")
        return sum(self.data)
    
    @LazyProperty
    def average(self):
        print("Computing average...")
        return sum(self.data) / len(self.data) if self.data else 0
    
    @LazyProperty
    def statistics(self):
        print("Computing statistics...")
        sorted_data = sorted(self.data)
        n = len(sorted_data)
        return {
            'min': sorted_data[0] if n else None,
            'max': sorted_data[-1] if n else None,
            'median': sorted_data[n // 2] if n else None,
        }


# Usage
processor = DataProcessor([3, 1, 4, 1, 5, 9, 2, 6])

print(processor.total)    # Computing total... 31
print(processor.total)    # 31 (cached, no recomputation)

print(processor.average)  # Computing average... 3.875
print(processor.average)  # 3.875 (cached)

print(processor.statistics)
# Computing statistics...
# {'min': 1, 'max': 9, 'median': 5}
```

## 9.5 Descriptor for Dependent Properties

```python
class DependentProperty:
    """Descriptor that depends on other attributes."""
    
    def __init__(self, compute_func, depends_on):
        self.compute_func = compute_func
        self.depends_on = depends_on
        self.name = None
        self._cache = {}
    
    def __set_name__(self, owner, name):
        self.name = name
    
    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        
        # Create a cache key from dependent values
        cache_key = (id(obj),) + tuple(getattr(obj, dep) for dep in self.depends_on)
        
        if cache_key not in self._cache:
            self._cache[cache_key] = self.compute_func(obj)
        
        return self._cache[cache_key]
    
    def invalidate(self, obj):
        """Invalidate cache for an object."""
        keys_to_remove = [k for k in self._cache if k[0] == id(obj)]
        for key in keys_to_remove:
            del self._cache[key]


class Rectangle:
    """Rectangle with dependent area and perimeter."""
    
    def __init__(self, width, height):
        self._width = width
        self._height = height
    
    @property
    def width(self):
        return self._width
    
    @width.setter
    def width(self, value):
        self._width = value
        # Invalidate dependent properties
        if hasattr(self, '__class__'):
            for attr_name in dir(self.__class__):
                attr = getattr(self.__class__, attr_name, None)
                if isinstance(attr, DependentProperty):
                    attr.invalidate(self)
    
    @property
    def height(self):
        return self._height
    
    @height.setter
    def height(self, value):
        self._height = value
        # Invalidate dependent properties
        for attr_name in dir(self.__class__):
            attr = getattr(self.__class__, attr_name, None)
            if isinstance(attr, DependentProperty):
                attr.invalidate(self)
    
    area = DependentProperty(
        lambda self: self.width * self.height,
        depends_on=['width', 'height']
    )
    
    perimeter = DependentProperty(
        lambda self: 2 * (self.width + self.height),
        depends_on=['width', 'height']
    )
    
    diagonal = DependentProperty(
        lambda self: (self.width ** 2 + self.height ** 2) ** 0.5,
        depends_on=['width', 'height']
    )


# Usage
rect = Rectangle(3, 4)

print(f"Area: {rect.area}")       # 12
print(f"Perimeter: {rect.perimeter}")  # 14
print(f"Diagonal: {rect.diagonal}")    # 5.0

rect.width = 6
rect.height = 8

print(f"Area: {rect.area}")       # 48 (recomputed)
print(f"Perimeter: {rect.perimeter}")  # 28 (recomputed)
print(f"Diagonal: {rect.diagonal}")    # 10.0 (recomputed)
```

## 9.6 Class-level Descriptor State

```python
class CounterDescriptor:
    """Descriptor that tracks access counts per class."""
    
    def __init__(self):
        self._access_counts = {}  # {class: count}
    
    def __get__(self, obj, objtype=None):
        if objtype is None:
            objtype = type(obj)
        
        if objtype not in self._access_counts:
            self._access_counts[objtype] = 0
        self._access_counts[objtype] += 1
        
        return self._access_counts[objtype]
    
    def get_count(self, cls):
        return self._access_counts.get(cls, 0)


class Base:
    access_count = CounterDescriptor()


class Derived1(Base):
    pass


class Derived2(Base):
    pass


# Usage
b = Base()
d1 = Derived1()
d2 = Derived2()

print(b.access_count)   # 1
print(b.access_count)   # 2
print(d1.access_count)  # 1 (separate counter for Derived1)
print(d1.access_count)  # 2
print(d2.access_count)  # 1 (separate counter for Derived2)
print(b.access_count)   # 3

print(f"Base count: {Base.access_count.get_count(Base)}")        # 3
print(f"Derived1 count: {Base.access_count.get_count(Derived1)}") # 2
print(f"Derived2 count: {Base.access_count.get_count(Derived2)}") # 1
```

---

# 10. Properties

## 10.1 Basic Property Usage

```python
class Temperature:
    """Temperature class demonstrating basic property usage."""
    
    def __init__(self, celsius: float):
        self._celsius = celsius
    
    @property
    def celsius(self) -> float:
        """Get temperature in Celsius."""
        return self._celsius
    
    @celsius.setter
    def celsius(self, value: float):
        """Set temperature in Celsius."""
        if value < -273.15:
            raise ValueError("Temperature below absolute zero!")
        self._celsius = value
    
    @property
    def fahrenheit(self) -> float:
        """Get temperature in Fahrenheit (computed)."""
        return self._celsius * 9/5 + 32
    
    @fahrenheit.setter
    def fahrenheit(self, value: float):
        """Set temperature via Fahrenheit."""
        self.celsius = (value - 32) * 5/9
    
    @property
    def kelvin(self) -> float:
        """Get temperature in Kelvin (computed, read-only)."""
        return self._celsius + 273.15
    
    # No setter for kelvin - it's read-only!
    
    def __str__(self):
        return f"{self.celsius:.1f}°C / {self.fahrenheit:.1f}°F / {self.kelvin:.2f}K"


# Usage
temp = Temperature(100)
print(temp)  # 100.0°C / 212.0°F / 373.15K

temp.celsius = 0
print(temp)  # 0.0°C / 32.0°F / 273.15K

temp.fahrenheit = 98.6
print(temp)  # 37.0°C / 98.6°F / 310.15K

print(temp.kelvin)  # 310.15

try:
    temp.kelvin = 300  # AttributeError - no setter!
except AttributeError as e:
    print(f"Error: {e}")

try:
    temp.celsius = -300  # ValueError!
except ValueError as e:
    print(f"Error: {e}")
```

## 10.2 Property with Validation

```python
class Email:
    """Email class with comprehensive validation."""
    
    def __init__(self, address: str):
        self.address = address
    
    @property
    def address(self) -> str:
        return self._address
    
    @address.setter
    def address(self, value: str):
        self._validate_email(value)
        self._address = value.lower().strip()
    
    def _validate_email(self, email: str):
        """Validate email format."""
        if not isinstance(email, str):
            raise TypeError("Email must be a string")
        
        email = email.strip()
        
        if not email:
            raise ValueError("Email cannot be empty")
        
        if ' ' in email:
            raise ValueError("Email cannot contain spaces")
        
        if '@' not in email:
            raise ValueError("Email must contain '@'")
        
        local, domain = email.rsplit('@', 1)
        
        if not local:
            raise ValueError("Local part cannot be empty")
        
        if not domain:
            raise ValueError("Domain cannot be empty")
        
        if '.' not in domain:
            raise ValueError("Domain must contain at least one dot")
    
    @property
    def local_part(self) -> str:
        return self._address.split('@')[0]
    
    @property
    def domain(self) -> str:
        return self._address.split('@')[1]
    
    @property
    def is_business(self) -> bool:
        business_domains = ['.com', '.biz', '.corp']
        return any(self.domain.endswith(d) for d in business_domains)
    
    def __str__(self):
        return self._address
    
    def __repr__(self):
        return f"Email('{self._address}')"


# Usage
email = Email("User@Example.COM ")
print(email)           # user@example.com
print(email.local_part)  # user
print(email.domain)      # example.com
print(email.is_business) # True

try:
    email.address = "invalid"
except ValueError as e:
    print(f"Error: {e}")
```

## 10.3 Computed Properties with Caching

```python
import functools

class CachedProperty:
    """Custom property decorator with caching."""
    
    def __init__(self, func):
        self.func = func
        self.name = func.__name__
        self.cache_name = f"_cached_{self.name}"
        functools.update_wrapper(self, func)
    
    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        
        cache = getattr(obj, self.cache_name, None)
        if cache is None:
            cache = self.func(obj)
            setattr(obj, self.cache_name, cache)
        
        return cache
    
    def __set__(self, obj, value):
        raise AttributeError(f"'{self.name}' is read-only")
    
    def invalidate(self, obj):
        """Invalidate the cache."""
        if hasattr(obj, self.cache_name):
            delattr(obj, self.cache_name)


class Polygon:
    """Polygon with cached computations."""
    
    def __init__(self, vertices: list[tuple[float, float]]):
        self.vertices = vertices
        self._invalidate_cache()
    
    def _invalidate_cache(self):
        """Invalidate all cached properties."""
        for attr_name in list(self.__dict__.keys()):
            if attr_name.startswith('_cached_'):
                delattr(self, attr_name)
    
    def add_vertex(self, x: float, y: float):
        self.vertices.append((x, y))
        self._invalidate_cache()
    
    @CachedProperty
    def perimeter(self) -> float:
        """Calculate perimeter."""
        print("  Computing perimeter...")
        n = len(self.vertices)
        if n < 2:
            return 0
        total = 0
        for i in range(n):
            x1, y1 = self.vertices[i]
            x2, y2 = self.vertices[(i + 1) % n]
            total += ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        return total
    
    @CachedProperty
    def area(self) -> float:
        """Calculate area using the shoelace formula."""
        print("  Computing area...")
        n = len(self.vertices)
        if n < 3:
            return 0
        area = 0
        for i in range(n):
            x1, y1 = self.vertices[i]
            x2, y2 = self.vertices[(i + 1) % n]
            area += x1 * y2 - x2 * y1
        return abs(area) / 2
    
    @CachedProperty
    def centroid(self) -> tuple[float, float]:
        """Calculate centroid."""
        print("  Computing centroid...")
        n = len(self.vertices)
        if n == 0:
            return (0, 0)
        cx = sum(x for x, y in self.vertices) / n
        cy = sum(y for x, y in self.vertices) / n
        return (cx, cy)


# Usage
triangle = Polygon([(0, 0), (4, 0), (2, 3)])

print("First access:")
print(f"Perimeter: {triangle.perimeter}")  # Computing perimeter... 12.0
print(f"Area: {triangle.area}")            # Computing area... 6.0
print(f"Centroid: {triangle.centroid}")    # Computing centroid... (2.0, 1.0)

print("\nSecond access (cached):")
print(f"Perimeter: {triangle.perimeter}")  # 12.0 (no computation)
print(f"Area: {triangle.area}")            # 6.0 (no computation)

print("\nAfter modification:")
triangle.add_vertex(1, 1)
print(f"Perimeter: {triangle.perimeter}")  # Computing perimeter... (recomputed)
```

## 10.4 Property with Deleter

```python
class Secret:
    """Secret value with property that supports deletion."""
    
    def __init__(self, value: str):
        self._value = None
        self._encrypted = None
        self.value = value
    
    @property
    def value(self) -> str:
        """Get the secret value."""
        if self._value is None:
            raise ValueError("Secret has been destroyed")
        return self._value
    
    @value.setter
    def value(self, new_value: str):
        """Set a new secret value."""
        self._value = new_value
        self._encrypted = self._encrypt(new_value)
    
    @value.deleter
    def value(self):
        """Destroy the secret (secure deletion)."""
        print("Securely destroying secret...")
        # Overwrite with random data before deletion
        import secrets
        self._value = secrets.token_hex(len(self._value) if self._value else 0)
        self._value = None
        self._encrypted = None
    
    @property
    def is_destroyed(self) -> bool:
        return self._value is None
    
    def _encrypt(self, value: str) -> str:
        """Simple 'encryption' for demo."""
        return ''.join(chr(ord(c) + 1) for c in value)
    
    def __str__(self):
        if self.is_destroyed:
            return "<DESTROYED>"
        return f"Secret(****)"


# Usage
secret = Secret("my-password-123")
print(secret)              # Secret(****)
print(secret.value)        # my-password-123
print(secret.is_destroyed) # False

del secret.value           # Securely destroying secret...
print(secret.is_destroyed) # True

try:
    print(secret.value)    # ValueError!
except ValueError as e:
    print(f"Error: {e}")
```

## 10.5 Class Property

```python
class ClassPropertyDescriptor:
    """Descriptor to create class-level properties."""
    
    def __init__(self, fget, fset=None):
        self.fget = fget
        self.fset = fset
    
    def __get__(self, obj, klass=None):
        if klass is None:
            klass = type(obj)
        return self.fget(klass)
    
    def __set__(self, obj, value):
        if self.fset is None:
            raise AttributeError("can't set attribute")
        self.fset(type(obj), value)
    
    def setter(self, fset):
        return ClassPropertyDescriptor(self.fget, fset)


def classproperty(func):
    """Decorator for class-level properties."""
    return ClassPropertyDescriptor(func)


class Configuration:
    """Configuration with class-level properties."""
    
    _instance_count = 0
    _debug_mode = False
    _log_level = "INFO"
    
    def __init__(self):
        Configuration._instance_count += 1
    
    @classproperty
    def instance_count(cls) -> int:
        return cls._instance_count
    
    @instance_count.setter
    def instance_count(cls, value):
        cls._instance_count = value
    
    @classproperty
    def debug_mode(cls) -> bool:
        return cls._debug_mode
    
    @debug_mode.setter
    def debug_mode(cls, value: bool):
        if not isinstance(value, bool):
            raise TypeError("Debug mode must be a boolean")
        cls._debug_mode = value
        print(f"Debug mode set to: {value}")
    
    @classproperty
    def log_level(cls) -> str:
        return cls._log_level
    
    @log_level.setter
    def log_level(cls, level: str):
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR"]
        if level not in valid_levels:
            raise ValueError(f"Invalid log level: {level}")
        cls._log_level = level


# Usage - access from class
print(Configuration.instance_count)  # 0
print(Configuration.debug_mode)      # False

c1 = Configuration()
c2 = Configuration()

print(Configuration.instance_count)  # 2

Configuration.debug_mode = True      # Debug mode set to: True
print(Configuration.debug_mode)      # True

# Also works from instance
print(c1.instance_count)  # 2
print(c1.debug_mode)      # True
```

---

# 11. Slots

## 11.1 Basic Slots Usage

```python
class SlottedPoint:
    """Point class using __slots__ to save memory."""
    
    __slots__ = ('x', 'y')
    
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
    
    def distance_from_origin(self) -> float:
        return (self.x ** 2 + self.y ** 2) ** 0.5


class RegularPoint:
    """Regular point class without __slots__."""
    
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
    
    def distance_from_origin(self) -> float:
        return (self.x ** 2 + self.y ** 2) ** 0.5


# Memory comparison
import sys

slotted = SlottedPoint(1, 2)
regular = RegularPoint(1, 2)

print(f"SlottedPoint instance size: {sys.getsizeof(slotted)} bytes")
print(f"RegularPoint instance size: {sys.getsizeof(regular)} bytes")
print(f"SlottedPoint __dict__: {hasattr(slotted, '__dict__')}")  # False
print(f"RegularPoint __dict__: {hasattr(regular, '__dict__')}")  # True

# Try to add new attribute
try:
    slotted.z = 3  # AttributeError!
except AttributeError as e:
    print(f"Error with slotted: {e}")

regular.z = 3  # Works fine
print(f"Regular point with z: {regular.x}, {regular.y}, {regular.z}")
```

## 11.2 Slots with Inheritance

```python
class Base2D:
    """Base 2D shape with slots."""
    __slots__ = ('x', 'y')
    
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y


class Point3D(Base2D):
    """3D point inheriting from slotted base."""
    __slots__ = ('z',)
    
    def __init__(self, x: float, y: float, z: float):
        super().__init__(x, y)
        self.z = z


class ColoredPoint(Point3D):
    """Colored 3D point."""
    __slots__ = ('color',)
    
    def __init__(self, x: float, y: float, z: float, color: str):
        super().__init__(x, y, z)
        self.color = color


# Usage
point = ColoredPoint(1, 2, 3, "red")
print(f"Point: ({point.x}, {point.y}, {point.z}) - {point.color}")

# Each class only has its declared slots
print(f"Base2D slots: {Base2D.__slots__}")
print(f"Point3D slots: {Point3D.__slots__}")
print(f"ColoredPoint slots: {ColoredPoint.__slots__}")

# Problem: mixing slotted and non-slotted
class SlottedBase:
    __slots__ = ('a',)


class NonSlottedDerived(SlottedBase):
    def __init__(self):
        self.a = 1
        self.b = 2  # This works but creates __dict__


nsd = NonSlottedDerived()
print(f"Has __dict__: {hasattr(nsd, '__dict__')}")  # True
print(f"Has __slots__: {hasattr(nsd, '__slots__')}")  # True
```

## 11.3 Advanced Slots Patterns

```python
class ReadOnlySlots:
    """Slots with read-only behavior using __setattr__."""
    
    __slots__ = ('_name', '_value')
    
    def __init__(self, name: str, value):
        # Use object.__setattr__ to bypass our custom __setattr__
        object.__setattr__(self, '_name', name)
        object.__setattr__(self, '_value', value)
    
    def __setattr__(self, name, value):
        raise AttributeError(f"'{type(self).__name__}' is immutable")
    
    def __delattr__(self, name):
        raise AttributeError(f"'{type(self).__name__}' is immutable")
    
    @property
    def name(self):
        return self._name
    
    @property
    def value(self):
        return self._value


ro = ReadOnlySlots("test", 42)
print(ro.name, ro.value)

try:
    ro.name = "new"  # AttributeError!
except AttributeError as e:
    print(f"Error: {e}")


class SlottedWithDefaults:
    """Slots with default values using class-level attributes."""
    
    __slots__ = ('x', 'y', 'z')
    x = 0
    y = 0
    z = 0
    
    def __init__(self, x=None, y=None, z=None):
        if x is not None:
            self.x = x
        if y is not None:
            self.y = y
        if z is not None:
            self.z = z


p = SlottedWithDefaults(1, 2)
print(f"x={p.x}, y={p.y}, z={p.z}")  # x=1, y=2, z=0


class SlottedWithWeakref:
    """Slots that still support weak references."""
    
    __slots__ = ('data', '__weakref__')
    
    def __init__(self, data):
        self.data = data


import weakref
sw = SlottedWithWeakref([1, 2, 3])
weak = weakref.ref(sw)
print(f"Weak reference works: {weak() is sw}")  # True
```

## 11.4 Slots for Data Containers

```python
from typing import Iterator

class Vector:
    """Memory-efficient vector using slots."""
    
    __slots__ = ('_components',)
    
    def __init__(self, *components: float):
        self._components = list(components)
    
    @property
    def dimensions(self) -> int:
        return len(self._components)
    
    def __getitem__(self, index: int) -> float:
        return self._components[index]
    
    def __setitem__(self, index: int, value: float):
        self._components[index] = value
    
    def __iter__(self) -> Iterator[float]:
        return iter(self._components)
    
    def __add__(self, other: 'Vector') -> 'Vector':
        if self.dimensions != other.dimensions:
            raise ValueError("Vectors must have same dimensions")
        return Vector(*(a + b for a, b in zip(self, other)))
    
    def __mul__(self, scalar: float) -> 'Vector':
        return Vector(*(c * scalar for c in self))
    
    def __rmul__(self, scalar: float) -> 'Vector':
        return self.__mul__(scalar)
    
    def dot(self, other: 'Vector') -> float:
        return sum(a * b for a, b in zip(self, other))
    
    def magnitude(self) -> float:
        return sum(c ** 2 for c in self) ** 0.5
    
    def normalized(self) -> 'Vector':
        mag = self.magnitude()
        if mag == 0:
            raise ValueError("Cannot normalize zero vector")
        return self * (1 / mag)
    
    def __repr__(self) -> str:
        return f"Vector({', '.join(str(c) for c in self._components)})"


# Create many vectors to show memory efficiency
vectors = [Vector(i, i+1, i+2) for i in range(100000)]

total_memory = sum(sys.getsizeof(v) for v in vectors)
print(f"Total memory for 100,000 3D vectors: {total_memory / 1024 / 1024:.2f} MB")

v1 = Vector(1, 2, 3)
v2 = Vector(4, 5, 6)

print(f"v1 + v2 = {v1 + v2}")
print(f"v1 * 2 = {v1 * 2}")
print(f"v1 · v2 = {v1.dot(v2)}")
print(f"|v1| = {v1.magnitude():.2f}")
print(f"v1 normalized = {v1.normalized()}")
```

---

# 12. Dataclasses

## 12.1 Basic Dataclass

```python
from dataclasses import dataclass, field, InitVar
from typing import ClassVar, List, Dict, Optional
import json


@dataclass
class Person:
    """Basic dataclass for a person."""
    
    name: str
    age: int
    email: str = ""
    active: bool = True
    
    def greet(self) -> str:
        return f"Hello, I'm {self.name}"


# Usage
person = Person("Alice", 30, "alice@example.com")
print(person)                          # Person(name='Alice', age=30, email='alice@example.com', active=True)
print(person.greet())                  # Hello, I'm Alice
print(person.name, person.age)         # Alice 30

# Dataclasses have automatic __eq__
p1 = Person("Bob", 25)
p2 = Person("Bob", 25)
print(p1 == p2)                        # True

# Dataclasses have automatic __repr__
print(repr(p1))                        # Person(name='Bob', age=25, email='', active=True)
```

## 12.2 Dataclass Configuration

```python
@dataclass(order=True, frozen=True, slots=True)
class Point:
    """Dataclass with ordering, immutability, and slots."""
    
    x: float
    y: float
    
    def distance_from_origin(self) -> float:
        return (self.x ** 2 + self.y ** 2) ** 0.5


# frozen=True makes it immutable
p1 = Point(1, 2)
print(p1)                              # Point(x=1.0, y=2.0)

try:
    p1.x = 5  # FrozenInstanceError!
except Exception as e:
    print(f"Error: {e}")

# order=True enables comparison operators
p2 = Point(3, 4)
p3 = Point(0, 0)
print(p3 < p1 < p2)                    # True (compares x first, then y)
print(sorted([p2, p3, p1]))            # [Point(x=0.0, y=0.0), Point(x=1.0, y=2.0), Point(x=3.0, y=4.0)]


@dataclass(unsafe_hash=True, eq=False)
class UniqueItem:
    """Dataclass with custom hash but no equality."""
    
    id: int
    name: str
    
    # Only hash based on id
    def __hash__(self):
        return hash(self.id)


item1 = UniqueItem(1, "First")
item2 = UniqueItem(1, "Second")
print(f"item1 == item2: {item1 == item2}")  # False (eq=False)
print(f"hash(item1) == hash(item2): {hash(item1) == hash(item2)}")  # True


@dataclass(kw_only=True)
class Config:
    """Dataclass that requires keyword-only arguments."""
    
    host: str
    port: int = 8080
    debug: bool = False


# Config("localhost", 8080)  # TypeError! Must use keywords
config = Config(host="localhost", port=80)
print(config)
```

## 12.3 Field Customization

```python
@dataclass
class Student:
    """Dataclass with custom field configurations."""
    
    # Regular fields
    name: str
    grade: int
    
    # Field with default factory (mutable default)
    scores: List[float] = field(default_factory=list)
    
    # Field not included in __init__
    id_counter: ClassVar[int] = 0
    id: int = field(init=False, default=0)
    
    # Field not included in repr
    password: str = field(default="", repr=False)
    
    # Field not included in comparison
    timestamp: float = field(default_factory=lambda: __import__('time').time(), compare=False)
    
    # Computed field (not in __init__)
    average: float = field(init=False, default=0.0)
    
    def __post_init__(self):
        """Called after __init__ for additional setup."""
        Student.id_counter += 1
        self.id = Student.id_counter
        self._update_average()
    
    def add_score(self, score: float):
        self.scores.append(score)
        self._update_average()
    
    def _update_average(self):
        if self.scores:
            self.average = sum(self.scores) / len(self.scores)


# Usage
s1 = Student("Alice", 10, password="secret123")
s1.add_score(95)
s1.add_score(87)
s1.add_score(92)

print(s1)
# Student(name='Alice', grade=10, scores=[95.0, 87.0, 92.0], id=1, average=91.333...)

print(f"ID: {s1.id}")
print(f"Password in repr: {'password' in repr(s1)}")  # False

s2 = Student("Bob", 10, password="bobpass")
s2.add_score(88)
s2.add_score(90)

# timestamp is not compared
s1_copy = Student("Alice", 10, password="secret123")
s1_copy.scores = [95.0, 87.0, 92.0]
print(f"s1 == s1_copy (different timestamp): {s1 == s1_copy}")  # True
```

## 12.4 Nested Dataclasses

```python
from dataclasses import dataclass, field
from typing import Optional, List
import json


@dataclass
class Address:
    """Address dataclass."""
    street: str
    city: str
    state: str
    zip_code: str
    country: str = "USA"
    
    def full_address(self) -> str:
        return f"{self.street}, {self.city}, {self.state} {self.zip_code}"


@dataclass
class Phone:
    """Phone number dataclass."""
    number: str
    phone_type: str = "mobile"  # mobile, home, work
    
    def formatted(self) -> str:
        # Simple US format
        if len(self.number) == 10:
            return f"({self.number[:3]}) {self.number[3:6]}-{self.number[6:]}"
        return self.number


@dataclass
class Contact:
    """Contact with nested dataclasses."""
    name: str
    email: str
    address: Optional[Address] = None
    phones: List[Phone] = field(default_factory=list)
    
    def add_phone(self, number: str, phone_type: str = "mobile"):
        self.phones.append(Phone(number, phone_type))
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        result = {
            'name': self.name,
            'email': self.email,
        }
        if self.address:
            result['address'] = {
                'street': self.address.street,
                'city': self.address.city,
                'state': self.address.state,
                'zip_code': self.address.zip_code,
                'country': self.address.country,
            }
        result['phones'] = [
            {'number': p.number, 'type': p.phone_type}
            for p in self.phones
        ]
        return result
    
    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Contact':
        """Create from dictionary."""
        address = None
        if 'address' in data:
            addr_data = data['address']
            address = Address(
                street=addr_data['street'],
                city=addr_data['city'],
                state=addr_data['state'],
                zip_code=addr_data['zip_code'],
                country=addr_data.get('country', 'USA')
            )
        
        phones = [
            Phone(p['number'], p.get('type', 'mobile'))
            for p in data.get('phones', [])
        ]
        
        return cls(
            name=data['name'],
            email=data['email'],
            address=address,
            phones=phones
        )


# Usage
contact = Contact(
    name="John Doe",
    email="john@example.com",
    address=Address(
        street="123 Main St",
        city="Springfield",
        state="IL",
        zip_code="62701"
    )
)
contact.add_phone("5551234567", "home")
contact.add_phone("5559876543", "mobile")

print(contact)
print(f"Address: {contact.address.full_address()}")
print(f"Phone: {contact.phones[0].formatted()}")

# JSON serialization
print(contact.to_json())

# Deserialization
json_str = contact.to_json()
restored = Contact.from_dict(json.loads(json_str))
print(f"Restored: {restored.name}")
```

## 12.5 Dataclass Inheritance

```python
from dataclasses import dataclass, field


@dataclass
class Animal:
    """Base animal dataclass."""
    name: str
    age: int
    species: str
    
    def speak(self) -> str:
        return "..."


@dataclass
class Dog(Animal):
    """Dog inherits from Animal."""
    breed: str = "Mixed"
    tricks: list = field(default_factory=list)
    
    def speak(self) -> str:
        return "Woof!"
    
    def learn_trick(self, trick: str):
        self.tricks.append(trick)


@dataclass
class Cat(Animal):
    """Cat inherits from Animal."""
    indoor: bool = True
    
    def speak(self) -> str:
        return "Meow!"


@dataclass
class ServiceDog(Dog):
    """ServiceDog inherits from Dog."""
    handler: str = ""
    certification_id: str = ""
    
    def assist(self):
        return f"{self.name} is assisting {self.handler}"


# Usage
dog = Dog("Buddy", 5, "Dog", "Golden Retriever")
dog.learn_trick("sit")
dog.learn_trick("shake")

print(dog)
# Dog(name='Buddy', age=5, species='Dog', breed='Golden Retriever', tricks=['sit', 'shake'])

print(dog.speak())  # Woof!

service_dog = ServiceDog(
    name="Rex",
    age=3,
    species="Dog",
    breed="German Shepherd",
    handler="John",
    certification_id="SD-001"
)

print(service_dog)
# ServiceDog(name='Rex', age=3, species='Dog', breed='German Shepherd', tricks=[], handler='John', certification_id='SD-001')

print(service_dog.assist())  # Rex is assisting John
print(service_dog.speak())   # Woof!
```

## 12.6 InitVar and Post-Init Processing

```python
from dataclasses import dataclass, InitVar
import hashlib


@dataclass
class User:
    """User with password hashing in __post_init__."""
    
    username: str
    password: str = field(repr=False)
    email: str = ""
    
    # InitVar - passed to __post_init__ but not stored
    hash_password: InitVar[bool] = True
    
    # Computed field
    password_hash: str = field(init=False, default="")
    created_at: str = field(init=False, default="")
    
    def __post_init__(self, hash_password: bool):
        from datetime import datetime
        
        if hash_password:
            self.password_hash = self._hash(self.password)
        else:
            self.password_hash = self.password
        
        self.created_at = datetime.now().isoformat()
    
    @staticmethod
    def _hash(password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_password(self, password: str) -> bool:
        return self._hash(password) == self.password_hash


@dataclass
class Rectangle:
    """Rectangle with computed area and perimeter."""
    
    width: float
    height: float
    
    # InitVar for validation
    validate: InitVar[bool] = True
    
    # Computed fields
    area: float = field(init=False)
    perimeter: float = field(init=False)
    
    def __post_init__(self, validate: bool):
        if validate:
            if self.width <= 0 or self.height <= 0:
                raise ValueError("Dimensions must be positive")
        
        self.area = self.width * self.height
        self.perimeter = 2 * (self.width + self.height)


# Usage
user = User("alice", "secret123")
print(f"Username: {user.username}")
print(f"Password in repr: {'secret' in repr(user)}")  # False
print(f"Hash: {user.password_hash[:20]}...")
print(f"Verify correct: {user.verify_password('secret123')}")  # True
print(f"Verify wrong: {user.verify_password('wrong')}")        # False

rect = Rectangle(5, 3)
print(f"Rectangle: {rect}")
print(f"Area: {rect.area}")
print(f"Perimeter: {rect.perimeter}")

# Without validation
rect2 = Rectangle(-5, 3, validate=False)
print(f"Invalid rectangle area: {rect2.area}")  # -15
```

---

# 13. NamedTuple

## 13.1 Basic NamedTuple

```python
from typing import NamedTuple, Optional
from collections import namedtuple


# Method 1: Using typing.NamedTuple (modern, type-hinted)
class Point(NamedTuple):
    """A point in 2D space."""
    x: float
    y: float
    
    def distance_from_origin(self) -> float:
        return (self.x ** 2 + self.y ** 2) ** 0.5
    
    def translated(self, dx: float, dy: float) -> 'Point':
        """Return a new translated point."""
        return Point(self.x + dx, self.y + dy)


# Method 2: Using collections.namedtuple (legacy, simpler)
LegacyPoint = namedtuple('LegacyPoint', ['x', 'y'])


# Usage
p1 = Point(3, 4)
p2 = Point(1, 2)

print(p1)                          # Point(x=3, y=4)
print(p1.x, p1.y)                  # 3 4
print(p1[0], p1[1])                # 3 4 (tuple indexing)
print(p1.distance_from_origin())   # 5.0

# NamedTuples are immutable
try:
    p1.x = 5  # AttributeError!
except AttributeError as e:
    print(f"Error: {e}")

# But can create new instances
p3 = p1.translated(1, 1)
print(p3)  # Point(x=4, y=5)

# Unpacking
x, y = p1
print(f"Unpacked: x={x}, y={y}")

# Comparison (element-wise)
print(p1 > p2)  # True (3 > 1)
```

## 13.2 NamedTuple with Defaults and Optional Fields

```python
from typing import NamedTuple, Optional, List


class UserInfo(NamedTuple):
    """User information with defaults."""
    username: str
    email: str
    age: int = 0
    is_active: bool = True
    phone: Optional[str] = None
    tags: List[str] = []


# Usage
user1 = UserInfo("alice", "alice@example.com")
user2 = UserInfo("bob", "bob@example.com", 30, False, "555-1234", ["admin"])
user3 = UserInfo(username="charlie", email="charlie@example.com", age=25)

print(user1)  # UserInfo(username='alice', email='alice@example.com', age=0, is_active=True, phone=None, tags=[])
print(user2)  # UserInfo(username='bob', email='bob@example.com', age=30, is_active=False, phone='555-1234', tags=['admin'])

# Note: Be careful with mutable defaults!
user1.tags.append("user")
user2.tags.append("moderator")

print(user1.tags)  # ['user', 'moderator'] - SHARED!
print(user2.tags)  # ['user', 'moderator'] - SHARED!

# Fix: Use a factory or create new instances
def create_user(username: str, email: str, **kwargs) -> UserInfo:
    """Factory function to avoid shared mutable defaults."""
    defaults = {
        'age': 0,
        'is_active': True,
        'phone': None,
        'tags': []
    }
    defaults.update(kwargs)
    return UserInfo(username, email, **defaults)

u1 = create_user("dave", "dave@example.com")
u2 = create_user("eve", "eve@example.com")

u1.tags.append("user")
u2.tags.append("admin")

print(u1.tags)  # ['user']
print(u2.tags)  # ['admin']
```

## 13.3 NamedTuple Inheritance

```python
from typing import NamedTuple


class BaseRecord(NamedTuple):
    """Base record with common fields."""
    id: int
    created_at: str
    updated_at: str


class UserRecord(BaseRecord):
    """User record inheriting from BaseRecord."""
    username: str
    email: str
    is_active: bool = True


class ProductRecord(BaseRecord):
    """Product record inheriting from BaseRecord."""
    name: str
    price: float
    quantity: int = 0


# Usage
from datetime import datetime

now = datetime.now().isoformat()

user = UserRecord(1, now, now, "alice", "alice@example.com")
product = ProductRecord(101, now, now, "Widget", 9.99, 100)

print(user)
# UserRecord(id=1, created_at='...', updated_at='...', username='alice', email='alice@example.com', is_active=True)

print(product)
# ProductRecord(id=101, created_at='...', updated_at='...', name='Widget', price=9.99, quantity=100)

# Access by index or name
print(user.username)    # alice
print(user[3])          # alice (same as username)

# _fields attribute
print(UserRecord._fields)
# ('id', 'created_at', 'updated_at', 'username', 'email', 'is_active')

# _make class method
user_data = (2, now, now, "bob", "bob@example.com", False)
user2 = UserRecord._make(user_data)
print(user2.username)   # bob

# _asdict method
user_dict = user._asdict()
print(user_dict)
# {'id': 1, 'created_at': '...', 'updated_at': '...', 'username': 'alice', 'email': 'alice@example.com', 'is_active': True}
```

## 13.4 NamedTuple with Custom Methods

```python
from typing import NamedTuple, List, Iterator
from datetime import datetime, timedelta


class TimeRange(NamedTuple):
    """Time range with utility methods."""
    start: datetime
    end: datetime
    
    def __post_init__(self):
        if self.start > self.end:
            raise ValueError("Start must be before end")
    
    @property
    def duration(self) -> timedelta:
        return self.end - self.start
    
    @property
    def duration_seconds(self) -> float:
        return self.duration.total_seconds()
    
    def contains(self, dt: datetime) -> bool:
        return self.start <= dt <= self.end
    
    def overlaps(self, other: 'TimeRange') -> bool:
        return self.start < other.end and other.start < self.end
    
    def intersection(self, other: 'TimeRange') -> Optional['TimeRange']:
        if not self.overlaps(other):
            return None
        new_start = max(self.start, other.start)
        new_end = min(self.end, other.end)
        return TimeRange(new_start, new_end)
    
    def union(self, other: 'TimeRange') -> Optional['TimeRange']:
        if not self.overlaps(other):
            return None
        new_start = min(self.start, other.start)
        new_end = max(self.end, other.end)
        return TimeRange(new_start, new_end)
    
    def split(self, dt: datetime) -> tuple[Optional['TimeRange'], Optional['TimeRange']]:
        if not self.contains(dt):
            if dt < self.start:
                return (None, self)
            return (self, None)
        return (
            TimeRange(self.start, dt),
            TimeRange(dt, self.end)
        )


# Usage
now = datetime.now()
range1 = TimeRange(now, now + timedelta(hours=2))
range2 = TimeRange(now + timedelta(hours=1), now + timedelta(hours=3))
range3 = TimeRange(now + timedelta(hours=4), now + timedelta(hours=5))

print(f"Duration: {range1.duration}")              # 2:00:00
print(f"Duration seconds: {range1.duration_seconds}")  # 7200.0
print(f"Contains now: {range1.contains(now)}")      # True
print(f"Overlaps range2: {range1.overlaps(range2)}")  # True
print(f"Overlaps range3: {range1.overlaps(range3)}")  # False

intersection = range1.intersection(range2)
print(f"Intersection: {intersection}")  # 1 hour overlap

union = range1.union(range2)
print(f"Union: {union}")  # 3 hour span
```

## 13.5 Converting Between NamedTuple and Dataclass

```python
from dataclasses import dataclass, asdict
from typing import NamedTuple
import json


class PointNT(NamedTuple):
    """Point as NamedTuple."""
    x: float
    y: float


@dataclass
class PointDC:
    """Point as Dataclass."""
    x: float
    y: float


# NamedTuple to Dataclass
def namedtuple_to_dataclass(nt_instance, dataclass_type):
    """Convert a NamedTuple to a Dataclass."""
    return dataclass_type(**nt_instance._asdict())


# Dataclass to NamedTuple
def dataclass_to_namedtuple(dc_instance, namedtuple_type):
    """Convert a Dataclass to a NamedTuple."""
    return namedtuple_type(**asdict(dc_instance))


# Usage
nt_point = PointNT(3, 4)
dc_point = namedtuple_to_dataclass(nt_point, PointDC)
print(f"NT to DC: {dc_point}")  # PointDC(x=3, y=4)

dc_point2 = PointDC(5, 6)
nt_point2 = dataclass_to_namedtuple(dc_point2, PointNT)
print(f"DC to NT: {nt_point2}")  # PointNT(x=5, y=6)

# Both can be serialized to JSON
print(json.dumps(nt_point._asdict()))  # {"x": 3, "y": 4}
print(json.dumps(asdict(dc_point)))    # {"x": 3, "y": 4}
```

---

# 14. Frozen Objects

## 14.1 Frozen Dataclass

```python
from dataclasses import dataclass, field


@dataclass(frozen=True)
class FrozenPoint:
    """Immutable point using frozen dataclass."""
    x: float
    y: float
    
    def translated(self, dx: float, dy: float) -> 'FrozenPoint':
        """Return a new translated point."""
        return FrozenPoint(self.x + dx, self.y + dy)
    
    def scaled(self, factor: float) -> 'FrozenPoint':
        """Return a new scaled point."""
        return FrozenPoint(self.x * factor, self.y * factor)


# Usage
p1 = FrozenPoint(3, 4)
print(p1)  # FrozenPoint(x=3, y=4)

try:
    p1.x = 5  # FrozenInstanceError!
except Exception as e:
    print(f"Error: {e}")

# Create new instances instead
p2 = p1.translated(1, 1)
p3 = p1.scaled(2)

print(p2)  # FrozenPoint(x=4, y=5)
print(p3)  # FrozenPoint(x=6, y=8)

# Can be used in sets (because frozen implies hashable)
points = {p1, p2, p3, FrozenPoint(3, 4)}  # p1 appears twice
print(f"Unique points: {len(points)}")  # 3
```

## 14.2 Frozen Dataclass with Mutable Defaults

```python
from dataclasses import dataclass, field


@dataclass(frozen=True)
class FrozenConfig:
    """Frozen config with mutable default handled correctly."""
    name: str
    tags: tuple = ()  # Use tuple, not list!
    metadata: dict = field(default_factory=dict)  # Use factory for dict
    
    def with_tag(self, tag: str) -> 'FrozenConfig':
        """Return new config with added tag."""
        return FrozenConfig(
            name=self.name,
            tags=self.tags + (tag,),  # Create new tuple
            metadata=dict(self.metadata)  # Shallow copy
        )
    
    def with_metadata(self, key: str, value) -> 'FrozenConfig':
        """Return new config with added metadata."""
        new_metadata = dict(self.metadata)
        new_metadata[key] = value
        return FrozenConfig(
            name=self.name,
            tags=self.tags,
            metadata=new_metadata
        )


# Usage
config1 = FrozenConfig("app")
config2 = config1.with_tag("web").with_tag("production")
config3 = config2.with_metadata("version", "1.0").with_metadata("env", "prod")

print(config1)  # FrozenConfig(name='app', tags=(), metadata={})
print(config2)  # FrozenConfig(name='app', tags=('web', 'production'), metadata={})
print(config3)  # FrozenConfig(name='app', tags=('web', 'production'), metadata={'version': '1.0', 'env': 'prod'})

# Original configs unchanged
print(config1.tags)  # ()
print(config2.metadata)  # {}
```

## 14.3 Custom Immutable Class

```python
class ImmutableRectangle:
    """Custom immutable class without using dataclass."""
    
    __slots__ = ('_width', '_height')
    
    def __init__(self, width: float, height: float):
        if width <= 0 or height <= 0:
            raise ValueError("Dimensions must be positive")
        object.__setattr__(self, '_width', width)
        object.__setattr__(self, '_height', height)
    
    def __setattr__(self, name, value):
        raise AttributeError(f"'{type(self).__name__}' is immutable")
    
    def __delattr__(self, name):
        raise AttributeError(f"'{type(self).__name__}' is immutable")
    
    @property
    def width(self) -> float:
        return self._width
    
    @property
    def height(self) -> float:
        return self._height
    
    @property
    def area(self) -> float:
        return self._width * self._height
    
    @property
    def perimeter(self) -> float:
        return 2 * (self._width + self._height)
    
    def with_width(self, new_width: float) -> 'ImmutableRectangle':
        """Return new rectangle with different width."""
        return ImmutableRectangle(new_width, self._height)
    
    def with_height(self, new_height: float) -> 'ImmutableRectangle':
        """Return new rectangle with different height."""
        return ImmutableRectangle(self._width, new_height)
    
    def scaled(self, factor: float) -> 'ImmutableRectangle':
        """Return new scaled rectangle."""
        return ImmutableRectangle(self._width * factor, self._height * factor)
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, ImmutableRectangle):
            return NotImplemented
        return self._width == other._width and self._height == other._height
    
    def __hash__(self) -> int:
        return hash((self._width, self._height))
    
    def __repr__(self) -> str:
        return f"ImmutableRectangle(width={self._width}, height={self._height})"


# Usage
rect1 = ImmutableRectangle(5, 3)
print(rect1)  # ImmutableRectangle(width=5, height=3)
print(f"Area: {rect1.area}")  # 15
print(f"Perimeter: {rect.perimeter}")  # 16

try:
    rect1.width = 10  # AttributeError!
except AttributeError as e:
    print(f"Error: {e}")

rect2 = rect1.scaled(2)
print(rect2)  # ImmutableRectangle(width=10, height=6)

# Can be used in sets
rectangles = {rect1, rect2, ImmutableRectangle(5, 3)}
print(f"Unique: {len(rectangles)}")  # 2
```

## 14.4 Builder Pattern for Frozen Objects

```python
from dataclasses import dataclass, field
from typing import Optional, List


@dataclass(frozen=True)
class HttpRequest:
    """Immutable HTTP request."""
    method: str
    url: str
    headers: tuple = ()
    body: Optional[str] = None
    params: tuple = ()
    timeout: float = 30.0
    
    class Builder:
        """Builder for creating HttpRequest instances."""
        
        def __init__(self, method: str, url: str):
            self._method = method
            self._url = url
            self._headers: dict = {}
            self._body: Optional[str] = None
            self._params: dict = {}
            self._timeout: float = 30.0
        
        def header(self, key: str, value: str) -> 'HttpRequest.Builder':
            self._headers[key] = value
            return self
        
        def headers(self, headers: dict) -> 'HttpRequest.Builder':
            self._headers.update(headers)
            return self
        
        def body(self, body: str) -> 'HttpRequest.Builder':
            self._body = body
            return self
        
        def param(self, key: str, value: str) -> 'HttpRequest.Builder':
            self._params[key] = value
            return self
        
        def params(self, params: dict) -> 'HttpRequest.Builder':
            self._params.update(params)
            return self
        
        def timeout(self, seconds: float) -> 'HttpRequest.Builder':
            self._timeout = seconds
            return self
        
        def build(self) -> 'HttpRequest':
            return HttpRequest(
                method=self._method,
                url=self._url,
                headers=tuple(self._headers.items()),
                body=self._body,
                params=tuple(self._params.items()),
                timeout=self._timeout
            )
    
    @classmethod
    def get(cls, url: str) -> Builder:
        return cls.Builder("GET", url)
    
    @classmethod
    def post(cls, url: str) -> Builder:
        return cls.Builder("POST", url)
    
    @classmethod
    def put(cls, url: str) -> Builder:
        return cls.Builder("PUT", url)
    
    @classmethod
    def delete(cls, url: str) -> Builder:
        return cls.Builder("DELETE", url)


# Usage
request = (HttpRequest
    .post("https://api.example.com/users")
    .header("Content-Type", "application/json")
    .header("Authorization", "Bearer token123")
    .body('{"name": "Alice", "email": "alice@example.com"}')
    .param("verbose", "true")
    .timeout(60.0)
    .build())

print(request)
# HttpRequest(method='POST', url='https://api.example.com/users', headers=(('Content-Type', 'application/json'), ('Authorization', 'Bearer token123')), body='{"name": "Alice", "email": "alice@example.com"}', params=(('verbose', 'true'),), timeout=60.0)

# Request is immutable
try:
    request.method = "GET"  # FrozenInstanceError!
except Exception as e:
    print(f"Error: {e}")

# Create variant
variant = (HttpRequest
    .get(request.url)
    .headers(dict(request.headers))
    .params(dict(request.params))
    .timeout(120.0)
    .build())

print(variant.method)  # GET
print(variant.timeout)  # 120.0
```

---

# 15. Enums

## 15.1 Basic Enum Usage

```python
from enum import Enum, auto, Flag, IntFlag, unique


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
print(Color.RED)                # Color.RED
print(Color.RED.name)           # RED
print(Color.RED.value)          # 1
print(Color['GREEN'])           # Color.GREEN
print(Color(2))                 # Color.GREEN

print(Color.RED.rgb())          # (255, 0, 0)
print(Color.BLUE.hex())         # #0000ff

# Enums are singletons
print(Color.RED is Color.RED)   # True
print(Color.RED == Color.RED)   # True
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
```

## 15.2 String and Mixed Enums

```python
from enum import Enum


class HttpMethod(Enum):
    """Enum with string values."""
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"
    PATCH = "PATCH"
    
    def is_safe(self) -> bool:
        """Safe methods don't modify data."""
        return self in (HttpMethod.GET, HttpMethod.HEAD)
    
    def is_idempotent(self) -> bool:
        """Idempotent methods produce same result on repeated calls."""
        return self in (HttpMethod.GET, HttpMethod.PUT, HttpMethod.DELETE)


# Usage
method = HttpMethod.POST
print(method.value)          # POST
print(method.is_safe())      # False
print(method.is_idempotent())  # False


class Priority(Enum):
    """Enum with mixed value types."""
    LOW = ("low", 1, "⚠️")
    MEDIUM = ("medium", 2, "⚡")
    HIGH = ("high", 3, "🔥")
    CRITICAL = ("critical", 4, "💥")
    
    def __init__(self, name: str, level: int, icon: str):
        self._name = name
        self._level = level
        self._icon = icon
    
    @property
    def display_name(self) -> str:
        return self._name
    
    @property
    def level(self) -> int:
        return self._level
    
    @property
    def icon(self) -> str:
        return self._icon
    
    def __lt__(self, other):
        if not isinstance(other, Priority):
            return NotImplemented
        return self._level < other._level
    
    def __le__(self, other):
        if not isinstance(other, Priority):
            return NotImplemented
        return self._level <= other._level
    
    def __gt__(self, other):
        if not isinstance(other, Priority):
            return NotImplemented
        return self._level > other._level
    
    def __ge__(self, other):
        if not isinstance(other, Priority):
            return NotImplemented
        return self._level >= other._level


# Usage
p1 = Priority.LOW
p2 = Priority.CRITICAL

print(f"{p1.icon} {p1.display_name} (level {p1.level})")  # ⚠️ low (level 1)
print(f"{p2.icon} {p2.display_name} (level {p2.level})")  # 💥 critical (level 4)
print(f"LOW < CRITICAL: {p1 < p2}")  # True

# Sorting
priorities = [Priority.HIGH, Priority.LOW, Priority.MEDIUM, Priority.CRITICAL]
print(sorted(priorities))
# [<Priority.LOW: ('low', 1, '⚠️')>, <Priority.MEDIUM: ('medium', 2, '⚡')>, ...]
```

## 15.3 Flag and IntFlag Enums

```python
from enum import Flag, IntFlag, auto


class Permission(Flag):
    """Flag enum for permissions (can be combined)."""
    READ = auto()
    WRITE = auto()
    EXECUTE = auto()
    ADMIN = READ | WRITE | EXECUTE
    
    def description(self) -> str:
        parts = []
        if Permission.READ in self:
            parts.append("read")
        if Permission.WRITE in self:
            parts.append("write")
        if Permission.EXECUTE in self:
            parts.append("execute")
        return ", ".join(parts) if parts else "none"


class FileMode(IntFlag):
    """IntFlag for file modes (supports bitwise operations)."""
    READ = 4
    WRITE = 2
    EXECUTE = 1
    
    @classmethod
    def from_octal(cls, mode: int) -> 'FileMode':
        """Create from octal representation."""
        return cls(mode)


# Usage with Permission
perm1 = Permission.READ
perm2 = Permission.READ | Permission.WRITE
perm3 = Permission.ADMIN

print(perm1)                    # Permission.READ
print(perm2)                    # Permission.READ|WRITE
print(perm2.description())      # read, write
print(perm3.description())      # read, write, execute

# Check permissions
print(Permission.READ in perm2)       # True
print(Permission.EXECUTE in perm2)    # False

# Combine and remove
perm4 = perm2 | Permission.EXECUTE
print(perm4)                    # Permission.READ|WRITE|EXECUTE

perm5 = perm4 & ~Permission.WRITE
print(perm5)                    # Permission.READ|EXECUTE

# Usage with FileMode
mode = FileMode.READ | FileMode.WRITE
print(mode)                     # FileMode.READ|WRITE (6)
print(int(mode))                # 6
print(bin(mode))                # 0b110

mode2 = FileMode.from_octal(0o755)  # rwxr-xr-x
print(mode2)                    # FileMode.READ|WRITE|EXECUTE
print(oct(int(mode2)))          # 0o7
```

## 15.4 Functional API for Enums

```python
from enum import Enum


# Create enum using functional API
HttpStatusCode = Enum(
    'HttpStatusCode',
    {
        'OK': 200,
        'CREATED': 201,
        'NO_CONTENT': 204,
        'BAD_REQUEST': 400,
        'UNAUTHORIZED': 401,
        'FORBIDDEN': 403,
        'NOT_FOUND': 404,
        'INTERNAL_ERROR': 500,
    }
)


# Add methods by subclassing
class EnhancedStatus(HttpStatusCode):
    
    @property
    def is_success(self) -> bool:
        return 200 <= self.value < 300
    
    @property
    def is_client_error(self) -> bool:
        return 400 <= self.value < 500
    
    @property
    def is_server_error(self) -> bool:
        return 500 <= self.value < 600
    
    @property
    def category(self) -> str:
        if self.is_success:
            return "Success"
        if self.is_client_error:
            return "Client Error"
        if self.is_server_error:
            return "Server Error"
        return "Other"


# Usage
status = EnhancedStatus.NOT_FOUND
print(f"{status.name}: {status.value}")  # NOT_FOUND: 404
print(f"Is client error: {status.is_client_error}")  # True
print(f"Category: {status.category}")  # Client Error

# Functional API with auto()
from enum import auto

Weekday = Enum('Weekday', [(name, auto()) for name in 
    ['MONDAY', 'TUESDAY', 'WEDNESDAY', 'THURSDAY', 'FRIDAY', 'SATURDAY', 'SUNDAY']
])

print(list(Weekday))
# [<Weekday.MONDAY: 1>, <Weekday.TUESDAY: 2>, ...]
```

## 15.5 Advanced Enum Patterns

```python
from enum import Enum
from typing import Any


class CacheStrategy(Enum):
    """Enum with associated behavior."""
    
    NO_CACHE = "none"
    CACHE_FIRST = "cache-first"
    NETWORK_FIRST = "network-first"
    STALE_WHILE_REVALIDATE = "stale-while-revalidate"
    
    def should_check_network(self, has_cache: bool, cache_age: int = 0, max_age: int = 3600) -> bool:
        """Determine if network should be checked."""
        if self == CacheStrategy.NO_CACHE:
            return True
        if self == CacheStrategy.CACHE_FIRST:
            return not has_cache
        if self == CacheStrategy.NETWORK_FIRST:
            return True
        if self == CacheStrategy.STALE_WHILE_REVALIDATE:
            return cache_age > max_age
        return True
    
    def should_return_cached(self, has_cache: bool, cache_age: int = 0, max_age: int = 3600) -> bool:
        """Determine if cached value should be returned immediately."""
        if self == CacheStrategy.NO_CACHE:
            return False
        if self == CacheStrategy.CACHE_FIRST:
            return has_cache
        if self == CacheStrategy.NETWORK_FIRST:
            return False
        if self == CacheStrategy.STALE_WHILE_REVALIDATE:
            return has_cache  # Return stale, update in background
        return False


# Usage
strategy = CacheStrategy.STALE_WHILE_REVALIDATE

print(f"Has cache, fresh: check_network={strategy.should_check_network(True, 100)}")
# False

print(f"Has cache, stale: check_network={strategy.should_check_network(True, 5000)}")
# True

print(f"Has cache, stale: return_cached={strategy.should_return_cached(True, 5000)}")
# True


class ResultType(Enum):
    """Enum that can wrap values."""
    
    SUCCESS = "success"
    ERROR = "error"
    PENDING = "pending"
    
    def wrap(self, value: Any = None, error: str = None) -> 'Result':
        """Create a Result with this type."""
        return Result(self, value, error)


class Result:
    """Result wrapper that uses ResultType enum."""
    
    def __init__(self, result_type: ResultType, value: Any = None