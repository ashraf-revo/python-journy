class Collection:
    def __init__(self):
        self.items = []

    def __str__(self):
        return str(self.items)

    def __eq__(self, value, /):
        return super().__eq__(value)

    def append(self, value):
        self.items.append(value)

    def __getitem__(self, item):
        return self.items[item]

    def __setitem__(self, item, value):
        self.items[item] = value

    def __add__(self, other):
        items1 = self.items
        items2 = other.items
        return Collection()

    def __len__(self):
        return len(self.items)

    def __contains__(self, value):
        return value in self.items


c1 = Collection()
c1.append(1)
c1.append(2)
c1.append(3)

print(3 in c1)


class HttpClient:
    def __init__(self, base_url):
        self.base_url = base_url

    def __call__(self, *args, **kwargs):
        print("calling external api")
        return None


client = HttpClient("https://www.google.com")
client("welcome")


class Singleton:
    _instance: Singleton | None = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super().__new__(cls)
        return cls._instance


s1 = Singleton()
s2 = Singleton()
print(id(s1))
print(id(s2))

for i in dir(list):
    if "__" in i:
        print(i)
