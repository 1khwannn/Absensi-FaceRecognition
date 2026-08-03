import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # Kunci rahasia untuk session Flask, GANTI saat production
    SECRET_KEY = os.environ.get("SECRET_KEY", "ganti-dengan-random-secret-key")

    # Database lokal (SQLite) untuk data wajah, admin, dan backup absensi
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'absensi.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Threshold kemiripan wajah (semakin kecil = semakin ketat)
    FACE_MATCH_TOLERANCE = float(os.environ.get("FACE_MATCH_TOLERANCE", 0.45))

    # Google Sheets
    GOOGLE_SERVICE_ACCOUNT_FILE = os.environ.get(
        "GOOGLE_SERVICE_ACCOUNT_FILE", os.path.join(BASE_DIR, "credentials", "service_account.json")
    )
    GOOGLE_SHEET_NAME = os.environ.get("GOOGLE_SHEET_NAME", "Rekap Absensi PKL")

    # Jam batas absen "Masuk" vs otomatis dianggap "Pulang" (opsional, bisa disesuaikan)
    JAM_BATAS_MASUK = os.environ.get("JAM_BATAS_MASUK", "12:00")


# Daftar jurusan yang tersedia, lengkap dengan warna badge masing-masing (dipakai di UI)
JURUSAN_OPTIONS = {
    "RPL": {"label": "Rekayasa Perangkat Lunak", "color": "#4F46E5"},
    "TKJ": {"label": "Teknik Komputer & Jaringan", "color": "#0EA5A4"},
    "DKV": {"label": "Desain Komunikasi Visual", "color": "#DB2777"},
    "TOI": {"label": "Teknik Otomasi Industri", "color": "#EA580C"},
    "LPB": {"label": "Layanan Perbankan", "color": "#16A34A"},
}