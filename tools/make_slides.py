#!/usr/bin/env python3
"""Generate docs/Presentation.pptx for the live defense."""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
DIAGRAMS = DOCS / "diagrams"
SHOTS = DOCS / "screenshots"
OUT = DOCS / "Presentation.pptx"

NAVY = RGBColor(0x16, 0x23, 0x3F)
NAVY_2 = RGBColor(0x1E, 0x33, 0x57)
BLUE = RGBColor(0x2F, 0x6F, 0xED)
LIGHT_BLUE = RGBColor(0xEE, 0xF4, 0xFF)
GREEN = RGBColor(0x1F, 0x9D, 0x68)
LIGHT_GREEN = RGBColor(0xE9, 0xF8, 0xF0)
AMBER = RGBColor(0xC9, 0x7A, 0x00)
LIGHT_AMBER = RGBColor(0xFF, 0xF5, 0xDF)
RED = RGBColor(0xC6, 0x43, 0x43)
LIGHT_RED = RGBColor(0xFD, 0xEC, 0xEC)
PURPLE = RGBColor(0x6B, 0x4F, 0xBB)
LIGHT_PURPLE = RGBColor(0xF1, 0xED, 0xFB)
GREY = RGBColor(0x6B, 0x77, 0x94)
LIGHT_GREY = RGBColor(0xF4, 0xF6, 0xFB)
DARK = RGBColor(0x1F, 0x2A, 0x44)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BG = RGBColor(0xF7, 0xF9, 0xFD)
LINE = RGBColor(0xDD, 0xE4, 0xF0)
FONT = "Calibri"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_text(slide, text, left, top, width, height, size=16, color=DARK, bold=False,
             font=FONT, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, margin=0.05):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin)
    tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return box


def add_paragraphs(slide, items, left, top, width, height, size=14, color=DARK, bullet=True,
                   space_after=6, line_spacing=1.0, font=FONT):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for index, item in enumerate(items):
        p = tf.paragraphs[0] if index == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        run = p.add_run()
        run.text = ("•  " if bullet else "") + item
        run.font.name = font
        run.font.size = Pt(size)
        run.font.color.rgb = color
    return box


def add_shape(slide, shape_type, left, top, width, height, fill, line=None, radius=None, line_width=1.0):
    shape = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.shadow.inherit = False
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_width)
    if radius is not None:
        try:
            shape.adjustments[0] = radius
        except Exception:
            pass
    shape.text_frame.text = ""
    return shape


def add_card(slide, left, top, width, height, title, body, accent=BLUE, fill=WHITE,
             title_size=15, body_size=11.5, body_bullets=True, title_color=DARK):
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height, fill, LINE, radius=0.08)
    add_shape(slide, MSO_SHAPE.RECTANGLE, left + 0.16, top + 0.18, 0.07, height - 0.36, accent)
    add_text(slide, title, left + 0.32, top + 0.12, width - 0.45, 0.4, size=title_size,
             color=title_color, bold=True)
    if body:
        if isinstance(body, str):
            add_text(slide, body, left + 0.30, top + 0.58, width - 0.45, height - 0.68,
                     size=body_size, color=DARK)
        else:
            add_paragraphs(slide, body, left + 0.30, top + 0.58, width - 0.45, height - 0.65,
                           size=body_size, bullet=body_bullets, space_after=3)


def add_image_fit(slide, path, left, top, width, height, border=True):
    image = Image.open(path)
    ratio = image.width / image.height
    box_ratio = width / height
    if ratio > box_ratio:
        draw_width = width
        draw_height = width / ratio
    else:
        draw_height = height
        draw_width = height * ratio
    x = left + (width - draw_width) / 2
    y = top + (height - draw_height) / 2
    if border:
        add_shape(slide, MSO_SHAPE.RECTANGLE, x - 0.04, y - 0.04, draw_width + 0.08, draw_height + 0.08,
                  WHITE, LINE)
    slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(draw_width), Inches(draw_height))
    return x, y, draw_width, draw_height


def add_footer(slide, number):
    add_shape(slide, MSO_SHAPE.RECTANGLE, 0.55, 7.08, 12.23, 0.012, LINE)
    add_text(slide, "Student Comprehensive Evaluation  ·  Project Defense", 0.55, 7.12, 8.5, 0.3,
             size=9, color=GREY)
    add_text(slide, str(number), 12.2, 7.12, 0.55, 0.3, size=9, color=GREY, align=PP_ALIGN.RIGHT)


