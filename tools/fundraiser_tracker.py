#!/usr/bin/env python3
"""
fundraiser_tracker.py — Track fundraiser progress vs. goal.

Works great with a GiveBacks CSV export or any CSV/Excel with a donation
amount column. Prints a live progress summary with a visual progress bar,
top donors (anonymized), and goal milestones.

Usage:
    # Track from a GiveBacks export
    python tools/fundraiser_tracker.py --input data/rat_donations.csv --goal 15000

    # Override the amount column name
    python tools/fundraiser_tracker.py --input data/donations.xlsx --goal 15000 --amount-col "Donation Amount"

    # Anonymize donor names in output
    python tools/fundraiser_tracker.py --input data/rat_donations.csv --goal 15000 --anonymize

    # Set a stretch-goal milestone (e.g., $18k = whole-school party)
    python tools/fundraiser_tracker.py --input data/rat_donations.csv --goal 15000 --stretch 18000 --stretch-label "Winter Party"

CSV/Excel expected columns (any of these work):
    Amount, Donation Amount, Total, amount, Net Amount, Gross Amount
    Donor, First Name, Name, Student Name (for top-donor list)
    Date, Timestamp (for time series)
"""

import sys
from pathlib import Path
from typing import Optional

try:
    import click
    import pandas as pd
    from rich.console import Console
    from rich.table import Table
    from rich.progress import Progress, BarColumn, TextColumn
    from rich.panel import Panel
    from rich.text import Text
except ImportError:
    print("Run: pip install -r tools/requirements.txt", file=sys.stderr)
    sys.exit(1)

console = Console()

# Canonical amount column candidates (tried in order)
AMOUNT_CANDIDATES = [
    "amount", "donation amount", "total", "net amount",
    "gross amount", "pledgeamount", "payment",
]

# Canonical donor name candidates
DONOR_CANDIDATES = [
    "donor", "name", "first name", "student name", "full name", "guardian name",
]

# Canonical date candidates
DATE_CANDIDATES = ["date", "timestamp", "posted on", "created at"]


def _find_col(df: "pd.DataFrame", candidates: list[str]) -> Optional[str]:
    """Return the first matching column name (case-insensitive)."""
    lower_cols = {c.lower(): c for c in df.columns}
    for cand in candidates:
        if cand.lower() in lower_cols:
            return lower_cols[cand.lower()]
    return None


def _anonymize(name: str) -> str:
    """Return 'J. Smith' style from 'John Smith'."""
    parts = str(name).strip().split()
    if len(parts) >= 2:
        return f"{parts[0][0]}. {parts[-1]}"
    return str(name)[:2] + "***"


def _progress_bar(pct: float, width: int = 40) -> str:
    """ASCII progress bar."""
    filled = int(pct / 100 * width)
    bar = "█" * filled + "░" * (width - filled)
    return f"[{bar}] {pct:.1f}%"


