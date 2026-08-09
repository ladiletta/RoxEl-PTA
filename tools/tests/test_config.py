"""
Tests for lib/config.py — .env parsing.

Hand-rolled on purpose (one less dependency for a volunteer to install), so
the parsing edge cases need covering rather than trusting a library.
"""

import os

from lib.config import load_env


def test_parses_simple_pairs(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    env.write_text("FOO=bar\nBAZ=qux\n")
    monkeypatch.delenv("FOO", raising=False)
    monkeypatch.delenv("BAZ", raising=False)

    values = load_env(env)
    assert values == {"FOO": "bar", "BAZ": "qux"}
    assert os.environ["FOO"] == "bar"


def test_ignores_comments_and_blank_lines(tmp_path):
    env = tmp_path / ".env"
    env.write_text("# a comment\n\nFOO=bar\n   \n# another\n")
    assert load_env(env) == {"FOO": "bar"}


def test_strips_surrounding_quotes(tmp_path):
    env = tmp_path / ".env"
    env.write_text('SINGLE=\'one\'\nDOUBLE="two"\n')
    values = load_env(env)
    assert values["SINGLE"] == "one"
    assert values["DOUBLE"] == "two"


def test_keeps_equals_signs_inside_a_value(tmp_path):
    # Base64 secrets and connection strings routinely contain '='.
    env = tmp_path / ".env"
    env.write_text("TOKEN=abc==def\n")
    assert load_env(env)["TOKEN"] == "abc==def"


def test_a_real_environment_variable_wins_over_the_file(tmp_path, monkeypatch):
    monkeypatch.setenv("FOO", "from-shell")
    env = tmp_path / ".env"
    env.write_text("FOO=from-file\n")

    load_env(env)
    assert os.environ["FOO"] == "from-shell"


def test_missing_file_is_not_an_error(tmp_path):
    assert load_env(tmp_path / "nope.env") == {}


def test_lines_without_an_equals_sign_are_skipped(tmp_path):
    env = tmp_path / ".env"
    env.write_text("JUST_A_WORD\nFOO=bar\n")
    assert load_env(env) == {"FOO": "bar"}
