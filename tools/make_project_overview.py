#!/usr/bin/env python3
"""Generate docs/Project_Overview.docx, a concise defense handout for the project."""
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor, Mm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from make_report import (  # noqa: E402
    BLUE,
    DOCS,
    DIAGRAMS,
    GREY,
    NAVY,
    ROOT,
    SHOTS,
    add_bullets,
    add_caption,
    add_image,
    add_num_pages_field,
    add_page_field,
    add_table,
    set_cell_text,
    setup_styles,
    shade,
)

OUT = DOCS / "Project_Overview.docx"
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT = RGBColor(0xDB, 0xE7, 0xFF)
BODY = RGBColor(0x1F, 0x2A, 0x44)


def add_callout(doc, title, lines, fill="EEF4FF", title_color=BLUE):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    cant_split.set(qn("w:val"), "true")
    tr_pr.append(cant_split)
    cell = table.rows[0].cells[0]
    cell.width = Inches(6.35)
    shade(cell, fill)
    first = cell.paragraphs[0]
    first.paragraph_format.space_before = Pt(8)
    first.paragraph_format.space_after = Pt(3)
    run = first.add_run(title)
    run.bold = True
    run.font.size = Pt(10.5)
    run.font.color.rgb = title_color
    for line in lines:
        p = cell.add_paragraph()
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(line)
        r.font.size = Pt(9.5)
        r.font.color.rgb = BODY
    cell.paragraphs[-1].paragraph_format.space_after = Pt(8)
    doc.add_paragraph()


def add_band(doc, text):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.rows[0].cells[0]
    shade(cell, "16233F")
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(7)
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(8.5)
    run.font.color.rgb = LIGHT


def setup_document():
    doc = Document()
    setup_styles(doc)
    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)
    section.different_first_page_header_footer = True

    header = section.header.paragraphs[0]
    header.text = "Student Comprehensive Evaluation & Conduct Credit Management System"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for run in header.runs:
        run.font.size = Pt(7.5)
        run.font.color.rgb = GREY

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = footer.add_run("Project Overview  ·  Page ")
    r.font.size = Pt(8)
    r.font.color.rgb = GREY
    add_page_field(footer)
    r = footer.add_run(" of ")
    r.font.size = Pt(8)
    r.font.color.rgb = GREY
    add_num_pages_field(footer)
    for run in footer.runs:
        run.font.size = Pt(8)
        run.font.color.rgb = GREY

    doc.core_properties.title = (
        "Student Comprehensive Evaluation & Conduct Credit Management System — Project Overview"
    )
    doc.core_properties.author = "Anima"
    doc.core_properties.subject = "Concise project overview for the final defense"
    return doc


def add_cover(doc):
    doc.add_paragraph()
    add_band(doc, "SOFTWARE PROJECT TRAINING  ·  FINAL DEFENSE HANDOUT")
    doc.add_paragraph()

    p = doc.add_paragraph()
    run = p.add_run("Student Comprehensive Evaluation &\nConduct Credit Management System")
    run.font.size = Pt(25)
    run.font.bold = True
    run.font.color.rgb = NAVY
    p.paragraph_format.space_after = Pt(8)

    p = doc.add_paragraph()
    run = p.add_run("Project Overview")
    run.font.size = Pt(20)
    run.font.color.rgb = BLUE
    p.paragraph_format.space_after = Pt(4)

    p = doc.add_paragraph()
    run = p.add_run(
        "Four roles  ·  two-tier review  ·  database-driven scoring  ·  deterministic ranking  ·  Excel reporting"
    )
    run.font.size = Pt(10.5)
    run.font.color.rgb = GREY
    p.paragraph_format.space_after = Pt(14)

    add_image(doc, SHOTS / "02_admin_dashboard.png", width=6.25, caption=None)

    p = doc.add_paragraph()
    run = p.add_run(
        "A concise reference for what the system is, who uses it, how it works, and what was verified. "
        "The full design and evidence are in the project report."
    )
    run.font.size = Pt(9.5)
    run.font.color.rgb = GREY
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(10)

    add_table(
        doc,
        ["Item", "Detail"],
        [
            ("Prepared by", "Anima"),
            ("Date", "24 December 2026"),
            ("Document version", "1.0"),
            ("Course", "Software Project Training — 10-Day Intensive Individual Project (2 Weeks)"),
            ("Tech stack", "Spring Boot 3.2.5 · MyBatis-Plus 3.5.7 · MySQL 8 · Vue 3 · Vite 5 · Element Plus · ECharts"),
        ],
        widths=[1.25, 5.15],
        font_size=9,
    )
    doc.add_page_break()


