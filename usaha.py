"""Catatan batch usaha dan antrean pengiriman persisten."""
import json
import os
import sqlite3
import threading
from http.client import HTTPException
from contextlib import closing
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler
from uuid import uuid4


def hitung(produk, bahan, tambahan, utilitas, kemasan, tenaga, jumlah, harga):
    biaya = (bahan, tambahan, utilitas, kemasan, tenaga)
    if produk not in ("Tape", "Tempe") or any(
        type(x) is not int or not 0 <= x <= 10**12 for x in (*biaya, jumlah, harga)
    ) or not jumlah or jumlah * harga > 10**14:
        raise ValueError("Periksa angka. Jumlah produk harus positif dan omzet maksimal 10¹⁴.")
    total = sum(biaya)
    omzet = harga * jumlah
    return dict(produk=produk, bahan=bahan, tambahan=tambahan, utilitas=utilitas,
                kemasan=kemasan, tenaga=tenaga, jumlah=jumlah, harga=harga,
                biaya=total, hpp=round(total / jumlah, 2), omzet=omzet, laba=omzet-total)


class TanpaRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class BukuUsaha:
    def __init__(self, path=Path(__file__).with_name("usaha.sqlite3")):
        self.path = path
        self.url = os.getenv("RAGEE_WEBHOOK", "").strip()
        self.token = os.getenv("RAGEE_TOKEN", "").strip()
        self.status = "Mode lokal" if not self.url else "Menunggu sinkronisasi"
        self.kunci = threading.Lock()
        self.revisi = 0

    def koneksi(self):
        db = sqlite3.connect(self.path, isolation_level=None)
        db.execute("""CREATE TABLE IF NOT EXISTS batch (
            id TEXT PRIMARY KEY, data TEXT NOT NULL, terkirim INTEGER DEFAULT 0)""")
        return db

    def simpan(self, hasil):
        data = dict(hasil, id=uuid4().hex, waktu=datetime.now().astimezone().isoformat(timespec="seconds"))
        with closing(self.koneksi()) as db:
            db.execute("INSERT INTO batch(id,data) VALUES (?,?)", (data["id"], json.dumps(data)))
        self.mulai_sinkron()

    def riwayat(self):
        with closing(self.koneksi()) as db:
            return [(json.loads(data), ok) for data, ok in
                    db.execute("SELECT data,terkirim FROM batch ORDER BY rowid DESC")]

    def kirim(self, data):
        u = urlsplit(self.url)
        if not self.token or not (u.scheme == "https" or
                (u.scheme == "http" and u.hostname in ("localhost", "127.0.0.1", "::1"))):
            raise ValueError
        req = Request(self.url, json.dumps(data).encode(),
                      {"Content-Type": "application/json", "X-Ragee-Token": self.token})
        with build_opener(TanpaRedirect()).open(req, timeout=10) as respons:
            if json.loads(respons.read(4096)) != {"id": data["id"]}:
                raise ValueError

    def mulai_sinkron(self):
        if self.url and not self.kunci.locked():
            threading.Thread(target=self.sinkron, daemon=True).start()

    def sinkron(self):
        if not self.kunci.acquire(False):
            return
        try:
            self.status = "Mengirim…"
            with closing(self.koneksi()) as db:
                while row := db.execute(
                    "SELECT data FROM batch WHERE terkirim=0 ORDER BY rowid LIMIT 1"
                ).fetchone():
                    data = json.loads(row[0])
                    self.kirim(data)
                    db.execute("UPDATE batch SET terkirim=1 WHERE id=?", (data["id"],))
                    self.revisi += 1
            self.status = "Sinkronisasi selesai"
        except (OSError, ValueError, sqlite3.Error, HTTPException):
            self.status = "Gagal sinkron. Cek koneksi, token dan workflow."
        finally:
            self.kunci.release()
