"""
tes_sawah.py: Unit test untuk sistem oryzaSativa (Tkinter version).

Menguji logika data pada modul services dan storage TANPA menjalankan UI.
Jalankan dengan: python3 tes_sawah.py

Class pengujian:
  - TestPengolahanData   : CRUD, validasi, panen, agregat
  - TestSearchSortFile   : searching, sorting, filter, file handling
"""

import os
import tempfile
import unittest

from sawah import storage
from sawah.services import (
    PengelolaSawah,
    binary_search_id,
    insertion_sort,
    jumlahkan,
    linear_search_kata,
    KUNCI_URUT,
)


# ==============================================================
# Class 1: Pengujian Pengelolaan Data (CRUD & Validasi)
# ==============================================================
class TestPengolahanData(unittest.TestCase):
    """
    Menguji tambah catatan, validasi input, panen, dan perhitungan laba.

    Setiap test menggunakan file sementara yang bersih agar tidak
    saling mengganggu dan tidak mengubah data_sawah.csv asli.
    """

    def setUp(self):
        """Test fixture: buat file sementara bersih untuk setiap test."""
        self.folder    = tempfile.TemporaryDirectory()
        self.nama_file = os.path.join(self.folder.name, "data_uji.csv")
        self.pengelola = PengelolaSawah(nama_file=self.nama_file)

    def tearDown(self):
        """Hapus folder sementara setelah setiap test selesai."""
        self.folder.cleanup()

    # --- Helper: tambah satu catatan contoh ---
    def _tambah(self, petak="Petak A", tahun="2026", masa="MT1", tanaman="Padi"):
        """Tambah satu catatan contoh dengan nilai default yang valid."""
        return self.pengelola.tambah_catatan(
            petak=petak, luas="2000", tahun=tahun, masa_tanam=masa,
            tanaman=tanaman, tgl_tanam="2026-01-10", biaya="1000000"
        )

    # ---- Test 1 ----
    def test_tambah_catatan_berhasil(self):
        """Tambah catatan valid -> ID = 1, musim = '2026-MT1', data ada 1."""
        catatan = self._tambah()
        self.assertEqual(catatan.id_catatan, 1)
        self.assertEqual(catatan.musim, "2026-MT1")
        self.assertEqual(len(self.pengelola.data), 1)

    # ---- Test 2 ----
    def test_luas_negatif_ditolak(self):
        """Luas negatif harus menghasilkan ValueError."""
        with self.assertRaises(ValueError):
            self.pengelola.tambah_catatan(
                petak="Petak A", luas="-5", tahun="2026", masa_tanam="MT1",
                tanaman="Padi", tgl_tanam="2026-01-10", biaya="0"
            )

    # ---- Test 3 ----
    def test_petak_kosong_ditolak(self):
        """Nama petak kosong/spasi harus menghasilkan ValueError."""
        with self.assertRaises(ValueError):
            self.pengelola.tambah_catatan(
                petak="   ", luas="2000", tahun="2026", masa_tanam="MT1",
                tanaman="Padi", tgl_tanam="2026-01-10", biaya="0"
            )

    # ---- Test 4 ----
    def test_petak_sama_musim_sama_ditolak(self):
        """Petak yang sama dengan musim yang sama tidak boleh ditambah dua kali."""
        self._tambah()
        with self.assertRaises(ValueError):
            self._tambah()  # duplikat -> harus ditolak

    # ---- Test 5 ----
    def test_tandai_panen_dan_hitung_laba(self):
        """
        Setelah panen dicatat: status = 'Panen' dan laba dihitung benar.
        Laba = pendapatan (9.000.000) - biaya (1.000.000) = 8.000.000
        """
        catatan = self._tambah()
        self.pengelola.tandai_panen(
            catatan.id_catatan, "2026-04-20", "1500", "9000000"
        )
        self.assertEqual(catatan.status, "Panen")
        self.assertEqual(catatan.hitung_laba(), 8_000_000.0)

    # ---- Test 6 ----
    def test_jumlahkan_args(self):
        """jumlahkan() harus bisa menerima jumlah argumen berapa pun (*args)."""
        self.assertEqual(jumlahkan(10, 20), 30)
        self.assertEqual(jumlahkan(10, 20, 30, 40), 100)
        self.assertEqual(jumlahkan(), 0)   # tanpa argumen -> 0

    # ---- Test 7 ----
    def test_hapus_catatan(self):
        """Hapus catatan -> data berkurang 1 dan ID tidak ditemukan lagi."""
        catatan = self._tambah()
        self.pengelola.hapus_catatan(catatan.id_catatan)
        self.assertEqual(len(self.pengelola.data), 0)

    # ---- Test 8 ----
    def test_hapus_id_tidak_ada(self):
        """Hapus ID yang tidak ada harus menghasilkan ValueError."""
        with self.assertRaises(ValueError):
            self.pengelola.hapus_catatan(999)


