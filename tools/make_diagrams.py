#!/usr/bin/env python3
"""Generate the diagrams used by the report, slides and design notes.

Run: python tools/make_diagrams.py
Requires matplotlib (bundled with the workspace Python distribution).
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "diagrams"
OUT.mkdir(parents=True, exist_ok=True)

NAVY = "#16233f"
BLUE = "#2f6fed"
LIGHT_BLUE = "#eef4ff"
GREEN = "#1f9d68"
LIGHT_GREEN = "#e9f8f0"
AMBER = "#c97a00"
LIGHT_AMBER = "#fff5df"
RED = "#c64343"
LIGHT_RED = "#fdecec"
GREY = "#6b7794"
LIGHT_GREY = "#f4f6fb"
PURPLE = "#6b4fbb"
LIGHT_PURPLE = "#f1edfb"


def new_canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor("white")
    return fig, ax


def box(ax, x, y, w, h, title, lines=(), fc="#ffffff", ec=BLUE, title_color=NAVY,
        title_size=11, text_size=8.3, rounded=0.8):
    patch = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.02,rounding_size={rounded}",
                           linewidth=1.4, edgecolor=ec, facecolor=fc, zorder=2)
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h - 0.35, title, ha="center", va="top", fontsize=title_size,
            fontweight="bold", color=title_color, zorder=3)
    if lines:
        ax.text(x + 0.45, y + h - 2.2, "\n".join(lines), ha="left", va="top",
                fontsize=text_size, color="#33415c", linespacing=1.35, zorder=3)


def arrow(ax, p1, p2, label="", color=NAVY, rad=0.0, lw=1.3, style="-|>", text_offset=(0, 0),
          fontsize=8.0, connectionstyle=None):
    cs = connectionstyle or f"arc3,rad={rad}"
    a = FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=11, linewidth=lw,
                        color=color, connectionstyle=cs, zorder=4, shrinkA=2, shrinkB=2)
    ax.add_patch(a)
    if label:
        mx, my = (p1[0] + p2[0]) / 2 + text_offset[0], (p1[1] + p2[1]) / 2 + text_offset[1]
        ax.text(mx, my, label, fontsize=fontsize, color=color, ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor="none", alpha=0.92),
                zorder=5)


def save(fig, name):
    path = OUT / name
    fig.savefig(path, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", path)


# ---------------------------------------------------------------------------
# Architecture
# ---------------------------------------------------------------------------
fig, ax = new_canvas(16, 9.5)

box(ax, 2, 54, 28, 38, "Vue 3 client", [
    "Hash router + role-guarded routes",
    "Pinia auth store (JWT)",
    "axios wrapper + token handling",
    "Element Plus pages per role",
    "ECharts dashboard",
    "Ranking / result breakdown",
    "Review queue + decision dialogs",
    "Base-score grid + Excel import",
], fc=LIGHT_BLUE, ec=BLUE)

box(ax, 36, 54, 30, 38, "Spring Boot 3.2 backend", [
    "AuthInterceptor + @RequireRole",
    "REST controllers (R<T> envelope)",
    "DataScopeService: class isolation",
    "ReviewService: two tiers + version",
    "BaseScore / Deduction services",
    "ResultService: compute + RANK()",
    "ExportService: XSSF workbook",
    "AuditService: before/after JSON",
], fc="#f3f7ff", ec=BLUE)

box(ax, 72, 64, 26, 28, "MySQL 8 database", [
    "14 core tables",
    "term_status_transition (migration)",
    "DECIMAL points",
    "UNIQUE student+term+rule",
    "Window-function ranks",
    "Audit and review trails",
], fc=LIGHT_GREEN, ec=GREEN)

box(ax, 72, 42, 26, 16, "Local file store", [
    "./uploads/{uuid}.{ext}",
    "Images and PDF, max 10 MB",
    "Served at /uploads/**",
], fc=LIGHT_GREEN, ec=GREEN)

box(ax, 2, 12, 62, 28, "Cross-cutting rules", [
    "JWT role is re-read from sys_user on every request: disabling an account or changing a role takes effect immediately.",
    "Every query for students, applications, results or exports passes through DataScopeService.",
    "Every state change writes audit_log; optimistic locking uses version.",
    "Excel import rejects a wrong header; row errors are returned in the response, never a 500.",
    "Weights, caps, points and allowed term transitions are read from the database. No business number is hard-coded.",
], fc=LIGHT_GREY, ec="#cbd5e6")

box(ax, 72, 12, 26, 24, "JWT request path", [
    "Bearer token",
    " -> AuthInterceptor",
    " -> token claims",
    " -> live sys_user check",
    " -> UserContext",
    " -> @RequireRole",
    " -> DataScopeService",
    " -> service + mapper",
], fc=LIGHT_AMBER, ec=AMBER, text_size=8.0)

arrow(ax, (30, 73), (36, 73), "JSON/JWT", color=BLUE, text_offset=(0, 1.5), fontsize=7.4)
arrow(ax, (66, 73), (72, 73), "JDBC", color=GREEN, text_offset=(0, 1.5), fontsize=7.4)
arrow(ax, (66, 50), (72, 50), "", color=GREEN, style="<|-|>")

ax.text(50, 1.5, "Student Comprehensive Evaluation & Conduct Credit Management System — architecture",
        ha="center", va="bottom", fontsize=10, color=GREY)
save(fig, "architecture.png")


# ---------------------------------------------------------------------------
# Application state machine
# ---------------------------------------------------------------------------
fig, ax = new_canvas(15, 9)

box(ax, 8, 75, 22, 14, "PENDING_L1", ["class representative queue", "version = 1 at submission"],
    fc=LIGHT_AMBER, ec=AMBER, title_size=10.5, text_size=7.8)
box(ax, 42, 75, 22, 14, "PENDING_L2", ["advisor queue", "tier-1 recommendation stored"],
    fc=LIGHT_AMBER, ec=AMBER, title_size=10.5, text_size=7.8)
box(ax, 78, 75, 18, 14, "APPROVED", ["awarded_points frozen", "included in bonus_total"],
    fc=LIGHT_GREEN, ec=GREEN, title_size=10.5, text_size=7.8)
box(ax, 20, 45, 20, 14, "RETURNED_L1", ["student edits and resubmits"],
    fc=LIGHT_BLUE, ec=BLUE, title_size=10.5, text_size=7.8)
box(ax, 50, 45, 20, 14, "RETURNED_L2", ["student edits and resubmits"],
    fc=LIGHT_BLUE, ec=BLUE, title_size=10.5, text_size=7.8)
box(ax, 4, 15, 20, 14, "REJECTED_L1", ["final; comment required"],
    fc=LIGHT_RED, ec=RED, title_size=10.5, text_size=7.8)
box(ax, 38, 15, 20, 14, "REJECTED_L2", ["final; comment required"],
    fc=LIGHT_RED, ec=RED, title_size=10.5, text_size=7.8)

arrow(ax, (30, 82), (42, 82), "tier-1 approve\nrecommend points", color=GREEN, rad=0.0, text_offset=(0, 2.1), fontsize=7.6)
arrow(ax, (64, 82), (78, 82), "tier-2 approve\nfreeze points", color=GREEN, rad=0.0, text_offset=(0, 2.1), fontsize=7.6)
arrow(ax, (22, 75), (26, 59), "", color=BLUE, rad=0.0)
ax.text(13.5, 67, "tier-1 return", fontsize=7.6, color=BLUE, ha="center",
        bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="none", alpha=0.92))
arrow(ax, (35, 59), (30, 75), "", color=BLUE, rad=0.0)
ax.text(42, 67, "resubmit\nversion++", fontsize=7.6, color=BLUE, ha="center",
        bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="none", alpha=0.92))
arrow(ax, (10, 75), (10, 29), "", color=RED, rad=0.0)
ax.text(12.5, 52, "tier-1 reject\ncomment required", fontsize=7.6, color=RED, ha="center",
        bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="none", alpha=0.92))
arrow(ax, (56, 75), (58, 59), "", color=BLUE, rad=0.0)
ax.text(68, 67, "tier-2 return", fontsize=7.6, color=BLUE, ha="center",
        bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="none", alpha=0.92))
arrow(ax, (64, 59), (62, 75), "", color=BLUE, rad=0.0)
ax.text(50, 67, "resubmit\nversion++", fontsize=7.6, color=BLUE, ha="center",
        bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="none", alpha=0.92))
arrow(ax, (45, 75), (45, 29), "", color=RED, rad=0.0)
ax.text(44, 39, "tier-2 reject\ncomment required", fontsize=7.4, color=RED, ha="center",
        bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="none", alpha=0.92))

ax.text(50, 3, "Every decision: one application_review_log row + one audit_log row. "
               "Update is guarded by version and status: WHERE id=? AND version=? AND status=?; 0 rows => 409.",
        ha="center", va="bottom", fontsize=8.8, color=GREY)
save(fig, "application_state.png")


# ---------------------------------------------------------------------------
# Term state machine
# ---------------------------------------------------------------------------
fig, ax = new_canvas(16, 8.4)

boxes = [
    (4, "OPEN", "students submit"),
    (23, "REVIEW_L1", "tier-1 review"),
    (42, "REVIEW_L2", "tier-2 review"),
    (61, "CALCULATED", "results stored"),
    (80, "PUBLISHED", "frozen / visible"),
]
for x, title, sub in boxes:
    box(ax, x, 55, 15, 16, title, [sub], fc=LIGHT_BLUE, ec=BLUE, title_size=10.2, text_size=7.8)
box(ax, 80, 20, 15, 14, "ARCHIVED", ["terminal"], fc=LIGHT_GREY, ec=GREY, title_size=10.2, text_size=7.8)

for (x1, x2, label) in [
    (19, 23, "close"),
    (38, 42, "hand over"),
    (57, 61, "calculate"),
    (76, 80, "publish"),
]:
    arrow(ax, (x1, 63), (x2, 63), "", color=NAVY)
    ax.text((x1 + x2) / 2, 75, label, ha="center", va="bottom", fontsize=7.8, color=NAVY)

arrow(ax, (87.5, 55), (87.5, 34), "archive", color=GREY, text_offset=(6.5, 0), fontsize=7.8)
arrow(ax, (68.5, 55), (80, 34), "archive", color=GREY, text_offset=(-1.5, 0), fontsize=7.8)

ax.text(50, 89, "Move-back transitions are database-driven and audited: REVIEW_L1 → OPEN, REVIEW_L2 → REVIEW_L1, "
                "CALCULATED → REVIEW_L2 / REVIEW_L1, PUBLISHED → REVIEW_L2 / REVIEW_L1.",
        ha="center", va="center", fontsize=8.6, color=AMBER)
ax.text(50, 82, "PUBLISHED and ARCHIVED reject submission, review, base/deduction edits and recalculation; "
                "the rejected attempt is written to audit_log with the _BLOCKED suffix.",
        ha="center", va="center", fontsize=8.6, color=GREY)
ax.text(50, 7, "Allowed transitions come from term_status_transition (migration 03). "
               "The manual status endpoint excludes CALCULATED; only POST /api/results/calculate can set it.",
        ha="center", va="bottom", fontsize=8.6, color=GREY)
save(fig, "term_state.png")


# ---------------------------------------------------------------------------
# Two-tier review sequence
# ---------------------------------------------------------------------------
fig, ax = new_canvas(16, 10.4)
lanes = [
    ("Student", 10, LIGHT_GREEN, GREEN),
    ("Class Representative", 32, LIGHT_BLUE, BLUE),
    ("Advisor", 58, LIGHT_PURPLE, PURPLE),
    ("API + database", 84, LIGHT_AMBER, AMBER),
]
for title, x, fc, ec in lanes:
    box(ax, x - 7, 84, 14, 10, title, [], fc=fc, ec=ec, title_size=10.2)
    ax.plot([x, x], [12, 84], color="#cbd5e6", linewidth=1.0, linestyle=(0, (4, 4)), zorder=1)

messages = [
    (10, 84, 77, "submit application + evidence (PENDING_L1, version = 1)"),
    (84, 32, 70, "tier-1 queue (scoped to the representative's own class)"),
    (32, 84, 63, "approve (points) / reject / return; comment required for reject/return"),
    (84, 32, 56, "version check; review_log + audit_log; PENDING_L2 or RETURNED_L1"),
    (84, 58, 49, "tier-2 queue (scoped to advised classes) + tier-1 decision"),
    (58, 84, 42, "confirm / adjust points; approve / reject / return (comment required)"),
    (84, 58, 35, "freeze awarded_points; review_log + audit_log; APPROVED or RETURNED_L2"),
]
for x1, x2, y, label in messages:
    arrow(ax, (x1, y), (x2, y), "", color=BLUE)
    ax.text((x1 + x2) / 2, y + 1.0, label, ha="center", va="bottom", fontsize=7.6, color=NAVY)

ax.text(50, 22, "Only APPROVED points enter the bonus calculation. A tier-2 advisor can confirm or overturn "
                "the tier-1 recommendation, but must supply a comment for reject/return.",
        ha="center", va="center", fontsize=8.6, color=GREY)
ax.text(50, 5, "Optimistic locking: every decision updates WHERE id = ? AND version = ? AND status = ?; "
               "a concurrent second approval receives 409 and the database keeps one review row.",
        ha="center", va="bottom", fontsize=8.6, color=GREY)
save(fig, "review_sequence.png")


# ---------------------------------------------------------------------------
# Entity relationship overview
# ---------------------------------------------------------------------------
fig, ax = new_canvas(20, 13.5)

org = (LIGHT_BLUE, BLUE)
setup = (LIGHT_AMBER, AMBER)
trade = (LIGHT_GREEN, GREEN)
aux = (LIGHT_GREY, GREY)
res = (LIGHT_PURPLE, PURPLE)

entities = [
    # top row
    ("major", 2, 81, 16, 14, ["PK id", "name", "code"], org),
    ("class_info", 22, 81, 20, 14, ["PK id", "FK major_id", "name, grade", "FK rep_user_id"], org),
    ("sys_user", 46, 81, 22, 14, ["PK id", "username", "real_name", "role, status"], org),
    ("advisor_class", 72, 81, 24, 14, ["PK id", "FK advisor_id", "FK class_id"], org),
    # second row
    ("student_profile", 2, 62, 22, 13, ["PK id", "FK user_id", "student_no", "FK class_id, FK major_id"], org),
    ("evaluation_term", 26, 62, 18, 13, ["PK id", "name", "status"], setup),
    ("evaluation_category", 46, 62, 22, 13, ["PK id", "name, code", "type, weight", "max_score"], setup),
    ("scoring_rule", 72, 62, 24, 13, ["PK id", "FK category_id", "name, points", "min_points, max_points"], setup),
    # third row
    ("bonus_application", 2, 38, 26, 17, ["PK id", "FK student_id", "FK term_id, FK rule_id", "FK category_id", "status, current_tier", "version, points"], trade),
    ("application_review_log", 31, 38, 22, 17, ["PK id", "FK application_id", "tier, action", "points_after", "FK reviewer_id"], trade),
    ("base_score_record", 56, 38, 20, 17, ["PK id", "FK student_id", "FK term_id", "FK category_id", "score"], res),
    ("deduction_record", 78, 38, 20, 17, ["PK id", "FK student_id", "FK term_id, rule_id", "FK category_id", "points, reason", "FK recorded_by"], trade),
    # fourth row
    ("student_term_result", 2, 13, 26, 18, ["PK id", "FK student_id, FK term_id", "class_id, major_id", "base / bonus / deduction", "final_score", "class_rank, major_rank", "base_json, bonus_json", "deduction_json"], res),
    ("audit_log", 31, 13, 22, 18, ["PK id", "FK user_id", "module, action", "target_id", "before_json", "after_json"], aux),
    ("term_status_transition", 56, 13, 22, 18, ["PK id", "from_status", "to_status", "UNIQUE (from_status, to_status)"], aux),
]
for name, x, y, w, h, lines, (fc, ec) in entities:
    box(ax, x, y, w, h, name, lines, fc=fc, ec=ec, title_size=9.5, text_size=6.6)

# Representative 1:N relationships. FK columns in the boxes complete the list.
def rel(p1, p2, label, color=GREY):
    arrow(ax, p1, p2, label, color=color, lw=1.0, fontsize=7.0, style="-|>")

rel((18, 89), (22, 89), "1:N")
rel((68, 89), (72, 89), "1:N")
rel((10, 81), (10, 75), "1:N")
rel((28, 81), (18, 75), "1:N")
rel((68, 68.5), (72, 68.5), "1:N")
rel((34, 62), (14, 55), "1:N")
rel((40, 62), (62, 55), "1:N")
rel((28, 47), (31, 47), "1:N")
rel((24, 62), (24, 55), "1:N")

ax.text(50, 98, "Entity-relationship overview: 14 core tables + term_status_transition",
        ha="center", va="top", fontsize=11, fontweight="bold", color=NAVY)
ax.text(50, 4.5, "Legend: blue = organization, amber = evaluation setup, green = applications and deductions, "
                 "purple = calculated results, grey = audit/configuration. Arrows show representative 1:N links; "
                 "foreign keys are listed inside each entity box.",
        ha="center", va="bottom", fontsize=8.4, color=GREY)
save(fig, "er_diagram.png")