def content_slide(title, kicker, number):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, BG)
    add_shape(slide, MSO_SHAPE.RECTANGLE, 0.38, 0.48, 0.07, 0.78, BLUE)
    add_text(slide, kicker.upper(), 0.62, 0.30, 12.0, 0.28, size=9.5, color=BLUE, bold=True)
    add_text(slide, title, 0.62, 0.52, 12.2, 0.72, size=27, color=NAVY, bold=True)
    add_footer(slide, number)
    return slide


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


# ---------------------------------------------------------------------------
# 1. Title
# ---------------------------------------------------------------------------
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(slide, NAVY)
# decorative shapes
add_shape(slide, MSO_SHAPE.OVAL, 9.6, -2.2, 5.8, 5.8, NAVY_2)
add_shape(slide, MSO_SHAPE.OVAL, 11.0, 4.7, 4.2, 4.2, RGBColor(0x21, 0x3B, 0x68))
add_shape(slide, MSO_SHAPE.OVAL, -1.4, 5.7, 3.6, 3.6, RGBColor(0x1C, 0x31, 0x57))
add_shape(slide, MSO_SHAPE.RECTANGLE, 0.82, 1.28, 0.08, 4.05, RGBColor(0x7F, 0xAA, 0xFF))
add_text(slide, "SOFTWARE PROJECT TRAINING  ·  FINAL DEFENSE", 1.08, 0.78, 10.5, 0.35,
         size=11.5, color=RGBColor(0x9C, 0xC0, 0xFF), bold=True)
add_text(slide, "Student Comprehensive Evaluation\n& Conduct Credit Management System", 1.05, 1.42, 11.2, 2.1,
         size=39, color=WHITE, bold=True)
add_text(slide, "Two-tier review  ·  configurable scoring  ·  deterministic ranking  ·  Excel export",
         1.08, 3.95, 10.8, 0.5, size=17, color=RGBColor(0xC3, 0xD2, 0xEE))
add_text(slide, "Anima   ·   18 December 2026", 1.08, 5.15, 6.0, 0.4, size=14, color=RGBColor(0xD7, 0xE5, 0xFF))
# badge
badge = add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 11.3, 5.55, 1.25, 0.92,
                  RGBColor(0x2B, 0x4C, 0x88), RGBColor(0x7F, 0xAA, 0xFF), radius=0.12)
