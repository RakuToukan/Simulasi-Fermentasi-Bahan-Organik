import contextlib
import io
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from config import Config
from exceptions import EksporGagalError, InputTidakValidError
from exporter import simpan_semua
from models.kedelai import Kedelai
from models.mesin_inkubator import SUHU_MAKS, SUHU_MIN, MesinInkubator
from models.singkong import Singkong

# Palet: netral hangat + satu aksen hijau (warna tempe/daun pisang).
# Warna status hanya dipakai untuk menandai status bahan, bukan dekorasi.
BG = "#F6F4EF"
PANEL = "#FFFFFF"
GARIS = "#DAD6CC"
TEKS = "#1F2421"
TEKS_LEMAH = "#5C635E"
AKSEN = "#2F6B4F"
AKSEN_HOVER = "#255640"
AKSEN_LEMBUT = "#E4EEE8"

WARNA_STATUS = {
    "MENTAH": "#5C635E",
    "FERMENTASI": "#8A5A00",
    "MATANG": "#2F6B4F",
    "BUSUK": "#B3261E",
}

FONT = "Segoe UI"

# Setiap bahan membawa syarat wadahnya sendiri: singkong anaerob, kedelai aerob.
# Kalau wadah salah, model langsung menandai BUSUK, jadi GUI mengaturnya otomatis.
BAHAN = {
    "singkong": {
        "kelas": Singkong,
        "label": "Singkong",
        "hasil": "Tape",
        "kedap_udara": True,
        "wadah": "Wadah kedap udara (anaerob)",
    },
    "kedelai": {
        "kelas": Kedelai,
        "label": "Kedelai",
        "hasil": "Tempe",
        "kedap_udara": False,
        "wadah": "Wadah berlubang, butuh udara (aerob)",
    },
}


