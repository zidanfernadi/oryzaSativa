"""
Modul ui: antarmuka pengguna grafis (GUI) oryzaSativa menggunakan Tkinter.

Arsitektur UI:
  - Class AplikasiSawah  : window utama, container semua panel
  - Class PanelTabel     : tabel data + toolbar pencarian & pengurutan
  - Class PanelForm      : form tambah catatan baru
  - Class PanelDetail    : detail + aksi (catat panen, tambah biaya, hapus)
  - Class PanelRingkasan : ringkasan total per musim

Layout window:
  ┌─────────────────────────────────────────┐
  │  Header (judul aplikasi)                │
  ├──────────────────────┬──────────────────┤
  │  PanelTabel          │  PanelForm       │
  │  (tabel + toolbar)   │  (tambah baru)   │
  │                      ├──────────────────┤
  │                      │  PanelDetail     │
  │                      │  (panen/biaya)   │
  ├──────────────────────┴──────────────────┤
  │  PanelRingkasan (total per musim)       │
  └─────────────────────────────────────────┘
"""

import tkinter as tk
from tkinter import ttk, messagebox

from .services import PengelolaSawah, KUNCI_URUT
from .validasi import DAFTAR_MASA_TANAM
from datetime import date

# ---------------------------------------------------------------
# KONSTANTA TAMPILAN
# ---------------------------------------------------------------
NAMA_APLIKASI = "🌾 oryzaSativa"

# Palet warna
WARNA_HIJAU_TUA  = "#2d6a4f"
WARNA_HIJAU_MID  = "#40916c"
WARNA_HIJAU_MUDA = "#d8f3dc"
WARNA_AKSEN      = "#74c69d"
WARNA_PUTIH      = "#ffffff"
WARNA_ABU        = "#f0f4f0"
WARNA_TEKS_GELAP = "#1b4332"
WARNA_MERAH      = "#c0392b"
WARNA_BARIS_GANJIL = "#f9fdf9"
WARNA_BARIS_GENAP  = "#e8f5e9"

# Ukuran font
FONT_JUDUL  = ("Segoe UI", 16, "bold")
FONT_LABEL  = ("Segoe UI", 10)
FONT_BOLD   = ("Segoe UI", 10, "bold")
FONT_KECIL  = ("Segoe UI", 9)
FONT_TABEL  = ("Segoe UI", 9)

# Definisi kolom tabel: (kode_kolom, judul_header, lebar_pixel)
KOLOM_TABEL = [
    ("id",         "No",         40),
    ("petak",      "Petak",     110),
    ("musim",      "Musim",      85),
    ("tanaman",    "Tanaman",    85),
    ("tgl_tanam",  "Tgl Tanam",  90),
    ("tgl_panen",  "Tgl Panen",  90),
    ("status",     "Status",     60),
    ("hasil_kg",   "Hasil (kg)", 80),
    ("biaya",      "Biaya (Rp)", 100),
    ("pendapatan", "Pendapatan", 100),
    ("laba",       "Laba/Rugi",  100),
]


# ---------------------------------------------------------------
# HELPER FORMATTING
# ---------------------------------------------------------------
def fmt_angka(angka):
    """Mengubah float menjadi format ribuan Indonesia: 1500000 -> 1.500.000."""
    return f"{angka:,.0f}".replace(",", ".")


def fmt_tanggal(teks):
    """Mengubah format YYYY-MM-DD menjadi DD/MM/YYYY. Tanda '-' dibiarkan."""
    try:
        y, m, d = teks.split("-")
        return f"{int(d):02d}/{int(m):02d}/{y}"
    except (ValueError, AttributeError):
        return teks


