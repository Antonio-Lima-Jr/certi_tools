from __future__ import annotations
import re
from datetime import datetime, date, time
from pathlib import Path
from typing import Iterable, List

import pandas as pd
from docling.document_converter import DocumentConverter

from worktools.domain.models import Timesheet, TimesheetDay, Punch
from worktools.domain.ports import TimesheetParserPort, ParseTimesheetInput

_TIME_RE = re.compile(r"\b([01]?\d|2[0-3]):[0-5]\d\b")


def _parse_time(token: str) -> time | None:
    m = _TIME_RE.fullmatch(token.strip())
    if not m:
        return None
    return datetime.strptime(m.group(0), "%H:%M").time()


def _coerce_date(value: str, month: int, year: int) -> date | None:
    s = str(value).strip()
    if not s:
        return None
    for fmt in ("%d/%m/%Y", "%d/%m", "%d-%m-%Y", "%d-%m"):
        try:
            d = datetime.strptime(s, fmt).date()
            if d.year == 1900:
                d = d.replace(year=year)
            return d
        except ValueError:
            pass
    if s.isdigit():
        try:
            return date(year, month, int(s))
        except ValueError:
            return None
    return None


def _extract_tables(path: Path) -> Iterable[pd.DataFrame]:
    converter = DocumentConverter()
    res = converter.convert(str(path))
    for table in res.document.tables:
        yield table.export_to_dataframe()


class DoclingTimesheetParser(TimesheetParserPort):
    def parse(self, params: ParseTimesheetInput) -> Timesheet:
        path = Path(params.pdf_path)
        if not path.exists():
            raise FileNotFoundError(str(path))

        by_date: dict[date, list[Punch]] = {}

        for df in _extract_tables(path):
            df = df.copy()
            df.columns = [str(c).strip().lower() for c in df.columns]

            day_col = next(
                (
                    c
                    for c in ("dia", "data", "date", "dia/mês", "d/m")
                    if c in df.columns
                ),
                df.columns[0],
            )

            for _, row in df.iterrows():
                d = _coerce_date(
                    str(row.get(day_col, "")), params.month, params.year
                )
                if not d:
                    continue
                punches: List[Punch] = []
                for cell in row.tolist():
                    if cell is None:
                        continue
                    for token in str(cell).split():
                        t = _parse_time(token)
                        if t:
                            punches.append(Punch(t))
                if punches:
                    by_date.setdefault(d, []).extend(punches)

        days = []
        for d in sorted(by_date.keys()):
            uniq = sorted({p.t for p in by_date[d]})
            days.append(TimesheetDay(day=d, punches=[Punch(t) for t in uniq]))

        return Timesheet(month=params.month, year=params.year, days=days)