class AplikasiFermentasi(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Simulasi Fermentasi")
        self.geometry("1040x720")
        self.minsize(900, 700)
        self.configure(bg=BG)

        self.mesin: MesinInkubator | None = None
        self.kunci_bahan_terakhir: str | None = None

        self.var_bahan = tk.StringVar(value="singkong")
        self.var_berat = tk.StringVar(value="0.3")
        self.var_suhu = tk.StringVar(value="30")
        self.var_jam = tk.StringVar(value="48")

        self._atur_gaya()
        self._bangun_header()

        isi = tk.Frame(self, bg=BG)
        isi.pack(fill="both", expand=True, padx=24, pady=(0, 24))
        isi.columnconfigure(1, weight=1)
        isi.rowconfigure(0, weight=1)

        self._bangun_form(isi)
        self._bangun_hasil(isi)
        self._ganti_bahan()

        self.bind("<Return>", lambda _e: self.jalankan())

    # ---------- gaya ----------
    def _atur_gaya(self):
        gaya = ttk.Style(self)
        gaya.theme_use("clam")
        gaya.configure(
            "Treeview",
            background=PANEL, fieldbackground=PANEL, foreground=TEKS,
            rowheight=26, font=(FONT, 10), borderwidth=0,
        )
        gaya.configure(
            "Treeview.Heading",
            background=BG, foreground=TEKS_LEMAH, font=(FONT, 9, "bold"),
            relief="flat", borderwidth=0,
        )
        gaya.map("Treeview", background=[("selected", AKSEN_LEMBUT)], foreground=[("selected", TEKS)])
        gaya.configure("Vertical.TScrollbar", background=BG, troughcolor=PANEL, borderwidth=0, arrowsize=12)

    # ---------- header ----------
    def _bangun_header(self):
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=24, pady=(20, 16))
        tk.Label(
            header, text="Simulasi Fermentasi", bg=BG, fg=TEKS, font=(FONT, 18, "bold"),
        ).pack(anchor="w")
        tk.Label(
            header,
            text="Pilih bahan, atur berat dan suhu inkubator, lalu lihat perubahan pH dan tekstur per jam.",
            bg=BG, fg=TEKS_LEMAH, font=(FONT, 10),
        ).pack(anchor="w", pady=(2, 0))

    # ---------- form kiri ----------
    def _bangun_form(self, induk):
        kartu = tk.Frame(induk, bg=PANEL, highlightbackground=GARIS, highlightthickness=1)
        kartu.grid(row=0, column=0, sticky="ns", padx=(0, 16))
        form = tk.Frame(kartu, bg=PANEL)
        form.pack(fill="both", expand=True, padx=20, pady=20)

        self._judul_field(form, "Bahan")
        pilihan = tk.Frame(form, bg=PANEL)
        pilihan.pack(fill="x", pady=(6, 0))
        self.tombol_bahan = {}
        for i, (kunci, info) in enumerate(BAHAN.items()):
            tombol = tk.Radiobutton(
                pilihan,
                text=f"{info['label']}\n→ {info['hasil']}",
                variable=self.var_bahan, value=kunci, command=self._ganti_bahan,
                indicatoron=False, width=13, pady=10, justify="center",
                font=(FONT, 10, "bold"), relief="flat", bd=0, cursor="hand2",
                highlightthickness=1, takefocus=True,
            )
            tombol.grid(row=0, column=i, padx=(0, 8) if i == 0 else 0, sticky="ew")
            self.tombol_bahan[kunci] = tombol
        pilihan.columnconfigure((0, 1), weight=1)

        self.label_wadah = tk.Label(
            form, text="", bg=PANEL, fg=TEKS_LEMAH, font=(FONT, 9),
            wraplength=250, justify="left", anchor="w",
        )
        self.label_wadah.pack(fill="x", pady=(8, 18))

        self.entry_berat, self.err_berat = self._field(
            form, "Berat bahan", "kg", self.var_berat, "Lebih dari 0.",
        )
        self.entry_suhu, self.err_suhu = self._field(
            form, "Suhu lingkungan", "°C", self.var_suhu,
            f"Rentang {SUHU_MIN:g}–{SUHU_MAKS:g} °C.",
        )
        self.entry_jam, self.err_jam = self._field(
            form, "Lama inkubasi", "jam", self.var_jam, "Bilangan bulat, lebih dari 0.",
        )

        self.tombol_jalan = tk.Button(
            form, text="Mulai inkubasi", command=self.jalankan,
            bg=AKSEN, fg="#FFFFFF", activebackground=AKSEN_HOVER, activeforeground="#FFFFFF",
            font=(FONT, 11, "bold"), relief="flat", bd=0, pady=10, cursor="hand2",
        )
        self.tombol_jalan.pack(fill="x", pady=(8, 8))
        self.tombol_jalan.bind("<Enter>", lambda _e: self.tombol_jalan.configure(bg=AKSEN_HOVER))
        self.tombol_jalan.bind("<Leave>", lambda _e: self.tombol_jalan.configure(bg=AKSEN))

        self.tombol_simpan = tk.Button(
            form, text="Simpan hasil (CSV, JSON, TXT)", command=self.simpan,
            bg=AKSEN_LEMBUT, fg=AKSEN, activebackground="#D3E3DA", activeforeground=AKSEN,
            disabledforeground="#7C827E", font=(FONT, 10, "bold"), relief="flat", bd=0,
            pady=8, cursor="hand2", state="disabled",
        )
        self.tombol_simpan.pack(fill="x")

    def _judul_field(self, induk, teks):
        tk.Label(induk, text=teks, bg=PANEL, fg=TEKS, font=(FONT, 10, "bold")).pack(anchor="w")

    def _field(self, induk, label, satuan, var, bantuan):
        self._judul_field(induk, label)
        baris = tk.Frame(induk, bg=PANEL, highlightbackground=GARIS, highlightcolor=AKSEN, highlightthickness=1)
        baris.pack(fill="x", pady=(6, 0))
        entry = tk.Entry(
            baris, textvariable=var, font=(FONT, 11), relief="flat", bd=0,
            bg=PANEL, fg=TEKS, insertbackground=TEKS,
        )
        entry.pack(side="left", fill="x", expand=True, padx=(10, 0), pady=7)
        tk.Label(baris, text=satuan, bg=PANEL, fg=TEKS_LEMAH, font=(FONT, 10)).pack(side="right", padx=10)
        entry.bind("<FocusIn>", lambda _e: baris.configure(highlightbackground=AKSEN))
        entry.bind("<FocusOut>", lambda _e: baris.configure(highlightbackground=GARIS))
        entry._bingkai = baris

        pesan = tk.Label(induk, text=bantuan, bg=PANEL, fg=TEKS_LEMAH, font=(FONT, 9), anchor="w")
        pesan.pack(fill="x", pady=(4, 14))
        pesan._bantuan = bantuan
        return entry, pesan

    # ---------- hasil kanan ----------
    def _bangun_hasil(self, induk):
        kanan = tk.Frame(induk, bg=BG)
        kanan.grid(row=0, column=1, sticky="nsew")
        kanan.columnconfigure(0, weight=1)
        kanan.rowconfigure(2, weight=1)

        ringkas = tk.Frame(kanan, bg=PANEL, highlightbackground=GARIS, highlightthickness=1)
        ringkas.grid(row=0, column=0, sticky="ew")
        self.nilai = {}
        for i, (kunci, label) in enumerate(
            [("status", "Status akhir"), ("ph", "pH akhir"), ("tekstur", "Tekstur akhir"), ("jam", "Total jam")]
        ):
            sel = tk.Frame(ringkas, bg=PANEL)
            sel.grid(row=0, column=i, sticky="w", padx=20, pady=14)
            tk.Label(sel, text=label, bg=PANEL, fg=TEKS_LEMAH, font=(FONT, 9)).pack(anchor="w")
            v = tk.Label(sel, text="–", bg=PANEL, fg=TEKS, font=(FONT, 16, "bold"))
            v.pack(anchor="w")
            self.nilai[kunci] = v
            ringkas.columnconfigure(i, weight=1)

        grafik = tk.Frame(kanan, bg=PANEL, highlightbackground=GARIS, highlightthickness=1)
        grafik.grid(row=1, column=0, sticky="ew", pady=(16, 16))
        self.judul_grafik = tk.Label(
            grafik, text="pH per jam", bg=PANEL, fg=TEKS, font=(FONT, 10, "bold"),
        )
        self.judul_grafik.pack(anchor="w", padx=16, pady=(12, 0))
        self.kanvas = tk.Canvas(grafik, bg=PANEL, height=190, highlightthickness=0)
        self.kanvas.pack(fill="x", padx=8, pady=(4, 8))
        self.kanvas.bind("<Configure>", lambda _e: self._gambar_grafik())

        tabel_kartu = tk.Frame(kanan, bg=PANEL, highlightbackground=GARIS, highlightthickness=1)
        tabel_kartu.grid(row=2, column=0, sticky="nsew")
        tk.Label(
            tabel_kartu, text="Riwayat per jam", bg=PANEL, fg=TEKS, font=(FONT, 10, "bold"),
        ).pack(anchor="w", padx=16, pady=(12, 6))
        wadah_tabel = tk.Frame(tabel_kartu, bg=PANEL)
        wadah_tabel.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        kolom = ("jam", "status", "ph", "tekstur")
        self.tabel = ttk.Treeview(wadah_tabel, columns=kolom, show="headings", height=6)
        for k, judul, lebar in [("jam", "JAM", 70), ("status", "STATUS", 140), ("ph", "pH", 90), ("tekstur", "TEKSTUR", 90)]:
            self.tabel.heading(k, text=judul, anchor="w")
            self.tabel.column(k, width=lebar, anchor="w")
        for status, warna in WARNA_STATUS.items():
            self.tabel.tag_configure(status, foreground=warna)
        gulir = ttk.Scrollbar(wadah_tabel, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=gulir.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        gulir.pack(side="right", fill="y")

    # ---------- perilaku ----------
    def _ganti_bahan(self):
        kunci = self.var_bahan.get()
        for k, tombol in self.tombol_bahan.items():
            aktif = k == kunci
            tombol.configure(
                bg=AKSEN if aktif else PANEL,
                fg="#FFFFFF" if aktif else TEKS,
                selectcolor=AKSEN,
                activebackground=AKSEN_HOVER if aktif else BG,
                activeforeground="#FFFFFF" if aktif else TEKS,
                highlightbackground=AKSEN if aktif else GARIS,
            )
        self.label_wadah.configure(text=BAHAN[kunci]["wadah"])

    def _tandai(self, entry, label, pesan=None):
        if pesan:
            label.configure(text=pesan, fg=WARNA_STATUS["BUSUK"])
            entry._bingkai.configure(highlightbackground=WARNA_STATUS["BUSUK"])
        else:
            label.configure(text=label._bantuan, fg=TEKS_LEMAH)
            entry._bingkai.configure(highlightbackground=GARIS)

    def _baca_input(self):
        hasil, ada_error = {}, False

        def angka(teks):
            return float(teks.strip().replace(",", "."))

        try:
            berat = angka(self.var_berat.get())
            if berat <= 0:
                raise ValueError
            hasil["berat"] = berat
            self._tandai(self.entry_berat, self.err_berat)
        except ValueError:
            self._tandai(self.entry_berat, self.err_berat, "Isi angka lebih dari 0, misalnya 0.3.")
            ada_error = True

        try:
            suhu = angka(self.var_suhu.get())
            if not SUHU_MIN <= suhu <= SUHU_MAKS:
                raise ValueError
            hasil["suhu"] = suhu
            self._tandai(self.entry_suhu, self.err_suhu)
        except ValueError:
            self._tandai(self.entry_suhu, self.err_suhu, f"Isi angka {SUHU_MIN:g}–{SUHU_MAKS:g}.")
            ada_error = True

        try:
            jam = int(self.var_jam.get().strip())
            if jam <= 0:
                raise ValueError
            hasil["jam"] = jam
            self._tandai(self.entry_jam, self.err_jam)
        except ValueError:
            self._tandai(self.entry_jam, self.err_jam, "Isi bilangan bulat lebih dari 0.")
            ada_error = True

        return None if ada_error else hasil

    def jalankan(self):
        data = self._baca_input()
        if data is None:
            return

        kunci = self.var_bahan.get()
        info = BAHAN[kunci]
        try:
            bahan = info["kelas"](berat_awal=data["berat"])
            mesin = MesinInkubator(
                suhu_lingkungan=data["suhu"], kedap_udara=info["kedap_udara"], bahan=bahan,
            )
            # Model mencetak laporan ke konsol; di GUI cukup tabel, jadi output ditahan.
            with contextlib.redirect_stdout(io.StringIO()):
                mesin.jalankan_simulasi(jam=data["jam"], interval_cetak=1)
        except InputTidakValidError as e:
            messagebox.showerror("Input tidak valid", str(e), parent=self)
            return

        self.mesin = mesin
        self.kunci_bahan_terakhir = kunci
        self._tampilkan_hasil()
        self.tombol_simpan.configure(state="normal")

    def _tampilkan_hasil(self):
        bahan = self.mesin.bahan
        status = self.mesin.status_akhir()
        self.nilai["status"].configure(text=status, fg=WARNA_STATUS.get(status, TEKS))
        self.nilai["ph"].configure(text=f"{bahan.get_ph():.2f}")
        self.nilai["tekstur"].configure(text=f"{bahan.get_tekstur():.1f}")
        self.nilai["jam"].configure(text=str(bahan.waktu_jam))

        self.tabel.delete(*self.tabel.get_children())
        for r in self.mesin.riwayat:
            self.tabel.insert(
                "", "end", values=(r["jam"], r["status"], f"{r['ph']:.2f}", f"{r['tekstur']:.1f}"),
                tags=(r["status"],),
            )

        nama = BAHAN[self.kunci_bahan_terakhir]["label"]
        self.judul_grafik.configure(text=f"pH per jam · {nama}")
        self._gambar_grafik()

    def _gambar_grafik(self):
        c = self.kanvas
        c.delete("all")
        lebar, tinggi = c.winfo_width(), int(c["height"])
        if lebar < 50:
            return

        if not self.mesin or not self.mesin.riwayat:
            c.create_text(
                lebar / 2, tinggi / 2, fill=TEKS_LEMAH, font=(FONT, 10),
                text="Belum ada simulasi. Isi form di kiri, lalu tekan Mulai inkubasi.",
            )
            return

        riwayat = self.mesin.riwayat
        kiri, kanan, atas, bawah = 44, lebar - 16, 12, tinggi - 28
        jam = [r["jam"] for r in riwayat]
        ph = [r["ph"] for r in riwayat]

        tampil_batas = self.kunci_bahan_terakhir == "singkong"
        y_min = min(ph + ([Config.PH_MINIMUM_AMAN] if tampil_batas else [])) - 0.2
        y_maks = max(ph + [7.0]) + 0.2
        x_maks = max(jam[-1], 1)

        def sx(x):
            return kiri + (x / x_maks) * (kanan - kiri)

        def sy(y):
            return bawah - (y - y_min) / (y_maks - y_min) * (bawah - atas)

        for i in range(5):
            nilai = y_min + (y_maks - y_min) * i / 4
            y = sy(nilai)
            c.create_line(kiri, y, kanan, y, fill="#EEEBE4")
            c.create_text(kiri - 8, y, text=f"{nilai:.1f}", anchor="e", fill=TEKS_LEMAH, font=(FONT, 8))
        for i in range(5):
            nilai = round(x_maks * i / 4)
            c.create_text(sx(nilai), bawah + 14, text=f"{nilai} j", fill=TEKS_LEMAH, font=(FONT, 8))

        if tampil_batas:
            y = sy(Config.PH_MINIMUM_AMAN)
            c.create_line(kiri, y, kanan, y, fill=WARNA_STATUS["BUSUK"], dash=(4, 3))
            c.create_text(
                kanan, y - 8, anchor="e", fill=WARNA_STATUS["BUSUK"], font=(FONT, 8),
                text=f"Batas aman pH {Config.PH_MINIMUM_AMAN}",
            )

        titik = [(sx(0), sy(7.0))] + [(sx(j), sy(p)) for j, p in zip(jam, ph)]
        c.create_line(*[v for t in titik for v in t], fill=AKSEN, width=2, smooth=False)

    def simpan(self):
        if not self.mesin:
            return
        folder = filedialog.askdirectory(parent=self, title="Pilih folder untuk menyimpan hasil")
        if not folder:
            return
        nama_dasar = BAHAN[self.kunci_bahan_terakhir]["hasil"].lower()
        try:
            file = simpan_semua(self.mesin, folder=folder, nama_dasar=nama_dasar)
            messagebox.showinfo("Hasil tersimpan", "\n".join(file.values()), parent=self)
        except EksporGagalError as e:
            tersimpan = "\n".join(e.file_tersimpan.values()) or "Tidak ada."
            messagebox.showerror(
                "Sebagian gagal disimpan", f"{e}\n\nFile yang berhasil:\n{tersimpan}", parent=self,
            )


if __name__ == "__main__":
    AplikasiFermentasi().mainloop()
