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

from screenshot import port_is_open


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
