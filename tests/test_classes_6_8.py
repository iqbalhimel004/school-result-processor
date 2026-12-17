"""Synthetic Class 6/7/8 policy, batch, approval and rollback tests."""
import json
from copy import deepcopy
from decimal import Decimal as D
from pathlib import Path

import pytest

from test_batch import synthetic_student
from school_result_processor.component_caps import builtin_profile, load_profile, verify_component_caps, suggest_profile
from school_result_processor.rules import PolicyError, grade_by_percent, class_6_8_groups
from school_result_processor.pipeline import recalculate
from school_result_processor.independent_audit import audit_arithmetic
from school_result_processor.batch import process_manifest

@pytest.mark.parametrize('cls,omit', [
    ('Six', 'Home Science'), ('Seven', 'Information and Communications Technology'),
])
def test_variable_subject_roster_and_approved_profile(tmp_path, cls, omit):
    row = deepcopy(synthetic_student('SYN-' + cls, 'Synthetic ' + cls, 'One'))
    row['class'] = cls
    row['subjects'] = [x for x in row['subjects'] if x['subject'] != omit]
    row['source_grand_total'] = sum((x['original_total'] for x in row['subjects']), D(0))
    rows = [{'subject': x['subject'], 'full_mark': x['full_mark'],
             'total': x['original_total']} for x in row['subjects']]
    assert len(class_6_8_groups(rows)) == 7
    output, _ = recalculate([row])
    assert audit_arithmetic([row], output)['students_verified'] == 1
    draft = suggest_profile([row])
    assert draft['reviewed_by_school'] is False
    file = tmp_path / 'profile.json'
    file.write_text(json.dumps(draft), encoding='utf-8')
    with pytest.raises(PolicyError, match='reviewed'):
        load_profile(file)
    caps = {r['name']: r for r in builtin_profile()}
    approved = {'reviewed_by_school': True, 'subjects': [
        {'name': s['subject'], 'full_mark': str(s['full_mark']),
         'caps': {k: str(v) for k,v in caps[s['subject'].casefold()]['caps'].items()}}
        for s in row['subjects']]}
    file.write_text(json.dumps(approved), encoding='utf-8')
    assert verify_component_caps([row], output, load_profile(file)) > 0

def test_language_150_mark_pass_boundary_and_50_mark_paper():
    assert grade_by_percent(D(49), D(150)).letter == 'F'
    assert grade_by_percent(D(50), D(150)).letter == 'D'
    assert grade_by_percent(D(16), D(50)).letter == 'F'
    assert grade_by_percent(D(17), D(50)).letter == 'D'

def test_bad_component_profile_rejected(tmp_path):
    p = tmp_path / 'broken.json'
    p.write_text(json.dumps({'reviewed_by_school': True, 'subjects': [
        {'name': f'Paper {i}', 'full_mark': 50, 'caps': {'cq': 20, 'mcq': 10}}
        for i in range(5)]}), encoding='utf-8')
    with pytest.raises(PolicyError, match='sum'):
        load_profile(p)

def test_multi_class_batch_with_reviewed_profiles_and_variable_subjects(tmp_path, monkeypatch):
    specs = {p['name']: p for p in builtin_profile()}
    students, entries = [], []
    for cls, section, code, omit in [
        ('Six', 'One', 'six', 'Home Science'),
        ('Seven', 'Two', 'seven', 'Information and Communications Technology'),
    ]:
        student = synthetic_student('SYN-' + cls, 'Synthetic ' + cls, section)
        student['class'] = cls
        student['subjects'] = [r for r in student['subjects'] if r['subject'] != omit]
        student['source_grand_total'] = sum((r['original_total'] for r in student['subjects']), D(0))
        students.append(student)
        template = {'reviewed_by_school': True, 'subjects': [
            {'name': r['subject'], 'full_mark': str(r['full_mark']),
             'caps': {k: str(v) for k,v in specs[r['subject'].casefold()]['caps'].items()}}
            for r in student['subjects']]}
        (tmp_path / f'{code}.profile.json').write_text(json.dumps(template), encoding='utf-8')
        (tmp_path / f'{code}.pdf').write_bytes(b'synthetic placeholder')
        entries.append({'class': cls, 'section': section, 'cards': f'{code}.pdf',
                        'profile': f'{code}.profile.json'})
    manifest = tmp_path / 'manifest.json'
    manifest.write_text(json.dumps({'sections': entries, 'expected_sections':
                                      {'Six': ['One'], 'Seven': ['Two']}}), encoding='utf-8')
    monkeypatch.setattr('school_result_processor.batch.extract_pdf',
                        lambda path: [deepcopy(students[0] if Path(path).stem == 'six' else students[1])])
    result = process_manifest(manifest, tmp_path / 'private-output')
    assert result['total_students'] == 2
    assert result['class_merit_complete'] == ['seven', 'six']
    for cls, sec in [('six', 'one'), ('seven', 'two')]:
        root = tmp_path / 'private-output' / f'class_{cls}' / f'section_{sec}'
        assert (root / 'corrected_merit_list.pdf').is_file()
        assert (root / 'corrected_result_cards.pdf').is_file()

def test_atomic_batch_no_partial_output_on_pdf_error(tmp_path, monkeypatch):
    original = synthetic_student('SYN-ERR', 'Synthetic Failure', 'One')
    (tmp_path / 'one.pdf').write_bytes(b'synthetic placeholder')
    manifest = tmp_path / 'manifest.json'
    manifest.write_text(json.dumps({'sections': [
        {'class': 'Eight', 'section': 'One', 'cards': 'one.pdf'}]}), encoding='utf-8')
    monkeypatch.setattr('school_result_processor.batch.extract_pdf', lambda p: [deepcopy(original)])
    def fail(*args, **kwargs):
        raise OSError('Synthetic PDF write failure')
    monkeypatch.setattr('school_result_processor.pdf_export.export_cards_pdf', fail)
    with pytest.raises(OSError, match='Synthetic PDF write failure'):
        process_manifest(manifest, tmp_path / 'published')
    assert not (tmp_path / 'published').exists()
    assert not list(tmp_path.glob('.result-staging-*'))
