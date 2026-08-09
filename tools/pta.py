#!/usr/bin/env python3
"""
pta.py — every PTA tool behind one command.

You don't have to remember six filenames. Run `blam tools` to see what's
available, then run the one you want:

    blam tools                              # the menu
    blam tools pdf --input data/budget.pdf  # run a tool

Everything here also works as a plain script if you prefer
(`python tools/pdf_extract.py …`); this is just a friendlier front door.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    import click
except ImportError:
    print("Run: pip install -r tools/requirements.txt", file=sys.stderr)
    sys.exit(1)

from lib.console import console

# name → (module, one-line description, example). Adding a tool means adding
# a row here and a section to the README's "Using the Python Tools".
TOOLS = {
    "pdf": (
        "pdf_extract",
        "Turn a PDF (district letter, budget, bylaws) into readable text or tables",
        "blam tools pdf --input data/budget.pdf --tables",
    ),
    "minutes": (
        "minutes_generator",
        "Turn meeting notes in YAML into a formatted Word document",
        "blam tools minutes --template",
    ),
    "fundraiser": (
        "fundraiser_tracker",
        "Track a fundraiser against its goal from a GiveBacks/CSV export",
        "blam tools fundraiser --input data/donations.csv --goal 15000",
    ),
    "roster": (
        "roster_import",
        "Clean and validate a member or volunteer roster",
        "blam tools roster -i data/signups.csv -o data/roster_clean.csv",
    ),
    "budget": (
        "budget_report",
        "Summarize a budget spreadsheet by category",
        "blam tools budget --input data/budget.xlsx",
    ),
    "sheets": (
        "sheets_pull",
        "Download a Google Sheet (e.g. Form responses) as a CSV",
        "blam tools sheets --sheet-id 1AbC…xyz --out data/rsvps.csv",
    ),
    "vendors": (
        "vendor_contacts",
        "Read/write vendor contacts in a Google Sheet (bootstrap PTA 'DB')",
        "blam tools vendors list",
    ),
    "qr": (
        "qr_poster",
        "Printable QR card that subscribes a phone to the PTA calendar",
        "blam tools qr --format svg",
    ),
    "og": (
        "og_image",
        "Regenerate the share image texted links show (static/og-image.png)",
        "blam tools og",
    ),
    "shots": (
        "screenshot",
        "Screenshot every page of the website (same as `blam shots`)",
        "blam shots --viewport both",
    ),
    "privacy": (
        "privacy_audit",
        "Check the built site for emails/phones that shouldn't be public",
        "blam privacy",
    ),
    "alternatives": (
        "vendor_watch",
        "Is our free-tier stack still the right one? (review every ~6 months)",
        "blam alternatives",
    ),
}


def show_menu() -> None:
    console.print()
    console.print("[bold cyan]PTA Tools[/bold cyan]")
    # \[ escapes the bracket — rich would otherwise read [options] as markup.
    console.print("[dim]Run one with:  blam tools <name> \\[options][/dim]")
    console.print()

    width = max(len(name) for name in TOOLS)
    for name, (_, description, example) in TOOLS.items():
        console.print(f"  [bold gold1]{name.ljust(width)}[/bold gold1]  {description}")
        console.print(f"  {' ' * width}  [dim]{example}[/dim]")
        console.print()

    console.print("[dim]Add --help to any tool for its full options.[/dim]")
    console.print()


@click.command(context_settings={
    "ignore_unknown_options": True,
    "allow_extra_args": True,
    "help_option_names": [],       # --help belongs to the sub-tool, not to this menu
})
@click.argument("tool", required=False)
@click.argument("args", nargs=-1, type=click.UNPROCESSED)
def main(tool: str | None, args: tuple[str, ...]):
    """List the PTA tools, or run one of them."""
    if not tool:
        show_menu()
        return

    if tool not in TOOLS:
        console.print(f"[red]✗[/red] No tool called '{tool}'.")
        console.print(f"  [dim]Available: {', '.join(TOOLS)}[/dim]")
        console.print("  [dim]Run `blam tools` with nothing after it for the full menu.[/dim]")
        raise SystemExit(1)

    module_name = TOOLS[tool][0]
    module = __import__(module_name)

    # Hand off to the tool's own click command, with argv rewritten so its
    # --help and error messages read naturally.
    sys.argv = [f"tools/{module_name}.py", *args]
    module.main()


if __name__ == "__main__":
    main()
