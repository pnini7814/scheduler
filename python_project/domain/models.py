from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, date, time, timedelta
from typing import Optional


@dataclass(frozen=True)
class Event:
    person: str
    subject: str
    start: datetime
    end: datetime


@dataclass(frozen=True)
class TimeRange:
    start: datetime
    end: datetime

    def duration(self) -> timedelta:
        return self.end - self.start

    def overlaps(self, other: "TimeRange") -> bool:
        return not (self.end <= other.start or self.start >= other.end)

    def merge(self, other: "TimeRange") -> "TimeRange":
        return TimeRange(start=min(self.start, other.start), end=max(self.end, other.end))

    def contains(self, moment: datetime) -> bool:
        return self.start <= moment < self.end