def add_what_is_it(doc):
    doc.add_heading("What is it?", level=1)
    doc.add_paragraph(
        "It is a full-stack system for managing the comprehensive evaluation and conduct-credit process "
        "at a university. Students submit bonus-point claims with evidence; the class representative "
        "reviews first; the advisor reviews second and can confirm or overturn the first decision; the "
        "system then calculates a weighted, capped score, ranks students inside their class and their "
        "major, and exports class rankings and individual reports to Excel."
    )
    doc.add_paragraph(
        "The work is not only CRUD. The difficult parts are keeping one permission rule everywhere, "
        "letting exactly one reviewer win a race, freezing published results, and making the database, "
        "the screen and the workbook agree on every number."
    )

    add_callout(
        doc,
        "In one sentence",
        [
            "A four-role, auditable bonus-point workflow whose numbers are configured in MySQL, "
            "calculated once, stored with their breakdown, and exported from the same values."
        ],
    )

    doc.add_heading("Who uses it", level=2)
    add_table(
        doc,
        ["Role", "What they can do", "Data scope"],
        [
            ("Student", "Submit applications with evidence, resubmit returned ones, view own result, own class ranking and own report.", "Own applications and own result only"),
            ("Class representative (REP)", "Tier-1 review: approve, reject or return applications for the class.", "Own class only"),
            ("Advisor", "Tier-2 review, base scores, deductions, ranking, statistics and exports.", "Advised classes only"),
            ("Administrator", "All features: accounts, organization, terms, categories, rules, audit logs and administration.", "All classes"),
        ],
        widths=[1.35, 3.45, 1.55],
        font_size=8.8,
    )

    doc.add_heading("The problem it replaces", level=2)
    add_bullets(
        doc,
        [
            "Evidence and approvals spread across chat messages, forms and spreadsheets are hard to verify.",
            "The same award item can be submitted twice, and returned work loses its previous review history.",
            "Scores and ranks drift between the working file and the published report.",
            "A published term needs to be frozen, yet corrections must be possible and auditable.",
            "A student or reviewer must never see another class's data, even with a valid token.",
        ],
    )

    doc.add_heading("Three choices that carry the design", level=2)
    add_callout(
        doc,
        "What makes it more than a CRUD application",
        [
            "Scope is a service, not a set of ad-hoc checks: every workflow calls DataScopeService.",
            "A winning review is decided by a conditional update on status and version, not by a UI button state.",
            "Numbers are stored once with their breakdown, so the screen, report and workbook cannot drift apart.",
        ],
    )
    doc.add_page_break()


def add_architecture(doc):
    doc.add_heading("How it works", level=1)
    add_image(doc, DIAGRAMS / "architecture.png", width=6.35, caption="Architecture: Vue 3 front end, Spring Boot API, MySQL 8.")

    doc.add_heading("One request, three gates", level=2)
    doc.add_paragraph(
        "Every protected request passes the same sequence before business code runs. The role is not "
        "trusted from the request body, and it is not trusted forever from the token: it is read again "
        "from sys_user on each request."
    )
    add_table(
        doc,
        ["Gate", "Where it lives", "What it guarantees"],
        [
            ("1 · Authentication", "AuthInterceptor + JWT", "A valid, active account; the current role and status are reloaded from MySQL; an old token cannot keep removed privileges."),
            ("2 · Role", "@RequireRole", "Only the roles allowed by the endpoint can enter; violations return JSON 401/403."),
            ("3 · Data scope", "DataScopeService", "The same class/student visibility rule for queues, review, results, base scores, deductions, exports and statistics."),
        ],
        widths=[1.15, 1.55, 3.65],
        font_size=8.9,
    )
    add_callout(
        doc,
        "Why this matters",
        [
            "The acceptance tests attack the API directly, not only the UI. The reviewer's class scope is enforced "
            "by the service and by the SQL filter, so hiding a menu item is not treated as security."
        ],
    )

    doc.add_heading("After the gates", level=2)
    add_bullets(
        doc,
        [
            "Controllers are thin: role annotation, request binding and an R<T> response.",
            "Services own the business rules, transactions and audit entries.",
            "MyBatis-Plus and mapper XML keep the hot filters and ranking queries close to the SQL they run.",
            "Every state-changing path writes an audit entry; blocked attempts are logged with the reason.",
        ],
    )


