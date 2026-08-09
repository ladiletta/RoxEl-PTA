"""
Tests for privacy_audit.py — the gate that keeps contact details out of the
published site.

This one guards a promise rather than a feature, so the tests care most about
the two ways it could fail quietly: missing something real (a personal email
ships), or matching so sloppily that people start allowlisting things to make
it shut up.
"""

import pytest

from privacy_audit import load_allowlist, scan_text, scan_dir, PATTERNS


class TestScanText:
    def test_catches_a_personal_email(self):
        found = scan_text("contact laura.adiletta@pm.me today", set())
        assert ("email address", "laura.adiletta@pm.me") in found

    def test_catches_an_email_buried_in_minified_js(self):
        # What it actually faces: no whitespace, quoted, mid-expression.
        found = scan_text('a={email:"jane.doe@example.org"},b=1', set())
        assert ("email address", "jane.doe@example.org") in found

    @pytest.mark.parametrize("number", [
        "(216) 555-0123",
        "216-555-0123",
        "216.555.0123",
        "+1 216-555-0123",
    ])
    def test_catches_phone_numbers_in_every_common_format(self, number):
        found = scan_text(f"call {number} now", set())
        assert any(label == "phone number" for label, _ in found), number

    def test_phone_match_includes_the_leading_paren(self):
        """
        A partial match like '216) 555-0123' can't be sensibly allowlisted —
        nobody would think to write it that way. The matcher must capture the
        number as a human would.
        """
        found = scan_text("call (216) 555-0123", set())
        values = [value for label, value in found if label == "phone number"]
        assert "(216) 555-0123" in values

    def test_catches_a_street_address(self):
        found = scan_text("3060 Dorchester Rd, Cleveland Heights", set())
        assert any(label == "street address" for label, _ in found)

    def test_allowlisted_values_pass(self):
        allowed = {"roxelpta@gmail.com"}
        assert scan_text("mail roxelpta@gmail.com", allowed) == []

    def test_allowlist_is_case_insensitive(self):
        allowed = {"roxelpta@gmail.com"}
        assert scan_text("RoxElPTA@Gmail.com", allowed) == []

    def test_allowlisting_one_address_does_not_excuse_another(self):
        allowed = {"roxelpta@gmail.com"}
        found = scan_text("roxelpta@gmail.com and someone@private.net", allowed)
        assert [v for _, v in found] == ["someone@private.net"]

    def test_catches_an_address_percent_encoded_into_a_url(self):
        """
        The hole this closes: an address inside a URL has no literal '@' for
        the email pattern to find, so before decoding was added this scanned
        completely clean. Nothing in the build encodes an address today — the
        subscribe links do it in the browser — which is exactly why the gate
        needs to hold on its own rather than on someone remembering.
        """
        found = scan_text(
            'href="https://calendar.google.com/calendar/ical/'
            'someone%40private.net/public/basic.ics"',
            set(),
        )
        assert ("email address", "someone@private.net") in found

    def test_an_allowlisted_address_stays_allowlisted_when_encoded(self):
        """Otherwise every encoded form would need its own allowlist line."""
        allowed = {"roxelpta@gmail.com"}
        assert scan_text("ical/roxelpta%40gmail.com/public/basic.ics", allowed) == []

    def test_reports_an_encoded_address_once_even_when_the_raw_form_is_present(self):
        found = scan_text("someone@private.net and someone%40private.net", set())
        assert found == [("email address", "someone@private.net")]

    def test_decoding_does_not_invent_findings_in_ordinary_text(self):
        # '%' is a modulo operator and a CSS unit; decoding must stay quiet.
        assert scan_text("width:100%;a=b%c;progress 50% done", set()) == []

    def test_clean_text_produces_nothing(self):
        assert scan_text("Roxboro Elementary PTA — Cleveland Heights, OH", set()) == []

    def test_does_not_flag_ordinary_prose_or_version_numbers(self):
        assert scan_text("Released v2.4.1 on 2026-04-15 at 09:30", set()) == []


class TestLoadAllowlist:
    def test_reads_values_and_ignores_the_reason_comment(self, tmp_path):
        path = tmp_path / "allow.txt"
        path.write_text("# header comment\n\nfoo@bar.com  # because reasons\n")
        assert load_allowlist(path) == {"foo@bar.com"}

    def test_lowercases_for_case_insensitive_comparison(self, tmp_path):
        path = tmp_path / "allow.txt"
        path.write_text("Foo@Bar.COM # x\n")
        assert load_allowlist(path) == {"foo@bar.com"}

    def test_missing_file_means_nothing_is_allowed(self, tmp_path):
        assert load_allowlist(tmp_path / "nope.txt") == set()

    def test_the_real_allowlist_documents_every_entry(self):
        """
        Every allowlisted value must carry a written reason. An undocumented
        entry is how "we'll explain later" becomes permanent.
        """
        from privacy_audit import ALLOWLIST_PATH
        for line in ALLOWLIST_PATH.read_text().splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            value, sep, reason = stripped.partition("#")
            assert sep and reason.strip(), f"no reason given for: {value.strip()}"


class TestScanDir:
    def test_finds_offenders_and_reports_them_per_file(self, tmp_path):
        (tmp_path / "assets").mkdir()
        (tmp_path / "assets" / "app.js").write_text('x="someone@private.net"')
        (tmp_path / "index.html").write_text("<p>Roxboro PTA</p>")

        results = scan_dir(tmp_path, set())
        assert list(results) == ["assets/app.js"]

    def test_deduplicates_a_value_repeated_many_times(self, tmp_path):
        (tmp_path / "app.js").write_text("a@b.com " * 20)
        assert len(scan_dir(tmp_path, set())["app.js"]) == 1

    def test_skips_binary_assets(self, tmp_path):
        (tmp_path / "logo.png").write_bytes(b"\x89PNG someone@private.net")
        assert scan_dir(tmp_path, set()) == {}

    def test_clean_build_returns_nothing(self, tmp_path):
        (tmp_path / "index.html").write_text("<h1>Roxboro Elementary PTA</h1>")
        assert scan_dir(tmp_path, set()) == {}
