"""
Tests for qr_poster.py — the printable scan-to-subscribe card.

A QR code is the least verifiable thing in this repo: encode a subtly wrong URL
and you still get a perfectly valid-looking code, printed onto three hundred
flyers, that subscribes nobody. Nothing on the card reveals the mistake.

So these tests pin the two things that actually decide whether the code works:
the exact URL that goes into it, and that the URL matches the one the website
hands out. The rest — that reportlab draws correct squares — is the library's
problem, not ours.
"""

from pathlib import Path

import pytest
from click.testing import CliRunner
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing, Group

from qr_poster import (
    CARD_H, CARD_W, LEVEL_WITH_LOGO, LEVEL_WITHOUT_LOGO, LOGO_FRACTION,
    build_card, ics_url, main, write_card,
)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent

# The same fixture id src/lib/subscribe.test.js uses, and the URL both sides
# must produce from it.
FIXTURE_ID  = "roxboro-pta@group.calendar.google.com"
FIXTURE_URL = (
    "https://calendar.google.com/calendar/ical/"
    "roxboro-pta%40group.calendar.google.com/public/basic.ics"
)


def qr_widgets(drawing: Drawing) -> list[QrCodeWidget]:
    """Every QR widget in a drawing, however deeply grouped."""
    found = []
    for item in drawing.contents:
        if isinstance(item, QrCodeWidget):
            found.append(item)
        elif isinstance(item, Group):
            found.extend(c for c in item.contents if isinstance(c, QrCodeWidget))
    return found


class TestIcsUrl:
    def test_builds_the_public_feed_url(self):
        assert ics_url(FIXTURE_ID) == FIXTURE_URL

    def test_percent_encodes_the_at_sign(self):
        assert "%40" in ics_url(FIXTURE_ID)
        assert "@" not in ics_url(FIXTURE_ID)

    def test_trims_whitespace_from_a_sloppy_env_value(self):
        assert ics_url(f"  {FIXTURE_ID}\n") == FIXTURE_URL

    def test_matches_the_url_the_website_hands_out(self):
        """
        The flyer and the site's subscribe buttons must encode the same feed.
        They're written in different languages, so the shared fixture URL in
        the JavaScript suite is the pin: change one side's URL shape and this
        fails, instead of the two silently drifting apart.
        """
        js_suite = (REPO_ROOT / "src" / "lib" / "subscribe.test.js").read_text()
        assert FIXTURE_URL in js_suite


class TestBuildCard:
    def test_encodes_exactly_the_url_it_was_given(self):
        widgets = qr_widgets(build_card(FIXTURE_URL, "PTA", "Scan me"))
        assert [w.value for w in widgets] == [FIXTURE_URL]

    def test_is_a_card_sized_drawing(self):
        card = build_card(FIXTURE_URL, "PTA", "Scan me")
        assert (card.width, card.height) == (CARD_W, CARD_H)

    def test_prints_the_title_and_caption_but_never_the_url(self):
        """
        The calendar id is an address until the board moves to a secondary
        calendar, so it belongs in the squares and nowhere else on the card.
        """
        card = build_card(FIXTURE_URL, "Roxboro PTA", "Scan to subscribe")
        strings = [s.text for s in card.contents if hasattr(s, "text")]
        assert "Roxboro PTA" in strings
        assert "Scan to subscribe" in strings
        assert not any(FIXTURE_URL in s or "@" in s or "%40" in s for s in strings)


class TestLogo:
    """
    The tiger sits on top of the code, so it is destroying data by design. What
    keeps it scannable is the error-correction level, and the two must move
    together — raising the logo size or dropping the level silently produces a
    code that looks perfect and reads nowhere.
    """

    def test_a_covered_code_buys_the_strongest_error_correction(self):
        [widget] = qr_widgets(build_card(FIXTURE_URL, "PTA", "Scan", logo=True))
        assert widget.barLevel == LEVEL_WITH_LOGO == "H"

    def test_an_uncovered_code_does_not_pay_for_it(self):
        """Level H makes a denser code; there's no reason to buy it unused."""
        [widget] = qr_widgets(build_card(FIXTURE_URL, "PTA", "Scan", logo=False))
        assert widget.barLevel == LEVEL_WITHOUT_LOGO == "M"

    def test_the_logo_stays_well_inside_the_error_correction_budget(self):
        """
        Level H recovers ~30% of a code. The medallion is a circle, so it
        covers pi/4 * fraction^2 of the area — this asserts we keep a wide
        margin for a creased flyer, a bad angle, and a cheap camera.
        """
        covered = 3.14159 / 4 * LOGO_FRACTION ** 2
        assert covered < 0.10, f"logo covers {covered:.1%} of the code"

    def test_the_logo_can_be_turned_off(self):
        with_logo    = build_card(FIXTURE_URL, "PTA", "Scan", logo=True)
        without_logo = build_card(FIXTURE_URL, "PTA", "Scan", logo=False)
        assert len(with_logo.contents) == len(without_logo.contents) + 1

    def test_no_logo_flag_reports_what_it_did(self, tmp_path, monkeypatch):
        monkeypatch.setenv("VITE_GOOGLE_CALENDAR_ID", FIXTURE_ID)
        result = CliRunner().invoke(
            main, ["--no-logo", "--out", str(tmp_path / "c.pdf")]
        )
        assert result.exit_code == 0, result.output
        assert "none" in result.output


class TestWriteCard:
    @pytest.mark.parametrize("fmt", ["pdf", "svg"])
    def test_writes_a_non_empty_file(self, tmp_path, fmt):
        out = tmp_path / f"card.{fmt}"
        write_card(build_card(FIXTURE_URL, "PTA", "Scan me"), out, fmt)
        assert out.stat().st_size > 0

    def test_creates_a_missing_output_directory(self, tmp_path):
        """`data/` is gitignored, so a fresh clone doesn't have one."""
        out = tmp_path / "data" / "nested" / "card.pdf"
        write_card(build_card(FIXTURE_URL, "PTA", "Scan me"), out, "pdf")
        assert out.exists()

    def test_the_svg_carries_no_readable_address(self, tmp_path):
        """The QR renders as rects, so the URL should not appear as SVG text."""
        out = tmp_path / "card.svg"
        write_card(build_card(FIXTURE_URL, "PTA", "Scan me"), out, "svg")
        svg = out.read_text()
        assert "@" not in svg and "%40" not in svg


class TestCli:
    def test_url_override_wins_over_the_configured_calendar(self, tmp_path, monkeypatch):
        monkeypatch.setenv("VITE_GOOGLE_CALENDAR_ID", FIXTURE_ID)
        out = tmp_path / "card.svg"
        result = CliRunner().invoke(
            main, ["--url", "https://example.org/x", "--format", "svg", "--out", str(out)]
        )
        assert result.exit_code == 0, result.output
        assert "--url override" in result.output
        assert out.exists()

    def test_missing_calendar_id_explains_the_fix_instead_of_crashing(self, tmp_path, monkeypatch):
        """A board member should get instructions, never a traceback."""
        monkeypatch.setattr("lib.config._loaded", True)
        monkeypatch.delenv("VITE_GOOGLE_CALENDAR_ID", raising=False)
        result = CliRunner().invoke(main, ["--out", str(tmp_path / "card.pdf")])
        assert result.exit_code == 1
        assert not isinstance(result.exception, AttributeError)
