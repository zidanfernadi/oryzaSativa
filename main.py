"""
main.py: titik masuk (entry point) aplikasi oryzaSativa.

Cara menjalankan:
    python main.py

Aplikasi akan membuka window Tkinter GUI secara langsung.
Data disimpan secara permanen di file  data_sawah.csv  pada folder ini.
"""

from sawah.ui import AplikasiSawah


def main():
    """
    Fungsi utama: membuat instance AplikasiSawah dan menjalankan event loop.

    AplikasiSawah mewarisi tk.Tk sehingga mainloop() di sini
    menjaga window tetap terbuka hingga pengguna menutupnya.
    """
    app = AplikasiSawah()
    app.mainloop()


if __name__ == "__main__":
    main()
