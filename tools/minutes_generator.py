#!/usr/bin/env python3
"""
minutes_generator.py — Generate formatted PTA meeting minutes as a .docx file.

Reads a YAML input file and produces a Word document matching the Roxboro
Elementary PTA minutes format. Reduces the Recording Secretary's formatting
burden to near-zero.

Usage:
    python tools/minutes_generator.py --input data/minutes_2026-03-12.yaml
    python tools/minutes_generator.py --input data/minutes_2026-03-12.yaml --output docs/minutes_2026-03-12.docx
    python tools/minutes_generator.py --template   # print a blank YAML template to stdout

YAML format:
    date: "2026-03-12"
    start_time: "6:34 PM"
    end_time: "7:30 PM"
    mode: "In-Person"          # or "Remote" or "Hybrid"
    location: "Roxboro Elementary School"
    recorder: "Laura Adiletta"
    attendance_in_person: 14
    attendance_online: 8
    staff_present: 1
    quorum: true
    board:
      president: "Naomi Dinga"
      vice_president: "Emily Fox"
      treasurer: "Ashley Sparks"
      communications_secretary: "Eric Steigenwald"
      recording_secretary: "Laura Adiletta"
      council_delegate: "Matt Schoenberg"
    items:
      - title: "Call to Order"
        body: |
          Meeting called to order at 6:34 PM. Quorum established.
          Motion by Naomi Dinga to approve previous meeting minutes; seconded and approved.
      - title: "Principal's Report"
        body: |
          Testing underway. Principal announced retirement at year end.
      - title: "Treasurer's Report"
        action: "Motion by Ashley to note the financial report; seconded and approved."
        body: |
          Budget vs. actuals presented. Bank balance: $24,816. YTD net: $5,931.
    motions:
      - text: "Approve up to $600 for Black History Month storytelling assembly."
        moved_by: "Naomi Dinga"
        seconded: true
        result: "Approved unanimously. None oppose."
    adjournment:
      moved_by: "Naomi Dinga"
      end_time: "7:30 PM"
      vote: "Approved unanimously."
"""

import sys
import textwrap
from pathlib import Path
from datetime import datetime

TEMPLATE_YAML = """\
# PTA Meeting Minutes YAML Template
# ----------------------------------
# Run: python tools/minutes_generator.py --input THIS_FILE.yaml

date: "YYYY-MM-DD"
start_time: "6:30 PM"
end_time: "7:30 PM"
mode: "In-Person"             # In-Person | Remote | Hybrid
location: "Roxboro Elementary School"
recorder: "YOUR NAME"
attendance_in_person: 0
attendance_online: 0
staff_present: 0
quorum: true

board:
  president: ""
  vice_president: ""
  treasurer: ""
  communications_secretary: ""
  recording_secretary: ""
  council_delegate: ""

items:
  - title: "Call to Order"
    body: |
      Meeting called to order at X:XX PM. Quorum established.
      Motion to approve previous meeting minutes; seconded and approved.

  - title: "Principal's Report"
    body: |
      [Principal's remarks]

  - title: "Treasurer's Report"
    body: |
      [Financial update, budget vs. actuals, bank balance]

  - title: "Calendar & Upcoming Events"
    body: |
      [Event announcements and planning updates]

  - title: "Committee Reports"
    body: |
      [Garden Club, Diversity Committee, Fundraising, etc.]

motions:
  - text: "[Motion text]"
    moved_by: "[Name]"
    seconded: true
    result: "Approved unanimously. None oppose."

adjournment:
  moved_by: "[Name]"
  end_time: "X:XX PM"
  vote: "Approved unanimously."
"""

try:
    import click
    import yaml
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from rich.console import Console
except ImportError:
    print("Run: pip install -r tools/requirements.txt", file=sys.stderr)
    sys.exit(1)

console = Console()

SCHOOL_NAME    = "Roxboro Elementary School PTA"
SCHOOL_ADDRESS = "3060 Dorchester Rd · Cleveland Heights, OH 44118"
BRAND_BLUE     = RGBColor(0x1B, 0x4F, 0x72)
BRAND_GOLD     = RGBColor(0xF3, 0x9C, 0x12)


def _style_heading(para, text: str, level: int = 1, color: RGBColor = BRAND_BLUE):
    """Add text to a paragraph with heading styling."""
    run = para.add_run(text)
    run.bold = True
    run.font.color.rgb = color
    run.font.size = Pt(14 if level == 1 else 12 if level == 2 else 11)


def _fmt_date(date_str: str) -> str:
    """Format YYYY-MM-DD → 'Thursday, March 12, 2026'."""
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").strftime("%A, %B %-d, %Y")
    except ValueError:
        return date_str


