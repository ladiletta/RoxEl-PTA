"""
Tests for screenshot.py's server-readiness check.

The bug this guards against cost real time to find: `blam shots` reported
"Preview server never came up" for a server that was, in fact, up and
serving — `port_is_open` only ever tried IPv4 127.0.0.1, and Vite's preview
server binds IPv6-only `::1` on some machines. The failure was silent in the
sense that nothing looked wrong in the preview server's own log; only the
caller's readiness poll was checking the wrong address family.
"""

import socket
import threading

import pytest
from PIL import Image

from screenshot import diff_against_baseline, port_is_open


def _serve_once(sock: socket.socket, ready: threading.Event) -> None:
    sock.listen(1)
    ready.set()
    try:
        conn, _ = sock.accept()
        conn.close()
    except OSError:
        # The test only checks connectivity — it closes its side right after
        # connecting, which can abort the accept() on some platforms. Nothing
        # a caller of port_is_open needs to know about.
        pass


@pytest.fixture
def listening_port():
    """
    An actual bound-and-listening TCP port, address family chosen by the test.
    Yields (host, port) once the listener is confirmed ready.
    """
    def _start(family, host):
        sock = socket.socket(family, socket.SOCK_STREAM)
        sock.bind((host, 0))
        port = sock.getsockname()[1]
        ready = threading.Event()
        thread = threading.Thread(target=_serve_once, args=(sock, ready), daemon=True)
        thread.start()
        ready.wait(timeout=2)
        return port, sock
    return _start


class TestPortIsOpen:
    def test_true_for_a_server_listening_on_ipv4(self, listening_port):
        port, sock = listening_port(socket.AF_INET, "127.0.0.1")
        try:
            assert port_is_open(port, host="127.0.0.1") is True
        finally:
            sock.close()

    def test_true_for_a_server_listening_on_ipv6_only(self, listening_port):
        """
        The exact regression: Vite's preview server binding ::1 only, which
        `socket.socket()` defaulting to AF_INET could never see.
        """
        port, sock = listening_port(socket.AF_INET6, "::1")
        try:
            assert port_is_open(port, host="::1") is True
        finally:
            sock.close()

    def test_true_via_the_default_host_against_an_ipv6_only_server(self, listening_port):
        """
        This is what preview_server() actually calls: no host argument, so it
        has to resolve "localhost" and try both families itself.
        """
        port, sock = listening_port(socket.AF_INET6, "::1")
        try:
            assert port_is_open(port) is True
        finally:
            sock.close()

    def test_false_for_a_port_nothing_is_listening_on(self):
        # Grab a free port, then close it immediately — nothing is listening.
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        sock.close()

        assert port_is_open(port, host="127.0.0.1") is False


class TestDiffAgainstBaseline:
    """
    diff_against_baseline() is the pure comparison at the heart of `blam
    shots`' baseline diffing — everything else (which files to compare,
    whether to promote a baseline) is orchestration around this. Real PNGs
    written to tmp_path, no mocking, same approach as TestPortIsOpen above.
    """

    def _solid(self, path, size=(100, 100), color=(40, 80, 160)):
        Image.new("RGB", size, color).save(path)

    def _solid_with_corner(self, path, size=(100, 100), color=(40, 80, 160),
                            corner=(10, 10), corner_color=(220, 40, 40)):
        img = Image.new("RGB", size, color)
        for x in range(corner[0]):
            for y in range(corner[1]):
                img.putpixel((x, y), corner_color)
        img.save(path)

    def test_missing_baseline_is_reported_not_raised(self, tmp_path):
        current  = tmp_path / "current.png"
        baseline = tmp_path / "baseline.png"   # never created
        diff     = tmp_path / "diff.png"
        self._solid(current)

        status, pct, diff_path = diff_against_baseline(current, baseline, diff, threshold_pct=0.1)

        assert status == "no_baseline"
        assert pct is None
        assert diff_path is None
        assert not diff.exists()

    def test_identical_images_are_unchanged(self, tmp_path):
        current  = tmp_path / "current.png"
        baseline = tmp_path / "baseline.png"
        diff     = tmp_path / "diff.png"
        self._solid(current)
        self._solid(baseline)

        status, pct, diff_path = diff_against_baseline(current, baseline, diff, threshold_pct=0.1)

        assert status == "unchanged"
        assert pct == 0.0
        assert diff_path is None
        assert not diff.exists()   # the getbbox()-is-None fast path never touches the diff file

    def test_a_changed_region_is_reported_with_percent_and_diff_file(self, tmp_path):
        current  = tmp_path / "current.png"
        baseline = tmp_path / "baseline.png"
        diff     = tmp_path / "diff.png"
        self._solid(baseline)
        self._solid_with_corner(current)   # a known 10×10 corner on a 100×100 image = 1%

        status, pct, diff_path = diff_against_baseline(current, baseline, diff, threshold_pct=0.1)

        assert status == "changed"
        assert pct == pytest.approx(1.0, abs=0.05)
        assert diff_path == diff
        assert diff.exists()
        # The diff file itself is a valid, same-size image, not just a stray file.
        with Image.open(diff) as img:
            assert img.size == (100, 100)

    def test_mismatched_dimensions_are_reported_not_raised(self, tmp_path):
        current  = tmp_path / "current.png"
        baseline = tmp_path / "baseline.png"
        diff     = tmp_path / "diff.png"
        self._solid(current, size=(200, 150))
        self._solid(baseline, size=(100, 100))

        status, pct, diff_path = diff_against_baseline(current, baseline, diff, threshold_pct=0.1)

        assert status == "size_mismatch"
        assert pct is None
        assert diff_path is None
        assert not diff.exists()

    def test_tiny_diffs_stay_below_the_noise_floor(self, tmp_path):
        """
        A couple of levels of drift on a single pixel — the kind of thing a
        PNG re-encode or font anti-aliasing produces with zero real visual
        change — should not be reported as "changed", even though it does
        move getbbox() off the fast unchanged path.
        """
        current  = tmp_path / "current.png"
        baseline = tmp_path / "baseline.png"
        diff     = tmp_path / "diff.png"
        self._solid(baseline, size=(300, 300))
        img = Image.new("RGB", (300, 300), (40, 80, 160))
        img.putpixel((0, 0), (43, 83, 163))   # +3 per channel — under the noise floor
        img.save(current)

        status, pct, diff_path = diff_against_baseline(current, baseline, diff, threshold_pct=0.1)

        assert status == "unchanged"
        assert diff_path is None
        assert not diff.exists()

    def test_diff_threshold_is_respected(self, tmp_path):
        current  = tmp_path / "current.png"
        baseline = tmp_path / "baseline.png"
        diff     = tmp_path / "diff.png"
        self._solid(baseline)
        self._solid_with_corner(current)   # ~1% changed

        strict_status, _, _  = diff_against_baseline(current, baseline, diff, threshold_pct=0.5)
        lenient_status, _, _ = diff_against_baseline(current, baseline, diff, threshold_pct=5.0)

        assert strict_status == "changed"
        assert lenient_status == "unchanged"