# ---------------------------------------------------------------
# CLASS: AplikasiSawah (window utama)
# ---------------------------------------------------------------
class AplikasiSawah(tk.Tk):
    """
    Class utama yang mewarisi tk.Tk; bertindak sebagai root window.

    Tanggung jawab:
    - Menyiapkan window utama dan style ttk
    - Membuat instance PengelolaSawah (akses data)
    - Menyusun layout panel-panel UI
    - Menyediakan method refresh() agar semua panel bisa sinkron

    Atribut:
        pengelola (PengelolaSawah): pengelola data pusat
        kolom_urut (str)          : kolom aktif untuk pengurutan
        urut_turun (bool)         : arah pengurutan
    """

    def __init__(self):
        super().__init__()

        # --- Setup window ---
        self.title(NAMA_APLIKASI)
        self.geometry("1200x700")
        self.minsize(900, 580)
        self.configure(bg=WARNA_ABU)

        # --- State pengurutan ---
        self.kolom_urut = "id"
        self.urut_turun = False

        # --- Muat data ---
        self.pengelola = PengelolaSawah()
        if self.pengelola.jumlah_rusak > 0:
            messagebox.showwarning(
                "Peringatan Data",
                f"{self.pengelola.jumlah_rusak} baris data rusak ditemukan dan dilewati."
            )

        # --- Siapkan style ttk ---
        self._setup_style()

        # --- Susun UI ---
        self._bangun_header()
        self._bangun_konten()
        self._bangun_status_bar()

        # --- Tampilkan data awal ---
        self.refresh()

    def _setup_style(self):
        """Mengonfigurasi style ttk untuk tampilan yang konsisten."""
        style = ttk.Style(self)
        style.theme_use("clam")

        # Style Treeview (tabel)
        style.configure("Sawah.Treeview",
                         background=WARNA_PUTIH,
                         foreground=WARNA_TEKS_GELAP,
                         rowheight=24,
                         fieldbackground=WARNA_PUTIH,
                         font=FONT_TABEL)
        style.configure("Sawah.Treeview.Heading",
                         background=WARNA_HIJAU_TUA,
                         foreground=WARNA_PUTIH,
                         font=FONT_BOLD,
                         relief="flat")
        style.map("Sawah.Treeview.Heading",
                  background=[("active", WARNA_HIJAU_MID)])
        style.map("Sawah.Treeview",
                  background=[("selected", WARNA_AKSEN)],
                  foreground=[("selected", WARNA_TEKS_GELAP)])

        # Style Button
        style.configure("Hijau.TButton",
                         background=WARNA_HIJAU_MID,
                         foreground=WARNA_PUTIH,
                         font=FONT_LABEL,
                         padding=(8, 4))
        style.map("Hijau.TButton",
                  background=[("active", WARNA_HIJAU_TUA)])

        style.configure("Merah.TButton",
                         background=WARNA_MERAH,
                         foreground=WARNA_PUTIH,
                         font=FONT_LABEL,
                         padding=(8, 4))
        style.map("Merah.TButton",
                  background=[("active", "#a93226")])

        # Style LabelFrame
        style.configure("Sawah.TLabelframe.Label",
                         font=FONT_BOLD,
                         foreground=WARNA_HIJAU_TUA)

        # Style Combobox
        style.configure("TCombobox", font=FONT_LABEL)

    def _bangun_header(self):
        """Membuat bar header di bagian atas window."""
        header = tk.Frame(self, bg=WARNA_HIJAU_TUA, height=50)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        tk.Label(header, text=NAMA_APLIKASI,
                 font=("Segoe UI", 15, "bold"),
                 bg=WARNA_HIJAU_TUA, fg=WARNA_PUTIH,
                 pady=10).pack(side="left", padx=16)

        tk.Label(header,
                 text="Sistem Manajemen Catatan Musim Tanam Sawah",
                 font=FONT_KECIL,
                 bg=WARNA_HIJAU_TUA, fg=WARNA_AKSEN).pack(side="left")

    def _bangun_konten(self):
        """Membuat area konten utama dengan dua kolom: tabel (kiri) & form (kanan)."""
        konten = tk.Frame(self, bg=WARNA_ABU)
        konten.pack(fill="both", expand=True, padx=8, pady=6)

        # Kolom kiri: tabel
        kiri = tk.Frame(konten, bg=WARNA_ABU)
        kiri.pack(side="left", fill="both", expand=True, padx=(0, 4))

        # Kolom kanan: form + detail
        kanan = tk.Frame(konten, bg=WARNA_ABU, width=310)
        kanan.pack(side="right", fill="y", padx=(4, 0))
        kanan.pack_propagate(False)

        # Inisialisasi panel
        self.panel_tabel     = PanelTabel(kiri, self)
        self.panel_form      = PanelForm(kanan, self)
        self.panel_detail    = PanelDetail(kanan, self)

    def _bangun_status_bar(self):
        """Membuat status bar di bagian bawah window."""
        self.var_status = tk.StringVar(value="Siap")
        bar = tk.Frame(self, bg=WARNA_HIJAU_TUA, height=24)
        bar.pack(fill="x", side="bottom")
        bar.pack_propagate(False)
        tk.Label(bar, textvariable=self.var_status,
                 bg=WARNA_HIJAU_TUA, fg=WARNA_AKSEN,
                 font=FONT_KECIL, anchor="w", padx=10).pack(fill="x", expand=True)

    def set_status(self, pesan, warna=WARNA_AKSEN):
        """Memperbarui teks status bar."""
        self.var_status.set(pesan)

    def refresh(self, kata="", **filter_nilai):
        """
        Menyegarkan tampilan tabel dan ringkasan.

        Dipanggil setelah setiap operasi data (tambah, ubah, hapus).

        Args:
            kata         (str): kata kunci pencarian aktif.
            **filter_nilai    : filter aktif menggunakan **kwargs.
        """
        self.panel_tabel.muat_data(kata=kata, **filter_nilai)
        # Reset detail saat data di-refresh
        self.panel_detail.kosongkan()


