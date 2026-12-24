#!/usr/bin/env python3
"""Generate docs/Defense_Guide.docx, a private rehearsal workbook for the final defense."""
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
    GREY,
    NAVY,
    add_bullets,
    add_code,
    add_num_pages_field,
    add_page_field,
    add_table,
    set_cell_text,
    setup_styles,
    shade,
)

OUT = DOCS / "Defense_Guide.docx"
BODY = RGBColor(0x1F, 0x2A, 0x44)
LIGHT = RGBColor(0xDB, 0xE7, 0xFF)
AMBER = RGBColor(0xC9, 0x7A, 0x00)


def add_callout(doc, title, lines, fill="EEF4FF", title_color=BLUE, font_size=9.6):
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
    run.font.size = Pt(10.2)
    run.font.color.rgb = title_color
    for line in lines:
        p = cell.add_paragraph()
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(line)
        r.font.size = Pt(font_size)
        r.font.color.rgb = BODY
    cell.paragraphs[-1].paragraph_format.space_after = Pt(8)
    doc.add_paragraph()


def add_safe_table(doc, headers, rows, widths=None, font_size=8.8):
    table = add_table(doc, headers, rows, widths=widths, font_size=font_size)
    for row in table.rows:
        tr_pr = row._tr.get_or_add_trPr()
        cant_split = OxmlElement("w:cantSplit")
        cant_split.set(qn("w:val"), "true")
        tr_pr.append(cant_split)
    return table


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


def add_qa(doc, number, question, answer):
    q = doc.add_paragraph()
    q.paragraph_format.space_before = Pt(5)
    q.paragraph_format.space_after = Pt(1)
    q.paragraph_format.keep_with_next = True
    r = q.add_run(f"Q{number}.  {question}")
    r.bold = True
    r.font.size = Pt(9.8)
    r.font.color.rgb = NAVY
    a = doc.add_paragraph()
    a.paragraph_format.left_indent = Inches(0.12)
    a.paragraph_format.space_after = Pt(6)
    r = a.add_run(answer)
    r.font.size = Pt(9.6)
    r.font.color.rgb = BODY


def setup_document():
    doc = Document()
    setup_styles(doc)
    normal = doc.styles["Normal"]
    normal.font.size = Pt(10)
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.08

    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.62)
    section.left_margin = Inches(0.82)
    section.right_margin = Inches(0.82)
    section.different_first_page_header_footer = True

    header = section.header.paragraphs[0]
    header.text = "Defense preparation (internal)  ·  Student Comprehensive Evaluation System"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for run in header.runs:
        run.font.size = Pt(7.2)
        run.font.color.rgb = GREY

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = footer.add_run("Defense Guide  ·  Page ")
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
        "Defense Guide — Student Comprehensive Evaluation & Conduct Credit Management System"
    )
    doc.core_properties.author = "Anima"
    doc.core_properties.subject = "Private rehearsal and Q&A guide for the final defense"
    return doc


def add_cover(doc):
    doc.add_paragraph()
    add_band(doc, "SOFTWARE PROJECT TRAINING  ·  FINAL DEFENSE")
    doc.add_paragraph()

    p = doc.add_paragraph()
    run = p.add_run("Defense Guide")
    run.font.size = Pt(34)
    run.font.bold = True
    run.font.color.rgb = NAVY
    p.paragraph_format.space_after = Pt(4)

    p = doc.add_paragraph()
    run = p.add_run("What to say, what to show, and the questions they will ask")
    run.font.size = Pt(16)
    run.font.color.rgb = BLUE
    p.paragraph_format.space_after = Pt(16)

    p = doc.add_paragraph()
    run = p.add_run("Student Comprehensive Evaluation &\nConduct Credit Management System")
    run.font.size = Pt(18)
    run.font.bold = True
    run.font.color.rgb = NAVY
    p.paragraph_format.space_after = Pt(16)

    add_callout(
        doc,
        "Defense format",
        [
            "Live system demonstration: 3–5 minutes.  Code walkthrough and Q&A: 2–3 minutes.  Optional live micro-modification.",
            "The instructor may open random files or ask you to make a small change. Aim to sound like the owner of the design, not someone reciting slides.",
        ],
    )

    add_callout(
        doc,
        "Private preparation copy",
        [
            "This is a rehearsal workbook for your own use. Do not submit it as part of the report. "
            "Every claim in it is tied to the repository, the running system or docs/verification.md."
        ],
        fill="FFF5DF",
        title_color=AMBER,
    )

    add_safe_table(
        doc,
        ["Item", "Detail"],
        [
            ("Prepared for", "Anima"),
            ("Date", "24 December 2026"),
            ("Companion files", "docs/Project_Overview.pdf  ·  docs/Project_Report.pdf  ·  docs/Presentation.pdf"),
            ("Demo reset", "VS Code task: “Defense: Reset demo data and open app”"),
            ("Evidence", "docs/verification_logs/  ·  docs/verification.md  ·  docs/change_requests.md"),
        ],
        widths=[1.25, 5.15],
        font_size=9,
    )
    doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run(
        "The examiner is not testing memory. They are testing whether you understand the invariants, "
        "can read your own code, and can change it safely."
    )
    run.italic = True
    run.font.size = Pt(9.5)
    run.font.color.rgb = GREY
    doc.add_page_break()


