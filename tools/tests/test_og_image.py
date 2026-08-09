"""
Tests for og_image.py and the shared mascot geometry.

The social card fails in ways nobody notices from a terminal: text that runs
off the edge, an image the scrapers reject for being the wrong size, or an
`og:image` URL that isn't absolute and so resolves to nothing on Apple's
servers. Each of those still "works" locally and produces a broken preview in
a text thread, which is the only place it matters.
"""

import re
from pathlib import Path

import pytest
from click.testing import CliRunner
from PIL import Image

from lib import mascot
from og_image import HEIGHT, WIDTH, build_image, main

REPO_ROOT  = Path(__file__).resolve().parent.parent.parent
INDEX_HTML = REPO_ROOT / "index.html"
OG_PNG     = REPO_ROOT / "static" / "og-image.png"


class TestMascotGeometry:
    def test_every_shape_is_one_of_the_two_kinds_renderers_handle(self):
        """Both adapters switch on this; a third kind would silently vanish."""
        for kind, *_ in mascot.tiger_shapes():
            assert kind in ("ellipse", "polygon")

    def test_every_colour_resolves_in_the_palette(self):
        for _, _, fill, stroke in mascot.tiger_shapes():
            for colour in (fill, stroke):
                assert colour is None or colour in mascot.HEX

    def test_the_mascot_fits_inside_the_space_renderers_reserve(self):
        """
        Both adapters scale by a radius and assume the art stays near one unit.
        A stray coordinate would be clipped by the QR medallion's white disc
        rather than drawn.
        """
        for kind, geom, _, _ in mascot.tiger_shapes():
            points = [(geom[0], geom[1])] if kind == "ellipse" else geom
            for x, y in points:
                assert abs(x) <= 1.3 and abs(y) <= 1.3, (kind, x, y)

    def test_the_inner_ear_leaves_a_visible_gold_rim(self):
        """
        At 0.5 the inner ear swallows the gold and the ear reads as a hollow
        outline — which is exactly what it did before this was tuned.
        """
        assert 0.2 <= mascot.INNER_EAR <= 0.45

    def test_forehead_stripes_stay_inside_the_face(self):
        """A stripe with a flat top overhangs the head near the temples."""
        for x in (0.0, 0.3, 0.6, 0.9):
            assert mascot.face_top(x) < mascot.FACE_RY
        assert mascot.face_top(mascot.FACE_RX) == pytest.approx(-0.04)


class TestBuildImage:
    def test_is_exactly_the_size_every_scraper_documents(self):
        img = build_image()
        assert img.size == (WIDTH, HEIGHT) == (1200, 630)

    def test_is_not_a_blank_card(self):
        """Catches a layout that silently drew nothing on the background."""
        assert len(build_image().getcolors(maxcolors=100000)) > 3

    def test_the_headline_fits_on_the_card(self):
        """
        The first version ran "Roxboro Elementary PTA" off the right edge. The
        right margin should stay clear of ink all the way down the text block.
        """
        img = build_image()
        background = img.getpixel((WIDTH - 6, 30))
        for y in range(180, 420, 10):
            assert img.getpixel((WIDTH - 6, y)) == background, f"ink at y={y}"


class TestCommittedAsset:
    def test_the_committed_png_exists_and_matches_the_declared_size(self):
        """index.html hardcodes 1200x630; a stale file makes those tags lie."""
        assert OG_PNG.exists(), "run: blam tools og"
        with Image.open(OG_PNG) as img:
            assert img.size == (WIDTH, HEIGHT)

    def test_it_stays_small_enough_to_preview_quickly(self):
        assert OG_PNG.stat().st_size < 900_000


class TestMetaTags:
    """These are the tags iMessage actually reads."""

    def test_og_image_is_an_absolute_https_url(self):
        """
        A relative path resolves to nothing on Apple's and Facebook's servers,
        which is the single most common reason a preview silently stays blank.
        """
        html = INDEX_HTML.read_text()
        for prop in ('property="og:image"', 'name="twitter:image"'):
            tag = re.search(rf'<meta {prop} content="([^"]+)"', html)
            assert tag, prop
            assert tag.group(1).startswith("https://"), tag.group(1)

    def test_the_image_url_points_at_the_file_we_actually_ship(self):
        html = INDEX_HTML.read_text()
        url = re.search(r'<meta property="og:image" content="([^"]+)"', html).group(1)
        assert url.endswith("/" + OG_PNG.name)

    def test_the_declared_dimensions_match_the_real_file(self):
        html = INDEX_HTML.read_text()
        with Image.open(OG_PNG) as img:
            width, height = img.size
        assert f'content="{width}"' in html and f'content="{height}"' in html

    @pytest.mark.parametrize("tag", [
        'property="og:title"', 'property="og:description"', 'property="og:url"',
        'property="og:site_name"', 'property="og:image:alt"',
        'name="twitter:card"',
    ])
    def test_the_preview_tags_are_present(self, tag):
        assert tag in INDEX_HTML.read_text()


class TestCli:
    def test_writes_a_png_where_it_is_told(self, tmp_path):
        out = tmp_path / "nested" / "card.png"
        result = CliRunner().invoke(main, ["--out", str(out)])
        assert result.exit_code == 0, result.output
        with Image.open(out) as img:
            assert img.size == (WIDTH, HEIGHT)
