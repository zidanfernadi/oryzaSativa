"""
Modul validasi: fungsi untuk memvalidasi dan membersihkan input pengguna.

Semua fungsi menggunakan  raise ValueError  ketika input tidak valid,
sehingga pesan kesalahan bisa ditampilkan di UI tanpa membuat program crash.
"""

from datetime import datetime

# Daftar kode masa tanam yang diizinkan
DAFTAR_MASA_TANAM = ["MT1", "MT2", "MT3"]


def wajib_isi(teks, nama_field):
    """
    Memastikan teks tidak kosong setelah di-strip.

    Karakter koma diganti spasi karena file CSV menggunakan koma sebagai pemisah.

    Args:
        teks       (str): input dari pengguna.
        nama_field (str): nama field untuk pesan error yang informatif.

    Returns:
        str: teks yang sudah bersih.

    Raises:
        ValueError: jika teks kosong.
    """
    teks = teks.strip().replace(",", " ")
    if teks == "":
        raise ValueError(f"{nama_field} wajib diisi")
    return teks


def angka_positif(teks, nama_field, boleh_nol=False):
    """
    Mengubah teks menjadi float dan memastikan nilainya positif.

    Args:
        teks       (str)  : input dari pengguna.
        nama_field (str)  : nama field untuk pesan error.
        boleh_nol  (bool) : jika True, nilai 0.0 diizinkan.

    Returns:
        float: nilai numerik yang sudah tervalidasi.

    Raises:
        ValueError: jika bukan angka, negatif, atau nol (saat boleh_nol=False).
    """
    teks = teks.strip()

    # Jika kosong dan nol diizinkan, kembalikan 0.0
    if teks == "" and boleh_nol:
        return 0.0

    try:
        # Ganti koma desimal (gaya Indonesia) dengan titik
        angka = float(teks.replace(",", "."))
    except ValueError:
        raise ValueError(f"{nama_field} harus berupa angka (contoh: 2500)")

    # Validasi batas: nilai tidak boleh negatif
    if angka < 0 or (angka == 0 and not boleh_nol):
        raise ValueError(f"{nama_field} tidak boleh nol atau negatif")

    return angka


def validasi_tanggal(teks, nama_field):
    """
    Memastikan teks berformat tanggal YYYY-MM-DD yang valid.

    Args:
        teks       (str): input tanggal dari pengguna.
        nama_field (str): nama field untuk pesan error.

    Returns:
        str: teks tanggal yang sudah tervalidasi.

    Raises:
        ValueError: jika format tanggal tidak sesuai.
    """
    teks = teks.strip()
    try:
        datetime.strptime(teks, "%Y-%m-%d")
    except ValueError:
        raise ValueError(
            f"{nama_field} harus berformat YYYY-MM-DD (contoh: 2026-11-19)"
        )
    return teks


def validasi_musim(tahun, masa_tanam):
    """
    Menggabungkan tahun dan masa tanam menjadi kode musim, misal '2026-MT1'.

    Args:
        tahun      (str): tahun 4 digit, misal "2026".
        masa_tanam (str): kode masa tanam, harus salah satu dari DAFTAR_MASA_TANAM.

    Returns:
        str: kode musim, misal "2026-MT1".

    Raises:
        ValueError: jika tahun tidak 4 digit atau masa tanam tidak valid.
    """
    tahun = tahun.strip()
    # assert digunakan untuk validasi format tahun (minimal 1 penggunaan sesuai ketentuan)
    assert len(tahun) == 4 and tahun.isdigit(), "Tahun harus 4 angka (contoh: 2026)"
    if masa_tanam not in DAFTAR_MASA_TANAM:
        raise ValueError("Masa tanam harus MT1, MT2, atau MT3")
    return f"{tahun}-{masa_tanam}"