def add_how_to_use(doc):
    doc.add_heading("How to use this guide", level=1)
    doc.add_paragraph(
        "This is a rehearsal tool, not a script. The goal is to sound like someone who knows why the code "
        "is shaped this way — and who can find the exact file when challenged."
    )
    add_bullets(
        doc,
        [
            "Read the 60-second opening aloud twice, then say it in your own words without looking.",
            "Rehearse the four-account demo with the reset task. Time it. A 3-minute demo that works beats a 6-minute demo that drifts.",
            "Open the key files in VS Code before the defense: AuthInterceptor.java, DataScopeService.java, ReviewService.java, ResultService.java and StudentTermResultMapper.xml.",
            "Read the honest-answers section before the Q&A. If you do not know something, say so and open the file.",
            "Only claim the opening and Q&A as your own after you have read the key files and run the reset. The scripts are models, not permission to bluff.",
            "Leave the Q&A section open on a second screen if you need prompts. Never read an answer word-for-word while the examiner is watching.",
        ],
    )

    doc.add_heading("The 60-second opening", level=2)
    add_callout(
        doc,
        "Say this — then make it your own",
        [
            "“My project is a Student Comprehensive Evaluation and Conduct Credit Management System. It replaces a "
            "spreadsheet-and-chat process with an auditable four-role workflow. A student submits a bonus-point claim "
            "with evidence; the class representative reviews it at tier 1; the advisor reviews it at tier 2 and can "
            "confirm or overturn the first decision. The system then calculates a weighted, capped score, ranks "
            "students in their class and major, and exports the class ranking and individual reports to Excel.",
            "I built it with Spring Boot 3.2 and MySQL 8 on the backend and Vue 3 with Element Plus on the front end. "
            "All five work packages are implemented. The invariants I would highlight are server-side data scope, one "
            "winning approval under concurrency, one stored breakdown for the screen and Excel, and a published term "
            "that is frozen and audited. I verified it with 81 API checks, 39 Excel checks, 27 CRUD and upload checks, "
            "a nine-page UI run and ten midterm checks.”",
        ],
    )

    p = doc.add_paragraph()
    r = p.add_run("If they ask for the short version: ")
    r.bold = True
    r.font.size = Pt(9.6)
    r.font.color.rgb = NAVY
    r = p.add_run(
        "“It is a four-role evaluation workflow: student claim → tier-1 review → tier-2 review → score, rank and "
        "export. The hard parts are permissions, concurrency and consistent numbers; I enforced them server-side and "
        "verified 81 API, 39 Excel, 27 CRUD and 9 UI checks.”"
    )
    r.font.size = Pt(9.6)

    doc.add_heading("Core facts to know cold", level=2)
    add_safe_table(
        doc,
        ["Topic", "Answer"],
        [
            ("Stack", "Spring Boot 3.2.5, Java 17, MyBatis-Plus 3.5.7, MySQL 8, JJWT 0.12.5, EasyExcel 3.3.4; Vue 3, Vite 5, Element Plus, Pinia, ECharts."),
            ("Roles", "STUDENT, REP (class representative), ADVISOR, ADMIN."),
            ("Database", "14 core tables plus the term_status_transition table; InnoDB, foreign keys, DECIMAL scores, append-only review log."),
            ("Review flow", "PENDING_L1 → PENDING_L2 → APPROVED; REJECTED_L1/L2 and RETURNED_L1/L2 are possible; every decision appends a review-log row."),
            ("Term states", "OPEN, REVIEW_L1, REVIEW_L2, CALCULATED, PUBLISHED, ARCHIVED. Allowed transitions come from MySQL."),
            ("Score", "capped = min(raw, cap); contribution = capped × weight; final = BASE + BONUS − DEDUCTIONS, floored at 0 and rounded HALF_UP to 2 decimals."),
            ("Verification", "81 API checks · 39 Excel checks · 27 CRUD/upload checks · 9 UI pages · 10 midterm checks. Final bench: MySQL 8.4.9 LTS."),
            ("Demo state", "2026-2027-1 is OPEN; 2025-2026-2 is PUBLISHED with 8 result rows. 14 users, 12 applications."),
            ("Demo accounts", "admin, rep1 (Wang Yu), advisor1 (Dr. Chen), student1 (Li Wei) — password 123456."),
        ],
        widths=[1.2, 5.2],
        font_size=8.5,
    )

    add_callout(
        doc,
        "Five sentences to take into the room",
        [
            "1. Data scope is server-side and lives in one service — the UI is not the security boundary.",
            "2. A review wins through a conditional update on status and version; the losing request gets 409.",
            "3. Scoring is configured in MySQL, and the breakdown is stored with the result for consistency.",
            "4. A published term is frozen; blocked actions are audited.",
            "5. The midterm changes are visible: raw/capped breakdown and an immutable two-tier timeline.",
        ],
    )

    add_callout(
        doc,
        "What the examiner is scoring",
        [
            "The course rubric gives 30% to live defense and code mastery: clear system logic, database design, "
            "security and edge cases, plus the ability to debug or make a minor live change. A wrong detail is not "
            "fatal; confidently claiming something that is not true is much worse.",
        ],
        fill="FFF5DF",
        title_color=AMBER,
    )



def add_run_sheet(doc):
    doc.add_heading("The 5-minute run sheet", level=1)
    doc.add_paragraph(
        "This plan spends 5 minutes before Q&A: about 1 minute 35 seconds of framing, a 3-minute live demo, "
        "and a short close. If you are given the full 8 minutes, extend the demo with the optional calculate/export "
        "steps; if you are cut to 5 minutes total, shorten the framing and jump to the demo earlier."
    )
    add_safe_table(
        doc,
        ["Time", "What you show / say", "Slides"],
        [
            ("0:00–0:25", "Opening: the problem, four roles, one auditable workflow. Use the first paragraph of the 60-second opening.", "1–2"),
            ("0:25–0:50", "Architecture: one request passes JWT → role → DataScope; business rules live in services; MySQL is the source of truth.", "3, 12"),
            ("0:50–1:15", "Two-tier review: status + version in the WHERE clause; one 200 and one 409; exactly one review log. PUBLISHED terms are frozen.", "5"),
            ("1:15–1:35", "Scoring: min(raw, cap) × weight; the breakdown is stored with the result; ranks use a deterministic tie-break.", "6"),
            ("1:35–4:35", "Live demo: use the golden path below, with the four browser profiles pre-logged in.", "15"),
            ("4:35–5:00", "Close: the evidence numbers, the midterm changes, then stop. Do not keep talking over the Q&A.", "11, 14"),
            ("5:00–8:00", "Code walkthrough and Q&A. Let the examiner choose the file or the edge case.", "—"),
        ],
        widths=[0.85, 4.75, 0.8],
        font_size=8.6,
    )

    add_callout(
        doc,
        "Do not try to show all 15 slides",
        [
            "The deck is 15 slides because it doubles as a handout. In the room, use slides 1–3 and 5–6 for framing, "
            "slide 12 for the security summary, slides 14–15 for midterm + demo, and slide 11 for evidence. "
            "Slides 4, 7–10 and 13 are backup answers if the examiner asks for the data model, screenshots, Excel, "
            "dashboard or AI details.",
        ],
    )

    doc.add_heading("Slide cue card", level=2)
    add_safe_table(
        doc,
        ["#", "Slide topic", "One sentence if it is open"],
        [
            ("1", "Title", "A four-role evaluation workflow with a two-tier review."),
            ("2", "At a glance: problem / approach / outcome", "It replaces fragmented spreadsheet review with one auditable, database-driven process."),
            ("3", "Architecture", "JWT, role and data scope are checked before any business method runs."),
            ("4", "Data model", "14 core tables plus a transition table; results keep a JSON breakdown."),
            ("5", "Two-tier review", "The row is updated only if the expected status and version still match."),
            ("6", "Scoring", "Caps and weights come from MySQL; the stored breakdown feeds the screen and Excel."),
            ("7", "Dashboard", "ECharts views are scoped to the visible classes; no cross-class leakage."),
            ("8", "Review queue / tier-2 drawer", "The advisor sees the tier-1 decision; the queue itself is tier- and scope-filtered."),
            ("9", "Student result / base data", "The student sees raw and capped values; the base grid and import back the calculation."),
            ("10", "Excel export / import", "Both directions are validated; the export comes from the stored results."),
            ("11", "Verification", "81 API, 39 Excel, 27 CRUD/upload, 9 UI pages, 10 midterm checks; builds pass."),
            ("12", "Security and edge cases", "401 identity, 403 role/scope, 400 validation, 409 state/concurrency."),
            ("13", "AI usage", "AI drafted, I reviewed, compiled, exercised and corrected it; the defects are in the log."),
            ("14", "Midterm CR-6A / CR-6B", "The raw/capped display was completed and the immutable two-tier timeline was verified."),
            ("15", "Live demo flow", "Four accounts and one chain: claim, review, decide, calculate, inspect."),
        ],
        widths=[0.35, 1.65, 4.35],
        font_size=8.4,
    )



