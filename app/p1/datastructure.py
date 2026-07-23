# List operations
from typing import List, Set

fruits: List[str] = ["orange", "apple", "pear", "banana", "kiwi", "apple", "banana"]

# append a new item in the list using append func
fruits.append("grape")
# count the amount of occurrence of a value in the list
print(fruits.count("grape"))

# find the index of the first occurrence
print(fruits.index("banana"))


fruits.reverse()

print(fruits)


fruits.sort(key=lambda it: len(it))
print(fruits)

while fruits:
    value = fruits.pop()
    print(f"pop {value}")
print(fruits)


class Loop:
    def __init__(self, values: List[str]):
        self.values = values

    def pop(self):
        return self.values.pop()

    def __len__(self):
        return len(self.values)


l = Loop(["1", "2", "3"])
while l:
    print(l.pop())


# using list as stack,
# Stack is LIFO last in first out
# it should support appending last, pop last using python append, pop functions

stack = ["1", "2", "3"]

while stack:
    print(stack.pop())


# using list as queue,
# queue is FIFO first in first out
# it should support appending last and pop first using python append, pop functions

queue = ["1", "2", "3"]

while queue:
    print(queue.pop(0))


# in our finding stack,queues use same function (append and pop) only difference is in pop from left or right,
# and it's customizing by optional parameter 0 or no value that default -1 (end)


# Comprehensions
# a way to provide a concise way to build data structure

powers_v1 = [i**2 for i in range(10)]

print(powers_v1)


powers_v2 = list(map(lambda it: it**2, range(10)))
print(powers_v2)

for i, (p1, p2) in enumerate(zip(powers_v1, powers_v2)):
    print(i, p1, p2)


# tuples is an immutable data structure
# seq is an ordered collection of items
# used in function * args, any args is a tuple data structure


t1 = 1, 2, 3

print(t1)


def func1(*args):
    print(type(args))


func1(1, 2, 3)


# set
# is an unordered unique collection used to elumenate duplicates

fruits: Set[str] = {"orange", "apple", "pear", "banana", "kiwi", "apple", "banana"}
print(type(fruits))


print("orange" in fruits)


for e in sorted({"k1", "k2"},reverse=True,key=lambda it:len(it)):
    print(e)


