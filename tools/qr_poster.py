#!/usr/bin/env python3
"""
qr_poster.py — a printable "scan to add our calendar" card.

The website already offers subscribe buttons (src/lib/subscribe.js), but the
family most likely to miss an event is the one that isn't on the website. That
family gets a paper flyer in a backpack, so the QR code belongs on paper.

It encodes the same public Google Calendar feed the site links to, so scanning
subscribes a phone to a live feed — events the board adds later appear on their
own, with nothing to re-print.

Deliberately no new dependency: reportlab is already here for PDF generation
and ships a QR widget. PNG output is *not* offered because reportlab's raster
backend needs rlPyCairo, which we'd have to add; PDF prints and SVG scales, so
neither is missed.

The card never prints the feed URL as text — a feed URL is not something anyone
wants to read off a flyer, and a QR code is squares rather than a harvestable
string. (The calendar id is the PTA's shared inbox, which the board decided on
2026-08-09 is fine to publish; see README -> Protecting Emails and Privacy.)

The tiger sits in the middle of the code. That works because a QR code carries
enough redundancy to lose a chunk of itself and still read — see LOGO_FRACTION
and LEVEL_WITH_LOGO below for the budget those two settings share.

Usage:
    blam tools qr                                  # data/calendar_qr.pdf
    blam tools qr --format svg                     # vector, for a designer
    blam tools qr --no-logo                        # plain code, no mascot
    blam tools qr --out flyer.pdf --title "Roxboro PTA"
    blam tools qr --url https://roxboropta.org     # QR any other URL
"""

import sys
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    import click
    from reportlab.graphics import renderPDF, renderSVG
    from reportlab.graphics.barcode import qr
    from reportlab.graphics.shapes import (
        Circle, Drawing, Ellipse, Group, Polygon, Rect, String,
    )
    from reportlab.lib.colors import HexColor, white
except ImportError:
    print("Run: pip install -r tools/requirements.txt", file=sys.stderr)
    sys.exit(1)

from lib import mascot
from lib.config import require_env
from lib.console import header, info, kv_table, ok

REPO_ROOT = Path(__file__).resolve().parent.parent

# Matches the site's brand tokens in src/styles/app.css.
NAVY  = HexColor("#123C61")
MUTED = HexColor("#6B778C")
GOLD  = HexColor("#FBDE40")

# The mascot's palette names, resolved to reportlab colours.
COLORS = {name: HexColor(value) for name, value in mascot.HEX.items()}

# Points. 288x360 is a quarter-letter card — four to a printed page.
CARD_W, CARD_H = 288.0, 360.0
QR_SIZE        = 190.0

FORMATS = ("pdf", "svg")

# A QR code carries redundant data, so a logo can sit on top of it. The budget
# is set by the error-correction level: "M" recovers ~15% of the code, "H" ~30%.
# We pay for "H" (a slightly denser code) only when something is covering it.
LEVEL_WITH_LOGO    = "H"
LEVEL_WITHOUT_LOGO = "M"

# Medallion diameter as a fraction of the QR's width. 0.30 covers ~7% of the
# code's area — comfortably inside the ~30% "H" budget, with room left for a
# creased flyer and a bad camera angle. Push much past ~0.35 and scanning starts
# failing in exactly the conditions you can't test from a desk.
LOGO_FRACTION = 0.30


def ics_url(calendar_id: str) -> str:
    """
    The public iCal feed Google serves for a public calendar.

    Mirrors icsUrl() in src/lib/subscribe.js — the site and the flyer must
    encode the same URL, or a scanned QR silently subscribes nobody. A test
    pins the two against the same fixture.
    """
    return (
        "https://calendar.google.com/calendar/ical/"
        f"{quote(calendar_id.strip(), safe='')}/public/basic.ics"
    )


def tiger_head(cx: float, cy: float, r: float) -> Group:
    """
    The mascot as reportlab shapes — the vector adapter over `lib.mascot`.

    reportlab's coordinate space is already y-up, so this only scales and
    translates. The geometry itself lives in one place so the print tiger and
    the social-image tiger can't drift apart; see tools/lib/mascot.py.
    """
    g = Group()
    stroke = max(r * mascot.STROKE, 0.6)

    for kind, geom, fill, line in mascot.tiger_shapes():
        fill_color = COLORS[fill] if fill else None
        opts = {
            "fillColor": fill_color,
            "strokeColor": COLORS[line] if line else None,
            "strokeWidth": stroke,
        }
        if kind == "ellipse":
            ex, ey, rx, ry = geom
            g.add(Ellipse(cx + ex * r, cy + ey * r, rx * r, ry * r, **opts))
        else:
            points = []
            for px, py in geom:
                points += [cx + px * r, cy + py * r]
            g.add(Polygon(points, **opts))
    return g


def brand_medallion(cx: float, cy: float, diameter: float) -> Group:
    """
    The mascot mark that sits in the middle of the code.

    The white ring is not decoration. It's the quiet zone that stops a scanner
    reading the medallion's own edge as data.
    """
    g = Group()
    r = diameter / 2
    g.add(Circle(cx, cy, r * 1.14, fillColor=white, strokeColor=None))
    g.add(tiger_head(cx, cy, r * 0.78))
    return g


