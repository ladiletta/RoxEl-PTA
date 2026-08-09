"""
config.py — read credentials from .env, once, in one place.

Before this existed no tool loaded .env at all, so every Google-flavored tool
would have had to re-invent it. Secrets live in .env (gitignored); .env.example
documents the names. See README -> Environment Variables.
"""

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
ENV_PATH  = REPO_ROOT / ".env"

_loaded = False


def load_env(path: Path = ENV_PATH) -> dict[str, str]:
    """
    Load .env into os.environ without clobbering anything already set — a real
    environment variable should always beat the file.

    Deliberately a tiny hand-rolled parser rather than a dependency: the file
    is a handful of KEY=value lines, and every dependency here is one more
    thing a future board has to successfully `pip install`.
    """
    global _loaded
    values: dict[str, str] = {}
    if not path.exists():
        _loaded = True
        return values

    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key   = key.strip()
        value = value.strip().strip('"').strip("'")
        values[key] = value
        os.environ.setdefault(key, value)

    _loaded = True
    return values


def get_env(name: str, default: str | None = None) -> str | None:
    """Value of `name`, loading .env on first use."""
    if not _loaded:
        load_env()
    return os.environ.get(name, default)


def require_env(name: str, purpose: str = "") -> str:
    """
    Same, but fail with instructions instead of a KeyError when it's missing —
    the difference between a board member getting unstuck and giving up.
    """
    value = get_env(name)
    if value:
        return value

    from .console import die
    die(
        f"Missing required setting: {name}"
        + (f" (needed for {purpose})" if purpose else ""),
        hint=(
            f"Add a line to {ENV_PATH} like:\n"
            f"    {name}=your-value-here\n"
            f"  Copy .env.example to .env if you haven't yet. "
            f"See README -> Environment Variables."
        ),
    )
