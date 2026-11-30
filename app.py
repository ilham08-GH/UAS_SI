from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash, generate_password_hash
from moora import get_db, run_moora_session

app = Flask(__name__)
app.secret_key = "spk_moora_utm_colab_2026"
app.config["TEMPLATES_AUTO_RELOAD"] = True

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "id_pengguna" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM pengguna WHERE username = ?", (username,))
        user = cur.fetchone()
        cur.close()
        conn.close()
        if user and check_password_hash(user["password_hash"], password):
            session["id_pengguna"] = user["id_pengguna"]
            session["username"] = user["username"]
            session["peran"] = user["peran"]
            return redirect(url_for("index"))
        flash("Username atau password salah!", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/")
@login_required
def index():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM smartphone")
    total_hp = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM merek")
    total_merek = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM perhitungan")
    total_sesi = cur.fetchone()[0]
    cur.execute("SELECT * FROM perhitungan ORDER BY id_perhitungan DESC LIMIT 1")
    latest_sesi = cur.fetchone()
    top10 = []
    if latest_sesi:
        cur.execute("""
            SELECT dp.peringkat, s.nama_model, m.nama_merek, s.ram_mb, s.storage_gb, s.harga_inr,
                   dp.skor_benefit, dp.skor_cost, dp.skor_y
            FROM detail_perhitungan dp
            JOIN smartphone s ON dp.id_smartphone = s.id_smartphone
            JOIN merek m ON s.id_merek = m.id_merek
            WHERE dp.id_perhitungan = ?
            ORDER BY dp.peringkat ASC LIMIT 10
        """, (latest_sesi["id_perhitungan"],))
        top10 = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("index.html", total_hp=total_hp, total_merek=total_merek,
                           total_sesi=total_sesi, latest_sesi=latest_sesi, top10=top10)

@app.route("/smartphone", methods=["GET", "POST"])
@login_required
def smartphone():
    conn = get_db()
    cur = conn.cursor()
    if request.method == "POST" and session.get("peran") in ["admin", "editor"]:
        aksi = request.form.get("aksi")
        if aksi == "tambah":
            cur.execute("""
                INSERT INTO smartphone (id_merek, nama_model, ram_mb, kamera_mp, storage_gb, baterai_mah, layar_inci, harga_inr)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                request.form["id_merek"], request.form["nama_model"].strip(),
                request.form["ram_mb"], request.form["kamera_mp"],
                request.form["storage_gb"], request.form["baterai_mah"],
                request.form["layar_inci"], request.form["harga_inr"]
            ))
            conn.commit()
            flash("Data smartphone berhasil ditambahkan.", "success")
        elif aksi == "edit":
            id_smartphone = request.form.get("id_smartphone")
            cur.execute("""
                UPDATE smartphone SET
                    id_merek = ?, nama_model = ?, ram_mb = ?, kamera_mp = ?,
                    storage_gb = ?, baterai_mah = ?, layar_inci = ?, harga_inr = ?
                WHERE id_smartphone = ?
            """, (
                request.form["id_merek"], request.form["nama_model"].strip(),
                request.form["ram_mb"], request.form["kamera_mp"],
                request.form["storage_gb"], request.form["baterai_mah"],
                request.form["layar_inci"], request.form["harga_inr"],
                id_smartphone
            ))
            conn.commit()
            flash(f"Data smartphone '{request.form['nama_model'].strip()}' berhasil diperbarui.", "success")
        elif aksi == "hapus":
            try:
                cur.execute("DELETE FROM smartphone WHERE id_smartphone = ?", (request.form["id_smartphone"],))
                conn.commit()
                flash("Data smartphone dihapus.", "success")
            except Exception:
                flash("Gagal menghapus: smartphone ini sudah tercatat dalam riwayat perhitungan.", "danger")
        return redirect(url_for("smartphone"))

    q = request.args.get("q", "").strip()
    page = max(1, int(request.args.get("page", 1)))
    per_page = 25
    offset = (page - 1) * per_page
    if q:
        like_q = f"%{q}%"
        cur.execute("SELECT COUNT(*) FROM smartphone s JOIN merek m ON s.id_merek=m.id_merek WHERE s.nama_model LIKE ? OR m.nama_merek LIKE ?", (like_q, like_q))
        total = cur.fetchone()[0]
        cur.execute("""
            SELECT s.*, m.nama_merek FROM smartphone s
            JOIN merek m ON s.id_merek = m.id_merek
            WHERE s.nama_model LIKE ? OR m.nama_merek LIKE ?
            ORDER BY s.id_smartphone ASC LIMIT ? OFFSET ?
        """, (like_q, like_q, per_page, offset))
    else:
        cur.execute("SELECT COUNT(*) FROM smartphone")
        total = cur.fetchone()[0]
        cur.execute("""
            SELECT s.*, m.nama_merek FROM smartphone s
            JOIN merek m ON s.id_merek = m.id_merek
            ORDER BY s.id_smartphone ASC LIMIT ? OFFSET ?
        """, (per_page, offset))
    items = cur.fetchall()
    total_pages = max(1, (total + per_page - 1) // per_page)
    cur.execute("SELECT * FROM merek ORDER BY nama_merek ASC")
    merek_list = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("smartphone.html", items=items, merek_list=merek_list,
                           q=q, page=page, total_pages=total_pages, total=total)

@app.route("/merek", methods=["GET", "POST"])
@login_required
def merek():
    conn = get_db()
    cur = conn.cursor()
    if request.method == "POST" and session.get("peran") in ["admin", "editor"]:
        aksi = request.form.get("aksi")
        if aksi == "tambah":
            cur.execute("INSERT OR IGNORE INTO merek (nama_merek, negara_asal) VALUES (?, ?)",
                        (request.form["nama_merek"].strip(), request.form.get("negara_asal", "").strip() or None))
            conn.commit()
            flash("Merek berhasil ditambahkan.", "success")
        elif aksi == "edit":
            cur.execute("UPDATE merek SET nama_merek = ?, negara_asal = ? WHERE id_merek = ?",
                        (request.form["nama_merek"].strip(), request.form.get("negara_asal", "").strip() or None, request.form["id_merek"]))
            conn.commit()
            flash("Data merek berhasil diperbarui.", "success")
        elif aksi == "hapus":
            try:
                cur.execute("DELETE FROM merek WHERE id_merek = ?", (request.form["id_merek"],))
                conn.commit()
                flash("Merek dihapus.", "success")
            except Exception:
                flash("Gagal menghapus: merek masih memiliki smartphone.", "danger")
        return redirect(url_for("merek"))
    cur.execute("SELECT m.*, COUNT(s.id_smartphone) AS jumlah_hp FROM merek m LEFT JOIN smartphone s ON m.id_merek = s.id_merek GROUP BY m.id_merek ORDER BY m.nama_merek ASC")
    merek_list = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("merek.html", merek_list=merek_list)

@app.route("/kriteria", methods=["GET", "POST"])
@login_required
def kriteria():
    conn = get_db()
    cur = conn.cursor()
    if request.method == "POST" and session.get("peran") in ["admin", "editor"]:
        cur.execute("SELECT id_kriteria FROM kriteria")
        for row in cur.fetchall():
            kid = row["id_kriteria"]
            bobot_baru = float(request.form.get(f"bobot_{kid}", 0))
            tipe_baru = request.form.get(f"tipe_{kid}", "benefit")
            cur.execute("UPDATE kriteria SET bobot_default = ?, tipe = ? WHERE id_kriteria = ?",
                        (bobot_baru, tipe_baru, kid))
        conn.commit()
        flash("Bobot default kriteria diperbarui!", "success")
        return redirect(url_for("kriteria"))
    cur.execute("SELECT * FROM kriteria ORDER BY id_kriteria ASC")
    kriteria_list = cur.fetchall()
    total_bobot = sum(k["bobot_default"] for k in kriteria_list)
    cur.close()
    conn.close()
    return render_template("kriteria.html", kriteria_list=kriteria_list, total_bobot=total_bobot)

@app.route("/hitung", methods=["GET", "POST"])
@login_required
def hitung():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM kriteria ORDER BY id_kriteria ASC")
    kriteria_list = cur.fetchall()
    cur.execute("SELECT * FROM merek ORDER BY nama_merek ASC")
    merek_list = cur.fetchall()
    cur.close()
    conn.close()
    if request.method == "POST":
        weights_override = {k["id_kriteria"]: float(request.form.get(f"bobot_{k['id_kriteria']}", k["bobot_default"])) for k in kriteria_list}
        id_merek = request.form.get("id_merek")
        id_merek_filter = int(id_merek) if id_merek else None
        catatan = request.form.get("catatan", "").strip()
        try:
            id_perh = run_moora_session(
                id_pengguna=session["id_pengguna"],
                weights_override=weights_override,
                id_merek_filter=id_merek_filter,
                catatan=catatan
            )
            flash(f"Perhitungan MOORA berhasil dijalankan! (Sesi #{id_perh})", "success")
            return redirect(url_for("detail_perhitungan", id_perhitungan=id_perh))
        except ValueError as e:
            flash(str(e), "danger")
    return render_template("hitung.html", kriteria_list=kriteria_list, merek_list=merek_list)

@app.route("/riwayat")
@login_required
def riwayat():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT p.*, u.username FROM perhitungan p JOIN pengguna u ON p.id_pengguna = u.id_pengguna ORDER BY p.id_perhitungan DESC")
    sessions = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("riwayat.html", sessions=sessions)

@app.route("/riwayat/<int:id_perhitungan>")
@login_required
def detail_perhitungan(id_perhitungan):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT p.*, u.username FROM perhitungan p JOIN pengguna u ON p.id_pengguna = u.id_pengguna WHERE p.id_perhitungan = ?", (id_perhitungan,))
    sesi = cur.fetchone()
    if not sesi:
        flash("Sesi tidak ditemukan.", "danger")
        return redirect(url_for("riwayat"))
    cur.execute("SELECT bp.bobot_snapshot, k.kode, k.nama_kriteria, k.tipe FROM bobot_perhitungan bp JOIN kriteria k ON bp.id_kriteria = k.id_kriteria WHERE bp.id_perhitungan = ? ORDER BY k.id_kriteria ASC", (id_perhitungan,))
    bobot_snap = cur.fetchall()
    limit = int(request.args.get("limit", 50))
    sql_detail = "SELECT dp.peringkat, s.nama_model, m.nama_merek, s.ram_mb, s.kamera_mp, s.storage_gb, s.baterai_mah, s.layar_inci, s.harga_inr, dp.skor_benefit, dp.skor_cost, dp.skor_y FROM detail_perhitungan dp JOIN smartphone s ON dp.id_smartphone = s.id_smartphone JOIN merek m ON s.id_merek = m.id_merek WHERE dp.id_perhitungan = ? ORDER BY dp.peringkat ASC"
    if limit > 0:
        sql_detail += f" LIMIT {limit}"
    cur.execute(sql_detail, (id_perhitungan,))
    hasil_list = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("detail.html", sesi=sesi, bobot_snap=bobot_snap, hasil_list=hasil_list, limit=limit)

@app.route("/pengguna", methods=["GET", "POST"])
@login_required
def pengguna():
    if session.get("peran") != "admin":
        flash("Akses ditolak! Hanya Administrator yang dapat mengelola data pengguna.", "danger")
        return redirect(url_for("index"))
    
    conn = get_db()
    cur = conn.cursor()
    
    if request.method == "POST":
        aksi = request.form.get("aksi")
        
        if aksi == "tambah":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            peran = request.form.get("peran", "pegawai")
            
            if len(username) < 3 or len(password) < 4:
                flash("Username minimal 3 karakter dan password minimal 4 karakter!", "danger")
            else:
                cur.execute("SELECT id_pengguna FROM pengguna WHERE username = ?", (username,))
                if cur.fetchone():
                    flash(f"Username '{username}' sudah terdaftar! Gunakan username lain.", "warning")
                else:
                    pwd_hash = generate_password_hash(password)
                    cur.execute(
                        "INSERT INTO pengguna (username, password_hash, peran) VALUES (?, ?, ?)",
                        (username, pwd_hash, peran)
                    )
                    conn.commit()
                    flash(f"Pengguna baru '{username}' dengan peran '{peran}' berhasil ditambahkan!", "success")
        
        elif aksi == "edit":
            id_pengguna = request.form.get("id_pengguna")
            username = request.form.get("username", "").strip()
            peran = request.form.get("peran", "pegawai")
            new_password = request.form.get("password", "").strip()
            
            if len(username) < 3:
                flash("Username minimal 3 karakter!", "danger")
            else:
                cur.execute("SELECT id_pengguna FROM pengguna WHERE username = ? AND id_pengguna != ?", (username, id_pengguna))
                if cur.fetchone():
                    flash(f"Username '{username}' sudah dipakai oleh akun lain!", "warning")
                else:
                    if new_password:
                        if len(new_password) < 4:
                            flash("Password baru minimal 4 karakter!", "danger")
                        else:
                            pwd_hash = generate_password_hash(new_password)
                            cur.execute(
                                "UPDATE pengguna SET username = ?, peran = ?, password_hash = ? WHERE id_pengguna = ?",
                                (username, peran, pwd_hash, id_pengguna)
                            )
                            conn.commit()
                            if int(id_pengguna) == session.get("id_pengguna"):
                                session["username"] = username
                                session["peran"] = peran
                            flash(f"Data pengguna '{username}' dan password berhasil diperbarui!", "success")
                    else:
                        cur.execute(
                            "UPDATE pengguna SET username = ?, peran = ? WHERE id_pengguna = ?",
                            (username, peran, id_pengguna)
                        )
                        conn.commit()
                        if int(id_pengguna) == session.get("id_pengguna"):
                            session["username"] = username
                            session["peran"] = peran
                        flash(f"Data pengguna '{username}' ({peran}) berhasil diperbarui!", "success")
        
        elif aksi == "hapus":
            id_pengguna = request.form.get("id_pengguna")
            if str(id_pengguna) == str(session.get("id_pengguna")):
                flash("Anda tidak dapat menghapus akun Anda sendiri saat sedang login!", "warning")
            else:
                cur.execute("DELETE FROM pengguna WHERE id_pengguna = ?", (id_pengguna,))
                conn.commit()
                flash("Akun pengguna berhasil dihapus!", "success")
        
        cur.close()
        conn.close()
        return redirect(url_for("pengguna"))
    
    cur.execute("SELECT id_pengguna, username, peran, dibuat_pada FROM pengguna ORDER BY id_pengguna ASC")
    user_list = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("pengguna.html", user_list=user_list)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
