# Advanced Python: Functional Programming & Beyond

## 1. MAP - Advanced Usage

```python
from itertools import starmap
from operator import add, mul

# Basic map with lambda
numbers = [1, 2, 3, 4, 5]
squared = list(map(lambda x: x**2, numbers))
print(f"Squared: {squared}")

# Map with multiple iterables (parallel mapping)
list1 = [1, 2, 3, 4]
list2 = [10, 20, 30, 40]
list3 = [100, 200, 300, 400]

# Using map with multi-arg function
result = list(map(lambda x, y, z: x + y + z, list1, list2, list3))
print(f"Parallel map: {result}")

# Using operator module with map
sums = list(map(add, list1, list2))
products = list(map(mul, list1, list2))
print(f"Sums: {sums}, Products: {products}")

# starmap - unpacking tuples before applying function
pairs = [(1, 2), (3, 4), (5, 6)]
result = list(starmap(add, pairs))
print(f"Starmap: {result}")

# Map with method calls
words = ["hello", "WORLD", "PyThOn"]
upper_words = list(map(str.upper, words))
print(f"Upper: {upper_words}")

# Map with class instantiation
class DataPoint:
    def __init__(self, x, y):
        self.x = x
        self.y = y
    def __repr__(self):
        return f"DataPoint({self.x}, {self.y})"

coordinates = [(1, 5), (2, 10), (3, 15)]
data_points = list(starmap(DataPoint, coordinates))
print(f"Data points: {data_points}")

# Chaining maps (function composition)
def compose(*functions):
    """Compose multiple functions: compose(f, g, h)(x) = f(g(h(x)))"""
    def composed(x):
        result = x
        for func in reversed(functions):
            result = func(result)
        return result
    return composed

numbers = [1, 2, 3, 4, 5]
transform = compose(lambda x: x * 10, lambda x: x + 1, lambda x: x ** 2)
result = list(map(transform, numbers))
print(f"Chained transforms: {result}")
```

---

## 2. FILTER - Advanced Filtering

```python
from functools import partial

# Basic filter
numbers = range(1, 21)
evens = list(filter(lambda x: x % 2 == 0, numbers))
print(f"Evens: {evens}")

# Multiple conditions with filter
def is_prime(n):
    if n < 2:
        return False
    return all(n % i != 0 for i in range(2, int(n**0.5) + 1))

primes_under_50 = list(filter(is_prime, range(50)))
print(f"Primes under 50: {primes_under_50}")

# Filter with partial application
def filter_by_threshold(data, threshold, comparison='gt'):
    comparisons = {
        'gt': lambda x, t: x > t,
        'lt': lambda x, t: x < t,
        'eq': lambda x, t: x == t,
        'gte': lambda x, t: x >= t,
    }
    return list(filter(partial(comparisons[comparison], t=threshold), data))

data = [10, 25, 5, 30, 15, 40, 8]
print(f"Greater than 20: {filter_by_threshold(data, 20, 'gt')}")
print(f"Less than 15: {filter_by_threshold(data, 15, 'lt')}")

# Removing falsy values
mixed = [0, 1, "", "hello", None, [], [1, 2], False, True]
truthy = list(filter(None, mixed))
print(f"Truthy values: {truthy}")

# Complex object filtering
class Employee:
    def __init__(self, name, dept, salary, experience):
        self.name = name
        self.dept = dept
        self.salary = salary
        self.experience = experience
    def __repr__(self):
        return f"{self.name} ({self.dept}, ${self.salary}k, {self.experience}yr)"

employees = [
    Employee("Alice", "Engineering", 120, 5),
    Employee("Bob", "Engineering", 95, 2),
    Employee("Charlie", "Marketing", 85, 3),
    Employee("Diana", "Engineering", 150, 8),
    Employee("Eve", "Marketing", 70, 1),
]

# Complex filter: Engineering + salary > 100k + experience > 3
senior_engineers = list(filter(
    lambda e: e.dept == "Engineering" and e.salary > 100 and e.experience > 3,
    employees
))
print(f"Senior engineers: {senior_engineers}")

# Filter to remove duplicates while preserving order
def unique_filter(iterable, key=None):
    seen = set()
    if key is None:
        key = lambda x: x
    return filter(lambda x: key(x) not in seen and not seen.add(key(x)), iterable)

data = [{'id': 1, 'name': 'A'}, {'id': 2, 'name': 'B'}, 
        {'id': 1, 'name': 'A-dup'}, {'id': 3, 'name': 'C'}]
unique_data = list(unique_filter(data, key=lambda x: x['id']))
print(f"Unique by id: {unique_data}")
```

---

## 3. REDUCE - Complex Accumulations

```python
from functools import reduce
from operator import add, mul, and_, or_

# Basic reduction
numbers = [1, 2, 3, 4, 5]
total = reduce(add, numbers)
print(f"Sum: {total}")

product = reduce(mul, numbers, 1)  # 1 is initial value
print(f"Product: {product}")

# Finding max/min with reduce
def max_with_index(acc, val):
    idx, val_pair = acc
    current_idx, current_val = val_pair
    if current_val > acc[1][1]:
        return acc[0], val_pair
    return acc

numbers = [5, 2, 8, 1, 9, 3]
indexed = list(enumerate(numbers))
max_result = reduce(lambda a, b: a if a[1] > b[1] else b, indexed)
print(f"Max value at index: {max_result}")

# Flattening nested lists
nested = [[1, 2], [3, 4], [5, 6], [7, 8]]
flat = reduce(lambda acc, x: acc + x, nested, [])
print(f"Flattened: {flat}")

# Grouping with reduce
def group_by(iterable, key_func):
    return reduce(
        lambda acc, item: {**acc, key_func(item): acc.get(key_func(item), []) + [item]},
        iterable,
        {}
    )

people = [
    {"name": "Alice", "city": "NYC"},
    {"name": "Bob", "city": "LA"},
    {"name": "Charlie", "city": "NYC"},
    {"name": "Diana", "city": "LA"},
    {"name": "Eve", "city": "Chicago"},
]
grouped = group_by(people, lambda x: x['city'])
print(f"Grouped by city: {grouped}")

# Pipeline reduction
def pipeline(data, *functions):
    """Apply functions sequentially to data"""
    return reduce(lambda acc, func: func(acc), functions, data)

numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
result = pipeline(
    numbers,
    lambda x: filter(lambda n: n % 2 == 0, x),      # filter evens
    lambda x: map(lambda n: n ** 2, x),              # square
    lambda x: sorted(x, reverse=True),               # sort desc
    list                                              # convert to list
)
print(f"Pipeline result: {result}")

# Building a dictionary from pairs
pairs = [("a", 1), ("b", 2), ("c", 3), ("a", 4)]  # Note: duplicate key 'a'
dict_result = reduce(lambda d, p: {**d, p[0]: p[1]}, pairs, {})
print(f"Dict from pairs (last wins): {dict_result}")

# Custom accumulator class
class Statistics:
    def __init__(self):
        self.count = 0
        self.sum = 0
        self.min = float('inf')
        self.max = float('-inf')
    
    def update(self, value):
        self.count += 1
        self.sum += value
        self.min = min(self.min, value)
        self.max = max(self.max, value)
        return self
    
    def __repr__(self):
        return f"Stats(n={self.count}, sum={self.sum}, min={self.min}, max={self.max}, avg={self.sum/self.count:.2f})"

stats = reduce(lambda acc, x: acc.update(x), [10, 20, 15, 25, 5], Statistics())
print(f"Statistics: {stats}")
```

