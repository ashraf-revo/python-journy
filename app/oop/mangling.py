class Access:
    def __init__(self, a, b, c):
        self.a = a
        self._b = b
        self.__c = c


access = Access(1, 2, 3)
print(access.a)
print(access._b)
print(access._Access__c):
