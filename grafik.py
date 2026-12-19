"""Grafik pH per jam dengan tkinter.Canvas (tanpa dependensi tambahan).

Bisa dipakai untuk satu seri (simulasi biasa) atau beberapa seri
(perbandingan dua skenario). Garis batas opsional, misalnya acuan pH.
"""
import tkinter as tk

# Samakan dengan palet di gui.py (AKSEN, MERAH, TEKS_LEMAH, GARIS, dan WARNA_STATUS).
# Tidak diimpor dari gui.py supaya tidak terjadi import melingkar.
WARNA_SERI = ["#2F6B4F", "#8A5A00", "#3B5BA9", "#8E3B8A"]
WARNA_STATUS = {
    "MENTAH": "#5C635E",
    "FERMENTASI": "#8A5A00",
    "MATANG": "#2F6B4F",
    "BUSUK": "#B3261E",
}
WARNA_BATAS = "#B3261E"
WARNA_GRID = "#DAD6CC"
WARNA_TEKS = "#5C635E"
FONT = ("Segoe UI", 9)

PAD_KIRI, PAD_KANAN, PAD_ATAS, PAD_BAWAH = 52, 20, 24, 40


def skala(nilai, lo, hi, px_lo, px_hi):
    """Memetakan nilai dari rentang [lo, hi] ke piksel [px_lo, px_hi]."""
    if hi == lo:
        return (px_lo + px_hi) / 2
    rasio = (nilai - lo) / (hi - lo)
    return px_lo + rasio * (px_hi - px_lo)


def rentang_ph(series, batas=None):
    """Rentang pH (min, maks) dengan margin 10%. None kalau tidak ada data."""
    nilai = [r["ph"] for riwayat in series.values() for r in riwayat]
    if batas is not None:
        nilai.append(batas)
    if not nilai:
        return None
    lo, hi = min(nilai), max(nilai)
    margin = max((hi - lo) * 0.1, 0.1)
    return lo - margin, hi + margin


def jam_maksimum(series):
    """Jam terbesar dari semua seri. None kalau tidak ada data."""
    jam = [r["jam"] for riwayat in series.values() for r in riwayat]
    return max(jam) if jam else None


def titik_grafik(riwayat, jam_maks, ph_lo, ph_hi, x_kiri, x_kanan, y_atas, y_bawah):
    """Koordinat (x, y, status) untuk satu seri. Dipisah dari canvas supaya bisa diuji."""
    titik = []
    for r in riwayat:
        x = skala(r["jam"], 0, jam_maks, x_kiri, x_kanan)
        y = skala(r["ph"], ph_lo, ph_hi, y_bawah, y_atas)
        titik.append((x, y, r["status"]))
    return titik


class GrafikPH(tk.Canvas):
    def __init__(self, master, lebar=600, tinggi=280, **kwargs):
        kwargs.setdefault("bg", "#FFFFFF")
        kwargs.setdefault("highlightthickness", 0)
        super().__init__(master, width=lebar, height=tinggi, **kwargs)
        self._series = {}
        self._batas = None
        # Gambar ulang saat ukuran berubah, dan saat widget pertama kali tampil.
        self.bind("<Configure>", lambda _e: self.gambar())

    def set_data(self, series, batas_ph=None):
        """series: {nama_seri: riwayat}, dengan riwayat dari mesin.riwayat."""
        self._series = dict(series or {})
        self._batas = batas_ph
        self.gambar()

    def gambar(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w <= PAD_KIRI + PAD_KANAN + 10 or h <= PAD_ATAS + PAD_BAWAH + 10:
            return  # widget belum punya ukuran

        x_kiri, x_kanan = PAD_KIRI, w - PAD_KANAN
        y_atas, y_bawah = PAD_ATAS, h - PAD_BAWAH

        rentang = rentang_ph(self._series, self._batas)
        jam_maks = jam_maksimum(self._series)
        if rentang is None or jam_maks is None:
            self.create_text(w / 2, h / 2, text="Belum ada data", fill=WARNA_TEKS, font=FONT)
            return
        ph_lo, ph_hi = rentang

        # Sumbu Y: pH
        for i in range(5):
            nilai = ph_lo + (ph_hi - ph_lo) * i / 4
            y = skala(nilai, ph_lo, ph_hi, y_bawah, y_atas)
            self.create_line(x_kiri, y, x_kanan, y, fill=WARNA_GRID)
            self.create_text(x_kiri - 6, y, text=f"{nilai:.2f}", anchor="e", fill=WARNA_TEKS, font=FONT)

        # Sumbu X: jam
        for i in range(5):
            nilai = jam_maks * i / 4
            x = skala(nilai, 0, jam_maks, x_kiri, x_kanan)
            self.create_text(x, y_bawah + 14, text=f"{round(nilai)}", fill=WARNA_TEKS, font=FONT)
        self.create_text(x_kanan, h - 6, text="jam", anchor="e", fill=WARNA_TEKS, font=FONT)

        # Garis batas (acuan), opsional
        if self._batas is not None:
            y = skala(self._batas, ph_lo, ph_hi, y_bawah, y_atas)
            self.create_line(x_kiri, y, x_kanan, y, fill=WARNA_BATAS, dash=(6, 4))
            self.create_text(x_kanan, y - 4, text=f"batas {self._batas}",
                             anchor="e", fill=WARNA_BATAS, font=FONT)

        # Garis dan titik per seri, serta legenda di pojok kiri atas
        for idx, (nama, riwayat) in enumerate(self._series.items()):
            warna = WARNA_SERI[idx % len(WARNA_SERI)]
            titik = titik_grafik(riwayat, jam_maks, ph_lo, ph_hi, x_kiri, x_kanan, y_atas, y_bawah)
            if len(titik) > 1:
                koordinat = [c for x, y, _ in titik for c in (x, y)]
                self.create_line(*koordinat, fill=warna, width=2)
            for x, y, status in titik:
                self.create_oval(x - 3, y - 3, x + 3, y + 3,
                                 fill=WARNA_STATUS.get(status, warna), outline="")

            # Legenda di atas area grafik, supaya tidak menutupi garis
            lx, ly = x_kiri + idx * 170, 4
            self.create_rectangle(lx, ly + 2, lx + 10, ly + 10, fill=warna, outline="")
            self.create_text(lx + 16, ly + 6, text=nama, anchor="w", fill=WARNA_TEKS, font=FONT)


if __name__ == "__main__":
    # Contoh manual: dua seri dengan data acak sederhana.
    data = {
        "Skenario A": [{"jam": j, "ph": 5.0 - 0.02 * j, "status": "FERMENTASI"} for j in range(0, 61, 6)],
        "Skenario B": [{"jam": j, "ph": 5.0 - 0.03 * j, "status": "BUSUK" if j > 40 else "FERMENTASI"}
                       for j in range(0, 61, 6)],
    }
    root = tk.Tk()
    root.title("Contoh grafik pH")
    grafik = GrafikPH(root, lebar=640, tinggi=300)
    grafik.pack(fill="both", expand=True, padx=12, pady=12)
    grafik.set_data(data, batas_ph=3.5)
    root.mainloop()