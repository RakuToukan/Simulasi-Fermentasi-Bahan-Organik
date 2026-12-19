class Tape:
    GLUKOSA_AWAL_PER_KG = 190.0          # 200 x 1.11 x 0.85 = 190 dipakai sebagai batas bawah
    LAJU_GLUKOSA_PER_KG_JAM = 2.1        # konsumsi gula 66-83% pada 72 jam
    YIELD_ETANOL = 0.27                  # efisiensi 52,94% x teoretis 0,511 g/g
    PH_AWAL = 5.0                        # Arnata
    LAJU_PH_PER_JAM = 0.02               # pH 5,0 - 3,55 : 72 jam
    BUSUK_SETELAH_JAM = 120              # kematian sel pada 120 jam
    SUHU_MIN = 20.0                      # Jayanti dan Ramadhani 
    SUHU_MAKS = 45.4                     # Salvado

class Tempe:
    MATANG_JAM = 32                      # matang jam 31-32 pada 27±0,5 °C dengan sirkulasi udara
    BUSUK_SETELAH_JAM = 100              # busuk mulai jam 100 pada kondisi yang sama
    PH_AWAL = 6.3                        # pH kontrol kedelai 6,30
    LAJU_PH_PER_JAM = 0.01               # ,18 - 6,3 : 72 jam 
    SUHU_MIN = 12.0                      # Jurnal Majemuk 2024 
    SUHU_MAKS = 42.0                     # ===========

# Batas validasi input di mesin inkubator 
SUHU_INKUBATOR_MIN = 0.0
SUHU_INKUBATOR_MAKS = 100.0