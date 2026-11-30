"""
Modul services: logika pengolahan data sawah (tanpa tampilan/UI).

Berisi:
  - Fungsi *args  : jumlahkan() untuk agregat data
  - Fungsi **kwargs: filter_data() menerima filter variatif
  - Lambda         : KUNCI_URUT untuk mapping kolom ke getter
  - Algoritma searching : linear_search_kata(), binary_search_id()
  - Algoritma sorting   : insertion_sort()
  - Class PengelolaSawah: mengelola seluruh siklus data
"""

from . import storage, validasi
from .models import Catatan


# ---------------------------------------------------------------
# FUNGSI LANJUTAN: *args
# ---------------------------------------------------------------
def jumlahkan(*angka):
    """
    Menjumlahkan sejumlah angka menggunakan *args.

    Dipakai untuk menghitung total hasil, biaya, pendapatan, dan laba
    dari daftar catatan yang panjangnya bervariasi.

    Args:
        *angka: sejumlah nilai numerik.

    Returns:
        float: hasil penjumlahan semua nilai.

    Contoh:
        jumlahkan(10, 20, 30) -> 60
        jumlahkan()           -> 0
    """
    total = 0
    for nilai in angka:
        total += nilai
    return total


# ---------------------------------------------------------------
# KAMUS LAMBDA: pemetaan nama kolom ke fungsi pengambil nilai
# ---------------------------------------------------------------
# Digunakan oleh insertion_sort() agar bisa mengurutkan kolom apa pun
# hanya dengan menyebutkan nama kolomnya sebagai string.
KUNCI_URUT = {
    "id"        : lambda c: c.id_catatan,
    "petak"     : lambda c: c.petak.lower(),
    "luas"      : lambda c: c.luas,
    "musim"     : lambda c: c.musim,
    "tanaman"   : lambda c: c.tanaman.lower(),
    "tgl_tanam" : lambda c: c.tgl_tanam,
    "tgl_panen" : lambda c: c.tgl_panen,
    "status"    : lambda c: c.status,
    "hasil_kg"  : lambda c: c.hasil_kg,
    "biaya"     : lambda c: c.biaya,
    "pendapatan": lambda c: c.pendapatan,
    "laba"      : lambda c: c.hitung_laba(),
}


# ---------------------------------------------------------------
# ALGORITMA SEARCHING
# ---------------------------------------------------------------
def linear_search_kata(data, kata):
    """
    Mencari catatan menggunakan Linear Search berdasarkan kata kunci.

    Setiap catatan diperiksa satu per satu dari awal hingga akhir.
    Catatan dianggap cocok jika kata kunci ditemukan pada salah satu
    dari: ID, nama petak, nama tanaman, atau kode musim.

    Kompleksitas waktu: O(n) — cocok untuk data yang tidak terurut.

    Args:
        data (list[Catatan]): daftar catatan yang akan dicari.
        kata (str)          : kata kunci pencarian (tidak case-sensitive).

    Returns:
        list[Catatan]: daftar catatan yang cocok.
    """
    kata  = kata.lower().strip()
    hasil = []
    for catatan in data:
        # Gabungkan beberapa field menjadi satu teks untuk diperiksa
        teks = (
            f"{catatan.id_catatan} {catatan.petak} "
            f"{catatan.tanaman} {catatan.musim} {catatan.status}"
        )
        if kata in teks.lower():
            hasil.append(catatan)
    return hasil


def binary_search_id(data, id_dicari):
    """
    Mencari catatan berdasarkan ID menggunakan Binary Search.

    Syarat: data HARUS sudah terurut berdasarkan id_catatan secara menaik.
    Dibandingkan Linear Search, Binary Search lebih efisien karena
    setiap langkah membuang setengah data yang tidak relevan.

    Kompleksitas waktu: O(log n).

    Args:
        data      (list[Catatan]): daftar catatan terurut berdasarkan ID.
        id_dicari (int)          : ID yang dicari.

    Returns:
        int: indeks catatan di dalam list, atau -1 jika tidak ditemukan.
    """
    awal  = 0
    akhir = len(data) - 1

    while awal <= akhir:
        tengah    = (awal + akhir) // 2
        id_tengah = data[tengah].id_catatan

        if id_tengah == id_dicari:
            return tengah           # ketemu
        elif id_tengah < id_dicari:
            awal = tengah + 1       # cari di bagian kanan
        else:
            akhir = tengah - 1      # cari di bagian kiri

    return -1  # tidak ditemukan


