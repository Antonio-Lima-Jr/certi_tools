from __future__ import annotations
import json
from datetime import date as _date
from pathlib import Path
import typer
from rich import print
from rich.table import Table

from worktools.application.parse_timesheet import ParseTimesheetUseCase
from worktools.domain.ports import ParseTimesheetInput
from worktools.infra.docling_timesheet_parser import DoclingTimesheetParser

app = typer.Typer(help="Worktools — CLI (Clean Architecture)")


@app.command("parse-timesheet")
def parse_timesheet(
    pdf: Path = typer.Argument(
        ..., exists=True, readable=True, help="caminho para o PDF de ponto"
    ),
    month: int = typer.Option(None, "--month", "-m", help="Mês (1-12)"),
    year: int = typer.Option(None, "--year", "-y", help="Ano (ex: 2025)"),
    output: Path = typer.Option(
        None, "--out", "-o", help="Caminho para salvar JSON"
    ),
):
    """Extrai batidas por dia a partir do PDF."""
    today = _date.today()
    month = month or today.month
    year = year or today.year

    parser = DoclingTimesheetParser()
    usecase = ParseTimesheetUseCase(parser)

    res = usecase.execute(ParseTimesheetInput(str(pdf), month, year))
    ts = res.timesheet

    if output:
        payload = {
            "month": ts.month,
            "year": ts.year,
            "days": [
                {
                    "day": d.day.isoformat(),
                    "punches": [p.t.strftime("%H:%M") for p in d.punches],
                }
                for d in ts.days
            ],
        }
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(payload, ensure_ascii=False, indent=2))
        print(f"[green]OK[/green] salvo em: {output}")
        return

    table = Table(title=f"Timesheet {ts.month:02d}/{ts.year}")
    table.add_column("Dia")
    table.add_column("Batidas")
    for d in ts.days:
        table.add_row(
            d.day.isoformat(),
            ", ".join(p.t.strftime("%H:%M") for p in d.punches),
        )
    print(table)


def main():
    app()  # chama o Typer app