def add_demo(doc):
    doc.add_heading("Live demo: the golden path", level=1)
    doc.add_paragraph(
        "The demo must be live, not a recording. The sequence below starts from the shipped seed and ends with a "
        "calculated term, a student result, the review timeline and an exported ranking. With four pre-logged-in "
        "browser profiles it takes roughly 3 minutes; with one browser and logout/login it takes longer."
    )

    doc.add_heading("Before you start", level=2)
    add_bullets(
        doc,
        [
            "Run the VS Code task “Defense: Reset demo data and open app” five minutes before you start. It rebuilds the seed and verifies 14 users, 12 applications, 8 results and 12 transitions.",
            "Use four browser profiles/windows: normal Chrome = admin; Edge = rep1; Chrome Incognito = advisor1; Edge InPrivate = student1. Each profile has its own token. Do not use the same profile for two accounts.",
            "Log each account in before the examiner arrives. The login page has demo chips that fill the username and password.",
            "Refresh the other windows after the admin changes a term status. The pages are server-driven but do not push changes across browser tabs.",
            "Open VS Code with the project and leave the MySQL shell available. Keep docs/verification.md and the report one Alt+Tab away.",
            "Turn on Do Not Disturb, set browser zoom to 100% and close unrelated tabs.",
        ],
    )

    add_safe_table(
        doc,
        ["Account", "Password", "Role / scope", "Use it for"],
        [
            ("admin", "123456", "Administrator / all classes", "Term transitions, calculation, ranking, export"),
            ("rep1", "123456", "REP / Computer Science 2401 only", "Tier-1 approval; class-scoped queue"),
            ("advisor1", "123456", "Advisor / classes 2401 and 2402", "Tier-2 review; tier-1 decision visible"),
            ("student1", "123456", "Student / Li Wei, 2401", "Result breakdown and review history"),
        ],
        widths=[0.9, 0.8, 2.2, 2.5],
        font_size=8.8,
    )

    doc.add_heading("The chain", level=2)
    add_safe_table(
        doc,
        ["Step", "Window / action", "What to say; what should happen"],
        [
            ("1", "Admin → Evaluation Terms → 2026-2027-1 → “Open Tier-1 review”.", "“The allowed transitions are read from term_status_transition. Tier 1 is now the active review stage.” Refresh the other windows."),
            ("2", "rep1 → Review Queue → application 5 (Zhang Min, Community Service Activity) → Approve, 2 points and a comment.", "“This queue only contains class 1. The update carries version and status; it becomes PENDING_L2 and the version increments.”"),
            ("3", "advisor1 → Review Queue → application 5 → View → point to the Tier-1 decision card → Approve.", "“Tier 2 can confirm or overturn; the tier-1 reviewer, points and comment are preserved. I am confirming at 2 points; the points freeze here.”"),
            ("4", "Admin → Terms → “Open Tier-2 review” → “Calculate results”. Wait for success.", "“Calculation is allowed only at REVIEW_L2. It writes the result and breakdown, then class and major ranks, and audits the calculation.”"),
            ("5", "student1 → My Result → show 2026-2027-1; then My Applications → application 1 → review timeline.", "“CR-6A: raw, cap and capped are separate values. CR-6B: both tiers are still present; nothing was overwritten.”"),
            ("6", "Admin → Ranking → term 2026-2027-1, class 2401 → Export class ranking.", "“The workbook reads the same stored results; the tie-break and numeric cells are validated by the 39-check script.”"),
        ],
        widths=[0.35, 2.65, 3.35],
        font_size=8.5,
    )

    add_callout(
        doc,
        "If the demo is running late",
        [
            "Skip step 6 and finish on the student result. If the examiner wants calculation and export, the seeded "
            "published term 2025-2026-2 already has 8 results: open Ranking for that term instead of calculating again.",
        ],
    )

    doc.add_heading("Recovery if something goes wrong", level=2)
    add_bullets(
        doc,
        [
            "Wrong account or token? Sign out in that profile and log in again; do not reuse a window for two accounts.",
            "The queue or term looks stale? Refresh the page after an admin transition. The seed expects 2026-2027-1 to start as OPEN.",
            "An application has changed state because of an earlier attempt? Run the reset task and repeat the chain from step 1.",
            "Backend is unreachable? Check `http://127.0.0.1:8080/actuator/health` and the VS Code task output; MySQL, backend and frontend are three separate processes.",
            "If the examiner asks for an edge case, use the next section. If a test fails, say what you expected, reset, and try once more — do not improvise a false explanation.",
        ],
    )