def build_card(url: str, title: str, caption: str, logo: bool = True) -> Drawing:
    """The printable card as a single Drawing, so PDF and SVG share a layout."""
    d = Drawing(CARD_W, CARD_H)
    d.add(Rect(0, 0, CARD_W, CARD_H, fillColor=white, strokeColor=NAVY, strokeWidth=2))
    # Gold bar across the top — the site's accent, so the flyer looks related.
    d.add(Rect(2, CARD_H - 14, CARD_W - 4, 12, fillColor=GOLD, strokeColor=None))

    d.add(String(CARD_W / 2, CARD_H - 46, title, textAnchor="middle",
                 fontName="Helvetica-Bold", fontSize=15, fillColor=NAVY))
    d.add(String(CARD_W / 2, CARD_H - 66, "Never miss an event", textAnchor="middle",
                 fontName="Helvetica", fontSize=12, fillColor=MUTED))

    widget = qr.QrCodeWidget(
        url,
        barLevel=LEVEL_WITH_LOGO if logo else LEVEL_WITHOUT_LOGO,
        barBorder=2,
        barFillColor=NAVY,   # brand navy scans like black; pure black doesn't
    )
    x0, y0, x1, y1 = widget.getBounds()
    scale_x = QR_SIZE / (x1 - x0)
    scale_y = QR_SIZE / (y1 - y0)
    qr_left   = (CARD_W - QR_SIZE) / 2
    qr_bottom = 96.0
    group = Group(widget)
    # QrCodeWidget has no settable width/height; place it with a transform.
    group.transform = (
        scale_x, 0, 0, scale_y,
        qr_left - x0 * scale_x,
        qr_bottom - y0 * scale_y,
    )
    d.add(group)

    # Drawn after the code, so it sits on top of it.
    if logo:
        d.add(brand_medallion(
            qr_left + QR_SIZE / 2,
            qr_bottom + QR_SIZE / 2,
            QR_SIZE * LOGO_FRACTION,
        ))

    d.add(String(CARD_W / 2, 68, caption, textAnchor="middle",
                 fontName="Helvetica-Bold", fontSize=11, fillColor=NAVY))
    d.add(String(CARD_W / 2, 50, "Point your camera at the code.", textAnchor="middle",
                 fontName="Helvetica", fontSize=10, fillColor=MUTED))
    d.add(String(CARD_W / 2, 30, "New events show up automatically.", textAnchor="middle",
                 fontName="Helvetica-Oblique", fontSize=9, fillColor=MUTED))
    return d


def write_card(drawing: Drawing, out_path: Path, fmt: str) -> None:
    """Render to disk in the requested format."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if fmt == "svg":
        renderSVG.drawToFile(drawing, str(out_path))
    else:
        renderPDF.drawToFile(drawing, str(out_path), "PTA Calendar")


@click.command()
@click.option("--out", "out", type=click.Path(path_type=Path), default=None,
              help="Where to write (default: data/calendar_qr.<format>)")
@click.option("--format", "fmt", type=click.Choice(FORMATS), default="pdf",
              help="pdf to print, svg to hand a designer")
@click.option("--url", "url", default=None,
              help="Encode this URL instead of the calendar feed")
@click.option("--title", "title", default="Roxboro Elementary PTA",
              help="Heading printed above the code")
@click.option("--caption", "caption", default="Scan to add every PTA event",
              help="Bold line printed below the code")
@click.option("--logo/--no-logo", "logo", default=True,
              help="Put the tiger in the middle of the code (default: yes)")
def main(out: Path | None, fmt: str, url: str | None, title: str, caption: str,
         logo: bool):
    """Generate a printable QR card that subscribes a phone to the PTA calendar."""
    header("Calendar QR", "a scan-to-subscribe card for printed flyers")

    if url:
        target = url
        source = "--url override"
    else:
        calendar_id = require_env(
            "VITE_GOOGLE_CALENDAR_ID",
            purpose="building the public calendar's subscribe link",
        )
        target = ics_url(calendar_id)
        source = "public Google Calendar feed"

    out_path = out or (REPO_ROOT / "data" / f"calendar_qr.{fmt}")
    write_card(build_card(target, title, caption, logo=logo), out_path, fmt)

    kv_table([
        ("Encodes", source),
        ("Format", fmt.upper()),
        ("Size", f"{CARD_W / 72:.1f} x {CARD_H / 72:.1f} in"),
        ("Center mark", "tiger" if logo else "none"),
        ("Error correction", LEVEL_WITH_LOGO if logo else LEVEL_WITHOUT_LOGO),
    ])
    ok(f"Wrote {out_path}")
    info("Print it, or drop it into a flyer. Scan it yourself before it goes home "
         "in a backpack — a wrong URL still makes a perfectly valid QR code.")


if __name__ == "__main__":
    main()
