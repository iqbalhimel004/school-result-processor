"""Fail-closed multi-section orchestration; all student files remain local.

Manifest example:
{
  "sections": [{"class": "Eight", "section": "Shapla", "cards": "private/class8-shapla.pdf"}],
  "expected_sections": {"Eight": ["Shapla", "Other section name"]}
}
Class Merit is produced ONLY when every expected section of that class is present.
"""
from __future__ import annotations

import argparse
import json
import re
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

from .extract_cards import extract_pdf
from .source_merit import verify_original_merit
from .independent_audit import AuditMismatch, audit_arithmetic
from .component_caps import load_profile, verify_component_caps
from .pipeline import KEYS, recalculate, write_csv
from .rules import D, Grade, PolicyError, calculate_gpa, class_6_8_groups


def _slug(s: str) -> str:
    name = re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')
    if not name:
        raise PolicyError(f'Cannot form safe directory name from {s!r}')
    return name


def _validate_source(students: list[dict]) -> None:
    """Prove the *original* cards' printed aggregate math before correction."""
    for s in students:
        rows = [{'subject': r['subject'], 'full_mark': r['full_mark'],
                 'total': r['original_total']} for r in s['subjects']]
        groups = class_6_8_groups(rows)
        reconstructed = calculate_gpa([Grade(g['grade'], g['gp']) for g in groups])
        if reconstructed != s['source_gpa']:
            raise PolicyError(f"Original source GPA mismatch on page {s['source_page']}, "
                              f"roll {s['roll']}: {s['source_gpa']} != {reconstructed}")


