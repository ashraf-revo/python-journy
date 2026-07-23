"""
Python Identity Explanation
is VS ==

"""

print(True is True)
print(True == True)


print([1, 2, 3] == [1, 2, 3])  ## call __eq__   under the hood
print([1, 2, 3] == [1, 2, 3])


print(id([1,2,3]))
