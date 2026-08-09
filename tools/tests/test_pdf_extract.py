"""
Tests for pdf_extract.py — the pure parts (page ranges, table rendering,
text cleanup). No PDF fixtures needed: these are the bits most likely to be
wrong, and they're all plain data transforms.
"""

import pytest

from pdf_extract import (
    parse_pages, clean_text, clean_cell, table_to_markdown, render_markdown,
)


class TestParsePages:
    def test_defaults_to_every_page(self):
        assert parse_pages(None, 3) == [1, 2, 3]

    def test_single_page(self):
        assert parse_pages("2", 5) == [2]

    def test_range(self):
        assert parse_pages("2-4", 10) == [2, 3, 4]

    def test_mixed_list_is_sorted_and_deduped(self):
        assert parse_pages("5,1,2-3,2", 10) == [1, 2, 3, 5]

    def test_clamps_to_the_documents_real_length(self):
        assert parse_pages("1-100", 3) == [1, 2, 3]

    def test_exits_when_nothing_is_in_range(self, capsys):
        with pytest.raises(SystemExit):
            parse_pages("50-60", 3)
        assert "3 page" in capsys.readouterr().err

    def test_exits_on_gibberish_rather_than_crashing(self, capsys):
        with pytest.raises(SystemExit):
            parse_pages("abc", 5)
        assert "--pages" in capsys.readouterr().err


class TestCleanText:
    def test_collapses_runs_of_spaces(self):
        assert clean_text("Total:      $50") == "Total: $50"

    def test_collapses_excessive_blank_lines(self):
        assert clean_text("a\n\n\n\n\nb") == "a\n\nb"

    def test_handles_empty_input(self):
        assert clean_text("") == ""
        assert clean_text(None) == ""


class TestCleanCell:
    def test_none_becomes_empty(self):
        assert clean_cell(None) == ""

    def test_flattens_wrapped_cell_text_to_one_line(self):
        assert clean_cell("Line one\nline two") == "Line one line two"

    def test_escapes_pipes_so_the_markdown_table_survives(self):
        assert clean_cell("a|b") == "a\\|b"


class TestTableToMarkdown:
    def test_renders_a_header_row_and_separator(self):
        md = table_to_markdown([["Item", "Cost"], ["Books", "$50"]])
        assert md.splitlines() == [
            "| Item | Cost |",
            "| --- | --- |",
            "| Books | $50 |",
        ]

    def test_pads_ragged_rows_so_columns_line_up(self):
        md = table_to_markdown([["A", "B", "C"], ["1"]])
        assert md.splitlines()[-1] == "| 1 |  |  |"

    def test_empty_table_renders_nothing(self):
        assert table_to_markdown([]) == ""


class TestRenderMarkdown:
    def test_titles_the_document_and_labels_each_page(self):
        data = {
            "source": "budget.pdf",
            "pages": [{"page": 1, "text": "Hello", "tables": []}],
        }
        md = render_markdown(data)
        assert md.startswith("# budget.pdf")
        assert "## Page 1" in md
        assert "Hello" in md

    def test_flags_a_page_with_nothing_extractable(self):
        data = {"source": "scan.pdf", "pages": [{"page": 2, "text": "", "tables": []}]}
        assert "no extractable text" in render_markdown(data)

    def test_numbers_tables_by_page(self):
        data = {
            "source": "x.pdf",
            "pages": [{"page": 3, "text": "", "tables": [[["A"], ["1"]]]}],
        }
        assert "**Table 3.1**" in render_markdown(data)
