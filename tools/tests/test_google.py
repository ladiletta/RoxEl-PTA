"""
Tests for lib/google.py's scope-upgrade logic — the part of `get_credentials`
that decides whether a cached token still covers what's being asked for.

This is the one thing in the file worth unit-testing without a live Google
account: everything downstream of that decision either reuses the cache or
opens a browser, and getting the decision wrong fails silently (a stale
read-only token gets reused, and the caller only finds out via an opaque 403
from Google much later — see the comment in `get_credentials`).

The real google-auth/google-auth-oauthlib classes are stubbed out via
`_import_google`, since exercising the actual OAuth flow needs a browser and
a live client id/secret.
"""

import json

import pytest

import lib.google as google_mod
from lib.google import DEFAULT_SCOPES, SPREADSHEET_WRITE_SCOPES, get_credentials, _covers


class TestCovers:
    def test_identical_scopes_cover_each_other(self):
        assert _covers(DEFAULT_SCOPES, set(DEFAULT_SCOPES))

    def test_missing_scope_is_not_covered(self):
        assert not _covers(DEFAULT_SCOPES, set())

    def test_full_write_scope_covers_the_readonly_variant(self):
        """The exact case that broke a naive set().issubset() check: the two
        scope strings share no substring relationship a set can see."""
        granted = {"https://www.googleapis.com/auth/spreadsheets"}
        assert _covers(["https://www.googleapis.com/auth/spreadsheets.readonly"], granted)

    def test_readonly_scope_does_not_cover_a_write_request(self):
        granted = {"https://www.googleapis.com/auth/spreadsheets.readonly"}
        assert not _covers(["https://www.googleapis.com/auth/spreadsheets"], granted)


class FakeCredentials:
    """Stands in for google.oauth2.credentials.Credentials."""

    def __init__(self, scopes, valid=True, expired=False, refresh_token="rt"):
        self.scopes = scopes
        self.valid = valid
        self.expired = expired
        self.refresh_token = refresh_token
        self.refreshed = False

    @classmethod
    def from_authorized_user_file(cls, path, scopes):
        data = json.loads(open(path).read())
        if data.get("malformed"):
            raise ValueError("malformed token file")
        return cls(scopes=data["scopes"], valid=data.get("valid", True))

    def refresh(self, request):
        self.refreshed = True
        self.valid = True
        self.expired = False

    def to_json(self):
        return json.dumps({"scopes": self.scopes})


class FakeFlow:
    ran = False

    @classmethod
    def from_client_config(cls, config, scopes):
        cls.requested_scopes = scopes
        return cls()

    def run_local_server(self, port):
        FakeFlow.ran = True
        return FakeCredentials(scopes=FakeFlow.requested_scopes)


@pytest.fixture(autouse=True)
def stub_google_imports(monkeypatch):
    FakeFlow.ran = False
    monkeypatch.setattr(
        google_mod, "_import_google",
        lambda: (object, FakeCredentials, FakeFlow, lambda *a, **k: None),
    )
    monkeypatch.setenv("GOOGLE_CLIENT_ID", "test-id")
    monkeypatch.setenv("GOOGLE_CLIENT_SECRET", "test-secret")


@pytest.fixture
def token_path(tmp_path, monkeypatch):
    path = tmp_path / ".google-token.json"
    monkeypatch.setattr(google_mod, "TOKEN_PATH", path)
    return path


def write_token(path, scopes, valid=True, malformed=False):
    path.write_text(json.dumps({"scopes": scopes, "valid": valid, "malformed": malformed}))


class TestScopeUpgrade:
    def test_no_cached_token_runs_the_consent_flow(self, token_path):
        creds = get_credentials(DEFAULT_SCOPES)
        assert FakeFlow.ran
        assert creds.scopes == DEFAULT_SCOPES

    def test_cached_readonly_token_reused_for_readonly_request(self, token_path):
        """The common case: no scope change, no re-prompt."""
        write_token(token_path, DEFAULT_SCOPES)
        creds = get_credentials(DEFAULT_SCOPES)
        assert not FakeFlow.ran
        assert creds.scopes == DEFAULT_SCOPES

    def test_cached_readonly_token_is_insufficient_for_a_write_request(self, token_path):
        """This is the exact scenario vendor_contacts.py hits the first time
        it runs after sheets_pull.py already cached a read-only token."""
        write_token(token_path, DEFAULT_SCOPES)
        creds = get_credentials(SPREADSHEET_WRITE_SCOPES)
        assert FakeFlow.ran
        assert creds.scopes == SPREADSHEET_WRITE_SCOPES

    def test_cached_write_token_covers_a_later_readonly_request(self, token_path):
        """Once upgraded, read-only tools keep working off the same token —
        no downgrade, no repeated prompts."""
        write_token(token_path, SPREADSHEET_WRITE_SCOPES)
        creds = get_credentials(DEFAULT_SCOPES)
        assert not FakeFlow.ran
        assert creds.scopes == SPREADSHEET_WRITE_SCOPES

    def test_malformed_token_file_triggers_reauth_rather_than_crashing(self, token_path):
        write_token(token_path, DEFAULT_SCOPES, malformed=True)
        get_credentials(DEFAULT_SCOPES)
        assert FakeFlow.ran

    def test_expired_but_refreshable_token_is_refreshed_not_reauthorized(self, token_path, monkeypatch):
        write_token(token_path, DEFAULT_SCOPES)
        expired_creds = FakeCredentials(DEFAULT_SCOPES, valid=False, expired=True)
        monkeypatch.setattr(
            FakeCredentials, "from_authorized_user_file",
            classmethod(lambda cls, path, scopes: expired_creds),
        )

        creds = get_credentials(DEFAULT_SCOPES)

        assert not FakeFlow.ran
        assert expired_creds.refreshed
        assert creds is expired_creds
