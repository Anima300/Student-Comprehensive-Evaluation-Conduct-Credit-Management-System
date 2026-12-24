#!/usr/bin/env python3
"""Generate docs/AI_Chat_Screenshots.docx from live DeepSeek Harness captures."""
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
    add_image,
    add_num_pages_field,
    add_page_field,
    add_table,
    setup_styles,
    shade,
)

OUT = DOCS / "AI_Chat_Screenshots.docx"
SHOTS = DOCS / "ai_chat_screenshots"
BODY = RGBColor(0x1F, 0x2A, 0x44)
LIGHT = RGBColor(0xDB, 0xE7, 0xFF)
AMBER = RGBColor(0xC9, 0x7A, 0x00)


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
    header.text = "AI Chat Screenshots  ·  Student Comprehensive Evaluation & Conduct Credit Management System"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for run in header.runs:
        run.font.size = Pt(7.3)
        run.font.color.rgb = GREY

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = footer.add_run("AI Chat Screenshots  ·  Page ")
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
        "AI Chat Screenshots — DeepSeek Harness session for Student Comprehensive Evaluation"
    )
    doc.core_properties.author = "Anima"
    doc.core_properties.subject = "Live AI chat screenshots as development evidence"
    return doc


def add_cover(doc):
    doc.add_paragraph()
    add_band(doc, "AI-ASSISTED DEVELOPMENT  ·  LIVE SESSION EVIDENCE")
    doc.add_paragraph()

    p = doc.add_paragraph()
    run = p.add_run("AI Chat Screenshots")
    run.font.size = Pt(34)
    run.font.bold = True
    run.font.color.rgb = NAVY
    p.paragraph_format.space_after = Pt(4)

    p = doc.add_paragraph()
    run = p.add_run("DeepSeek Harness — the live coding session for this project")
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
        "What this file is",
        [
            "These are screen captures taken from the live DeepSeek Harness chat window while it was being used "
            "to build, test and document this project. The screenshots are not mock-ups or reconstructions. "
            "Their content has not been edited; the images are only scaled to fit the page.",
            "This file supplements the project's AI Usage Log and verification records; it is not a replacement "
            "for them.",
        ],
    )

    add_table(
        doc,
        ["Item", "Detail"],
        [
            ("Prepared for", "Anima"),
            ("Date captured", "24 December 2026"),
            ("AI tool", "DeepSeek Harness coding agent (DeepSeek Flash model)"),
            ("Session window", "17–24 December 2026"),
            ("Session identifier", "session-62ca3ce8-9d18-4606-bc24-c2889027ff2b"),
            ("Project", "Student Comprehensive Evaluation & Conduct Credit Management System"),
        ],
        widths=[1.25, 5.15],
        font_size=8.7,
    )

    p = doc.add_paragraph()
    run = p.add_run(
        "Screenshots in this file: (1) the initial project request and the assistant's first reply; "
        "(2) the assistant's summary of the backend, frontend, documentation and Git deliverables."
    )
    run.font.size = Pt(9.3)
    run.font.color.rgb = GREY
    p.paragraph_format.space_before = Pt(4)
    doc.add_page_break()


def add_figure_one(doc):
    doc.add_heading("1  Initial request and assistant response", level=1)
    doc.add_paragraph(
        "This capture shows the start of the conversation: the project request and the assistant's first reply. "
        "It is the earliest screen in this file. The screenshot is deliberately left in the dark theme used during "
        "the live session."
    )
    add_image(
        doc,
        SHOTS / "01_session_start.png",
        width=6.35,
        caption="Figure 1. Live DeepSeek Harness window: the initial user prompt and the assistant's reply.",
    )
    p = doc.add_paragraph()
    run = p.add_run(
        "Raw-interface note: the capture includes an interface status marker reading “Failed” immediately after "
        "the prompt. It is an early tool-step status in the live UI; the assistant's reply below it and the later "
        "session show the build continuing normally. The marker has been left untouched because this is an "
        "unedited capture."
    )
    run.font.size = Pt(8.8)
    run.font.color.rgb = GREY
    p.paragraph_format.space_before = Pt(2)
    doc.add_page_break()