# ---------------------------------------------------------------
# CLASS: PanelTabel
# ---------------------------------------------------------------
class PanelTabel(tk.Frame):
    """
    Panel kiri: toolbar pencarian/filter dan tabel data.

    Fitur:
    - Kotak pencarian real-time (Linear Search)
    - Combobox filter musim dan status
    - Tabel Treeview yang bisa diklik header untuk sorting (Insertion Sort)
    - Baris bergantian warna untuk kemudahan baca
    - Klik baris untuk menampilkan detail di PanelDetail
    - Baris ringkasan total di bawah tabel
    """

    def __init__(self, parent, app):
        """
        Args:
            parent: widget induk tempat panel ini ditempatkan.
            app (AplikasiSawah): referensi ke window utama.
        """
        super().__init__(parent, bg=WARNA_ABU)
        self.pack(fill="both", expand=True)
        self.app = app

        self._bangun_toolbar()
        self._bangun_tabel()
        self._bangun_ringkasan_baris()

    def _bangun_toolbar(self):
        """Membangun baris toolbar: pencarian, filter musim, filter status, tombol reset."""
        toolbar = tk.Frame(self, bg=WARNA_ABU, pady=4)
        toolbar.pack(fill="x")

        # --- Kolom 1: pencarian ---
        tk.Label(toolbar, text="🔍 Cari:", bg=WARNA_ABU,
                 font=FONT_BOLD, fg=WARNA_TEKS_GELAP).grid(
            row=0, column=0, padx=(0, 4), sticky="w")

        self.var_cari = tk.StringVar()
        entry_cari = tk.Entry(toolbar, textvariable=self.var_cari,
                              font=FONT_LABEL, width=18,
                              relief="solid", bd=1)
        entry_cari.grid(row=0, column=1, padx=(0, 10), sticky="w")
        # Pencarian otomatis saat mengetik (real-time)
        self.var_cari.trace_add("write", lambda *_: self._terapkan_filter())

        # --- Kolom 2: filter musim ---
        tk.Label(toolbar, text="Musim:", bg=WARNA_ABU,
                 font=FONT_LABEL, fg=WARNA_TEKS_GELAP).grid(
            row=0, column=2, padx=(0, 4), sticky="w")

        self.var_musim = tk.StringVar(value="Semua")
        self.combo_musim = ttk.Combobox(toolbar, textvariable=self.var_musim,
                                         state="readonly", width=12, font=FONT_KECIL)
        self.combo_musim.grid(row=0, column=3, padx=(0, 10), sticky="w")
        self.combo_musim.bind("<<ComboboxSelected>>",
                               lambda _: self._terapkan_filter())

        # --- Kolom 3: filter status ---
        tk.Label(toolbar, text="Status:", bg=WARNA_ABU,
                 font=FONT_LABEL, fg=WARNA_TEKS_GELAP).grid(
            row=0, column=4, padx=(0, 4), sticky="w")

        self.var_status_filter = tk.StringVar(value="Semua")
        self.combo_status = ttk.Combobox(
            toolbar, textvariable=self.var_status_filter,
            values=["Semua", "Tanam", "Panen"],
            state="readonly", width=8, font=FONT_KECIL)
        self.combo_status.grid(row=0, column=5, padx=(0, 10), sticky="w")
        self.combo_status.bind("<<ComboboxSelected>>",
                                lambda _: self._terapkan_filter())

        # --- Tombol reset filter ---
        ttk.Button(toolbar, text="⟳ Reset", style="Hijau.TButton",
                   command=self._reset_filter).grid(row=0, column=6, padx=(0, 4))

    def _bangun_tabel(self):
        """Membangun widget Treeview beserta scrollbar."""
        frame_tabel = tk.Frame(self, bg=WARNA_ABU)
        frame_tabel.pack(fill="both", expand=True, pady=(4, 0))

        # Ambil id kolom saja untuk definisi Treeview
        kolom_id = [k for k, _, _ in KOLOM_TABEL]

        self.tabel = ttk.Treeview(
            frame_tabel,
            columns=kolom_id,
            show="headings",
            style="Sawah.Treeview",
            selectmode="browse"
        )

        # Definisikan heading dan lebar setiap kolom
        for kode, judul, lebar in KOLOM_TABEL:
            # Klik header kolom = toggle urutan sorting
            self.tabel.heading(
                kode, text=judul,
                command=lambda k=kode: self._sort_kolom(k)
            )
            self.tabel.column(kode, width=lebar, minwidth=40, anchor="center")

        # Tag warna baris bergantian
        self.tabel.tag_configure("ganjil", background=WARNA_BARIS_GANJIL)
        self.tabel.tag_configure("genap",  background=WARNA_BARIS_GENAP)
        self.tabel.tag_configure("panen",  foreground=WARNA_HIJAU_TUA)
        self.tabel.tag_configure("tanam",  foreground="#6b4c11")

        # Scrollbar vertikal
        scrollbar_v = ttk.Scrollbar(frame_tabel, orient="vertical",
                                     command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=scrollbar_v.set)

        # Scrollbar horizontal
        scrollbar_h = ttk.Scrollbar(frame_tabel, orient="horizontal",
                                     command=self.tabel.xview)
        self.tabel.configure(xscrollcommand=scrollbar_h.set)

        scrollbar_v.pack(side="right", fill="y")
        scrollbar_h.pack(side="bottom", fill="x")
        self.tabel.pack(fill="both", expand=True)

        # Event: klik baris = tampilkan detail
        self.tabel.bind("<<TreeviewSelect>>", self._saat_baris_dipilih)

    def _bangun_ringkasan_baris(self):
        """Membangun baris ringkasan total di bawah tabel."""
        frame = tk.Frame(self, bg=WARNA_HIJAU_MUDA, pady=3)
        frame.pack(fill="x")

        self.lbl_total_data  = tk.Label(frame, text="Data: 0", bg=WARNA_HIJAU_MUDA,
                                         font=FONT_KECIL, fg=WARNA_TEKS_GELAP)
        self.lbl_total_data.pack(side="left", padx=10)

        self.lbl_total_biaya = tk.Label(frame, text="Total Biaya: Rp 0",
                                         bg=WARNA_HIJAU_MUDA, font=FONT_KECIL,
                                         fg=WARNA_TEKS_GELAP)
        self.lbl_total_biaya.pack(side="left", padx=10)

        self.lbl_total_pend  = tk.Label(frame, text="Total Pendapatan: Rp 0",
                                         bg=WARNA_HIJAU_MUDA, font=FONT_KECIL,
                                         fg=WARNA_TEKS_GELAP)
        self.lbl_total_pend.pack(side="left", padx=10)

        self.lbl_total_laba  = tk.Label(frame, text="Total Laba: Rp 0",
                                         bg=WARNA_HIJAU_MUDA, font=FONT_BOLD,
                                         fg=WARNA_HIJAU_TUA)
        self.lbl_total_laba.pack(side="left", padx=10)

    # --- Metode internal PanelTabel ---

    def _terapkan_filter(self):
        """Mengumpulkan kondisi filter aktif lalu memanggil muat_data()."""
        kata  = self.var_cari.get()
        filter_nilai = {}
        if self.var_musim.get() not in ("Semua", ""):
            filter_nilai["musim"] = self.var_musim.get()
        if self.var_status_filter.get() not in ("Semua", ""):
            filter_nilai["status"] = self.var_status_filter.get()
        self.muat_data(kata=kata, **filter_nilai)

    def _reset_filter(self):
        """Mengosongkan semua filter dan menampilkan semua data."""
        self.var_cari.set("")
        self.var_musim.set("Semua")
        self.var_status_filter.set("Semua")
        self.muat_data()

    def _sort_kolom(self, kode_kolom):
        """
        Toggle pengurutan saat header kolom diklik.

        Menggunakan Insertion Sort via services.ambil_tampilan().
        Jika kolom yang sama diklik lagi, arah urutan dibalik.

        Args:
            kode_kolom (str): kode kolom yang diklik.
        """
        if self.app.kolom_urut == kode_kolom:
            self.app.urut_turun = not self.app.urut_turun
        else:
            self.app.kolom_urut = kode_kolom
            self.app.urut_turun = False

        # Perbarui tanda panah di heading
        for kode, judul, _ in KOLOM_TABEL:
            tanda = ""
            if kode == self.app.kolom_urut:
                tanda = " ▼" if self.app.urut_turun else " ▲"
            self.tabel.heading(kode, text=judul + tanda)

        self._terapkan_filter()

    def _saat_baris_dipilih(self, event):
        """Callback: saat baris dipilih, tampilkan detail di PanelDetail."""
        seleksi = self.tabel.selection()
        if not seleksi:
            return
        id_catatan = int(self.tabel.item(seleksi[0], "values")[0])
        try:
            catatan = self.app.pengelola.cari_catatan(id_catatan)
            self.app.panel_detail.tampilkan(catatan)
        except ValueError:
            pass

    def muat_data(self, kata="", **filter_nilai):
        """
        Mengambil data dari pengelola lalu mengisi tabel.

        Memanfaatkan ambil_tampilan() yang menggabungkan filter, search, dan sort.

        Args:
            kata         (str): kata kunci pencarian.
            **filter_nilai    : filter tambahan (musim, status, dll).
        """
        # Perbarui pilihan combo musim
        daftar_musim = ["Semua"] + self.app.pengelola.daftar_musim()
        self.combo_musim["values"] = daftar_musim

        daftar = self.app.pengelola.ambil_tampilan(
            kata=kata,
            kolom_urut=self.app.kolom_urut,
            turun=self.app.urut_turun,
            **filter_nilai
        )

        # Bersihkan tabel
        for item in self.tabel.get_children():
            self.tabel.delete(item)

        # Isi baris tabel
        for i, c in enumerate(daftar):
            laba = c.hitung_laba()
            nilai = (
                c.id_catatan,
                c.petak,
                c.musim,
                c.tanaman,
                fmt_tanggal(c.tgl_tanam),
                fmt_tanggal(c.tgl_panen),
                c.status,
                fmt_angka(c.hasil_kg),
                fmt_angka(c.biaya),
                fmt_angka(c.pendapatan),
                fmt_angka(laba),
            )
            tag_warna = "genap" if i % 2 == 0 else "ganjil"
            tag_status = "panen" if c.status == "Panen" else "tanam"
            self.tabel.insert("", "end", values=nilai,
                               tags=(tag_warna, tag_status))

        # Perbarui baris ringkasan total
        total = self.app.pengelola.hitung_total(daftar)
        self.lbl_total_data.config(text=f"Data: {len(daftar)} catatan")
        self.lbl_total_biaya.config(text=f"Total Biaya: Rp {fmt_angka(total['biaya'])}")
        self.lbl_total_pend.config(text=f"Total Pendapatan: Rp {fmt_angka(total['pendapatan'])}")
        self.lbl_total_laba.config(text=f"Total Laba: Rp {fmt_angka(total['laba'])}")

        # Perbarui status bar
        self.app.set_status(
            f"Menampilkan {len(daftar)} dari {len(self.app.pengelola.data)} catatan"
        )


