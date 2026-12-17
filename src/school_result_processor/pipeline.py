"""Batch calculation, input integrity checks and reproducible CSV reports."""
from __future__ import annotations

import csv
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path

from .extract_cards import extract_pdf
from .rules import (Grade, PolicyError, calculate_gpa, class_6_8_groups,
                    correct_component, corrected_subject_total, overall_letter)

KEYS = ('cq', 'mcq', 'practical', 'assessment')


def _serialize(value):
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, dict):
        return {k: _serialize(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [_serialize(v) for v in value]
    return value


def recalculate(students: list[dict]) -> tuple[list[dict], list[dict]]:
    """Completely recalculate from original card components; never trust corrected outputs."""
    processed, details = [], []
    for student in students:
        subjects = []
        for item in student['subjects']:
            corrected = {key: correct_component(item.get(key)) for key in KEYS}
            total = corrected_subject_total(corrected, item['full_mark'])
            new_item = {'subject': item['subject'], 'full_mark': item['full_mark'],
                        'total': total, 'original_total': item['original_total'],
                        'components': corrected}
            subjects.append(new_item)
            for key in KEYS:
                details.append({
                    'student_id': student['id'], 'roll': student['roll'],
                    'student_name': student['name'], 'subject': item['subject'],
                    'component': key, 'original_mark': item.get(key),
                    'corrected_mark': corrected[key], 'source_page': student['source_page'],
                    'full_marks': item['full_mark'],
                    'original_subject_total': item['original_total'],
                    'corrected_subject_total': total,
                })
        groups = class_6_8_groups(subjects)
        gpa = calculate_gpa([Grade(g['grade'], g['gp']) for g in groups])
        fail_count = sum(g['grade'] == 'F' for g in groups)
        corrected_total = sum((r['total'] for r in subjects), Decimal('0'))
        original_total = sum((r['original_total'] for r in student['subjects']), Decimal('0'))
        processed.append({
            'id': student['id'], 'roll': student['roll'], 'name': student['name'],
            'section': student['section'], 'class': student['class'],
            'medium': student.get('medium'), 'shift': student.get('shift'),
            'exam_year': student.get('exam_year'),
            'source_page': student['source_page'],
            'original_total': original_total, 'corrected_total': corrected_total,
            'gpa': gpa, 'grade': f'F{fail_count}' if fail_count else overall_letter(gpa), 'fail_count': fail_count,
            'pass': fail_count == 0, 'subjects': subjects, 'groups': groups,
        })
    # Tie breaker verified against original Shapla Merit List: smaller Roll first.
    processed.sort(key=lambda r: (-r['gpa'], -r['corrected_total'], r['roll']))
    for index, student in enumerate(processed, start=1):
        student['section_merit'] = index
        student['class_merit'] = None  # Other sections unavailable: never invent.
    return processed, details


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='', encoding='utf-8-sig') as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames, extrasaction='ignore')
        writer.writeheader()
        for row in rows:
            writer.writerow({k: _serialize(row.get(k)) if row.get(k) is not None else ''
                             for k in fieldnames})


def run_batch(original_cards: Path, output: Path) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    students = extract_pdf(original_cards)
    classes = {s['class'].strip().lower() for s in students}
    sections = {s['section'].strip().lower() for s in students}
    if classes - {'six', 'seven', 'eight'} or len(classes) != 1 or len(sections) != 1:
        raise PolicyError(f'Class 6-8 only; encountered {classes=}, {sections=}')
    result, detail = recalculate(students)
    original_counts = Counter()
    for s in students:
        original_subjects = [{'subject': r['subject'], 'full_mark': r['full_mark'],
                              'total': r['original_total']} for r in s['subjects']]
        groups = class_6_8_groups(original_subjects)
        original_counts['pass' if all(g['grade'] != 'F' for g in groups) else 'fail'] += 1
        orig_gpa = calculate_gpa([Grade(g['grade'], g['gp']) for g in groups])
        if orig_gpa != s['source_gpa']:
            raise PolicyError(f"Original GPA reconstruction mismatch, roll {s['roll']}: "
                              f"PDF={s['source_gpa']}, calculated={orig_gpa}")
    current_counts = Counter('pass' if s['pass'] else 'fail' for s in result)
    report = {
        'status': 'CALCULATION_PREVIEW_NOT_OFFICIAL',
        'source_pdf': original_cards.name,
        'students': len(result), 'subject_entries': sum(len(x['subjects']) for x in result),
        'original_gpa_verified': len(students), 'original_grand_totals_verified': len(students),
        'component_cells': len(detail), 'original_counts': dict(original_counts),
        'corrected_counts': dict(current_counts),
        'policy': 'class6-8-grouped-v1-ceil-component-then-special-no-total-promotion',
        'class_merit': 'PENDING_ALL_SECTIONS',
        'warnings': [
            'No assessment of edited PDF visual integrity performed by this script.',
            'Class Merit requires all sections of the same class.',
            'The exact handling of source QR codes must be independently validated.',
            'Separate Class 9 rules are not activated without a validated source format.',
            'Human approval of academic grading/promotion policy is required before publication.',
        ],
    }
    write_csv(output / 'merit_list.csv', [
        'section_merit', 'student_id', 'roll', 'name', 'gpa', 'grade', 'corrected_total',
        'original_total', 'fail_count', 'pass', 'class_merit',
    ], [{**r, 'student_id': r['id']} for r in result])
    write_csv(output / 'component_audit.csv', [
        'student_id', 'roll', 'student_name', 'subject', 'component',
        'original_mark', 'corrected_mark', 'original_subject_total',
        'corrected_subject_total', 'full_marks', 'source_page',
    ], detail)
    write_csv(output / 'subject_grades.csv', [
        'student_id', 'roll', 'name', 'group', 'mark', 'full_mark', 'grade', 'gp',
    ], [{**g, 'student_id': s['id'], 'roll': s['roll'], 'name': s['name']}
        for s in result for g in s['groups']])
    with (output / 'audit_summary.json').open('w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    return report
