-- =========================================================================
-- DDL MySQL: Skema Basis Data SPK MOORA Pemilihan Smartphone
-- Referensi: Laporan Tugas 4 (Almafaz et al., 2026)
-- Diuji di: MariaDB 10.x / MySQL 8.x
-- =========================================================================

CREATE DATABASE IF NOT EXISTS spk_moora
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE spk_moora;

-- Hapus tabel jika sudah ada (urutan dibalik karena constraint Foreign Key)
DROP TABLE IF EXISTS detail_perhitungan;
DROP TABLE IF EXISTS bobot_perhitungan;
DROP TABLE IF EXISTS perhitungan;
DROP TABLE IF EXISTS pengguna;
DROP TABLE IF EXISTS kriteria;
DROP TABLE IF EXISTS smartphone;
DROP TABLE IF EXISTS merek;

-- -------------------------------------------------------------------------
-- 1. Tabel merek
-- -------------------------------------------------------------------------
CREATE TABLE merek (
  id_merek    INT         NOT NULL AUTO_INCREMENT,
  nama_merek  VARCHAR(50) NOT NULL,
  negara_asal VARCHAR(50) NULL,
  PRIMARY KEY (id_merek),
  UNIQUE KEY uk_nama_merek (nama_merek)
) ENGINE=InnoDB;

-- -------------------------------------------------------------------------
-- 2. Tabel smartphone
-- Kolom kriteria sesuai mapping paper Al Hakim et al. (2020):
-- K1=ram_mb, K2=kamera_mp, K3=storage_gb,
-- K4=baterai_mah, K5=layar_inci, K6=harga_inr
-- -------------------------------------------------------------------------
CREATE TABLE smartphone (
  id_smartphone INT          NOT NULL AUTO_INCREMENT,
  id_merek      INT          NOT NULL,
  nama_model    VARCHAR(100) NOT NULL,
  ram_mb        INT          NOT NULL COMMENT 'K1 - benefit',
  kamera_mp     FLOAT        NOT NULL COMMENT 'K2 - benefit',
  storage_gb    FLOAT        NOT NULL COMMENT 'K3 - benefit',
  baterai_mah   INT          NOT NULL COMMENT 'K4 - benefit',
  layar_inci    FLOAT        NOT NULL COMMENT 'K5 - benefit',
  harga_inr     INT          NOT NULL COMMENT 'K6 - cost (INR)',
  PRIMARY KEY (id_smartphone),
  UNIQUE KEY uk_nama_model (nama_model),
  KEY fk_sm_merek (id_merek),
  CONSTRAINT fk_sm_merek
    FOREIGN KEY (id_merek) REFERENCES merek (id_merek)
    ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- -------------------------------------------------------------------------
-- 3. Tabel kriteria
-- Bobot default dari kuesioner paper (100 responden Bogor).
-- Dapat diubah per sesi; snapshot disimpan di bobot_perhitungan.
-- -------------------------------------------------------------------------
CREATE TABLE kriteria (
  id_kriteria     INT                    NOT NULL AUTO_INCREMENT,
  kode            VARCHAR(10)            NOT NULL,
  nama_kriteria   VARCHAR(80)            NOT NULL,
  kolom_referensi VARCHAR(50)            NOT NULL COMMENT 'nama kolom di tabel smartphone',
  tipe            ENUM('benefit', 'cost') NOT NULL,
  bobot_default   FLOAT                  NOT NULL,
  PRIMARY KEY (id_kriteria),
  UNIQUE KEY uk_kode (kode)
) ENGINE=InnoDB;

INSERT INTO kriteria (kode, nama_kriteria, kolom_referensi, tipe, bobot_default) VALUES
  ('K1', 'RAM',                   'ram_mb',      'benefit', 0.31),
  ('K2', 'Kamera Belakang',       'kamera_mp',   'benefit', 0.10),
  ('K3', 'Kapasitas Penyimpanan', 'storage_gb',  'benefit', 0.25),
  ('K4', 'Baterai',               'baterai_mah', 'benefit', 0.11),
  ('K5', 'Ukuran Layar',          'layar_inci',  'benefit', 0.07),
  ('K6', 'Harga',                 'harga_inr',   'cost',    0.16);

-- -------------------------------------------------------------------------
-- 4. Tabel pengguna
-- -------------------------------------------------------------------------
CREATE TABLE pengguna (
  id_pengguna   INT                              NOT NULL AUTO_INCREMENT,
  username      VARCHAR(50)                      NOT NULL,
  password_hash VARCHAR(255)                     NOT NULL COMMENT 'bcrypt hash',
  peran         ENUM('admin', 'editor', 'pegawai') NOT NULL DEFAULT 'pegawai',
  dibuat_pada   DATETIME                         NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id_pengguna),
  UNIQUE KEY uk_username (username)
) ENGINE=InnoDB;

