"""Ilustrasi 2D singkong dan kedelai yang berubah mengikuti status dan jam simulasi.

Hanya membaca hasil model. Tidak mengubah perhitungan, config, atau status.
"""
import math

from config import Tempe

WARNA_SINGKONG = {
    "MENTAH": "#EFE8D0",
    "FERMENTASI": "#E9D78F",
    "MATANG": "#D9A441",
    "BUSUK": "#3B3426",
}
WARNA_KEDELAI = "#E2CF96"
WARNA_KEDELAI_BUSUK = "#2E2E2E"
WARNA_MISEL = "#FFFFFF"
WARNA_JAMUR = "#9BE36B"
WARNA_GELEMBUNG = "#DFE9F5"
WARNA_GELEMBUNG_GARIS = "#9DB2CC"
WARNA_WADAH = "#C4C9D2"
WARNA_WADAH_GARIS = "#8A94A3"
WARNA_TOPLES_TUTUP = "#5B6474"
WARNA_TEKS = "#5C635E"
FONT = "Segoe UI"


def gambar_ilustrasi(c, w, h, bahan, status, jam, frame=0, kedap_udara=True):
    c.delete("all")
    if w < 60 or h < 40:
        return
    if bahan == "singkong":
        _gambar_singkong(c, w, h, status, frame, kedap_udara)
    else:
        _gambar_kedelai(c, w, h, status, jam, frame)


def _campur(warna_a, warna_b, t):
    a = [int(warna_a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(warna_b[i:i + 2], 16) for i in (1, 3, 5)]
    hasil = [round(x + (y - x) * t) for x, y in zip(a, b)]
    return "#{:02X}{:02X}{:02X}".format(*hasil)


def _gelap(warna):
    return _campur(warna, "#000000", 0.25)


def _terang(warna):
    return _campur(warna, "#FFFFFF", 0.45)


def _gambar_singkong(c, w, h, status, frame, kedap_udara):
    cx, cy = w / 2, h / 2 - 6

    if kedap_udara:
        c.create_rectangle(w * 0.22, h * 0.22, w * 0.78, h * 0.82,
                           outline=WARNA_WADAH_GARIS, width=2, fill="#F3F5F8")
        c.create_rectangle(w * 0.2, h * 0.14, w * 0.8, h * 0.22,
                           fill=WARNA_TOPLES_TUTUP, outline="")
        label = "Wadah kedap udara"
    else:
        c.create_arc(w * 0.2, h * 0.3, w * 0.8, h * 0.82, start=180, extent=180,
                     fill=WARNA_WADAH, outline=WARNA_WADAH_GARIS, width=2)
        c.create_line(w * 0.2, h * 0.3, w * 0.8, h * 0.3, fill=WARNA_WADAH_GARIS, width=2)
        label = "Wadah terbuka"
    c.create_text(w / 2, h - 10, text=label, fill=WARNA_TEKS, font=(FONT, 8))

    warna = WARNA_SINGKONG.get(status, WARNA_SINGKONG["MENTAH"])
    potongan = [(-0.22, 0.02, 1.0), (0.0, -0.06, 1.1), (0.22, 0.0, 0.95),
                (-0.1, 0.16, 0.9), (0.14, 0.17, 1.0)]
    for dx, dy, skala in potongan:
        x = cx + dx * w
        y = cy + dy * h
        rx, ry = 0.13 * w * skala, 0.08 * h * skala
        c.create_oval(x - rx, y - ry + 4, x + rx, y + ry + 4, fill=_gelap(warna), outline="")
        c.create_oval(x - rx, y - ry, x + rx, y + ry, fill=warna, outline="#8A7A4A")
        c.create_oval(x - rx * 0.5, y - ry * 0.6, x - rx * 0.1, y - ry * 0.1,
                      fill=_terang(warna), outline="")

    if status == "FERMENTASI" and kedap_udara:
        for i in range(6):
            x = w * (0.3 + 0.08 * i)
            y = h * 0.75 - ((frame * 3 + i * 19) % max(int(h * 0.55), 1))
            c.create_oval(x - 3, y - 3, x + 3, y + 3,
                          fill=WARNA_GELEMBUNG, outline=WARNA_GELEMBUNG_GARIS)

    if status == "BUSUK":
        for x, y, r in [(0.3, 0.42, 6), (0.62, 0.5, 7), (0.46, 0.62, 5), (0.72, 0.36, 4)]:
            c.create_oval(w * x - r, h * y - r, w * x + r, h * y + r,
                          fill=WARNA_JAMUR, outline="")


def _gambar_kedelai(c, w, h, status, jam, frame):
    c.create_rectangle(w * 0.08, h * 0.2, w * 0.92, h * 0.8,
                       fill="#6B4D2C", outline="#8A6A3E", width=2)

    if status == "BUSUK":
        warna_dasar = WARNA_KEDELAI_BUSUK
        selimut = 0.0
    elif status == "MATANG":
        warna_dasar = WARNA_KEDELAI
        selimut = 1.0
    elif status == "FERMENTASI":
        warna_dasar = WARNA_KEDELAI
        # Miselium tumbuh sesuai jam menuju MATANG_JAM; denyut kecil supaya terlihat hidup
        selimut = min(jam / Tempe.MATANG_JAM, 1.0) * 0.9 + 0.02 * math.sin(frame * 0.8)
    else:
        warna_dasar = WARNA_KEDELAI
        selimut = 0.0
    selimut = max(0.0, min(selimut, 1.0))

    for i in range(6):
        kolom, baris = i % 3, i // 3
        x0 = w * (0.14 + kolom * 0.27)
        y0 = h * (0.28 + baris * 0.26)
        x1 = x0 + w * 0.21
        y1 = y0 + h * 0.2
        c.create_rectangle(x0, y0, x1, y1, fill=warna_dasar, outline="#C9B27A")

        if status == "BUSUK":
            for px, py in [(0.3, 0.4), (0.65, 0.6)]:
                r = 3
                c.create_oval(x0 + px * (x1 - x0) - r, y0 + py * (y1 - y0) - r,
                              x0 + px * (x1 - x0) + r, y0 + py * (y1 - y0) + r,
                              fill=WARNA_JAMUR, outline="")
        elif selimut > 0:
            jumlah = int(selimut * 36)
            for k in range(jumlah):
                px = x0 + ((k * 0.618 + i * 0.37) % 1) * (x1 - x0)
                py = y0 + ((k * 0.414 + i * 0.61) % 1) * (y1 - y0)
                c.create_oval(px - 4, py - 4, px + 4, py + 4,
                              fill=WARNA_MISEL, outline="")