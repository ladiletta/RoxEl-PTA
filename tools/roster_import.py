#!/usr/bin/env python3
"""
roster_import.py — Import and normalize a PTA member roster.

Usage:
    python tools/roster_import.py --input members.csv --output members_clean.csv
    python tools/roster_import.py --input members.xlsx --output members_clean.csv
"""

import sys
import csv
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

# Map common messy column names → canonical names
COLUMN_ALIASES = {
    'first name': 'first_name',
    'firstname': 'first_name',
    'last name': 'last_name',
    'lastname': 'last_name',
    'email address': 'email',
    'e-mail': 'email',
    'phone number': 'phone',
    'cell': 'phone',
    'child name': 'student_name',
    'student': 'student_name',
    'grade': 'grade',
    'homeroom': 'homeroom',
}

REQUIRED_COLUMNS = ['first_name', 'last_name', 'email']


def normalize_columns(df: 'pd.DataFrame') -> 'pd.DataFrame':
    df.columns = [c.strip().lower() for c in df.columns]
    df.rename(columns=COLUMN_ALIASES, inplace=True)
    return df


def validate(df: 'pd.DataFrame') -> list[str]:
    issues = []
    for col in REQUIRED_COLUMNS:
        if col not in df.columns:
            issues.append(f"Missing required column: '{col}'")
    if 'email' in df.columns:
        bad = df[~df['email'].str.contains(r'@', na=True)]
        if not bad.empty:
            issues.append(f"{len(bad)} row(s) have invalid email addresses")
    return issues


@click.command()
@click.option('--input',  '-i', 'input_path',  required=True, type=click.Path(exists=True), help='Input CSV or XLSX file')
@click.option('--output', '-o', 'output_path', required=True, type=click.Path(), help='Output CSV file path')
@click.option('--dry-run', is_flag=True, help='Preview without writing')
def main(input_path: str, output_path: str, dry_run: bool) -> None:
    """Import and normalize a PTA member roster."""
    path = Path(input_path)

    console.print(f"[bold]Reading[/bold] {path.name} …")
    if path.suffix.lower() == '.xlsx':
        df = pd.read_excel(path)
    else:
        df = pd.read_csv(path)

    df = normalize_columns(df)
    df = df.drop_duplicates(subset='email', keep='first')
    df = df.sort_values(['last_name', 'first_name'])

    issues = validate(df)
    if issues:
        for issue in issues:
            console.print(f"  [yellow]⚠[/yellow] {issue}")
    else:
        console.print("  [green]✓[/green] Validation passed")

    # Preview
    table = Table(show_header=True, header_style="bold cyan")
    for col in df.columns[:6]:
        table.add_column(col)
    for _, row in df.head(5).iterrows():
        table.add_row(*[str(row.get(c, '')) for c in df.columns[:6]])
    console.print(table)
    console.print(f"  [dim]{len(df)} total rows[/dim]")

    if not dry_run:
        df.to_csv(output_path, index=False)
        console.print(f"[green]Saved[/green] → {output_path}")
    else:
        console.print("[dim]Dry run — file not written.[/dim]")


if __name__ == '__main__':
    main()
