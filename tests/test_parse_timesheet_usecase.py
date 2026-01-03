from datetime import date, time
from worktools.domain.models import Timesheet, TimesheetDay, Punch
from worktools.domain.ports import TimesheetParserPort, ParseTimesheetInput
from worktools.application.parse_timesheet import ParseTimesheetUseCase
from worktools.infra.docling_timesheet_parser import DoclingTimesheetParser


class FakeParser(TimesheetParserPort):
    def parse(self, params: ParseTimesheetInput) -> Timesheet:
        return Timesheet(
            month=params.month,
            year=params.year,
            days=[
                TimesheetDay(
                    day=date(params.year, params.month, 1),
                    punches=[Punch(time(8, 30)), Punch(time(12, 0))],
                )
            ],
        )


def test_usecase_returns_timesheet():
    uc = ParseTimesheetUseCase(FakeParser())
    out = uc.execute(ParseTimesheetInput("dummy.pdf", month=8, year=2025))
    assert out.timesheet.month == 8
    assert out.timesheet.days[0].punches[0].time.hour == 8

def test_usecase_returns_timesheet_real():
    parser = DoclingTimesheetParser()
    uc = ParseTimesheetUseCase(parser)
    out = uc.execute(ParseTimesheetInput("/home/dev/Projects/certi_tools/tests/data/AntoniodePaduaFerreiraLimaJunior-4644-CD2025-09_7189fb.pdf", month=8, year=2025))
    assert out.timesheet.month == 8
    assert out.timesheet.days[0].punches[0].time.hour == 8
