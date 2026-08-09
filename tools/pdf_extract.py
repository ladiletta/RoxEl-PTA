#!/usr/bin/env python3
"""
pdf_extract.py — Turn a PDF into something you (or Claude) can actually read.

PTA life arrives as PDFs: district letters, bank and budget statements, the
bylaws, insurance certificates, Ohio PTA forms. This pulls the text and tables
out so you can search them, paste them somewhere useful, or hand them to an AI
assistant that can't open a binary file.

Usage:
    # Whole document to Markdown, printed to the screen
    python tools/pdf_extract.py --input data/budget_2026.pdf

    # Save it next to the PDF as budget_2026.md
    python tools/pdf_extract.py --input data/budget_2026.pdf --out data/budget_2026.md

    # Just pages 3-7
    python tools/pdf_extract.py --input data/bylaws.pdf --pages 3-7

    # Also write every detected table as its own CSV (opens in Excel)
    python tools/pdf_extract.py --input data/statement.pdf --tables

    # Structured output, for feeding another script
    python tools/pdf_extract.py --input data/statement.pdf --format json
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    import click
    import pdfplumber
except ImportError:
    print("Run: pip install -r tools/requirements.txt", file=sys.stderr)
    sys.exit(1)

from lib.console import console, header, ok, warn, info, die


def parse_pages(spec: str | None, total: int) -> list[int]:
    """
    Turn "3", "3-7", or "1,4,9-11" into a list of 1-based page numbers,
    clamped to what the document actually has.
    """
    if not spec:
        return list(range(1, total + 1))

    pages: list[int] = []
    for chunk in spec.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "-" in chunk:
            start, _, end = chunk.partition("-")
            try:
                lo, hi = int(start), int(end)
            except ValueError:
                die(f"Couldn't read page range '{chunk}'.",
                    hint="Use a form like --pages 3, --pages 3-7, or --pages 1,4,9-11")
            pages.extend(range(lo, hi + 1))
        else:
            try:
                pages.append(int(chunk))
            except ValueError:
                die(f"Couldn't read page number '{chunk}'.",
                    hint="Use a form like --pages 3, --pages 3-7, or --pages 1,4,9-11")

    in_range = sorted({p for p in pages if 1 <= p <= total})
    if not in_range:
        die(f"No pages in range — this PDF has {total} page(s).")
    return in_range


def clean_text(text: str) -> str:
    """Collapse the ragged whitespace PDF extraction leaves behind."""
    if not text:
        return ""
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return "\n".join(line.rstrip() for line in text.splitlines()).strip()


def table_to_markdown(table: list[list]) -> str:
    """
    Render one extracted table as a GitHub-flavored Markdown table.

    pdfplumber hands back None for empty cells and often wraps a cell's text
    across lines; both would break the pipe layout, so they're normalized here.
    """
    rows = [[clean_cell(c) for c in row] for row in table if row]
    if not rows:
        return ""

    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]

    head, *body = rows
    lines = [
        "| " + " | ".join(head) + " |",
        "| " + " | ".join("---" for _ in head) + " |",
    ]
    lines += ["| " + " | ".join(r) + " |" for r in body]
    return "\n".join(lines)


def clean_cell(cell) -> str:
    """One table cell as a single pipe-safe line."""
    if cell is None:
        return ""
    return " ".join(str(cell).split()).replace("|", "\\|")


def extract(pdf_path: Path, pages: str | None, want_tables: bool) -> dict:
    """Pull text (and optionally tables) out of the selected pages."""
    result = {"source": pdf_path.name, "pages": []}

    with pdfplumber.open(pdf_path) as pdf:
        wanted = parse_pages(pages, len(pdf.pages))
        result["page_count"] = len(pdf.pages)
        result["pages_extracted"] = wanted

        for number in wanted:
            page = pdf.pages[number - 1]
            entry = {
                "page": number,
                "text": clean_text(page.extract_text() or ""),
                "tables": [],
            }
            if want_tables:
                for table in page.extract_tables() or []:
                    rows = [[clean_cell(c) for c in row] for row in table if row]
                    if rows:
                        entry["tables"].append(rows)
            result["pages"].append(entry)

    return result


def render_markdown(data: dict) -> str:
    parts = [f"# {data['source']}", ""]
    for entry in data["pages"]:
        parts.append(f"## Page {entry['page']}")
        parts.append("")
        if entry["text"]:
            parts.append(entry["text"])
            parts.append("")
        for i, table in enumerate(entry["tables"], 1):
            parts.append(f"**Table {entry['page']}.{i}**")
            parts.append("")
            parts.append(table_to_markdown(table))
            parts.append("")
        if not entry["text"] and not entry["tables"]:
            parts.append("*(no extractable text — this page may be a scan)*")
            parts.append("")
    return "\n".join(parts).strip() + "\n"


def render_text(data: dict) -> str:
    parts = []
    for entry in data["pages"]:
        parts.append(f"--- Page {entry['page']} ---")
        parts.append(entry["text"])
        parts.append("")
    return "\n".join(parts).strip() + "\n"


def write_table_csvs(data: dict, out_dir: Path, stem: str) -> list[Path]:
    """One CSV per detected table, named <stem>_p<page>_t<n>.csv."""
    import csv

    written = []
    for entry in data["pages"]:
        for i, table in enumerate(entry["tables"], 1):
            path = out_dir / f"{stem}_p{entry['page']}_t{i}.csv"
            with open(path, "w", newline="") as f:
                csv.writer(f).writerows(table)
            written.append(path)
    return written


@click.command()
@click.option("--input", "-i", "input_path", required=True,
              type=click.Path(exists=True, dir_okay=False),
              help="The PDF to read")
@click.option("--out", "-o", "out_path", default=None, type=click.Path(),
              help="Write here instead of printing to the screen")
@click.option("--format", "-f", "fmt", type=click.Choice(["md", "txt", "json"]),
              default="md", show_default=True)
@click.option("--pages", "-p", default=None,
              help="Which pages, e.g. 3 or 3-7 or 1,4,9-11 (default: all)")
@click.option("--tables", "want_tables", is_flag=True,
              help="Also detect tables, and save each as its own CSV")
def main(input_path: str, out_path: str | None, fmt: str,
         pages: str | None, want_tables: bool):
    """Extract readable text and tables from a PDF."""
    pdf_path = Path(input_path)
    header("PDF Extract", pdf_path.name)

    data = extract(pdf_path, pages, want_tables)
    info(f"{data['page_count']} page(s) in the document, "
         f"{len(data['pages_extracted'])} extracted")

    rendered = {
        "md":   render_markdown,
        "txt":  render_text,
        "json": lambda d: json.dumps(d, indent=2),
    }[fmt](data)

    if out_path:
        target = Path(out_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered)
        ok(f"Wrote {target}")
    else:
        console.print()
        console.print(rendered)

    if want_tables:
        table_count = sum(len(p["tables"]) for p in data["pages"])
        if table_count:
            out_dir = Path(out_path).parent if out_path else pdf_path.parent
            written = write_table_csvs(data, out_dir, pdf_path.stem)
            ok(f"Found {table_count} table(s) → {len(written)} CSV file(s) in {out_dir}/")
            for path in written:
                info(f"  {path.name}")
        else:
            warn("No tables detected. Ruled tables extract best; "
                 "columns separated only by spacing often don't.")

    empty = [p["page"] for p in data["pages"] if not p["text"] and not p["tables"]]
    if empty:
        warn(f"No text on page(s) {', '.join(map(str, empty))} — "
             "likely a scanned image. This tool can't read those (that needs OCR).")


if __name__ == "__main__":
    main()
