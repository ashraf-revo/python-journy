from datetime import datetime, timedelta
from collections import namedtuple
from typing import NamedTuple


class Point(NamedTuple):
    x: int
    y: int


p = Point(1, 2)

print(p.x)
print(p.y)
print(p[0])
print(p[1])


## legacy named tuple


LegacyPoint = namedtuple("LegacyPoint", "x,y")

l = LegacyPoint(1, 2)

print(l.x)
print(l.y)
print(l[0])
print(l[1])


class TimeRange(NamedTuple):
    start: datetime
    end: datetime

    @property
    def duration(self) -> timedelta:
        return self.end - self.start

    @property
    def duration_in_seconds(self) -> float | int:
        return self.duration.total_seconds()

    @property
    def duration_in_minutes(self) -> float | int:
        return self.duration.total_seconds() / 60

    @property
    def duration_in_hours(self) -> float | int:
        return self.duration.total_seconds() / (60*60)


now = datetime.now()

r = TimeRange(now - timedelta(hours=1), now + timedelta(days=2))

print(r.duration)
print(r.duration_in_seconds)
print(r.duration_in_minutes)
print(r.duration_in_hours)
