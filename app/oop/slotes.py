import sys


class SlottedPoint:

    def __init__(self, x, y):
        self.x = x
        self.y = y


t1 = SlottedPoint(1,2)
print(sys.getsizeof(t1))


# 1-->40
# 1-->48
# 1-->56