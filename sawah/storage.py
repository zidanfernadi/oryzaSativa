"""
Modul storage: membaca dan menyimpan data catatan sawah ke file CSV.

Semua operasi file menggunakan context manager  with open()  agar file
selalu ditutup secara otomatis, bahkan saat terjadi error.

Mode file yang digunakan:
  'x'  -> membuat file baru (gagal jika sudah ada, sehingga data lama aman)
  'r'  -> membaca seluruh data saat aplikasi dibuka
  'a'  -> menambah satu baris di akhir file (tambah catatan baru)
  'w'  -> menulis ulang semua data (setelah ubah atau hapus catatan)
"""

import os
from .models import dari_baris

# --- Path file data ---
# File data berada di folder utama proyek (satu tingkat di atas package ini)
FOLDER_PROYEK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMA_FILE     = os.path.join(FOLDER_PROYEK, "data_sawah.csv")

# Header kolom CSV
HEADER = (
    "id,petak,luas,musim,tanaman,tgl_tanam,"
    "tgl_panen,status,hasil_kg,biaya,pendapatan"
)


def buat_file_jika_belum_ada(nama_file=NAMA_FILE):
    """
    Membuat file CSV baru dengan baris header menggunakan mode 'x'.

    Mode 'x' (exclusive creation) memastikan file lama tidak pernah tertimpa.
    Jika file sudah ada, exception FileExistsError diabaikan.

    Args:
        nama_file (str): path lengkap file yang akan dibuat.
    """
    try:
        with open(nama_file, "x") as file:
            file.write(HEADER + "\n")
    except FileExistsError:
        pass  # file sudah ada, data lama aman


def muat_data(nama_file=NAMA_FILE):
    """
    Membaca semua catatan dari file CSV menggunakan mode 'r'.

    Baris yang rusak (jumlah kolom salah, tipe data tidak valid) dilewati
    dan dihitung agar UI bisa menampilkan peringatan tanpa crash.

    Args:
        nama_file (str): path file CSV yang akan dibaca.

    Returns:
        tuple: (list[Catatan], int) -> daftar catatan valid dan jumlah baris rusak.

    Raises:
        Tidak melempar exception ke luar; FileNotFoundError ditangani di dalam.
    """
    daftar_catatan = []
    jumlah_rusak   = 0

    try:
        with open(nama_file, "r") as file:
            for nomor, baris in enumerate(file):
                if nomor == 0 or baris.strip() == "":
                    continue  # lewati baris header dan baris kosong
                try:
                    daftar_catatan.append(dari_baris(baris))
                except ValueError:
                    jumlah_rusak += 1  # baris corrupt, lanjutkan ke baris berikutnya
    except FileNotFoundError:
        # File belum ada -> buat file kosong baru dengan header
        buat_file_jika_belum_ada(nama_file)

    return daftar_catatan, jumlah_rusak


def tambah_baris(catatan, nama_file=NAMA_FILE):
    """
    Menambahkan satu catatan baru di akhir file menggunakan mode 'a'.

    Mode 'a' (append) tidak menghapus data lama, hanya menambah di akhir.

    Args:
        catatan   (Catatan): objek catatan yang akan disimpan.
        nama_file (str)    : path file CSV tujuan.
    """
    buat_file_jika_belum_ada(nama_file)
    with open(nama_file, "a") as file:
        file.write(catatan.ke_baris() + "\n")


def simpan_semua(daftar_catatan, nama_file=NAMA_FILE):
    """
    Menulis ulang seluruh data ke file menggunakan mode 'w'.

    Digunakan setelah operasi ubah atau hapus catatan agar file selalu
    sinkron dengan data di memori.

    Args:
        daftar_catatan (list[Catatan]): semua catatan yang akan disimpan.
        nama_file      (str)          : path file CSV tujuan.
    """
    with open(nama_file, "w") as file:
        file.write(HEADER + "\n")
        for catatan in daftar_catatan:
            file.write(catatan.ke_baris() + "\n")
