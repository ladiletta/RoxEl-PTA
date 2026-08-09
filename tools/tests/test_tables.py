"""
Tests for lib/tables.py — the column guessing every tool depends on.

Real PTA exports never agree on column names, so this logic is what stands
between a board member and "Error: could not find an amount column."
"""

import pandas as pd
import pytest

from lib.tables import (
    find_col, require_col, read_table, to_money,
    AMOUNT_CANDIDATES, DONOR_CANDIDATES,
)


@pytest.fixture
def givebacks_export():
    """Roughly the shape a GiveBacks CSV export arrives in."""
    return pd.DataFrame({
        "Donor": ["Ann Lee", "Bob Ray"],
        "Donation Amount": ["$1,200.00", "45"],
        "Date": ["2026-04-01", "2026-04-02"],
    })


class TestFindCol:
    def test_finds_a_column_by_intent_not_exact_name(self, givebacks_export):
        assert find_col(givebacks_export, AMOUNT_CANDIDATES) == "Donation Amount"

    def test_is_case_insensitive_but_returns_the_real_name(self):
        df = pd.DataFrame({"AMOUNT": [1]})
        assert find_col(df, AMOUNT_CANDIDATES) == "AMOUNT"

    def test_respects_candidate_order_when_several_match(self):
        # "amount" outranks "total" in AMOUNT_CANDIDATES.
        df = pd.DataFrame({"Total": [1], "Amount": [2]})
        assert find_col(df, AMOUNT_CANDIDATES) == "Amount"

    def test_returns_none_when_nothing_matches(self):
        assert find_col(pd.DataFrame({"Widgets": [1]}), AMOUNT_CANDIDATES) is None


class TestRequireCol:
    def test_returns_the_match(self, givebacks_export):
        assert require_col(givebacks_export, DONOR_CANDIDATES, "donor") == "Donor"

    def test_override_wins_over_guessing(self, givebacks_export):
        assert require_col(givebacks_export, AMOUNT_CANDIDATES, "amount",
                           override="Date") == "Date"

    def test_exits_with_a_message_naming_the_real_columns(self, capsys):
        df = pd.DataFrame({"Widgets": [1], "Gizmos": [2]})
        with pytest.raises(SystemExit):
            require_col(df, AMOUNT_CANDIDATES, "donation amount")
        output = capsys.readouterr().err
        assert "Widgets" in output and "Gizmos" in output

    def test_rejects_an_override_that_does_not_exist(self, givebacks_export, capsys):
        with pytest.raises(SystemExit):
            require_col(givebacks_export, AMOUNT_CANDIDATES, "amount",
                        override="Nope")
        assert "Nope" in capsys.readouterr().err


class TestToMoney:
    def test_strips_currency_formatting(self):
        result = to_money(pd.Series(["$1,200.00", " 45 ", "3.50"]))
        assert list(result) == [1200.0, 45.0, 3.5]

    def test_unparseable_values_become_zero_not_nan(self):
        result = to_money(pd.Series(["n/a", "", "12"]))
        assert list(result) == [0.0, 0.0, 12.0]

    def test_keeps_negatives_so_refunds_can_be_filtered_later(self):
        assert list(to_money(pd.Series(["-25"]))) == [-25.0]


class TestReadTable:
    def test_reads_csv_and_strips_whitespace_from_headers(self, tmp_path):
        path = tmp_path / "export.csv"
        path.write_text(" Name ,  Amount\nAnn,5\n")
        df = read_table(path)
        assert list(df.columns) == ["Name", "Amount"]

    def test_reads_excel(self, tmp_path):
        path = tmp_path / "export.xlsx"
        pd.DataFrame({"Amount": [1, 2]}).to_excel(path, index=False)
        assert list(read_table(path).columns) == ["Amount"]