def add_edges(doc):
    doc.add_heading("Edge-case drills the examiner may request", level=1)
    doc.add_paragraph(
        "The course says the instructor may ask for live edge-case tests: unauthorized access, duplicate submission, "
        "invalid input. All four checks below were run against the local seed; they are read-only or produce a "
        "deliberate failure, so they do not damage the demo state."
    )
    doc.add_paragraph(
        "These checks assume the seed state: 2026-2027-1 is OPEN and application 5 is PENDING_L1. If the main demo "
        "chain has already run, reset before using the duplicate or missing-comment checks; the 403 and published-term "
        "checks remain valid at any time."
    )

    doc.add_heading("1 · Cross-class access → 403", level=2)
    doc.add_paragraph(
        "rep1 is the representative for class 1. Application 6 belongs to student 5 in class 2. Run this in a PowerShell "
        "window while the app is up:"
    )
    add_code(
        doc,
        "$login = Invoke-RestMethod -Uri 'http://127.0.0.1:8080/api/auth/login' -Method Post `\n"
        "  -ContentType 'application/json' -Body (@{username='rep1';password='123456'} | ConvertTo-Json)\n"
        "curl.exe -i -H \"Authorization: Bearer $($login.data.token)\" `\n"
        "  'http://127.0.0.1:8080/api/applications/6'",
    )
    p = doc.add_paragraph()
    r = p.add_run("Expected: ")
    r.bold = True
    p.add_run('HTTP 403 and {"code":403,"msg":"You do not have access to this student","data":null}. ')
    p.add_run("Say: “The UI hides the other class, but the real check is DataScopeService in the API.”")

    doc.add_heading("2 · Duplicate submission → 400", level=2)
    doc.add_paragraph(
        "student1 already has Community Service Activity approved for 2026-2027-1 (application 3). In the student1 "
        "window: My Applications → New application → Volunteer Service → Community Service Activity, add a reason, "
        "submit. Use the current OPEN term. The create dialog is there even when the category has an existing claim."
    )
    p = doc.add_paragraph()
    r = p.add_run("Expected: ")
    r.bold = True
    p.add_run('HTTP 400 with "You have already applied for this award item in this term". ')
    p.add_run("Say: “The unique key is (student, term, rule), and the service checks it before insert.”")

    doc.add_heading("3 · Missing comment on reject or return → 400", level=2)
    doc.add_paragraph(
        "In rep1's tier-1 queue, open application 5, choose Reject (or Return), leave the comment empty and submit. "
        "The service rejects before it updates the row, so the application stays PENDING_L1."
    )
    p = doc.add_paragraph()
    r = p.add_run("Expected: ")
    r.bold = True
    p.add_run('HTTP 400 with "Comment is required". ')
    p.add_run("Say: “The front end may warn first, but the service is the enforcement point.”")

    doc.add_heading("4 · Published term → 409", level=2)
    doc.add_paragraph(
        "Term 2025-2026-2 is PUBLISHED. A student submission against term 1 should fail even though the rule and student "
        "are valid. If you prefer to show the API:"
    )
    add_code(
        doc,
        "$s = Invoke-RestMethod -Uri 'http://127.0.0.1:8080/api/auth/login' -Method Post `\n"
        "  -ContentType 'application/json' -Body (@{username='student1';password='123456'} | ConvertTo-Json)\n"
        "curl.exe -i -X POST 'http://127.0.0.1:8080/api/applications' `\n"
        "  -H \"Authorization: Bearer $($s.data.token)\" -H 'Content-Type: application/json' `\n"
        "  --data '{\"termId\":1,\"ruleId\":2,\"reason\":\"published-term check\"}'",
    )
    p = doc.add_paragraph()
    r = p.add_run("Expected: ")
    r.bold = True
    p.add_run('HTTP 409 with "This term is PUBLISHED and is frozen for submissions". ')
    p.add_run("Say: “The same gate applies to review and recalculation; the blocked attempt is audited.”")

    add_callout(
        doc,
        "What they are really checking",
        [
            "They are checking whether you know which gate failed: 401 is identity, 403 is role/scope, 400 is validation "
            "or business rule, 409 is state/concurrency. If you can name the gate and point to the service, you have "
            "answered the question even if the request fails.",
        ],
    )

    doc.add_heading("Concurrency — never try to fake it live", level=2)
    doc.add_paragraph(
        "If asked “show me two simultaneous approvals”, point to the evidence instead of inventing a race. The suite "
        "fires two approvals of the same application: exactly one request returns 200, one returns 409, and exactly "
        "one tier-1 review row exists. The data is in docs/verification_logs/smoke-review.log. You can explain the SQL "
        "and offer to reset and run the suite after the demo if the examiner asks for a live reproduction."
    )



def add_code_map(doc):
    doc.add_heading("Code walkthrough: where to go and what to say", level=1)
    doc.add_paragraph(
        "The examiner may open any file. Do not try to memorise every line; learn the path. Start at the layer, name "
        "the invariant, then show the smallest piece of code that enforces it. Open with Ctrl+P in VS Code."
    )

    add_safe_table(
        doc,
        ["Open this", "Where", "Say this"],
        [
            ("AuthInterceptor.java", "security/ · lines 31–73", "Every request verifies the JWT, reloads the user from sys_user, and checks @RequireRole; 401/403 are written as JSON."),
            ("DataScopeService.java", "service/ · lines 34–129", "This is the single role-to-scope map. Queue, results, base scores, deductions, exports and dashboard all call it."),
            ("ReviewService.java", "service/ · lines 100, 146–235", "Approve/reject/return validate tier, term stage, comment and points, then call a conditional update; 0 rows means 409; a review log and audit are written."),
            ("BonusApplicationMapper.xml", "resources/mapper/ · lines 67, 100–108", "The review queue and state change are SQL filters; version = version + 1 and the WHERE clause carry the optimistic lock."),
            ("ResultService.java", "service/ · lines 69–186", "Calculation is allowed only at REVIEW_L2; each category uses min(raw, cap) and a weight; result, JSON breakdown, ranks and audit are written."),
            ("StudentTermResultMapper.xml", "resources/mapper/ · lines 36–64", "RANK() over class and major, with final score, base total and student ID as the deterministic tie-break."),
            ("BaseScoreService.java", "service/ · lines 205–217, 354", "EasyExcel reads the sheet; the header is compared with the template; bad rows are reported by Excel row number; a wrong header rejects the file."),
            ("ExportService.java", "service/ · lines 46, 126", "The workbook uses stored results, not recomputed numbers; the export and the screen are checked against each other."),
            ("MyResult.vue", "frontend/src/views/student/ · lines 77–106", "The raw and capped columns and the formula note are the CR-6A visible completion."),
            ("ApplicationDetail.vue", "frontend/src/views/student/ · lines 59–82", "The student sees the append-only review timeline for both tiers — CR-6B."),
        ],
        widths=[1.5, 1.5, 3.35],
        font_size=7.8,
    )

    doc.add_heading("If the examiner opens a file you did not memorize", level=2)
    add_bullets(
        doc,
        [
            "Identify the layer: controller → role and request binding; service → business rule, transaction and audit; mapper/XML → the SQL.",
            "Name the invariant in one sentence, then point at the line that enforces it.",
            "If it is a generated report/diagram script, say so: “That is a documentation generator; the application path is in backend/ and frontend/.”",
            "If you do not know, say: “I do not remember that line; let me open it and trace the input and output.”",
            "Use the little evidence you have: status codes, the test log, and the audit table often answer “how do you know?”",
        ],
    )

    add_callout(
        doc,
        "Three files to volunteer",
        [
            "If you get to choose, open DataScopeService.java (one place for scope), ReviewService.java (the concurrency and "
            "decision path) and StudentTermResultMapper.xml (the ranking query). Those three files show the core of the project."
        ],
    )




