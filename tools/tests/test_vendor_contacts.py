"""
Tests for vendor_contacts.py — the one Sheet-as-database tool with write
access, so the row bookkeeping (padding, filtering, in-place field updates)
gets covered directly rather than trusting the Sheets API round-trip.
"""

from vendor_contacts import (
    HEADER_ROW, STATUS_ACTIVE, STATUS_INACTIVE,
    pad_row, matches, apply_updates,
)


def make_row(status=STATUS_ACTIVE, category="Catering", name="Rosie's Bakery"):
    return [name, category, "Rosie Alvarez", "rosie@example.com", "555-0100",
            "", "", status, "2026-01-01"]


class TestPadRow:
    def test_pads_a_short_row_to_header_width(self):
        assert pad_row(["Rosie's Bakery"]) == \
            ["Rosie's Bakery"] + [""] * (len(HEADER_ROW) - 1)

    def test_truncates_an_overlong_row_rather_than_crashing(self):
        # Google won't send one, but a hand-edited sheet with a stray extra
        # column shouldn't take the tool down.
        row = pad_row(["a"] * (len(HEADER_ROW) + 3))
        assert len(row) == len(HEADER_ROW)

    def test_exact_width_row_is_unchanged(self):
        row = make_row()
        assert pad_row(row) == row


class TestMatches:
    def test_active_row_shown_by_default(self):
        assert matches(make_row(status=STATUS_ACTIVE), category=None, show_all=False)

    def test_inactive_row_hidden_by_default(self):
        """The whole point of soft-delete is that it's invisible until asked for."""
        assert not matches(make_row(status=STATUS_INACTIVE), category=None, show_all=False)

    def test_inactive_row_shown_with_show_all(self):
        assert matches(make_row(status=STATUS_INACTIVE), category=None, show_all=True)

    def test_category_filter_is_case_insensitive_substring(self):
        row = make_row(category="Catering")
        assert matches(row, category="cater", show_all=False)
        assert matches(row, category="CATERING", show_all=False)
        assert not matches(row, category="photography", show_all=False)

    def test_no_category_filter_matches_everything(self):
        assert matches(make_row(category="Anything"), category=None, show_all=False)


class TestApplyUpdates:
    def test_none_fields_leave_existing_values_alone(self):
        row = make_row()
        updated = apply_updates(row, {"name": None, "phone": None})
        assert updated[0] == row[0]
        assert updated[4] == row[4]

    def test_provided_fields_overwrite(self):
        row = make_row()
        updated = apply_updates(row, {"phone": "555-0199"})
        assert updated[4] == "555-0199"
        # everything else untouched
        assert updated[0] == row[0]

    def test_last_updated_always_bumps_even_with_no_field_changes(self):
        row = make_row()
        row[8] = "2020-01-01"
        updated = apply_updates(row, {})
        assert updated[8] != "2020-01-01"

    def test_status_can_be_flipped_to_inactive(self):
        row = make_row(status=STATUS_ACTIVE)
        updated = apply_updates(row, {"status": STATUS_INACTIVE})
        assert updated[7] == STATUS_INACTIVE

    def test_does_not_mutate_the_input_row(self):
        row = make_row()
        original = list(row)
        apply_updates(row, {"phone": "555-9999"})
        assert row == original