def add_workflow(doc):
    doc.add_heading("From a claim to a locked result", level=1)
    doc.add_paragraph(
        "The application lifecycle has two review tiers. Each decision is a conditional update on the "
        "application row: the SQL WHERE clause includes both the expected status and the optimistic "
        "version. A losing concurrent request changes zero rows and receives HTTP 409."
    )
    add_image(doc, DIAGRAMS / "review_sequence.png", width=6.0, caption="Two-tier review: tier-1 recommendation, tier-2 final decision, append-only review log and audit trail.")

    doc.add_heading("Scoring and ranking", level=2)
    add_callout(
        doc,
        "The calculation",
        [
            "For each BASE or BONUS category: capped = min(raw sum, category cap); contribution = capped × category weight.",
            "Final score = BASE total + BONUS total − DEDUCTION total, floored at 0 and rounded HALF_UP to two decimal places.",
            "Class and major ranks use RANK() with a deterministic tie-break: final score DESC, base total DESC, student ID ASC.",
        ],
    )
    doc.add_paragraph(
        "The per-category breakdown is stored with the result as JSON, so the student page, the report and "
        "the workbook read the same values instead of recomputing them in three places."
    )

    doc.add_heading("Term lifecycle", level=2)
    add_table(
        doc,
        ["Status", "Meaning"],
        [
            ("OPEN", "Students can submit; tier-1 review is allowed."),
            ("REVIEW_L1", "Tier-1 review is active; tier-2 becomes available."),
            ("REVIEW_L2", "Tier-2 review and result calculation are available."),
            ("CALCULATED", "Entered only by result calculation; results and ranking are stored; the term can be published."),
            ("PUBLISHED", "Frozen for submission, review and recalculation; corrections must reopen and are audited."),
            ("ARCHIVED", "Terminal state."),
        ],
        widths=[1.1, 5.25],
        font_size=8.7,
    )


def add_built(doc):
    doc.add_heading("What was built", level=1)
    doc.add_paragraph(
        "All five work packages from the brief are implemented, plus the cross-cutting organization, "
        "security, audit and mid-term change work."
    )
    add_table(
        doc,
        ["Area", "Delivered"],
        [
            ("WP1 · Two-tier review", "One queue per tier; scoped review; optimistic lock; batch approve is all-or-nothing; tier-1 decision visible in the tier-2 drawer; append-only review log."),
            ("WP2 · Base data", "Base-score grid and upsert, deductions, Excel template download and import. Wrong header rejects the file; bad rows are reported by Excel row and do not become 500s."),
            ("WP3 · Scoring", "Database-driven categories, caps and weights; stored breakdown; class and major ranking with deterministic ties."),
            ("WP4 · Excel", "Styled class-ranking workbook and individual student report; numeric cells; stable filenames; values reconcile with the screen."),
            ("WP5 · Dashboard", "Scoped ECharts statistics: bar, donut and funnel views over the visible data."),
            ("Cross-cutting", "Four-role accounts and organization administration, database-driven term transitions, audit log, file uploads, and the mid-term CR-6A/CR-6B work."),
        ],
        widths=[1.35, 5.0],
        font_size=8.8,
    )

    doc.add_heading("Mid-term changes", level=2)
    add_callout(
        doc,
        "CR-6A · Category point cap",
        [
            "Caps are read from evaluation_category.max_score and enforced for BASE and BONUS categories. "
            "My Result now shows the raw total, the cap and the capped value. A binding test lowered the "
            "Competition Awards cap to 5, recalculated, and observed raw 10.00 → cap 5.00 → capped 5.00."
        ],
    )
    add_callout(
        doc,
        "CR-6B · Immutable review trail",
        [
            "Each tier-1 and tier-2 decision is a new application_review_log row with reviewer, tier, action, "
            "points, comment and timestamp. The student application detail shows the full chronological timeline, "
            "including both decisions and returned/resubmitted history."
        ],
    )
    doc.add_paragraph(
        "No schema migration was needed for the mid-term changes: max_score and the append-only review table "
        "were already in the initial schema; the visible breakdown and verified timeline completed the requirement."
    )


