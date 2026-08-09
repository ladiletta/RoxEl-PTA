#!/usr/bin/env python3
"""
og_image.py — the picture that shows up when someone texts a link to the site.

A link with no `og:image` previews in iMessage as a bare grey bubble with a
line of text. With one, it becomes a full-width card with the tiger on it. That
difference is most of whether a parent taps the link a room parent sent them,
so the image is part of the site, not decoration.

The output is committed to `static/og-image.png` and served as a static asset.
It is *not* generated during the Netlify build — the board's deploy shouldn't
depend on Python at all. Regenerate it only when the branding changes.

Drawn with Pillow rather than reportlab because social scrapers need a raster
image, and reportlab's PNG backend needs `rlPyCairo`, which needs a system
cairo install and does not build cleanly on a stock Mac. Pillow is already here
as a reportlab dependency, so this costs nothing new. The tiger's geometry is
shared with the printable QR card — see tools/lib/mascot.py.

Usage:
    blam tools og                      # regenerate static/og-image.png
    blam tools og --out /tmp/card.png  # somewhere else
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    import click
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("Run: pip install -r tools/requirements.txt", file=sys.stderr)
    sys.exit(1)

from lib import mascot
from lib.console import header, info, kv_table, ok

REPO_ROOT   = Path(__file__).resolve().parent.parent
DEFAULT_OUT = REPO_ROOT / "static" / "og-image.png"

# 1200x630 is the size every scraper documents, and the ratio iMessage,
# Facebook, and Slack all crop to without cutting anything off.
WIDTH, HEIGHT = 1200, 630

# Pillow doesn't anti-alias shape edges, so everything is drawn at this
# multiple and scaled down at the end. The tiger has diagonal ears; without
# this they come out visibly jagged.
SUPERSAMPLE = 4

NAVY  = "#123C61"
GOLD  = "#FBDE40"
WHITE = "#FFFFFF"
PALE  = "#C7D6E4"

TITLE    = "Roxboro Elementary PTA"
SUBTITLE = "Cleveland Heights, OH"
TAGLINE  = "Calendar · Volunteer · Dues · Contact"

# Tried in order. The last resort is Pillow's built-in bitmap font, which is
# ugly but never crashes the tool on a machine with unusual fonts.
FONT_CANDIDATES = (
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
    "/Library/Fonts/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
)


def load_font(size: int):
    """Best available bold sans at `size`, or Pillow's default."""
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def draw_tiger(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float) -> None:
    """
    The mascot as Pillow shapes — the raster adapter over `lib.mascot`.

    Pillow's y axis points down and the shared geometry is y-up, so every
    point is flipped here. That flip is the whole reason this is an adapter
    and not a second copy of the drawing.
    """
    stroke = max(int(r * mascot.STROKE), 1)

    def to_px(x, y):
        return (cx + x * r, cy - y * r)

    for kind, geom, fill, line in mascot.tiger_shapes():
        fill_hex = mascot.HEX[fill] if fill else None
        line_hex = mascot.HEX[line] if line else None
        if kind == "ellipse":
            ex, ey, rx, ry = geom
            px, py = to_px(ex, ey)
            box = [px - rx * r, py - ry * r, px + rx * r, py + ry * r]
            draw.ellipse(box, fill=fill_hex, outline=line_hex, width=stroke)
        else:
            points = [to_px(px, py) for px, py in geom]
            draw.polygon(points, fill=fill_hex, outline=line_hex, width=stroke)


def fit_font(draw: ImageDraw.ImageDraw, text: str, max_width: float, size: int):
    """
    Largest font at or below `size` that fits `text` into `max_width`.

    Hardcoding a point size means the longest line silently runs off the edge
    of the card — and nobody sees that until it's already in a text thread.
    """
    while size > 8:
        font = load_font(size)
        if draw.textlength(text, font=font) <= max_width:
            return font
        size -= 2
    return load_font(size)


def build_image() -> Image.Image:
    """The finished 1200x630 card."""
    scale = SUPERSAMPLE
    img = Image.new("RGB", (WIDTH * scale, HEIGHT * scale), NAVY)
    draw = ImageDraw.Draw(img)

    # Gold bar across the bottom — the site's accent, so the card reads as the
    # same thing as the page it opens.
    draw.rectangle([0, (HEIGHT - 16) * scale, WIDTH * scale, HEIGHT * scale],
                   fill=GOLD)

    # The mascot is drawn in navy on gold, so it needs a light ground: on the
    # navy field its outlines, stripes and nose simply vanish. The disc is the
    # same device the printed QR card uses to seat it.
    tiger_cx, tiger_cy, disc_r = 285, 300, 205
    draw.ellipse(
        [(tiger_cx - disc_r) * scale, (tiger_cy - disc_r) * scale,
         (tiger_cx + disc_r) * scale, (tiger_cy + disc_r) * scale],
        fill=WHITE,
    )
    draw_tiger(draw, tiger_cx * scale, tiger_cy * scale, disc_r * 0.78 * scale)

    text_x  = 545 * scale
    avail   = (WIDTH - 545 - 55) * scale
    title_f = fit_font(draw, TITLE, avail, 60 * scale)

    draw.text((text_x, 208 * scale), TITLE,   font=title_f, fill=WHITE)
    draw.text((text_x, 292 * scale), SUBTITLE,
              font=fit_font(draw, SUBTITLE, avail, 36 * scale), fill=GOLD)
    draw.text((text_x, 358 * scale), TAGLINE,
              font=fit_font(draw, TAGLINE, avail, 28 * scale), fill=PALE)

    return img.resize((WIDTH, HEIGHT), Image.LANCZOS)


@click.command()
@click.option("--out", "out", type=click.Path(path_type=Path), default=DEFAULT_OUT,
              help=f"Where to write (default: {DEFAULT_OUT.relative_to(REPO_ROOT)})")
def main(out: Path):
    """Regenerate the social share image used by og:image."""
    header("Social Share Image", "the card iMessage shows when the site is texted")

    out.parent.mkdir(parents=True, exist_ok=True)
    build_image().save(out, "PNG", optimize=True)

    kv_table([
        ("Size", f"{WIDTH} x {HEIGHT}"),
        ("File", f"{out.stat().st_size / 1024:.0f} KB"),
    ])
    ok(f"Wrote {out}")
    info("Commit it — index.html points og:image at this file. Previews are "
         "cached hard by Apple and Facebook, so a change can take a while to "
         "show up in an existing thread.")


if __name__ == "__main__":
    main()
