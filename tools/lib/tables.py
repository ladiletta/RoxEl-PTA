"""
tables.py — reading the messy spreadsheets PTA work actually produces.

Every export the board deals with (GiveBacks, SignUpGenius, Google Forms,
Quicken) names its columns differently, so tools match columns by intent
rather than by exact header. This is the extracted, shared version of the
column-guessing each tool used to do on its own.
"""

from pathlib import Path
import sys

try:
    import pandas as pd
except ImportError:
    print("Run: pip install -r tools/requirements.txt", file=sys.stderr)
    sys.exit(1)

# Column-name candidates, by intent. Order matters — first hit wins.
AMOUNT_CANDIDATES = [
    "amount", "donation amount", "total", "net amount",
    "gross amount", "pledgeamount", "payment",
]
DONOR_CANDIDATES = [
    "donor", "name", "first name", "student name", "full name", "guardian name",
]
DATE_CANDIDATES = ["date", "timestamp", "posted on", "created at"]
EMAIL_CANDIDATES = ["email", "email address", "e-mail", "parent email"]


def read_table(path: str | Path, sheet=0) -> "pd.DataFrame":
    """
    Read a CSV or Excel export into a DataFrame, with column names stripped of
    stray whitespace (a very common export artifact).
    """
    path = Path(path)
    if path.suffix.lower() in (".xlsx", ".xls"):
        df = pd.read_excel(path, sheet_name=sheet)
    else:
        df = pd.read_csv(path)
    df.columns = [str(c).strip() for c in df.columns]
    return df


def find_col(df: "pd.DataFrame", candidates: list[str]) -> str | None:
    """
    First column matching any candidate, case-insensitively. Returns the
    column's real name (original casing) so callers can index with it.
    """
    lower_cols = {str(c).lower(): c for c in df.columns}
    for candidate in candidates:
        if candidate.lower() in lower_cols:
            return lower_cols[candidate.lower()]
    return None


def require_col(df: "pd.DataFrame", candidates: list[str], what: str,
                override: str | None = None, flag: str = "--column") -> str:
    """
    find_col, but fail helpfully — listing the columns the file *does* have,
    which is the single most useful thing to show someone whose export didn't
    match. `override` short-circuits for tools that expose a manual flag.
    """
    if override:
        if override not in df.columns:
            from .console import die
            die(f"No column named '{override}' in this file.",
                hint=f"Available columns: {', '.join(map(str, df.columns))}")
        return override

    col = find_col(df, candidates)
    if col:
        return col

    from .console import die
    die(f"Could not find a {what} column.",
        hint=(f"Tell it which one with {flag} 'Your Column Name'.\n"
              f"  Available columns: {', '.join(map(str, df.columns))}"))


def to_money(series: "pd.Series") -> "pd.Series":
    """Coerce a currency-ish column ('$1,234.00', ' 45 ') to numbers, NaN → 0."""
    return pd.to_numeric(
        series.astype(str).str.replace(r"[\$,\s]", "", regex=True),
        errors="coerce",
    ).fillna(0)