---

## 4. ZIP - Advanced Pairing

```python
from itertools import zip_longest

# Basic zip
names = ["Alice", "Bob", "Charlie"]
ages = [25, 30, 35]
zipped = list(zip(names, ages))
print(f"Zipped: {zipped}")

# Create dictionary from zipped pairs
person_dict = dict(zip(names, ages))
print(f"Dict from zip: {person_dict}")

# zip_longest with fillvalue
short = [1, 2, 3]
long = [10, 20, 30, 40, 50]
filled = list(zip_longest(short, long, fillvalue=0))
print(f"Zip longest with fill: {filled}")

# Unzipping (transpose)
matrix = [(1, 2, 3), (4, 5, 6), (7, 8, 9)]
transposed = list(zip(*matrix))
print(f"Transposed: {transposed}")

# Sliding window with zip
def sliding_window(iterable, size):
    """Create overlapping windows of given size"""
    iterators = [iter(iterable)] * size
    return zip(*iterators)

data = [1, 2, 3, 4, 5, 6, 7]
windows = list(sliding_window(data, 3))
print(f"Sliding windows: {windows}")

# Chunking with zip
def chunks(iterable, size):
    """Split into non-overlapping chunks"""
    it = iter(iterable)
    return iter(lambda: tuple(itertools.islice(it, size)), ())

import itertools
data = list(range(10))
chunked = list(chunks(data, 3))
print(f"Chunks: {chunked}")

# Multi-list processing
headers = ["name", "age", "city"]
rows = [
    ["Alice", 25, "NYC"],
    ["Bob", 30, "LA"],
]

# Convert rows to dicts using zip
records = [dict(zip(headers, row)) for row in rows]
print(f"Records: {records}")

# Enumerate with zip (parallel iteration with index)
list1 = ['a', 'b', 'c']
list2 = [1, 2, 3]
for i, (letter, num) in enumerate(zip(list1, list2)):
    print(f"Index {i}: {letter} -> {num}")

# Polymorphic zip - different length handling strategies
def safe_zip(*iterables, strategy='shortest', fillvalue=None):
    if strategy == 'shortest':
        return zip(*iterables)
    elif strategy == 'longest':
        return zip_longest(*iterables, fillvalue=fillvalue)
    elif strategy == 'strict':
        # Raise error if lengths differ
        lengths = [len(list(it)) for it in (list(i) for i in iterables)]
        if len(set(lengths)) > 1:
            raise ValueError(f"Iterables have different lengths: {lengths}")
        return zip(*iterables)

print(f"Safe zip (shortest): {list(safe_zip([1,2], [1,2,3]))}")
print(f"Safe zip (longest): {list(safe_zip([1,2], [1,2,3], strategy='longest', fillvalue=0))}")
```

---

## 5. ITERTOOLS - Power Tools

```python
from itertools import (
    count, cycle, repeat, accumulate, chain, 
    combinations, combinations_with_replacement,
    permutations, product, groupby, islice,
    tee, compress, dropwhile, takewhile,
    filterfalse, starmap
)

# === INFINITE ITERATORS ===

# count - infinite counter
for i in islice(count(10, 2), 5):  # Start at 10, step 2, take 5
    print(f"Count: {i}", end=" ")
print()

# cycle - repeat sequence infinitely
colors = ['red', 'green', 'blue']
for i, color in zip(range(6), cycle(colors)):
    print(f"Cycle {i}: {color}", end=" ")
print()

# repeat - repeat single value
repeated = list(repeat("hello", 3))
print(f"Repeated: {repeated}")

# === TERMINATING ITERATORS ===

# accumulate - running totals with custom function
data = [1, 2, 3, 4, 5]
running_sum = list(accumulate(data))
running_product = list(accumulate(data, mul))
running_max = list(accumulate(data, max))
print(f"Running sum: {running_sum}")
print(f"Running product: {running_product}")
print(f"Running max: {running_max}")

# chain - flatten multiple iterables
list1 = [1, 2, 3]
list2 = [4, 5, 6]
list3 = [7, 8, 9]
chained = list(chain(list1, list2, list3))
print(f"Chained: {chained}")

# chain.from_iterable - flatten nested
nested = [[1, 2], [3, 4], [5, 6]]
flat = list(chain.from_iterable(nested))
print(f"Flattened: {flat}")

# === COMBINATORICS ===

# permutations - all orderings
perms = list(permutations([1, 2, 3], 2))
print(f"Permutations (2 of 3): {perms}")

# combinations - order doesn't matter
combs = list(combinations([1, 2, 3, 4], 2))
print(f"Combinations (2 of 4): {combs}")

# combinations_with_replacement - can pick same element
combs_wr = list(combinations_with_replacement([1, 2, 3], 2))
print(f"Comb w/ replacement: {combs_wr}")

# product - cartesian product
colors = ['red', 'blue']
sizes = ['S', 'M', 'L']
cartesian = list(product(colors, sizes))
print(f"Cartesian product: {cartesian}")

# === GROUPING ===

# groupby - group consecutive identical elements (must sort first!)
data = [
    {"name": "Alice", "dept": "Eng"},
    {"name": "Bob", "dept": "Eng"},
    {"name": "Charlie", "dept": "Mkt"},
    {"name": "Diana", "dept": "Mkt"},
    {"name": "Eve", "dept": "Eng"},
]

# Sort by key first!
data_sorted = sorted(data, key=lambda x: x['dept'])
for dept, group in groupby(data_sorted, key=lambda x: x['dept']):
    print(f"{dept}: {[p['name'] for p in group]}")

# === SELECTION ITERATORS ===

# takewhile and dropwhile
data = [1, 2, 3, 5, 8, 13, 21, 34]
taken = list(takewhile(lambda x: x < 10, data))
dropped = list(dropwhile(lambda x: x < 10, data))
print(f"Take while <10: {taken}")
print(f"Drop while <10: {dropped}")

# compress - filter by selectors
data = ['a', 'b', 'c', 'd', 'e']
selectors = [True, False, True, True, False]
compressed = list(compress(data, selectors))
print(f"Compressed: {compressed}")

# filterfalse - opposite of filter
data = [1, 2, 3, 4, 5, 6]
odd_only = list(filterfalse(lambda x: x % 2 == 0, data))
print(f"Filterfalse (odd): {odd_only}")

# === TEE - split iterator ===
iterator = iter([1, 2, 3, 4, 5])
it1, it2, it3 = tee(iterator, 3)
print(f"Tee 1: {list(it1)}")
print(f"Tee 2: {list(it2)}")
print(f"Tee 3: {list(it3)}")

# === PRACTICAL: Generate all possible passwords ===
import string
chars = string.ascii_lowercase + string.digits
passwords_3 = [''.join(p) for p in product(chars, repeat=3)]
print(f"Sample passwords: {passwords_3[:5]}... (total: {len(passwords_3)})")
```

---

## 6. FUNCTOOLS - Higher-Order Function Tools

