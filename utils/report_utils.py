import io

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill


def generate_excel_report(logs, start_date, end_date):
    """
    Buat file Excel (di memory, tidak disimpan ke disk) dari list AttendanceLog.
    Return: BytesIO yang siap dikirim sebagai file download.
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "Rekap Absensi"

    ws.merge_cells("A1:G1")
    ws["A1"] = f"Rekap Absensi ({start_date} s/d {end_date})"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A1"].alignment = Alignment(horizontal="center")

    headers = ["No", "Nama", "NIS/NIP", "Kelas", "Jurusan", "Tanggal", "Jam", "Tipe"]
    header_row = 3
    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=header_row, column=col, value=header)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        cell.alignment = Alignment(horizontal="center")

    for i, log in enumerate(logs, start=1):
        row = header_row + i
        ws.cell(row=row, column=1, value=i)
        ws.cell(row=row, column=2, value=log.nama)
        ws.cell(row=row, column=3, value=log.nis_nip)
        ws.cell(row=row, column=4, value=log.kelas)
        ws.cell(row=row, column=5, value=log.jurusan)
        ws.cell(row=row, column=6, value=log.tanggal.strftime("%d-%m-%Y"))
        ws.cell(row=row, column=7, value=log.jam.strftime("%H:%M:%S"))
        ws.cell(row=row, column=8, value=log.tipe)

    # Lebar kolom biar rapi
    for col, width in zip("ABCDEFGH", [5, 25, 15, 10, 12, 14, 12, 10]):
        ws.column_dimensions[col].width = width

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer