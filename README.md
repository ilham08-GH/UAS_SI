# Sistem Pendukung Keputusan Pemilihan Smartphone Android (Metode MOORA)
### Proyek Akhir Semester (UAS) — Sistem Informasi (Kelas B)
**Program Studi S-1 Teknik Informatika, Fakultas Teknik, Universitas Trunojoyo Madura (2026)**

---

## 👥 Tim Pengembang
* **Dosen Pengampu:** Dr. Eka Mala Sari Rochman, S.Kom., M.Kom. (NIP: 198407162008122001)
* **Anggota Kelompok:**
  1. **Ahmad Ubaydir Rohman** (NIM: 230411100116)
  2. **Muhammad Ilham Adila Almafaz** (NIM: 230411100113)
  3. **Muhammad Rafi Lazuardi** (NIM: 230411100060)

---

## 📌 Deskripsi Proyek
Proyek ini merupakan aplikasi web Sistem Pendukung Keputusan (SPK) untuk pemilihan smartphone Android terbaik menggunakan metode **MOORA** (*Multi-Objective Optimization on the Basis of Ratio Analysis*). Aplikasi mengevaluasi **1.299 smartphone Android** dari dataset publik NDTV India berdasarkan 6 kriteria teknis.

Sistem dilengkapi dengan sistem keamanan **Role-Based Access Control (RBAC)** 3 tingkat kewenangan (*Administrator*, *Editor*, *Pegawai*) serta penyimpanan riwayat perhitungan secara snapshot permanen pada basis data relasional SQLite.

---

## 🚀 Cara Menjalankan Aplikasi Web

### 1. Prasyarat & Instalasi Dependensi
Pastikan Python 3.10+ telah terinstal di komputer Anda. Instal pustaka yang dibutuhkan:
```bash
pip install flask pandas numpy
```

### 2. Menjalankan Server
* **Cara Cepat (Windows):** Klik ganda berkas `run_app.bat`.
* **Atau melalui Terminal / PowerShell:**
  ```bash
  python app.py
  ```

### 3. Mengakses Web
Buka peramban (*browser*) dan arahkan ke:
👉 **`http://127.0.0.1:5000`**

---

## 🔑 Akun Bawaan (*Default Credentials*)

| Peran (*Role*) | Username | Password | Hak Akses & Kewenangan |
| :--- | :--- | :--- | :--- |
| **Administrator** | `admin` | `admin123` | Akses penuh seluruh modul, kelola master data, hitung MOORA, dan **Kelola Pengguna (`/pengguna`)**. |
| **Editor** | `editor` | `editor123` | Mengelola data master smartphone (CRUD), merek (CRUD), dan kriteria bobot. Diblokir dari menu pengguna. |
| **Pegawai** | `pegawai` | `pegawai123` | Melihat katalog smartphone, **menjalankan perhitungan MOORA dinamis**, serta meninjau dan mencetak riwayat perankingan. |

> **Catatan Keamanan:** Sesuai kebijakan tata kelola sistem terpusat, pendaftaran publik mandiri dinonaktifkan. Seluruh penambahan akun pengguna baru dikelola eksklusif oleh **Administrator** melalui menu *Kelola Pengguna*.

---

## 📊 Kriteria & Bobot Penilaian MOORA

| Kode | Kriteria Penilaian | Kolom Referensi | Sifat Kriteria | Bobot Default |
| :---: | :--- | :--- | :---: | :---: |
| **K1** | RAM | `ram_mb` | Benefit | 0,31 (31%) |
| **K2** | Kamera Belakang | `kamera_mp` | Benefit | 0,10 (10%) |
| **K3** | Kapasitas Penyimpanan | `storage_gb` | Benefit | 0,25 (25%) |
| **K4** | Baterai | `baterai_mah` | Benefit | 0,11 (11%) |
| **K5** | Ukuran Layar | `layar_inci` | Benefit | 0,07 (7%) |
| **K6** | Harga | `harga_inr` | Cost | 0,16 (16%) |

---

## 🏆 Hasil Validasi Top 3 Baseline (1.299 Smartphone Android)
1. **Peringkat #1:** `Samsung Galaxy Fold` (RAM 12 GB, Storage 512 GB) $\rightarrow$ **Skor $Y = 0,0739$**
2. **Peringkat #2:** `OnePlus 7T Pro McLaren Edition` (RAM 12 GB, Storage 256 GB) $\rightarrow$ **Skor $Y = 0,0704$**
3. **Peringkat #3:** `Oppo Reno 2Z` (RAM 8 GB, Storage 256 GB) $\rightarrow$ **Skor $Y = 0,0683$**

---

## 📁 Struktur Berkas Repositori

```text
UAS_SI/
├── app.py                            # Modul pengendali rute web Flask & otorisasi RBAC
├── moora.py                          # Modul komputasi matematis vektor metode MOORA
├── init_db.py                        # Skrip inisialisasi basis data SQLite & impor dataset
├── schema.sql                        # Skema DDL 7 tabel relasional
├── ndtv_data_final.csv               # Dataset 1.299 smartphone Android
├── spk_moora.db                      # Basis data SQLite operasional
├── run_app.bat                       # Berkas eksekusi cepat server web lokal
├── Web_Flask_SPK_MOORA_Colab.ipynb   # Notebook Google Colab / Jupyter lokal
├── templates/                        # 10 berkas template antarmuka responsif Bootstrap 5
│   ├── base.html
│   ├── login.html
│   ├── index.html
│   ├── smartphone.html
│   ├── merek.html
│   ├── kriteria.html
│   ├── hitung.html
│   ├── riwayat.html
│   ├── detail.html
│   └── pengguna.html
└── laporan/                          # Berkas dokumen laporan akhir proyek UAS
    ├── Laporan_UAS_SPK_MOORA_Smartphone.tex  # Naskah akademik LaTeX resmi
    ├── Laporan_UAS_SPK_MOORA_Smartphone.docx # Laporan format Word siap cetak
    ├── Laporan_UAS_LaTeX.zip                # Paket zip siap unggah & recompile di Overleaf
    ├── logo_utm.png                         # Logo resmi Universitas Trunojoyo Madura
    ├── fig_usecase.png                      # Gambar Diagram Use Case sistem
    └── ss_*.png                             # 7 gambar tangkapan layar antarmuka fitur web
```