add_text(slide, "CE", 11.3, 5.72, 1.25, 0.5, size=24, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
notes(slide, "Good morning. This is the Student Comprehensive Evaluation and Conduct Credit Management "
             "System. I will show the full two-tier review workflow, the scoring and ranking engine, "
             "the Excel exports, and the evidence from the automated checks.")

# ---------------------------------------------------------------------------
# 2. At a glance
# ---------------------------------------------------------------------------
slide = content_slide("At a glance: from spreadsheets to an auditable workflow", "Problem / approach / outcome", 2)
add_card(slide, 0.62, 1.48, 3.85, 2.35, "The problem", [
    "Evidence and review decisions live in chat and spreadsheets",
    "The same award item can be submitted twice",
    "Ranks and exported sheets drift out of sync",
    "No reliable trail when a term is reopened",
], accent=RED, fill=LIGHT_RED)
add_card(slide, 4.72, 1.48, 3.85, 2.35, "The approach", [
    "Four roles with class/ownership isolation",
    "Tier-1 class rep, then tier-2 advisor",
    "Weights, caps, points and transitions in MySQL",
    "Optimistic locking + one transaction per decision",
], accent=BLUE, fill=LIGHT_BLUE)
add_card(slide, 8.82, 1.48, 3.85, 2.35, "The outcome", [
    "Class and major ranks with deterministic tie-break",
    "Itemised score breakdowns",
    "Styled ranking workbook and student report",
    "Published terms frozen and attempts audited",
], accent=GREEN, fill=LIGHT_GREEN)

roles = [
    ("STUDENT", "Own applications and result; own-class ranking", GREEN, LIGHT_GREEN),
    ("REP", "Tier-1 queue for one class; own-class ranking", BLUE, LIGHT_BLUE),
    ("ADVISOR", "Tier-2 queue, base scores, deductions, advised classes", PURPLE, LIGHT_PURPLE),
    ("ADMIN", "Organization, setup, both tiers, calculate, publish, audit", AMBER, LIGHT_AMBER),
]
for index, (role, body, accent, fill) in enumerate(roles):
    left = 0.62 + index * 3.05
    add_card(slide, left, 4.10, 2.82, 2.35, role, [body], accent=accent, fill=fill,
             title_size=15, body_size=12, body_bullets=False)
add_text(slide, "Seeded demo: 2 majors · 3 classes · 8 students · 2 advisors · 3 representatives · 2 terms",
         0.62, 6.64, 12.0, 0.3, size=10.5, color=GREY)
notes(slide, "The brief is a university comprehensive evaluation process. The system makes the review "
             "workflow explicit, keeps all scoring numbers in the database, and ensures the screen and "
             "the Excel export are built from the same stored results.")

# ---------------------------------------------------------------------------
# 3. Architecture
# ---------------------------------------------------------------------------
slide = content_slide("Architecture: one request, one scope check", "Spring Boot 3.2 · Vue 3 · MySQL 8", 3)
add_image_fit(slide, DIAGRAMS / "architecture.png", 0.52, 1.45, 9.15, 5.25)
add_card(slide, 9.92, 1.50, 2.78, 1.55, "Stateless API", [
    "Bearer JWT on every call",
    "JSON 401/403 from the interceptor",
], accent=BLUE, fill=WHITE, title_size=13.5, body_size=10.5, body_bullets=False)
add_card(slide, 9.92, 3.22, 2.78, 1.65, "One scope service", [
    "DataScopeService used by review, scores, results, exports and stats",
], accent=GREEN, fill=WHITE, title_size=13.5, body_size=10.5, body_bullets=False)
add_card(slide, 9.92, 5.04, 2.78, 1.55, "Two stores", [
    "MySQL 8 for records",
    "./uploads for image/PDF evidence",
], accent=AMBER, fill=WHITE, title_size=13.5, body_size=10.5, body_bullets=False)
notes(slide, "The key architectural choice is that DataScopeService is the single place that answers "
             "'which classes and students may this user see?'. The interceptor re-reads the role and "
             "enabled status from sys_user on every request, so changes are immediate.")

# ---------------------------------------------------------------------------
# 4. Data model
# ---------------------------------------------------------------------------
slide = content_slide("Data model: 14 core tables plus a transition matrix", "MySQL 8 · foreign keys · DECIMAL · window functions", 4)
add_image_fit(slide, DIAGRAMS / "er_diagram.png", 0.48, 1.42, 8.55, 5.35)
add_card(slide, 9.25, 1.48, 3.45, 1.55, "Integrity", [
    "Unique student+term+rule application",
    "One profile per student; one rep per class",
], accent=BLUE, fill=WHITE, title_size=14, body_size=11, body_bullets=False)
add_card(slide, 9.25, 3.18, 3.45, 1.55, "Configurable", [
    "Category weights and caps, rule points and ranges, allowed term transitions all in DB",
], accent=AMBER, fill=WHITE, title_size=14, body_size=11, body_bullets=False)
add_card(slide, 9.25, 4.88, 3.45, 1.65, "Migration", [
    "01_schema.sql defines the core tables; 03_migration adds term_status_transition only",
], accent=GREEN, fill=WHITE, title_size=14, body_size=11, body_bullets=False)
notes(slide, "The schema includes the 14 tables from the brief plus term_status_transition from the "
             "migration. Foreign keys, unique keys and DECIMAL columns are used; the seed includes "
             "published results for one term and pending applications for the current term.")

# ---------------------------------------------------------------------------
# 5. Review workflow
# ---------------------------------------------------------------------------
slide = content_slide("Two-tier review: scoped, reversible, optimistic", "Tier 1 → Tier 2 · review log + audit log per decision", 5)
add_image_fit(slide, DIAGRAMS / "review_sequence.png", 0.45, 1.42, 8.55, 5.35)
add_card(slide, 9.22, 1.48, 3.48, 1.45, "Tier 1", [
    "Class rep, own class only; approve, reject, return",
], accent=BLUE, fill=WHITE, title_size=14, body_size=11, body_bullets=False)
add_card(slide, 9.22, 3.04, 3.48, 1.55, "Tier 2", [
    "Advisor sees the tier-1 decision; confirm, adjust, reject or return",
], accent=PURPLE, fill=WHITE, title_size=14, body_size=11, body_bullets=False)
add_card(slide, 9.22, 4.70, 3.48, 1.90, "Guardrails", [
    "Mandatory comment for reject/return; points within rule range; version+status in WHERE; stale -> 409",
], accent=GREEN, fill=WHITE, title_size=14, body_size=10.5, body_bullets=False)
notes(slide, "Every decision writes one application_review_log row and one audit_log row. The update "
             "includes id, version and the expected status. Two concurrent approvals yield one success "
             "and one 409, with exactly one review row. An advisor can return an application that tier 1 "
             "already approved.")

# ---------------------------------------------------------------------------
# 6. Scoring and ranking
# ---------------------------------------------------------------------------
slide = content_slide("Scoring: capped, weighted, deterministic", "Numbers come from the database; the breakdown is stored with the result", 6)
add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 0.55, 1.45, 6.25, 2.35, LIGHT_BLUE, LINE, radius=0.07)
add_paragraphs(slide, [
    "category_capped = min(sum, category.max_score)",
    "base_total      = Σ capped × weight   (BASE)",
    "bonus_total     = Σ capped × weight   (BONUS)",
    "deduction_total = Σ deductions",
    "final_score     = max(0, base + bonus − deduction)",
], 0.78, 1.60, 5.95, 2.05, size=13.5, color=NAVY, bullet=False, space_after=4, line_spacing=1.1, font="Consolas")
add_text(slide, "Rounded to 2 decimals with HALF_UP; totals are the sum of the stored contributions.",
         0.72, 3.98, 5.95, 0.5, size=12, color=DARK)