```python
from functools import (
    partial, partialmethod, reduce, wraps,
    lru_cache, cache, cached_property,
    singledispatch, total_ordering
)

# === PARTIAL - Pre-fill function arguments ===
def power(base, exponent):
    return base ** exponent

square = partial(power, exponent=2)
cube = partial(power, exponent=3)

print(f"Square 5: {square(5)}")
print(f"Cube 5: {cube(5)}")

# Partial with positional args
multiply = lambda x, y: x * y
double = partial(multiply, 2)
triple = partial(multiply, 3)
print(f"Double 7: {double(7)}")
print(f"Triple 7: {triple(7)}")

# Practical: Pre-configured functions
from urllib.request import urlopen

def fetch(url, timeout, headers):
    print(f"Fetching {url} with timeout={timeout}, headers={headers}")
    return f"Content from {url}"

# Create pre-configured fetcher
default_headers = {"User-Agent": "MyBot/1.0"}
safe_fetch = partial(fetch, timeout=30, headers=default_headers)
print(safe_fetch("https://example.com"))

# === WRAPS - Preserve function metadata ===
def log_function_call(func):
    @wraps(func)  # Without this, help() would show wrapper's docstring
    def wrapper(*args, **kwargs):
        print(f"Calling {func.__name__} with args={args}, kwargs={kwargs}")
        result = func(*args, **kwargs)
        print(f"{func.__name__} returned {result}")
        return result
    return wrapper

@log_function_call
def calculate_sum(a, b):
    """Calculate the sum of two numbers."""
    return a + b

print(calculate_sum(3, 5))
print(f"Function name preserved: {calculate_sum.__name__}")
print(f"Docstring preserved: {calculate_sum.__doc__}")

# === LRU_CACHE - Memoization ===
@lru_cache(maxsize=128)
def fibonacci(n):
    if n < 2:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)

print(f"Fibonacci(50): {fibonacci(50)}")
print(f"Cache info: {fibonacci.cache_info()}")

# Clear cache when needed
fibonacci.cache_clear()

# === CACHE (unlimited) ===
@cache
def expensive_computation(n):
    print(f"Computing for {n}...")
    return sum(i ** 2 for i in range(n))

print(expensive_computation(1000))  # Computes
print(expensive_computation(1000))  # Cached!

# === CACHED_PROPERTY ===
class DataProcessor:
    def __init__(self, data):
        self.data = data
    
    @cached_property
    def processed_data(self):
        print("Processing data (expensive)...")
        return [x * 2 for x in self.data]

processor = DataProcessor([1, 2, 3, 4, 5])
print(processor.processed_data)  # Computes
print(processor.processed_data)  # Cached!

# === SINGLEDISPATCH - Overloaded functions ===
@singledispatch
def process_data(data):
    raise NotImplementedError(f"Cannot process {type(data)}")

@process_data.register(int)
def _(data):
    return f"Integer: {data * 2}"

@process_data.register(str)
def _(data):
    return f"String: {data.upper()}"

@process_data.register(list)
def _(data):
    return f"List: {sum(data)}"

@process_data.register(tuple)
def _(data):
    return f"Tuple: {len(data)} items"

print(process_data(10))
print(process_data("hello"))
print(process_data([1, 2, 3]))
print(process_data((1, 2, 3, 4)))

# Union types with singledispatch
from typing import Union
@process_data.register(Union[list, tuple])
def _(data):
    return f"Sequence: {len(data)} items"

# === TOTAL_ORDERING - Complete comparison from __eq__ and __lt__ ===
@total_ordering
class Version:
    def __init__(self, major, minor, patch):
        self.major = major
        self.minor = minor
        self.patch = patch
    
    def __eq__(self, other):
        return (self.major, self.minor, self.patch) == (other.major, other.minor, other.patch)
    
    def __lt__(self, other):
        return (self.major, self.minor, self.patch) < (other.major, other.minor, other.patch)
    
    def __repr__(self):
        return f"v{self.major}.{self.minor}.{self.patch}"

v1 = Version(1, 2, 3)
v2 = Version(2, 0, 0)
v3 = Version(1, 2, 3)

print(f"v1 < v2: {v1 < v2}")
print(f"v1 <= v2: {v1 <= v2}")
print(f"v1 > v2: {v1 > v2}")
print(f"v1 >= v2: {v1 >= v2}")
print(f"v1 == v3: {v1 == v3}")
print(f"v1 != v3: {v1 != v3}")

# === REDUCE with initializer ===
def merge_dicts(*dicts):
    return reduce(lambda acc, d: {**acc, **d}, dicts, {})

d1 = {"a": 1, "b": 2}
d2 = {"b": 3, "c": 4}
d3 = {"d": 5}
merged = merge_dicts(d1, d2, d3)
print(f"Merged dicts: {merged}")
```

---

## 7. OPERATOR - Function Alternatives to Operators

```python
import operator
from functools import reduce

# Arithmetic operators
print(f"add(5, 3): {operator.add(5, 3)}")
print(f"sub(5, 3): {operator.sub(5, 3)}")
print(f"mul(5, 3): {operator.mul(5, 3)}")
print(f"truediv(10, 3): {operator.truediv(10, 3)}")
print(f"floordiv(10, 3): {operator.floordiv(10, 3)}")
print(f"mod(10, 3): {operator.mod(10, 3)}")
print(f"pow(2, 10): {operator.pow(2, 10)}")

# Comparison operators
print(f"eq(5, 5): {operator.eq(5, 5)}")
print(f"lt(3, 5): {operator.lt(3, 5)}")
print(f"le(5, 5): {operator.le(5, 5)}")
print(f"gt(5, 3): {operator.gt(5, 3)}")
print(f"ge(5, 5): {operator.ge(5, 5)}")

# Using with reduce
numbers = [1, 2, 3, 4, 5]
print(f"Sum: {reduce(operator.add, numbers, 0)}")
print(f"Product: {reduce(operator.mul, numbers, 1)}")
print(f"Max: {reduce(operator.max, numbers)}")
print(f"Min: {reduce(operator.min, numbers)}")

# === ATTRGETTER - Get object attributes ===
class Person:
    def __init__(self, name, age, salary):
        self.name = name
        self.age = age
        self.salary = salary

people = [
    Person("Alice", 30, 50000),
    Person("Bob", 25, 60000),
    Person("Charlie", 35, 45000),
]

# Get all names
names = list(map(operator.attrgetter('name'), people))
print(f"Names: {names}")

# Sort by attribute
by_salary = sorted(people, key=operator.attrgetter('salary'), reverse=True)
print(f"Sorted by salary: {[p.name for p in by_salary]}")

# Nested attribute access
class Company:
    def __init__(self, name, ceo):
        self.name = name
        self.ceo = ceo

companies = [
    Company("TechCo", Person("Alice", 40, 200000)),
    Company("SalesCo", Person("Bob", 35, 150000)),
]

# Get CEO names
ceo_names = list(map(operator.attrgetter('ceo.name'), companies))
print(f"CEO names: {ceo_names}")

# === ITEMGETTER - Get dictionary/list items ===
data = [
    {"name": "Alice", "score": 95},
    {"name": "Bob", "score": 87},
    {"name": "Charlie", "score": 92},
]

# Get all scores
scores = list(map(operator.itemgetter('score'), data))
print(f"Scores: {scores}")

# Sort by score
sorted_data = sorted(data, key=operator.itemgetter('score'), reverse=True)
print(f"Sorted: {sorted_data}")

# Get multiple items
get_name_score = operator.itemgetter('name', 'score')
for item in map(get_name_score, data):
    print(f"  {item}")

# Itemgetter with lists
matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
second_column = list(map(operator.itemgetter(1), matrix))
print(f"Second column: {second_column}")

# === METHODCALLER - Call object methods ===
words = ["hello", "WORLD", "PyThOn"]
upper = list(map(operator.methodcaller('upper'), words))
print(f"Upper: {upper}")

# With arguments
strings = ["hello world", "  spaces  ", "UPPER"]
stripped = list(map(operator.methodcaller('strip'), strings))
print(f"Stripped: {stripped}")

# Method with arguments
numbers = [3.14159, 2.71828, 1.41421]
rounded = list(map(operator.methodcaller('round', 2), numbers))
print(f"Rounded: {rounded}")

# === Practical: Building dynamic sorters ===
def make_sorter(*keys, reverse=False):
    """Create a sort function based on multiple keys"""
    getters = [operator.itemgetter(k) if isinstance(k, str) else k for k in keys]
    return lambda data: sorted(data, key=lambda x: tuple(g(x) for g in getters), reverse=reverse)

employees = [
    {"dept": "Eng", "name": "Bob", "salary": 90},
    {"dept": "Eng", "name": "Alice", "salary": 100},
    {"dept": "Mkt", "name": "Charlie", "salary": 80},
    {"dept": "Mkt", "name": "Diana", "salary": 85},
]

sort_by_dept_name = make_sorter('dept', 'name')
print(f"Sorted by dept, name: {sort_by_dept_name(employees)}")

sort_by_dept_salary_desc = make_sorter('dept', operator.itemgetter('salary'))
print(f"Sorted by dept, salary: {sort_by_dept_salary_desc(employees)}")

# === NOT_ - Logical negation ===
numbers = [1, 2, 3, 4, 5, 6]
not_even = list(filter(operator.not_, map(lambda x: x % 2 == 0, numbers)))
print(f"Not even (odd): {not_even}")

# More practical way
is_even = lambda x: x % 2 == 0
odd = list(filter(compose(operator.not_, is_even), numbers))
```

