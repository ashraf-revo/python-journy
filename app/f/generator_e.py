# generator in two forams
from itertools import islice
from typing import Generator


# 1. basic generator
def count_up_to(n):
    i = 0
    while i < n:
        yield i
        i += 1


to = count_up_to(3)

print(next(to))
print(next(to))
print(next(to))

try:
    print(next(to))
except StopIteration:
    print("count end")




for e in islice(count_up_to(40),4):
    print(e)



def add()->Generator[int,int,int]:
    s=0
    while True:
       s+=yield s


g = add()
next(g)
print(g.send(3))
print(g.send(7))