add_text(slide, "Ranking SQL", 0.72, 4.65, 2.0, 0.35, size=13.5, color=NAVY, bold=True)
add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 0.55, 5.0, 6.25, 1.15, WHITE, LINE, radius=0.07)
add_paragraphs(slide, [
    "RANK() OVER (PARTITION BY class_id ORDER BY final_score DESC, base_total DESC, student_id ASC)",
    "same partition by major_id for major_rank",
], 0.78, 5.10, 5.9, 0.95, size=11.5, color=NAVY, bullet=False, space_after=3, font="Consolas")
add_text(slide, "Tie-break is shared by the screen and the workbook.", 0.72, 6.30, 5.9, 0.35,
         size=12, color=GREEN, bold=True)
add_image_fit(slide, SHOTS / "03_admin_ranking.png", 7.05, 1.45, 5.75, 4.65)
add_text(slide, "Stored result: class ranking screen and workbook use the same ResultService rows.",
         7.1, 6.25, 5.6, 0.5, size=11, color=GREY)
notes(slide, "The formula must be exactly the brief's formula. Contributions are rounded to two decimals "
             "so the JSON breakdown, the screen and the Excel cell can agree. The rank uses a window "
             "function with the specified tie-break.")

# ---------------------------------------------------------------------------
# 7. Dashboard
# ---------------------------------------------------------------------------
slide = content_slide("Dashboard: scoped statistics, read-only", "ECharts · ECharts bar / donut / funnel", 7)
add_image_fit(slide, SHOTS / "02_admin_dashboard.png", 0.45, 1.42, 8.15, 5.35)
add_card(slide, 8.85, 1.48, 3.85, 1.65, "What is shown", [
    "Status counts and average final score",
    "Score distribution per class, bonus by category, status funnel",
], accent=BLUE, fill=WHITE, title_size=14, body_size=11, body_bullets=False)
add_card(slide, 8.85, 3.28, 3.85, 1.65, "Who sees what", [
    "Admin: all classes; advisor/rep: visible classes only",
    "Student: own result and own-class ranking",
], accent=GREEN, fill=WHITE, title_size=14, body_size=11, body_bullets=False)
add_card(slide, 8.85, 5.08, 3.85, 1.65, "No write paths", [
    "Read-only overview endpoint; no state changes from the charts",
], accent=AMBER, fill=WHITE, title_size=14, body_size=11, body_bullets=False)
notes(slide, "The dashboard is a read-only ECharts view over the same scoped data. The seed term has "
             "been advanced to REVIEW_L2 and calculated for the screenshot; the shipped seed itself "
             "starts OPEN so the demo can walk through the transitions.")

