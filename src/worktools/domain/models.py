from __future__ import annotations
from dataclasses import dataclass, field
from datetime import date, time
from typing import List


@dataclass(frozen=True)
class Punch:
    time: time


@dataclass(frozen=True)
class TimesheetDay:
    day: date
    punches: List[Punch] = field(default_factory=list)


@dataclass(frozen=True)
class Timesheet:
    month: int
    year: int
    days: List[TimesheetDay] = field(default_factory=list)
