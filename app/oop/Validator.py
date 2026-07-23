class NumberValidator:
    def __init__(self, min, max):
        self.min = min
        self.max = max

    def __call__(self, target):
        if not (self.min <= target <= self.max):
            raise ValueError(f"{target} is not in range [{self.min},{self.max}]")
        return target


validator = NumberValidator(1, 10)

v = validator(5)
print(v)
