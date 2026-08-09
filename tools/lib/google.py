"""
google.py — one OAuth flow for every Google integration.

Standing order (README -> "Whose Account? The PTA's, Not an Individual's"):
authorize as the **PTA's** Google account, never a board member's personal
one. The whole point is that next year's board inherits the data rather than
losing access when someone's kid graduates.

The token is cached under data/ (gitignored), so consent happens once per
machine rather than once per run.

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
            # Cached token was for different scopes — re-consent below.
            info(f"Cached Google token doesn't cover the needed access; re-authorizing.")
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
