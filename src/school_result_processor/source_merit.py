"""Cross-check ORIGINAL printed Merit List against ORIGINAL individual result cards.

This is a second document consistency audit, not independent OCR. Incompatible
native-text tables fail closed. The corrected PDF is not a source of truth.
"""
from __future__ import annotations

import re
from decimal import Decimal
from pathlib import Path
import fitz

from .rules import PolicyError, class_6_8_groups, overall_letter

def _norm_name(name: str) -> str:
    return ' '.join(name.casefold().split())

def extract_original_merit(pdf: Path, subject_count: int) -> list[dict]:
    rows = []
    with fitz.open(pdf) as doc:
        for page_index, page in enumerate(doc, 1):
            words = page.get_text('words')
            if not words or page.rect.width < 1000:
                raise PolicyError(f'Original merit page {page_index}: unknown geometry')
            roll_words = sorted(
                (w for w in words if 225 < w[0] < 285 and re.fullmatch(r'\d{1,5}', w[4])),
                key=lambda w: w[1])
            for index, roll_word in enumerate(roll_words):
                y = roll_word[1]
                # Numeric scores stay on the Roll baseline. A multi-line
                # student name may wrap within the vertical space of this row.
                line = sorted((w for w in words if abs(w[1] - y) <= 1.8 and w[0] < 1170),
                              key=lambda w: w[0])
                before = roll_words[index - 1][1] if index else y - 16.5
                after_y = roll_words[index + 1][1] if index + 1 < len(roll_words) else y + 16.5
                name_top = (before + y) / 2
                name_bottom = (y + after_y) / 2
                name_words = sorted(
                    (w for w in words if 10 < w[0] < 220 and name_top <= w[1] < name_bottom),
                    key=lambda w: (round(w[1] / 2), w[0]))
                name = ' '.join(w[4] for w in name_words)
                after = [w[4] for w in line if w[0] > roll_word[0] + 20]
                if len(after) != subject_count + 4 or not name:
                    raise PolicyError(
                        f'Original Merit page {page_index}, roll {roll_word[4]}, y={y:.1f}: '
                        f'expected name and {subject_count + 4} data cells, got {len(after)}')
                try:
                    marks = [Decimal(v) for v in after[:subject_count]]
                    grand = Decimal(after[subject_count])
                    gpa = Decimal(after[subject_count + 1])
                    grade = after[subject_count + 2].strip('()')
                    merit = int(after[subject_count + 3])
                except (ValueError, ArithmeticError) as exc:
                    raise PolicyError(
                        f'Original Merit page {page_index}, roll {roll_word[4]}: invalid data cells {after!r}') from exc
                rows.append({'name': name, 'roll': int(roll_word[4]),
                             'subject_totals': marks, 'grand_total': grand,
                             'gpa': gpa, 'grade': grade, 'merit': merit, 'source_page': page_index})
    return rows

def verify_original_merit(pdf: Path, students: list[dict]) -> dict:
    if not students:
        raise PolicyError('Cannot verify empty student list')
    count = len(students[0]['subjects'])
    rows = extract_original_merit(pdf, count)
    if len(rows) != len(students):
        raise PolicyError(f'Merit has {len(rows)} parseable students vs {len(students)} cards')
    by_roll = {s['roll']: s for s in students}
    if len(by_roll) != len(students):
        raise PolicyError('Duplicate roll in original cards')
    seen = set()
    for record in rows:
        roll = record['roll']
        if roll in seen or roll not in by_roll:
            raise PolicyError(f'Original Merit List duplicate/unknown roll {roll}')
        seen.add(roll)
        student = by_roll[roll]
        if _norm_name(record['name']) != _norm_name(student['name']):
            raise PolicyError(f'Merit/card name mismatch roll {roll}: {record["name"]!r} vs {student["name"]!r}')
        if record['subject_totals'] != [x['original_total'] for x in student['subjects']]:
            raise PolicyError(f'Merit/card subject-mark mismatch roll {roll}')
        if record['grand_total'] != student['source_grand_total']:
            raise PolicyError(f'Merit/card Grand Total mismatch roll {roll}')
        if record['gpa'] != student['source_gpa']:
            raise PolicyError(f'Merit/card GPA mismatch roll {roll}')
        groups = class_6_8_groups([
            {'subject': x['subject'], 'full_mark': x['full_mark'], 'total': x['original_total']}
            for x in student['subjects']])
        failures = sum(g['grade'] == 'F' for g in groups)
        expected_grade = f'F{failures}' if failures else overall_letter(student['source_gpa'])
        if record['grade'] != expected_grade:
            raise PolicyError(f'Merit/card grade mismatch roll {roll}: {record["grade"]} vs {expected_grade}')
    if [r['merit'] for r in rows] != list(range(1, len(students) + 1)):
        raise PolicyError('Original Merit List has missing/duplicate/disordered ranks')
    return {'students_cross_checked': len(students),
            'subject_marks_cross_checked': count * len(students),
            'grade_gpa_totals_cross_checked': len(students),
            'merit_pages_parsed': len({r['source_page'] for r in rows})}
