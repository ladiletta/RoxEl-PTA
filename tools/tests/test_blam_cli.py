"""
Tests for the blam script's natural-language command layer.

The point of `blam take screenshots` is that a board member gets it right on
the first try, so the resolution table is worth pinning down. These shell out
to the hidden `blam __resolve`, which prints what a phrase would run without
running it.
"""

import os
import subprocess
from pathlib import Path

import pytest

BLAM = Path(__file__).resolve().parent.parent.parent / "blam"


def resolve(phrase: str) -> str:
    result = subprocess.run(
        [str(BLAM), "__resolve", *phrase.split()],
        capture_output=True, text=True,
    )
    return result.stdout.strip()


@pytest.mark.parametrize("phrase,expected", [
    # Tests
    ("run the tests",            "test"),
    ("tests",                    "test"),
    ("unit tests please",        "test"),
    # Checking
    ("any errors",               "check"),
    ("lint it",                  "check"),
    ("sanity check",             "check"),
    # Screenshots
    ("take screenshots",         "shots"),
    ("screenshot everything",    "shots"),
    ("how does it look",         "shots"),
    ("take a picture of it",     "shots"),
    # The push gate
    ("is this safe to push",     "preflight"),
    ("ready to push",            "preflight"),
    ("ship it",                  "preflight"),
    ("check everything",         "preflight"),
    # Servers
    ("start the site",           "dev"),
    ("serve it locally",         "dev"),
    ("show me the real site",    "preview"),
    ("like netlify",             "preview"),
    # Tools
    ("what tools do you have",   "tools"),
    ("python tools",             "tools"),
    ("i have a pdf",             "tools"),
    # Install
    ("set up",                   "install"),
    ("put it on my path",        "install"),
])
def test_phrase_resolves(phrase, expected):
    assert resolve(phrase) == expected


def test_specific_words_beat_vague_ones():
    """
    'everything' alone means preflight, but a specific noun in the same phrase
    should win — otherwise the vague catch-alls swallow real requests.
    """
    assert resolve("screengrab everything") == "shots"
    assert resolve("everything") == "preflight"


def test_unrecognized_phrase_fails_loudly():
    result = subprocess.run(
        [str(BLAM), "__resolve", "xyzzy", "plugh"],
        capture_output=True, text=True,
    )
    assert result.returncode == 1
    assert result.stdout.strip() == "unknown"


@pytest.mark.parametrize("typo,suggestion", [
    ("scrensht",  "shots"),
    ("preflght",  "preflight"),
    ("instal",    "install"),
    ("tets",      "test"),
])
def test_typos_get_a_did_you_mean(typo, suggestion):
    result = subprocess.run([str(BLAM), typo], capture_output=True, text=True)
    assert result.returncode == 1
    assert f"blam {suggestion}" in result.stderr


def test_flags_survive_the_natural_language_path():
    """
    `blam take screenshots --viewport both` must resolve the WORDS to a command
    and still hand the flags to it. An earlier version silently dropped
    everything after the phrase, so --viewport both was ignored and you quietly
    got half the screenshots you asked for.

    Uses an unknown --page so the tool fails immediately, without building or
    starting a server.
    """
    result = subprocess.run(
        [str(BLAM), "take", "screenshots", "--page", "nosuchpage"],
        capture_output=True, text=True,
    )
    assert "→ shots --page nosuchpage" in result.stdout
    combined = result.stdout + result.stderr
    assert "nosuchpage" in combined and "Unknown page" in combined


def test_dev_sh_adapter_reaches_the_real_script():
    """
    Machines that define a `blam` shell function locate a project through its
    tools/dev.sh. If that adapter breaks, `blam` silently stops working inside
    this repo on those machines — with no error pointing here.
    """
    dev_sh = BLAM.parent / "tools" / "dev.sh"
    assert dev_sh.exists(), "tools/dev.sh is how the blam shell function finds this repo"
    assert os.access(dev_sh, os.X_OK), "tools/dev.sh must be executable"

    result = subprocess.run(
        [str(dev_sh), "__resolve", "take", "screenshots"],
        capture_output=True, text=True,
    )
    assert result.stdout.strip() == "shots"


def test_nonsense_suggests_nothing_rather_than_guessing_wildly():
    result = subprocess.run([str(BLAM), "zzzzqqq"], capture_output=True, text=True)
    assert result.returncode == 1
    assert "Did you mean" not in result.stderr
    assert "blam help" in result.stderr
