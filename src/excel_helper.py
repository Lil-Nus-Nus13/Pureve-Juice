from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

EXCEL_PATH = Path(__file__).resolve().parent / "pesanan.xlsx"


def simpan_ke_excel(pesanan: dict) -> None:
    headers = [
        "Waktu",
        "Nama Pemesan",
        "Menu Jus",
        "Jumlah",
        "Harga Satuan",
        "Total Harga",
        "Alamat",
        "Metode Pembayaran",
        "Status",
    ]
    if not EXCEL_PATH.exists():
        wb = Workbook()
        ws = wb.active
        ws.title = "Pesanan"
        ws.append(headers)
    else:
        wb = load_workbook(EXCEL_PATH)
        ws = wb.active

    ws.append([
        pesanan["waktu"],
        pesanan["nama_pemesan"],
        pesanan["nama_jus"],
        pesanan["jumlah"],
        pesanan["harga_str"],
        pesanan["total_str"],
        pesanan["alamat"],
        pesanan["metode"],
        pesanan["status"],
    ])

    tipis = Side(border_style="thin", color="BFBFBF")
    border_all = Border(left=tipis, right=tipis, top=tipis, bottom=tipis)
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    zebra_fill = PatternFill(start_color="F2F7FB", end_color="F2F7FB", fill_type="solid")

    ws.row_dimensions[1].height = 28
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = border_all

    kolom_tengah = {1, 4, 8, 9}
    kolom_kanan = {5, 6}
    for row_idx in range(2, ws.max_row + 1):
        ws.row_dimensions[row_idx].height = 22
        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.border = border_all
            if row_idx % 2 == 1:
                cell.fill = zebra_fill
            if col_idx in kolom_tengah:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            elif col_idx in kolom_kanan:
                cell.alignment = Alignment(horizontal="right", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")

    for col_idx in range(1, len(headers) + 1):
        kolom_huruf = get_column_letter(col_idx)
        panjang_maks = max(
            len(str(ws.cell(row=r, column=col_idx).value or ""))
            for r in range(1, ws.max_row + 1)
        )
        ws.column_dimensions[kolom_huruf].width = panjang_maks + 4

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{ws.max_row}"
    wb.save(EXCEL_PATH)
    
    import os
from openpyxl import Workbook, load_workbook

import os
from openpyxl import Workbook, load_workbook
FILE_KOMPLAIN = os.path.join(os.path.dirname(__file__), "komplain.xlsx")


def simpan_komplain(waktu: str, user_id: int, nama: str, pesan: str) -> None:
    if os.path.exists(FILE_KOMPLAIN):
        wb = load_workbook(FILE_KOMPLAIN)
        ws = wb.active
    else:
        wb = Workbook()
        ws = wb.active
        ws.title = "Komplain"
        ws.append(["Waktu", "User ID", "Nama", "Pesan Komplain"])

    ws.append([waktu, user_id, nama, pesan])
    wb.save(FILE_KOMPLAIN)