# ---------------------------------------------------------------------------
# 8. Review UI
# ---------------------------------------------------------------------------
slide = content_slide("Review queue and the tier-2 drawer", "One queue per tier · tier-1 outcome visible in the drawer", 8)
add_image_fit(slide, SHOTS / "06_advisor_review_queue.png", 0.45, 1.38, 6.10, 4.35)
add_image_fit(slide, SHOTS / "07_advisor_review_drawer.png", 6.80, 1.38, 6.10, 4.35)
add_text(slide, "Tier-2 queue: advised classes only", 0.45, 5.82, 6.0, 0.35, size=12, color=NAVY, bold=True)
add_text(slide, "Drawer: tier-1 decision, evidence and review trail", 6.80, 5.82, 6.0, 0.35, size=12, color=NAVY, bold=True)
add_text(slide, "The advisor can confirm the tier-1 points, adjust them within the rule range, or "
                "return/reject the application with a mandatory comment.",
         0.6, 6.32, 12.0, 0.55, size=12, color=GREY)
notes(slide, "The review page is the main UI for the two-tier workflow. The tier switch is role-aware. "
             "The batch button is all-or-nothing. The drawer is where the advisor sees exactly what the "
             "class representative decided.")

# ---------------------------------------------------------------------------
# 9. Student result and base scores
# ---------------------------------------------------------------------------
slide = content_slide("Student result and base data", "Itemised breakdown · inline grid · Excel import", 9)
add_image_fit(slide, SHOTS / "08_student_result.png", 0.45, 1.38, 6.10, 4.35)
add_image_fit(slide, SHOTS / "04_admin_base_scores.png", 6.80, 1.38, 6.10, 4.35)
add_text(slide, "My Result: stored JSON breakdown per category", 0.45, 5.82, 6.0, 0.35, size=12, color=NAVY, bold=True)
add_text(slide, "Base scores: grid, template and import", 6.80, 5.82, 6.0, 0.35, size=12, color=NAVY, bold=True)
add_text(slide, "Base categories use weighted caps; deductions are summed; the report export uses the "
                "same stored result. The import rejects a wrong header and reports bad rows by Excel row number.",
         0.6, 6.30, 12.0, 0.55, size=12, color=GREY)
notes(slide, "The student sees exactly how their score was built. The base-score grid supports direct "
             "editing, a template download and an EasyExcel import. The import returns row errors for "
             "unknown student numbers or out-of-range scores, not a 500.")

# ---------------------------------------------------------------------------
# 10. Excel export/import
# ---------------------------------------------------------------------------
slide = content_slide("Excel export and import: built for reconciliation", "Ranking workbook · individual report · base-score template", 10)
# mini ranking table from the actual sample
ranking_rows = [
    ["Rank", "Student No.", "Name", "Base", "Bonus", "Deduct", "Final"],
    ["1", "20240102", "Wang Fang", "88.05", "10.00", "0.00", "98.05"],
    ["2", "20240101", "Li Wei", "89.20", "2.00", "0.00", "91.20"],
    ["3", "20240103", "Zhang Min", "89.20", "0.00", "0.00", "89.20"],
    ["4", "20240104", "Liu Yang", "76.00", "0.00", "1.00", "75.00"],
]
table_shape = slide.shapes.add_table(len(ranking_rows), 7, Inches(0.6), Inches(1.65), Inches(6.75), Inches(2.25))
table = table_shape.table
widths = [0.65, 1.15, 1.25, 0.95, 0.95, 0.85, 0.95]
for idx, width in enumerate(widths):
    table.columns[idx].width = Inches(width)
for r, row in enumerate(ranking_rows):
    for c, value in enumerate(row):
        cell = table.cell(r, c)
        cell.text = value
        cell.margin_left = Inches(0.04)
        cell.margin_right = Inches(0.04)
        cell.margin_top = Inches(0.03)
        cell.margin_bottom = Inches(0.03)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY if r == 0 else (LIGHT_BLUE if r % 2 == 0 else WHITE)
        for p in cell.text_frame.paragraphs:
            p.alignment = PP_ALIGN.CENTER if c in (0, 1, 3, 4, 5, 6) else PP_ALIGN.LEFT
            for run in p.runs:
                run.font.name = FONT
                run.font.size = Pt(10.5)
                run.font.bold = (r == 0)
                run.font.color.rgb = WHITE if r == 0 else DARK
add_text(slide, "Sample rows from docs/samples/ranking_Computer_Science_2401_2026-2027-1.xlsx",
         0.65, 4.0, 6.7, 0.3, size=10, color=GREY)
