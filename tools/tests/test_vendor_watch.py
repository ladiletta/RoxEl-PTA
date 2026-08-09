"""
Tests for vendor_watch.py — the scheduled "is our stack still right?" prompt.

The failure mode this guards against is silence: a marker that stops parsing,
or a stale date that never trips, means the review quietly never happens again
and nobody notices for years.
"""

from datetime import date

import pytest

from vendor_watch import (
    last_reviewed, days_since_review, is_due, WATCH_ITEMS,
    REVIEW_INTERVAL_DAYS, README_PATH,
)


def write_readme(tmp_path, body: str):
    path = tmp_path / "README.md"
    path.write_text(body)
    return path


class TestLastReviewed:
    def test_reads_the_marker(self, tmp_path):
        readme = write_readme(tmp_path, "text\n<!-- vendor-watch:last-reviewed 2026-08-09 -->\n")
        assert last_reviewed(readme) == date(2026, 8, 9)

    def test_tolerates_extra_whitespace(self, tmp_path):
        readme = write_readme(tmp_path, "<!--   vendor-watch:last-reviewed   2026-01-02   -->")
        assert last_reviewed(readme) == date(2026, 1, 2)

    def test_missing_marker_returns_none(self, tmp_path):
        assert last_reviewed(write_readme(tmp_path, "no marker here")) is None

    def test_unparseable_date_returns_none_rather_than_crashing(self, tmp_path):
        readme = write_readme(tmp_path, "<!-- vendor-watch:last-reviewed 2026-13-99 -->")
        assert last_reviewed(readme) is None

    def test_missing_file_returns_none(self, tmp_path):
        assert last_reviewed(tmp_path / "nope.md") is None


class TestDueLogic:
    def test_fresh_review_is_not_due(self, tmp_path):
        readme = write_readme(tmp_path, "<!-- vendor-watch:last-reviewed 2026-08-01 -->")
        assert is_due(date(2026, 8, 9), readme) is False

    def test_becomes_due_at_the_interval(self, tmp_path):
        readme = write_readme(tmp_path, "<!-- vendor-watch:last-reviewed 2026-01-01 -->")
        boundary = date(2026, 1, 1)
        assert is_due(boundary, readme) is False
        due_day = date.fromordinal(boundary.toordinal() + REVIEW_INTERVAL_DAYS)
        assert is_due(due_day, readme) is True

    def test_never_reviewed_counts_as_due(self, tmp_path):
        """Silence must not read as 'all clear'."""
        assert is_due(date(2026, 8, 9), write_readme(tmp_path, "nothing")) is True

    def test_days_since_review_counts_correctly(self, tmp_path):
        readme = write_readme(tmp_path, "<!-- vendor-watch:last-reviewed 2026-08-01 -->")
        assert days_since_review(date(2026, 8, 9), readme) == 8


class TestWatchItems:
    def test_every_item_has_a_question_and_alternatives(self):
        for name, question, alternatives in WATCH_ITEMS:
            assert name and question and alternatives
            assert question.endswith("?"), f"{name}: should be phrased as a question"

    def test_covers_the_dependencies_we_would_actually_be_hurt_by(self):
        joined = " ".join(name for name, _, _ in WATCH_ITEMS).lower()
        for critical in ("netlify", "calendar", "givebacks"):
            assert critical in joined


def test_the_real_readme_carries_a_parseable_marker():
    """
    The appendix is the tool's data source. If the marker is removed or
    reformatted, the review silently stops happening.
    """
    assert last_reviewed(README_PATH) is not None, (
        "README is missing its <!-- vendor-watch:last-reviewed YYYY-MM-DD --> marker"
    )
