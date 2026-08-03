import json
from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from extensions import db


class Admin(UserMixin, db.Model):
    """Akun admin untuk login ke dashboard."""

    __tablename__ = "admin"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Person(db.Model):
    """Data orang yang wajahnya sudah didaftarkan (siswa/karyawan)."""

    __tablename__ = "person"

    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(120), nullable=False)
    nis_nip = db.Column(db.String(50), unique=True, nullable=False)
    kelas = db.Column(db.String(30), nullable=False, default="")
    jurusan = db.Column(db.String(80), nullable=False, default="")
    # encoding wajah (128 angka) disimpan sebagai teks JSON
    face_encoding = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def get_encoding_list(self):
        return json.loads(self.face_encoding)

    def set_encoding_list(self, encoding):
        # encoding berupa numpy array -> ubah ke list biasa dulu
        self.face_encoding = json.dumps(list(map(float, encoding)))


class AttendanceLog(db.Model):
    """Backup lokal setiap kali ada absen berhasil (selain dikirim ke Google Sheets)."""

    __tablename__ = "attendance_log"

    id = db.Column(db.Integer, primary_key=True)
    person_id = db.Column(db.Integer, db.ForeignKey("person.id"), nullable=False)
    nama = db.Column(db.String(120), nullable=False)
    nis_nip = db.Column(db.String(50), nullable=False)
    kelas = db.Column(db.String(30), nullable=False, default="")
    jurusan = db.Column(db.String(80), nullable=False, default="")
    tanggal = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    jam = db.Column(db.Time, nullable=False, default=datetime.utcnow)
    tipe = db.Column(db.String(20), nullable=False)  # "Masuk" atau "Pulang"
    synced_to_sheet = db.Column(db.Boolean, default=False)

    person = db.relationship("Person", backref="attendance_logs")