add_card(slide, 0.6, 4.55, 3.25, 2.1, "Export", [
    "Merged title, term and class rows",
    "Numeric score cells with 0.00 format",
    "Stable filenames; same ResultService rows as the screen",
], accent=BLUE, fill=WHITE, title_size=14, body_size=10.5, body_bullets=False)
add_card(slide, 4.05, 4.55, 3.30, 2.1, "Import", [
    "Exact template header or whole file rejected",
    "Row errors for unknown student / out-of-range score",
    "Valid rows upsert; no 500 for bad rows",
], accent=AMBER, fill=WHITE, title_size=14, body_size=10.5, body_bullets=False)
add_card(slide, 7.75, 1.65, 4.95, 2.25, "Why reconciliation matters", [
    "Ranking, My Result and the report all read the same stored totals",
    "The tie-break is written in the UI and in the workbook",
    "39 workbook checks validated merged ranges, numeric types, totals and row order",
], accent=GREEN, fill=LIGHT_GREEN, title_size=15, body_size=11.5, body_bullets=True)
add_card(slide, 7.75, 4.15, 4.95, 2.5, "Evidence", [
    "Smoke import: 2 valid rows accepted, 2 row errors returned with Excel row numbers",
    "Wrong header: 400 'The file header does not match the template'",
    "Sample workbook and report are in docs/samples/",
], accent=PURPLE, fill=LIGHT_PURPLE, title_size=15, body_size=11, body_bullets=True)
notes(slide, "The screen and the workbook are not two calculations. They come from the same stored "
             "student_term_result rows. The table on this slide is the actual sample export. The import "
             "side is EasyExcel with strict header matching and row-level errors.")

# ---------------------------------------------------------------------------
# 11. Verification
# ---------------------------------------------------------------------------
slide = content_slide("Verification: evidence, not claims", "What was actually run", 11)
stats = [
    ("81", "API checks", "isolation, review, concurrency, stage gates, calculation, export, audit", BLUE, LIGHT_BLUE),
    ("39", "workbook checks", "numeric cells, merged ranges, totals equal to the API, tie-break", GREEN, LIGHT_GREEN),
    ("27", "CRUD / upload checks", "majors, classes, accounts, rules, terms, file upload and serving", AMBER, LIGHT_AMBER),
    ("9", "UI pages", "headless Chrome; no uncaught exceptions or console errors", PURPLE, LIGHT_PURPLE),
]
for index, (number, title, body, accent, fill) in enumerate(stats):
    left = 0.62 + index * 3.05
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, left, 1.58, 2.82, 1.95, fill, LINE, radius=0.08)
    add_text(slide, number, left + 0.1, 1.68, 2.62, 0.85, size=38, color=accent, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, title, left + 0.1, 2.50, 2.62, 0.35, size=14, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, body, left + 0.18, 2.85, 2.45, 0.6, size=10.5, color=DARK, align=PP_ALIGN.CENTER)

add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 0.62, 3.90, 12.05, 1.45, WHITE, LINE, radius=0.06)
add_text(slide, "Build gates", 0.85, 4.05, 2.2, 0.35, size=14, color=NAVY, bold=True)
add_text(slide, "mvn -q -DskipTests compile  PASS     npm run build  PASS     clean seed + 01/02/03 + backend  ->  81/81",
         0.85, 4.45, 11.4, 0.45, size=13, color=GREEN, bold=True, font="Consolas")
add_text(slide, "Local verification server: MySQL 8.4.9 LTS (real MySQL 8). All checks were rerun after switching from the temporary MariaDB instance.",
         0.85, 4.95, 11.4, 0.35, size=10.5, color=GREY)
add_text(slide, "Logs: docs/verification_logs/  ·  acceptance mapping: docs/verification.md", 0.62, 5.43, 12.0, 0.30,
         size=11, color=GREY)

# key acceptance chips
chips = [
    ("Cross-class 403", "Rep A cannot review class B"),
    ("200 + 409", "Concurrent approvals: one log row"),
    ("Published: 409", "Submission/review/recalc blocked + audited"),
    ("Tie: student id", "Same order on screen and in Excel"),
]
for index, (title, body) in enumerate(chips):
    left = 0.62 + index * 3.05
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, left, 5.84, 2.82, 0.95, LIGHT_GREY, LINE, radius=0.08)
    add_text(slide, title, left + 0.1, 5.92, 2.62, 0.35, size=12.5, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, body, left + 0.15, 6.25, 2.5, 0.42, size=9.3, color=GREY, align=PP_ALIGN.CENTER)
notes(slide, "These are real checks, not hand-waved claims. The acceptance mapping has evidence for all "
             "ten criteria, and the logs are in the repository. The UI check was a headless Chrome run "
             "against the running Vite dev server with real tokens.")