---

## 8. GENERATORS - Advanced Patterns

```python
# === Basic Generator ===
def count_up_to(n):
    i = 1
    while i <= n:
        yield i
        i += 1

print(f"Count to 5: {list(count_up_to(5))}")

# === Generator Expression ===
squares_gen = (x**2 for x in range(10))
print(f"First 5 squares: {list(itertools.islice(squares_gen, 5))}")

# === Generator Pipeline ===
def read_lines(filename):
    """Simulate reading lines from file"""
    for line in ["hello world", "python rocks", "generators are cool"]:
        yield line

def tokenize(line):
    """Split line into words"""
    for word in line.split():
        yield word.lower()

def remove_stopwords(word):
    """Filter stopwords"""
    stopwords = {'the', 'a', 'an', 'is', 'are'}
    if word not in stopwords:
        yield word

def lemmatize(word):
    """Simulate lemmatization"""
    yield word.rstrip('s')  # Naive plural removal

# Pipeline
words = lemmatize(w for line in read_lines("") 
                  for w in tokenize(line) 
                  for w in remove_stopwords(w))
print(f"Processed words: {list(words)}")

# === Yield From - Delegating to sub-generator ===
def flatten(nested):
    for item in nested:
        if isinstance(item, (list, tuple)):
            yield from flatten(item)  # Delegate to recursive call
        else:
            yield item

nested = [1, [2, 3], [4, [5, 6], 7], 8]
print(f"Flattened: {list(flatten(nested))}")

# === Generator with State ===
def running_average():
    total = 0
    count = 0
    average = 0
    while True:
        value = yield average
        if value is not None:
            total += value
            count += 1
            average = total / count

avg_gen = running_average()
next(avg_gen)  # Prime the generator
print(f"Avg after 10: {avg_gen.send(10)}")
print(f"Avg after 20: {avg_gen.send(20)}")
print(f"Avg after 30: {avg_gen.send(30)}")

# === Send and Throw ===
def echo_generator():
    try:
        while True:
            received = yield
            print(f"Received: {received}")
    except ValueError as e:
        print(f"Caught ValueError: {e}")
        yield "Error handled"
    finally:
        print("Generator closing")

gen = echo_generator()
next(gen)
gen.send("Hello")
gen.send("World")
result = gen.throw(ValueError, "Something went wrong")
print(f"After throw: {result}")
gen.close()

# === Context Manager Generator ===
from contextlib import contextmanager

@contextmanager
def managed_resource(name):
    print(f"Acquiring {name}...")
    try:
        yield f"{name}_resource"
    finally:
        print(f"Releasing {name}...")

with managed_resource("database") as resource:
    print(f"Using: {resource}")

# === Infinite Generator ===
def fibonacci():
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b

# Take first 15 Fibonacci numbers
fibs = list(itertools.islice(fibonacci(), 15))
print(f"Fibonacci: {fibs}")

# === Generator for large file processing simulation ===
import random

def generate_log_entries(n):
    """Simulate generating log entries"""
    levels = ['INFO', 'WARNING', 'ERROR', 'DEBUG']
    for i in range(n):
        yield {
            'timestamp': f"2024-01-01T{i:02d}:00:00",
            'level': random.choice(levels),
            'message': f"Log entry {i}"
        }

def filter_errors(logs):
    """Filter only error logs"""
    for log in logs:
        if log['level'] == 'ERROR':
            yield log

def extract_message(error_logs):
    """Extract just the messages"""
    for log in error_logs:
        yield log['message']

# Process 1M logs without loading all into memory
errors = extract_message(filter_errors(generate_log_entries(1000000)))
first_5_errors = list(itertools.islice(errors, 5))
print(f"First 5 errors: {first_5_errors}")

# === Generator Coroutine Pattern ===
def broadcaster():
    """Send to multiple consumers"""
    consumers = []
    try:
        while True:
            item = yield
            for consumer in consumers:
                consumer.send(item)
    except GeneratorExit:
        for consumer in consumers:
            consumer.close()

def printer(name):
    """Print received items"""
    try:
        while True:
            item = yield
            print(f"  {name} received: {item}")
    except GeneratorExit:
        print(f"  {name} closing")

# Setup
b = broadcaster()
next(b)

p1 = printer("Consumer 1")
next(p1)
p2 = printer("Consumer 2")
next(p2)

# Register consumers (manually for simplicity)
b.consumers = [p1, p2]

# Broadcast
for msg in ["Hello", "World", "Goodbye"]:
    print(f"Broadcasting: {msg}")
    b.send(msg)

b.close()
```

---

## 9. LAZY EVALUATION - Custom Lazy Structures

