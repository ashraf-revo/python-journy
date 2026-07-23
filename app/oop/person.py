class Person:
    count = 0
    type = "Person"

    def __init__(self, name, age):
        self.name = name
        self.age = age
        Person.count += 1

    @classmethod
    def create(cls, name: str, age: int) -> "Person":
        return cls(name, age)

    @staticmethod
    def is_adult(age: int):
        return age >= 18

    def __str__(self):
        return f"name = {self.name} ({self.age})"


ali = Person.create("ali", 10)
ashraf = Person.create("ashraf", 10)
print(ashraf)

print(Person.is_adult(30))

ali.type="Custom"
print(ashraf.name)
print(ashraf.age)

print(Person.count)
print(Person.type)
print(ali.type)
print(ashraf.type)
