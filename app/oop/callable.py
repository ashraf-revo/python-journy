class Multiplier:

    def __init__(self,x):
        self.x = x

    def __call__(self, y):
        return self.x * y


c = Multiplier(2)

print(c(3))