```python
# === Lazy List Implementation ===
class LazyList:
    """A list that evaluates elements on demand"""
    
    def __init__(self, iterable):
        self._iterable = iter(iterable)
        self._cache = []
        self._exhausted = False
    
    def __iter__(self):
        idx = 0
        while True:
            try:
                yield self[idx]
                idx += 1
            except IndexError:
                break
    
    def __getitem__(self, index):
        if isinstance(index, slice):
            return [self[i] for i in range(*index.indices(len(self)))]
        
        while index >= len(self._cache):
            if self._exhausted:
                raise IndexError("LazyList index out of range")
            try:
                self._cache.append(next(self._iterable))
            except StopIteration:
                self._exhausted = True
                raise IndexError("LazyList index out of range")
        return self._cache[index]
    
    def __len__(self):
        # Force evaluation of entire list
        self._consume_all()
        return len(self._cache)
    
    def _consume_all(self):
        while not self._exhausted:
            try:
                self._cache.append(next(self._iterable))
            except StopIteration:
                self._exhausted = True
    
    def take(self, n):
        """Take first n elements"""
        return [self[i] for i in range(n)]
    
    def filter(self, predicate):
        """Return new LazyList with filtered elements"""
        return LazyList(x for x in self if predicate(x))
    
    def map(self, func):
        """Return new LazyList with mapped elements"""
        return LazyList(func(x) for x in self)

# Usage
def infinite_numbers():
    n = 0
    while True:
        yield n
        n += 1

lazy_nums = LazyList(infinite_numbers())
print(f"First 10: {lazy_nums.take(10)}")
print(f"Element at 100: {lazy_nums[100]}")
print(f"Element at 50 (cached): {lazy_nums[50]}")

# Chained operations (still lazy!)
lazy_result = LazyList(infinite_numbers()).filter(lambda x: x % 2 == 0).map(lambda x: x ** 2)
print(f"First 5 even squares: {lazy_result.take(5)}")

# === Lazy Property ===
class LazyProperty:
    """Descriptor for lazy evaluation of properties"""
    
    def __init__(self, getter):
        self.getter = getter
        self.attr_name = None
    
    def __set_name__(self, owner, name):
        self.attr_name = f"_lazy_{name}"
    
    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        
        if not hasattr(obj, self.attr_name):
            value = self.getter(obj)
            setattr(obj, self.attr_name, value)
        return getattr(obj, self.attr_name)

class ExpensiveObject:
    def __init__(self, size):
        self.size = size
    
    @LazyProperty
    def expensive_data(self):
        print(f"Computing expensive data for size {self.size}...")
        return list(range(self.size))
    
    @LazyProperty
    def summary(self):
        print("Computing summary...")
        data = self.expensive_data  # Depends on other lazy property
        return {"count": len(data), "sum": sum(data), "max": max(data) if data else 0}

obj = ExpensiveObject(1000000)
print("Object created")
print(f"Summary: {obj.summary}")  # Computes expensive_data first, then summary
print(f"Summary again: {obj.summary}")  # Cached!

# === Lazy Tree ===
class LazyTree:
    """A tree structure with lazy children evaluation"""
    
    def __init__(self, value, children_factory=None):
        self.value = value
        self._children_factory = children_factory
        self._children = None
    
    @property
    def children(self):
        if self._children is None and self._children_factory:
            self._children = self._children_factory()
        return self._children or []
    
    def __repr__(self):
        return f"LazyTree({self.value})"
    
    def to_string(self, depth=0):
        result = "  " * depth + str(self.value) + "\n"
        for child in self.children:
            result += child.to_string(depth + 1)
        return result

# Create infinite binary tree (lazily)
def make_binary_tree(value):
    return LazyTree(
        value,
        children_factory=lambda: [make_binary_tree(value * 2), make_binary_tree(value * 2 + 1)]
    )

tree = make_binary_tree(1)
print(f"Tree root: {tree.value}")
print(f"First level children: {[c.value for c in tree.children]}")
print(f"Second level (left-left): {tree.children[0].children[0].value}")

# === Lazy Map Implementation ===
class LazyMap:
    """Lazy map that doesn't evaluate until iterated"""
    
    def __init__(self, func, *iterables):
        self.func = func
        self.iterables = iterables
    
    def __iter__(self):
        return map(self.func, *self.iterables)
    
    def __repr__(self):
        return f"LazyMap({self.func.__name__})"
    
    def filter(self, predicate):
        return LazyFilter(predicate, self)
    
    def map(self, func):
        return LazyMap(func, self)

class LazyFilter:
    """Lazy filter that doesn't evaluate until iterated"""
    
    def __init__(self, predicate, iterable):
        self.predicate = predicate
        self.iterable = iterable
    
    def __iter__(self):
        return filter(self.predicate, self.iterable)
    
    def __repr__(self):
        return f"LazyFilter({self.predicate.__name__})"
    
    def map(self, func):
        return LazyMap(func, self)
    
    def filter(self, predicate):
        return LazyFilter(predicate, self)

# Chain of lazy operations
result = (LazyMap(lambda x: x ** 2, range(1000000))
          .filter(lambda x: x > 100)
          .map(lambda x: x + 1)
          .filter(lambda x: x % 2 == 0))

print(f"Lazy result type: {result}")
print(f"First 5: {list(itertools.islice(result, 5))}")  # Only evaluates what's needed
```

---

## 10. INFINITE SEQUENCES - Working with the Infinite

```python
from itertools import count, cycle, repeat, islice, takewhile

# === Custom Infinite Sequences ===

# Prime numbers
def primes():
    """Generate infinite primes using Sieve of Eratosthenes"""
    D = {}
    q = 2
    while True:
        if q not in D:
            yield q
            D[q * q] = [q]
        else:
            for p in D[q]:
                D.setdefault(p + q, []).append(p)
            del D[q]
        q += 1

print(f"First 20 primes: {list(islice(primes(), 20))}")

# Fibonacci with memoization
def fibonacci_memo():
    """Fibonacci with internal memoization"""
    cache = {0: 0, 1: 1}
    n = 0
    while True:
        if n not in cache:
            cache[n] = cache[n - 1] + cache[n - 2]
        yield cache[n]
        n += 1

print(f"First 15 Fibonacci: {list(islice(fibonacci_memo(), 15))}")

# === Natural number operations ===
naturals = count(1)

# Sum of first 100 squares
sum_squares = sum(x**2 for x in islice(naturals, 100))
print(f"Sum of first 100 squares: {sum_squares}")

# === Collatz Sequence ===
def collatz(start):
    """Generate Collatz sequence from start"""
    n = start
    while n != 1:
        yield n
        n = n // 2 if n % 2 == 0 else 3 * n + 1
    yield 1

print(f"Collatz(27): {list(collatz(27))}")
print(f"Collatz(27) length: {len(list(collatz(27)))}")

# === Infinite cycle with modification ===
def cycle_with_index(iterable):
    """Cycle through iterable, yielding (index, item)"""
    idx = 0
    while True:
        for item in iterable:
            yield idx, item
            idx += 1

for idx, color in islice(cycle_with_index(['red', 'green', 'blue']), 7):
    print(f"  {idx}: {color}", end="")
print()

# === Thue-Morse Sequence ===
def thue_morse():
    """Generate Thue-Morse sequence (0, 1, 1, 0, 1, 0, 0, 1, ...)"""
    n = 0
    while True:
        yield bin(n).count('1') % 2
        n += 1

print(f"Thue-Morse (first 16): {list(islice(thue_morse(), 16))}")

# === Look-and-Say Sequence ===
def look_and_say():
    """Generate look-and-say sequence"""
    current = "1"
    while True:
        yield current
        next_seq = ""
        i = 0
        while i < len(current):
            count = 1
            while i + 1 < len(current) and current[i] == current[i + 1]:
                i += 1
                count += 1
            next_seq += str(count) + current[i]
            i += 1
        current = next_seq

print(f"Look-and-say (first 10): {list(islice(look_and_say(), 10))}")

# === Infinite permutations generator ===
def infinite_permutations(elements):
    """Generate all permutations, then repeat with different orderings"""
    import random
    seen = set()
    while True:
        perm = tuple(elements)
        random.shuffle(elements)  # This modifies in place, so we need a copy
        # Actually, let's do it properly
        for p in itertools.permutations(elements):
            yield p

# Better: just cycle through all permutations infinitely
def cycling_permutations(elements):
    """Cycle through all permutations infinitely"""
    all_perms = list(itertools.permutations(elements))
    while True:
        yield from all_perms

for perm in islice(cycling_permutations([1, 2, 3]), 8):
    print(f"  {perm}", end="")
print()

# === Practical: Infinite data stream simulation ===
import random
import time
from dataclasses import dataclass
from datetime import datetime

@dataclass
class StockTick:
    symbol: str
    price: float
    timestamp: datetime
    volume: int

def stock_ticker(symbols):
    """Simulate infinite stock ticker"""
    prices = {sym: 100.0 for sym in symbols}
    while True:
        for sym in symbols:
            change = random.gauss(0, 1)
            prices[sym] = max(1, prices[sym] + change)
            yield StockTick(
                symbol=sym,
                price=round(prices[sym], 2),
                timestamp=datetime.now(),
                volume=random.randint(100, 10000)
            )

# Process infinite stream
def moving_average(stream, window_size=5):
    """Calculate moving average over stream"""
    window = []
    for tick in stream:
        window.append(tick.price)
        if len(window) > window_size:
            window.pop(0)
        avg = sum(window) / len(window)
        yield tick, avg

ticker = stock_ticker(['AAPL', 'GOOG', 'MSFT'])
ma_stream = moving_average(ticker, window_size=3)

print("\nStock ticker with moving average:")
for tick, avg in islice(ma_stream, 10):
    print(f"  {tick.symbol}: ${tick.price:.2f} (MA: ${avg:.2f})")
```

