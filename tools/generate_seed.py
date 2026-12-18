#!/usr/bin/env python3
"""Generate sql/02_seed.sql for the demo dataset.

The published term (2025-2026-2) is calculated with the same formula as the
backend so that a recalculation of the seed data gives identical numbers.
Run:  python tools/generate_seed.py
"""
from __future__ import annotations

import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PASSWORD_HASH = "$2a$10$fDXBmGF8wigOx58GzMKVne/Et7Tk7Ij.lXxLjcsrtkmGs..0mKviq"  # BCrypt hash of "123456"


def D(value) -> Decimal:
    return Decimal(str(value))


def q2(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def num(value):
    if value is None:
        return None
    return float(value)


def sql_str(value):
    if value is None:
        return "NULL"
    return "'" + str(value).replace("'", "''") + "'"


def sql_num(value):
    if value is None:
        return "NULL"
    if isinstance(value, Decimal):
        return format(value, "f")
    return str(value)


def insert(table, columns, rows):
    lines = [f"INSERT INTO {table} ({', '.join(columns)}) VALUES"]
    values = []
    for row in rows:
        cells = []
        for value in row:
            if value is None:
                cells.append("NULL")
            elif isinstance(value, (int, Decimal)):
                cells.append(sql_num(value))
            else:
                cells.append(sql_str(value))
        values.append("  (" + ", ".join(cells) + ")")
    lines.append(",\n".join(values) + ";")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Reference data
# ---------------------------------------------------------------------------
majors = [
    (1, "Computer Science", "CS"),
    (2, "Software Engineering", "SE"),
]

users = [
    (1, "admin", "Administrator", "ADMIN"),
    (2, "advisor1", "Dr. Chen", "ADVISOR"),
    (3, "advisor2", "Prof. Liu", "ADVISOR"),
    (4, "rep1", "Wang Yu", "REP"),
    (5, "rep2", "Zhao Hang", "REP"),
    (6, "rep3", "Sun Qi", "REP"),
    (7, "student1", "Li Wei", "STUDENT"),
    (8, "student2", "Wang Fang", "STUDENT"),
    (9, "student3", "Zhang Min", "STUDENT"),
    (10, "student4", "Liu Yang", "STUDENT"),
    (11, "student5", "Chen Jie", "STUDENT"),
    (12, "student6", "Zhao Lei", "STUDENT"),
    (13, "student7", "Sun Li", "STUDENT"),
    (14, "student8", "Zhou Yu", "STUDENT"),
]

classes = [
    # id, name, major, grade, rep
    (1, "Computer Science 2401", 1, 2024, 4),
    (2, "Computer Science 2402", 1, 2024, 5),
    (3, "Software Engineering 2401", 2, 2024, 6),
]

advisor_classes = [(2, 1), (2, 2), (3, 3)]

profiles = [
    # user, student_no, major, class, enrollment
    (7, "20240101", 1, 1, 2024),
    (8, "20240102", 1, 1, 2024),
    (9, "20240103", 1, 1, 2024),
    (10, "20240104", 1, 1, 2024),
    (11, "20240201", 1, 2, 2024),
    (12, "20240202", 1, 2, 2024),
    (13, "20240301", 2, 3, 2024),
    (14, "20240302", 2, 3, 2024),
]

terms = [
    (1, "2025-2026-2", "2026-02-20", "2026-07-10", "PUBLISHED"),
    (2, "2026-2027-1", "2026-09-01", "2027-01-15", "OPEN"),
]

categories = [
    # id, name, code, type, weight, max, sort
    (1, "Academic Performance", "ACADEMIC", "BASE", D("0.60"), D("100.00"), 1),
    (2, "Civic & Ethical Conduct", "CONDUCT", "BASE", D("0.25"), D("100.00"), 2),
    (3, "Cultural & Sports", "CULTURE_SPORTS", "BASE", D("0.15"), D("100.00"), 3),
    (4, "Volunteer Service", "VOLUNTEER", "BONUS", D("1.00"), D("20.00"), 4),
    (5, "Competition Awards", "COMPETITION", "BONUS", D("1.00"), D("30.00"), 5),
    (6, "Student Leadership", "LEADERSHIP", "BONUS", D("1.00"), D("10.00"), 6),
    (7, "Disciplinary Deductions", "DISCIPLINE", "DEDUCTION", D("1.00"), D("100.00"), 7),
]

rules = [
    # id, category, name, points, min, max, description
    (1, 4, "Community Service Activity", D("2.00"), D("0.00"), D("5.00"),
     "Approved volunteer activity, one record per activity"),
    (2, 4, "Blood Donation", D("3.00"), D("0.00"), D("3.00"),
     "Blood donation certificate"),
    (3, 5, "Provincial Competition Award", D("10.00"), D("5.00"), D("20.00"),
     "Provincial-level academic or skills competition"),
    (4, 5, "National Competition Award", D("20.00"), D("10.00"), D("30.00"),
     "National-level academic or skills competition"),
    (5, 6, "Class Officer", D("3.00"), D("0.00"), D("5.00"),
     "Class monitor, study monitor, etc."),
    (6, 6, "Student Club Leader", D("2.00"), D("0.00"), D("4.00"),
     "President or vice president of a registered student club"),
    (7, 7, "Disciplinary Warning", D("5.00"), D("1.00"), D("20.00"),
     "Formal disciplinary warning or above"),
    (8, 7, "Late Attendance", D("1.00"), D("0.00"), D("5.00"),
     "Late attendance at required activities"),
]

# base scores: term -> student -> category -> score
base_scores = {
    1: {
        7: {1: "90", 2: "88", 3: "85"},
        8: {1: "88", 2: "92", 3: "80"},
        9: {1: "86", 2: "84", 3: "82"},
        10: {1: "78", 2: "80", 3: "75"},
        11: {1: "91", 2: "87", 3: "80"},
        12: {1: "83", 2: "82", 3: "88"},
        13: {1: "94", 2: "92", 3: "86"},
        14: {1: "81", 2: "84", 3: "78"},
    },
    2: {
        7: {1: "92", 2: "88", 3: "80"},
        8: {1: "88", 2: "90", 3: "85"},
        9: {1: "92", 2: "88", 3: "80"},
        10: {1: "75", 2: "82", 3: "70"},
        11: {1: "90", 2: "86", 3: "78"},
        12: {1: "84", 2: "80", 3: "90"},
        13: {1: "95", 2: "90", 3: "85"},
        14: {1: "80", 2: "85", 3: "75"},
    },
}

# Applications: id, student, term, rule, category, reason, applied, awarded,
# status, current_tier, version, submitted_at, reviewed_at, logs
# logs: (tier, action, points_after, comment, reviewer, created_at)
applications = [
    (1, 7, 1, 1, 4, "Volunteered at the campus Welcome Day for 4 hours.",
     D("2.00"), D("2.00"), "APPROVED", 3, 3,
     "2026-05-10 09:00:00", "2026-06-02 14:30:00", [
         (1, "APPROVE", D("2.00"), "Certificate and 4 service hours verified.", 4, "2026-05-15 10:00:00"),
         (2, "APPROVE", D("2.00"), "Confirmed.", 2, "2026-06-02 14:30:00"),
     ]),
    (2, 13, 1, 3, 5, "Won second prize in the provincial programming contest.",
     D("10.00"), D("10.00"), "APPROVED", 3, 3,
     "2026-05-12 10:00:00", "2026-06-02 15:00:00", [
         (1, "APPROVE", D("10.00"), "Award certificate matches the provincial contest.", 6, "2026-05-16 09:00:00"),
         (2, "APPROVE", D("10.00"), "Confirmed.", 3, "2026-06-02 15:00:00"),
     ]),
    (3, 7, 2, 1, 4, "Volunteered at the campus Welcome Day for 4 hours.",
     D("2.00"), D("2.00"), "APPROVED", 3, 3,
     "2026-10-05 09:00:00", "2026-10-12 14:00:00", [
         (1, "APPROVE", D("2.00"), "Signed service record verified.", 4, "2026-10-08 10:00:00"),
         (2, "APPROVE", D("2.00"), "Approved as recommended.", 2, "2026-10-12 14:00:00"),
     ]),
    (4, 8, 2, 3, 5, "Won second prize in the provincial programming contest.",
     D("10.00"), D("10.00"), "APPROVED", 3, 3,
     "2026-10-06 09:30:00", "2026-10-13 11:00:00", [
         (1, "APPROVE", D("10.00"), "Provincial award certificate verified.", 4, "2026-10-09 10:30:00"),
         (2, "APPROVE", D("10.00"), "Approved as recommended.", 2, "2026-10-13 11:00:00"),
     ]),
    (5, 9, 2, 1, 4, "Participated in the community cleanup event.",
     D("2.00"), None, "PENDING_L1", 1, 1,
     "2026-11-20 09:00:00", None, []),
    (6, 11, 2, 1, 4, "Volunteered at the university library book drive.",
     D("2.00"), None, "PENDING_L1", 1, 1,
     "2026-11-21 10:00:00", None, []),
    (7, 13, 2, 4, 5, "First prize in the national mathematical modeling contest.",
     D("20.00"), None, "PENDING_L1", 1, 1,
     "2026-11-22 11:00:00", None, []),
    (8, 10, 2, 2, 4, "Donated blood at the campus blood drive.",
     D("3.00"), D("3.00"), "PENDING_L2", 2, 2,
     "2026-11-10 09:00:00", "2026-11-15 10:00:00", [
         (1, "APPROVE", D("3.00"), "Blood donation certificate verified.", 4, "2026-11-15 10:00:00"),
     ]),
    (9, 12, 2, 6, 6, "Served as president of the photography club.",
     D("2.00"), D("2.00"), "PENDING_L2", 2, 2,
     "2026-11-11 10:00:00", "2026-11-16 10:00:00", [
         (1, "APPROVE", D("2.00"), "Club advisor letter confirmed.", 5, "2026-11-16 10:00:00"),
     ]),
    (10, 8, 2, 1, 4, "Participated in the community cleanup event.",
     D("2.00"), None, "RETURNED_L1", 1, 2,
     "2026-11-02 09:00:00", "2026-11-06 15:00:00", [
         (1, "RETURN", None,
          "Please attach a certificate that shows the activity date and your service hours.",
          4, "2026-11-06 15:00:00"),
     ]),
    (11, 14, 2, 1, 4, "Helped organize the campus charity sale.",
     D("2.00"), None, "PENDING_L1", 1, 1,
     "2026-11-23 09:00:00", None, []),
    (12, 12, 2, 5, 6, "Served as the class monitor for the academic year.",
     D("3.00"), D("3.00"), "APPROVED", 3, 3,
     "2026-10-20 09:00:00", "2026-10-28 10:00:00", [
         (1, "APPROVE", D("3.00"), "Class monitor appointment confirmed.", 5, "2026-10-25 10:00:00"),
         (2, "APPROVE", D("3.00"), "Approved as recommended.", 2, "2026-10-28 10:00:00"),
     ]),
]

# deductions: id, student, term, category, rule, points, reason, recorded_by, created_at
deductions = [
    (1, 10, 1, 7, 8, D("1.00"), "Late to morning exercise twice.", 2, "2026-06-10 09:00:00"),
    (2, 10, 2, 7, 8, D("1.00"), "Late to morning exercise twice.", 2, "2026-11-05 09:00:00"),
    (3, 12, 2, 7, 7, D("5.00"), "Disciplinary warning for dormitory violation.", 2, "2026-11-08 09:00:00"),
    (4, 14, 2, 7, 7, D("5.00"), "Disciplinary warning for lab safety violation.", 3, "2026-11-09 09:00:00"),
]

# ---------------------------------------------------------------------------
# Calculation of the published term (term 1)
# ---------------------------------------------------------------------------
category_by_id = {c[0]: dict(id=c[0], name=c[1], code=c[2], type=c[3], weight=c[4],
                              max_score=c[5], sort=c[6]) for c in categories}


def breakdown_for(term_id: int, student_id: int):
    base_items = []
    bonus_items = []
    deduction_items = []
    for cat in sorted(category_by_id.values(), key=lambda c: c["sort"]):
        cid = cat["id"]
        if cat["type"] == "BASE":
            raw = D(base_scores.get(term_id, {}).get(student_id, {}).get(cid, "0"))
            capped = min(raw, cat["max_score"])
            contribution = q2(capped * cat["weight"])
            base_items.append({
                "categoryId": cid,
                "categoryName": cat["name"],
                "type": "BASE",
                "raw": num(q2(raw)),
                "base": num(q2(raw)),
                "bonus": 0.0,
                "deduction": 0.0,
                "cap": num(cat["max_score"]),
                "capped": num(q2(capped)),
                "weight": num(cat["weight"]),
                "contribution": num(contribution),
            })
        elif cat["type"] == "BONUS":
            raw = sum(
                (app[7] for app in applications
                 if app[1] == student_id and app[2] == term_id and app[4] == cid
                 and app[8] == "APPROVED" and app[7] is not None),
                D("0"),
            )
            capped = min(raw, cat["max_score"])
            contribution = q2(capped * cat["weight"])
            bonus_items.append({
                "categoryId": cid,
                "categoryName": cat["name"],
                "type": "BONUS",
                "raw": num(q2(raw)),
                "base": 0.0,
                "bonus": num(q2(raw)),
                "deduction": 0.0,
                "cap": num(cat["max_score"]),
                "capped": num(q2(capped)),
                "weight": num(cat["weight"]),
                "contribution": num(contribution),
            })
        else:
            raw = sum(
                (d[5] for d in deductions
                 if d[1] == student_id and d[2] == term_id and d[3] == cid),
                D("0"),
            )
            deduction_items.append({
                "categoryId": cid,
                "categoryName": cat["name"],
                "type": "DEDUCTION",
                "raw": num(q2(raw)),
                "base": 0.0,
                "bonus": 0.0,
                "deduction": num(q2(raw)),
                "cap": None,
                "capped": None,
                "weight": None,
                "contribution": num(-q2(raw)),
            })
    base_total = sum((D(item["contribution"]) for item in base_items), D("0"))
    bonus_total = sum((D(item["contribution"]) for item in bonus_items), D("0"))
    deduction_total = sum((D(item["deduction"]) for item in deduction_items), D("0"))
    final_score = base_total + bonus_total - deduction_total
    if final_score < 0:
        final_score = D("0")
    return base_items, bonus_items, deduction_items, q2(base_total), q2(bonus_total), q2(deduction_total), q2(final_score)


def compute_term_results(term_id: int):
    rows = []
    for profile in profiles:
        student_id = profile[0]
        base_items, bonus_items, deduction_items, base_total, bonus_total, deduction_total, final_score = breakdown_for(
            term_id, student_id)
        rows.append({
            "student_id": student_id,
            "student_no": profile[1],
            "student_name": next(u[2] for u in users if u[0] == student_id),
            "class_id": profile[3],
            "major_id": profile[2],
            "base_items": base_items,
            "bonus_items": bonus_items,
            "deduction_items": deduction_items,
            "base_total": base_total,
            "bonus_total": bonus_total,
            "deduction_total": deduction_total,
            "final_score": final_score,
        })
    # window-function ranks: final_score DESC, base_total DESC, student_id ASC
    def assign_rank(group_key, rank_key):
        groups = {}
        for row in rows:
            groups.setdefault(row[group_key], []).append(row)
        for group in groups.values():
            group.sort(key=lambda r: (-r["final_score"], -r["base_total"], r["student_id"]))
            previous = None
            previous_rank = 0
            for index, row in enumerate(group, start=1):
                key = (row["final_score"], row["base_total"])
                if previous is not None and key == previous:
                    row[rank_key] = previous_rank
                else:
                    row[rank_key] = index
                    previous = key
                    previous_rank = index
    assign_rank("class_id", "class_rank")
    assign_rank("major_id", "major_rank")
    return rows


term1_results = compute_term_results(1)

# ---------------------------------------------------------------------------
# SQL output
# ---------------------------------------------------------------------------
out = []
out.append("-- =====================================================================")
out.append("-- 02_seed.sql : demo data for the comprehensive evaluation system")
out.append("-- Generated by tools/generate_seed.py. Run AFTER 01_schema.sql.")
out.append("-- All demo accounts use password: 123456")
out.append("-- =====================================================================")
out.append("")
out.append("USE student_evaluation;")
out.append("SET NAMES utf8mb4;")
out.append("")

out.append("-- majors")
out.append(insert("major", ["id", "name", "code"], majors))

user_rows = []
for uid, username, real_name, role in users:
    user_rows.append((uid, username, PASSWORD_HASH, real_name, role, "ACTIVE",
                      "2026-08-20 09:00:00", "2026-08-20 09:00:00"))
out.append("-- accounts: admin / advisor1 / advisor2 / rep1 / rep2 / rep3 / student1..student8")
out.append(insert("sys_user", ["id", "username", "password", "real_name", "role", "status", "created_at", "updated_at"], user_rows))

out.append("-- classes (rep_user_id links the class representative)")
out.append(insert("class_info", ["id", "name", "major_id", "grade", "rep_user_id"], classes))

out.append("-- advisor -> class assignments")
out.append(insert("advisor_class", ["advisor_id", "class_id"], advisor_classes))

out.append("-- student profiles")
out.append(insert("student_profile", ["id", "user_id", "student_no", "major_id", "class_id", "enrollment_year"], [
    (i, row[0], row[1], row[2], row[3], row[4]) for i, row in enumerate(profiles, start=1)
]))

out.append("-- evaluation terms (term 1 is the published demo history, term 2 is open for the demo)")
out.append(insert("evaluation_term", ["id", "name", "start_date", "end_date", "status"], terms))

out.append("-- evaluation categories")
out.append(insert("evaluation_category", ["id", "name", "code", "type", "weight", "max_score", "sort_order"], [
    (c[0], c[1], c[2], c[3], c[4], c[5], c[6]) for c in categories
]))

out.append("-- scoring rules")
out.append(insert("scoring_rule", ["id", "category_id", "name", "points", "min_points", "max_points", "description"], rules))

# base scores
base_rows = []
base_id = 1
for term_id, students in base_scores.items():
    for student_id, cats in students.items():
        for category_id, score in cats.items():
            base_rows.append((base_id, student_id, term_id, category_id, D(score)))
            base_id += 1
out.append("-- base scores (term 1 and term 2)")
out.append(insert("base_score_record", ["id", "student_id", "term_id", "category_id", "score"], base_rows))

# applications
app_rows = []
for app in applications:
    (app_id, student_id, term_id, rule_id, category_id, reason, applied, awarded, status,
     current_tier, version, submitted_at, reviewed_at, logs) = app
    app_rows.append((app_id, student_id, term_id, rule_id, category_id, reason,
                     None, None, None, None, applied, awarded, status, current_tier, version,
                     submitted_at, reviewed_at, submitted_at, reviewed_at or submitted_at))
out.append("-- bonus applications")
out.append(insert("bonus_application", [
    "id", "student_id", "term_id", "rule_id", "category_id", "reason",
    "attachment_url", "attachment_name", "attachment_size", "attachment_type",
    "applied_points", "awarded_points", "status", "current_tier", "version",
    "submitted_at", "reviewed_at", "created_at", "updated_at",
], app_rows))

# review logs
log_rows = []
log_id = 1
for app in applications:
    app_id = app[0]
    for (tier, action, points_after, comment, reviewer_id, created_at) in app[13]:
        log_rows.append((log_id, app_id, tier, action, points_after, comment, reviewer_id, created_at))
        log_id += 1
out.append("-- review history (tier 1 and tier 2 decisions, including returns)")
out.append(insert("application_review_log", [
    "id", "application_id", "tier", "action", "points_after", "comment", "reviewer_id", "created_at"
], log_rows))

# deductions
ded_rows = []
for d in deductions:
    (ded_id, student_id, term_id, category_id, rule_id, points, reason, recorded_by, created_at) = d
    ded_rows.append((ded_id, student_id, term_id, category_id, rule_id, points, reason,
                     None, None, recorded_by, created_at, created_at))
out.append("-- deduction records")
out.append(insert("deduction_record", [
    "id", "student_id", "term_id", "category_id", "rule_id", "points", "reason",
    "evidence_url", "evidence_name", "recorded_by", "created_at", "updated_at"
], ded_rows))

# term 1 results
result_rows = []
for row in term1_results:
    result_rows.append((
        row["student_id"], row["student_id"], 1, row["student_no"], row["student_name"],
        row["class_id"], row["major_id"], row["base_total"], row["bonus_total"],
        row["deduction_total"], row["final_score"],
        json.dumps(row["base_items"], separators=(",", ":")),
        json.dumps(row["bonus_items"], separators=(",", ":")),
        json.dumps(row["deduction_items"], separators=(",", ":")),
        row["class_rank"], row["major_rank"],
        "2026-07-01 10:00:00", "2026-07-04 09:00:00",
    ))
out.append("-- calculated results for the published term: numbers are produced by the same formula as the backend")
out.append(insert("student_term_result", [
    "id", "student_id", "term_id", "student_no", "student_name", "class_id", "major_id",
    "base_total", "bonus_total", "deduction_total", "final_score",
    "base_json", "bonus_json", "deduction_json", "class_rank", "major_rank",
    "calculated_at", "updated_at",
], result_rows))

# A couple of audit rows so the audit screen has history immediately.
audit_rows = [
    (1, 1, "result", "CALCULATE", 1, None,
     json.dumps({"studentCount": 8, "newStatus": "CALCULATED"}, separators=(",", ":")),
     "2026-07-01 10:00:00"),
    (2, 1, "term", "STATUS_CHANGE", 1,
     json.dumps({"status": "CALCULATED"}, separators=(",", ":")),
     json.dumps({"status": "PUBLISHED"}, separators=(",", ":")),
     "2026-07-05 09:00:00"),
]
out.append("-- audit history for the published demo term")
out.append(insert("audit_log", [
    "id", "user_id", "module", "action", "target_id", "before_json", "after_json", "created_at"
], audit_rows))

out.append("")
out.append("-- End of demo seed. Demo accounts: admin, advisor1, advisor2, rep1, rep2, rep3,")
out.append("-- student1..student8. Every account uses password 123456.")
out.append("")

(ROOT / "sql" / "02_seed.sql").write_text("\n".join(out) + "\n", encoding="utf-8")
print("Wrote sql/02_seed.sql")
print("Term 1 calculated results:")
for row in term1_results:
    print(f"  student {row['student_no']} {row['student_name']}: base={row['base_total']} bonus={row['bonus_total']} "
          f"deduction={row['deduction_total']} final={row['final_score']} "
          f"classRank={row['class_rank']} majorRank={row['major_rank']}")
