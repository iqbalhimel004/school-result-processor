import json
from copy import deepcopy
from decimal import Decimal as D
from pathlib import Path

import pytest

from school_result_processor.batch import process_manifest
from school_result_processor.rules import PolicyError


NAMES = [
    'Bangla 1st Paper', 'Bangla 2nd Paper', 'English 1st Paper',
    'English 2nd Paper', 'Mathmaties', 'Science',
    'Bangladesh and Global Studies', 'Religion',
    'Information and Communications Technology', 'Home Science',
]
FULL_MARKS = [100, 50, 100, 50, 100, 100, 100, 100, 50, 50]


def synthetic_student(student_id, name, section, roll=1):
    subject_rows = []
    for idx, (subject, maximum) in enumerate(zip(NAMES, FULL_MARKS), 1):
        score = D(maximum) / 2
        subject_rows.append({
            'subject_index': idx, 'subject': subject, 'full_mark': D(maximum),
            'cq': (D('15') if subject == 'Information and Communications Technology' else (None if subject == 'Home Science' else score)),
            'mcq': None,
            'practical': (D('10') if subject == 'Information and Communications Technology' else (score if subject == 'Home Science' else None)),
            'assessment': None,
            'original_total': score,
        })
    return {
        'id': student_id, 'name': name, 'roll': roll, 'class': 'Eight',
        'section': section, 'source_page': 1, 'source_gpa': D('3.00'),
        'source_grand_total': D('400.00'), 'subjects': subject_rows,
    }


def setup_manifest(tmp_path, expected=None):
    for f in ['one.pdf', 'two.pdf']:
        (tmp_path / f).write_bytes(b'not a real PDF; extractor mocked')
    manifest = {
        'sections': [
            {'class': 'Eight', 'section': 'One', 'cards': 'one.pdf'},
            {'class': 'Eight', 'section': 'Two', 'cards': 'two.pdf'},
        ],
    }
    if expected is not None:
        manifest['expected_sections'] = {'Eight': expected}
    path = tmp_path / 'manifest.json'
    path.write_text(json.dumps(manifest), encoding='utf-8')
    return path


def test_multi_section_batch_creates_pdfs_and_class_merit(tmp_path, monkeypatch):
    one = synthetic_student('SYN001', 'Synthetic One', 'One')
    two = synthetic_student('SYN002', 'Synthetic Two', 'Two')
    monkeypatch.setattr('school_result_processor.batch.extract_pdf',
                        lambda path: [deepcopy(one if Path(path).name == 'one.pdf' else two)])
    manifest = setup_manifest(tmp_path, ['One', 'Two'])
    result = process_manifest(manifest, tmp_path / 'out')
    assert result['total_students'] == 2
    assert result['class_merit_complete'] == ['eight']
    for section in ['one', 'two']:
        folder = tmp_path / 'out' / 'class_eight' / f'section_{section}'
        assert (folder / 'corrected_merit_list.pdf').is_file()
        assert (folder / 'corrected_result_cards.pdf').is_file()
        assert (folder / 'component_audit.csv').is_file()
        txt = (folder / 'merit_list.csv').read_text(encoding='utf-8-sig')
        assert '3.00' in txt
    assert ',1,' in (tmp_path / 'out/class_eight/section_one/merit_list.csv').read_text(encoding='utf-8-sig')
    assert ',2,' in (tmp_path / 'out/class_eight/section_two/merit_list.csv').read_text(encoding='utf-8-sig')


def test_incomplete_class_blocks_before_any_output(tmp_path, monkeypatch):
    monkeypatch.setattr('school_result_processor.batch.extract_pdf',
                        lambda path: [synthetic_student(Path(path).stem, 'Synthetic Name', Path(path).stem.title())])
    manifest = setup_manifest(tmp_path, ['One', 'Two', 'Three'])
    with pytest.raises(PolicyError, match='Cannot publish Class Merit'):
        process_manifest(manifest, tmp_path / 'out')
    assert not (tmp_path / 'out').exists()


def test_duplicate_student_id_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr('school_result_processor.batch.extract_pdf',
                        lambda path: [synthetic_student('DUPLICATE', 'Synthetic Name', Path(path).stem.title())])
    manifest = setup_manifest(tmp_path)
    with pytest.raises(PolicyError, match='Student ID repeated'):
        process_manifest(manifest, tmp_path / 'out')


def test_no_roster_means_class_merit_pending(tmp_path, monkeypatch):
    monkeypatch.setattr('school_result_processor.batch.extract_pdf',
                        lambda path: [synthetic_student(Path(path).stem, 'Synthetic Name', Path(path).stem.title())])
    manifest = setup_manifest(tmp_path)
    summary = process_manifest(manifest, tmp_path / 'out', make_pdfs=False)
    assert summary['class_merit_pending'] == ['eight']
    assert summary['class_merit_complete'] == []


def test_arithmetic_audit_detects_mutated_result():
    from school_result_processor.pipeline import recalculate
    from school_result_processor.independent_audit import AuditMismatch, audit_arithmetic
    source = [synthetic_student('SYN003', 'Synthetic Third', 'One')]
    processed, _ = recalculate(source)
    assert audit_arithmetic(source, processed)['students_verified'] == 1
    processed[0]['subjects'][0]['total'] += D(1)
    with pytest.raises(AuditMismatch, match='Subject total'):
        audit_arithmetic(source, processed)


def test_component_max_guard_blocks_overcap():
    from school_result_processor.pipeline import recalculate
    from school_result_processor.component_caps import verify_component_caps
    source = [synthetic_student('SYN004', 'Synthetic Fourth', 'One')]
    processed, _ = recalculate(source)
    assert verify_component_caps(source, processed) > 0
    processed[0]['subjects'][8]['components']['cq'] = D('21')
    with pytest.raises(PolicyError, match='Component exceeds cap'):
        verify_component_caps(source, processed)
