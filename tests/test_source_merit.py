"""Synthetic original Merit List PDF reconciliation: no student data included."""
from pathlib import Path
import fitz
import pytest

from test_batch import synthetic_student
from school_result_processor.source_merit import extract_original_merit, verify_original_merit
from school_result_processor.rules import PolicyError

def make_pdf(path: Path, card: dict, tamper=False):
    doc = fitz.open()
    page = doc.new_page(width=1191, height=842)
    y = 65
    page.insert_text((52,y), card['name'], fontsize=10)
    page.insert_text((250,y), str(card['roll']), fontsize=10)
    for i, subject in enumerate(card['subjects']):
        mark = subject['original_total'] + (1 if tamper and i == 2 else 0)
        page.insert_text((299 + 59.5*i,y), f'{mark:.2f}', fontsize=10)
    page.insert_text((897,y), f"{card['source_grand_total']:.2f}", fontsize=10)
    page.insert_text((968,y), f"{card['source_gpa']:.2f}", fontsize=10)
    page.insert_text((1028,y), '(B)', fontsize=10)
    page.insert_text((1091,y), '1', fontsize=10)
    doc.save(path)
    doc.close()

def test_merit_pdf_matches_synthetic_student_cards(tmp_path):
    card = synthetic_student('SYN001', 'Synthetic One', 'One')
    path = tmp_path / 'synthetic-merit.pdf'
    make_pdf(path, card)
    assert len(extract_original_merit(path, 10)) == 1
    result = verify_original_merit(path, [card])
    assert result['students_cross_checked'] == 1
    assert result['subject_marks_cross_checked'] == 10

def test_mismatched_original_merit_mark_blocks(tmp_path):
    card = synthetic_student('SYN001', 'Synthetic One', 'One')
    path = tmp_path / 'synthetic-tampered.pdf'
    make_pdf(path, card, tamper=True)
    with pytest.raises(PolicyError, match='subject marks mismatch'):
        verify_original_merit(path, [card])