# ==============================================================
# Class 2: Pengujian Searching, Sorting, Filter & File Handling
# ==============================================================
class TestSearchSortFile(unittest.TestCase):
    """
    Menguji searching (linear & binary), sorting (insertion sort),
    filter **kwargs, dan persistensi data ke file.
    """

    def setUp(self):
        """
        Test fixture: buat 3 catatan contoh di file sementara.
        Data: Petak Utara (Padi), Petak Selatan (Jagung), Petak Barat (Padi).
        """
        self.folder    = tempfile.TemporaryDirectory()
        self.nama_file = os.path.join(self.folder.name, "data_uji.csv")
        self.pengelola = PengelolaSawah(nama_file=self.nama_file)

        # Tambah 3 catatan contoh
        for petak, luas, tahun, masa, tanaman in [
            ("Petak Utara",   "3000", "2026", "MT1", "Padi"),
            ("Petak Selatan", "1000", "2026", "MT1", "Jagung"),
            ("Petak Barat",   "2000", "2026", "MT2", "Padi"),
        ]:
            self.pengelola.tambah_catatan(
                petak=petak, luas=luas, tahun=tahun, masa_tanam=masa,
                tanaman=tanaman, tgl_tanam="2026-01-10", biaya="0"
            )

    def tearDown(self):
        """Hapus folder sementara setelah setiap test selesai."""
        self.folder.cleanup()

    # ---- Test 1 ----
    def test_linear_search_kata(self):
        """Linear Search 'jagung' harus menemukan tepat 1 catatan (Petak Selatan)."""
        hasil = linear_search_kata(self.pengelola.data, "jagung")
        self.assertEqual(len(hasil), 1)
        self.assertEqual(hasil[0].petak, "Petak Selatan")

    # ---- Test 2 ----
    def test_linear_search_tidak_ditemukan(self):
        """Linear Search kata yang tidak ada harus mengembalikan list kosong."""
        hasil = linear_search_kata(self.pengelola.data, "cabai")
        self.assertEqual(hasil, [])

    # ---- Test 3 ----
    def test_binary_search_id(self):
        """Binary Search ID 3 harus ada di indeks 2; ID 99 harus mengembalikan -1."""
        self.assertEqual(binary_search_id(self.pengelola.data, 3), 2)
        self.assertEqual(binary_search_id(self.pengelola.data, 99), -1)

    # ---- Test 4 ----
    def test_insertion_sort_menaik_dan_menurun(self):
        """Insertion Sort luas menaik [1000,2000,3000] dan menurun [3000,2000,1000]."""
        menaik  = insertion_sort(self.pengelola.data, KUNCI_URUT["luas"])
        menurun = insertion_sort(self.pengelola.data, KUNCI_URUT["luas"], turun=True)
        self.assertEqual([c.luas for c in menaik],  [1000.0, 2000.0, 3000.0])
        self.assertEqual([c.luas for c in menurun], [3000.0, 2000.0, 1000.0])

    # ---- Test 5 ----
    def test_filter_data_kwargs(self):
        """
        filter_data(**kwargs) dengan musim='2026-MT1' dan tanaman='Padi'
        harus mengembalikan tepat 1 catatan (Petak Utara).
        """
        hasil = self.pengelola.filter_data(musim="2026-MT1", tanaman="Padi")
        self.assertEqual(len(hasil), 1)
        self.assertEqual(hasil[0].petak, "Petak Utara")

    # ---- Test 6 ----
    def test_data_tersimpan_permanen(self):
        """
        Buka ulang pengelola dengan file yang sama -> data harus tetap 3 catatan.
        Membuktikan persistensi file CSV berfungsi.
        """
        pengelola_baru = PengelolaSawah(nama_file=self.nama_file)
        self.assertEqual(len(pengelola_baru.data), 3)

    # ---- Test 7 ----
    def test_baris_rusak_dilewati(self):
        """
        File dengan baris corrupt tidak boleh crash; baris rusak dilewati
        dan dihitung sebagai jumlah_rusak.
        """
        with open(self.nama_file, "a") as f:
            f.write("ini,baris,rusak\n")                                  # 3 kolom
            f.write("x,Petak Z,abc,2026-MT1,Padi,2026-01-01,-,Tanam,0,0,0\n")  # id bukan int
        pengelola_baru = PengelolaSawah(nama_file=self.nama_file)
        self.assertEqual(len(pengelola_baru.data), 3)        # tetap 3
        self.assertEqual(pengelola_baru.jumlah_rusak, 2)     # 2 baris rusak

    # ---- Test 8 ----
    def test_file_hilang_dibuat_baru(self):
        """
        muat_data() pada file yang belum ada -> file baru dibuat otomatis
        dan data kosong dikembalikan (tidak raise exception).
        """
        nama_baru = os.path.join(self.folder.name, "belum_ada.csv")
        daftar, rusak = storage.muat_data(nama_baru)
        self.assertEqual(daftar, [])
        self.assertTrue(os.path.exists(nama_baru))


if __name__ == "__main__":
    unittest.main(verbosity=2)
