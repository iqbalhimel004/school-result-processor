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
    0 is unchanged; explicit N/A or None is non-applicable. Blank,
    boolean and non-numeric values are invalid, never silently treated as N/A.
    Floats are stringified before Decimal conversion to avoid IEEE artifacts.
    """
    if value is None:
        return None
    if isinstance(value, bool):
        raise PolicyError(f"Boolean is not a mark: {value!r}")
    raw = str(value).strip()
    if not raw:
        raise PolicyError("Blank mark is not N/A; inspect the original source")
    if raw.upper() in {'N/A', 'NA', 'NONE'}:
        return None
    try:
        v = D(raw)
    except (ArithmeticError, ValueError) as exc:
        raise PolicyError(f"Unparseable mark: {value!r}") from exc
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
    """Apply the same pass/GPA rules to any approved Class 6-8 roster.

    Bangla/English 1st+2nd papers are combined into 150-mark groups.
    Remaining 50/100-mark subjects count as separate groups.
    """
    if len(records) < 5:
        raise PolicyError(f'Unexpectedly short subject roster: {len(records)}')
    def norm(value: str) -> str:
        return ' '.join(value.casefold().split())
    names = [norm(r['subject']) for r in records]
    if len(set(names)) != len(names):
        raise PolicyError('Duplicate subjects')
    groups: dict[str, list[dict]] = {}
    counts = {'bangla 1st': 0, 'bangla 2nd': 0, 'english 1st': 0, 'english 2nd': 0}
    for row, name in zip(records, names):
        for prefix in counts:
            if name.startswith(prefix):
                counts[prefix] += 1
                break
        group = ('Bangla' if name.startswith(('bangla 1st', 'bangla 2nd'))
                 else 'English' if name.startswith(('english 1st', 'english 2nd'))
                 else row['subject'].strip().title())
        if row['full_mark'] not in (D('50'), D('100')):
            raise PolicyError(f'Unsupported paper maximum: {row["subject"]}: {row["full_mark"]}')
        groups.setdefault(group, []).append(row)
    if any(v != 1 for v in counts.values()):
        raise PolicyError(f'Expected one of each Bangla and English paper: {counts}')
    if sum((r['full_mark'] for r in groups['Bangla']), D(0)) != D('150') or \
       sum((r['full_mark'] for r in groups['English']), D(0)) != D('150'):
        raise PolicyError('Bangla and English 1st+2nd must each total 150 marks')
    if any(len(rows) != 1 for group, rows in groups.items() if group not in ('Bangla', 'English')):
        raise PolicyError('Duplicate non-language grade group')
    if len(groups) != len(records) - 2:
        raise PolicyError('Unexpected subject group count')
    out = []
    for name, rows in groups.items():
        full = sum((r['full_mark'] for r in rows), D(0))
        total = sum((r['total'] for r in rows), D(0))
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
