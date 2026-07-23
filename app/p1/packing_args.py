"""
Python Packing args
accept parameters as tuple
accept named parameters as dict
"""


def unpack_args(*args, **kwargs):
    print("doing logic here again ")


def pack_args(*args, **kwargs):
    print(type(args))
    print(type(kwargs))
    for arg in args:
        print(arg)

    for key, value in kwargs.items():
        print(key, value)

    unpack_args(*args, **kwargs)  # un pack args from tuple and dict to args and kwargs


pack_args("1", "2", name="ashraf", age=32)  # pack args
