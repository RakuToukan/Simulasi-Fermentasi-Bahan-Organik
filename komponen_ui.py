# Widget tkinter dengan sudut bulat. Tkinter tidak punya border-radius,
# jadi bentuknya digambar sendiri di Canvas.
import tkinter as tk
import tkinter.font as tkfont

RADIUS = 10


def kotak_bulat(kanvas, x1, y1, x2, y2, radius, **opsi):
    # Titik sudut ditulis ganda supaya polygon smooth tetap lurus di sisi dan melengkung di sudut.
    r = radius
    titik = [
        x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1,
        x2, y1 + r, x2, y1 + r, x2, y2 - r, x2, y2 - r, x2, y2,
        x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2, x1, y2,
        x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1,
    ]
    return kanvas.create_polygon(titik, smooth=True, **opsi)


class Kartu(tk.Frame):
    # Wadah bersudut bulat. Taruh widget di `kartu.isi`.
    # Padding minimal 4 px supaya isi persegi tidak menutupi lengkungan sudut.

    def __init__(self, induk, latar, warna, garis=None, padx=16, pady=16, radius=RADIUS):
        super().__init__(induk, bg=latar)
        self._warna = warna
        self._garis = garis
        self._radius = radius

        self._kanvas = tk.Canvas(self, bg=latar, highlightthickness=0, bd=0)
        self._kanvas.place(x=0, y=0, relwidth=1, relheight=1)

        self.isi = tk.Frame(self, bg=warna)
        self.isi.pack(fill="both", expand=True, padx=padx, pady=pady)

        self.bind("<Configure>", lambda _e: self._gambar())

    def atur_garis(self, warna):
        self._garis = warna
        self._gambar()

    def _gambar(self):
        lebar, tinggi = self.winfo_width(), self.winfo_height()
        self._kanvas.delete("all")
        if lebar > 4 and tinggi > 4:
            kotak_bulat(
                self._kanvas, 1, 1, lebar - 2, tinggi - 2, self._radius,
                fill=self._warna, outline=self._garis or self._warna,
            )


class TombolBulat(tk.Canvas):
    # Tombol bersudut bulat. Bisa diklik mouse, atau Tab lalu Spasi/Enter dari keyboard.
    # Ukurannya tetap dari teks awal (atau `lebar`), jadi ganti teks tidak menggeser layout.

    WARNA_NONAKTIF = "#ECEAE4"
    TEKS_NONAKTIF = "#7C827E"
    WARNA_FOKUS = "#1F2421"

    def __init__(
        self, induk, teks, perintah, latar, warna, warna_teks,
        warna_hover=None, garis=None, font=("Segoe UI", 10, "bold"),
        padx=12, pady=8, lebar=None, radius=RADIUS,
    ):
        huruf = tkfont.Font(font=font)
        baris = teks.split("\n")
        lebar = lebar or max(huruf.measure(b) for b in baris) + 2 * padx
        tinggi = huruf.metrics("linespace") * len(baris) + 2 * pady
        super().__init__(
            induk, width=lebar, height=tinggi, bg=latar,
            highlightthickness=0, bd=0, cursor="hand2", takefocus=1,
        )

        self._perintah = perintah
        self._font = font
        self._radius = radius
        self._teks = teks
        self._warna = warna
        self._warna_teks = warna_teks
        self._warna_hover = warna_hover or warna
        self._garis = garis
        self._aktif = True
        self._hover = False
        self._fokus = False

        self.bind("<Configure>", lambda _e: self._gambar())
        self.bind("<Enter>", lambda _e: self._set_hover(True))
        self.bind("<Leave>", lambda _e: self._set_hover(False))
        self.bind("<ButtonRelease-1>", self._klik)
        self.bind("<FocusIn>", lambda _e: self._set_fokus(True))
        self.bind("<FocusOut>", lambda _e: self._set_fokus(False))
        # "break" mencegah Enter ikut memicu shortcut Enter milik jendela.
        self.bind("<Return>", lambda e: (self._klik(e), "break")[1])
        self.bind("<space>", lambda e: (self._klik(e), "break")[1])

    def atur(self, teks=None, warna=None, warna_teks=None, warna_hover=None, garis=None, aktif=None):
        if teks is not None:
            self._teks = teks
        if warna is not None:
            self._warna = warna
        if warna_teks is not None:
            self._warna_teks = warna_teks
        if warna_hover is not None:
            self._warna_hover = warna_hover
        if garis is not None:
            self._garis = garis
        if aktif is not None:
            self._aktif = aktif
            self.configure(cursor="hand2" if aktif else "arrow")
        self._gambar()

    def _klik(self, _event=None):
        if self._aktif and self._perintah:
            self._perintah()

    def _set_hover(self, nilai):
        self._hover = nilai
        self._gambar()

    def _set_fokus(self, nilai):
        self._fokus = nilai
        self._gambar()

    def _gambar(self):
        lebar, tinggi = self.winfo_width(), self.winfo_height()
        self.delete("all")
        if lebar < 4 or tinggi < 4:
            return

        if not self._aktif:
            isi, teks, garis = self.WARNA_NONAKTIF, self.TEKS_NONAKTIF, self.WARNA_NONAKTIF
        else:
            isi = self._warna_hover if self._hover else self._warna
            teks = self._warna_teks
            garis = self._garis or isi
        if self._fokus:
            garis = self.WARNA_FOKUS

        kotak_bulat(
            self, 1, 1, lebar - 2, tinggi - 2, self._radius,
            fill=isi, outline=garis, width=2 if (self._garis or self._fokus) else 1,
        )
        self.create_text(
            lebar / 2, tinggi / 2, text=self._teks, fill=teks, font=self._font, justify="center",
        )
