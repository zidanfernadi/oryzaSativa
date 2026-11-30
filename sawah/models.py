"""
Modul models: mendefinisikan class Catatan dan fungsi dari_baris.

Satu objek Catatan merepresentasikan satu musim tanam pada satu petak sawah.
Contoh: Petak Utara, musim 2026-MT1, tanaman Padi, hasil 1600 kg.
"""

# Jumlah kolom yang harus ada di setiap baris file CSV
JUMLAH_KOLOM = 11


class Catatan:
    """
    Menyimpan data satu musim tanam di satu petak sawah.

    Atribut:
        id_catatan  (int)   : nomor unik catatan, dibuat otomatis
        petak       (str)   : nama petak, misal "Petak Utara"
        luas        (float) : luas petak dalam meter persegi
        musim       (str)   : kode musim, misal "2026-MT1"
        tanaman     (str)   : jenis tanaman, misal "Padi"
        tgl_tanam   (str)   : tanggal tanam format YYYY-MM-DD
        tgl_panen   (str)   : tanggal panen format YYYY-MM-DD, atau "-"
        status      (str)   : "Tanam" atau "Panen"
        hasil_kg    (float) : hasil panen dalam kilogram
        biaya       (float) : total biaya produksi (Rp)
        pendapatan  (float) : pendapatan dari hasil panen (Rp)
    """

    def __init__(self, id_catatan, petak, luas, musim, tanaman, tgl_tanam,
                 tgl_panen="-", status="Tanam", hasil_kg=0.0,
                 biaya=0.0, pendapatan=0.0):
        self.id_catatan  = id_catatan
        self.petak       = petak
        self.luas        = luas
        self.musim       = musim
        self.tanaman     = tanaman
        self.tgl_tanam   = tgl_tanam
        self.tgl_panen   = tgl_panen
        self.status      = status
        self.hasil_kg    = hasil_kg
        self.biaya       = biaya
        self.pendapatan  = pendapatan

    def hitung_laba(self):
        """Menghitung laba bersih: pendapatan dikurangi biaya."""
        return self.pendapatan - self.biaya

    def ke_baris(self):
        """
        Mengubah objek Catatan menjadi satu baris teks CSV.

        Return: string berformat kolom dipisah koma, siap ditulis ke file.
        """
        kolom = [
            str(self.id_catatan), self.petak, str(self.luas), self.musim,
            self.tanaman, self.tgl_tanam, self.tgl_panen, self.status,
            str(self.hasil_kg), str(self.biaya), str(self.pendapatan),
        ]
        return ",".join(kolom)


def dari_baris(baris):
    """
    Mengubah satu baris teks CSV menjadi objek Catatan.

    Args:
        baris (str): satu baris dari file data CSV.

    Returns:
        Catatan: objek yang sudah terisi.

    Raises:
        ValueError: jika jumlah kolom tidak sesuai atau tipe data salah.
    """
    kolom = baris.strip().split(",")
    if len(kolom) != JUMLAH_KOLOM:
        raise ValueError(
            f"Jumlah kolom harus {JUMLAH_KOLOM}, ditemukan {len(kolom)}"
        )

    return Catatan(
        id_catatan=int(kolom[0]),
        petak=kolom[1],
        luas=float(kolom[2]),
        musim=kolom[3],
        tanaman=kolom[4],
        tgl_tanam=kolom[5],
        tgl_panen=kolom[6],
        status=kolom[7],
        hasil_kg=float(kolom[8]),
        biaya=float(kolom[9]),
        pendapatan=float(kolom[10]),
    )