@click.command()
@click.option("--input",        "-i", "input_path",  required=True, type=click.Path(exists=True))
@click.option("--goal",         "-g", type=float,  required=True, help="Fundraising goal in dollars")
@click.option("--stretch",      "-s", type=float,  default=None,  help="Stretch goal amount")
@click.option("--stretch-label",      type=str,    default="Stretch Goal", help="Name for the stretch goal milestone")
@click.option("--amount-col",         type=str,    default=None,  help="Column name for donation amounts")
@click.option("--anonymize",    is_flag=True,      help="Anonymize donor names in output")
@click.option("--top-n",        type=int,          default=10,    help="Show top N donors (default 10)")
@click.option("--platform-fee", type=float,        default=0.0,   help="Platform fee % (e.g. 2.75 for GiveBacks)")
@click.option("--sheet",        type=str,          default=0,     help="Sheet name or index for Excel files")
def main(
    input_path: str, goal: float, stretch: float, stretch_label: str,
    amount_col: str, anonymize: bool, top_n: int, platform_fee: float, sheet,
):
    """Track fundraiser progress against a goal. Great for Read-a-Thon updates."""
    path = Path(input_path)
    console.print(f"[bold]Loading[/bold] {path.name} …\n")

    if path.suffix.lower() in (".xlsx", ".xls"):
        df = pd.read_excel(path, sheet_name=sheet)
    else:
        df = pd.read_csv(path)

    # Normalize column names
    df.columns = [c.strip() for c in df.columns]

    # ── Find amount column ──
    amt_col = amount_col or _find_col(df, AMOUNT_CANDIDATES)
    if not amt_col:
        console.print(f"[red]Error:[/red] Could not find an amount column. Try --amount-col 'Your Column Name'")
        console.print(f"  Available columns: {list(df.columns)}")
        raise SystemExit(1)

    df[amt_col] = pd.to_numeric(
        df[amt_col].astype(str).str.replace(r'[\$,\s]', '', regex=True),
        errors='coerce'
    ).fillna(0)

    # Drop refunds / negative amounts for the total
    positive = df[df[amt_col] > 0]
    total_gross  = positive[amt_col].sum()
    fee_amount   = total_gross * (platform_fee / 100)
    total_net    = total_gross - fee_amount
    num_donations = len(positive)

    pct_goal    = min(100.0, total_gross / goal * 100) if goal > 0 else 0.0
    remaining   = max(0, goal - total_gross)

    # ── Header panel ──
    console.print(Panel.fit(
        f"[bold cyan]Fundraiser Progress Report[/bold cyan]\n"
        f"[dim]{path.name}[/dim]",
        border_style="cyan"
    ))
    console.print()

    # ── Summary table ──
    summary = Table(show_header=False, box=None, padding=(0, 2))
    summary.add_column("", style="bold")
    summary.add_column("", justify="right")

    summary.add_row("Total Donations",  f"[bold green]${total_gross:,.2f}[/bold green]")
    if platform_fee > 0:
        summary.add_row(f"  Platform Fee ({platform_fee}%)", f"[dim red]-${fee_amount:,.2f}[/dim red]")
        summary.add_row("  Net Raised",    f"[bold]${total_net:,.2f}[/bold]")
    summary.add_row("# of Donations",   str(num_donations))
    if num_donations > 0:
        summary.add_row("Average Gift",  f"${total_gross / num_donations:,.2f}")
    summary.add_row("Goal",             f"${goal:,.2f}")
    summary.add_row("Remaining to Goal", f"[{'green' if remaining == 0 else 'yellow'}]${remaining:,.2f}[/]")

    console.print(summary)
    console.print()

    # ── Progress bar ──
    bar_text = _progress_bar(pct_goal)
    color = "green" if pct_goal >= 100 else "yellow" if pct_goal >= 70 else "red"
    console.print(f"  [{color}]{bar_text}[/{color}]  [dim]of ${goal:,.0f} goal[/dim]")
    console.print()

    # ── Stretch goal ──
    if stretch:
        pct_stretch  = min(100.0, total_gross / stretch * 100)
        stretch_rem  = max(0, stretch - total_gross)
        console.print(
            f"  [cyan]Stretch Goal ({stretch_label}):[/cyan] ${stretch:,.0f}  "
            f"[dim]— ${stretch_rem:,.0f} to go[/dim]"
        )
        console.print(f"  {_progress_bar(pct_stretch)}")
        console.print()

    # ── Top donors ──
    donor_col = _find_col(df, DONOR_CANDIDATES)
    if donor_col:
        top = (positive.groupby(donor_col)[amt_col]
               .sum()
               .sort_values(ascending=False)
               .head(top_n)
               .reset_index())

        top_table = Table(title=f"Top {top_n} Donors", show_header=True, header_style="bold cyan")
        top_table.add_column("Rank", justify="right", width=5)
        top_table.add_column("Donor")
        top_table.add_column("Amount", justify="right")

        for i, row in top.iterrows():
            name = _anonymize(str(row[donor_col])) if anonymize else str(row[donor_col])
            top_table.add_row(str(i + 1), name, f"${row[amt_col]:,.2f}")

        console.print(top_table)
        console.print()

    # ── Time series (if date column found) ──
    date_col = _find_col(df, DATE_CANDIDATES)
    if date_col:
        positive = positive.copy()
        positive["_date"] = pd.to_datetime(positive[date_col], errors="coerce")
        daily = (positive.dropna(subset=["_date"])
                 .groupby(positive["_date"].dt.date)[amt_col]
                 .sum()
                 .sort_index())

        if len(daily) > 0:
            trend_table = Table(title="Daily Totals", show_header=True, header_style="bold")
            trend_table.add_column("Date")
            trend_table.add_column("Day Total", justify="right")
            trend_table.add_column("Running Total", justify="right")

            running = 0
            for date, day_total in daily.items():
                running += day_total
                trend_table.add_row(str(date), f"${day_total:,.2f}", f"${running:,.2f}")

            console.print(trend_table)

    console.print(f"\n[dim]Run date: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}[/dim]")


if __name__ == "__main__":
    main()