def add_figure_two(doc):
    doc.add_heading("2  Assistant's implementation summary", level=1)
    doc.add_paragraph(
        "This later capture from the same session shows the assistant reviewing what had been implemented: the "
        "Spring Boot backend, Vue frontend, documentation, test evidence and Git history."
    )
    add_image(
        doc,
        SHOTS / "02_implementation_summary.png",
        width=6.35,
        caption="Figure 2. Live window: assistant's summary of backend, frontend, documentation and Git work.",
    )
    doc.add_paragraph(
        "The summary is shown as it appeared in the chat. The project's own structured evidence for the final "
        "state is in docs/verification.md, docs/verification_logs/ and AI_USAGE_LOG.md."
    )
    doc.add_page_break()


def add_summary(doc):
    doc.add_heading("3  AI use, verification evidence and provenance", level=1)
    doc.add_paragraph(
        "The assistant was used as a coding partner across the project: reading the supplied brief, proposing "
        "the work-package plan, drafting backend and frontend code, generating SQL and test data, running and "
        "interpreting checks, and producing the documentation and defense materials. The AI Usage Log records "
        "specific defects in the AI-generated work and how they were found and corrected."
    )

    doc.add_heading("Verification evidence recorded in the project", level=2)
    add_table(
        doc,
        ["Check", "Result"],
        [
            ("API workflow suite", "81 / 81 passed"),
            ("Excel workbook validation", "39 / 39 passed"),
            ("CRUD and upload suite", "27 / 27 passed"),
            ("UI pages", "9 pages, no uncaught exceptions or console errors"),
            ("Mid-term CR-6A / CR-6B", "10 / 10 passed"),
            ("Builds", "Maven compile and Vite production build pass"),
        ],
        widths=[2.1, 4.25],
        font_size=8.9,
    )

    doc.add_heading("Principal AI-assisted areas", level=2)
    add_bullets(
        doc,
        [
            "Schema, seed data and the transition matrix; Spring Boot services, controllers, security and MyBatis mappers.",
            "Vue 3 pages, role-aware navigation, ECharts dashboard and the two-tier review drawer.",
            "Verification scripts for the API, Excel round-trip, CRUD/upload and headless-browser UI pages; diagrams, report and slides.",
            "Mid-term CR-6A/CR-6B verification and the defense guide, project overview and this screenshot evidence file.",
        ],
    )

    doc.add_heading("Supporting records", level=2)
    add_bullets(
        doc,
        [
            "AI_USAGE_LOG.md — tools used, AI-assisted modules, specific defects and fixes.",
            "docs/verification.md — environment, executed commands, results, acceptance mapping and limitations.",
            "docs/verification_logs/ — raw logs for the API, Excel, CRUD/upload, UI and mid-term checks.",
            "docs/change_requests.md — CR-6A and CR-6B requirement-to-evidence record.",
            "docs/AI_Chat_Screenshots.docx / .pdf — this file; the two original captures are under docs/ai_chat_screenshots/.",
        ],
    )

    add_callout(
        doc,
        "Capture provenance",
        [
            "The two screenshots were captured live from the DeepSeek Harness window on 24 December 2026 at "
            "886 × 685 pixels. They were not recreated from a transcript. No content inside either screenshot was "
            "altered; the images were only scaled to fit this document. Earlier or later parts of the same "
            "conversation are outside the captured viewport.",
        ],
        fill="FFF5DF",
        title_color=AMBER,
    )


def build():
    doc = setup_document()
    add_cover(doc)
    add_figure_one(doc)
    add_figure_two(doc)
    add_summary(doc)
    while doc.paragraphs and not doc.paragraphs[-1].text.strip():
        element = doc.paragraphs[-1]._p
        element.getparent().remove(element)
    doc.save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    build()