---

## 11. COROUTINES - Async and Generator-Based

```python
import asyncio
from types import coroutine

# === Generator-Based Coroutines (Pre-async/await style) ===

# Simple coroutine pattern
def coroutine(func):
    """Decorator to auto-prime coroutines"""
    def wrapper(*args, **kwargs):
        gen = func(*args, **kwargs)
        next(gen)  # Prime the generator
        return gen
    return wrapper

@coroutine
def printer():
    """Simple printer coroutine"""
    while True:
        msg = yield
        print(f"Printer: {msg}")

p = printer()
p.send("Hello")
p.send("World")

# === Coroutine Pipeline ===
@coroutine
def broadcast(*targets):
    """Send to multiple targets"""
    while True:
        item = yield
        for target in targets:
            target.send(item)

@coroutine
def filter_coro(predicate, target):
    """Filter items before sending to target"""
    while True:
        item = yield
        if predicate(item):
            target.send(item)

@coroutine
def transform_coro(func, target):
    """Transform items before sending to target"""
    while True:
        item = yield
        target.send(func(item))

@coroutine
def collector():
    """Collect items into a list"""
    results = []
    try:
        while True:
            item = yield
            results.append(item)
    except GeneratorExit:
        return results

# Build pipeline
results = collector()
evens = filter_coro(lambda x: x % 2 == 0, results)
doubled = transform_coro(lambda x: x * 2, evens)

# Send data
for i in range(10):
    doubled.send(i)

doubled.close()  # Triggers GeneratorExit

# === Async/Await Coroutines (Modern Style) ===

async def fetch_data(url, delay):
    """Simulate fetching data with delay"""
    print(f"Fetching {url}...")
    await asyncio.sleep(delay)
    return f"Data from {url}"

async def process_data(data):
    """Process fetched data"""
    print(f"Processing: {data}")
    await asyncio.sleep(0.1)
    return data.upper()

async def main_sequential():
    """Sequential execution (slow)"""
    start = asyncio.get_event_loop().time()
    
    data1 = await fetch_data("url1", 1)
    result1 = await process_data(data1)
    
    data2 = await fetch_data("url2", 1)
    result2 = await process_data(data2)
    
    end = asyncio.get_event_loop().time()
    print(f"Sequential time: {end - start:.2f}s")
    print(f"Results: {result1}, {result2}")

async def main_concurrent():
    """Concurrent execution (fast)"""
    start = asyncio.get_event_loop().time()
    
    # Gather multiple coroutines
    results = await asyncio.gather(
        fetch_data("url1", 1),
        fetch_data("url2", 1),
        fetch_data("url3", 1),
    )
    
    # Process all results
    processed = await asyncio.gather(*[process_data(r) for r in results])
    
    end = asyncio.get_event_loop().time()
    print(f"Concurrent time: {end - start:.2f}s")
    print(f"Processed: {processed}")

# Run the examples
print("\n=== Sequential vs Concurrent ===")
asyncio.run(main_sequential())
asyncio.run(main_concurrent())

# === Async Generator ===
async def async_range(n):
    """Async generator"""
    for i in range(n):
        await asyncio.sleep(0.1)
        yield i

async def async_consumer():
    """Consume async generator"""
    async for num in async_range(5):
        print(f"  Got: {num}")

asyncio.run(async_consumer())

# === Async Context Manager ===
class AsyncResource:
    def __init__(self, name):
        self.name = name
    
    async def __aenter__(self):
        print(f"Acquiring {self.name}...")
        await asyncio.sleep(0.1)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        print(f"Releasing {self.name}...")
        await asyncio.sleep(0.1)
        return False

async def use_async_resource():
    async with AsyncResource("database") as resource:
        print(f"Using {resource.name}")
        await asyncio.sleep(0.1)

asyncio.run(use_async_resource())

# === Producer-Consumer with asyncio.Queue ===
async def producer(queue, n):
    """Produce items"""
    for i in range(n):
        await asyncio.sleep(0.05)
        await queue.put(i)
        print(f"Produced: {i}")
    await queue.put(None)  # Sentinel

async def consumer(queue, name):
    """Consume items"""
    while True:
        item = await queue.get()
        if item is None:
            queue.task_done()
            break
        await asyncio.sleep(0.1)
        print(f"  {name} consumed: {item}")
        queue.task_done()

async def producer_consumer():
    queue = asyncio.Queue(maxsize=5)
    
    # Multiple consumers
    consumers = [
        asyncio.create_task(consumer(queue, f"Consumer-{i}"))
        for i in range(2)
    ]
    
    # Single producer
    producer_task = asyncio.create_task(producer(queue, 10))
    
    await producer_task
    await queue.join()  # Wait for all items to be processed
    
    # Send sentinel for each consumer
    for _ in consumers:
        await queue.put(None)
    
    await asyncio.gather(*consumers)

print("\n=== Producer-Consumer ===")
asyncio.run(producer_consumer())

# === Async Iterator Protocol ===
class AsyncCounter:
    def __init__(self, stop):
        self.stop = stop
        self.current = 0
    
    def __aiter__(self):
        return self
    
    async def __anext__(self):
        if self.current >= self.stop:
            raise StopAsyncIteration
        await asyncio.sleep(0.1)
        self.current += 1
        return self.current

async def use_async_iterator():
    async for num in AsyncCounter(5):
        print(f"  Async count: {num}")

asyncio.run(use_async_iterator())

# === Semaphore for rate limiting ===
async def rate_limited_fetch(url, semaphore):
    async with semaphore:
        print(f"Fetching {url}")
        await asyncio.sleep(0.5)
        return f"Response from {url}"

async def rate_limited_main():
    semaphore = asyncio.Semaphore(2)  # Max 2 concurrent requests
    
    urls = [f"url{i}" for i in range(6)]
    tasks = [rate_limited_fetch(url, semaphore) for url in urls]
    results = await asyncio.gather(*tasks)
    
    print(f"Results: {results}")

print("\n=== Rate Limited ===")
asyncio.run(rate_limited_main())
```

