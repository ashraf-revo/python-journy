class Animal:
    def __init__(self, name: str, age: int):
        self.name = name
        self.age = age

    def speak(self): ...


class Dog(Animal):
    def __init__(self, name: str, age: int):
        super().__init__(name, age)

    def speak(self):
        print(f"{self.name} says woof")


class Cat(Animal):
    def __init__(self, name: str, age: int):
        super().__init__(name, age)

    def speak(self):
        print(f"{self.name} says meow")
