#!/usr/bin/env python3
"""Verify exported workbooks against the ranking JSON produced by the API."""
import json
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "tools" / "out"
ranking_json = json.loads((OUT / "ranking_class1.json").read_text(encoding="utf-8"))
checks = 0


def check(name, condition, detail=""):
    global checks
    if not condition:
        raise AssertionError(f"{name} {detail}")
    checks += 1
    print(f"PASS {checks:02d} {name}{' — ' + detail if detail else ''}")


def close(a, b, eps=0.001):
    return abs(float(a) - float(b)) <= eps


# ---------------------------------------------------------------------------
# Class ranking workbook
# ---------------------------------------------------------------------------
wb = load_workbook(OUT / "ranking_class1_final.xlsx", data_only=True)
ws = wb["Ranking"]
check("ranking workbook sheet", ws is not None)
check("ranking title", ws["A1"].value == "Comprehensive Evaluation Ranking")
check("ranking title merged", "A1:G1" in [str(r) for r in ws.merged_cells.ranges])
check("ranking term row", ws["A2"].value == "Term: 2026-2027-1")
check("ranking class row", ws["A3"].value == "Class: Computer Science 2401")
headers = [ws.cell(row=4, column=c).value for c in range(1, 8)]
check("ranking headers", headers == ["Rank", "Student No.", "Name", "Base Total", "Bonus Total", "Deduction", "Final Score"], str(headers))

for index, expected in enumerate(ranking_json):
    row = 5 + index
    excel_rank = ws.cell(row=row, column=1).value
    excel_no = ws.cell(row=row, column=2).value
    excel_name = ws.cell(row=row, column=3).value
    check(f"rank row {row} rank/name", close(excel_rank, expected["rank"]) and excel_no == expected["studentNo"] and excel_name == expected["studentName"])
    check(f"rank row {row} is numeric", ws.cell(row=row, column=1).data_type == "n" and all(ws.cell(row=row, column=c).data_type == "n" for c in (4, 5, 6, 7)))
    check(
        f"rank row {row} totals equal API",
        all(close(ws.cell(row=row, column=c).value, expected[key]) for c, key in ((4, "baseTotal"), (5, "bonusTotal"), (6, "deductionTotal"), (7, "finalScore"))),
        f"final={expected['finalScore']}",
    )

li_wei = next(row for row in ranking_json if row["studentId"] == 7)
zhang_min = next(row for row in ranking_json if row["studentId"] == 9)
check("tie on final score and base total in API", close(li_wei["finalScore"], zhang_min["finalScore"]) and close(li_wei["baseTotal"], zhang_min["baseTotal"]))
check("tie broken by student id", li_wei["rank"] < zhang_min["rank"], f"{li_wei['rank']} < {zhang_min['rank']}")
check("excel contains tie-break note", "Tie-break rule" in (ws.cell(row=10, column=1).value or ""))
check("ranking header cells have borders", ws.cell(row=4, column=1).border.left.style is not None)
check("ranking column width set", ws.column_dimensions["A"].width > 5)

# ---------------------------------------------------------------------------
# Individual report workbook
# ---------------------------------------------------------------------------
wb2 = load_workbook(OUT / "report_student1_final.xlsx", data_only=True)
ws2 = wb2["Student Report"]
check("report title", ws2["A1"].value == "Student Comprehensive Evaluation Report")
check("report title merged", "A1:H1" in [str(r) for r in ws2.merged_cells.ranges])
check("report term", ws2["C2"].value == "2026-2027-1")
check("report student no", ws2["G2"].value == "20240101")
check("report name", ws2["C3"].value == "Li Wei")
check("report final score is numeric", ws2["G5"].data_type == "n" and close(ws2["G5"].value, li_wei["finalScore"]), f"G5={ws2['G5'].value!r}")
report_headers = [ws2.cell(row=7, column=c).value for c in range(1, 9)]
check(
    "report headers",
    report_headers == ["Category", "Type", "Base", "Bonus", "Deduction", "Cap", "Weight", "Contribution"],
    str(report_headers),
)
category_rows = list(range(8, 15))
check("report explores all 7 categories", len(category_rows) == 7 and ws2["A8"].value == "Academic Performance" and ws2["A14"].value == "Disciplinary Deductions")
check("report total row label", ws2["A15"].value == "Total")
check("report base total", close(ws2["C15"].value, li_wei["baseTotal"]), f"C15={ws2['C15'].value}")
check("report bonus total", close(ws2["D15"].value, li_wei["bonusTotal"]), f"D15={ws2['D15'].value}")
check("report deduction total", close(ws2["E15"].value, li_wei["deductionTotal"]), f"E15={ws2['E15'].value}")
check("report final total", close(ws2["H15"].value, li_wei["finalScore"]), f"H15={ws2['H15'].value}")
check("report total cells are numeric", all(ws2.cell(row=15, column=c).data_type == "n" for c in (3, 4, 5, 8)))
check("report contribution sum equals final score", close(sum(float(ws2.cell(row=r, column=8).value or 0) for r in category_rows), li_wei["finalScore"]))
check("report first category row values", close(ws2["C8"].value, 92) and close(ws2["F8"].value, 100) and close(ws2["G8"].value, 0.6) and close(ws2["H8"].value, 55.2))

print(f"\nALL {checks} EXCEL CHECKS PASSED")
