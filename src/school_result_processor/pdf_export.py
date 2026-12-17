"""Printable, clearly-labelled local-only result PDF previews (no fabricated QR/signatures)."""
from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from xml.sax.saxutils import escape

import fitz
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.pdfgen import canvas

from .rules import PolicyError

PAGE_W, PAGE_H = landscape(A4)
MARGIN = 29
DARK = colors.HexColor('#172d45')
PALE = colors.HexColor('#edf2f7')
FONT = 'Helvetica'
SCHOOL = "Zilla Smarani Girls' High School, Kishoreganj"


def _fmt(v) -> str:
    if v is None:
        return 'N/A'
    if isinstance(v, Decimal) and v == v.to_integral_value():
        return str(int(v))
    return str(v)


def _header(c, title: str, subtitle: str):
    c.setFillColor(DARK)
    c.rect(0, PAGE_H - 81, PAGE_W, 81, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont('Helvetica-Bold', 15)
    c.drawCentredString(PAGE_W / 2, PAGE_H - 28, SCHOOL)
    c.setFont('Helvetica-Bold', 11)
    c.drawCentredString(PAGE_W / 2, PAGE_H - 48, title)
    c.setFont('Helvetica', 8.5)
    c.drawCentredString(PAGE_W / 2, PAGE_H - 65, subtitle)
    c.setFillColor(colors.HexColor('#9d301c'))
    c.setFont('Helvetica-Bold', 8)
    c.drawCentredString(PAGE_W / 2, 23, 'CALCULATION PREVIEW - NOT AN OFFICIAL SCHOOL RESULT')


def _table_style(fontsize=8, header_height=20, row_height=18):
    return TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), DARK),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTNAME', (0, 1), (-1, -1), FONT),
        ('FONTSIZE', (0, 0), (-1, -1), fontsize),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LINEBELOW', (0, 0), (-1, 0), 0.6, DARK),
        ('LINEBELOW', (0, 1), (-1, -1), 0.22, colors.HexColor('#b8c5d2')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, PALE]),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ])


def export_merit_pdf(path: Path, results: list[dict], class_name: str, section: str) -> None:
    """A4 landscape merit list with all ten paper totals and exact GPA order."""
    c = canvas.Canvas(str(path), pagesize=(PAGE_W, PAGE_H), pageCompression=1)
    if not results:
        raise PolicyError('Cannot create empty merit list')
    subjects = [s['subject'] for s in results[0]['subjects']]
    if any([s['subject'] for s in r['subjects']] != subjects for r in results):
        raise PolicyError('Inconsistent subject order within one section')
    if len(subjects) > 14:
        raise PolicyError('Too many subject columns for readable A4 preview')
    titles = ['Merit', 'Roll', 'Student name', *[x[:10] for x in subjects],
              'Total', 'GPA', 'Grade', 'C.Merit']
    fixed = [30, 29, 145]
    tail = [45, 35, 36, 42]
    remaining = PAGE_W - 2 * MARGIN - sum(fixed + tail)
    widths = fixed + [remaining / len(subjects)] * len(subjects) + tail
    if remaining / len(subjects) < 29:
        raise PolicyError('Subject columns too narrow for readable A4 preview')
    per_page = 26
    for start in range(0, len(results), per_page):
        _header(c, f'Final Examination 2026 - Merit List',
                f'Class {class_name.title()} | Section {section.title()} | Students: {len(results)}')
        c.setFont(FONT, 7.5)
        passed = sum(bool(r['pass']) for r in results)
        c.drawString(MARGIN, PAGE_H - 98, f'Pass: {passed}   Fail: {len(results) - passed}   Pass %: {passed * 100 / len(results):.2f}')
        c.drawRightString(PAGE_W - MARGIN, PAGE_H - 98,
                          f'Page {start // per_page + 1} of {(len(results) + per_page - 1) // per_page}')
        rows = [titles]
        for r in results[start:start + per_page]:
            subjects = r['subjects']
            rows.append([
                str(r['section_merit']), str(r['roll']), r['name'],
                *[_fmt(s['total']) for s in subjects],
                _fmt(r['corrected_total']), f"{r['gpa']:.2f}", r['grade'],
                str(r['class_merit']) if r['class_merit'] is not None else 'Pending',
            ])
        t = Table(rows, colWidths=widths, rowHeights=[23] + [14] * (len(rows) - 1))
        ts = _table_style(fontsize=7)
        ts.add('ALIGN', (2, 1), (2, -1), 'LEFT')
        ts.add('LEFTPADDING', (2, 1), (2, -1), 4)
        ts.add('LEFTPADDING', (0, 0), (-1, -1), 2)
        ts.add('RIGHTPADDING', (0, 0), (-1, -1), 2)
        t.setStyle(ts)
        width, height = t.wrapOn(c, PAGE_W, PAGE_H)
        if PAGE_H - 120 - height < 52:
            raise PolicyError('Merit table exceeds the printable area')
        t.drawOn(c, (PAGE_W - width) / 2, PAGE_H - 115 - height)
        c.showPage()
    c.save()


