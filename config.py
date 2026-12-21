class Tape:
    GLUKOSA_AWAL_PER_KG = 178.0          # 200 (20% x 1000g(1kg)) x 1.11 (kimia (Glukosa : Unit ulang pati = 180 : 162)) x 0.80 (80%) = 177.6 atau 178 dipakai sebagai batas bawah (Nandiyanto 2018)
    LAJU_GLUKOSA_PER_KG_JAM = 1.63       # konsumsi gula 66(yg dipakai)-83% pada 72 jam (Arnata 2013) -> 0,66 x 178 : 72 = 1.63
    YIELD_ETANOL = 0.27                  # efisiensi 52,94% x teoretis 0,511 g/g (Arnata 2013)
    PH_AWAL = 5.0                        # Arnata 2013
    LAJU_PH_PER_JAM = 0.02               # pH (5,0 - 3,55) : 72 jam (Arnata 2013)
    BUSUK_SETELAH_JAM = 120              # kematian sel pada 120 jam (Kustyawati 2017)
    SUHU_MIN = 20.0                      # Jayanti dan Ramadhani 
    SUHU_MAKS = 45.4                     # Salvado

class Tempe:
    MATANG_JAM = 32                      # matang jam 31-33 pada 27±0,5 °C dengan sirkulasi udara (Dwiatmaka 2022)
    BUSUK_SETELAH_JAM = 100              # busuk mulai jam 100 pada kondisi yang sama (Dwiatmaka 2022)
    PH_AWAL = 6.3                        # pH kontrol kedelai 6,30 (Handoyo n Morita)
    LAJU_PH_PER_JAM = 0.01               # (7,18 - 6,3) : 72 jam (Handoyo n Morita)
    SUHU_MIN = 12.0                      # Jurnal Majemuk 2024 
    SUHU_MAKS = 42.0                     # ===========

# Batas validasi input di mesin inkubator 
SUHU_INKUBATOR_MIN = 0.0
SUHU_INKUBATOR_MAKS = 100.0