-- Akun default awal (password: admin123, editor123, pegawai123)
INSERT INTO pengguna (username, password_hash, peran) VALUES
  ('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.iK8.', 'admin'),
  ('editor', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.iK8.', 'editor'),
  ('pegawai', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.iK8.', 'pegawai');

-- -------------------------------------------------------------------------
-- 5. Tabel perhitungan
-- Satu baris = satu sesi run MOORA (bisa berisi subset HP).
-- -------------------------------------------------------------------------
CREATE TABLE perhitungan (
  id_perhitungan    INT      NOT NULL AUTO_INCREMENT,
  id_pengguna       INT      NOT NULL,
  tanggal_hitung    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  jumlah_alternatif INT      NOT NULL,
  catatan           TEXT     NULL,
  PRIMARY KEY (id_perhitungan),
  KEY fk_ph_pengguna (id_pengguna),
  CONSTRAINT fk_ph_pengguna
    FOREIGN KEY (id_pengguna) REFERENCES pengguna (id_pengguna)
    ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- -------------------------------------------------------------------------
-- 6. Tabel bobot_perhitungan
-- Snapshot bobot per sesi; mencegah riwayat berubah saat bobot_default diedit.
-- -------------------------------------------------------------------------
CREATE TABLE bobot_perhitungan (
  id_bobot       INT   NOT NULL AUTO_INCREMENT,
  id_perhitungan INT   NOT NULL,
  id_kriteria    INT   NOT NULL,
  bobot_snapshot FLOAT NOT NULL,
  PRIMARY KEY (id_bobot),
  UNIQUE KEY uk_bp_per_kriteria (id_perhitungan, id_kriteria),
  KEY fk_bp_kriteria (id_kriteria),
  CONSTRAINT fk_bp_perhitungan
    FOREIGN KEY (id_perhitungan) REFERENCES perhitungan (id_perhitungan)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_bp_kriteria
    FOREIGN KEY (id_kriteria) REFERENCES kriteria (id_kriteria)
    ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- -------------------------------------------------------------------------
-- 7. Tabel detail_perhitungan
-- Skor MOORA per HP per sesi (snapshot; tidak bergantung pada nilai terkini
-- di tabel smartphone).
-- -------------------------------------------------------------------------
CREATE TABLE detail_perhitungan (
  id_detail      INT   NOT NULL AUTO_INCREMENT,
  id_perhitungan INT   NOT NULL,
  id_smartphone  INT   NOT NULL,
  skor_benefit   FLOAT NOT NULL COMMENT 'jumlah benefit terbobot',
  skor_cost      FLOAT NOT NULL COMMENT 'jumlah cost terbobot',
  skor_y         FLOAT NOT NULL COMMENT 'skor_benefit - skor_cost',
  peringkat      INT   NOT NULL COMMENT '1 = terbaik',
  PRIMARY KEY (id_detail),
  UNIQUE KEY uk_dp_per_hp (id_perhitungan, id_smartphone),
  KEY fk_dp_smartphone (id_smartphone),
  CONSTRAINT fk_dp_perhitungan
    FOREIGN KEY (id_perhitungan) REFERENCES perhitungan (id_perhitungan)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_dp_smartphone
    FOREIGN KEY (id_smartphone) REFERENCES smartphone (id_smartphone)
    ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;
