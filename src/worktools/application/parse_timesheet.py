from __future__ import annotations
from dataclasses import dataclass
from worktools.domain.models import Timesheet
from worktools.domain.ports import TimesheetParserPort, ParseTimesheetInput


@dataclass(frozen=True)
class ParseTimesheetOutput:
    timesheet: Timesheet


class ParseTimesheetUseCase:
    def __init__(self, parser: TimesheetParserPort) -> None:
        self._parser = parser

    def execute(self, params: ParseTimesheetInput) -> ParseTimesheetOutput:
        ts = self._parser.parse(params)
        # ponto certo para regras futuras (normalização, validação, etc.)
        return ParseTimesheetOutput(timesheet=ts)