def add_micro(doc):
    doc.add_heading("Live micro-modification drills", level=1)
    doc.add_paragraph(
        "You may be asked to make a small change without pasting the whole file into an AI tool. The examiners want to "
        "see that you can locate the layer, change the rule and think about the test. Say what you are about to do, "
        "make the smallest edit, and show the compile/verification step."
    )
    doc.add_paragraph(
        "Safe general response: “I will change it in the service, not just the UI, because the API is the enforcement "
        "point. Then I will compile and run the relevant check.”"
    )

    add_safe_table(
        doc,
        ["If asked to…", "Where to change", "What you would do / how you verify"],
        [
            ("Require a comment on approve as well as reject/return", "ReviewService.java, lines 168–171", "Move the approval branch under the same null-comment check; compile; test an approval with and without a comment."),
            ("Limit comment length to 300 characters", "ReviewService.java, normalizeComment() around line 308", "Add a length check after trimming; compile; show 400 for a long comment and 200 for a normal one."),
            ("Change the ranking tie-break from student ID to student number", "StudentTermResultMapper.xml, updateClassRanks / updateMajorRanks around lines 42 and 57", "Change the ORDER BY in both window functions, recalculate, and check a tie. The class and major ranks must still match Excel."),
            ("Add a version column to the review queue", "ReviewQueue.vue, table columns (~line 100)", "Version is already in ApplicationVO; add a read-only column and refresh. No API change needed."),
            ("Add a filter to the review queue", "ReviewQueue.vue filters + ReviewController/ReviewService + BonusApplicationMapper.xml", "Start from the existing keyword filter; add the query parameter to controller, service and SQL; test the filter."),
        ],
        widths=[1.65, 2.15, 2.55],
        font_size=8.2,
    )

    add_callout(
        doc,
        "The build commands",
        [
            "Backend: tools\\build-backend.ps1 (or VS Code task “Backend: Compile”). Frontend: tools\\build-frontend.ps1 (or “Frontend: Build”). "
            "A running jar needs a restart to pick up a backend change; Vite hot-reloads frontend changes.",
        ],
    )

    doc.add_heading("How to behave while editing", level=2)
    add_bullets(
        doc,
        [
            "State the layer and the file before typing: “This is a service-level validation, so I will change ReviewService.”",
            "Make the smallest change; do not refactor while the examiner is watching.",
            "After the edit, compile or let Vite reload, then test the exact case that changed.",
            "If the change breaks a test, say what the test is protecting; do not delete the test to make it pass.",
        ],
    )



