"""
mascot.py — the Roxboro tiger, as geometry rather than as a picture.

The site draws the mascot with the 🐯 emoji, which doesn't travel: reportlab
has no colour-emoji font, so a PDF renders it as a hollow box. And rather than
embed the district's own tiger — whose licensing we don't own and whose
resolution we can't control — this is the PTA's own, in our gold and navy.

It's described here as plain coordinates, in one unit-sized space, because two
different tools draw it with two different libraries: the printable QR card
(reportlab, y-up, vector) and the social share image (Pillow, y-down, raster).
Written twice it would drift, and the two tigers would slowly stop matching.
Written once, both renderers stay honest.

Coordinates are in a **y-up** space centred on (0, 0), where the face is
roughly one unit in radius. Renderers scale and flip as needed — see
`tools/qr_poster.py` and `tools/og_image.py` for the two adapters.

Drawn deliberately bold and simple. This gets photocopied by a school office
and scanned off a fridge door, and fine detail is the first casualty of both.
"""

# Palette names, resolved by each renderer to its own colour type. Matches the
# brand tokens in src/styles/app.css.
GOLD  = "gold"
NAVY  = "navy"
WHITE = "white"

HEX = {
    GOLD:  "#FBDE40",
    NAVY:  "#123C61",
    WHITE: "#FFFFFF",
}

# Stroke width, in the same unit space as the coordinates. Kept thin on
# purpose: renderers centre a stroke on its path, so a heavy one eats a narrow
# shape from both sides and turns the ears into bare outlines.
STROKE = 0.038

# The face is an ellipse, and details that ignore it hang off the silhouette.
FACE_RX, FACE_RY = 1.02, 0.95


def face_top(x: float, inset: float = 0.04) -> float:
    """
    The y of the face outline at `x`, pulled `inset` inside it.

    Stripes were originally given a flat top, which reads fine in the middle
    and pokes out past the head towards the temples.
    """
    ratio = min(abs(x) / FACE_RX, 1.0)
    return FACE_RY * (1.0 - ratio ** 2) ** 0.5 - inset


# How big the navy inner ear is relative to the outer one. At 0.5 the inner
# ear swallows the gold and each ear reads as a hollow outline rather than as
# an ear; this leaves a gold rim thick enough to survive being shrunk to
# thumbnail size.
INNER_EAR = 0.36


def _ear(side: float) -> list:
    """One ear: a pointed gold triangle with a smaller navy one inside it."""
    bx = side * 0.58
    outer = [
        (bx - side * 0.26, 0.52),
        (bx + side * 0.30, 0.58),
        (bx + side * 0.10, 1.18),
    ]
    # Derived from the outer ear rather than positioned by hand, so reshaping
    # the ear can't leave the inner one stranded off-centre.
    ox = sum(p[0] for p in outer) / 3.0
    oy = sum(p[1] for p in outer) / 3.0
    inner = [
        (ox + (x - ox) * INNER_EAR, oy + (y - oy) * INNER_EAR + 0.04)
        for x, y in outer
    ]
    return [
        ("polygon", outer, GOLD, NAVY),
        ("polygon", inner, NAVY, None),
    ]


def _stripes(side: float) -> list:
    """
    Forehead stripes — the detail that reads as 'tiger' at flyer size.

    Each one starts on the face outline rather than at a shared flat height,
    so the outer stripes follow the curve of the head instead of overhanging
    it near the temples.
    """
    out = []
    for offset, length, width in ((0.13, 0.42, 0.10), (0.44, 0.30, 0.09)):
        x = side * offset
        top = min(face_top(x), face_top(x + side * width))
        out.append(("polygon", [
            (x, top),
            (x + side * width, top),
            (x + side * (width + 0.09), top - length),
            (x + side * 0.09, top - length),
        ], NAVY, None))
    return out


def _cheek_bars(side: float) -> list:
    """Short bars reading as whiskers where they cross the face outline."""
    return [
        ("polygon", [
            (side * 0.58, dy),
            (side * 0.94, dy + 0.03),
            (side * 0.94, dy - 0.04),
            (side * 0.58, dy - 0.07),
        ], NAVY, None)
        for dy in (0.02, -0.16)
    ]


def _eye(side: float) -> list:
    """Angled outward, which reads as a cat rather than a cub."""
    ex, ey = side * 0.38, 0.16
    return [("polygon", [
        (ex - side * 0.17, ey + 0.10),
        (ex + side * 0.15, ey + 0.17),
        (ex + side * 0.15, ey - 0.09),
        (ex - side * 0.17, ey - 0.09),
    ], NAVY, None)]


def tiger_shapes() -> list:
    """
    The whole mascot, in draw order (back to front).

    Each shape is a tuple:
        ("ellipse", (cx, cy, rx, ry), fill, stroke)
        ("polygon", [(x, y), …],      fill, stroke)

    `fill` and `stroke` are palette names from HEX, or None for no stroke.
    """
    shapes: list = []

    # Ears first, so the face covers their base.
    for side in (-1.0, 1.0):
        shapes += _ear(side)

    # Face: a touch wider than tall.
    shapes.append(("ellipse", (0.0, 0.0, FACE_RX, FACE_RY), GOLD, NAVY))

    # Cheek tufts break the outline so it isn't a plain circle. Kept close to
    # the head — pushed out further they stop reading as fur and start reading
    # as arrows stuck to the sides of the face.
    for side in (-1.0, 1.0):
        shapes.append(("polygon", [
            (side * 0.70, 0.08),
            (side * 1.06, -0.12),
            (side * 0.72, -0.32),
        ], GOLD, NAVY))

    for side in (-1.0, 1.0):
        shapes += _stripes(side)
    for side in (-1.0, 1.0):
        shapes += _cheek_bars(side)
    for side in (-1.0, 1.0):
        shapes += _eye(side)

    # Muzzle: two small lobes, not one big teddy-bear oval.
    for side in (-1.0, 1.0):
        shapes.append(("ellipse", (side * 0.20, -0.42, 0.28, 0.22), WHITE, None))

    # Nose, then the line down to the mouth.
    shapes.append(("polygon", [
        (-0.16, -0.20), (0.16, -0.20), (0.0, -0.38),
    ], NAVY, None))
    shapes.append(("polygon", [
        (-0.035, -0.34), (0.035, -0.34), (0.035, -0.52), (-0.035, -0.52),
    ], NAVY, None))

    return shapes
