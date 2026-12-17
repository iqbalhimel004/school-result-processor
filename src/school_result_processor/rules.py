"""Pure, deterministic calculation functions. No I/O and no student data."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_CEILING, ROUND_HALF_EVEN

D = Decimal
SPECIAL = {30: 33, 31: 33, 32: 33, 38: 40, 39: 40,
           48: 50, 49: 50, 58: 60, 59: 60, 68: 70, 69: 70,
           78: 80, 79: 80}


class PolicyError(ValueError):
    """An unresolved policy or input inconsistency; stop official publication."""


def correct_component(value: str | int | float | Decimal | None) -> Decimal | None:
    """Ceil fractional scores then apply ONLY specified promotions.

    Examples: 29.20->33, 37.8->40, 88.6->89, 89->89, 99->99.
    0 is unchanged; blank/N/A are preserved as None. Floats are stringified
    before Decimal construction to avoid IEEE rounding artifacts.
    """
    if value is None or str(value).strip().upper() in {'', 'N/A', 'NA', 'NONE'}:
        return None
    v = D(str(value))
    if not v.is_finite() or v < 0:
        raise PolicyError(f"Invalid mark: {value!r}")
    ceil = int(v.to_integral_value(rounding=ROUND_CEILING))
    return D(SPECIAL.get(ceil, ceil))


def decimal_2(value: Decimal) -> Decimal:
    return value.quantize(D('0.01'), rounding=ROUND_HALF_EVEN)


@dataclass(frozen=True)
class Grade:
    letter: str
    point: Decimal


def grade_by_percent(mark: Decimal, maximum: Decimal) -> Grade:
    if maximum <= 0 or mark < 0 or mark > maximum:
        raise PolicyError(f"Mark outside maximum: {mark}/{maximum}")
    percent = mark * 100 / maximum
    if percent >= 80:
        return Grade('A+', D('5'))
    if percent >= 70:
        return Grade('A', D('4'))
    if percent >= 60:
        return Grade('A-', D('3.5'))
    if percent >= 50:
        return Grade('B', D('3'))
    if percent >= 40:
        return Grade('C', D('2'))
    if percent >= 33:
        return Grade('D', D('1'))
    return Grade('F', D('0'))


def corrected_subject_total(components: dict[str, Decimal | None], full_mark: Decimal) -> Decimal:
    """No secondary special promotion on Subject Total."""
    present = [v for v in components.values() if v is not None]
    if not present:
        raise PolicyError('Subject has no numeric components')
    result = sum(present, D('0'))
    if result > full_mark:
        raise PolicyError(f"Corrected components sum {result} exceeds subject full mark {full_mark}")
    return result


def group_grade(paper_scores: list[Decimal], full_marks: list[Decimal]) -> Grade:
    return grade_by_percent(sum(paper_scores, D('0')), sum(full_marks, D('0')))


def class_6_8_groups(records: list[dict]) -> list[dict]:
    """Group Bangla 1+2, English 1+2, six other subjects.

    Requires exactly the ten Shapla-like subjects, not merely positions.
    """
    if len(records) != 10:
        raise PolicyError(f'Expected ten subject rows, got {len(records)}')
    def norm(x: str) -> str:
        return ' '.join(x.lower().split())
    names = [norm(r['subject']) for r in records]
    if len(set(names)) != 10:
        raise PolicyError('Duplicate subjects')
    def type_of(n):
        if n.startswith('bangla 1st'): return 'Bangla'
        if n.startswith('bangla 2nd'): return 'Bangla'
        if n.startswith('english 1st'): return 'English'
        if n.startswith('english 2nd'): return 'English'
        return n.title()
    groups = {}
    for r in records:
        key = type_of(norm(r['subject']))
        groups.setdefault(key, []).append(r)
    if len(groups) != 8 or len(groups.get('Bangla', [])) != 2 or len(groups.get('English', [])) != 2:
        raise PolicyError(f'Unexpected group layout: {list(groups)}')
    out = []
    for name, rows in groups.items():
        # Pass and grade for combined 150-mark groups are based on combined total.
        full = sum((r['full_mark'] for r in rows), D('0'))
        total = sum((r['total'] for r in rows), D('0'))
        grade = grade_by_percent(total, full)
        out.append({'group': name, 'mark': total, 'full_mark': full,
                    'grade': grade.letter, 'gp': grade.point})
    return out


def calculate_gpa(grades: list[Grade]) -> Decimal:
    if not grades:
        raise PolicyError('No grade-bearing groups')
    if any(g.letter == 'F' for g in grades):
        return D('0.00')
    return decimal_2(sum((g.point for g in grades), D('0')) / D(len(grades)))


def overall_letter(gpa: Decimal) -> str:
    if gpa == 0: return 'F'
    if gpa >= 5: return 'A+'
    if gpa >= 4: return 'A'
    if gpa >= D('3.5'): return 'A-'
    if gpa >= 3: return 'B'
    if gpa >= 2: return 'C'
    if gpa >= 1: return 'D'
    return 'F'


def class_9_component_pass(components: dict[str, Decimal | None], assessment_mode: str) -> tuple[bool, list[str]]:
    """Class 9 component-pass policy; only for relevant 100-mark subjects.

    Other Class 9 subjects must have their own confirmed configuration.
    """
    requirements = {
        'science_practical': {'cq': D('17'), 'mcq': D('8'), 'practical': D('8')},
        'humanities_business': {'cq': D('23'), 'mcq': D('10')},
    }
    if assessment_mode not in requirements:
        raise PolicyError(f'Unknown Class 9 assessment mode: {assessment_mode!r}')
    misses = [k for k, threshold in requirements[assessment_mode].items()
              if components.get(k) is None or components[k] < threshold]
    return not misses, misses
