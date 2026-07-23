from contextlib import contextmanager
import sqlite3

path = "/Volumes/Disk/PycharmProjects/python-journey/main.py"


class FileManager:
    def __init__(self, filename, mode):
        self.filename = filename
        self.mode = mode

    def __enter__(self):
        self.file = open(self.filename, self.mode)
        return self.file

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.file.close()


with FileManager(path, "r") as f:
    print(f.read())


@contextmanager
def file_manager(filename, mode):
    file = open(filename, mode)
    try:
        yield file
    finally:
        file.close()


with file_manager(path, "r") as f, file_manager("here.txt", "w") as f2:
    for line in f:
        f2.write(line)




with sqlite3.connect("test.db") as connect:
    cursor = connect.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS test (id INTEGER PRIMARY KEY, name TEXT)")
    cursor.execute("INSERT INTO test (name) VALUES ('John Doe')")
    connect.commit()