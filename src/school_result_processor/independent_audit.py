"""Second *arithmetic* implementation: check results without using correction/ranking functions.

This intentionally shares the ORIGINAL parsed source records, so it is not an
independent PDF extraction or official third-party audit. Independent human and
PDF source auditing remain required before publishing school results.
"""
from __future__ import annotations

from decimal import Decimal, ROUND_CEILING, ROUND_HALF_EVEN


class AuditMismatch(RuntimeError):
    """Calculated output failed independent arithmetic reconciliation."""


def _independent_mark(mark):
    if mark is None:
        return None
    if isinstance(mark, bool) or not str(mark).strip():
        raise AuditMismatch(f'Invalid boolean or blank component mark: {mark!r}')
    try:
        raw = Decimal(str(mark))
    except (ArithmeticError, ValueError) as exc:
        raise AuditMismatch(f'Unparseable component mark: {mark!r}') from exc
    if not raw.is_finite() or raw < 0:
        raise AuditMismatch(f'Negative or non-finite component mark: {mark!r}')
    rounded = int(raw.to_integral_value(rounding=ROUND_CEILING))
    if 30 <= rounded <= 32:
        rounded = 33
    elif rounded in (38, 39):
        rounded = 40
    elif rounded in (48, 49):
        rounded = 50
    elif rounded in (58, 59):
        rounded = 60
    elif rounded in (68, 69):
        rounded = 70
    elif rounded in (78, 79):
        rounded = 80
    return Decimal(rounded)


def _independent_grade(total, maximum):
    score = total * 100 / maximum
    for boundary, letter, gp in [(80, 'A+', '5'), (70, 'A', '4'),
                                 (60, 'A-', '3.5'), (50, 'B', '3'),
                                 (40, 'C', '2'), (33, 'D', '1')]:
        if score >= boundary:
            return letter, Decimal(gp)
    return 'F', Decimal(0)


def audit_arithmetic(source: list[dict], processed: list[dict]) -> dict:
    if len(source) != len(processed):
        raise AuditMismatch('Student count changed')
    original = {r['id']: r for r in source}
    outputs = {r['id']: r for r in processed}
    if len(original) != len(source) or set(original) != set(outputs):
        raise AuditMismatch('Student identities missing, duplicated or substituted')
    checked_components = 0
    checked_subjects = 0
    for identity, student in original.items():
        result = outputs[identity]
        for field in ('roll', 'name', 'section', 'class', 'medium', 'shift'):
            if student.get(field) != result.get(field):
                raise AuditMismatch(f'Identity/metadata mismatch ID {identity}: {field}')
        expected_totals = []
        group_totals = {}
        group_full = {}
        for old, new in zip(student['subjects'], result['subjects'], strict=True):
            if old['subject'] != new['subject'] or old['full_mark'] != new['full_mark']:
                raise AuditMismatch(f'Subject identity/order mismatch ID {identity}')
            transformed = {}
            for key in ('cq','mcq','practical','assessment'):
                transformed[key] = _independent_mark(old[key])
                checked_components += 1
                if transformed[key] != new['components'][key]:
                    raise AuditMismatch(f'Component mismatch ID {identity} {old["subject"]} {key}')
            expected = sum((x for x in transformed.values() if x is not None), Decimal(0))
            if expected != new['total'] or expected > old['full_mark']:
                raise AuditMismatch(f'Subject total incorrect/overmaximum: {identity} {old["subject"]}')
            expected_totals.append(expected)
            checked_subjects += 1
            subject = old['subject']
            group = 'Bangla' if subject.lower().startswith(('bangla 1st', 'bangla 2nd')) else ('English' if subject.lower().startswith(('english 1st', 'english 2nd')) else subject)
            group_totals[group] = group_totals.get(group, Decimal(0)) + expected
            group_full[group] = group_full.get(group, Decimal(0)) + old['full_mark']
        if len(group_totals) != len(student['subjects']) - 2:
            raise AuditMismatch(f'Expected eight groups, got {len(group_totals)} for {identity}')
        grade_results = [_independent_grade(total, group_full[group]) for group, total in group_totals.items()]
        fail_count = sum(letter == 'F' for letter, gp in grade_results)
        if fail_count:
            gpa = Decimal('0.00')
        else:
            gpa = (sum((gp for _, gp in grade_results), Decimal(0)) / Decimal(len(group_totals))).quantize(Decimal('0.01'),rounding=ROUND_HALF_EVEN)
        if result['fail_count'] != fail_count or result['gpa'] != gpa:
            raise AuditMismatch(f'GPA/failure count mismatch ID {identity}')
        if fail_count:
            expected_overall = f'F{fail_count}'
        else:
            expected_overall = ('A+' if gpa >= 5 else 'A' if gpa >= 4
                                else 'A-' if gpa >= Decimal('3.5')
                                else 'B' if gpa >= 3 else 'C' if gpa >= 2
                                else 'D' if gpa >= 1 else 'F')
        if result.get('grade') != expected_overall:
            raise AuditMismatch(f'Overall grade mismatch ID {identity}: '
                                f'{result.get("grade")!r} vs {expected_overall!r}')
        if result['pass'] != (fail_count == 0):
            raise AuditMismatch(f'Pass/fail mismatch ID {identity}')
        if result['corrected_total'] != sum(expected_totals, Decimal(0)):
            raise AuditMismatch(f'Grand total mismatch ID {identity}')
        actual_grades = {(g['group'], g['grade'], g['gp']) for g in result['groups']}
        expected_grades = {(name if name in ('Bangla', 'English') else name.title(), letter, gp) for (name, _), (letter, gp) in zip(group_totals.items(),grade_results,strict=True)}
        if actual_grades != expected_grades:
            raise AuditMismatch(f'Grade point/group mismatch ID {identity}')
    ordered = sorted(processed, key=lambda r: (-r['gpa'], -r['corrected_total'], r['roll']))
    for rank, item in enumerate(ordered, 1):
        if item['section_merit'] != rank:
            raise AuditMismatch(f'Section Merit mismatch ID {item["id"]}')
    return {'students_verified': len(processed), 'component_cells_verified': checked_components,
            'subject_totals_verified': checked_subjects, 'gpa_verified': len(processed),
            'section_merit_verified': len(processed),
            'scope': 'Independent arithmetic from shared parsed source; external source audit still required'}
