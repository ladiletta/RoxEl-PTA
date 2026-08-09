#!/usr/bin/env python3
"""
vendor_contacts.py — a Google Sheet as a small writable vendor directory.

Not to be confused with vendor_watch.py (which reviews our own free-tier
tech stack — a totally different meaning of "vendor"). This one is the
literal thing: caterers, printers, photographers, DJs, whoever the board
hires for events — with enough contact info that next year's board doesn't
have to reconstruct it from old email threads.

Why a Sheet instead of a real database: see README -> Integration Policy
("No New Infrastructure Rule") and Pattern 3. A Sheet the board can also
open by hand, edit from a phone, or hand off with zero setup beats a
database only this tool can read — it's the bootstrap "DB" this project is
allowed to have.

This is the one tool in tools/ with write access to PTA data instead of
just reporting on it — see SPREADSHEET_WRITE_SCOPES in lib/google.py. Rows
are never hard-deleted; "removing" a vendor sets Status to Inactive so the
history (who we used to use, and their info) isn't lost.

Usage:
    blam tools vendors list
    blam tools vendors list --category catering
    blam tools vendors list --all                    # include inactive

    blam tools vendors add --name "Rosie's Bakery" --category catering \\
        --contact "Rosie Alvarez" --email rosie@example.com --phone 555-0100

    blam tools vendors update 3 --phone 555-0199
    blam tools vendors deactivate 3

Needs VENDOR_SHEET_ID in .env (or --sheet-id) — see README -> Environment
Variables. First run against an empty sheet writes the header row for you.
"""

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    import click
    from rich.table import Table
except ImportError:
    print("Run: pip install -r tools/requirements.txt", file=sys.stderr)
    sys.exit(1)

from lib.config import get_env
from lib.console import console, header, ok, warn, info, die

HEADER_ROW = [
    "Name", "Category", "Contact Name", "Email", "Phone",
    "Website", "Notes", "Status", "Last Updated",
]
FIELD_KEYS = [
    "name", "category", "contact_name", "email", "phone",
    "website", "notes", "status",
]
STATUS_ACTIVE = "Active"
STATUS_INACTIVE = "Inactive"


def _api_error_hint(exc) -> str:
    text = str(exc)
    if "404" in text:
        return ("That sheet id wasn't found. Check VENDOR_SHEET_ID (or --sheet-id), and\n"
                 "  make sure the sheet is owned by (or shared with) the account you\n"
                 "  signed in as.")
    if "403" in text:
        return ("Signed in, but not allowed to write to that sheet. Share it with the\n"
                 "  PTA account as an Editor, or re-run after signing in as an account\n"
                 "  that can.")
    return "Check the sheet id and your network connection."


def pad_row(row: list[str]) -> list[str]:
    """Google omits trailing empty cells, so rows come back ragged."""
    width = len(HEADER_ROW)
    return (row + [""] * width)[:width]


def matches(row: list[str], category: str | None, show_all: bool) -> bool:
    """Whether a data row (already padded to HEADER_ROW width) survives the
    --category / --all filters used by `vendors list`."""
    status = row[7]
    if not show_all and status.strip().lower() == STATUS_INACTIVE.lower():
        return False
    if category and category.lower() not in row[1].lower():
        return False
    return True


def apply_updates(row: list[str], fields: dict) -> list[str]:
    """A padded data row with any non-None fields overwritten, and Last
    Updated bumped to today. `fields` keys match FIELD_KEYS."""
    updated = list(pad_row(row))
    for i, key in enumerate(FIELD_KEYS):
        value = fields.get(key)
        if value is not None:
            updated[i] = value
    updated[8] = date.today().isoformat()
    return updated


def _sheet_id(sheet_id: str | None) -> str:
    sheet_id = sheet_id or get_env("VENDOR_SHEET_ID")
    if not sheet_id:
        die("No sheet to work with.",
            hint="Pass --sheet-id, or set VENDOR_SHEET_ID in .env — see README -> "
                 "Environment Variables.")
    return sheet_id


def _first_tab(sheets, sheet_id: str) -> str:
    meta = sheets.get(spreadsheetId=sheet_id).execute()
    tabs = meta.get("sheets", [])
    if not tabs:
        die("That spreadsheet has no tabs.")
    return tabs[0]["properties"]["title"]


def _read_rows(sheets, sheet_id: str, tab: str) -> list[list[str]]:
    values = sheets.values().get(
        spreadsheetId=sheet_id, range=f"'{tab}'"
    ).execute().get("values", [])
    return [pad_row(r) for r in values]


def _ensure_header(sheets, sheet_id: str, tab: str, rows: list[list[str]]) -> list[list[str]]:
    """Bootstrap an empty sheet with the header row the first time it's used."""
    if rows:
        return rows
    sheets.values().update(
        spreadsheetId=sheet_id, range=f"'{tab}'!A1",
        valueInputOption="USER_ENTERED", body={"values": [HEADER_ROW]},
    ).execute()
    info(f"Sheet was empty — wrote the header row: {', '.join(HEADER_ROW)}")
    return [HEADER_ROW]