# ---------------------------------------------------------------------------
# 12. Security and edge cases
# ---------------------------------------------------------------------------
slide = content_slide("Security and edge cases: the hard requirements", "Four places where the workflow is protected", 12)
cards = [
    ("Isolation", ["Rep A gets 403 on class B", "Advisor queues use advised classes only",
                    "Class reassignment takes effect immediately"], BLUE, LIGHT_BLUE),
    ("Concurrency", ["Two approvals: 200 + 409", "UPDATE guarded by version + status",
                      "Exactly one review log row"], GREEN, LIGHT_GREEN),
    ("Freeze and audit", ["Published/archived: submission, review and recalc rejected",
                           "Attempts written as *_BLOCKED", "Reopening is an audited transition"], AMBER, LIGHT_AMBER),
    ("Validation", ["Reject/return comment mandatory", "Points within rule min/max",
                     "Duplicate claim rejected; returned resubmit increments version"], PURPLE, LIGHT_PURPLE),
]
for index, (title, body, accent, fill) in enumerate(cards):
    left = 0.62 + (index % 2) * 6.10
    top = 1.52 + (index // 2) * 2.55
    add_card(slide, left, top, 5.55, 2.15, title, body, accent=accent, fill=fill,
             title_size=16, body_size=12.5)
add_text(slide, "All ten acceptance criteria are mapped to concrete checks in docs/verification.md.",
         0.62, 6.55, 12.0, 0.35, size=11, color=GREY)
notes(slide, "The hard requirements are exactly the places where a naive implementation fails: scope "
             "leaks, two approvals, frozen terms, and missing validation. Each one has an explicit code "
             "path and a test.")

# ---------------------------------------------------------------------------
# 13. AI usage
# ---------------------------------------------------------------------------
slide = content_slide("AI-assisted, but verified", "What was generated, what was wrong, how it was fixed", 13)
add_card(slide, 0.62, 1.50, 3.85, 2.45, "Generated", [
    "Spring Boot services, SQL, seed and migration",
    "Vue pages and API modules",
    "Verification scripts, diagrams, report and slides",
], accent=BLUE, fill=LIGHT_BLUE, title_size=16, body_size=12)
add_card(slide, 4.72, 1.50, 3.85, 2.45, "Defects found and fixed", [
    "Compile errors in service wiring and export styles",
    "Wrong frontend utility import",
    "403 vs required 409 in the concurrent retry path",
    "Breakdown field order; text final-score cell; chart label clipping",
], accent=RED, fill=LIGHT_RED, title_size=16, body_size=11.5)
add_card(slide, 8.82, 1.50, 3.85, 2.45, "How it was verified", [
    "mvn compile / package and npm run build",
    "81 API + 39 Excel + 27 CRUD/upload + 9 UI checks",
    "Defects documented in AI_USAGE_LOG.md with the fix",
], accent=GREEN, fill=LIGHT_GREEN, title_size=16, body_size=11.5)
add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 0.62, 4.35, 12.05, 1.55, WHITE, LINE, radius=0.07)
add_text(slide, "Ownership", 0.85, 4.47, 2.0, 0.35, size=15, color=NAVY, bold=True)
add_text(slide, "I can explain every line and will reproduce the key paths live. The AI output was not "
                "treated as final until it compiled, passed the checks above and was corrected where the "
                "requirements exposed a gap.",
         0.85, 4.85, 11.2, 0.75, size=13, color=DARK)
add_text(slide, "Honest lines for WP1–WP5 are in AI_USAGE_LOG.md and section 6 of the project report.",
         0.85, 5.63, 11.2, 0.3, size=10.5, color=GREY)
notes(slide, "AI was a productivity tool, not a substitute for verification. The most important fix "
             "was the concurrency response: the second representative approval had to be a 409, not a "
             "403 role error. The full log is in AI_USAGE_LOG.md.")

