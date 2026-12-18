#!/usr/bin/env python3
"""Prepare workbooks used by tools/smoke_excel.mjs from the exported template."""
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "tools" / "out"
template = OUT / "base_scores_template_class1.xlsx"

# Mixed workbook: two valid rows (values unchanged), one out-of-range row and
# one unknown student number row.
wb = load_workbook(template)
ws = wb.active
ws["C2"] = 92
ws["D2"] = 88
ws["E2"] = 80
ws["C4"] = 92
ws["D4"] = 88
ws["E4"] = 80
ws["C5"] = 120  # Liu Yang -> out of range 0-100
ws.append(["99999999", "Unknown Student", 80, None, None])
wb.save(OUT / "import_mixed.xlsx")

# Wrong header workbook: the whole file must be rejected.
wb2 = load_workbook(template)
ws2 = wb2.active
ws2["A1"] = "Student ID"
wb2.save(OUT / "import_bad_header.xlsx")
print("Prepared import_mixed.xlsx and import_bad_header.xlsx")