# ---------------------------------------------------------------
# CLASS: PanelForm
# ---------------------------------------------------------------
class PanelForm(ttk.LabelFrame):
    """
    Panel kanan atas: form untuk menambahkan catatan musim tanam baru.

    Berisi field input untuk: petak, luas, tahun, masa tanam,
    tanaman, tanggal tanam, dan biaya awal.
    """

    def __init__(self, parent, app):
        """
        Args:
            parent: widget induk.
            app (AplikasiSawah): referensi ke window utama.
        """
        super().__init__(parent, text="➕ Tambah Catatan Tanam",
                         style="Sawah.TLabelframe", padding=8)
        self.pack(fill="x", pady=(0, 6))
        self.app = app
        self._bangun_form()

    def _bangun_form(self):
        """Membangun semua field input di dalam form."""
        # Helper: buat pasangan Label + Entry/Combobox
        def baris_input(baris, label, var, widget=None):
            ttk.Label(self, text=label, font=FONT_KECIL,
                      foreground=WARNA_TEKS_GELAP,
                      anchor="w").grid(row=baris, column=0, sticky="w", pady=2)
            if widget is None:
                e = tk.Entry(self, textvariable=var, font=FONT_KECIL,
                             relief="solid", bd=1, width=20)
                e.grid(row=baris, column=1, sticky="ew", padx=(4, 0), pady=2)
            else:
                widget.grid(row=baris, column=1, sticky="ew", padx=(4, 0), pady=2)

        self.columnconfigure(1, weight=1)

        self.var_petak     = tk.StringVar()
        self.var_luas      = tk.StringVar()
        self.var_tahun     = tk.StringVar(value=str(date.today().year))
        self.var_tanaman   = tk.StringVar(value="Padi")
        self.var_tgl_tanam = tk.StringVar(value=str(date.today()))
        self.var_biaya     = tk.StringVar(value="0")
        self.var_masa      = tk.StringVar(value=DAFTAR_MASA_TANAM[0])

        baris_input(0, "Nama Petak*",   self.var_petak)
        baris_input(1, "Luas (m²)*",    self.var_luas)
        baris_input(2, "Tahun*",        self.var_tahun)

        # Combobox Masa Tanam
        combo_masa = ttk.Combobox(self, textvariable=self.var_masa,
                                   values=DAFTAR_MASA_TANAM,
                                   state="readonly", width=18, font=FONT_KECIL)
        baris_input(3, "Masa Tanam*",   self.var_masa, widget=combo_masa)
        baris_input(4, "Tanaman*",      self.var_tanaman)
        baris_input(5, "Tgl Tanam*",    self.var_tgl_tanam)
        baris_input(6, "Biaya Awal",    self.var_biaya)

        tk.Label(self, text="* wajib diisi", font=("Segoe UI", 8, "italic"),
                 fg="gray").grid(row=7, column=0, columnspan=2, sticky="w", pady=(4,2))

        ttk.Button(self, text="💾 Simpan Catatan", style="Hijau.TButton",
                   command=self._simpan).grid(row=8, column=0, columnspan=2,
                                              sticky="ew", pady=(4, 0))

    def _simpan(self):
        """Mengambil nilai form dan memanggil tambah_catatan() di pengelola."""
        try:
            self.app.pengelola.tambah_catatan(
                petak      = self.var_petak.get(),
                luas       = self.var_luas.get(),
                tahun      = self.var_tahun.get(),
                masa_tanam = self.var_masa.get(),
                tanaman    = self.var_tanaman.get(),
                tgl_tanam  = self.var_tgl_tanam.get(),
                biaya      = self.var_biaya.get(),
            )
            messagebox.showinfo("Berhasil", "Catatan baru berhasil disimpan!")
            self._kosongkan_form()
            self.app.refresh()
        except (ValueError, AssertionError) as e:
            messagebox.showerror("Input Tidak Valid", str(e))

    def _kosongkan_form(self):
        """Mengosongkan field form setelah simpan berhasil."""
        self.var_petak.set("")
        self.var_luas.set("")
        self.var_tanaman.set("Padi")
        self.var_biaya.set("0")