# ---------------------------------------------------------------------------
# 14. Mid-term change requests
# ---------------------------------------------------------------------------
slide = content_slide("Mid-term change requests: CR-6A and CR-6B", "Changes accepted after the mid-term review · colour-highlighted in the student views", 14)
add_card(slide, 0.62, 1.48, 5.85, 3.65, "CR-6A · Category point cap", [
    "Administrator edits max_score for each bonus category",
    "capped = min(raw sum, max_score); contribution = capped × weight",
    "My Result separates raw and capped values; amber highlights the cap columns",
    "Binding test: Competition Awards cap 5 → raw 10, capped 5",
], accent=AMBER, fill=LIGHT_AMBER, title_size=17, body_size=12.5)
add_card(slide, 6.72, 1.48, 5.95, 3.65, "CR-6B · Review audit trail", [
    "application_review_log is append-only — one row per decision",
    "Tier 1 and Tier 2: reviewer, action, points, comment, timestamp",
    "Student Application Detail shows the full colour-coded timeline",
    "Seed app 1: Wang Yu (tier 1) → Dr. Chen (tier 2)",
], accent=GREEN, fill=LIGHT_GREEN, title_size=17, body_size=12.5)
add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 0.62, 5.42, 12.05, 1.18, WHITE, LINE, radius=0.07)
add_text(slide, "Verified", 0.85, 5.55, 1.7, 0.35, size=15, color=NAVY, bold=True)
add_text(slide, "tools/verify_midterm.mjs → 10/10 checks   ·   cap-binding recalculation: raw 10.00, cap 5.00, capped 5.00   ·   main 81 API checks still pass",
         0.85, 5.92, 11.4, 0.45, size=12, color=DARK)
add_text(slide, "No schema migration was needed: max_score and application_review_log were already in the initial schema.",
         0.85, 6.35, 11.4, 0.3, size=10.5, color=GREY)
notes(slide, "The midterm change document added CR-6A and CR-6B. CR-6A was already enforced by the category "
             "cap logic, but the capped value was not visible on My Result; it is now shown alongside the raw "
             "sum, with amber highlighting on the cap fields. CR-6B was already an append-only review log; we "
             "verified that the student sees both the class representative and advisor decisions with comments "
             "and timestamps, with blue and green tier cards so the two levels are distinct.")


# ---------------------------------------------------------------------------
# 15. Demo flow / questions
# ---------------------------------------------------------------------------
slide = content_slide("Live demo flow", "Accounts: admin / advisor1 / rep1 / student1  ·  password 123456", 15)
steps = [
    "student1: submit a bonus application with evidence while 2026-2027-1 is OPEN",
    "rep1: tier-1 queue (own class only) -> approve, reject or return with comment",
    "admin: OPEN -> REVIEW_L1 (tier-2 review unlocks)",
    "advisor1: tier-2 queue -> confirm or adjust points; drawer shows the tier-1 decision",
    "admin: REVIEW_L1 -> REVIEW_L2 -> Calculate results; inspect Ranking and My Result",
    "admin: publish -> try submit/review/recalculate (409 + audit) -> reopen and recalc",
    "Export class ranking and the individual report; compare with the on-screen values",
]
for index, step in enumerate(steps):
    top = 1.55 + index * 0.78
    add_shape(slide, MSO_SHAPE.OVAL, 0.70, top + 0.02, 0.42, 0.42, BLUE if index % 2 == 0 else GREEN)
    add_text(slide, str(index + 1), 0.70, top + 0.05, 0.42, 0.35, size=13, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, step, 1.28, top - 0.02, 7.3, 0.5, size=13, color=DARK)
add_card(slide, 8.95, 1.50, 3.80, 2.15, "Look for", [
    "Role-aware queues and 403s",
    "The 409 'already processed' message",
    "Numeric Excel cells and the tie-break",
    "Audit rows ending in _BLOCKED",
], accent=AMBER, fill=LIGHT_AMBER, title_size=15, body_size=11.5)
add_card(slide, 8.95, 3.82, 3.80, 2.05, "Seed data", [
    "2025-2026-2: PUBLISHED, 8 results",
    "2026-2027-1: OPEN, pending tier-1/tier-2 claims",
    "Sample exports in docs/samples/",
], accent=GREEN, fill=LIGHT_GREEN, title_size=15, body_size=11.5)
add_text(slide, "Questions?", 8.95, 6.12, 3.8, 0.55, size=30, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
notes(slide, "This is the demo path. The administrator moves the term between review stages; the "
             "representative and advisor act on their queues; the published term blocks changes and "
             "the audit log shows the attempt. Thank you. Questions?")

prs.core_properties.title = "Student Comprehensive Evaluation & Conduct Credit Management System — Project Defense"
prs.core_properties.author = "Anima"
prs.core_properties.subject = "Software Project Training — final defense"
prs.save(OUT)
print("wrote", OUT, "with", len(prs.slides), "slides")
