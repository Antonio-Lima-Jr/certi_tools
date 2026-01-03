from __future__ import annotations
from dataclasses import dataclass
from .models import Timesheet


@dataclass(frozen=True)
class ParseTimesheetInput:
    pdf_path: str
    month: int
    year: int


class TimesheetParserPort:
    def parse(self, params: ParseTimesheetInput) -> Timesheet:  # interface
        raise NotImplementedError