def process_manifest(manifest: Path, output: Path, make_pdfs: bool = True) -> dict:
    """Validate every source and expected section before writing any result output."""
    config = json.loads(manifest.read_text(encoding='utf-8'))
    sections = config.get('sections')
    if not isinstance(sections, list) or not sections:
        raise PolicyError('Manifest must contain a nonempty sections list')
    expected = config.get('expected_sections', {})
    if not isinstance(expected, dict):
        raise PolicyError('expected_sections must be an object')
    expected_norm = {}
    for class_name, section_names in expected.items():
        if not isinstance(section_names, list) or not section_names:
            raise PolicyError('expected_sections entries must be nonempty lists')
        norm = {str(x).strip().lower() for x in section_names}
        if len(norm) != len(section_names):
            raise PolicyError(f'Duplicate expected section in {class_name}')
        expected_norm[str(class_name).strip().lower()] = norm

    batches = []
    seen = set()
    ids_by_class = defaultdict(set)
    for entry in sections:
        if not isinstance(entry, dict) or not all(k in entry for k in ('class', 'section', 'cards')):
            raise PolicyError('Each section requires class, section and cards')
        wanted_class = str(entry['class']).strip().lower()
        wanted_section = str(entry['section']).strip().lower()
        key = (wanted_class, wanted_section)
        if key in seen:
            raise PolicyError(f'Duplicate section entry: {key}')
        seen.add(key)
        cards = Path(entry['cards'])
        if not cards.is_absolute():
            cards = manifest.parent / cards
        if not cards.is_file():
            raise PolicyError(f'Input cards file missing: {cards}')
        students = extract_pdf(cards)
        if not students:
            raise PolicyError('Empty cards PDF')
        for s in students:
            if (s['class'].strip().lower(), s['section'].strip().lower()) != key:
                raise PolicyError(f"Source card class/section mismatch page {s['source_page']} in {cards.name}")
            if s['id'] in ids_by_class[wanted_class]:
                raise PolicyError(f"Student ID repeated across sections of {wanted_class}: {s['id']}")
            ids_by_class[wanted_class].add(s['id'])
        if wanted_class not in ('six', 'seven', 'eight'):
            raise PolicyError(f'Class {wanted_class} not yet supported for batch grading')
        _validate_source(students)
        original_merit_check = {'status': 'NOT_SUPPLIED'}
        if entry.get('merit') is not None:
            merit_file = Path(entry['merit'])
            if not merit_file.is_absolute():
                merit_file = manifest.parent / merit_file
            if not merit_file.is_file():
                raise PolicyError(f'Original Merit List not found: {merit_file}')
            original_merit_check = verify_original_merit(merit_file, students)
        results, components = recalculate(students)
        profile_path = entry.get('profile')
        if profile_path is not None:
            profile_path = Path(profile_path)
            if not profile_path.is_absolute():
                profile_path = manifest.parent / profile_path
        approved_profile = load_profile(profile_path)
        component_cap_checks = verify_component_caps(students, results, approved_profile)
        audit = audit_arithmetic(students, results)
        batches.append({'class': wanted_class, 'section': wanted_section, 'cards': cards,
                        'students': students, 'results': results, 'components': components, 'arithmetic_audit': audit, 'component_cap_checks': component_cap_checks,
                        'original_merit_check': original_merit_check})

    for class_name, expected_names in expected_norm.items():
        actual_names = {b['section'] for b in batches if b['class'] == class_name}
        if actual_names != expected_names:
            raise PolicyError(f'Cannot publish Class Merit for {class_name}: '
                              f'expected {sorted(expected_names)}, got {sorted(actual_names)}')

    classes = defaultdict(list)
    for b in batches:
        classes[b['class']].extend(b['results'])
    for class_name, combined in classes.items():
        if class_name not in expected_norm:
            continue
        ordered = sorted(combined, key=lambda r: (-r['gpa'], -r['corrected_total'],
                                                   r['section'].casefold(), r['roll']))
        for rank, r in enumerate(ordered, 1):
            r['class_merit'] = rank

    # All sources validated. Stage the complete batch before publishing.
    if output.exists():
        raise PolicyError(f'Output already exists; choose a new path: {output}')
    output.parent.mkdir(parents=True, exist_ok=True)
    stage_parent = tempfile.TemporaryDirectory(prefix='.result-staging-', dir=output.parent)
    try:
        work_output = Path(stage_parent.name) / 'complete-batch'
        work_output.mkdir()
        summaries = []
        for b in batches:
            directory = work_output / ('class_' + _slug(b['class'])) / ('section_' + _slug(b['section']))
            if directory.exists() and any(directory.iterdir()):
                raise PolicyError(f'Refusing to overwrite an existing section output: {directory}')
        for b in batches:
            directory = work_output / ('class_' + _slug(b['class'])) / ('section_' + _slug(b['section']))
            directory.mkdir(parents=True, exist_ok=False)
            results, components = b['results'], b['components']
            write_csv(directory / 'merit_list.csv', [
                'section_merit', 'class_merit', 'student_id', 'roll', 'name', 'gpa',
                'grade', 'corrected_total', 'original_total', 'fail_count', 'pass'],
                [{**r, 'student_id': r['id']} for r in results])
            write_csv(directory / 'component_audit.csv', [
                'student_id', 'roll', 'student_name', 'subject', 'component',
                'original_mark', 'corrected_mark', 'original_subject_total',
                'corrected_subject_total', 'full_marks', 'source_page'], components)
            write_csv(directory / 'subject_grades.csv', [
                'student_id', 'roll', 'name', 'group', 'mark', 'full_mark', 'grade', 'gp'],
                [{**g, 'student_id': r['id'], 'roll': r['roll'], 'name': r['name']}
                 for r in results for g in r['groups']])
            counts = Counter('pass' if r['pass'] else 'fail' for r in results)
            info = {'class': b['class'], 'section': b['section'], 'students': len(results),
                    'pass': counts['pass'], 'fail': counts['fail'],
                    'subject_entries': sum(len(r['subjects']) for r in results),
                    'source_gpa_verified': len(b['students']),
                    'independent_arithmetic_audit': b['arithmetic_audit'],
                    'component_caps_checked': b['component_cap_checks'],
                    'original_merit_check': b['original_merit_check'],
                    'class_merit_complete': b['class'] in expected_norm,
                    'status': 'PREVIEW_NOT_OFFICIAL'}
            if make_pdfs:
                from .pdf_export import export_merit_pdf, export_cards_pdf, verify_generated_pdfs
                merit = directory / 'corrected_merit_list.pdf'
                cards = directory / 'corrected_result_cards.pdf'
                export_merit_pdf(merit, results, b['class'], b['section'])
                export_cards_pdf(cards, results, b['class'], b['section'])
                verify_generated_pdfs(merit, cards, results)
                info['pdf_verified_pages'] = {'merit': 'all', 'cards': len(results)}
            (directory / 'audit_summary.json').write_text(json.dumps(info, indent=2), encoding='utf-8')
            summaries.append(info)
        summary = {'status': 'PREVIEW_NOT_OFFICIAL', 'sections': summaries,
                   'total_students': sum(s['students'] for s in summaries),
                   'class_merit_complete': sorted(c for c in classes if c in expected_norm),
                   'class_merit_pending': sorted(c for c in classes if c not in expected_norm),
                   'warning': 'Human approval and independent external audit required before publication.'}
        (work_output / 'batch_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
        work_output.replace(output)
        return summary

    finally:
        stage_parent.cleanup()


def main() -> int:
    parser = argparse.ArgumentParser(description='Batch process multiple sections; locally stored student files only')
    parser.add_argument('--legacy-preview', action='store_true',
                        help='Explicit opt-in: legacy preview PDFs differ from approved final A4 design')
    parser.add_argument('--manifest', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--no-pdf', action='store_true')
    args = parser.parse_args()
    if not args.legacy_preview:
        print('BLOCKED: This legacy batch exports nonfinal preview design only; '
              'use school_result_processor.finalize_section for two-source final A4 PDFs. '
              'Pass --legacy-preview only for an intentionally nonfinal batch.')
        return 2
    try:
        print(json.dumps(process_manifest(args.manifest, args.output, not args.no_pdf), indent=2))
    except (PolicyError, AuditMismatch, OSError, ValueError, KeyError) as exc:
        print('BLOCKED:', exc)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
