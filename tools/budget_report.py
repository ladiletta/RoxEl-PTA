#!/usr/bin/env python3
"""
budget_report.py — Summarize a PTA budget spreadsheet.

Expected sheet columns:
    Category | Item | Budgeted | Actual | Notes

Usage:
    python tools/budget_report.py --input budget.xlsx
    python tools/budget_report.py --input budget.xlsx --sheet "2025-2026"
"""

import sys
from pathlib import Path

try:
    import click
    import pandas as pd
    from rich.console import Console
    from rich.table import Table
except ImportError:
    print("Run: pip install -r tools/requirements.txt", file=sys.stderr)
    sys.exit(1)

console = Console()


@click.command()
@click.option('--input',  '-i', 'input_path', required=True, type=click.Path(exists=True))
@click.option('--sheet',  '-s', default=0, help='Sheet name or index (default: first sheet)')
def main(input_path: str, sheet) -> None:
    """Summarize a PTA budget spreadsheet by category."""
    df = pd.read_excel(input_path, sheet_name=sheet)
    df.columns = [c.strip().lower().replace(' ', '_') for c in df.columns]

    if 'budgeted' not in df.columns or 'actual' not in df.columns:
        console.print("[red]Error:[/red] Sheet must have 'Budgeted' and 'Actual' columns.")
        raise SystemExit(1)

    df['variance'] = df['budgeted'] - df['actual']

    summary = df.groupby('category').agg(
        budgeted=('budgeted', 'sum'),
        actual=('actual', 'sum'),
        variance=('variance', 'sum'),
    ).reset_index()

    table = Table(title="Budget Summary", show_header=True, header_style="bold cyan")
    table.add_column("Category", style="bold")
    table.add_column("Budgeted",  justify="right")
    table.add_column("Actual",    justify="right")
    table.add_column("Variance",  justify="right")

    for _, row in summary.iterrows():
        var_style = "green" if row['variance'] >= 0 else "red"
        table.add_row(
            row['category'],
            f"${row['budgeted']:,.2f}",
            f"${row['actual']:,.2f}",
            f"[{var_style}]${row['variance']:,.2f}[/{var_style}]",
        )

    # Totals row
    table.add_section()
    table.add_row(
        "[bold]TOTAL[/bold]",
        f"[bold]${summary['budgeted'].sum():,.2f}[/bold]",
        f"[bold]${summary['actual'].sum():,.2f}[/bold]",
        f"[bold]${summary['variance'].sum():,.2f}[/bold]",
    )

    console.print(table)


if __name__ == '__main__':
    main()
