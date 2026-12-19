"""Perbandingan dua skenario fermentasi, tanpa GUI.

Setiap skenario dijalankan dengan MesinInkubator yang sama seperti biasa.
Output print dari simulasi dibungkam supaya tidak mengotori konsol atau GUI.
"""
import contextlib
import io
from dataclasses import dataclass

from models.kedelai import Kedelai
from models.mesin_inkubator import MesinInkubator
from models.singkong import Singkong


@dataclass
class Skenario:
    nama: str
    kelas_bahan: type
    berat: float
    suhu: float
    kedap_udara: bool


def jalankan_skenario(skenario: Skenario, jam: int, interval: int) -> MesinInkubator:
    bahan = skenario.kelas_bahan(berat_awal=skenario.berat)
    mesin = MesinInkubator(
        suhu_lingkungan=skenario.suhu,
        kedap_udara=skenario.kedap_udara,
        bahan=bahan,
    )
    with contextlib.redirect_stdout(io.StringIO()):
        mesin.jalankan_simulasi(jam=jam, interval_cetak=interval)
    return mesin


def jam_pertama(riwayat: list, status: str):
    """Jam pertama status tertentu muncul di riwayat. None kalau tidak pernah muncul.

    Akurasinya mengikuti interval cetak: dengan interval 1, hasilnya tepat per jam.
    """
    for r in riwayat:
        if r["status"] == status:
            return r["jam"]
    return None


def ringkas(mesin: MesinInkubator, nama: str) -> dict:
    riwayat = mesin.riwayat
    return {
        "nama": nama,
        "riwayat": riwayat,
        "status_akhir": mesin.status_akhir(),
        "ph_akhir": round(mesin.bahan.get_ph(), 2),
        "jam_matang": jam_pertama(riwayat, "MATANG"),
        "jam_busuk": jam_pertama(riwayat, "BUSUK"),
        "mesin": mesin,  # dipakai untuk menyimpan CSV/JSON/TXT, sama seperti simulasi biasa
    }


def bandingkan(a: Skenario, b: Skenario, jam: int, interval: int = 1) -> dict:
    """Menjalankan dua skenario dengan lama dan interval yang sama.

    Mengembalikan {"a": ringkasan_a, "b": ringkasan_b, "selisih_jam_matang": ...}.
    Selisih hanya ada kalau kedua skenario sama-sama mencapai MATANG.
    """
    ringkas_a = ringkas(jalankan_skenario(a, jam, interval), a.nama)
    ringkas_b = ringkas(jalankan_skenario(b, jam, interval), b.nama)

    selisih = None
    if ringkas_a["jam_matang"] is not None and ringkas_b["jam_matang"] is not None:
        selisih = ringkas_b["jam_matang"] - ringkas_a["jam_matang"]

    return {"a": ringkas_a, "b": ringkas_b, "selisih_jam_matang": selisih}


def format_ringkasan(hasil: dict) -> str:
    """Teks dua baris untuk label di GUI. Hanya membaca hasil dari bandingkan()."""
    def baris(r):
        matang = f"jam {r['jam_matang']}" if r["jam_matang"] is not None else "belum"
        return (f"{r['nama']}: status {r['status_akhir']}, pH {r['ph_akhir']:.2f}, "
                f"matang {matang}")

    teks = baris(hasil["a"]) + "\n" + baris(hasil["b"])
    if hasil["selisih_jam_matang"] is not None:
        teks += f"\nSelisih waktu matang: {hasil['selisih_jam_matang']} jam"
    return teks


if __name__ == "__main__":
    # Contoh: inkubator 30 °C dibandingkan suhu ruang tanpa sirkulasi (tape).
    hasil = bandingkan(
        Skenario("Inkubator 30 °C", Singkong, 0.3, 30.0, True),
        Skenario("Suhu ruang 31 °C", Singkong, 0.3, 31.0, False),
        jam=72,
    )
    for kunci in ("a", "b"):
        r = hasil[kunci]
        print(f"{r['nama']}: status={r['status_akhir']} pH={r['ph_akhir']} "
              f"matang={r['jam_matang']} busuk={r['jam_busuk']}")
    print("selisih jam matang:", hasil["selisih_jam_matang"])