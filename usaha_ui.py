import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from usaha import hitung


def rp(n):
    return "Rp " + f"{n:,.0f}".replace(",", ".")


class PanelUsaha(tk.Toplevel):
    @classmethod
    def buka(cls, app):
        panel = getattr(app, "panel_usaha", None)
        if panel and panel.winfo_exists():
            panel.deiconify()
            panel.lift()
        else:
            app.panel_usaha = cls(app)

    def __init__(self, app):
        super().__init__(app, bg="white")
        self.title("Ragee • Usaha & HPP")
        self.buku = app.buku
        body = tk.Frame(self, bg="white", padx=20, pady=16)
        body.pack(fill="both", expand=True)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(1, weight=1)
        form = tk.Frame(body, bg="white")
        form.grid(row=0, column=0, sticky="nw", padx=(0, 22))
        tk.Label(form, text="Biaya per batch (Rp)", font=("Segoe UI", 12, "bold"),
                 bg="white").grid(columnspan=2, sticky="w", pady=(0, 8))
        self.produk = ttk.Combobox(form, values=["Tape", "Tempe"], state="readonly")
        self.produk.current(0)
        self.produk.grid(row=1, columnspan=2, sticky="ew")
        self.angka = []
        for i, nama in enumerate(["Bahan baku", "Bahan tambahan", "Listrik & air", "Kemasan",
                                  "Tenaga kerja", "Produk layak jual (pcs)", "Harga jual / pcs"], 2):
            tk.Label(form, text=nama, bg="white").grid(row=i, column=0, sticky="w", pady=3)
            var = tk.StringVar(value="0" if i < 7 else "")
            self.angka.append(var)
            ttk.Entry(form, textvariable=var, width=15, justify="right").grid(row=i, column=1)
            var.trace_add("write", self.preview)

        sisi = tk.Frame(body, bg="#E4EEE8", padx=18, pady=14)
        sisi.grid(row=0, column=1, sticky="nsew")
        self.info = tk.Label(sisi, justify="left", bg="#E4EEE8", fg="#255640",
                             font=("Segoe UI", 11, "bold"))
        self.info.pack(anchor="w")
        tk.Label(sisi, text="Estimasi jika semua produk terjual.", bg="#E4EEE8").pack(anchor="w")
        app._tombol_utama(sisi, "Simpan batch", self.simpan).pack(side="bottom", anchor="w")
        kolom = ["Tanggal & jam", "Produk", "Pcs", "Biaya", "Est. omzet", "Est. laba", "Sheets"]
        self.tabel = ttk.Treeview(body, columns=kolom, show="headings", height=6)
        for nama, lebar in zip(kolom, [135, 65, 55, 105, 105, 105, 85]):
            self.tabel.heading(nama, text=nama)
            self.tabel.column(nama, width=lebar, anchor="center")
        self.tabel.grid(row=1, columnspan=2, sticky="nsew", pady=12)
        scroll = ttk.Scrollbar(body, command=self.tabel.yview)
        scroll.grid(row=1, column=2, sticky="ns", pady=12)
        self.tabel.configure(yscrollcommand=scroll.set)
        self.status = tk.Label(body, bg="white")
        self.status.grid(row=2, columnspan=2, sticky="w")
        ttk.Button(body, text="Sinkronkan", command=self.buku.mulai_sinkron,
                   state="normal" if self.buku.url else "disabled").grid(row=2, column=1, sticky="e")
        self.preview()
        self.sebelum = None
        self.pantau()

    def baca(self):
        nilai = [v.get().strip() for v in self.angka]
        if not all(x.isdecimal() and len(x) <= 13 for x in nilai):
            raise ValueError("Isi angka bulat tanpa pemisah ribuan.")
        return hitung(self.produk.get(), *map(int, nilai))

    def preview(self, *_):
        try:
            d = self.baca()
            margin = f"{100*d['laba']/d['omzet']:.1f}%" if d["omzet"] else "—"
            teks = (f"Total biaya    {rp(d['biaya'])}\nHPP / pcs    {rp(d['hpp'])}\n"
                    f"Est. omzet    {rp(d['omzet'])}\nEst. laba    {rp(d['laba'])}\nMargin    {margin}")
        except ValueError as e:
            teks = str(e)
        self.info.config(text=teks, wraplength=350)

    def simpan(self):
        try:
            self.buku.simpan(self.baca())
        except (ValueError, sqlite3.Error) as e:
            messagebox.showerror("Gagal menyimpan", str(e), parent=self)
            return
        self.angka[-2].set("")
        self.sebelum = None
        self.refresh()

    def pantau(self):
        if self.sebelum != (self.buku.status, self.buku.revisi):
            self.refresh()
        self.after(1000, self.pantau)

    def refresh(self):
        self.sebelum = (self.buku.status, self.buku.revisi)
        try:
            rows = self.buku.riwayat()
        except sqlite3.Error as e:
            self.status.config(text=str(e))
            return
        self.tabel.delete(*self.tabel.get_children())
        for d, ok in rows:
            self.tabel.insert("", "end", values=(d["waktu"][:16].replace("T", " "), d["produk"],
                              d["jumlah"], rp(d["biaya"]), rp(d["omzet"]), rp(d["laba"]),
                              "Terkirim" if ok else "Antre"))
        self.status.config(text=f"{self.buku.status}  •  {sum(not ok for _, ok in rows)} batch dalam antrean")