def add_qa_bank(doc):
    doc.add_heading("Question bank", level=1)
    doc.add_paragraph(
        "These are suggested answers, not a script. Keep each answer to 3–5 sentences, name the invariant, and offer "
        "to open the file. If the examiner interrupts, stop and answer their specific question."
    )

    doc.add_heading("A. Project, architecture and data", level=2)
    add_qa(doc, 1, "What is the project in one sentence?",
           "A four-role system that turns bonus-point and conduct-credit review into an auditable two-tier workflow, "
           "then scores, ranks and exports the results from MySQL. Students submit evidence, the class representative "
           "reviews at tier 1, the advisor reviews at tier 2, and the administrator runs the term lifecycle.")
    add_qa(doc, 2, "Why is it more than a CRUD application?",
           "The hard part is not adding rows; it is the invariants. Data scope has to be identical in every query, "
           "exactly one approval must win a race, a published term must be frozen, and the screen and workbook must "
           "come from the same stored breakdown. Those cross-cutting rules are what the tests attack.")
    add_qa(doc, 3, "Walk me through one request.",
           "The Vue client sends a Bearer token. AuthInterceptor verifies it, re-reads the user and role from sys_user, "
           "then @RequireRole checks the endpoint. The controller calls a service; the service applies DataScopeService "
           "and the business rule, writes through MyBatis-Plus, logs the audit entry and returns R<T>. The front end "
           "only renders what the API allows.")
    add_qa(doc, 4, "Why this stack? Why MyBatis-Plus?",
           "The course specified Spring Boot, Vue 3 and MySQL. MyBatis-Plus gives clean entity CRUD while keeping "
           "the important queue and ranking SQL in mapper XML, where I can control the WHERE clause, the version "
           "condition and the RANK() window. Vue 3 with Element Plus fitted the table-heavy admin and review screens.")
    add_qa(doc, 5, "What does the database design look like?",
           "There are 14 core tables plus term_status_transition. Organization and users are separated from profiles, "
           "class and advisor links. Applications have a uniqueness constraint on student, term and rule; review logs "
           "are append-only; base scores, deductions and results are separate. Results store totals plus a JSON "
           "breakdown, which is a deliberate snapshot rather than a float recomputation. Important indexes include "
           "(term_id, status) on applications, the unique application key and the review-log application index.")

    doc.add_heading("B. Security and data isolation", level=2)
    add_qa(doc, 6, "How does authentication work, and why re-read the role?",
           "Login returns a signed JWT. On every protected request the interceptor verifies the token and then reads "
           "the user from sys_user again. That makes a role change, account disable or class reassignment take effect "
           "immediately even if an old token has not expired; the token proves identity, but the database decides "
           "current privileges.")
    add_qa(doc, 7, "How is data isolation enforced, and how do you prove it?",
           "DataScopeService is the only source of role-to-scope mapping: a student sees their own profile, a rep their "
           "class, an advisor their advised classes, and an admin all classes. The queue, review, results, base scores, "
           "deductions and exports call it. In the API test, rep1 gets 403 when reading class-2 application 6, and "
           "rep1's tier-1 queue contains only class 1.")
    add_qa(doc, 8, "What does @RequireRole do? Is the front-end guard enough?",
           "@RequireRole is checked in AuthInterceptor after the user is loaded, on the method or controller class; a "
           "failure returns JSON 403. The Vue router guard only improves the UI. The API is the security boundary; a "
           "user can always call the endpoint directly.")
    add_qa(doc, 9, "How do you prevent SQL injection and protect passwords?",
           "User values are passed through MyBatis parameter binding, not concatenated into SQL; the mapper XML has no "
           "string-interpolated parameters. Passwords are BCrypt hashes, including in the seed. Uploads use a UUID "
           "filename, an extension allow-list and a 10 MB limit, and an attachment URL is checked to be one of our "
           "stored files.")
    add_qa(doc, 10, "Where is the JWT stored, and what is the security limitation?",
           "The Vue client keeps the token in its auth store/localStorage and sends it in the Authorization header. "
           "That is simple for a course demo but not production-grade against XSS; a production build would use a "
           "short-lived token in an HttpOnly cookie, plus CSP. I can name that limitation rather than pretend the "
           "localStorage approach is ideal.")
    add_qa(doc, 11, "What do 401, 403, 400 and 409 mean in your API?",
           "401 is missing/invalid credentials or a disabled account; 403 is a valid user without the required role or "
           "data scope; 400 is validation or a business-rule failure such as a missing comment or duplicate award; "
           "409 is a state or concurrency conflict, such as a published term, a processed application or a stale "
           "version.")

    doc.add_heading("C. Review workflow, state and concurrency", level=2)
    add_qa(doc, 12, "Explain the two-tier review.",
           "A submission starts PENDING_L1. A class representative (or admin) acts at tier 1: approve with points or "
           "reject/return with a comment. Approval moves it to PENDING_L2; the advisor (or admin) sees the tier-1 "
           "decision and can approve, reject or return. Final approval sets APPROVED and freezes the points. Every "
           "decision appends a review row with tier, action, points, comment, reviewer and time.")
    add_qa(doc, 13, "How exactly do you guarantee only one approval?",
           "The update includes the expected status and the optimistic version in its WHERE clause, with "
           "version = version + 1. If two approvals race, only one changes a row; the other changes zero rows and "
           "returns 409. The transaction then writes the review log only if the update succeeded. The concurrent test "
           "shows one 200, one 409 and exactly one tier-1 log row.")
    add_qa(doc, 14, "Why not just check the status in Java before updating?",
           "That check happens outside the write and two requests can both pass it. The database must be the arbiter, "
           "which is why the status and version are in the SQL WHERE clause. The Java checks give clearer errors, but "
           "they are not the guarantee.")
    add_qa(doc, 15, "What does batch approve do if one item fails?",
           "It is all-or-nothing inside a transaction. The service processes each ID, and if one fails it throws a "
           "BizException carrying the failedId; the transaction rolls back and the previous items are not left half-"
           "approved. The test uses a batch with an out-of-scope ID and checks that the other row is unchanged.")
    add_qa(doc, 16, "What is the difference between reject and return?",
           "Reject ends that application at the current tier; return sends it back to the student for revision. A "
           "returned application can be resubmitted on the same row, the version increments, and the earlier review "
           "history remains. Reject and return both require a comment; approve does not.")
    add_qa(doc, 17, "How does the term lifecycle work?",
           "OPEN → REVIEW_L1 → REVIEW_L2 → CALCULATED → PUBLISHED → ARCHIVED, with a database-driven transition table; "
           "some backward transitions exist for audited corrections. Calculation is allowed only at REVIEW_L2 and is "
           "the only way into CALCULATED. PUBLISHED blocks submission, review and recalculation with 409 and logs the "
           "blocked attempt. An administrator can reopen a term and recalculate, which updates the stored results and "
           "the audit log.")
    add_qa(doc, 18, "What does the audit log capture, and what is the difference between review log and audit log?",
           "application_review_log is the human-visible review history: each tier's decision, points, comment, "
           "reviewer and time. audit_log is the system-level before/after record for every state change, plus blocked "
           "attempts such as SUBMIT_BLOCKED, APPROVE_BLOCKED and CALCULATE_BLOCKED. They answer different questions: "
           "“what did the reviewer decide?” versus “what changed or was refused?”")
    add_qa(doc, 19, "What happens if the advisor is reassigned to another class?",
           "The advisor's class links are read from advisor_class on every request, through DataScopeService. The test "
           "removes class 2 from advisor1 and checks the queue changes immediately; restoring the link brings the rows "
           "back. No login or token refresh is needed.")

    doc.add_heading("D. Scoring, ranking and Excel", level=2)
    add_qa(doc, 20, "Explain the scoring formula.",
           "For each BASE or BONUS category, the raw sum is capped with min(raw, category.maxScore), then multiplied by "
           "the category weight; the sum of those contributions is the base or bonus total. Deductions are summed "
           "directly. Final = BASE + BONUS − DEDUCTIONS, floored at 0, rounded HALF_UP to two decimals.")
    add_qa(doc, 21, "Where do weights, caps and rule points come from?",
           "From MySQL: evaluation_category has weight, max_score and type; scoring_rule has points, min and max. The "
           "seed values are 20, 30 and 10 for the three BONUS caps, but an administrator edits them in the UI. There "
           "are no hard-coded scoring numbers in the calculation.")
    add_qa(doc, 22, "Why store the breakdown JSON instead of recomputing it?",
           "It is a snapshot of exactly what produced the result. My Result, the report workbook and the class ranking "
           "then read the same values, so there is no second scoring implementation to drift. Storing it also makes "
           "midterm CR-6A's raw/cap/capped values inspectable after the term is published.")
    add_qa(doc, 23, "How are ranks and ties determined?",
           "RANK() runs over class_id and over major_id separately. Ordering is final_score DESC, base_total DESC, "
           "student_id ASC. The tie-break is deterministic and is applied in the same direction for both class and "
           "major ranks; the Excel validation checks that the screen, the ranking API and the workbook agree.")
    add_qa(doc, 24, "How do you know the workbook matches the screen?",
           "Both read the stored student_term_result rows and the same breakdown JSON. The Excel validation script "
           "checks numeric cell types, totals, the tie order, the contribution sum and the merged title ranges. It "
           "passed 39/39. The export is not allowed for a class outside the caller's scope.")
    add_qa(doc, 25, "How does the base-score import handle bad input?",
           "EasyExcel reads the sheet; the header must match the template exactly (Student No., Name, active BASE "
           "category names) or the whole file is rejected with 400. Rows with an unknown student or an out-of-range "
           "score are reported by Excel row number and do not abort the valid rows. Unknown students do not become "
           "500s.")
    add_qa(doc, 26, "What is the midterm CR-6A change?",
           "The enforcement already existed through max_score; the visible requirement was incomplete. My Result now "
           "shows Base (raw), Approved bonus (raw), Cap and Capped, with a formula note. I verified it with a binding "
           "test: Competition Awards cap lowered to 5, recalculated, and the row showed raw 10.00 → cap 5.00 → "
           "capped 5.00.")
    add_qa(doc, 27, "What is the midterm CR-6B change, and why was there no migration?",
           "The append-only application_review_log and student detail timeline were already in the initial schema; "
           "each review inserts a new row and there is no update or delete path. The midterm work verified and "
           "documented the two-tier timeline for student visibility, including returned/resubmitted history. Because "
           "the table and columns already existed, adding a migration would have been fake work; I recorded that "
           "honestly in docs/change_requests.md.")

    doc.add_heading("E. Testing, AI, Git and the process", level=2)
    add_qa(doc, 28, "How did you test it?",
           "I used executable end-to-end scripts against a seeded MySQL 8.4.9 database: 81 API checks for review, "
           "concurrency, terms, scoring, export and audit; 39 workbook checks; 27 CRUD/upload checks; a headless Chrome "
           "run over nine pages; and 10 midterm checks. Maven compile and Vite production build both pass. The logs "
           "are in docs/verification_logs and the acceptance mapping is in docs/verification.md.")
    add_qa(doc, 29, "What bugs did AI produce, and how did you catch them?",
           "The AI drafted most modules. The AI_USAGE_LOG lists concrete defects: a concurrency response that was 403 "
           "instead of 409, a fragile base-score import, a breakdown wiring mistake, an Excel final-score cell stored "
           "as text, and a review table that hid columns. I found them through compiler errors, reasoning against the "
           "acceptance criteria and running the suites, then fixed and re-tested each. For example, the concurrency "
           "fix is in the race test and the audit row count.")
    add_qa(doc, 30, "Why MySQL 8.4.9 rather than 8.0?",
           "Oracle's MySQL 8.0.43 installer URL was no longer available when this environment was set up, so I "
           "installed the current MySQL 8 LTS, 8.4.9. The schema, DECIMAL types, foreign keys, ON DUPLICATE KEY "
           "UPDATE and RANK() OVER are supported by both. I did not run the final suite on 8.0, and I say that "
           "honestly rather than claiming a version I did not test.")
    add_qa(doc, 31, "Tell me about your Git history, hosted repository and peer testing.",
           "I will answer with what is actually true. The repository has more than a dozen focused commits across 18–24 December, "
           "not a single bulk dump; I can walk through the commit order. It is currently local, so if a hosted "
           "GitHub/Gitee URL is required I will provide it (push before the defense if possible). I also do not have a "
           "formal peer-testing issue record in the repository; my verification evidence is the smoke suites in "
           "docs/verification_logs. If I did a peer session, I will use the real issue list, not invent one.")
    add_qa(doc, 32, "What is the difference between your tests and unit tests?",
           "The suites are integration/end-to-end: real HTTP, real MySQL, real generated workbooks. That exercises the "
           "security and transaction boundaries that unit mocks can miss. I do not have JUnit tests or a code-coverage "
           "number; adding focused unit tests for the scoring formula and the review state machine is a sensible next "
           "step.")
    add_qa(doc, 33, "What did you personally do, and how do you know you can explain it?",
           "AI assisted with the draft, but I reviewed the architecture, read the core files, ran the application and "
           "used the failures to correct it. I can trace any path I show: request → interceptor → controller → "
           "service → mapper/SQL → response, and I know which tests cover it. The honest ownership line is in the "
           "AI Usage Log.")

    doc.add_heading("F. Trade-offs, limitations and live changes", level=2)
    add_qa(doc, 34, "What are the main limitations or things you would improve?",
           "The file store is local, the JWT is in localStorage, calculation is synchronous for the whole cohort, and "
           "there are no notifications, OCR or inline PDF preview. The next upgrades are JUnit tests and CI, Docker/"
           "Compose setup, asynchronous calculation with progress, notification events, richer audit search and "
           "production secrets/HTTPS. I also understand the course wanted a longer multi-day commit timeline and a "
           "hosted repository; that is a process gap, not a code gap.")
    add_qa(doc, 35, "Why not microservices, Docker or a message queue?",
           "The workflow is one transactional domain: a review decision, a result calculation and an export read the "
           "same data and must stay consistent. A single Spring Boot process keeps that simple; adding a broker or "
           "services would add failure modes before they are needed. For a larger deployment I would separate "
           "calculation into an async job and move uploads to object storage, but I would do that after measuring the "
           "need.")
    add_qa(doc, 36, "How would you add a new review tier or a new export?",
           "For a third review tier I would add status/transition rows, extend the tier-role mapping, add a queue tier "
           "and a review-log value rather than editing existing rows, and update the tests. For a new export I would "
           "reuse the stored result rows and the ExportService pattern, add the endpoint/permission and a workbook "
           "validation. Neither is a front-end-only change; the state machine and tests are the risk.")

    add_callout(
        doc,
        "If you do not know the answer",
        [
            "“I do not remember that line. Let me open it and trace the input and output.” Then do so. “I would check "
            "the guard first; the HTTP code tells me whether it is identity, role/scope, validation or concurrency.” "
            "Avoid bluffing; the rubric rewards clear reasoning and code familiarity, not invented certainty.",
        ],
        fill="FFF5DF",
        title_color=AMBER,
    )



