#!/usr/bin/env python3
"""
privacy_audit.py — fail the build if private data reaches the public bundle.

This site has no backend, so the browser receives everything it might ever
render. Keeping personal data out of it is therefore a discipline, and
disciplines decay: someone pastes a real email into stores.js to "just get it
working," and eighteen months later it's still deployed and being scraped.

So the guarantee is enforced instead of remembered. This scans what Netlify
would actually publish (dist/) for contact details, and exits non-zero on
anything not explicitly allowlisted with a written reason.

Usage:
    blam privacy                 # build must already exist
    blam preflight               # runs this automatically, after the build

Allowlist: tools/privacy_allowlist.txt — one value per line, `value # reason`.
Nothing is allowlisted silently; every entry states why it's acceptable.
"""

import re
import sys
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    import click
except ImportError:
    print("Run: pip install -r tools/requirements.txt", file=sys.stderr)
    sys.exit(1)

from lib.console import console, header, ok, warn, info, die

REPO_ROOT      = Path(__file__).resolve().parent.parent
DIST_DIR       = REPO_ROOT / "dist"
ALLOWLIST_PATH = Path(__file__).resolve().parent / "privacy_allowlist.txt"

# What we refuse to publish. Each is (label, compiled pattern).
PATTERNS = [
    ("email address", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    # No leading \b: it would fail against the "(" of "(216) 555-0123" and the
    # match would start mid-number, producing a partial string nobody could
    # sensibly allowlist.
    ("phone number",  re.compile(r"(?:\+?1[-. ])?(?:\(\d{3}\)\s*|\d{3}[-. ])\d{3}[-. ]\d{4}")),
    ("street address", re.compile(r"\b\d{1,5}\s+[A-Z][a-z]+\s+(?:St|Street|Ave|Avenue|Rd|Road|Blvd|Lane|Ln|Dr|Drive)\b")),
]

# Only text-ish build output is worth scanning; images can't leak a string.
SCAN_SUFFIXES = {".js", ".css", ".html", ".json", ".txt", ".xml", ".map", ".svg"}


def load_allowlist(path: Path = ALLOWLIST_PATH) -> set[str]:
    """Allowed literal values, lowercased. Comments and blanks ignored."""
    allowed: set[str] = set()
    if not path.exists():
        return allowed
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        value = line.split("#", 1)[0].strip()
        if value:
            allowed.add(value.lower())
    return allowed


def scan_text(text: str, allowed: set[str]) -> list[tuple[str, str]]:
    """
    Return (label, value) for every disallowed match in `text`.

    Scans the percent-decoded text as well as the raw text. A URL carries an
    address as `roxelpta%40gmail.com`, which the email pattern sails straight
    past. Nothing in the build does that today — the calendar subscribe links
    encode in the browser, not at build time — but a hardcoded link that did
    would have shipped an address past a gate that reported all clear.

    Reporting the *decoded* value is what lets an allowlist entry stay written
    the way a human would write it.
    """
    variants = [text]
    decoded = unquote(text)
    if decoded != text:
        variants.append(decoded)

    findings: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for source in variants:
        for label, pattern in PATTERNS:
            for match in pattern.findall(source):
                finding = (label, match)
                if match.lower() in allowed or finding in seen:
                    continue
                seen.add(finding)
                findings.append(finding)
    return findings


def scan_dir(directory: Path, allowed: set[str]) -> dict[str, list[tuple[str, str]]]:
    """Findings per file, for every scannable file under `directory`."""
    results: dict[str, list[tuple[str, str]]] = {}
    for path in sorted(directory.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SCAN_SUFFIXES:
            continue
        try:
            text = path.read_text(errors="ignore")
        except OSError:
            continue
        found = scan_text(text, allowed)
        if found:
            # De-duplicate: one bundled address appears many times.
            results[str(path.relative_to(directory))] = sorted(set(found))
    return results


@click.command()
@click.option("--dist", "dist_dir", default=None, type=click.Path(),
              help="Directory to scan (default: dist/)")
@click.option("--quiet", is_flag=True, help="Only print on failure")
def main(dist_dir: str | None, quiet: bool):
    """Fail if the built site contains contact details that shouldn't be public."""
    target = Path(dist_dir) if dist_dir else DIST_DIR

    if not quiet:
        header("Privacy Audit", f"scanning {target}")

    if not target.exists():
        die(f"No build to scan at {target}.",
            hint="Run `blam build` first, or `blam preflight` which does both.")

    allowed  = load_allowlist()
    findings = scan_dir(target, allowed)

    if not findings:
        if not quiet:
            ok(f"No contact details in the published build.")
            info(f"{len(allowed)} value(s) allowlisted in {ALLOWLIST_PATH.name}")
        return

    console.print()
    for filename, items in findings.items():
        console.print(f"  [red]✗[/red] [bold]{filename}[/bold]")
        for label, value in items:
            console.print(f"      {label}: [yellow]{value}[/yellow]")
    console.print()

    total = sum(len(v) for v in findings.values())
    die(
        f"{total} piece(s) of contact data would be published.",
        hint=(
            "This site ships everything the browser might render, so anything\n"
            "  here is public. Either remove it from the source (see\n"
            "  README -> Protecting Emails and Privacy), or if it is genuinely\n"
            "  meant to be public, add it to tools/privacy_allowlist.txt with a\n"
            "  reason."
        ),
    )


if __name__ == "__main__":
    main()
