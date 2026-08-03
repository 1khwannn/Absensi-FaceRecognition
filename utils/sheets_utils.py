import os

import gspread
from google.oauth2.service_account import Credentials

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

_client = None
_sheet = None


def get_sheet(credentials_file, sheet_name):
    """
    Ambil koneksi ke worksheet 'Absensi'. Kalau sheet/tab belum ada, otomatis dibuat.
    Menggunakan cache sederhana supaya tidak login ulang setiap request.
    """
    global _client, _sheet

    if _sheet is not None:
        return _sheet

    if not os.path.exists(credentials_file):
        raise FileNotFoundError(
            f"File service account tidak ditemukan di {credentials_file}. "
            "Lihat README.md bagian 'Setup Google Sheets'."
        )

    creds = Credentials.from_service_account_file(credentials_file, scopes=SCOPES)
    _client = gspread.authorize(creds)

    spreadsheet = _client.open(sheet_name)

    try:
        worksheet = spreadsheet.worksheet("Absensi")
    except gspread.WorksheetNotFound:
        worksheet = spreadsheet.add_worksheet(title="Absensi", rows=1000, cols=8)
        worksheet.append_row(["Nama", "NIS/NIP", "Kelas", "Jurusan", "Tanggal", "Jam", "Tipe"])

    _sheet = worksheet
    return _sheet


def append_attendance(credentials_file, sheet_name, nama, nis_nip, kelas, jurusan, tanggal, jam, tipe):
    """Tambahkan satu baris absensi ke Google Sheets. Raise error kalau gagal (ditangani caller)."""
    worksheet = get_sheet(credentials_file, sheet_name)
    worksheet.append_row([nama, nis_nip, kelas, jurusan, tanggal, jam, tipe])