def add_honest(doc):
    doc.add_heading("Honest answers and the gaps I found", level=1)
    doc.add_paragraph(
        "The requirements recheck found the functional work complete and verified, but it also found process items "
        "that the repository does not prove. Do not claim them. Fix what you can before the defense and use the "
        "wording below for the rest."
    )
    add_safe_table(
        doc,
        ["If they ask…", "What is actually true", "How to answer"],
        [
            ("Where is your GitHub/Gitee link?", "There is no remote configured in this workspace. The repository is local.", "“The local repository is complete; I will provide the hosted URL. I understand hosting was expected and I will make sure it is pushed.” Do not invent a URL. If you can, push it before the defense and add the link to README.md."),
            ("Show me your multi-day commit history.", "The repo has more than a dozen focused commits, dated 18–24 December 2026, by feature; it is not 10 separate days and not one bulk commit.", "“The history is feature-sized, not a single dump. I can walk through the order: foundation, auth/org, review, scoring, export, frontend, docs, audit, midterm.” Do not claim a longer history than the log shows."),
            ("Where are your peer-testing issues?", "No formal peer bug-bash issue record is present.", "“My evidence is the executable smoke suites and their logs. I do not have a formal peer issue list in this repository.” If you actually did a peer session, bring the real list; do not fabricate one."),
            ("You used MySQL 8.0, right?", "Final verification ran on MySQL 8.4.9 LTS; 8.0 was not available from the installer URL.", "“I verified on 8.4.9 LTS; the SQL targets the MySQL 8 family and I did not run the final suite on 8.0. The environment note is in docs/verification.md.”"),
            ("Did AI write this?", "Yes, AI drafted most of the code and docs; the AI Usage Log lists the specific defects and fixes.", "“AI assisted with the draft. I own the submitted code; I reviewed it, compiled and ran it, and corrected concrete defects. The log is in AI_USAGE_LOG.md.”"),
            ("Are there unit tests?", "No JUnit tests; the evidence is integration/end-to-end scripts plus workbook and UI checks.", "“I used end-to-end checks rather than unit tests; that exercises the real guards and transactions. Adding JUnit and CI is a next step.”"),
        ],
        widths=[1.55, 1.85, 2.95],
        font_size=7.9,
    )

    doc.add_heading("What not to say", level=2)
    add_bullets(
        doc,
        [
            "“I wrote every line myself.” False and unnecessary; the course permits AI and asks for an honest log.",
            "“It is production-ready.” It is a well-tested course project with demo secrets, local uploads and localStorage JWTs.",
            "“The front end hides it, so it is secure.” The API is the security boundary.",
            "“I tested on MySQL 8.0” unless you actually did.",
            "“I have a GitHub link / peer-testing issues” if they do not exist.",
            "“No bugs.” There are concrete defects in the AI log and known limitations.",
            "“Let me just read you the code.” Explain the invariant and point; do not recite.",
        ],
    )

    add_callout(
        doc,
        "When something fails in front of them",
        [
            "Stay specific. “I expected 200 and got 409; that means the status or version was already changed. Let me "
            "check which guard fired.” Then open the audit log or the SQL. A calm diagnosis earns more than a perfect "
            "uninterrupted demo."
        ],
        fill="FFF5DF",
        title_color=AMBER,
    )