# ---------------------------------------------------------------
# ALGORITMA SORTING
# ---------------------------------------------------------------
def _harus_geser(nilai_kiri, nilai_kartu, turun):
    """
    Fungsi pembantu: menentukan apakah elemen kiri perlu digeser ke kanan.

    Args:
        nilai_kiri  : nilai elemen yang sudah ada di posisi kiri.
        nilai_kartu : nilai elemen yang sedang disisipkan.
        turun (bool): True = urutan menurun, False = urutan menaik.

    Returns:
        bool: True jika elemen kiri harus digeser.
    """
    if turun:
        return nilai_kiri < nilai_kartu  # urutan menurun: besar dulu
    return nilai_kiri > nilai_kartu      # urutan menaik : kecil dulu


def insertion_sort(data, kunci, turun=False):
    """
    Mengurutkan daftar catatan menggunakan algoritma Insertion Sort.

    Insertion Sort bekerja seperti menyusun kartu: ambil satu kartu,
    sisipkan ke posisi yang tepat di antara kartu yang sudah tersusun.

    Cocok untuk dataset kecil-menengah dan mudah dipahami.
    Data asli tidak diubah; fungsi mengembalikan salinan yang terurut.

    Kompleksitas waktu: O(n²) rata-rata, O(n) untuk data hampir terurut.

    Args:
        data  (list[Catatan])  : daftar catatan yang akan diurutkan.
        kunci (callable)       : fungsi/lambda pengambil nilai pembanding.
        turun (bool)           : False = menaik (default), True = menurun.

    Returns:
        list[Catatan]: salinan daftar yang sudah terurut.

    Raises:
        AssertionError: jika kunci bukan callable.
    """
    # Validasi: kunci harus berupa function atau lambda
    assert callable(kunci), "Parameter 'kunci' harus berupa function atau lambda"

    hasil = list(data)  # salin agar data asli tidak terubah

    for i in range(1, len(hasil)):
        kartu       = hasil[i]
        nilai_kartu = kunci(kartu)
        j           = i - 1

        # Geser elemen yang posisinya salah satu slot ke kanan
        while j >= 0 and _harus_geser(kunci(hasil[j]), nilai_kartu, turun):
            hasil[j + 1] = hasil[j]
            j -= 1

        hasil[j + 1] = kartu  # sisipkan kartu di posisi yang benar

    return hasil