# ---------------------------------------------------------------
# CLASS: PanelDetail
# ---------------------------------------------------------------
class PanelDetail(ttk.LabelFrame):
    """
    Panel kanan bawah: detail catatan terpilih dan aksi yang bisa dilakukan.

    Menampilkan info catatan yang dipilih di tabel, dengan tombol:
    - Catat Panen
    - Tambah Biaya
    - Hapus Catatan
    """

    def __init__(self, parent, app):
        """
        Args:
            parent: widget induk.
            app (AplikasiSawah): referensi ke window utama.
        """
        super().__init__(parent, text="📋 Detail & Aksi",
                         style="Sawah.TLabelframe", padding=8)
        self.pack(fill="both", expand=True, pady=(0, 0))
        self.app = app
        self.catatan_aktif = None
        self._bangun_konten()

    def _bangun_konten(self):
        """Membangun area info dan tombol aksi."""
        # Area info teks
        self.lbl_info = tk.Label(
            self, text="← Klik baris pada tabel\nuntuk memilih catatan",
            font=FONT_KECIL, fg="gray", justify="center",
            wraplength=260
        )
        self.lbl_info.pack(pady=8)

        # Frame tombol aksi (awalnya tersembunyi)
        self.frame_aksi = tk.Frame(self)
        self.frame_aksi.pack(fill="x")

        # --- Bagian: Catat Panen ---
        frame_panen = ttk.LabelFrame(self.frame_aksi, text="🌾 Catat Panen",
                                      style="Sawah.TLabelframe", padding=6)
        frame_panen.pack(fill="x", pady=4)

        def baris(parent, label, var, baris_ke):
            tk.Label(parent, text=label, font=FONT_KECIL,
                     fg=WARNA_TEKS_GELAP, anchor="w").grid(
                row=baris_ke, column=0, sticky="w")
            tk.Entry(parent, textvariable=var, font=FONT_KECIL,
                     relief="solid", bd=1, width=18).grid(
                row=baris_ke, column=1, padx=(4, 0), sticky="ew")
            parent.columnconfigure(1, weight=1)

        self.var_tgl_panen  = tk.StringVar()
        self.var_hasil_kg   = tk.StringVar()
        self.var_pendapatan = tk.StringVar()

        baris(frame_panen, "Tgl Panen:",   self.var_tgl_panen,  0)
        baris(frame_panen, "Hasil (kg):",  self.var_hasil_kg,   1)
        baris(frame_panen, "Pendapatan:",  self.var_pendapatan, 2)

        ttk.Button(frame_panen, text="✔ Catat Panen", style="Hijau.TButton",
                   command=self._catat_panen).grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(4, 0))

        # --- Bagian: Tambah Biaya ---
        frame_biaya = ttk.LabelFrame(self.frame_aksi, text="💰 Tambah Biaya",
                                      style="Sawah.TLabelframe", padding=6)
        frame_biaya.pack(fill="x", pady=4)
        frame_biaya.columnconfigure(1, weight=1)

        tk.Label(frame_biaya, text="Jumlah (Rp):", font=FONT_KECIL,
                 fg=WARNA_TEKS_GELAP, anchor="w").grid(row=0, column=0, sticky="w")
        self.var_biaya_tambah = tk.StringVar()
        tk.Entry(frame_biaya, textvariable=self.var_biaya_tambah,
                 font=FONT_KECIL, relief="solid", bd=1, width=18).grid(
            row=0, column=1, padx=(4, 0), sticky="ew")

        ttk.Button(frame_biaya, text="➕ Tambah Biaya", style="Hijau.TButton",
                   command=self._tambah_biaya).grid(
            row=1, column=0, columnspan=2, sticky="ew", pady=(4, 0))

        # --- Tombol Hapus ---
        ttk.Button(self.frame_aksi, text="🗑 Hapus Catatan Ini",
                   style="Merah.TButton",
                   command=self._hapus).pack(fill="x", pady=(6, 0))

        # Sembunyikan frame aksi sampai ada catatan dipilih
        self.frame_aksi.pack_forget()

    def tampilkan(self, catatan):
        """
        Menampilkan info catatan yang dipilih dan memunculkan tombol aksi.

        Args:
            catatan (Catatan): objek catatan yang dipilih dari tabel.
        """
        self.catatan_aktif = catatan
        status_ikon = "✅" if catatan.status == "Panen" else "🌱"
        info = (
            f"ID: {catatan.id_catatan}  |  {catatan.petak}  |  {catatan.musim}\n"
            f"Tanaman: {catatan.tanaman}  |  Luas: {fmt_angka(catatan.luas)} m²\n"
            f"Status: {status_ikon} {catatan.status}\n"
            f"Tanam: {fmt_tanggal(catatan.tgl_tanam)}  |  "
            f"Panen: {fmt_tanggal(catatan.tgl_panen)}\n"
            f"Hasil: {fmt_angka(catatan.hasil_kg)} kg\n"
            f"Biaya: Rp {fmt_angka(catatan.biaya)}  |  "
            f"Pendapatan: Rp {fmt_angka(catatan.pendapatan)}\n"
            f"Laba: Rp {fmt_angka(catatan.hitung_laba())}"
        )
        self.lbl_info.config(text=info, fg=WARNA_TEKS_GELAP, justify="left")
        self.frame_aksi.pack(fill="x")

        # Isi nilai default form panen
        self.var_tgl_panen.set(str(date.today()))

    def kosongkan(self):
        """Mengembalikan panel ke kondisi awal (tidak ada catatan dipilih)."""
        self.catatan_aktif = None
        self.lbl_info.config(
            text="← Klik baris pada tabel\nuntuk memilih catatan",
            fg="gray", justify="center"
        )
        self.frame_aksi.pack_forget()

    def _catat_panen(self):
        """Memproses aksi catat panen untuk catatan yang sedang aktif."""
        if not self.catatan_aktif:
            return
        try:
            self.app.pengelola.tandai_panen(
                self.catatan_aktif.id_catatan,
                self.var_tgl_panen.get(),
                self.var_hasil_kg.get(),
                self.var_pendapatan.get(),
            )
            messagebox.showinfo("Berhasil", "Hasil panen berhasil dicatat!")
            self.app.refresh()
        except ValueError as e:
            messagebox.showerror("Input Tidak Valid", str(e))

    def _tambah_biaya(self):
        """Memproses aksi tambah biaya untuk catatan yang sedang aktif."""
        if not self.catatan_aktif:
            return
        try:
            self.app.pengelola.tambah_biaya(
                self.catatan_aktif.id_catatan,
                self.var_biaya_tambah.get(),
            )
            messagebox.showinfo("Berhasil", "Biaya berhasil ditambahkan!")
            self.var_biaya_tambah.set("")
            self.app.refresh()
        except ValueError as e:
            messagebox.showerror("Input Tidak Valid", str(e))

    def _hapus(self):
        """Memproses aksi hapus catatan setelah konfirmasi pengguna."""
        if not self.catatan_aktif:
            return
        konfirm = messagebox.askyesno(
            "Konfirmasi Hapus",
            f"Yakin ingin menghapus catatan ID {self.catatan_aktif.id_catatan} "
            f"({self.catatan_aktif.petak}, {self.catatan_aktif.musim})?"
        )
        if konfirm:
            try:
                self.app.pengelola.hapus_catatan(self.catatan_aktif.id_catatan)
                messagebox.showinfo("Berhasil", "Catatan berhasil dihapus.")
                self.app.refresh()
            except ValueError as e:
                messagebox.showerror("Error", str(e))