def add_checklist(doc):
    doc.add_heading("Final checklist and memory hooks", level=1)
    doc.add_paragraph(
        "Use this page on the morning of the defense. If you can tick every box, you are ready."
    )

    doc.add_heading("Before the defense", level=2)
    for item in [
        "Repository pushed to GitHub/Gitee if required; the URL is in README.md; you can open it in a browser.",
        "If you did a peer bug-bash, its issue screenshots or list are in the repository or printed; if not, you have an honest answer ready.",
        "Run the reset task; the log shows 14 users, 12 applications, 8 results and 12 transitions.",
        "Rehearse the four-account demo twice and time it. It should finish before 4:30.",
        "Open the key files in VS Code (Ctrl+P): AuthInterceptor, DataScopeService, ReviewService, ResultService, StudentTermResultMapper.xml.",
        "Open docs/Project_Report.pdf, docs/Project_Overview.pdf, docs/Presentation.pdf and docs/verification.md.",
        "Check that the browser is at http://127.0.0.1:5173/#/login, zoom at 100%, notifications off.",
        "Read the honest-answers section once. Know what you will not claim.",
    ]:
        p = doc.add_paragraph("☐  " + item)
        p.paragraph_format.space_after = Pt(3)

    doc.add_heading("In the room", level=2)
    add_bullets(
        doc,
        [
            "Start with the problem and the one-line workflow, not with the framework names.",
            "State the invariant before the implementation: “data scope is server-side and central.”",
            "When you show a code file, name the layer and the one line that matters.",
            "After the demo, stop talking. Invite the first question.",
            "If you are asked to modify code, say which layer you will change, make the smallest edit, compile and test.",
            "If you do not know, open the file and trace it. Do not fill the silence with claims.",
        ],
    )

    doc.add_heading("The last-minute recall", level=2)
    add_safe_table(
        doc,
        ["Recall", "Answer"],
        [
            ("Four roles", "Student, REP, Advisor, Admin; scope is DataScopeService."),
            ("Two tiers", "PENDING_L1 → PENDING_L2; status + version in the conditional update; one 200/one 409."),
            ("Score", "min(raw, cap) × weight, plus base + bonus − deductions; final floors at 0; 2dp HALF_UP."),
            ("Tie-break", "final score DESC, base total DESC, student ID ASC."),
            ("Freeze", "PUBLISHED blocks submit, review, recalculate; blocked attempts are audited."),
            ("Midterm", "CR-6A raw/cap/capped visible; CR-6B immutable two-tier timeline."),
            ("Evidence", "81 API, 39 Excel, 27 CRUD/upload, 9 UI pages, 10 midterm; compile/build pass."),
            ("Accounts", "admin, rep1, advisor1, student1 — password 123456."),
        ],
        widths=[1.2, 5.2],
        font_size=8.8,
    )

    add_callout(
        doc,
        "The closing line",
        [
            "“The workflow is enforced server-side, the numbers are stored with their breakdown, and the evidence is "
            "in docs/verification.md. I’m happy to open any file or run any edge case you want to see.”"
        ],
    )




def build():
    doc = setup_document()
    add_cover(doc)
    add_how_to_use(doc)
    add_run_sheet(doc)
    add_demo(doc)
    add_edges(doc)
    add_code_map(doc)
    add_micro(doc)
    add_qa_bank(doc)
    add_honest(doc)
    add_checklist(doc)
    # The callout helper leaves a spacer after its table; do not let that spacer
    # spill onto an otherwise empty final page.
    while doc.paragraphs and not doc.paragraphs[-1].text.strip():
        element = doc.paragraphs[-1]._p
        element.getparent().remove(element)
    doc.save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    build()
