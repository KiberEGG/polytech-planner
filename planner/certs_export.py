"""Пустые шаблоны Excel/CSV для списка участников."""

import csv
import io

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

from .certs_schema import COLUMNS, EXAMPLE_ROW


def template_xlsx_bytes() -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Участники"
    ws.append(["Шаблон списка участников для печати дипломов"])
    ws["A1"].font = Font(bold=True, size=12)
    ws.append([])
    ws.append(COLUMNS)
    for cell in ws[3]:
        cell.font = Font(bold=True)
    ws.append(EXAMPLE_ROW)
    for i, col in enumerate(COLUMNS, start=1):
        width = max(len(col), len(str(EXAMPLE_ROW[i - 1]))) + 2
        ws.column_dimensions[get_column_letter(i)].width = min(width, 50)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def template_csv_bytes() -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf, delimiter=";")
    writer.writerow(COLUMNS)
    writer.writerow(EXAMPLE_ROW)
    return buf.getvalue().encode("utf-8-sig")