---

## 12. MEMOIZATION - Advanced Caching Strategies

```python
from functools import lru_cache, cache, wraps
import time
import hashlib
import pickle
import json
from collections import OrderedDict

# === Basic LRU Cache ===
@lru_cache(maxsize=128)
def fibonacci(n):
    if n < 2:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)

print(f"Fibonacci(100): {fibonacci(100)}")
print(f"Cache info: {fibonacci.cache_info()}")
fibonacci.cache_clear()

# === TTL Cache (Time To Live) ===
class TTLCache:
    """Cache with time-to-live expiration"""
    
    def __init__(self, ttl_seconds=60, maxsize=128):
        self.ttl = ttl_seconds
        self.maxsize = maxsize
        self._cache = OrderedDict()
    
    def get(self, key):
        if key not in self._cache:
            return None
        value, timestamp = self._cache[key]
        if time.time() - timestamp > self.ttl:
            del self._cache[key]
            return None
        # Move to end (most recently used)
        self._cache.move_to_end(key)
        return value
    
    def set(self, key, value):
        if key in self._cache:
            self._cache.move_to_end(key)
        self._cache[key] = (value, time.time())
        if len(self._cache) > self.maxsize:
            self._cache.popitem(last=False)  # Remove oldest
    
    def clear(self):
        self._cache.clear()
    
    def __len__(self):
        # Clean expired entries
        now = time.time()
        expired = [k for k, (v, t) in self._cache.items() if now - t > self.ttl]
        for k in expired:
            del self._cache[k]
        return len(self._cache)

# Usage
ttl_cache = TTLCache(ttl_seconds=2, maxsize=10)

def expensive_operation(n):
    cached = ttl_cache.get(n)
    if cached is not None:
        print(f"  Cache hit for {n}")
        return cached
    print(f"  Computing for {n}")
    result = sum(i ** 2 for i in range(n))
    ttl_cache.set(n, result)
    return result

print("TTL Cache demo:")
print(expensive_operation(1000))
print(expensive_operation(1000))  # Cache hit
time.sleep(2.1)
print(expensive_operation(1000))  # Expired, recompute

# === TTL Cache Decorator ===
def ttl_cache_decorator(ttl_seconds=60, maxsize=128):
    def decorator(func):
        cache = TTLCache(ttl_seconds, maxsize)
        
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Create hashable key from args
            key = (args, tuple(sorted(kwargs.items())))
            result = cache.get(key)
            if result is not None:
                return result
            result = func(*args, **kwargs)
            cache.set(key, result)
            return result
        
        wrapper.cache = cache
        wrapper.cache_clear = cache.clear
        return wrapper
    return decorator

@ttl_cache_decorator(ttl_seconds=1, maxsize=32)
def api_call(endpoint, params=None):
    """Simulate API call"""
    print(f"  Calling API: {endpoint} with {params}")
    time.sleep(0.1)
    return {"data": f"Response from {endpoint}"}

print("\nTTL Decorator demo:")
print(api_call("/users", {"page": 1}))
print(api_call("/users", {"page": 1}))  # Cached
time.sleep(1.1)
print(api_call("/users", {"page": 1}))  # Expired

# === Disk Cache ===
import os
import tempfile

class DiskCache:
    """Cache that persists to disk"""
    
    def __init__(self, cache_dir=None, maxsize=1000):
        self.cache_dir = cache_dir or os.path.join(tempfile.gettempdir(), "my_cache")
        self.maxsize = maxsize
        os.makedirs(self.cache_dir, exist_ok=True)
        self._index_file = os.path.join(self.cache_dir, "index.json")
        self._index = self._load_index()
    
    def _load_index(self):
        if os.path.exists(self._index_file):
            with open(self._index_file, 'r') as f:
                return json.load(f)
        return {}
    
    def _save_index(self):
        with open(self._index_file, 'w') as f:
            json.dump(self._index, f)
    
    def _key_to_path(self, key):
        key_hash = hashlib.md5(str(key).encode()).hexdigest()
        return os.path.join(self.cache_dir, key_hash)
    
    def get(self, key):
        if key not in self._index:
            return None
        path = self._key_to_path(key)
        if not os.path.exists(path):
            del self._index[key]
            return None
        with open(path, 'rb') as f:
            return pickle.load(f)
    
    def set(self, key, value):
        # Evict if at capacity
        if len(self._index) >= self.maxsize and key not in self._index:
            oldest_key = list(self._index.keys())[0]
            self.delete(oldest_key)
        
        path = self._key_to_path(key)
        with open(path, 'wb') as f:
            pickle.dump(value, f)
        self._index[key] = path
        self._save_index()
    
    def delete(self, key):
        if key in self._index:
            path = self._index[key]
            if os.path.exists(path):
                os.remove(path)
            del self._index[key]
            self._save_index()
    
    def clear(self):
        for key in list(self._index.keys()):
            self.delete(key)

# Usage
disk_cache = DiskCache(maxsize=10)

@ttl_cache_decorator(ttl_seconds=5)
def very_expensive_computation(n):
    """Check disk cache first, then compute"""
    cached = disk_cache.get(n)
    if cached is not None:
        print(f"  Disk cache hit for {n}")
        return cached
    print(f"  Computing very expensive operation for {n}...")
    time.sleep(0.5)
    result = sum(i ** 3 for i in range(n))
    disk_cache.set(n, result)
    return result

print("\nDisk Cache demo:")
print(very_expensive_computation(5000))
print(very_expensive_computation(5000))  # Memory cache hit
disk_cache.clear()  # Clear memory cache
# Note: The decorator's cache is separate; this shows the pattern

# === Memoization with Custom Key Function ===
def memoize(key_func=None, maxsize=128):
    """Memoization with custom key function"""
    def decorator(func):
        cache = lru_cache(maxsize=maxsize)(lambda *args, **kwargs: None)
        cache.cache_clear()  # Start empty
        
        @wraps(func)
        def wrapper(*args, **kwargs):
            if key_func:
                key = key_func(*args, **kwargs)
            else:
                key = (args, tuple(sorted(kwargs.items())))
            
            # Check cache
            result = cache.get(key)
            if result is not None:
                return result
            
            # Compute and cache
            result = func(*args, **kwargs)
            cache.set(key, result)
            return result
        
        return wrapper
    return decorator

# === Recursive with Memoization Pattern ===
class Memoized:
    """Class-based memoization for methods"""
    
    def __init__(self, func):
        self.func = func
        self.cache = {}
    
    def __call__(self, *args):
        if args not in self.cache:
            self.cache[args] = self.func(*args)
        return self.cache[args]
    
    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        return Memoized(self.func.__get__(obj, objtype))

class Fibonacci:
    @Memoized
    def fib(self, n):
        if n < 2:
            return n
        return self.fib(n - 1) + self.fib(n - 2)

fib = Fibonacci()
print(f"\nMemoized class method: fib(50) = {fib.fib(50)}")
print(f"Cache size: {len(fib.fib.cache)}")

# === Conditional Memoization ===
def conditional_memoize(condition_func):
    """Only memoize when condition is met"""
    def decorator(func):
        cache = {}
        
        @wraps(func)
        def wrapper(*args, **kwargs):
            if condition_func(*args, **kwargs):
                key = (args, tuple(sorted(kwargs.items())))
                if key in cache:
                    return cache[key]
                result = func(*args, **kwargs)
                cache[key] = result
                return result
            return func(*args, **kwargs)
        
        wrapper.cache = cache
        return wrapper
    return decorator

@conditional_memoize(lambda n: n < 100)  # Only cache small inputs
def compute(n):
    print(f"  Computing {n}")
    return n ** 2

print("\nConditional memoization:")
print(compute(50))  # Cached
print(compute(50))  # Cache hit
print(compute(200))  # Not cached
print(compute(200))  # Not cached

# === Memoization Stats Tracker ===
class MemoizedWithStats:
    """Memoization with hit/miss statistics"""
    
    def __init__(self, func, maxsize=128):
        self.func = func
        self.cache = OrderedDict()
        self.maxsize = maxsize
        self.hits = 0
        self.misses = 0
    
    def __call__(self, *args):
        if args in self.cache:
            self.hits += 1
            self.cache.move_to_end(args)
            return self.cache[args]
        
        self.misses += 1
        result = self.func(*args)
        self.cache[args] = result
        
        if len(self.cache) > self.maxsize:
            self.cache.popitem(last=False)
        
        return result
    
    def stats(self):
        total = self.hits + self.misses
        hit_rate = (self.hits / total * 100) if total > 0 else 0
        return {
            'hits': self.hits,
            'misses': self.misses,
            'hit_rate': f"{hit_rate:.1f}%",
            'size': len(self.cache)
        }

@MemoizedWithStats
def factorial(n):
    if n <= 1:
        return 1
    return n * factorial(n - 1)

print("\nMemoization stats:")
for _ in range(3):
    factorial(10)
    factorial(5)
    factorial(10)
    factorial(15)

print(factorial.stats())
```

