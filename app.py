from datetime import datetime, date

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, send_file
from flask_login import login_user, logout_user, login_required, current_user

from config import Config, JURUSAN_OPTIONS
from extensions import db, login_manager
from models import Admin, Person, AttendanceLog
from utils.face_utils import base64_to_image_array, get_face_encoding, find_best_match
from utils.sheets_utils import append_attendance
from utils.report_utils import generate_excel_report


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)

    with app.app_context():
        db.create_all()
        _buat_admin_default()

    register_routes(app)
    return app


def _buat_admin_default():
    """Kalau belum ada admin sama sekali, buatkan 1 akun default (username: admin / password: admin123)."""
    if Admin.query.count() == 0:
        admin = Admin(username="admin")
        admin.set_password("admin123")
        db.session.add(admin)
        db.session.commit()
        print("Admin default dibuat -> username: admin | password: admin123 (SEGERA GANTI!)")


@login_manager.user_loader
def load_user(user_id):
    return Admin.query.get(int(user_id))


def register_routes(app):

    # ---------- HALAMAN ABSEN (PUBLIK, tanpa login, untuk kios/tablet) ----------

    @app.route("/")
    def index():
        return redirect(url_for("absen"))

    @app.route("/absen")
    def absen():
        return render_template("absen.html", jurusan_options=JURUSAN_OPTIONS)

    @app.route("/api/absen", methods=["POST"])
    def api_absen():
        data = request.get_json()
        image_b64 = data.get("image")
        tipe = data.get("tipe", "Masuk")  # "Masuk" atau "Pulang"

        if not image_b64:
            return jsonify({"status": "error", "message": "Gambar tidak ditemukan."}), 400

        image_array = base64_to_image_array(image_b64)
        encoding, error = get_face_encoding(image_array)

        if error:
            return jsonify({"status": "error", "message": error}), 400

        known_people = Person.query.all()
        person, distance = find_best_match(
            encoding, known_people, tolerance=app.config["FACE_MATCH_TOLERANCE"]
        )

        if person is None:
            return jsonify({
                "status": "not_found",
                "message": "Wajah tidak dikenali. Silakan daftar terlebih dahulu ke admin."
            }), 404

        now = datetime.now()

        # Cegah absen dobel dengan tipe yang sama di hari yang sama
        sudah_absen = AttendanceLog.query.filter_by(
            person_id=person.id, tanggal=now.date(), tipe=tipe
        ).first()
        if sudah_absen:
            return jsonify({
                "status": "duplicate",
                "message": f"{person.nama} sudah absen {tipe} hari ini pukul {sudah_absen.jam.strftime('%H:%M:%S')}."
            }), 409

        log = AttendanceLog(
            person_id=person.id,
            nama=person.nama,
            nis_nip=person.nis_nip,
            kelas=person.kelas,
            jurusan=person.jurusan,
            tanggal=now.date(),
            jam=now.time(),
            tipe=tipe,
        )
        db.session.add(log)
        db.session.commit()

        # Kirim ke Google Sheets. Kalau gagal (misal internet putus), data tetap aman di DB lokal.
        try:
            append_attendance(
                app.config["GOOGLE_SERVICE_ACCOUNT_FILE"],
                app.config["GOOGLE_SHEET_NAME"],
                person.nama,
                person.nis_nip,
                person.kelas,
                person.jurusan,
                now.strftime("%d-%m-%Y"),
                now.strftime("%H:%M:%S"),
                tipe,
            )
            log.synced_to_sheet = True
            db.session.commit()
        except Exception as e:
            print(f"[WARNING] Gagal sync ke Google Sheets: {e}")

        return jsonify({
            "status": "success",
            "message": f"Absen {tipe} berhasil!",
            "nama": person.nama,
            "nis_nip": person.nis_nip,
            "kelas": person.kelas,
            "jurusan": person.jurusan,
            "jurusan_color": JURUSAN_OPTIONS.get(person.jurusan, {}).get("color", "#4F46E5"),
            "jam": now.strftime("%H:%M:%S"),
            "tanggal": now.strftime("%d-%m-%Y"),
        })

    # ---------- AUTH ADMIN ----------

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            username = request.form.get("username")
            password = request.form.get("password")
            admin = Admin.query.filter_by(username=username).first()

            if admin and admin.check_password(password):
                login_user(admin)
                return redirect(url_for("dashboard"))

            flash("Username atau password salah.", "error")

        return render_template("login.html")

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        return redirect(url_for("login"))

    # ---------- DASHBOARD ADMIN ----------

    @app.route("/dashboard")
    @login_required
    def dashboard():
        today = date.today()
        logs_hari_ini = AttendanceLog.query.filter_by(tanggal=today).order_by(AttendanceLog.jam.desc()).all()
        total_terdaftar = Person.query.count()
        return render_template(
            "dashboard.html",
            logs=logs_hari_ini,
            total_terdaftar=total_terdaftar,
            today=today.strftime("%d-%m-%Y"),
            jurusan_options=JURUSAN_OPTIONS,
        )

    @app.route("/download-report")
    @login_required
    def download_report():
        start_str = request.args.get("start")
        end_str = request.args.get("end")

        start_date = datetime.strptime(start_str, "%Y-%m-%d").date()
        end_date = datetime.strptime(end_str, "%Y-%m-%d").date()

        logs = (
            AttendanceLog.query.filter(AttendanceLog.tanggal >= start_date, AttendanceLog.tanggal <= end_date)
            .order_by(AttendanceLog.tanggal, AttendanceLog.jam)
            .all()
        )

        buffer = generate_excel_report(logs, start_date.strftime("%d-%m-%Y"), end_date.strftime("%d-%m-%Y"))
        filename = f"rekap-absensi_{start_str}_sd_{end_str}.xlsx"

        return send_file(
            buffer,
            as_attachment=True,
            download_name=filename,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    # ---------- MANAJEMEN DATA WAJAH ----------

    @app.route("/daftar-wajah")
    @login_required
    def daftar_wajah():
        people = Person.query.order_by(Person.nama).all()
        return render_template("daftar_wajah.html", people=people, jurusan_options=JURUSAN_OPTIONS)

    @app.route("/api/daftar-wajah", methods=["POST"])
    @login_required
    def api_daftar_wajah():
        data = request.get_json()
        nama = data.get("nama", "").strip()
        nis_nip = data.get("nis_nip", "").strip()
        kelas = data.get("kelas", "").strip()
        jurusan = data.get("jurusan", "").strip().upper()
        image_b64 = data.get("image")

        if not nama or not nis_nip or not kelas or not jurusan or not image_b64:
            return jsonify({"status": "error", "message": "Nama, NIS/NIP, kelas, jurusan, dan foto wajib diisi."}), 400

        if jurusan not in JURUSAN_OPTIONS:
            return jsonify({"status": "error", "message": "Jurusan tidak valid."}), 400

        if Person.query.filter_by(nis_nip=nis_nip).first():
            return jsonify({"status": "error", "message": "NIS/NIP sudah terdaftar."}), 400

        image_array = base64_to_image_array(image_b64)
        encoding, error = get_face_encoding(image_array)

        if error:
            return jsonify({"status": "error", "message": error}), 400

        person = Person(nama=nama, nis_nip=nis_nip, kelas=kelas, jurusan=jurusan)
        person.set_encoding_list(encoding)
        db.session.add(person)
        db.session.commit()

        return jsonify({"status": "success", "message": f"{nama} berhasil didaftarkan."})

    @app.route("/api/hapus-wajah/<int:person_id>", methods=["POST"])
    @login_required
    def api_hapus_wajah(person_id):
        person = Person.query.get_or_404(person_id)
        db.session.delete(person)
        db.session.commit()
        return jsonify({"status": "success", "message": f"{person.nama} dihapus dari daftar."})


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)