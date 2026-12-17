"""Synthetic, privacy-safe visual and numeric tests for approved A4 template."""
from decimal import Decimal as D
from io import BytesIO
from pathlib import Path

import fitz
from PIL import Image, ImageDraw
from reportlab.lib.pagesizes import A4, landscape

from school_result_processor.final_a4 import FinalA4Design, LayoutError, comment


def _assets(tmp):
    fake_header = Image.new('RGB', (975, 136), (255, 255, 255))
    ImageDraw.Draw(fake_header).rectangle((0, 0, 136, 135), fill=(151, 235, 220))
    ImageDraw.Draw(fake_header).text((220, 35), 'SYNTHETIC SCHOOL LOGO', fill='black')
    data=BytesIO();fake_header.save(data, format='PNG')
    pdf=tmp/'original-synthetic-result-card.pdf'
    doc=fitz.open();page=doc.new_page(width=792,height=612)
    page.insert_image(fitz.Rect(34,24,758,124),stream=data.getvalue())
    doc.save(pdf);doc.close()
    sig=tmp/'synthetic-signature.png'
    im=Image.new('RGBA',(300,90),(255,255,255,0))
    ImageDraw.Draw(im).line([(20,50),(65,18),(115,52),(160,10),(185,40),(240,11)], fill=(0,0,0,255),width=4)
    im.save(sig)
    return pdf,sig

SUBJECTS=['Bangla 1st Paper','Bangla 2nd Paper','English 1st Paper','English 2nd Paper',
          'Mathmaties','Science','Bangladesh and Global Studies','Religion','Home Science']
FULL=[100,50,100,50,100,100,100,100,50]


def _student(roll=1,fail=None):
    subjects=[]
    for name,full in zip(SUBJECTS,FULL):
        score=D(full)/2
        if fail=='science' and name=='Science':score=D(32)
        if fail=='bangla' and name.startswith(('Bangla 1st','Bangla 2nd')):score=D(15)
        subjects.append({'subject':name,'full_mark':D(full),'total':score,
                         'components':{'cq':score,'mcq':None,'practical':None,'assessment':None}})
    groups=[]
    for name,indices in [('Bangla',[0,1]),('English',[2,3])]+[(SUBJECTS[i],[i]) for i in range(4,9)]:
        mark=sum((subjects[i]['total'] for i in indices),D(0))
        total=sum((subjects[i]['full_mark'] for i in indices),D(0))
        failed=mark*100/total<33
        groups.append({'group':name,'mark':mark,'full_mark':total,
                       'grade':'F' if failed else 'B','gp':D(0) if failed else D(3)})
    fails=sum(g['grade']=='F' for g in groups)
    return {'class':'Seven','section':'Lotus','id':f'SYN-ID-{roll}',
            'name':f'Synthetic Learner {roll}','roll':roll,'section_merit':roll,
            'medium':'Bangla Medium','shift':'Day',
            'corrected_total':sum((s['total'] for s in subjects),D(0)),
            'gpa':D(0 if fails else 3),'grade':f'F{fails}' if fails else 'B',
            'pass':fails==0,'fail_count':fails,'subjects':subjects,'groups':groups}


def test_synthetic_final_layout_all_cells_and_comments(tmp_path):
    pdf,sig=_assets(tmp_path)
    from reportlab import __file__ as reportlab_path
    root=Path(reportlab_path).parent/'fonts'
    fonts=(root/'Vera.ttf',root/'VeraBd.ttf')
    data=[_student(1),_student(2,fail='science'),_student(3,fail='bangla')]
    engine=FinalA4Design(data,pdf,sig,*fonts,short_labels=['BN1','BN2','EN1','EN2','Math','Sci','BGS','Rel','Home'])
    cards=tmp_path/'cards.pdf'; merit=tmp_path/'merit.pdf'
    engine.cards(cards);engine.merit(merit)
    info=engine.verify(cards,merit)
    assert info['students']==3
    assert info['card_numeric_cells']==297  # all 11 columns, including Subject Name
    assert info['merit_subject_cells']==27
    assert info['merit_all_cells']==3*(3+9+3)
    assert info['total_row_cells']==3*9
    assert info['bold_failed_marks']==3
    assert info['comment_counts']=={'PASS':1,'FAILED (PROMOTED)':2}
    with fitz.open(cards) as doc:
        assert len(doc)==3
        assert 'Bangla Medium  |  Day Shift  |  Kishoreganj' in doc[0].get_text()
        assert all(abs(p.rect.width-A4[0])<1 for p in doc)
        names=[list(p.widgets())[0].field_name for p in doc]
        assert len(set(names))==3
    with fitz.open(merit) as doc:
        assert len(doc)==1
        assert abs(doc[0].rect.width-landscape(A4)[0])<1
        assert 'Powered by www.iqbalsir.bd' in doc[0].get_text()


def test_without_approved_short_labels_blocks(tmp_path):
    pdf,sig=_assets(tmp_path)
    from reportlab import __file__ as reportlab_path
    root=Path(reportlab_path).parent/'fonts'
    try:
        FinalA4Design([_student()],pdf,sig,root/'Vera.ttf',root/'VeraBd.ttf')
    except LayoutError as exc:
        assert 'short_labels' in str(exc)
    else:
        assert False, 'Unreviewed subject abbreviations must block output'


def test_comment_promotion_policy():
    assert [comment(i) for i in range(5)]==['PASS','FAILED (PROMOTED)',
         'FAILED (SPECIALLY PROMOTED)','FAILED','FAILED']


def test_mixed_section_shift_is_rejected(tmp_path):
    pdf,sig=_assets(tmp_path)
    from reportlab import __file__ as reportlab_path
    root=Path(reportlab_path).parent/'fonts'
    data=[_student(1),_student(2)]
    data[1]['shift']='Morning'
    import pytest
    with pytest.raises(LayoutError, match='Mixed or missing Medium/Shift'):
        FinalA4Design(data,pdf,sig,root/'Vera.ttf',root/'VeraBd.ttf',
                      short_labels=['BN1','BN2','EN1','EN2','Math','Sci','BGS','Rel','Home'])
