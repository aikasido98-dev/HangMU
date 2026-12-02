"""The HTTPS front of the e2e run: a certificate for localhost, bytes passed through."""

import http.server
import socket
import ssl
import threading
import urllib.request
from pathlib import Path

from hangmu_devtools import tls


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def test_the_https_front_passes_a_page_through_with_a_certificate_for_localhost(
    tmp_path: Path,
) -> None:
    class Page(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"trang chao")

        def log_message(self, *_args: object) -> None:
            pass

    origin = http.server.HTTPServer(("127.0.0.1", 0), Page)
    threading.Thread(target=origin.serve_forever, daemon=True).start()
    cert, key = tls.certificate(tmp_path)
    front = _free_port()
    trusted = ssl.create_default_context(cafile=str(cert))  # checks the name localhost too
    try:
        with (
            tls.tls_front(front, origin.server_address[1], cert, key),
            urllib.request.urlopen(f"https://localhost:{front}/", context=trusted) as page,
        ):
            assert page.read() == b"trang chao"
    finally:
        origin.shutdown()
