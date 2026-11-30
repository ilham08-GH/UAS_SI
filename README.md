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
Proyek ini merupakan aplikasi web Sistem Pendukung Keputusan (SPK) untuk pemilihan smartphone Android terbaik menggunakan metode **MOORA** (*Multi-Objective Optimization on the Basis of Ratio Analysis*). Aplikasi mengevaluasi **1.299 smartphone Android** dari dataset publik NDTV India berdasarkan 6 kriteria teknis (RAM, Kamera Belakang, Storage, Baterai, Layar, dan Harga).

Sistem dilengkapi dengan sistem keamanan **Role-Based Access Control (RBAC)** 3 tingkat kewenangan (*Administrator*, *Editor*, *Pegawai*) serta penyimpanan riwayat perhitungan secara snapshot permanen pada basis data relasional SQLite.

---

## 🚀 Cara Menjalankan Aplikasi Web

### 1. Prasyarat & Instalasi Dependensi
Pastikan Python 3.10+ telah terinstal di komputer. Instal pustaka yang dibutuhkan:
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
| **Administrator** | `admin` | `admin123` | Akses penuh seluruh modul, kelola master data (Smartphone, Merek, Kriteria), hitung MOORA, dan **Kelola Pengguna / Akun (`/pengguna`)**. |
| **Editor** | `editor` | `editor123` | Mengelola data master smartphone (CRUD), merek (CRUD), dan kriteria bobot. Tidak bisa mengelola akun pengguna. |
| **Pegawai** | `pegawai` | `pegawai123` | Melihat katalog smartphone, simulasi perhitungan MOORA dinamis, melihat riwayat, dan mengunduh/cetak laporan ranking. |

---

## 📂 Struktur Berkas & Direktori Proyek

```
📁 spk-moora-smartphone/
├── 📁 templates/                     # Berkas antarmuka web (Bootstrap 5)
│   ├── base.html                     # Layout utama (Sidebar navy & Topbar)
│   ├── index.html                    # Halaman Dashboard & statistik
│   ├── hitung.html                   # Form kalkulasi MOORA dinamis
│   ├── detail.html                   # Laporan detail & perankingan alternatif
│   ├── riwayat.html                  # Arsip riwayat sesi perhitungan
│   ├── smartphone.html               # Pengelolaan master data smartphone
│   ├── merek.html                    # Pengelolaan master data merek
│   ├── kriteria.html                 # Pengaturan bobot kriteria default
│   ├── pengguna.html                 # Panel kelola akun pengguna (Admin CRUD)
│   └── login.html                    # Halaman autentikasi sistem
├── app.py                            # Controller utama rute Flask & RBAC
├── moora.py                          # Algoritma perhitungan matematis MOORA
├── spk_moora.db                      # Basis data SQLite operasional (7 tabel)
├── schema.sql                        # Skema DDL struktur tabel basis data
├── init_db.py                        # Skrip inisialisasi & seeding data awal
├── ndtv_data_final.csv               # Dataset riil 1.299 smartphone Android
├── run_app.bat                       # Runner cepat 1-klik untuk Windows
├── Web_Flask_SPK_MOORA_Colab.ipynb   # Notebook Jupyter / Google Colab
└── README.md                         # Dokumentasi panduan operasional sistem
```
