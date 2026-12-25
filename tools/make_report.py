#!/usr/bin/env python3
"""Generate docs/Project_Report.docx from the implemented project and verification records."""
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
DIAGRAMS = DOCS / "diagrams"
SHOTS = DOCS / "screenshots"
OUT = DOCS / "Project_Report.docx"

NAVY = RGBColor(0x16, 0x23, 0x3F)
BLUE = RGBColor(0x2F, 0x6F, 0xED)
GREY = RGBColor(0x6B, 0x77, 0x94)


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    for old in tc_pr.findall(qn("w:shd")):
        tc_pr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text, bold=False, color=None, size=9, align=None):
    cell.text = ""
    p = cell.paragraphs[0]
    if align is not None:
        p.alignment = align
    run = p.add_run(str(text))
    run.bold = bold
    run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    return p


def add_table(doc, headers, rows, widths=None, font_size=9):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    hdr = table.rows[0]
    for idx, header in enumerate(headers):
        cell = hdr.cells[idx]
        set_cell_text(cell, header, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF), size=font_size, align=WD_ALIGN_PARAGRAPH.CENTER)
        shade(cell, "16233F")
    # repeat header row
    tr_pr = hdr._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)
    for row_index, row in enumerate(rows):
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            set_cell_text(cells[idx], value, size=font_size)
            if row_index % 2 == 1:
                shade(cells[idx], "F3F6FC")
    if widths:
        for idx, width in enumerate(widths):
            for row in table.rows:
                row.cells[idx].width = Inches(width)
    doc.add_paragraph()
    return table


def add_caption(doc, text):
    p = doc.add_paragraph(text, style="Caption")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


def add_image(doc, path, width=6.4, caption=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(str(path), width=Inches(width))
    if caption:
        add_caption(doc, caption)


def add_bullets(doc, items):
    for item in items:
        doc.add_paragraph(item, style="List Bullet")


def add_code(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.left_indent = Inches(0.15)
    lines = text.splitlines()
    for index, line in enumerate(lines):
        run = p.add_run(line)
        run.font.name = "Consolas"
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0x33, 0x41, 0x5C)
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        if index < len(lines) - 1:
            run.add_break()
    p_pr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), "F4F6FB")
    p_pr.append(shd)


def add_page_field(paragraph):
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


def add_num_pages_field(paragraph):
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " NUMPAGES "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


def setup_styles(doc):
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor(0x1F, 0x2A, 0x44)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.12

    for name, size, color, before, after in [
        ("Heading 1", 16, NAVY, 18, 8),
        ("Heading 2", 12.5, BLUE, 12, 5),
        ("Heading 3", 11, NAVY, 8, 3),
    ]:
        style = doc.styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = color
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")

    caption = doc.styles["Caption"]
    caption.font.name = "Calibri"
    caption.font.size = Pt(8.5)
    caption.font.italic = True
    caption.font.color.rgb = GREY
    caption.paragraph_format.space_after = Pt(10)


def add_cover(doc):
    for _ in range(2):
        doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run("SOFTWARE PROJECT TRAINING")
    run.font.size = Pt(11)
    run.font.bold = True
    run.font.color.rgb = GREY

    p = doc.add_paragraph()
    run = p.add_run("Student Comprehensive Evaluation & Conduct Credit Management System")
    run.font.size = Pt(27)
    run.font.bold = True
    run.font.color.rgb = NAVY
    p.paragraph_format.space_after = Pt(8)

    p = doc.add_paragraph()
    run = p.add_run("Project Report")
    run.font.size = Pt(19)
    run.font.color.rgb = BLUE
    p.paragraph_format.space_after = Pt(20)

    # Decorative navy band
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.rows[0].cells[0]
    shade(cell, "16233F")
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("TWO-TIER REVIEW  ·  CONFIGURABLE SCORING  ·  DETERMINISTIC RANKING  ·  EXCEL EXPORT")
    run.font.size = Pt(9)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0xDB, 0xE7, 0xFF)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(8)
    doc.add_paragraph()

    rows = [
        ("Course", "Software Project Training — 10-Day Intensive Individual Project (2 Weeks)"),
        ("Project topic", "Advanced-level topic: Student Comprehensive Evaluation & Conduct Credit Management System"),
        ("Prepared by", "Anima"),
        ("Date", "18 December 2026"),
        ("Document version", "1.0"),
        ("Tech stack", "Spring Boot 3.2 / Java 17 / MyBatis-Plus / MySQL 8 / Vue 3 / Vite 5 / Element Plus / ECharts"),
    ]
    add_table(doc, ["Item", "Detail"], rows, widths=[1.3, 5.1], font_size=9)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(
        "This report documents the requirements, design, implementation, verification evidence and AI-usage "
        "transparency for the project. The repository includes the complete source code, SQL scripts, "
        "screenshots, sample exported workbooks and verification logs."
    )
    run.font.size = Pt(9.5)
    run.font.color.rgb = GREY
    doc.add_page_break()


def add_contents(doc):
    doc.add_heading("Contents", level=0)
    entries = [
        "Executive Summary",
        "1  Introduction",
        "2  Requirements Analysis",
        "3  System Design",
        "4  Implementation",
        "5  Testing and Verification",
        "6  AI Usage Summary",
        "7  Development Plan, Reflection and Future Work",
        "8  Conclusion",
        "References",
        "Appendix A  Demo Accounts",
        "Appendix B  API Summary",
        "Appendix C  Verification Artifacts and Evidence",
    ]
    for entry in entries:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(6)
        run = p.add_run(entry)
        run.font.size = Pt(11)
        if not entry[0].isdigit() and not entry.startswith("Executive"):
            run.font.bold = True
    doc.add_page_break()