def build_document(data: dict) -> Document:
    doc = Document()

    # ── Page margins ──
    for section in doc.sections:
        section.top_margin    = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin   = Inches(1.25)
        section.right_margin  = Inches(1.25)

    # ── Header: school name ──
    title_para = doc.add_paragraph()
    title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title_para.add_run(SCHOOL_NAME)
    title_run.bold = True
    title_run.font.size = Pt(16)
    title_run.font.color.rgb = BRAND_BLUE

    sub_para = doc.add_paragraph()
    sub_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub_run = sub_para.add_run("Meeting Minutes")
    sub_run.font.size = Pt(12)
    sub_run.font.color.rgb = BRAND_GOLD
    sub_run.bold = True

    doc.add_paragraph()  # spacer

    # ── Meeting metadata table ──
    meta_table = doc.add_table(rows=0, cols=2)
    meta_table.style = "Table Grid"

    def add_meta(label: str, value: str):
        row = meta_table.add_row()
        row.cells[0].text = label
        row.cells[1].text = value or "—"
        row.cells[0].paragraphs[0].runs[0].bold = True

    date_str = data.get("date", "")
    add_meta("Date",       _fmt_date(date_str))
    add_meta("Time",       f"{data.get('start_time', '')} – {data.get('end_time', '')}")
    add_meta("Location",   f"{data.get('location', '')} ({data.get('mode', 'In-Person')})")
    add_meta("Recorded by", data.get("recorder", ""))

    in_person = data.get("attendance_in_person", 0)
    online    = data.get("attendance_online", 0)
    if online:
        add_meta("Attendance", f"{in_person} in-person, {online} online")
    else:
        add_meta("Attendance", str(in_person))
    add_meta("Staff Present", str(data.get("staff_present", 0)))
    add_meta("Quorum",         "Yes" if data.get("quorum", True) else "No")

    doc.add_paragraph()  # spacer

    # ── Board roster ──
    board = data.get("board", {})
    if board:
        board_heading = doc.add_paragraph()
        _style_heading(board_heading, "PTA Board and Roles", level=2)

        board_labels = {
            "president":                "President",
            "vice_president":           "Vice President",
            "treasurer":                "Treasurer",
            "communications_secretary": "Communications Secretary",
            "recording_secretary":      "Recording Secretary",
            "council_delegate":         "PTA Council Delegate",
        }
        for key, label in board_labels.items():
            if board.get(key):
                p = doc.add_paragraph(style="List Bullet")
                p.add_run(f"{label}: ").bold = True
                p.add_run(board[key])

        doc.add_paragraph()

    # ── Agenda items ──
    items = data.get("items", [])
    if items:
        items_heading = doc.add_paragraph()
        _style_heading(items_heading, "Items of Business", level=1)

    for item in items:
        # Sub-heading
        item_heading = doc.add_paragraph()
        _style_heading(item_heading, item.get("title", ""), level=2)

        body = item.get("body", "").strip()
        if body:
            for line in body.split("\n"):
                line = line.strip()
                if line:
                    doc.add_paragraph(line)

        action = item.get("action", "")
        if action:
            action_para = doc.add_paragraph()
            run = action_para.add_run(f"ACTION: {action}")
            run.bold = True
            run.font.color.rgb = BRAND_GOLD

        doc.add_paragraph()

    # ── Motions summary ──
    motions = data.get("motions", [])
    if motions:
        motion_heading = doc.add_paragraph()
        _style_heading(motion_heading, "Motions", level=1)

        for m in motions:
            p = doc.add_paragraph(style="List Bullet")
            p.add_run("Motion: ").bold = True
            p.add_run(m.get("text", ""))
            if m.get("moved_by"):
                p.add_run(f"  Moved by: {m['moved_by']}.")
            if m.get("seconded"):
                p.add_run("  Seconded.")
            result_text = m.get("result", "")
            if result_text:
                result_run = p.add_run(f"  Result: {result_text}")
                result_run.bold = True

        doc.add_paragraph()

    # ── Adjournment ──
    adj = data.get("adjournment", {})
    if adj:
        adj_heading = doc.add_paragraph()
        _style_heading(adj_heading, "Adjournment", level=2)

        adj_p = doc.add_paragraph()
        adj_text = f"Motion to adjourn"
        if adj.get("moved_by"):
            adj_text += f" by {adj['moved_by']}"
        adj_text += "; seconded and approved."
        if adj.get("vote"):
            adj_text += f" {adj['vote']}"
        if adj.get("end_time"):
            adj_text += f"  Meeting adjourned at {adj['end_time']}."
        adj_p.add_run(adj_text)

    doc.add_paragraph()

    # ── Signature block ──
    doc.add_paragraph()
    sig_table = doc.add_table(rows=3, cols=2)
    sig_table.rows[0].cells[0].text = "Submitted by:"
    sig_table.rows[0].cells[1].text = "Approved by:"
    sig_table.rows[1].cells[0].text = data.get("recorder", "Recording Secretary")
    sig_table.rows[1].cells[1].text = data.get("board", {}).get("president", "President")
    sig_table.rows[2].cells[0].text = "Recording Secretary"
    sig_table.rows[2].cells[1].text = "President"

    for row in sig_table.rows:
        for cell in row.cells:
            for para in cell.paragraphs:
                for run in para.runs:
                    run.font.size = Pt(10)

    return doc


@click.command()
@click.option("--input",  "-i", "input_path",  type=click.Path(exists=True), help="YAML input file")
@click.option("--output", "-o", "output_path", type=click.Path(),             help="Output .docx file (default: same dir as input)")
@click.option("--template", is_flag=True, help="Print a blank YAML template to stdout and exit")
def main(input_path: str, output_path: str, template: bool):
    """Generate formatted PTA meeting minutes from a YAML file."""

    if template:
        print(TEMPLATE_YAML)
        return

    if not input_path:
        console.print("[red]Error:[/red] --input is required (or use --template to print a starter YAML).")
        raise SystemExit(1)

    inp = Path(input_path)
    console.print(f"[bold]Reading[/bold] {inp.name} …")

    with inp.open() as f:
        data = yaml.safe_load(f)

    doc = build_document(data)

    if not output_path:
        output_path = inp.with_suffix(".docx")

    out = Path(output_path)
    doc.save(out)
    console.print(f"[green]✓ Saved[/green] → {out}")
    console.print(f"  [dim]Date: {data.get('date', '?')}  |  Recorder: {data.get('recorder', '?')}[/dim]")


if __name__ == "__main__":
    main()