def add_verified(doc):
    doc.add_heading("Verified, reproducible, and ready to demo", level=1)
    add_table(
        doc,
        ["Evidence", "Result"],
        [
            ("API workflow suite", "81 / 81 checks passed"),
            ("Excel validation", "39 / 39 checks passed"),
            ("CRUD and upload suite", "27 / 27 checks passed"),
            ("UI pages", "9 pages, no uncaught exceptions or console errors"),
            ("Mid-term changes", "10 / 10 checks passed"),
            ("Builds", "Maven compile and Vite production build both pass"),
        ],
        widths=[2.3, 4.05],
        font_size=9,
    )

    doc.add_heading("Edge cases actually exercised", level=2)
    add_bullets(
        doc,
        [
            "A class representative gets 403 for a class-2 application; the queue exposes only class 1.",
            "Two simultaneous tier-1 approvals: exactly one 200, one 409 and one review row.",
            "A tier-2 approval while the term is OPEN returns 409; it succeeds after the term reaches REVIEW_L1.",
            "A duplicate (student, term, rule) is rejected; a returned application can be resubmitted and its version increments.",
            "After the term is PUBLISHED, submission, review and recalculation return 409 and the blocked attempts appear in the audit log.",
            "The class ranking has a tie on final score and base total; the student-ID tie-break is the same on screen and in Excel.",
        ],
    )

    doc.add_heading("Run the demo", level=2)
    doc.add_paragraph(
        "From the repository, use the VS Code task “Project: Run all services” to start MySQL 8.4, Spring Boot on "
        "port 8080 and the Vite UI on 5173. Use “Defense: Reset demo data and open app” to restore the seed and "
        "open the login page. The quick-start instructions are in README.md."
    )
    add_table(
        doc,
        ["Account", "Password", "Role"],
        [
            ("admin", "123456", "Administrator"),
            ("rep1", "123456", "Class representative — Computer Science 2401"),
            ("advisor1", "123456", "Advisor — Computer Science 2401 and 2402"),
            ("student1", "123456", "Student — Li Wei, Computer Science 2401"),
        ],
        widths=[1.35, 1.2, 3.8],
        font_size=9,
    )

    doc.add_heading("Repository and companion documents", level=2)
    doc.add_paragraph(
        "Source: backend/ (Spring Boot 3.2.5), frontend/ (Vue 3 + Vite 5 + Element Plus) and sql/ "
        "(01_schema.sql, 02_seed.sql, 03_migration_review_workflow.sql). Documentation and evidence: "
        "docs/Project_Report.pdf, docs/Presentation.pdf, docs/Defense_Guide.pdf, docs/verification.md, "
        "docs/change_requests.md. Environment used for final verification: JDK 17.0.21, Maven 3.9.9, Node 24.21 "
        "and MySQL 8.4.9 LTS."
    )
    add_callout(
        doc,
        "Project in one line",
        [
            "A database-driven evaluation workflow with two review tiers, centralized data scope and immutable "
            "evidence, built and verified end to end."
        ],
    )


def build():
    doc = setup_document()
    add_cover(doc)
    add_what_is_it(doc)
    add_architecture(doc)
    add_workflow(doc)
    add_built(doc)
    add_verified(doc)
    doc.save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    build()