def export_cards_pdf(path: Path, results: list[dict], class_name: str, section: str) -> None:
    """One A4 landscape result card per student, with original data clearly separated in CSV."""
    c = canvas.Canvas(str(path), pagesize=(PAGE_W, PAGE_H), pageCompression=1)
    cell_style = ParagraphStyle('cell', fontName=FONT, fontSize=8, leading=9.2)
    for r in results:
        _header(c, 'Progress Report - Final Examination 2026',
                f'Class {class_name.title()} | Section {section.title()}')
        c.setFillColor(DARK)
        c.setFont('Helvetica-Bold', 10)
        c.drawString(MARGIN, PAGE_H - 107, f"Name: {r['name']}")
        c.setFont(FONT, 9)
        c.drawString(MARGIN, PAGE_H - 126, f"Student ID: {r['id']}    Roll: {r['roll']}    Section Merit: {r['section_merit']}")
        c.drawRightString(PAGE_W - MARGIN, PAGE_H - 126,
                          f"Class Merit: {r['class_merit'] if r['class_merit'] is not None else 'Pending'}")
        headings = ['No.', 'Subject', 'Full', 'CQ', 'MCQ', 'Practical', 'Assessment', 'Total', 'Group grade', 'GP']
        widths = [26, 224, 42, 60, 61, 73, 82, 56, 82, 60]
        group_data = {}
        for g in r['groups']:
            group_data[g['group'].lower()] = g
        rows = [headings]
        for index, s in enumerate(r['subjects'], 1):
            name = s['subject']
            lname = name.lower()
            group_name = 'bangla' if lname.startswith(('bangla 1st', 'bangla 2nd')) else ('english' if lname.startswith(('english 1st', 'english 2nd')) else name)
            g = group_data[group_name.lower()]
            row = [str(index), Paragraph(escape(name), cell_style),
                   _fmt(s['full_mark']), *[_fmt(s['components'].get(k)) for k in ('cq','mcq','practical','assessment')],
                   _fmt(s['total']), g['grade'], _fmt(g['gp'])]
            rows.append(row)
        row_height = 22 if len(r['subjects']) <= 11 else 19
        t = Table(rows, colWidths=widths, rowHeights=[25] + [row_height] * len(r['subjects']))
        styles = _table_style(fontsize=8)
        styles.add('ALIGN', (1, 1), (1, -1), 'LEFT')
        styles.add('LEFTPADDING', (1, 1), (1, -1), 5)
        t.setStyle(styles)
        width, height = t.wrapOn(c, PAGE_W, PAGE_H)
        if height > 305:
            raise PolicyError(f"Result card row layout overflow for roll {r['roll']}")
        t.drawOn(c, (PAGE_W - width) / 2, PAGE_H - 153 - height)
        y = PAGE_H - 164 - height
        c.setFont('Helvetica-Bold', 11)
        c.setFillColor(DARK)
        max_total = sum((s['full_mark'] for s in r['subjects']), Decimal('0'))
        c.drawString(MARGIN, y, f"Grand Total: {_fmt(r['corrected_total'])} / {_fmt(max_total)}")
        c.drawString(320, y, f"GPA: {r['gpa']:.2f}")
        c.drawString(425, y, f"Grade: {r['grade']}")
        c.drawRightString(PAGE_W - MARGIN, y,
                          f"{'PASS' if r['pass'] else 'FAIL'} (Failed groups: {r['fail_count']})")
        c.setFont(FONT, 8)
        c.drawString(MARGIN, y - 21, 'Bangla and English 1st+2nd papers are combined for grade/GPA.')
        c.drawString(MARGIN, y - 36, 'CQ/MCQ/Practical/Assessment show corrected components; detailed originals are in local audit CSV.')
        c.drawString(MARGIN, y - 51, 'School approval and independent verification are required before official publication.')
        c.showPage()
    c.save()


def verify_generated_pdfs(merit: Path, cards: Path, results: list[dict]) -> None:
    """Check text-layer agreement after PDF generation; visual approval remains manual."""
    with fitz.open(cards) as doc:
        if len(doc) != len(results):
            raise PolicyError(f'Result-card PDF pages {len(doc)} != {len(results)}')
        for i, r in enumerate(results):
            page_text = doc[i].get_text()
            required = [r['name'], f"Student ID: {r['id']}",
                        f"Grand Total: {_fmt(r['corrected_total'])} / {_fmt(sum((s['full_mark'] for s in r['subjects']), Decimal('0')))}",
                        f"GPA: {r['gpa']:.2f}", f"Grade: {r['grade']}"]
            for field in required:
                if field not in page_text:
                    raise PolicyError(f'Result-card PDF {i+1} missing expected field {field!r}')
            for subject in r['subjects']:
                if subject['subject'] not in page_text:
                    raise PolicyError(f'Result-card PDF {i+1} missing subject {subject["subject"]!r}')
    with fitz.open(merit) as doc:
        if len(doc) != (len(results) + 25) // 26:
            raise PolicyError('Merit PDF page count mismatch')
        merit_text = '\n'.join(page.get_text() for page in doc)
        for r in results:
            if r['name'] not in merit_text:
                raise PolicyError(f'Merit PDF missing {r["name"]!r}')
