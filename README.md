# Sistem Absensi Face Recognition — Project PKL

Website absensi menggunakan pengenalan wajah (face recognition). Absen langsung
diverifikasi (nama + jam muncul di layar), tersimpan ke database lokal sebagai
backup, dan direkap otomatis ke **Google Sheets** supaya bisa diakses & didownload
dari mana saja.

## Fitur

- Absen wajah lewat browser (webcam), tanpa install aplikasi tambahan
- Verifikasi otomatis: muncul nama & jam saat absen berhasil
- Cegah absen dobel di hari & tipe yang sama
- Rekap otomatis ke Google Sheets
- Login admin (Flask-Login)
- Kelola data wajah (tambah/hapus orang yang boleh absen)
- Download laporan Excel per periode tanggal

## Struktur Project

```
absensi-face-recognition/
├── app.py                  # Route utama Flask
├── config.py                # Konfigurasi (secret key, tolerance, dsb)
├── extensions.py             # Inisialisasi db & login manager
├── models.py                 # Model database (Admin, Person, AttendanceLog)
├── requirements.txt
├── Dockerfile
├── utils/
│   ├── face_utils.py         # Encoding & pencocokan wajah
│   ├── sheets_utils.py       # Integrasi Google Sheets
│   └── report_utils.py       # Generate laporan Excel
├── templates/                # Halaman HTML (absen, login, dashboard, dst)
├── static/                   # CSS & JS (termasuk akses webcam)
└── credentials/               # Taruh service_account.json di sini (JANGAN di-commit)
```

## 1. Setup di Lokal (untuk development/testing dulu)

### a. Install dependensi

Catatan: `face_recognition` butuh `dlib`, yang butuh **CMake** dan **compiler C++**
terpasang di komputer kamu.

- **Windows**: install [CMake](https://cmake.org/download/) dan "Desktop development with C++"
  dari Visual Studio Build Tools.
- **Linux (Ubuntu/Debian)**: `sudo apt install cmake build-essential libopenblas-dev liblapack-dev`
- **Mac**: `brew install cmake`

Lalu:

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### b. Jalankan aplikasi

```bash
python app.py
```

Buka `http://localhost:5000` → halaman absen. Login admin di `http://localhost:5000/login`
dengan akun default:

```
username: admin
password: admin123
```

**Segera ganti password ini setelah login pertama kali** (lihat bagian "Pengembangan Lanjutan"
di bawah kalau mau menambahkan fitur ganti password).

## 2. Setup Google Sheets

1. Buka [Google Cloud Console](https://console.cloud.google.com/) → buat project baru.
2. Aktifkan **Google Sheets API** dan **Google Drive API** (menu "APIs & Services" → "Enable APIs").
3. Buat **Service Account** (menu "IAM & Admin" → "Service Accounts" → "Create Service Account").
4. Setelah service account dibuat, buka tab "Keys" → "Add Key" → "Create new key" → pilih JSON.
   File JSON akan terdownload.
5. Simpan file itu sebagai `credentials/service_account.json` di folder project ini.
6. Buka Google Sheets, buat spreadsheet baru dengan nama **"Rekap Absensi PKL"** (atau sesuai
   `GOOGLE_SHEET_NAME` di `.env`).
7. **Penting:** buka file `service_account.json`, cari field `client_email` (contoh:
   `absensi@nama-project.iam.gserviceaccount.com`). Share spreadsheet tadi ke email tersebut
   dengan akses **Editor**, sama seperti share ke orang lain.
8. Selesai — aplikasi akan otomatis membuat sheet/tab "Absensi" dengan header saat data pertama masuk.

## 3. Deploy Online (Render.com — gratis, support Docker)

Karena `face_recognition`/`dlib` butuh proses build khusus, cara paling stabil adalah deploy
pakai **Docker** (sudah disiapkan di `Dockerfile`).

1. Push project ini ke GitHub (pastikan `credentials/service_account.json` **tidak** ikut ter-push —
   sudah diatur di `.gitignore`).
2. Buka [render.com](https://render.com) → New → Web Service → hubungkan repo GitHub kamu.
3. Render akan otomatis mendeteksi `Dockerfile`. Pilih **Environment: Docker**.
4. Di bagian **Environment Variables**, tambahkan:
   - `SECRET_KEY` → string acak
   - `GOOGLE_SHEET_NAME` → nama spreadsheet kamu
5. Untuk file `service_account.json`, karena tidak boleh di-commit ke GitHub, ada 2 opsi:
   - **Opsi mudah**: pakai fitur "Secret Files" di Render — upload file tersebut lewat dashboard,
     arahkan path-nya sesuai `GOOGLE_SERVICE_ACCOUNT_FILE`.
   - **Opsi alternatif**: simpan isi JSON sebagai environment variable, lalu modifikasi
     `sheets_utils.py` untuk load dari string (`Credentials.from_service_account_info`) — tanyakan
     ke saya kalau butuh bantuan bagian ini.
6. Deploy. Proses build pertama kali agak lama (5-10 menit) karena compile `dlib`.

**Alternatif hosting lain yang juga support Docker:** Railway.app, Fly.io.

## 4. Cara Kerja Singkat (untuk laporan PKL kamu)

1. **Registrasi wajah**: admin ambil foto siswa/karyawan lewat webcam → sistem mengubah wajah
   menjadi 128 angka unik (*face encoding*) menggunakan library `face_recognition` → disimpan ke database.
2. **Proses absen**: saat seseorang absen, sistem ambil foto → hitung encoding wajahnya → bandingkan
   jaraknya (*face distance*) dengan semua encoding yang terdaftar → kalau jaraknya di bawah
   threshold (default 0.45), dianggap cocok.
3. **Verifikasi**: kalau cocok, muncul pesan sukses berisi nama & jam, data disimpan ke database
   lokal (backup) sekaligus dikirim ke Google Sheets.
4. **Laporan**: admin bisa pilih rentang tanggal di dashboard, lalu download rekap dalam bentuk file Excel.

## 5. Ide Pengembangan Lanjutan (opsional, buat nilai plus)

- Halaman ganti password admin
- Notifikasi WhatsApp/Telegram saat siswa absen (pakai API pihak ketiga)
- Deteksi liveness sederhana (cegah orang absen pakai foto orang lain di HP)
- Statistik keterlambatan otomatis
- Multi-admin dengan role berbeda

---

Kalau ada bagian yang error saat testing (terutama install `dlib`) atau butuh bantuan
setup Google Sheets / deploy, tinggal bilang saja bagian mana yang stuck.