# ---------------------------------------------------------------
# CLASS PENGELOLA DATA
# ---------------------------------------------------------------
class PengelolaSawah:
    """
    Class utama yang mengelola seluruh siklus data catatan sawah.

    Bertanggung jawab atas:
    - Memuat dan menyimpan data via modul storage
    - Validasi input via modul validasi
    - Operasi CRUD (tambah, ubah, hapus catatan)
    - Pencarian dan pengurutan data
    - Perhitungan agregat (total, ringkasan per musim)

    Atribut:
        nama_file    (str)         : path file CSV data.
        data         (list[Catatan]): semua catatan di memori, terurut ID.
        jumlah_rusak (int)         : jumlah baris file yang rusak saat dimuat.
    """

    def __init__(self, nama_file=storage.NAMA_FILE):
        """
        Memuat data dari file dan mengurutkannya berdasarkan ID.

        Args:
            nama_file (str): path file CSV; default dari storage.NAMA_FILE.
        """
        self.nama_file = nama_file
        daftar, self.jumlah_rusak = storage.muat_data(nama_file)
        # Pastikan data selalu terurut ID agar Binary Search bisa dipakai
        self.data = insertion_sort(daftar, KUNCI_URUT["id"])

    # --- Helpers ---

    def id_berikutnya(self):
        """
        Menghasilkan ID baru: ID terakhir + 1.

        Returns:
            int: ID berikutnya, mulai dari 1 jika data masih kosong.
        """
        if not self.data:
            return 1
        return self.data[-1].id_catatan + 1

    # --- Operasi CRUD ---

    def tambah_catatan(self, petak, luas, tahun, masa_tanam,
                       tanaman, tgl_tanam, biaya):
        """
        Memvalidasi input lalu menyimpan catatan musim tanam baru.

        Args:
            petak      (str): nama petak sawah.
            luas       (str): luas petak dalam m² (teks, akan dikonversi).
            tahun      (str): tahun tanam, misal "2026".
            masa_tanam (str): kode masa tanam: "MT1", "MT2", atau "MT3".
            tanaman    (str): jenis tanaman.
            tgl_tanam  (str): tanggal tanam format YYYY-MM-DD.
            biaya      (str): biaya awal dalam Rp (teks, boleh "0").

        Returns:
            Catatan: objek catatan baru yang sudah disimpan.

        Raises:
            ValueError: jika validasi input gagal atau petak+musim sudah ada.
        """
        petak     = validasi.wajib_isi(petak, "Nama petak")
        luas      = validasi.angka_positif(luas, "Luas")
        musim     = validasi.validasi_musim(tahun, masa_tanam)
        tanaman   = validasi.wajib_isi(tanaman, "Tanaman")
        tgl_tanam = validasi.validasi_tanggal(tgl_tanam, "Tanggal tanam")
        biaya     = validasi.angka_positif(biaya, "Biaya", boleh_nol=True)

        # Satu petak hanya boleh punya satu catatan per musim
        for c in self.data:
            if c.petak.lower() == petak.lower() and c.musim == musim:
                raise ValueError(
                    f'"{petak}" sudah punya catatan di musim {musim}'
                )

        catatan_baru = Catatan(
            id_catatan=self.id_berikutnya(), petak=petak, luas=luas,
            musim=musim, tanaman=tanaman, tgl_tanam=tgl_tanam, biaya=biaya,
        )
        self.data.append(catatan_baru)
        storage.tambah_baris(catatan_baru, self.nama_file)  # mode 'a'
        return catatan_baru

    def cari_catatan(self, id_catatan):
        """
        Mengambil satu catatan berdasarkan ID menggunakan Binary Search.

        Args:
            id_catatan (int): ID catatan yang dicari.

        Returns:
            Catatan: objek catatan yang ditemukan.

        Raises:
            ValueError: jika ID tidak ditemukan.
        """
        indeks = binary_search_id(self.data, id_catatan)
        if indeks == -1:
            raise ValueError(f"Catatan dengan ID {id_catatan} tidak ditemukan")
        return self.data[indeks]

    def tambah_biaya(self, id_catatan, jumlah):
        """
        Menambahkan biaya pada catatan yang sudah ada.

        Args:
            id_catatan (int): ID catatan yang akan diubah.
            jumlah     (str): jumlah biaya tambahan (teks, akan dikonversi).

        Raises:
            ValueError: jika jumlah tidak valid atau ID tidak ditemukan.
        """
        jumlah  = validasi.angka_positif(jumlah, "Biaya tambahan")
        catatan = self.cari_catatan(id_catatan)
        catatan.biaya += jumlah
        storage.simpan_semua(self.data, self.nama_file)  # mode 'w'

    def tandai_panen(self, id_catatan, tgl_panen, hasil_kg, pendapatan):
        """
        Mencatat hasil panen: tanggal, berat (kg), dan pendapatan (Rp).

        Args:
            id_catatan (int): ID catatan yang akan diupdate.
            tgl_panen  (str): tanggal panen format YYYY-MM-DD.
            hasil_kg   (str): berat hasil panen dalam kg (teks).
            pendapatan (str): pendapatan dari panen dalam Rp (teks).

        Raises:
            ValueError: jika catatan sudah dipanen, tanggal tidak valid, dll.
        """
        catatan = self.cari_catatan(id_catatan)
        if catatan.status == "Panen":
            raise ValueError("Catatan ini sudah ditandai Panen")

        tgl_panen  = validasi.validasi_tanggal(tgl_panen, "Tanggal panen")
        if tgl_panen < catatan.tgl_tanam:
            raise ValueError("Tanggal panen tidak boleh sebelum tanggal tanam")

        hasil_kg   = validasi.angka_positif(hasil_kg, "Hasil panen")
        pendapatan = validasi.angka_positif(pendapatan, "Pendapatan", boleh_nol=True)

        catatan.tgl_panen  = tgl_panen
        catatan.hasil_kg   = hasil_kg
        catatan.pendapatan = pendapatan
        catatan.status     = "Panen"
        storage.simpan_semua(self.data, self.nama_file)  # mode 'w'

    def hapus_catatan(self, id_catatan):
        """
        Menghapus satu catatan dari data dan file.

        Args:
            id_catatan (int): ID catatan yang akan dihapus.

        Raises:
            ValueError: jika ID tidak ditemukan.
        """
        indeks = binary_search_id(self.data, id_catatan)
        if indeks == -1:
            raise ValueError(f"Catatan dengan ID {id_catatan} tidak ditemukan")
        del self.data[indeks]
        storage.simpan_semua(self.data, self.nama_file)  # mode 'w'

    # --- Query & Agregat ---

    def filter_data(self, **filter_nilai):
        """
        Memfilter data menggunakan **kwargs.

        Setiap keyword argument dicocokkan dengan nama atribut Catatan.
        Contoh: filter_data(musim="2026-MT1", status="Panen")

        Args:
            **filter_nilai: pasangan atribut=nilai sebagai filter.

        Returns:
            list[Catatan]: daftar catatan yang lolos semua filter.
        """
        hasil = self.data
        for nama_atribut, nilai in filter_nilai.items():
            hasil = [c for c in hasil if getattr(c, nama_atribut) == nilai]
        return hasil

    def ambil_tampilan(self, kata="", kolom_urut="id", turun=False, **filter_nilai):
        """
        Menghasilkan data siap tampil: difilter, dicari, lalu diurutkan.

        Urutan proses: filter(**kwargs) → linear_search(kata) → insertion_sort.

        Args:
            kata        (str)  : kata kunci pencarian (Linear Search).
            kolom_urut  (str)  : nama kolom untuk pengurutan.
            turun       (bool) : True = menurun, False = menaik.
            **filter_nilai     : filter variatif menggunakan **kwargs.

        Returns:
            list[Catatan]: daftar catatan yang siap ditampilkan.
        """
        hasil = self.filter_data(**filter_nilai)
        if kata.strip():
            hasil = linear_search_kata(hasil, kata)
        return insertion_sort(hasil, KUNCI_URUT.get(kolom_urut, KUNCI_URUT["id"]), turun=turun)

    def daftar_musim(self):
        """
        Menghasilkan daftar musim unik yang ada di data, terurut.

        Returns:
            list[str]: misal ["2025-MT1", "2025-MT2", "2026-MT1"].
        """
        return sorted(set(c.musim for c in self.data))

    def daftar_petak(self):
        """
        Menghasilkan daftar nama petak unik yang ada di data, terurut.

        Returns:
            list[str]: misal ["Petak Barat", "Petak Utara"].
        """
        return sorted(set(c.petak for c in self.data))

    def hitung_total(self, daftar_catatan):
        """
        Menghitung total agregat dari daftar catatan menggunakan *args.

        Memanfaatkan fungsi jumlahkan() dengan unpacking list sebagai *args.

        Args:
            daftar_catatan (list[Catatan]): catatan yang akan dijumlahkan.

        Returns:
            dict: {'hasil_kg', 'biaya', 'pendapatan', 'laba'} dalam float.
        """
        return {
            "hasil_kg"  : jumlahkan(*[c.hasil_kg       for c in daftar_catatan]),
            "biaya"     : jumlahkan(*[c.biaya           for c in daftar_catatan]),
            "pendapatan": jumlahkan(*[c.pendapatan      for c in daftar_catatan]),
            "laba"      : jumlahkan(*[c.hitung_laba()   for c in daftar_catatan]),
        }

    def ringkasan_per_musim(self):
        """
        Menghitung total per musim untuk perbandingan antar musim.

        Returns:
            dict: {kode_musim: {'hasil_kg', 'biaya', 'pendapatan', 'laba'}}.
        """
        return {
            musim: self.hitung_total(self.filter_data(musim=musim))
            for musim in self.daftar_musim()
        }