def _open(sheet_id_opt):
    """Authorized spreadsheets client + resolved sheet id + its first tab."""
    from lib.google import sheets_service, SPREADSHEET_WRITE_SCOPES
    sheet_id = _sheet_id(sheet_id_opt)
    sheets = sheets_service(SPREADSHEET_WRITE_SCOPES).spreadsheets()
    tab = _first_tab(sheets, sheet_id)
    return sheets, sheet_id, tab


@click.group()
def main():
    """Read/write vendor contacts stored in a Google Sheet — a bootstrap PTA 'DB'."""


@main.command("list")
@click.option("--sheet-id", default=None, help="Overrides VENDOR_SHEET_ID from .env")
@click.option("--category", default=None, help="Filter by category (case-insensitive substring)")
@click.option("--all", "show_all", is_flag=True, help="Include inactive vendors")
def list_cmd(sheet_id, category, show_all):
    """List vendor contacts."""
    header("Vendor Contacts")
    try:
        sheets, sid, tab = _open(sheet_id)
        rows = _ensure_header(sheets, sid, tab, _read_rows(sheets, sid, tab))
    except SystemExit:
        raise
    except Exception as exc:                              # noqa: BLE001 — surface, don't traceback
        die(f"Couldn't read that sheet: {type(exc).__name__}", hint=_api_error_hint(exc))

    shown = [(i, row) for i, row in enumerate(rows[1:], start=1)
             if matches(row, category, show_all)]

    if not shown:
        warn("No vendors match that filter." if category or not show_all
             else "No vendors yet — add one with `blam tools vendors add`.")
        return

    table = Table(show_header=True, header_style="bold cyan")
    for col in ["#", "Name", "Category", "Contact", "Email", "Phone", "Status"]:
        table.add_column(col)
    for i, row in shown:
        name, category_, contact, email, phone, _website, _notes, status, _updated = row
        table.add_row(str(i), name, category_, contact, email, phone, status or STATUS_ACTIVE)
    console.print(table)
    console.print()
    info(f"{len(shown)} shown. Row numbers are for `vendors update <#>` / "
         "`vendors deactivate <#>`.")


@main.command("add")
@click.option("--sheet-id", default=None, help="Overrides VENDOR_SHEET_ID from .env")
@click.option("--name", required=True)
@click.option("--category", default="")
@click.option("--contact", "contact_name", default="")
@click.option("--email", default="")
@click.option("--phone", default="")
@click.option("--website", default="")
@click.option("--notes", default="")
def add_cmd(sheet_id, name, category, contact_name, email, phone, website, notes):
    """Add a new vendor."""
    header("Vendor Contacts — Add")
    row = [name, category, contact_name, email, phone, website, notes,
           STATUS_ACTIVE, date.today().isoformat()]
    try:
        sheets, sid, tab = _open(sheet_id)
        _ensure_header(sheets, sid, tab, _read_rows(sheets, sid, tab))
        sheets.values().append(
            spreadsheetId=sid, range=f"'{tab}'!A1",
            valueInputOption="USER_ENTERED", insertDataOption="INSERT_ROWS",
            body={"values": [row]},
        ).execute()
    except SystemExit:
        raise
    except Exception as exc:                              # noqa: BLE001
        die(f"Couldn't write to that sheet: {type(exc).__name__}", hint=_api_error_hint(exc))
    ok(f"Added {name!r}.")


@main.command("update")
@click.argument("row_number", type=int)
@click.option("--sheet-id", default=None, help="Overrides VENDOR_SHEET_ID from .env")
@click.option("--name", default=None)
@click.option("--category", default=None)
@click.option("--contact", "contact_name", default=None)
@click.option("--email", default=None)
@click.option("--phone", default=None)
@click.option("--website", default=None)
@click.option("--notes", default=None)
@click.option("--status", default=None, type=click.Choice([STATUS_ACTIVE, STATUS_INACTIVE]))
def update_cmd(row_number, sheet_id, **fields):
    """Change one or more fields on an existing vendor. Row numbers come from `vendors list`."""
    header("Vendor Contacts — Update")
    try:
        sheets, sid, tab = _open(sheet_id)
        rows = _ensure_header(sheets, sid, tab, _read_rows(sheets, sid, tab))
        data = rows[1:]
        if row_number < 1 or row_number > len(data):
            die(f"No vendor at row {row_number}.",
                hint=f"Run `blam tools vendors list` — valid rows are 1-{len(data)}.")
        updated_row = apply_updates(data[row_number - 1], fields)
        sheet_row = row_number + 1  # +1 to skip the header row
        sheets.values().update(
            spreadsheetId=sid, range=f"'{tab}'!A{sheet_row}:I{sheet_row}",
            valueInputOption="USER_ENTERED", body={"values": [updated_row]},
        ).execute()
    except SystemExit:
        raise
    except Exception as exc:                              # noqa: BLE001
        die(f"Couldn't write to that sheet: {type(exc).__name__}", hint=_api_error_hint(exc))
    ok(f"Updated row {row_number}.")


@main.command("deactivate")
@click.argument("row_number", type=int)
@click.option("--sheet-id", default=None, help="Overrides VENDOR_SHEET_ID from .env")
@click.pass_context
def deactivate_cmd(ctx, row_number, sheet_id):
    """Mark a vendor Inactive without deleting their history."""
    ctx.invoke(update_cmd, row_number=row_number, sheet_id=sheet_id, status=STATUS_INACTIVE)


if __name__ == "__main__":
    main()
