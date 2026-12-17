"""Two-source Class 6-8 official-layout PDF authoring (offline, private, fail-closed)."""
from __future__ import annotations

import argparse
import json
import os
import tempfile
from collections import Counter
from pathlib import Path

BUNDLED_SIGNATURE = Path(__file__).resolve().parent / 'assets' / 'headteacher_signature.png'

from .component_caps import load_profile, verify_component_caps
from .extract_cards import extract_pdf
from .independent_audit import audit_arithmetic, AuditMismatch
from .pipeline import recalculate, write_csv
from .rules import Grade, PolicyError, calculate_gpa, class_6_8_groups
from .source_merit import verify_original_merit
from .final_a4 import FinalA4Design, LayoutError


def _fonts(regular: Path | None, bold: Path | None) -> tuple[Path,Path]:
    roots=[Path('/usr/share/fonts/truetype/lato'),Path('C:/Windows/Fonts'),Path.home() / 'AppData/Local/Microsoft/Windows/Fonts']
    r=regular or next((d/f for d in roots for f in ('Lato-Regular.ttf','lato.ttf') if (d/f).is_file()),None)
    b=bold or next((d/f for d in roots for f in ('Lato-Bold.ttf','latob.ttf') if (d/f).is_file()),None)
    if r is None or b is None:
        raise PolicyError('Lato Regular and Bold fonts required. Pass --font-regular/--font-bold.')
    return Path(r),Path(b)


def finalize(cards: Path, merit: Path, signature: Path | None, output: Path,
             profile: Path | None=None, regular_font: Path | None=None,
             bold_font: Path | None=None, exam_year: str | None=None) -> dict:
    """Validate BOTH originals and calculation, stage outputs atomically, verify all PDF cells."""
    if not cards.is_file() or not merit.is_file():
        raise PolicyError('Both original Result Card and Merit List PDFs are mandatory')
    signature = (Path(signature) if signature is not None else
                 Path(os.environ['SCHOOL_RESULT_SIGNATURE']) if os.environ.get('SCHOOL_RESULT_SIGNATURE')
                 else BUNDLED_SIGNATURE)
    if not signature.is_file():
        raise PolicyError(f'Principal signature missing: {signature}')
    if output.exists():
        raise PolicyError(f'Refusing to overwrite existing output: {output}')
    original=extract_pdf(cards)
    if not original:
        raise PolicyError('Original result cards contain no students')
    class_names={s['class'].strip().lower() for s in original}
    sections={s['section'].strip().lower() for s in original}
    if len(class_names)!=1 or not class_names.issubset({'six','seven','eight'}) or len(sections)!=1:
        raise PolicyError(f'This processor handles one Class 6-8 section at a time: {class_names}, {sections}')
    source_years={str(s.get('exam_year') or '') for s in original}
    if len(source_years) != 1 or not next(iter(source_years)):
        raise PolicyError(f'Original result cards have missing/inconsistent exam years: {source_years}')
    source_year=next(iter(source_years))
    if exam_year is not None and str(exam_year) != source_year:
        raise PolicyError(f'Exam year mismatch: original PDFs={source_year}, requested={exam_year}')
    exam_year=source_year
    cross_check=verify_original_merit(merit,original)
    for student in original:
        groups=class_6_8_groups([{'subject':s['subject'],'full_mark':s['full_mark'],'total':s['original_total']}
                                 for s in student['subjects']])
        baseline=calculate_gpa([Grade(g['grade'],g['gp']) for g in groups])
        if baseline!=student['source_gpa']:
            raise PolicyError(f'Original GPA mismatch roll {student["roll"]}')
    processed, components=recalculate(original)
    caps=load_profile(profile)
    caps_checked=verify_component_caps(original,processed,caps)
    audit=audit_arithmetic(original,processed)
    short_labels=None
    if profile is not None:
        data=json.loads(profile.read_text(encoding='utf-8'))
        short_labels=[s['short_label'] for s in data['subjects']] if all('short_label' in s for s in data['subjects']) else None
    fonts=_fonts(regular_font,bold_font)
    template=FinalA4Design(processed,cards,signature,*fonts,exam_year=exam_year,short_labels=short_labels)
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.school-result-final-',dir=output.parent) as stage:
        base=Path(stage)/'documents'
        base.mkdir()
        section=processed[0]['section'].replace(' ','_')
        cls=processed[0]['class'].replace(' ','_')
        cards_out=base/f'Class_{cls}_{section}_Final_Result_Cards_A4.pdf'
        merit_out=base/f'Class_{cls}_{section}_Final_Merit_List_A4.pdf'
        template.cards(cards_out)
        template.merit(merit_out)
        pdf_check=template.verify(cards_out,merit_out)
        write_csv(base/'merit_list.csv',[
            'section_merit','student_id','roll','name','gpa','grade','corrected_total',
            'original_total','fail_count','pass','class_merit'],
            [{**s,'student_id':s['id']} for s in processed])
        write_csv(base/'component_audit.csv',[
            'student_id','roll','student_name','subject','component','original_mark',
            'corrected_mark','original_subject_total','corrected_subject_total','full_marks','source_page'],components)
        info={'status':'COMPLETE_SECTION_FINAL_A4', 'class':processed[0]['class'],
              'section':processed[0]['section'],'exam_year':exam_year,'students':len(processed),
              'pass':sum(s['pass'] for s in processed),'fail':sum(not s['pass'] for s in processed),
              'comment_counts':dict(Counter(('PASS' if s['fail_count']==0 else 'FAILED (PROMOTED)' if s['fail_count']==1 else 'FAILED (SPECIALLY PROMOTED)' if s['fail_count']==2 else 'FAILED') for s in processed)),
              'source_merit_audit':cross_check,'component_caps_checked':caps_checked,
              'reconstructed_arithmetic_audit':audit,'rendered_pdf_audit':pdf_check,
              'class_merit':'NOT_INCLUDED_SECTIONS_ONLY',
              'signature_source':('bundled asset' if signature.resolve() == BUNDLED_SIGNATURE.resolve() else 'explicit authorized override')}
        (base/'verification.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
        base.replace(output)
        return info


def main() -> int:
    parser=argparse.ArgumentParser(description='Reproducible A4 result PDFs from two original Class 6-8 PDFs')
    parser.add_argument('--cards',type=Path,required=True,help='Original individual Result Cards PDF')
    parser.add_argument('--merit',type=Path,required=True,help='Original Merit List PDF')
    parser.add_argument('--signature',type=Path,help='Optional signature override; bundled school signature used by default')
    parser.add_argument('--output',type=Path,required=True,help='Fresh private output directory')
    parser.add_argument('--profile',type=Path,help='Reviewed component cap and subject profile JSON')
    parser.add_argument('--font-regular',type=Path)
    parser.add_argument('--font-bold',type=Path)
    parser.add_argument('--year',default=None,help='Optional override check; must equal source exam year')
    args=parser.parse_args()
    sign=args.signature
    try:
        print(json.dumps(finalize(args.cards,args.merit,sign,args.output,args.profile,
                                  args.font_regular,args.font_bold,args.year),ensure_ascii=False,indent=2))
    except (PolicyError,LayoutError,AuditMismatch,OSError,ValueError,KeyError) as exc:
        print(f'BLOCKED: {exc}')
        return 2
    return 0

if __name__=='__main__':
    raise SystemExit(main())
