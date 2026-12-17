"""Teacher-reviewed component profiles for Class 6-8 result processing.

Do not infer official CQ/MCQ/practical maxima from observed student marks.
A built-in profile is validated only for the original Shapla layout.
Other layouts require a separately reviewed local JSON profile.
"""
from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

from .rules import PolicyError

PROFILE = [
    ('bangla 1st paper', 100, {'cq': 56, 'mcq': 24, 'assessment': 20}),
    ('bangla 2nd paper', 50, {'cq': 28, 'mcq': 12, 'assessment': 10}),
    ('english 1st paper', 100, {'cq': 80, 'assessment': 20}),
    ('english 2nd paper', 50, {'cq': 40, 'assessment': 10}),
    ('mathmaties', 100, {'cq': 56, 'mcq': 24, 'assessment': 20}),
    ('science', 100, {'cq': 56, 'mcq': 24, 'assessment': 20}),
    ('bangladesh and global studies', 100, {'cq': 56, 'mcq': 24, 'assessment': 20}),
    ('religion', 100, {'cq': 56, 'mcq': 24, 'assessment': 20}),
    ('information and communications technology', 50, {'cq': 20, 'practical': 20, 'assessment': 10}),
    ('home science', 50, {'practical': 40, 'assessment': 10}),
]
FIELDS = ('cq', 'mcq', 'practical', 'assessment')

def norm(value: str) -> str:
    return ' '.join(value.casefold().split())

def builtin_profile():
    return [
        {'name': name, 'full_mark': Decimal(full),
         'caps': {k: Decimal(v) for k, v in caps.items()}}
        for name, full, caps in PROFILE
    ]

def load_profile(path: Path | None = None):
    if path is None:
        return builtin_profile()
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    if not isinstance(data, dict) or not isinstance(data.get('subjects'), list):
        raise PolicyError('Profile requires a subjects array')
    if data.get('reviewed_by_school') is not True:
        raise PolicyError('Profile is not marked reviewed_by_school=true')
    rows = []
    for obj in data['subjects']:
        if not isinstance(obj, dict) or not isinstance(obj.get('caps'), dict):
            raise PolicyError('Every subject must explicitly list component caps')
        name = str(obj.get('name', '')).strip()
        if not name or any(k not in FIELDS for k in obj['caps']):
            raise PolicyError('Invalid subject name/cap key')
        full = Decimal(str(obj.get('full_mark')))
        if not full.is_finite() or full not in (Decimal(50), Decimal(100)):
            raise PolicyError(f'Unsupported subject full mark for {name}')
        caps = {}
        for key, raw in obj['caps'].items():
            try:
                val = Decimal(str(raw))
            except Exception as exc:
                raise PolicyError(f'Unreviewed/non-numeric cap for {name}/{key}') from exc
            if not val.is_finite() or val < 0 or val > full:
                raise PolicyError(f'Invalid component cap for {name}/{key}')
            caps[key] = val
        if not caps or sum(caps.values(), Decimal(0)) != full:
            raise PolicyError(f'Component caps must sum to full marks for {name}')
        rows.append({'name': name, 'full_mark': full, 'caps': caps})
    if len({norm(r['name']) for r in rows}) != len(rows):
        raise PolicyError('Duplicate subject names in profile')
    if len(rows) < 5:
        raise PolicyError('Profile has too few subjects')
    return rows

def verify_component_caps(source: list[dict], processed: list[dict], profile=None) -> int:
    """Validate the complete approved subject structure and each numeric cap."""
    profile = builtin_profile() if profile is None else profile
    if len(source) != len(processed):
        raise PolicyError('Profile verification: student count mismatch')
    indexed = {r['id']: r for r in processed}
    checked = 0
    for student in source:
        result = indexed[student['id']]
        if len(student['subjects']) != len(profile):
            raise PolicyError('Source subject count does not match approved profile')
        for index, (original, corrected, spec) in enumerate(zip(
                student['subjects'], result['subjects'], profile, strict=True)):
            if norm(original['subject']) != norm(spec['name']) or original['full_mark'] != spec['full_mark']:
                raise PolicyError(f'Unapproved subject/mark layout for roll {student["roll"]}, '
                                  f'row {index+1}: {original["subject"]!r}. Provide a reviewed profile.')
            for field in FIELDS:
                old = original.get(field)
                new = corrected['components'].get(field)
                if old is None and new is None:
                    if field in spec['caps']:
                        raise PolicyError(f'Missing required mark: roll {student["roll"]} {original["subject"]} {field}')
                    continue
                if old is None or new is None or field not in spec['caps']:
                    raise PolicyError(f'Unexpected/missing component: roll {student["roll"]} {original["subject"]} {field}')
                checked += 1
                cap = spec['caps'][field]
                if old > cap or new > cap:
                    raise PolicyError(f'Component exceeds cap: roll {student["roll"]}, '
                                      f'{original["subject"]} {field}, original={old}, corrected={new}, cap={cap}')
    return checked

def suggest_profile(students: list[dict]) -> dict:
    """Create an unapproved template with observed maxima, not invented policy."""
    if not students:
        raise PolicyError('No students')
    names = [s['subject'] for s in students[0]['subjects']]
    expected = [(r['subject'], r['full_mark']) for r in students[0]['subjects']]
    for student in students:
        actual = [(r['subject'], r['full_mark']) for r in student['subjects']]
        if actual != expected:
            raise PolicyError(f'Inconsistent subject count/order/full marks for roll {student.get("roll")}')
    template = []
    for ix, row in enumerate(students[0]['subjects']):
        observed = {}
        for key in FIELDS:
            values = [s['subjects'][ix].get(key) for s in students]
            if any(s['subjects'][ix]['subject'] != names[ix] for s in students):
                raise PolicyError('Subject names differ between students')
            if any(v is not None for v in values):
                if any(v is None for v in values):
                    raise PolicyError('Mixed N/A and numeric values; review needed')
                observed[key] = max(v for v in values)
        template.append({'name': row['subject'], 'full_mark': str(row['full_mark']),
                         'caps': {key: 'REVIEW_ME' for key in observed},
                         'largest_observed_original_mark': {k: str(v) for k, v in observed.items()}})
    return {'reviewed_by_school': False, 'subjects': template,
            'warning': 'Replace REVIEW_ME with official component maxima, then mark reviewed_by_school=true only after review.'}
