"""Strict extractor for native-text TechSparkIT-style Class 6-8 result cards.

Fails closed on layout changes, not appropriate for scanned or incompatible PDFs.
"""
from __future__ import annotations

import re
from decimal import Decimal
from pathlib import Path

import fitz

from .rules import PolicyError, D

SUBJECT_COLUMNS = {
    'cq': (292, 348), 'mcq': (350, 396), 'practical': (399, 450),
    'assessment': (453, 505), 'original_total': (507, 547),
}


def _metadata(words, label: str, label_x: float | None = None) -> str:
    """Anchor all metadata labels to the actual ID column, not a wide x range.

    In genuine long-name Shapla cards the metadata table shifts left, and
    the value 'Bangla Medium' contains a second word 'Medium' inside the
    previous wide x window. Only the label aligned with ID is authoritative.
    """
    labels = [w for w in words if w[4] == label and 425 < w[0] < 535 and w[1] < 170
              and (label_x is None or abs(w[0] - label_x) <= 2.0)]
    if len(labels) != 1:
        raise PolicyError(f"Expected exactly one {label!r} metadata label, found {len(labels)}")
    match = labels[0]
    same_line = [w for w in words if w[0] > match[0] + 26 and w[0] < 613
                 and abs(w[1] - match[1]) < (6.0 if label == 'Name' else 1.4)]
    same_line.sort(key=lambda x: (x[1], x[0]))
    if not same_line:
        raise PolicyError(f"Missing metadata: {label}")
    return ' '.join(w[4] for w in same_line)


def _cell(words, column: tuple[int, int], y: float) -> str | None:
    left, right = column
    found = [w for w in words if left <= w[0] < right and (y - 6.5) <= w[1] <= (y + 1.0)]
    found.sort(key=lambda w: w[0])
    matches = [w[4] for w in found if re.fullmatch(r'\d+(?:\.\d+)?|N/A', w[4])]
    if len(matches) != 1:
        raise PolicyError(f"Expected exactly one cell at x={column}, y={y:.1f}; got {matches}")
    return None if matches[0] == 'N/A' else matches[0]


def extract_page(page, page_number: int) -> dict:
    words = page.get_text('words')
    if not words or page.rect.width < 780 or page.rect.width > 810:
        raise PolicyError(f'Page {page_number}: not the expected native-text landscape card')
    id_labels = [w for w in words if w[4] == 'ID' and 425 < w[0] < 535 and w[1] < 170]
    if len(id_labels) != 1:
        raise PolicyError(f'Page {page_number}: expected a unique ID metadata label, got {len(id_labels)}')
    anchor = id_labels[0][0]
    meta = {k.lower(): _metadata(words, k, anchor)
            for k in ('ID', 'Name', 'Class', 'Section', 'Roll', 'Medium', 'Shift')}
    years = set(re.findall(r'\\bFinal\\s+(?:Exam|Examination)\\s+((?:19|20)\\d{2})\\b',
                           page.get_text(), flags=re.I))
    if len(years) != 1:
        raise PolicyError(f'Page {page_number}: cannot uniquely determine source exam year: {sorted(years)}')
    exam_year = next(iter(years))
    try:
        meta['roll'] = int(meta['roll'])
    except ValueError as e:
        raise PolicyError(f"Page {page_number}: invalid roll {meta['roll']!r}") from e
    row_words = [w for w in words if 52 < w[0] < 66 and 140 < w[1] < 450
                 and re.fullmatch(r'\d{1,2}', w[4])]
    rows = {int(w[4]): w[1] for w in row_words if 1 <= int(w[4]) <= 14}
    if len(rows) < 5 or set(rows) != set(range(1, len(rows) + 1)):
        raise PolicyError(f'Page {page_number}: unable to identify all subject rows: {sorted(rows)}')
    subjects = []
    for index, y in sorted(rows.items()):
        labels = [w for w in words if 67 <= w[0] < 255 and abs(w[1] - y) < 1.5]
        labels.sort(key=lambda w: w[0])
        subject = ' '.join(w[4] for w in labels)
        if not subject:
            raise PolicyError(f'Page {page_number}: subject missing on row {index}')
        maximum_str = _cell(words, (257, 290), y)
        if maximum_str is None:
            raise PolicyError(f'Page {page_number}: subject max missing on row {index}')
        entry = {'subject_index': index, 'subject': subject, 'full_mark': D(maximum_str)}
        for field, limits in SUBJECT_COLUMNS.items():
            value = _cell(words, limits, y)
            entry[field] = None if value is None else D(value)
        available = [entry[k] for k in ('cq', 'mcq', 'practical', 'assessment') if entry[k] is not None]
        if not available or sum(available, D('0')) != entry['original_total']:
            raise PolicyError(f'Page {page_number}, {subject}: original sum mismatch')
        subjects.append(entry)
    if any(r['full_mark'] not in (D('50'), D('100')) for r in subjects):
        raise PolicyError(f'Page {page_number}: unsupported subject full marks')
    if sum((r['full_mark'] for r in subjects), D('0')) < D('300'):
        raise PolicyError(f'Page {page_number}: implausible full mark total')
    # Independently capture the printed original Grand Total and GPA.
    def printed_decimal(x_min: float, x_max: float, y: float) -> D:
        candidates = [w[4] for w in words if x_min < w[0] < x_max
                      and abs(w[1] - y) < 2.5 and re.fullmatch(r'\d+\.\d{2}', w[4])]
        if len(candidates) != 1:
            raise PolicyError(f'Page {page_number}: printed total/GPA cannot be uniquely read: {candidates}')
        return D(candidates[0])

    original_grand = printed_decimal(505, 546, rows[len(rows)] + 15.7)
    candidates = [w[4] for w in words if 654 < w[0] < 687
                  and rows[1] - 5 < w[1] < rows[len(rows)] + 14
                  and re.fullmatch(r'\d+\.\d{2}', w[4])]
    if len(candidates) != 1:
        raise PolicyError(f'Page {page_number}: GPA not uniquely readable: {candidates}')
    original_gpa = D(candidates[0])
    if original_grand != sum((r['original_total'] for r in subjects), D('0')):
        raise PolicyError(f'Page {page_number}: printed Grand Total does not equal subject sums')
    return {'id': meta['id'], 'name': meta['name'], 'roll': meta['roll'],
            'class': meta['class'], 'section': meta['section'], 'medium': meta['medium'], 'shift': meta['shift'],
            'exam_year': exam_year, 'source_page': page_number,
            'source_gpa': original_gpa, 'source_grand_total': original_grand,
            'subjects': subjects}


def extract_pdf(path: Path) -> list[dict]:
    students = []
    with fitz.open(path) as doc:
        for index, page in enumerate(doc):
            students.append(extract_page(page, index + 1))
    keys = [(s['class'], s['section'], s['roll']) for s in students]
    ids = [s['id'] for s in students]
    if len(set(keys)) != len(students) or len(set(ids)) != len(students):
        raise PolicyError('Duplicated class/section/roll or student ID')
    return students