---

## Bonus: Putting It All Together

```python
# === Functional Data Processing Pipeline ===
from dataclasses import dataclass
from datetime import datetime, timedelta
import random

@dataclass
class Order:
    id: int
    customer: str
    product: str
    amount: float
    date: datetime
    status: str

# Generate sample data
random.seed(42)
orders = [
    Order(
        id=i,
        customer=random.choice(["Alice", "Bob", "Charlie", "Diana"]),
        product=random.choice(["Widget", "Gadget", "Doohickey"]),
        amount=random.uniform(10, 1000),
        date=datetime(2024, 1, 1) + timedelta(days=random.randint(0, 90)),
        status=random.choice(["completed", "pending", "cancelled"])
    )
    for i in range(1000)
]

# === Functional Pipeline ===
from itertools import groupby
from functools import reduce
from operator import attrgetter, itemgetter

# 1. Filter: Only completed orders
completed = filter(lambda o: o.status == "completed", orders)

# 2. Map: Extract relevant fields
extracted = map(lambda o: {"customer": o.customer, "amount": o.amount, "month": o.date.month}, completed)

# 3. Sort: By customer, then month
sorted_data = sorted(extracted, key=itemgetter("customer", "month"))

# 4. Group: By customer
grouped = groupby(sorted_data, key=itemgetter("customer"))

# 5. Reduce: Calculate stats per customer
def customer_stats(acc, item):
    customer, group = item
    group_list = list(group)
    amounts = [g["amount"] for g in group_list]
    acc[customer] = {
        "total": sum(amounts),
        "count": len(amounts),
        "average": sum(amounts) / len(amounts),
        "months_active": len(set(g["month"] for g in group_list))
    }
    return acc

stats = reduce(customer_stats, grouped, {})

# 6. Sort results by total spending
top_customers = sorted(stats.items(), key=lambda x: x[1]["total"], reverse=True)

print("=== Customer Statistics ===")
for customer, data in top_customers:
    print(f"{customer}: ${data['total']:.2f} total, {data['count']} orders, "
          f"${data['average']:.2f} avg, {data['months_active']} months active")

# === Using itertools for time-series analysis ===
from itertools import islice, tee

# Daily totals (simplified)
daily_totals = [random.uniform(100, 500) for _ in range(30)]

# 7-day moving average
def moving_average(data, window):
    iters = tee(data, window)
    for i, it in enumerate(iters):
        next(islice(it, i, i), None)  # Skip first i elements
    return map(lambda *args: sum(args) / len(args), *iters)

ma_7 = list(moving_average(daily_totals, 7))
print(f"\n7-day moving average (first 10): {[f'{x:.1f}' for x in ma_7[:10]]}")

# === Pure functional data transformation ===
def compose(*functions):
    return reduce(lambda f, g: lambda x: f(g(x)), functions, lambda x: x)

# Build transformation pipeline
pipeline = compose(
    lambda groups: {k: sum(v for _, v in g) for k, g in groups},
    lambda data: groupby(sorted(data, key=itemgetter(0)), key=itemgetter(0)),
    lambda orders: [(o.product, o.amount) for o in orders if o.status == "completed"],
)

product_totals = pipeline(orders)
print(f"\nProduct totals: {product_totals}")

# === Lazy infinite data processing ===
def infinite_orders():
    """Generate infinite stream of orders"""
    i = 0
    while True:
        i += 1
        yield Order(
            id=i,
            customer=random.choice(["Alice", "Bob", "Charlie"]),
            product=random.choice(["Widget", "Gadget"]),
            amount=random.uniform(10, 100),
            date=datetime.now(),
            status="completed"
        )

# Process first 1000 orders lazily
def process_stream(stream, batch_size=100, num_batches=10):
    """Process stream in batches"""
    for batch_num in range(num_batches):
        batch = list(islice(stream, batch_size))
        if not batch:
            break
        total = sum(o.amount for o in batch)
        avg = total / len(batch)
        print(f"Batch {batch_num + 1}: {len(batch)} orders, "
              f"total: ${total:.2f}, avg: ${avg:.2f}")

print("\n=== Stream Processing ===")
process_stream(infinite_orders(), batch_size=100, num_batches=5)
```

---

## Summary Table

| Concept | Use Case | Key Function/Class |
|---------|----------|-------------------|
| `map` | Transform elements | `map(func, iterable)` |
| `filter` | Select elements | `filter(pred, iterable)` |
| `reduce` | Accumulate to single value | `reduce(func, iterable, init)` |
| `zip` | Pair elements | `zip(*iterables)` |
| `itertools` | Advanced iteration | `chain`, `product`, `groupby`, etc. |
| `functools` | Function utilities | `partial`, `lru_cache`, `wraps` |
| `operator` | Function operators | `attrgetter`, `itemgetter`, `add` |
| Generators | Lazy sequences | `yield`, `yield from` |
| Lazy eval | On-demand computation | Custom iterators |
| Infinite seq | Unbounded data | `count`, `cycle`, custom |
| Coroutines | Async/concurrent | `async/await`, generator coroutines |
| Memoization | Cache results | `lru_cache`, custom caches |