def build():
    doc = Document()
    setup_styles(doc)

    # Page setup
    section = doc.sections[0]
    section.top_margin = Inches(0.85)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(0.9)
    section.right_margin = Inches(0.9)
    section.different_first_page_header_footer = True

    # Header / footer for non-cover pages
    header = section.header
    hp = header.paragraphs[0]
    hp.text = "Software Project Training  ·  Student Comprehensive Evaluation System"
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for run in hp.runs:
        run.font.size = Pt(8)
        run.font.color.rgb = GREY

    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run("Project Report  ·  Page ")
    r.font.size = Pt(8)
    r.font.color.rgb = GREY
    add_page_field(fp)
    r = fp.add_run(" of ")
    r.font.size = Pt(8)
    r.font.color.rgb = GREY
    add_num_pages_field(fp)
    for run in fp.runs:
        run.font.size = Pt(8)
        run.font.color.rgb = GREY

    doc.core_properties.title = "Student Comprehensive Evaluation & Conduct Credit Management System — Project Report"
    doc.core_properties.author = "Anima"
    doc.core_properties.subject = "Software Project Training — individual project report"

    add_cover(doc)
    add_contents(doc)

    # ------------------------------------------------------------------
    doc.add_heading("Executive Summary", level=1)
    doc.add_paragraph(
        "This project delivers a full-stack Student Comprehensive Evaluation & Conduct Credit Management "
        "System for a university setting. The system turns a paper-and-spreadsheet process into an auditable "
        "workflow: a student submits bonus-point evidence, the class representative reviews it first, the "
        "advisor confirms or overturns the first-tier decision, and the system calculates a weighted, capped "
        "total, ranks students in their class and major, and exports class rankings and individual reports "
        "to Excel."
    )
    doc.add_paragraph(
        "All five work packages from the project brief are implemented: the two-tier review queue with "
        "optimistic locking, base-score and deduction management with Excel import, the scoring engine with "
        "class and major ranking, the Excel export workbook and student report, and the ECharts statistics "
        "dashboard. The system also includes the four-role organization and account administration, a "
        "database-driven term-status transition matrix, an audit log for every state change, and a Vue 3 "
        "front end with English user-facing text."
    )
    doc.add_paragraph(
        "The design is deliberately database-driven: category weights, caps, rule points and allowed term "
        "transitions are read from MySQL. Data isolation lives in one place (DataScopeService), and every "
        "review decision uses the version column plus the expected status in the WHERE clause. This makes "
        "the concurrency requirement explicit: two simultaneous approvals of the same application produce "
        "one success and one 409 conflict, and exactly one review row."
    )
    doc.add_paragraph(
        "Verification was performed against a seeded database and a running application. The automated API "
        "suite passed 81 checks; an Excel round-trip and workbook validation passed 39 checks plus three "
        "import-error checks; a CRUD/upload suite passed 27 checks; and a headless-Chrome UI run loaded nine "
        "pages with no uncaught exceptions or console errors. `mvn -q -DskipTests compile` and `npm run build` "
        "both pass. The final verification was run against MySQL 8.4.9 LTS on port 3306, replacing an "
        "earlier temporary MariaDB compatibility run; the schema and queries target the MySQL 8 family."
    )

    doc.add_paragraph(
        "After the initial delivery, the instructor's midterm change document added CR-6A and CR-6B for "
        "this topic. Both were implemented and verified: the personal breakdown now shows both raw and "
        "capped category values, and the student application detail shows the complete immutable two-tier "
        "review timeline. The evidence is in section 4.6 and docs/change_requests.md."
    )

    doc.add_heading("Repository and deliverables", level=2)
    doc.add_paragraph(
        "The repository root contains README.md, backend/, frontend/, sql/, docs/, tools/ and "
        "AI_USAGE_LOG.md. The SQL folder is the reproducible setup package: 01_schema.sql defines 14 core "
        "tables, 02_seed.sql inserts the demo data and accounts, and 03_migration_review_workflow.sql adds "
        "the term-status transition table and its seeded transitions. docs/Project_Report.docx is this "
        "document, docs/Presentation.pptx contains the defense slides, docs/change_requests.md records the "
        "midterm changes, and docs/screenshots, docs/samples and docs/verification_logs preserve the evidence."
    )

    # ------------------------------------------------------------------
    doc.add_heading("1  Introduction", level=1)
    doc.add_heading("1.1  Context", level=2)
    doc.add_paragraph(
        "Chinese universities commonly assess students each term through a comprehensive evaluation that "
        "combines academic performance, civic and ethical conduct, cultural and sports activity, approved "
        "bonus points (volunteer service, competitions, student leadership) and disciplinary deductions. "
        "When this is run through spreadsheets and chat messages, three problems recur: it is hard to verify "
        "the evidence and the review trail, the same award item can be submitted twice, and the final ranks "
        "become inconsistent between the working file and the published report."
    )
    doc.add_paragraph(
        "The project brief specifies a four-role system (STUDENT, REP, ADVISOR, ADMIN) with strict data "
        "isolation, a two-tier review workflow, configurable categories and rules, a weighted total, class "
        "and major rankings, itemised breakdowns and Excel export. This report describes how that brief was "
        "implemented and verified."
    )
    doc.add_heading("1.2  Objectives", level=2)
    add_bullets(doc, [
        "Give students a self-service portal for submitting bonus-point applications with evidence and for tracking review status, including resubmission after a return.",
        "Give class representatives a tier-1 queue scoped to their own class and give advisors a tier-2 queue scoped to their advised classes, with the tier-1 recommendation visible in the tier-2 detail view.",
        "Prevent duplicate applications for the same award item in one term, prevent concurrent double approvals, and keep an immutable review trail.",
        "Read all scoring numbers (weights, caps, points, allowed term transitions) from the database and compute the total exactly as specified.",
        "Produce deterministic class and major ranks with window functions and export the same stored values to Excel.",
        "Make the published term a frozen artefact: submission, review, base/deduction changes and recalculation are blocked until the term is reopened, and the blocked attempts are audited.",
        "Provide a reproducible setup (README, SQL scripts, demo accounts) and a complete verification record.",
    ])
    doc.add_heading("1.3  Scope and exclusions", level=2)
    doc.add_paragraph(
        "In scope: authentication and role-based access control, organization and account administration, "
        "term/category/rule administration, bonus applications, two-tier review, base scores, deductions, "
        "Excel import/export, scoring/ranking, personalized score breakdowns, dashboard statistics, an audit "
        "trail and file uploads. Out of scope: real payment, email/SMS notifications, OCR of scanned PDFs, "
        "multi-level committee review beyond the two specified tiers, single sign-on, and a native mobile "
        "client."
    )

    # ------------------------------------------------------------------
    doc.add_heading("2  Requirements Analysis", level=1)
    doc.add_heading("2.1  Actors and permissions", level=2)
    add_table(doc, ["Role", "Scope", "Main capabilities"], [
        ["STUDENT", "Own records and own class for ranking", "Submit a bonus application, resubmit a returned one, view own application detail and review trail, view own result breakdown, view own-class ranking, export own report."],
        ["REP", "One class linked through class_info.rep_user_id", "Tier-1 queue for own class only; approve/reject/return; view own-class ranking; export own-class ranking."],
        ["ADVISOR", "Classes linked through advisor_class", "Tier-2 queue for advised classes; base-score entry/import; deductions; class and major rankings for advised classes; exports; statistics."],
        ["ADMIN", "All data", "Organization, accounts, terms, categories, rules, both review tiers, calculation, publication, any class/major ranking, exports, statistics and audit logs."],
    ], widths=[0.9, 1.9, 3.8])

    doc.add_heading("2.2  Functional requirements", level=2)
    add_table(doc, ["Module", "Requirements"], [
        ["Authentication", "JWT login; password stored as BCrypt; live role and enabled-status check on each request; unauthorized and forbidden responses returned as JSON with 401/403."],
        ["Organization", "Majors, classes and accounts; link a representative to one class and advisors to one or more classes; deactivate/disable accounts; role changes blocked while evaluation records exist."],
        ["Evaluation setup", "Terms with a lifecycle; categories of type BASE/BONUS/DEDUCTION with weight, maximum score, sort order and active status; bonus/deduction rules with default points and reviewer range."],
        ["Bonus applications", "Student submits claim with reason and optional image/PDF evidence; one application per student+term+rule; returned application can be edited and resubmitted (version increments); status and full review history visible."],
        ["Two-tier review", "Scoped queues and stats; approve with points; reject and return with mandatory comment; tier-2 can confirm, adjust, reject or return a tier-1 approval; batch approval is all-or-nothing; points validated against the rule range; optimistic locking."],
        ["Base scores and deductions", "One base-row per student/term/category; upsert; template download; Excel import with header validation and row errors; deductions with rule/points/reason/optional evidence; blocked on published/archived terms."],
        ["Scoring and ranking", "Capped category sums × category weights; deductions summed; final score floored at 0; stored breakdown JSON; class and major RANK(); itemised breakdown for students and reviewers; published-term freeze."],
        ["Export", "Class ranking workbook with merged title, term/class rows, numeric cells, borders and widths; individual student report with header block, category rows and total; stable filenames."],
        ["Dashboard", "Status counts, average score, score distribution per class, bonus by category and status funnel, scoped to the caller's classes."],
        ["Audit", "Every state change logs module, action, target, before/after JSON; blocked attempts are logged as <ACTION>_BLOCKED."],
    ], widths=[1.35, 5.25])

    doc.add_heading("2.3  Non-functional requirements", level=2)
    add_bullets(doc, [
        "Security: no role is read from a request body; JWT identity is checked against the current user row; class and ownership checks always go through DataScopeService; uploads are type/size restricted.",
        "Data integrity: foreign keys; unique(student, term, rule); unique(student, term, category) for base scores; unique(student, term) for results; unique representative per class; unique advisor/class link.",
        "Consistency: review decisions, review log and audit log are one transaction; batch approval is one transaction; result calculation is one transaction including both rank window-function updates and the term status.",
        "Usability: role-specific navigation; one page per job; filters and pagination; inline validation before calls; mandatory comment dialogs; loading states; consistent status tags.",
        "Maintainability: uniform R<T> envelope; BizException with HTTP status; a controller per domain; one axios module per domain; shared constants and formatters; no scoring numbers in Java or Vue.",
        "Reproducibility: README with prerequisites, SQL order, environment variables, demo accounts and verification commands; database-backed demo seed; migration for the term-transition table.",
    ])

    doc.add_heading("2.4  Business rules and status model", level=2)
    doc.add_paragraph(
        "An application starts at PENDING_L1. Tier-1 approval moves it to PENDING_L2 and stores the "
        "recommended points; tier-1 return/reject moves it to RETURNED_L1/REJECTED_L1. Tier-2 approval moves "
        "it to APPROVED and freezes awarded_points; tier-2 return/reject moves it to RETURNED_L2/REJECTED_L2. "
        "A student may edit a RETURNED_Lx row and resubmit it to PENDING_L1, which increments version. Every "
        "decision writes both application_review_log and audit_log."
    )
    doc.add_paragraph(
        "Term lifecycle: OPEN → REVIEW_L1 → REVIEW_L2 → CALCULATED → PUBLISHED. A term can be moved back "
        "(REVIEW_L1 → OPEN, REVIEW_L2 → REVIEW_L1, CALCULATED → REVIEW_L2/REVIEW_L1, PUBLISHED → "
        "REVIEW_L2/REVIEW_L1), but only if the edge exists in term_status_transition. Review actions are "
        "allowed for tier 1 in OPEN/REVIEW_L1 and for tier 2 in REVIEW_L1/REVIEW_L2; submissions are allowed "
        "only in OPEN; calculation requires REVIEW_L2; PUBLISHED and ARCHIVED freeze the term and every "
        "blocked attempt is audited."
    )

    # ------------------------------------------------------------------
    doc.add_heading("3  System Design", level=1)
    doc.add_heading("3.1  Architecture", level=2)
    add_image(doc, DIAGRAMS / "architecture.png", width=6.5, caption="Figure 1 — Three-tier architecture and the JWT request path.")
    doc.add_paragraph(
        "The Vue 3 client talks to a stateless Spring Boot REST API with a Bearer token. AuthInterceptor "
        "parses the token, re-reads the user from sys_user (role and ACTIVE status), and stores a LoginUser "
        "in a ThreadLocal UserContext. @RequireRole enforces the role; services enforce class/ownership scope "
        "through DataScopeService. MyBatis-Plus maps entities and custom XML for the scoped queries, the "
        "pagination plugin, and the window-function ranking updates. Evidence files live on local disk under "
        "./uploads; the API exposes them at /uploads/** after upload validation. MySQL 8 is the system of "
        "record."
    )

    doc.add_heading("3.2  Database design", level=2)
    add_image(doc, DIAGRAMS / "er_diagram.png", width=6.5, caption="Figure 2 — Entity-relationship overview (14 core tables plus the migration table).")
    doc.add_paragraph(
        "The 14 core tables come from the project brief: sys_user, major, class_info, advisor_class, "
        "student_profile, evaluation_term, evaluation_category, scoring_rule, bonus_application, "
        "application_review_log, base_score_record, deduction_record, student_term_result and audit_log. "
        "Migration 03 adds term_status_transition. Entity keys and foreign keys are listed in Figure 2; the "
        "table dictionary below summarizes purpose and important constraints."
    )
    add_table(doc, ["Table", "Purpose", "Important constraints"], [
        ["sys_user", "Account, role and enabled status", "Unique username; role in {STUDENT,REP,ADVISOR,ADMIN}"],
        ["major", "Academic major", "Unique name and code"],
        ["class_info", "Class within a major", "Unique (major_id,name); unique rep_user_id (at most one class per representative); rep FK set null on user deletion"],
        ["advisor_class", "Advisor-to-class assignment", "Unique (advisor_id,class_id); cascades when the advisor or class is removed"],
        ["student_profile", "Student number, class and major", "Unique user_id and student_no; FK to user, class and major"],
        ["evaluation_term", "Evaluation period and lifecycle status", "Unique name; status is one of OPEN, REVIEW_L1, REVIEW_L2, CALCULATED, PUBLISHED, ARCHIVED"],
        ["evaluation_category", "BASE/BONUS/DEDUCTION category with weight and cap", "Unique code; weight and max_score are DECIMAL"],
        ["scoring_rule", "Award item under a BONUS/DEDUCTION category", "Default points and optional min/max; points are DECIMAL"],
        ["bonus_application", "Student application with evidence and review state", "Unique (student_id,term_id,rule_id); version for optimistic locking; status/current_tier"],
        ["application_review_log", "One row per review decision", "FK application and reviewer; tier, action, points_after, comment"],
        ["base_score_record", "Base score per student/term/category", "Unique (student_id,term_id,category_id); score DECIMAL"],
        ["deduction_record", "Confirmed deduction with rule/reason/evidence", "FK student, term, category, rule and recorder"],
        ["student_term_result", "Stored totals, JSON breakdowns and ranks", "Unique (student_id,term_id); DECIMAL totals; class_rank, major_rank"],
        ["audit_log", "Audit trail with before/after JSON", "User FK set null on deletion; module/action/target; LONGTEXT payloads"],
        ["term_status_transition", "Database-driven allowed status edges (migration 03)", "Unique (from_status,to_status)"],
    ], widths=[1.35, 2.3, 2.95], font_size=8.5)

    doc.add_heading("3.3  Application and term state machines", level=2)
    add_image(doc, DIAGRAMS / "application_state.png", width=6.4, caption="Figure 3 — Bonus application state machine.")
    doc.add_paragraph(
        "The application state machine is enforced by ReviewService. For any decision the service reads the "
        "current row, determines the tier from PENDING_L1/PENDING_L2, checks the caller's role and class "
        "scope, checks the term stage, validates the points against the rule range, and then performs "
        "UPDATE bonus_application SET status=?, current_tier=?, awarded_points=?, version=version+1 "
        "WHERE id=? AND version=? AND status=?. If no row is updated, it throws the 409 message required by "
        "the brief. A reviewer's comment is mandatory for reject/return."
    )
    add_image(doc, DIAGRAMS / "term_state.png", width=6.4, caption="Figure 4 — Term lifecycle and the database-driven transition table.")
    doc.add_paragraph(
        "The term status endpoint validates every manual transition against term_status_transition. CALCULATED "
        "is excluded from that endpoint and is set only by POST /api/results/calculate. The published/archived "
        "stages reject submissions, reviews, base/deduction edits and recalculation, with a _BLOCKED audit "
        "entry written in a REQUIRES_NEW transaction so it survives the business exception rollback."
    )

    doc.add_heading("3.4  Two-tier review sequence", level=2)
    add_image(doc, DIAGRAMS / "review_sequence.png", width=6.4, caption="Figure 5 — Two-tier review sequence and the optimistic-lock rule.")
    doc.add_paragraph(
        "The sequence diagram shows why the queue is built around the current status plus the student's class. "
        "A tier-1 queue for a representative is limited to the class where class_info.rep_user_id equals the "
        "representative; a tier-2 queue for an advisor is limited to classes present in advisor_class. The "
        "advisor's detail drawer contains the last tier-1 decision (action, points, reviewer, comment, time) "
        "so the advisor can confirm or overturn it."
    )

    doc.add_heading("3.5  Scoring formula and breakdown", level=2)
    add_code(doc, "category_capped = min(sum(base or approved bonus points in category), category.max_score)\n"
                  "base_total      = SUM(category_capped * category.weight) over BASE categories\n"
                  "bonus_total     = SUM(category_capped * category.weight) over BONUS categories\n"
                  "deduction_total = SUM(confirmed deductions in DEDUCTION categories)\n"
                  "final_score     = MAX(0, base_total + bonus_total - deduction_total)")
    doc.add_paragraph(
        "ResultService reads active categories ordered by sort_order. For each category it computes the "
        "category raw sum, applies the cap and the weight, rounds the contribution to two decimals with "
        "HALF_UP, and stores a CategoryBreakdownVO entry in base_json, bonus_json or deduction_json. Totals "
        "are the sum of those rounded contributions; the final score is floored at 0. Deductions are summed "
        "directly, so their cap and weight fields are null and their contribution is negative. This is the "
        "same data the student sees in My Result and the same data ExportService writes to the report, which "
        "is why screen and workbook totals agree."
    )
    doc.add_paragraph(
        "Ranks are updated after all result rows are upserted: "
        "RANK() OVER (PARTITION BY class_id ORDER BY final_score DESC, base_total DESC, student_id ASC) for "
        "class_rank and the same partition by major_id for major_rank. The tie-break is thus deterministic "
        "and shared by the ranking screen and the workbook."
    )

    doc.add_heading("3.6  Security and data isolation", level=2)
    add_bullets(doc, [
        "JWT (HS384 with the configured secret) contains the user id, username, real name and role; AuthInterceptor replaces the claims with a fresh sys_user read, so role changes and account disabling take effect immediately.",
        "Authorization: @RequireRole at class or method level; controllers never read a role from the body.",
        "Data isolation: DataScopeService.visibleClassIds/visibleStudentIds/canAccessStudent/assertCanAccessStudent is shared by review, base-score, deduction, result, export and stats services. Advisor_class and rep_user_id are queried live, so reassignment is immediate.",
        "Annotations and service checks are complemented by SQL scope filters in custom mappers, so a direct API call cannot bypass the class restriction.",
        "File uploads: extension allow-list (jpg/jpeg/png/gif/webp/pdf), 10 MB limit, UUID names; client-supplied attachment URLs are validated as stored files.",
        "Passwords: BCrypt; login failures return 401; disabled accounts are rejected before role checks.",
        "Audit: before/after JSON for state changes; blocked attempts use _BLOCKED and REQUIRES_NEW.",
        "Transactional boundaries: review decisions, batch approval and result calculation each run in one transaction; batch failure rolls back all updates and logs.",
    ])

    # ------------------------------------------------------------------
    doc.add_heading("4  Implementation", level=1)
    doc.add_heading("4.1  Backend structure", level=2)
    add_table(doc, ["Layer", "Components", "Notes"], [
        ["Common", "R<T>, PageResult<T>, BizException, GlobalExceptionHandler, Role/AppStatus/TermStatus/UserStatus/CategoryType/ReviewAction, ExcelResponseUtil", "Uniform JSON envelope and error-to-HTTP mapping; helper for browser downloads"],
        ["Security", "JwtUtil, AuthInterceptor, @RequireRole", "Bearer token parsing, live user check and role enforcement"],
        ["Config", "WebConfig, MybatisPlusConfig, PasswordConfig", "CORS, static /uploads/**, interceptor registration, pagination, BCrypt bean"],
        ["Services", "Auth, Org, Term, Category, Rule, Application, Review, BaseScore, Deduction, Result, Export, Stats, Audit, DataScope, FileStorage", "Business rules and transactions; ReviewService owns the two-tier state machine"],
        ["Mappers", "MyBatis-Plus BaseMapper interfaces plus XML for scoped queries, upserts, window-function rank updates and report rows", "Custom SQL for joins and pagination where BaseMapper is not enough"],
    ], widths=[0.95, 3.2, 2.45], font_size=8.7)
    doc.add_paragraph(
        "The backend also includes Spring Boot Actuator, so GET /actuator/health reports status UP; the VS "
        "Code Spring Boot tooling uses it, and .vscode/launch.json provides the backend Run and Debug "
        "configuration."
    )

    doc.add_heading("4.2  Work-package implementation", level=2)
    add_table(doc, ["Work package", "Backend", "Frontend", "Key evidence"], [
        ["WP1 two-tier review", "ReviewController / ReviewService; queue, stats, approve, reject, return, batch; version guard; review/audit logs", "ReviewQueue.vue: tier switch, filters, multi-select batch, decision dialog, attachment preview, tier-2 drawer with tier-1 outcome", "81-check suite: checks 1–41, 65–76"],
        ["WP2 base scores and deductions", "BaseScoreController / BaseScoreService, DeductionController / DeductionService; EasyExcel import; template; deduction CRUD", "BaseScores.vue grid with row save, template download and import result dialog; Deductions.vue", "Smoke checks 42–48; mixed-import and wrong-header tests; 27-check CRUD/upload suite"],
        ["WP3 scoring and ranking", "ResultController / ResultService; formula, JSON breakdowns, class/major RANK(), term transitions; result endpoints", "Ranking.vue with class/major modes, calculate/publish actions and export; MyResult.vue itemised breakdown", "Smoke checks 49–60, 73–81; Excel workbook comparisons"],
        ["WP4 Excel export", "ExportController / ExportService; POI workbook with merged title/term/class rows, borders, widths, numeric cells and tie-break note", "Export buttons on Ranking.vue and MyResult.vue", "Smoke checks 61–63; 39 workbook checks"],
        ["WP5 dashboard statistics", "StatsController / StatsService; status counts, average, score distribution, bonus by category, funnel", "Dashboard.vue ECharts bar/pie/funnel; term selector; role-scoped", "Headless-Chrome page check; clean screenshot"],
    ], widths=[1.15, 2.15, 2.3, 1.0], font_size=8.3)

    doc.add_heading("4.3  Frontend pages", level=2)
    doc.add_paragraph(
        "The router is hash-based and each route declares allowed roles. The sidebar is generated from the "
        "current role: a student sees Dashboard, My Applications, My Result and Ranking; a representative "
        "sees Dashboard, Review Queue and Ranking; an advisor sees Dashboard, Review Queue, Base Scores, "
        "Deductions and Ranking; an administrator additionally sees Organization, Evaluation Setup and Audit "
        "Logs. The axios module attaches the token, unwraps R<T>, shows the server message once and redirects "
        "to login on 401."
    )
    add_image(doc, SHOTS / "01_login.png", width=5.6, caption="Figure 6 — Login page with the demo account shortcuts.")
    add_image(doc, SHOTS / "02_admin_dashboard.png", width=6.0, caption="Figure 7 — Admin dashboard: status cards, stacked score distribution, bonus donut and status funnel.")
    add_image(doc, SHOTS / "06_advisor_review_queue.png", width=6.2, caption="Figure 8 — Advisor tier-2 queue. The tier-1 decision is visible, and the filter and action columns are aligned in one view.")
    add_image(doc, SHOTS / "07_advisor_review_drawer.png", width=6.0, caption="Figure 9 — Tier-2 detail drawer with the tier-1 decision, attachment area and review trail.")
    add_image(doc, SHOTS / "03_admin_ranking.png", width=5.7, caption="Figure 10 — Class ranking with stored values, export and calculation actions.")
    add_image(doc, SHOTS / "08_student_result.png", width=5.7, caption="Figure 11 — Student result with raw and capped category values (CR-6A).")
    add_image(doc, SHOTS / "04_admin_base_scores.png", width=5.9, caption="Figure 12 — Base-score grid with per-row save, template download and Excel import.")

    doc.add_heading("4.4  Excel export and import", level=2)
    doc.add_paragraph(
        "ExportService uses Apache POI XSSFWorkbook directly so it can merge the title, term and class rows, "
        "apply thin borders and column widths, and write numeric score cells with a 0.00 format while keeping "
        "student numbers as text. The ranking workbook is built from ResultService.ranking, the same method "
        "behind the ranking screen, so the values and row order are shared. The student report reads the "
        "stored JSON breakdown, prints one row per category (type, base, bonus, deduction, cap, weight, "
        "contribution) and a total row. Filenames use safe parts: ranking_<class>_<term>.xlsx and "
        "report_<studentNo>_<term>.xlsx."
    )
    doc.add_paragraph(
        "The base-score import path uses EasyExcel to read raw rows. It compares the first row with the "
        "template header exactly (Student No., Name, then the active BASE category names). Rows with no "
        "scores are skipped. For each scored row it checks the student number against visible students, "
        "parses every score, and validates the category cap. A row either succeeds fully or is reported in "
        "the failed list with its Excel row number; the whole file is rejected only for an invalid header. "
        "The response is the {success, failed:[{row, studentNo, message}]} shape from the brief."
    )

    doc.add_heading("4.5  Database scripts and seed", level=2)
    doc.add_paragraph(
        "01_schema.sql drops and recreates the database and the 14 core tables with foreign keys, unique "
        "keys, indexes and DECIMAL columns. 02_seed.sql is generated by tools/generate_seed.py and inserts "
        "2 majors, 3 classes, 2 advisors, 3 representatives, 8 students, 2 terms, 7 categories, 8 rules, "
        "base scores for two terms, 12 applications with their review history, 4 deductions and 8 published "
        "results with JSON breakdowns. The published term 2025-2026-2 is calculated by the same formula as "
        "the backend. 03_migration_review_workflow.sql adds term_status_transition and seeds 12 allowed "
        "transitions. Every demo account uses password 123456."
    )

    # ------------------------------------------------------------------
    doc.add_heading("4.6  Mid-term change requests (CR-6A and CR-6B)", level=2)
    doc.add_paragraph(
        "The instructor's midterm document lists six possible topics and two change requests for each. "
        "This project is topic 6, Student Comprehensive Evaluation & Conduct Credit Management System. "
        "CR-6A concerns a category point cap; CR-6B concerns a full review audit trail. Both underlying "
        "structures (evaluation_category.max_score and application_review_log) were already in the initial "
        "schema, so no new migration was required. The work completed for the midterm was the missing "
        "student-facing display for CR-6A and a dedicated verification record for both changes."
    )
    midterm_table = add_table(doc, ["Change", "Requirement", "Implementation and evidence"], [
        ["CR-6A", "Administrators can configure a maximum score cap per bonus category; scoring must enforce the cap and personal breakdowns must show raw and capped scores.",
         "max_score is editable on Evaluation Categories. ResultService computes capped = min(raw, max_score) and contribution = capped × weight; CategoryBreakdownVO stores raw, cap, capped, weight and contribution. My Result now shows Base (raw), Approved bonus (raw), Deduction, Cap, Capped, Weight and Contribution. The cap and capped columns are amber-highlighted; rows are shaded when raw exceeds the cap. A binding test lowered Competition Awards from 30 to 5, reopened term 2 at REVIEW_L2 and recalculated: raw 10.00, cap 5.00, capped 5.00. The seed was restored afterward."],
        ["CR-6B", "Record both Class Representative and Advisor review timestamps, decisions and comments as an immutable timeline visible to the student.",
         "application_review_log is append-only; every decision writes tier, action, points_after, comment, reviewer and timestamp. Student Application Detail renders all rows oldest-first, including returned/resubmitted history. The student view uses a blue tier-1 card and a green tier-2 card with matching tier tags. Seed application 1 shows tier 1 (Wang Yu) and tier 2 (Dr. Chen) with comments; student1 can read both."],
    ], widths=[0.55, 2.0, 4.05], font_size=8.2)
    for cell in midterm_table.rows[1].cells:
        shade(cell, "FFF0C9")
    for cell in midterm_table.rows[2].cells:
        shade(cell, "E4EFFF")
    doc.add_paragraph(
        "The complete requirement-to-evidence record is in docs/change_requests.md. The dedicated check "
        "suite tools/verify_midterm.mjs returned 10/10 checks; its log is "
        "docs/verification_logs/midterm-change.log. The updated student result screenshot is Figure 11, "
        "and the colour-coded CR-6B student timeline is Figure 13. Amber identifies the CR-6A cap fields; "
        "blue and green identify the two review tiers."
    )
    add_image(doc, SHOTS / "10_student_review_trail.png", width=5.8,
              caption="Figure 13 — Student application detail: colour-coded, immutable two-tier review trail (CR-6B).")

    # ------------------------------------------------------------------
    doc.add_heading("5  Testing and Verification", level=1)
    doc.add_heading("5.1  Strategy and environment", level=2)
    doc.add_paragraph(
        "Testing combined compile/build checks, a scripted API suite, direct SQL checks during development, "
        "Excel round-trip checks, CRUD/upload checks and a headless-Chrome page check. Each script uses the "
        "seeded demo accounts and asserts both HTTP status and business state (for example, the number of "
        "review rows after a concurrent approval). The full logs are stored in docs/verification_logs/."
    )
    add_table(doc, ["Item", "Version / configuration"], [
        ["JDK / Maven", "Microsoft Build 17.0.21.1 / Apache Maven 3.9.9"],
        ["Node / npm / pnpm", "Node 24.21.0; npm 11 shim; pnpm 11.28.5"],
        ["Database", "MySQL 8.4.9 LTS on 127.0.0.1:3306"],
        ["Backend port", "8080"],
        ["Frontend", "Vite 5 dev server on 127.0.0.1:5173 for the UI check"],
    ], widths=[1.6, 5.0])

    doc.add_heading("5.2  Automated checks", level=2)
    add_table(doc, ["Check", "Command", "Result"], [
        ["Backend compile", "mvn -q -DskipTests compile", "PASS (exit 0)"],
        ["Backend package", "mvn -q -DskipTests package", "PASS; jar built"],
        ["Frontend production build", "npm run build", "PASS; Vite 5 build"],
        ["API workflow", "node tools/smoke_review.mjs", "81/81 checks passed"],
        ["Excel mixed import / wrong header", "node tools/smoke_excel.mjs", "2 success, 2 row errors; wrong header 400"],
        ["Workbook validation", "python tools/validate_excel.py", "39/39 checks passed"],
        ["Organization/rules/upload", "node tools/smoke_crud.mjs", "27/27 checks passed"],
        ["UI smoke", "node tools/ui_smoke.mjs", "9 pages; no uncaught exceptions or console errors"],
        ["Mid-term CR-6A/CR-6B", "node tools/verify_midterm.mjs", "10/10 checks passed"],
    ], widths=[1.7, 2.5, 2.4], font_size=8.7)

    doc.add_heading("5.3  Acceptance criteria mapping", level=2)
    add_table(doc, ["#", "Acceptance criterion", "Observed evidence"], [
        ["1", "Rep of class A cannot review class B even through the API", "rep1 approve/detail of class-2 application returns 403; tier-1 queue contains only class 1."],
        ["2", "Advisor sees only assigned classes; reassignment is immediate", "advisor1 queue loses class-2 rows when class 2 is removed and regains them after restore; advisor2 sees no class-1/2 rows."],
        ["3", "Duplicate award item rejected; returned one resubmits and increments version", "duplicate create 400; resubmit of application 10 becomes PENDING_L1 with version 3."],
        ["4", "Two concurrent approvals: one success, one 409, one review row", "simultaneous approvals return 200 and 409; one tier-1 APPROVE log; version 2."],
        ["5", "Reject/return without comment is a validation error", "both return HTTP 400."],
        ["6", "Recalculate after new approval updates the affected student", "result for student 12 rises by 2.00 after batch approval and recalculation."],
        ["7", "Tie broken deterministically and identically on screen/Excel", "equal final/base totals; student 7 ranks above student 9; same order in the workbook; both UI and workbook carry the tie-break note."],
        ["8", "Published term blocks submission/review/recalculation and audits attempts", "all three return 409; audit queries find SUBMIT_BLOCKED, APPROVE_BLOCKED and CALCULATE_BLOCKED; reopening works."],
        ["9", "Compile and build pass from a clean checkout", "mvn compile and npm run build both exit 0; logs are stored."],
        ["10", "Dropping DB, running 01 + 02 + migration and starting the app gives a working demo", "the final 81-check run was executed after exactly that sequence against a fresh database."],
    ], widths=[0.35, 2.6, 3.65], font_size=8.5)

    doc.add_heading("5.4  Representative test cases", level=2)
    add_table(doc, ["ID", "Scenario", "Steps", "Expected", "Actual"], [
        ["TC-01", "Cross-class review blocked", "rep1 calls POST /api/reviews/6/approve", "HTTP 403", "403; application unchanged"],
        ["TC-02", "Comment validation", "rep1 calls reject/return on application 5 with empty comment", "HTTP 400", "400 for both"],
        ["TC-03", "Point range validation", "rep1 approves application 5 with points 99 (rule max 5)", "HTTP 400", "400; no status change"],
        ["TC-04", "Duplicate and resubmission", "student1 posts rule 1 again; student2 resubmits returned application 10", "duplicate 400; resubmit 200, version++", "as expected"],
        ["TC-05", "Batch rollback", "rep1 batch-approves a class-1 row plus a class-2 tier-2 row", "403 naming failed id; valid row unchanged", "403; valid row remains PENDING_L1"],
        ["TC-06", "Concurrent approval", "two simultaneous tier-1 approvals of application 6", "one 200, one 409, one review row", "200/409; one tier-1 log"],
        ["TC-07", "Term stage gate", "advisor approves application 8 while term is OPEN", "409; audit entry", "409; audit recorded"],
        ["TC-08", "Tier-2 approval", "advisor approves in REVIEW_L1", "200, APPROVED, points frozen", "as expected"],
        ["TC-09", "Base score upsert and deduction", "advisor saves a base score; creates, reads and deletes a deduction", "200 for all", "as expected"],
        ["TC-10", "Calculation and ranking", "admin moves to REVIEW_L2 and calls calculate", "200; term CALCULATED; 8 result rows", "as expected"],
        ["TC-11", "Visibility rules", "student queries another class/major; rep queries a class-3 result", "403", "as expected"],
        ["TC-12", "Export scope", "advisor exports class 3 (not advised)", "403", "403"],
        ["TC-13", "Excel import", "import mixed valid/invalid rows; import wrong header", "row errors; whole-file header rejection", "as expected"],
        ["TC-14", "Published freeze", "submit, review and calculate on PUBLISHED term", "409 for all; audit entries", "as expected"],
        ["TC-15", "Reopen, batch and recalc", "admin reopens at REVIEW_L2; advisor batch-approves 5 and 9; calculate", "200; new points reflected in result", "as expected"],
        ["TC-16", "CR-6A binding category cap", "admin lowers Competition Awards cap to 5; reopen term 2 and recalculate", "raw 10.00, cap 5.00, capped 5.00", "as expected; seed restored"],
        ["TC-17", "CR-6B student review trail", "student1 reads application 1 and checks both review tiers", "tier 1 + tier 2 rows with reviewer, comment, timestamp", "two rows returned"],
    ], widths=[0.5, 1.45, 1.75, 1.55, 1.35], font_size=7.8)

    doc.add_heading("5.5  Limitations and environmental notes", level=2)
    add_bullets(doc, [
        "The final verification bench was MySQL 8.4.9 LTS on port 3306. Oracle's MySQL 8.0.43 installer URL was no longer available from the Oracle CDN when the environment was set up, so the current MySQL 8 LTS was installed. The schema, DECIMAL types, foreign keys, ON DUPLICATE KEY UPDATE and RANK() OVER (...) were exercised on MySQL 8.4.9; a final compatibility run on MySQL 8.0 remains a reasonable check for the exact course wording.",
        "The UI check used headless Chrome against the Vite dev server; it verified rendering, navigation and console cleanliness, not pixel-perfect cross-browser layout on every device.",
        "No real payment, notification or OCR feature is included; uploads are limited to images and PDF.",
        "Results are recalculated synchronously for all current students. This is appropriate for class-sized datasets; a university-wide asynchronous calculation would be a future extension.",
        "The file store, JWT secret and database credentials in application.yml are demo defaults and must be replaced for production.",
    ])

    # ------------------------------------------------------------------
    doc.add_heading("6  AI Usage Summary", level=1)
    doc.add_paragraph(
        "AI coding assistance was used for the initial source implementation, SQL, scripts, diagrams and "
        "documentation. The full log is in AI_USAGE_LOG.md; the table below summarizes the concrete defects "
        "that were found and fixed during verification."
    )
    add_table(doc, ["Area", "AI-generated issue", "How detected", "Fix"], [
        ["Backend compile", "ReviewService called non-existent decide; ExportService style type mismatch; BaseScoreService List<?> misuse", "mvn compile errors", "Renamed calls, added CellStyle overload/fields, removed dead list; recompiled"],
        ["Frontend build", "termStatusType imported from constants instead of format", "Vite/Rollup build error", "Corrected import; npm run build passes"],
        ["WP1 concurrency", "Fast second rep retry could be a 403 role error instead of 409", "Reasoning through acceptance test; concurrent fetch reproduction", "Scope check + explicit 409 when a rep retries a forwarded row; verified 200/409 and one log"],
        ["WP3 scoring", "Initial fill() arguments placed raw values in the wrong base/bonus breakdown fields", "Code walkthrough before first calculation", "Corrected arguments; JSON, UI and workbook agree"],
        ["WP4 export", "Student report final-score header was text", "openpyxl data_type check", "Changed to numeric cell; workbook validation added"],
        ["WP5 dashboard", "Bar chart x-axis class names truncated", "Headless-Chrome screenshot review", "Widened labels; recaptured screenshots"],
        ["Seed", "Password hash was a placeholder", "First login attempt / seed review", "Generated a real BCrypt hash and regenerated the seed"],
        ["WP1 UI", "Review table overflowed and hid Status/Submitted", "Headless-Chrome screenshot review", "Combined class into Student, removed redundant column, reduced widths"],
        ["Midterm CR-6A", "The breakdown JSON had capped values, but My Result only showed raw values and the cap, so the new requirement to show both was not visibly met", "Reviewed the midterm change document against the student UI", "Added Base (raw), Approved bonus (raw) and Capped columns plus the formula note; verified with a cap=5 recalculation"],
    ], widths=[0.9, 2.1, 1.6, 2.0], font_size=8.3)
    doc.add_paragraph(
        "The author remains responsible for every line and must be able to explain the code during the "
        "defense. The verification logs and this report are the evidence used to check the AI output; the "
        "repository does not rely on a single unverified bulk drop."
    )

    # ------------------------------------------------------------------
    doc.add_heading("7  Development Plan, Reflection and Future Work", level=1)
    doc.add_heading("7.1  Ten-day work plan and delivered outputs", level=2)
    add_table(doc, ["Stage", "Planned output", "Delivered in this repository"], [
        ["Topic selection and setup", "Scope, four-role definition, stack and repository", "README, rule/category design, seeded demo, project skeleton"],
        ["Feasibility analysis", "Database approach, file upload, Excel export", "MySQL schema with 14 tables + migration; local upload storage; EasyExcel/POI dependencies"],
        ["Requirement analysis", "Use cases, functional requirements, review and term flows", "Section 2, state diagrams, acceptance matrix"],
        ["System design", "ER diagram, API specification, UI prototypes, personal development plan", "Section 3, docs/api.md, screenshots, this plan"],
        ["Implementation", "Auth and organization, applications, two-tier review, base/deduction, scoring/ranking, export, dashboard", "All backend services/controllers, Vue pages, ECharts dashboard"],
        ["Mid-term change", "Review CR-6A and CR-6B; adjust the student page and tests", "Raw/capped breakdown columns; CR-6B trail verification; docs/change_requests.md; 10-check midterm suite"],
        ["Software testing", "Functional, permission and state-transition testing; edge cases", "81 API checks, 39 workbook checks, 27 CRUD/upload checks, UI smoke"],
        ["Defense preparation", "Report, slides, demo data and demo script", "Project_Report.docx, Presentation.pptx, demo accounts and sample exports"],
    ], widths=[1.25, 2.2, 3.15], font_size=8.5)
    doc.add_paragraph(
        "Personal learning goals for this project were: to design a normalized schema with real foreign keys "
        "and window functions; to apply a service-layer data-scope pattern consistently; to implement "
        "optimistic locking and transactional batch behavior; to integrate EasyExcel import and POI export; "
        "and to build a role-aware Vue 3/Element Plus interface with ECharts. Each goal is represented by a "
        "feature and a test in this repository."
    )

    doc.add_heading("7.2  Reflection", level=2)
    doc.add_paragraph(
        "The most valuable design decision was to make the class scope a service rather than a set of ad-hoc "
        "checks. Once DataScopeService was the only way to read class or student scope, the queue, base "
        "scores, deductions, results, exports and statistics all inherited the same behavior, and the "
        "reassignment test passed immediately. The second valuable decision was to store the breakdown JSON "
        "alongside the totals. It allowed My Result, the report and the workbook to show the same numbers "
        "without recomputing differently in three places."
    )
    doc.add_paragraph(
        "The most subtle issue was the concurrency response. A class representative's second approval request "
        "can arrive after the first has already forwarded the row to PENDING_L2; without an explicit conflict "
        "path, the role check would return 403 instead of the required 409. The fix was to treat a "
        "representative retrying a forwarded row as an already-processed conflict, after checking scope. "
        "This is a reminder that the acceptance criteria test behavior at the API boundary, not just the SQL "
        "WHERE clause."
    )

    doc.add_heading("7.3  Future work", level=2)
    add_bullets(doc, [
        "Notification and email/webhook events when an application is returned, approved or published.",
        "Scheduled or asynchronous recalculation for very large cohorts, with progress reporting.",
        "Configurable review escalation beyond tier 2 (for example a committee or scholarship panel).",
        "Audit-log search by user/module/action and export of the audit trail.",
        "Richer evidence preview (inline PDF viewer, image OCR for student-number extraction).",
        "Internationalisation and a Chinese UI; the current user-facing text is English as requested.",
        "Docker Compose or a packaged setup script to make MySQL 8 provisioning one command.",
    ])

    # ------------------------------------------------------------------
    doc.add_heading("8  Conclusion", level=1)
    doc.add_paragraph(
        "The Student Comprehensive Evaluation & Conduct Credit Management System is complete for the "
        "specified scope. It demonstrates a full software engineering lifecycle: role-specific requirements, "
        "a normalized schema, a transactional two-tier review workflow, database-driven scoring, deterministic "
        "ranking, Excel import/export, a statistical dashboard, an audit trail, a Vue 3 interface and a "
        "reproducible verification record. The implementation exercises the brief's hard requirements—data "
        "isolation by class, comment validation, duplicate prevention, optimistic locking, term-stage gating, "
        "published-term freezing, tie-break determinism and export/ranking consistency—and the evidence is "
        "available in the repository."
    )

    # ------------------------------------------------------------------
    doc.add_heading("References", level=1)
    refs = [
        "Spring Boot Reference Documentation — https://docs.spring.io/spring-boot/docs/3.2.x/reference/html/",
        "MyBatis-Plus documentation — https://baomidou.com/",
        "MySQL 8.0 Reference Manual: Window Functions — https://dev.mysql.com/doc/refman/8.0/en/window-functions.html",
        "Vue 3 documentation — https://vuejs.org/",
        "Element Plus documentation — https://element-plus.org/",
        "Apache ECharts — https://echarts.apache.org/",
        "EasyExcel — https://easyexcel.opensource.alibaba.com/",
        "Apache POI — https://poi.apache.org/",
        "JJWT — https://github.com/jwtk/jjwt",
    ]
    for ref in refs:
        p = doc.add_paragraph(ref)
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.space_after = Pt(3)
        for run in p.runs:
            run.font.size = Pt(9)

    # ------------------------------------------------------------------
    doc.add_heading("Appendix A  Demo Accounts", level=1)
    add_table(doc, ["Username", "Role", "Class / assignment"], [
        ["admin", "ADMIN", "All data"],
        ["advisor1", "ADVISOR", "Computer Science 2401, Computer Science 2402"],
        ["advisor2", "ADVISOR", "Software Engineering 2401"],
        ["rep1 / rep2 / rep3", "REP", "CS 2401 / CS 2402 / SE 2401"],
        ["student1 … student4", "STUDENT", "Computer Science 2401"],
        ["student5, student6", "STUDENT", "Computer Science 2402"],
        ["student7, student8", "STUDENT", "Software Engineering 2401"],
    ], widths=[1.8, 1.2, 3.6])
    doc.add_paragraph("All demo accounts use password 123456. The seeded current term is 2026-2027-1 (OPEN); 2025-2026-2 is PUBLISHED with results.")

    doc.add_heading("Appendix B  API Summary", level=1)
    add_table(doc, ["Domain", "Endpoints"], [
        ["Auth", "POST /api/auth/login; GET /api/auth/me"],
        ["Organization", "/api/majors; /api/classes; /api/classes/{id}/students; /api/users"],
        ["Setup", "/api/terms; /api/terms/{id}/status; /api/categories; /api/rules"],
        ["Student applications", "GET/POST /api/applications; GET /api/applications/my; GET /api/applications/{id}; POST /api/applications/{id}/resubmit; POST /api/files/upload"],
        ["Review", "GET /api/reviews/queue; GET /api/reviews/stats; POST /api/reviews/{id}/approve|reject|return; POST /api/reviews/batch-approve"],
        ["Base scores / deductions", "GET/POST /api/base-scores; GET /api/base-scores/template; POST /api/base-scores/import; GET/POST /api/deductions; DELETE /api/deductions/{id}"],
        ["Results / export", "POST /api/results/calculate; GET /api/results/ranking; GET /api/results/me; GET /api/results/{studentId}; GET /api/export/ranking; GET /api/export/student/{studentId}"],
        ["Statistics / audit", "GET /api/stats/overview; GET /api/audit-logs"],
    ], widths=[1.45, 5.15], font_size=8.7)
    doc.add_paragraph("The full request/response details, status codes, validation rules and curl examples are in docs/api.md.")

    doc.add_heading("Appendix C  Verification Artifacts and Evidence", level=1)
    add_bullets(doc, [
        "docs/verification.md — environment, commands, acceptance mapping and limitations.",
        "docs/change_requests.md — CR-6A and CR-6B requirement-to-evidence record.",
        "docs/verification_logs/midterm-change.log — 10/10 CR-6A/CR-6B checks.",
        "docs/verification_logs/midterm-cap-binding.log — cap lowered to 5; raw 10.00, capped 5.00.",
        "docs/verification_logs/smoke-review.log — 81 API checks.",
        "docs/verification_logs/smoke-excel.log — mixed import and wrong-header rejection.",
        "docs/verification_logs/excel-validate.log — 39 workbook checks.",
        "docs/verification_logs/smoke-crud.log — 27 CRUD/upload checks.",
        "docs/verification_logs/ui-smoke.log — headless-Chrome page run with no console errors.",
        "docs/verification_logs/midterm-highlight.log — frontend build, colour/DOM checks and midterm checks for the highlight pass.",
        "docs/verification_logs/backend-compile-final.log — Maven compile exit 0.",
        "docs/verification_logs/frontend-npm-build.log — npm run build output.",
        "docs/screenshots/ — ten UI captures (the nine-page smoke run plus the CR-6B review-trail capture).",
        "docs/samples/ — sample ranking workbook, student report and base-score template.",
        "docs/diagrams/ — architecture, ER, application and term state, review sequence.",
    ])

    doc.save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    build()
