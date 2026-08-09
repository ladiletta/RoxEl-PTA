"""
console.py — one terminal voice for every PTA tool.

These tools get run by board members, not just developers, so output should
read the same no matter which tool printed it: a titled panel at the top,
✓/! /✗ prefixes, and errors that say what to do next instead of dumping a
traceback.
"""

import sys

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
except ImportError:
    print("Run: pip install -r tools/requirements.txt", file=sys.stderr)
    sys.exit(1)

console = Console()
err_console = Console(stderr=True)


def header(title: str, subtitle: str = "") -> None:
    """Panel that opens a tool's output."""
    body = f"[bold cyan]{title}[/bold cyan]"
    if subtitle:
        body += f"\n[dim]{subtitle}[/dim]"
    console.print(Panel.fit(body, border_style="cyan"))
    console.print()


def ok(message: str) -> None:
    console.print(f"[green]✓[/green] {message}")


def warn(message: str) -> None:
    console.print(f"[yellow]![/yellow] {message}")


def info(message: str) -> None:
    console.print(f"[dim]{message}[/dim]")


def die(message: str, hint: str = "") -> None:
    """
    Fail the way a non-developer can act on: what went wrong, then what to do.
    Always prefer this over letting a traceback reach the board.
    """
    err_console.print(f"[red]✗[/red] {message}")
    if hint:
        err_console.print(f"  [dim]{hint}[/dim]")
    raise SystemExit(1)


def kv_table(rows: list[tuple[str, str]], title: str = "") -> None:
    """Two-column label/value summary — the shape most tools end with."""
    table = Table(show_header=False, box=None, padding=(0, 2), title=title or None)
    table.add_column("", style="bold")
    table.add_column("", justify="right")
    for label, value in rows:
        table.add_row(label, value)
    console.print(table)
    console.print()
