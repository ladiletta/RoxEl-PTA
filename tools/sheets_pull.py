#!/usr/bin/env python3
"""
sheets_pull.py — Download a Google Sheet as a CSV you can actually work with.

This is the missing half of the "Form → Sheet → tool" pattern in the README's
Integration Policy (Pattern 3). A Google Form collects RSVPs, sign-ups, or
survey answers into a Sheet; this pulls that Sheet down so another tool can
process it — no copy-pasting, no database.

Sign in as the PTA's Google account, not your own, so the next board keeps
access. (README -> "Whose Account? The PTA's, Not an Individual's")

Usage:
    # The sheet id is the long string in its URL:
    # docs.google.com/spreadsheets/d/<THIS PART>/edit
    python tools/sheets_pull.py --sheet-id 1AbC…xyz --out data/rsvps.csv

    # A specific tab, and a specific range
    python tools/sheets_pull.py --sheet-id 1AbC…xyz --tab "Form Responses 1"
    python tools/sheets_pull.py --sheet-id 1AbC…xyz --range "A1:F200"

    # See what tabs a sheet has
    python tools/sheets_pull.py --sheet-id 1AbC…xyz --list-tabs

Then chain it:
    python tools/roster_import.py -i data/rsvps.csv -o data/roster_clean.csv
"""

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    import click
except ImportError:
    print("Run: pip install -r tools/requirements.txt", file=sys.stderr)
    sys.exit(1)

from lib.console import header, ok, warn, info, die, kv_table


def _api_error_hint(exc) -> str:
    """Translate the usual Google API failures into something actionable."""
    text = str(exc)
    if "404" in text:
        return ("That sheet id wasn't found. Check the id in the URL, and make sure\n"
                "  the sheet is owned by (or shared with) the account you signed in as.")
    if "403" in text:
        return ("Signed in, but not allowed to read that sheet. Share it with the PTA\n"
                "  account, or re-run after signing in as an account that can open it.")
    return "Check the sheet id and your network connection."


@click.command()
@click.option("--sheet-id", required=True,
              help="From the sheet URL: docs.google.com/spreadsheets/d/<sheet-id>/edit")
@click.option("--tab", default=None,
              help="Tab name (default: the first tab)")
@click.option("--range", "cell_range", default=None,
              help="Cell range like A1:F200 (default: the whole tab)")
@click.option("--out", "-o", "out_path", default=None, type=click.Path(),
              help="Where to write the CSV (default: data/<tab>.csv)")
@click.option("--list-tabs", is_flag=True, help="Just list the sheet's tabs and exit")
def main(sheet_id: str, tab: str | None, cell_range: str | None,
         out_path: str | None, list_tabs: bool):
    """Pull a Google Sheet down to CSV."""
    header("Google Sheets Pull", sheet_id)

    # Imported here, not at module load, so --help works with no credentials.
    from lib.google import sheets_service

    try:
        service = sheets_service()
        sheets = service.spreadsheets()

        meta = sheets.get(spreadsheetId=sheet_id).execute()
        title = meta.get("properties", {}).get("title", "(untitled)")
        tabs = [s["properties"]["title"] for s in meta.get("sheets", [])]

        if list_tabs:
            info(f"{title} has {len(tabs)} tab(s):")
            for name in tabs:
                info(f"  • {name}")
            return

        if tab and tab not in tabs:
            die(f"No tab named '{tab}' in this sheet.",
                hint=f"Available tabs: {', '.join(tabs)}")

        target_tab = tab or (tabs[0] if tabs else None)
        if not target_tab:
            die("That spreadsheet has no tabs to read.")

        a1 = f"'{target_tab}'!{cell_range}" if cell_range else f"'{target_tab}'"
        rows = sheets.values().get(
            spreadsheetId=sheet_id, range=a1
        ).execute().get("values", [])

    except SystemExit:
        raise
    except Exception as exc:                              # noqa: BLE001 — surface, don't traceback
        die(f"Couldn't read that sheet: {type(exc).__name__}", hint=_api_error_hint(exc))

    if not rows:
        warn("That range is empty — nothing to write.")
        return

    # Google omits trailing empty cells, so rows come back ragged; pad them or
    # the CSV columns won't line up.
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]

    target = Path(out_path) if out_path else Path("data") / f"{target_tab.replace(' ', '_')}.csv"
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "w", newline="") as f:
        csv.writer(f).writerows(rows)

    kv_table([
        ("Spreadsheet", title),
        ("Tab",         target_tab),
        ("Rows",        str(len(rows) - 1) + " (excluding header)"),
        ("Columns",     str(width)),
    ])
    ok(f"Wrote {target}")
    info("Next: python tools/roster_import.py -i "
         f"{target} -o data/roster_clean.csv")


if __name__ == "__main__":
    main()
