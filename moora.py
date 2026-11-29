import os
import sqlite3
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "spk_moora.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def run_moora_session(id_pengguna, weights_override=None, id_merek_filter=None, catatan=""):
    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM kriteria ORDER BY id_kriteria ASC")
    kriteria_list = [dict(r) for r in cur.fetchall()]

    weights = []
    for k in kriteria_list:
        kid = k["id_kriteria"]
        w = float(weights_override[kid]) if (weights_override and kid in weights_override) else float(k["bobot_default"])
        k["bobot_dipakai"] = w
        weights.append(w)

    weights_arr = np.array(weights, dtype=float)
    if weights_arr.sum() > 0 and not np.isclose(weights_arr.sum(), 1.0):
        weights_arr = weights_arr / weights_arr.sum()
        for idx, k in enumerate(kriteria_list):
            k["bobot_dipakai"] = float(weights_arr[idx])

    if id_merek_filter:
        cur.execute(
            "SELECT s.*, m.nama_merek FROM smartphone s JOIN merek m ON s.id_merek = m.id_merek WHERE s.id_merek = ? ORDER BY s.id_smartphone ASC",
            (id_merek_filter,)
        )
    else:
        cur.execute(
            "SELECT s.*, m.nama_merek FROM smartphone s JOIN merek m ON s.id_merek = m.id_merek ORDER BY s.id_smartphone ASC"
        )
    smartphones = [dict(r) for r in cur.fetchall()]
    if len(smartphones) < 2:
        cur.close()
        conn.close()
        raise ValueError("Minimal dibutuhkan 2 alternatif smartphone untuk perhitungan MOORA.")

    df = pd.DataFrame(smartphones)
    cols = [k["kolom_referensi"] for k in kriteria_list]
    types = [k["tipe"] for k in kriteria_list]

    X = df[cols].values.astype(float)
    denom = np.sqrt((X ** 2).sum(axis=0))
    denom[denom == 0] = 1.0
    X_norm = X / denom
    V = X_norm * weights_arr

    benefit_mask = np.array([t == "benefit" for t in types])
    cost_mask = np.array([t == "cost" for t in types])

    skor_benefit = V[:, benefit_mask].sum(axis=1) if benefit_mask.any() else np.zeros(len(df))
    skor_cost = V[:, cost_mask].sum(axis=1) if cost_mask.any() else np.zeros(len(df))
    skor_y = skor_benefit - skor_cost

    df["skor_benefit"] = skor_benefit
    df["skor_cost"] = skor_cost
    df["skor_y"] = skor_y

    df_sorted = df.sort_values(by="skor_y", ascending=False).reset_index(drop=True)
    df_sorted["peringkat"] = df_sorted.index + 1

    cur.execute(
        "INSERT INTO perhitungan (id_pengguna, jumlah_alternatif, catatan) VALUES (?, ?, ?)",
        (id_pengguna, int(len(df_sorted)), catatan)
    )
    id_perhitungan = cur.lastrowid

    cur.executemany(
        "INSERT INTO bobot_perhitungan (id_perhitungan, id_kriteria, bobot_snapshot) VALUES (?, ?, ?)",
        [(id_perhitungan, k["id_kriteria"], float(k["bobot_dipakai"])) for k in kriteria_list]
    )

    detail_rows = [
        (
            id_perhitungan, int(row["id_smartphone"]),
            float(row["skor_benefit"]), float(row["skor_cost"]),
            float(row["skor_y"]), int(row["peringkat"])
        )
        for _, row in df_sorted.iterrows()
    ]
    cur.executemany(
        "INSERT INTO detail_perhitungan (id_perhitungan, id_smartphone, skor_benefit, skor_cost, skor_y, peringkat) VALUES (?, ?, ?, ?, ?, ?)",
        detail_rows
    )
    conn.commit()
    cur.close()
    conn.close()
    return id_perhitungan
