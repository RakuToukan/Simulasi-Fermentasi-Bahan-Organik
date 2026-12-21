import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from usaha import BukuUsaha, hitung


class TestUsaha(unittest.TestCase):
    def setUp(self):
        self.data = hitung("Tape", 100000, 10000, 15000, 20000, 50000, 100, 3000)

    def test_hpp(self):
        self.assertEqual(self.data["hpp"], 1950)
        self.assertEqual(self.data["laba"], 105000)
        self.assertEqual(hitung("Tempe", 20, 0, 0, 0, 0, 2, 0)["laba"], -20)

    def test_invalid(self):
        for jumlah in (0, -1, 1.2):
            with self.assertRaises(ValueError):
                hitung("Tape", 0, 0, 0, 0, 0, jumlah, 0)

    def test_retry(self):
        requests = []

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                requests.append((data["id"], self.headers["X-Ragee-Token"]))
                self.send_response(200)
                self.end_headers()
                ack = data["id"] if len(requests) > 1 else "wrong"
                self.wfile.write(json.dumps({"id": ack}).encode())

        with tempfile.TemporaryDirectory() as tmp, HTTPServer(("127.0.0.1", 0), Handler) as server:
            path = Path(tmp) / "test.db"
            buku = BukuUsaha(path)
            buku.url = ""
            buku.simpan(self.data)
            buku = BukuUsaha(path)
            buku.url = f"http://127.0.0.1:{server.server_port}/"
            buku.token = "test"
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                for expected in (0, 1, 1):
                    buku.sinkron()
                    self.assertEqual(buku.riwayat()[0][1], expected)
                self.assertEqual(requests, [(buku.riwayat()[0][0]["id"], "test")] * 2)
            finally:
                server.shutdown()
