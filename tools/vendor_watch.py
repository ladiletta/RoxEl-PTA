#!/usr/bin/env python3
"""
vendor_watch.py — periodic "is our stack still the right one?" prompt.

Every service this project leans on is free *today*. Free tiers change, and a
volunteer board is exactly the kind of owner who finds out via a surprise bill
or a dead form. So the check is scheduled rather than reactive.

The bias is deliberately toward **staying put**. Migration costs a volunteer
their evenings, and "slightly better" is never worth that. This tool doesn't
recommend anything — it tells you when a review is due and asks the specific
questions whose answers would justify moving. The answers go in
README -> Appendix: Technical Alternatives.

Usage:
    blam alternatives            # status + the questions to answer
    blam alternatives --notice   # one line if overdue, silence otherwise
"""

import re
import sys
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    import click
except ImportError:
    print("Run: pip install -r tools/requirements.txt", file=sys.stderr)
    sys.exit(1)

from lib.console import console, header, ok, warn, info

REPO_ROOT   = Path(__file__).resolve().parent.parent
README_PATH = REPO_ROOT / "README.md"

# Board years turn over in summer, so reviewing every 6 months lands one check
# just before handoff and one mid-year.
REVIEW_INTERVAL_DAYS = 182

MARKER = re.compile(r"<!--\s*vendor-watch:last-reviewed\s+(\d{4}-\d{2}-\d{2})\s*-->")

# The questions worth asking. Each is a thing that would actually change the
# decision — not "is there something newer", but "did our reason stop holding".
WATCH_ITEMS = [
    ("Hosting — Netlify",
     "Still free for a static site at our traffic, with build minutes to spare?",
     "Cloudflare Pages, GitHub Pages, Vercel"),
    ("Contact form — Netlify Forms",
     "Still enough free submissions/month, and is spam actually being caught?",
     "Formspree, Tally, an embedded Google Form"),
    ("Calendar — Google Calendar",
     "Public-calendar API access still free and key-based?",
     "Hand-maintained events in stores.js; a published .ics feed"),
    ("Payments — GiveBacks",
     "Fees still acceptable, and is the CSV export still available?",
     "Zeffy (free for nonprofits), PayPal, Stripe"),
    ("Sign-ups — SignUpGenius",
     "Free tier still usable without ads getting obnoxious?",
     "Google Forms, Google Sheets"),
    ("Email — Brevo (not yet adopted)",
     "Still ~300/day free? Worth adopting at all yet?",
     "MailerLite, Buttondown, plain Gmail"),
    ("Framework — Svelte + Vite",
     "Does this site still need a framework, or would plain HTML be a kinder handoff?",
     "Astro, 11ty, hand-written HTML"),
    ("Tooling — Python venv",
     "Is venv setup blocking board members in practice?",
     "uv, single-file scripts with inline deps"),
]


def last_reviewed(readme: Path = README_PATH) -> date | None:
    """Date from the vendor-watch marker in the README, if present."""
    if not readme.exists():
        return None
    match = MARKER.search(readme.read_text())
    if not match:
        return None
    try:
        return datetime.strptime(match.group(1), "%Y-%m-%d").date()
    except ValueError:
        return None


def days_since_review(today: date | None = None, readme: Path = README_PATH) -> int | None:
    reviewed = last_reviewed(readme)
    if reviewed is None:
        return None
    return ((today or date.today()) - reviewed).days


def is_due(today: date | None = None, readme: Path = README_PATH) -> bool:
    """Never reviewed counts as due."""
    days = days_since_review(today, readme)
    return days is None or days >= REVIEW_INTERVAL_DAYS


@click.command()
@click.option("--notice", is_flag=True,
              help="Print one line only if a review is overdue, then exit quietly")
def main(notice: bool):
    """Report whether a technical-alternatives review is due."""
    days = days_since_review()
    due = is_due()

    if notice:
        if due:
            age = "never" if days is None else f"{days} days ago"
            console.print(
                f"[yellow]![/yellow] Stack review is due (last: {age}). "
                "Run [bold]blam alternatives[/bold] when you have a moment."
            )
        return

    header("Technical Alternatives — Vendor Watch",
           "Reviewed every ~6 months. The default answer is 'change nothing'.")

    if days is None:
        warn("No review recorded yet in README → Appendix: Technical Alternatives.")
    elif due:
        warn(f"Last reviewed {days} days ago — a review is due.")
    else:
        ok(f"Last reviewed {days} days ago. Next due in {REVIEW_INTERVAL_DAYS - days} days.")
        info("Nothing to do. Re-run after the next due date.")
        return

    console.print()
    console.print("[bold]Answer these. Anything still true means leave it alone.[/bold]")
    console.print()
    for name, question, alternatives in WATCH_ITEMS:
        console.print(f"  [bold gold1]{name}[/bold gold1]")
        console.print(f"    {question}")
        console.print(f"    [dim]if not: {alternatives}[/dim]")
        console.print()

    console.print("[bold]If something did change[/bold], write the case up in "
                  "README → Appendix: Technical Alternatives:")
    console.print("  [dim]• what specifically changed, with a date and a source[/dim]")
    console.print("  [dim]• what it costs us to stay vs. to move (in volunteer hours, not just dollars)[/dim]")
    console.print("  [dim]• the migration steps, concretely enough that someone could follow them[/dim]")
    console.print("  [dim]• a recommendation — including 'not yet', which is usually right[/dim]")
    console.print()
    console.print("[dim]Then update the last-reviewed marker in that appendix.[/dim]")
    console.print()


if __name__ == "__main__":
    main()
