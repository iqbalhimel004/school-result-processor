"""School-specific caps for the *validated* native-text 800-mark card profile.

80%-scaled exam components (and their assessment allowances) are not free to
exceed these caps. This configuration must NOT be assumed for new layouts.
"""
from __future__ import annotations

from decimal import Decimal

from .rules import PolicyError

# Exact known Shapla profile, with component caps AFTER 80% scaling.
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


def verify_component_caps(source: list[dict], processed: list[dict]) -> int:
    if len(source) != len(processed):
        raise PolicyError('Profile verification: student count mismatch')
    indexed = {r['id']: r for r in processed}
    checked = 0
    for student in source:
        result = indexed[student['id']]
        for index, (original, corrected) in enumerate(zip(student['subjects'], result['subjects'], strict=True)):
            expected_name, full_mark, caps = PROFILE[index]
            actual = ' '.join(original['subject'].lower().split())
            if actual != expected_name or original['full_mark'] != Decimal(full_mark):
                raise PolicyError(f'Unsupported subject/mark layout for roll {student["roll"]}, '
                                  f'subject {index+1}: {original["subject"]!r}. A new verified profile is required.')
            for field in ('cq', 'mcq', 'practical', 'assessment'):
                old = original.get(field)
                new = corrected['components'].get(field)
                if old is None and new is None:
                    continue
                if old is None or new is None or field not in caps:
                    raise PolicyError(f'Unexpected component in {original["subject"]} {field}, roll {student["roll"]}')
                checked += 1
                cap = Decimal(caps[field])
                if old > cap or new > cap:
                    raise PolicyError(f'Component exceeds cap: roll {student["roll"]}, '
                                      f'{original["subject"]} {field}, original={old}, corrected={new}, cap={cap}')
    return checked
