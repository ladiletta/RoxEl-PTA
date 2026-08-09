"""
google.py — one OAuth flow for every Google integration.

Standing order (README -> "Whose Account? The PTA's, Not an Individual's"):
authorize as the **PTA's** Google account, never a board member's personal
one. The whole point is that next year's board inherits the data rather than
losing access when someone's kid graduates.

The token is cached under data/ (gitignored), so consent happens once per
machine rather than once per run. One cache, though — a tool that needs a
broader scope than what's cached (e.g. write access) triggers one more
browser consent to upgrade it; every tool after that reuses the upgraded
token, so downgrading back to read-only means deleting the cache
(`forget_token()`) and re-authorizing.

Usage:
    from lib.google import get_credentials, sheets_service
    svc = sheets_service()
"""

import sys
from pathlib import Path

from .config import REPO_ROOT, require_env
from .console import die, info

TOKEN_PATH = REPO_ROOT / "data" / ".google-token.json"

# Read-only by default: these tools report on PTA data, they don't rewrite it.
DEFAULT_SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets.readonly",
    "https://www.googleapis.com/auth/drive.readonly",
]

# Read/write — an opt-in exception for the one kind of tool that's meant to
# change PTA data instead of just reporting on it (vendor_contacts.py, using
# a Sheet as a small writable store). Pass this explicitly; never widen
# DEFAULT_SCOPES itself, or every read-only tool quietly gains write access
# it has no business holding.
SPREADSHEET_WRITE_SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.readonly",
]


def _import_google():
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        return Request, Credentials, InstalledAppFlow, build
    except ImportError:
        print("Run: pip install -r tools/requirements.txt", file=sys.stderr)
        sys.exit(1)


def _covers(requested: list[str], granted: set[str]) -> bool:
    """
    Whether an already-granted scope set satisfies what's being requested.

    Plain set containment isn't enough: the full `.../spreadsheets` scope and
    the `.../spreadsheets.readonly` scope are unrelated strings as far as a
    set is concerned, even though full access obviously covers read-only
    access. Without this, a token upgraded for vendor_contacts.py would
    still (wrongly) look insufficient the next time a read-only tool like
    sheets_pull.py runs, forcing a needless re-consent every time the two
    kinds of tool alternate.
    """
    for scope in requested:
        if scope in granted:
            continue
        base = scope.removesuffix(".readonly")
        if base != scope and base in granted:
            continue
        return False
    return True


def get_credentials(scopes: list[str] | None = None):
    """
    Return usable Google credentials, running the browser consent flow only if
    there's no valid cached token.

    Requires GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET in .env — see README ->
    Google Drive & Calendar Integration for how to create them on the PTA
    account.
    """
    Request, Credentials, InstalledAppFlow, _ = _import_google()
    scopes = scopes or DEFAULT_SCOPES

    creds = None
    if TOKEN_PATH.exists():
        try:
            creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), scopes)
        except ValueError:
            # Malformed/incomplete cached file — re-consent below.
            info("Cached Google token doesn't cover the needed access; re-authorizing.")
            creds = None
        else:
            # from_authorized_user_file doesn't itself check that the cached
            # token actually covers what's being asked for now — a token
            # minted for read-only access loads without error even when a
            # write-scoped tool (e.g. vendor_contacts.py) needs more than it
            # has. Left unchecked, that surfaces later as an opaque 403 from
            # Google instead of a clean re-auth prompt here.
            granted = set(creds.scopes or [])
            if not _covers(scopes, granted):
                info("Cached Google token doesn't cover the needed access; re-authorizing.")
                creds = None

    if creds and creds.valid:
        return creds

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        _save(creds)
        return creds

    client_id     = require_env("GOOGLE_CLIENT_ID", "Google sign-in for PTA tools")
    client_secret = require_env("GOOGLE_CLIENT_SECRET", "Google sign-in for PTA tools")

    info("Opening a browser to authorize. Sign in as the PTA's Google account —")
    info("not your personal one — so the next board inherits this access.")

    flow = InstalledAppFlow.from_client_config(
        {
            "installed": {
                "client_id":     client_id,
                "client_secret": client_secret,
                "auth_uri":      "https://accounts.google.com/o/oauth2/auth",
                "token_uri":     "https://oauth2.googleapis.com/token",
                "redirect_uris": ["http://localhost"],
            }
        },
        scopes,
    )
    creds = flow.run_local_server(port=0)
    _save(creds)
    return creds


def _save(creds) -> None:
    TOKEN_PATH.parent.mkdir(parents=True, exist_ok=True)
    TOKEN_PATH.write_text(creds.to_json())
    TOKEN_PATH.chmod(0o600)


def sheets_service(scopes: list[str] | None = None):
    """Authorized Google Sheets API client."""
    _, _, _, build = _import_google()
    return build("sheets", "v4", credentials=get_credentials(scopes))


def drive_service(scopes: list[str] | None = None):
    """Authorized Google Drive API client."""
    _, _, _, build = _import_google()
    return build("drive", "v3", credentials=get_credentials(scopes))


def forget_token() -> bool:
    """Delete the cached token (e.g. handing the laptop to the next officer)."""
    if TOKEN_PATH.exists():
        TOKEN_PATH.unlink()
        return True
    return False
