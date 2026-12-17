"""Regression for concrete Antigravity independent-audit findings (synthetic only)."""
from copy import deepcopy
from decimal import Decimal as D
from pathlib import Path

import fitz
import pytest
from PIL import Image
from reportlab import __file__ as reportlab_path

from school_result_processor.component_caps import suggest_profile
from school_result_processor.final_a4 import FinalA4Design, LayoutError, _font_setup
from school_result_processor.independent_audit import AuditMismatch, _independent_mark, audit_arithmetic
from school_result_processor.pipeline import recalculate
from school_result_processor.rules import PolicyError
from school_result_processor.source_merit import extract_original_merit
from test_batch import synthetic_student
from test_final_a4 import _assets, _student

FONT_DIR=Path(reportlab_path).parent/'fonts'


def test_independent_auditor_rejects_mutated_grade_and_metadata():
    source=[synthetic_student('SYN-AUD','Synthetic Audit','One')]
    expected,_=recalculate(source)
    assert audit_arithmetic(source,expected)['students_verified']==1
    bad=deepcopy(expected)
    bad[0]['grade']='F1'
    with pytest.raises(AuditMismatch,match='Overall grade mismatch'):
        audit_arithmetic(source,bad)
    for key,value in [('class','Nine'),('medium','Other'),('shift','Night')]:
        bad=deepcopy(expected)
        bad[0][key]=value
        with pytest.raises(AuditMismatch,match='metadata mismatch'):
            audit_arithmetic(source,bad)


@pytest.mark.parametrize('value',[-1,'-0.01','NaN','Infinity','','  ',True])
def test_independent_arithmetic_rejects_invalid_source_components(value):
    with pytest.raises(AuditMismatch):
        _independent_mark(value)


def test_mixed_subject_counts_raise_policy_error_not_index_error():
    source=[synthetic_student('SYN1','Synthetic One','One'),
            synthetic_student('SYN2','Synthetic Two','One',2)]
    source[1]['subjects'].pop()
    with pytest.raises(PolicyError,match='Inconsistent subject count'):
        suggest_profile(source)


def test_4digit_roll_is_extracted_from_original_merit(tmp_path):
    from test_source_merit import make_pdf
    source=synthetic_student('SYN1001','Four Digit Synthetic Student','One',1001)
    out=tmp_path/'merit.pdf'
    make_pdf(out,source)
    rows=extract_original_merit(out,10)
    assert len(rows)==1 and rows[0]['roll']==1001
    assert rows[0]['name']=='Four Digit Synthetic Student'


def test_original_merit_accepts_names_wrapped_into_two_lines(tmp_path):
    source=synthetic_student('SYN24','Synthetic Long Name Wrapped','One')
    file=tmp_path/'wrapped.pdf'
    doc=fitz.open();page=doc.new_page(width=1191,height=842)
    y=150
    page.insert_text((52,y),'Synthetic Long Name',fontsize=9)
    page.insert_text((52,y+7),'Wrapped',fontsize=9)
    page.insert_text((250,y),str(source['roll']),fontsize=9)
    for i,subject in enumerate(source['subjects']):
        page.insert_text((299+i*59.5,y),f"{subject['original_total']:.2f}",fontsize=9)
    page.insert_text((897,y),f"{source['source_grand_total']:.2f}",fontsize=9)
    page.insert_text((968,y),'3.00',fontsize=9)
    page.insert_text((1028,y),'(B)',fontsize=9)
    page.insert_text((1091,y),'1',fontsize=9)
    doc.save(file);doc.close()
    rows=extract_original_merit(file,10)
    assert len(rows)==1 and rows[0]['name']=='Synthetic Long Name Wrapped'


def test_long_merit_names_wrap_and_legend_matches_subject_profile(tmp_path):
    pdf,sig=_assets(tmp_path)
    student=_student(1)
    student['name']='Custom Six Learner With Long Name Number 1'
    student['subjects'][6]['subject']='Agriculture'
    for group in student['groups']:
        if group['group']=='Bangladesh and Global Studies':
            group['group']='Agriculture'
    engine=FinalA4Design([student],pdf,sig,FONT_DIR/'Vera.ttf',FONT_DIR/'VeraBd.ttf',
        short_labels=['BN1','BN2','EN1','EN2','Math','Sci','Agri','Rel','Home'])
    cards=tmp_path/'cards.pdf'; merit=tmp_path/'merit.pdf'
    engine.cards(cards);engine.merit(merit)
    assert engine.verify(cards,merit)['merit_all_cells']==15
    text=fitz.open(merit)[0].get_text()
    assert 'BGS = Bangladesh' not in text
    assert 'Agri = Agriculture' in text
    assert 'Custom Six Learner With Long Name Number 1' in ' '.join(text.split())


def test_edited_comment_lock_flag_is_detected(tmp_path):
    pdf,sig=_assets(tmp_path)
    engine=FinalA4Design([_student(1)],pdf,sig,FONT_DIR/'Vera.ttf',FONT_DIR/'VeraBd.ttf',
                         short_labels=['BN1','BN2','EN1','EN2','Math','Sci','BGS','Rel','Home'])
    cards=tmp_path/'cards.pdf';merit=tmp_path/'merit.pdf'
    engine.cards(cards);engine.merit(merit)
    assert engine.verify(cards,merit)['students']==1
    with fitz.open(cards) as doc:
        page=doc[0]  # keep the owning page alive while mutating its widget
        widget=next(page.widgets())
        widget.field_flags|=1
        widget.update()
        doc.saveIncr()
    with pytest.raises(LayoutError,match='read-only editable comment'):
        engine.verify(cards,merit)


def test_signature_substitution_with_same_image_count_is_detected(tmp_path):
    pdf,sig=_assets(tmp_path)
    engine=FinalA4Design([_student(1)],pdf,sig,FONT_DIR/'Vera.ttf',FONT_DIR/'VeraBd.ttf',
                         short_labels=['BN1','BN2','EN1','EN2','Math','Sci','BGS','Rel','Home'])
    cards=tmp_path/'cards.pdf';merit=tmp_path/'merit.pdf'
    engine.cards(cards);engine.merit(merit)
    with fitz.open(cards) as doc:
        page=doc[0]
        images=page.get_image_info(xrefs=True)
        sig_xref=max(images,key=lambda v:v['bbox'][1])['xref']
        replacement=tmp_path/'fake.png'
        Image.new('RGB',(100,50),(0,0,0)).save(replacement)
        page.replace_image(sig_xref,filename=str(replacement))
        doc.saveIncr()
    with pytest.raises(LayoutError,match='image'):
        engine.verify(cards,merit)


def test_font_registration_is_keyed_to_each_actual_file():
    a=_font_setup(FONT_DIR/'Vera.ttf',FONT_DIR/'VeraBd.ttf')
    b=_font_setup(FONT_DIR/'VeraIt.ttf',FONT_DIR/'VeraBd.ttf')
    assert a[0]!=b[0] and a[1]==b[1]
