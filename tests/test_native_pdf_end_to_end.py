"""Full native-text PDF to A4 test, no mocks and no real student data.

This deliberately places 'Medium' in 'Bangla Medium' inside the old wide
metadata-label x-window. All pages must parse without a second-label collision.
"""
from decimal import Decimal as D
from io import BytesIO
from pathlib import Path

import fitz
import pytest
from PIL import Image, ImageDraw
from reportlab import __file__ as reportlab_path

from school_result_processor.component_caps import builtin_profile
from school_result_processor.extract_cards import extract_pdf
from school_result_processor.finalize_section import finalize
from school_result_processor.rules import PolicyError

FONT_DIR = Path(reportlab_path).parent / 'fonts'


def make_source_pair(folder: Path, exam_year: str = '2026', name='Synthetic Student'):
    cards = folder / 'synthetic-original-cards.pdf'
    merit = folder / 'synthetic-original-merit.pdf'
    header = Image.new('RGB', (975, 136), (255,255,255))
    brush = ImageDraw.Draw(header)
    brush.rectangle((0,0,136,135), fill=(151,235,220))
    brush.text((210,40), 'SYNTHETIC SCHOOL', fill=(0,0,0))
    png = BytesIO()
    header.save(png,format='PNG')
    school = fitz.open()
    def score_rows(page):
        result = []
        specs = builtin_profile()
        for k, spec in enumerate(specs):
            y = 204 + k*20
            max_mark = spec['full_mark']
            row = {field: cap / D(2) for field,cap in spec['caps'].items()}
            total = sum(row.values(),D(0))
            page.insert_text((56,y),str(k+1),fontsize=7.2)
            page.insert_text((70,y),spec['name'],fontsize=7.2)
            page.insert_text((259,y),f'{max_mark:.2f}',fontsize=8)
            for field,x in [('cq',294),('mcq',352),('practical',401),('assessment',455)]:
                page.insert_text((x,y),f'{row[field]:.2f}' if field in row else 'N/A',fontsize=8)
            page.insert_text((510,y),f'{total:.2f}',fontsize=8)
            result.append(total)
        page.insert_text((510,204+9*20+15.7),f'{sum(result,D(0)):.2f}',fontsize=8)
        page.insert_text((656,290),'3.00',fontsize=8)
        return result
    roster=[('SYN001',name,1),('SYN002','MST. TANJINA ISLAM UISA',2)]
    for student_id,student_name,roll in roster:
        page=school.new_page(width=792,height=612)
        page.insert_image(fitz.Rect(30,15,750,115),stream=png.getvalue())
        page.insert_text((65,140),f'Final Exam {exam_year}',fontsize=10)
        # x=450, value x=481: both 'Medium' label and the value-word
        # 'Medium' fall into the previous extractor's wide 425..535 range.
        labels=[
            ('ID',student_id),('Name',student_name),('Medium','Bangla Medium'),
            ('Shift','Day'),('Class','Eight'),('Section','Shapla'),('Roll',str(roll))]
        for i,(label,value) in enumerate(labels):
            y=60+i*15
            page.insert_text((450,y),label,fontsize=8)
            page.insert_text((481,y),value,fontsize=8)
        score_rows(page)
    school.save(cards)
    school.close()

    merit_doc=fitz.open()
    page=merit_doc.new_page(width=1191,height=842)
    for idx,(_,student_name,roll) in enumerate(roster):
        y=180+idx*22
        page.insert_text((52,y),student_name,fontsize=9)
        page.insert_text((250,y),str(roll),fontsize=9)
        for i,score in enumerate([spec['full_mark']/D(2) for spec in builtin_profile()]):
            page.insert_text((299+59.5*i,y),f'{score:.2f}',fontsize=8)
        page.insert_text((897,y),'400.00',fontsize=8)
        page.insert_text((968,y),'3.00',fontsize=8)
        page.insert_text((1028,y),'(B)',fontsize=8)
        page.insert_text((1091,y),str(idx+1),fontsize=8)
    merit_doc.save(merit)
    merit_doc.close()
    return cards,merit


def test_real_native_pdf_extraction_from_long_name_metadata(tmp_path):
    cards,merit=make_source_pair(tmp_path)
    rows=extract_pdf(cards)
    assert len(rows)==2
    assert [s['roll'] for s in rows]==[1,2]
    assert rows[1]['name']=='MST. TANJINA ISLAM UISA'
    assert all(s['medium']=='Bangla Medium' and s['exam_year']=='2026' for s in rows)


def test_unmodified_full_final_cli_pipeline_with_two_original_pdfs(tmp_path):
    cards,merit=make_source_pair(tmp_path)
    output=tmp_path/'verified-output'
    result=finalize(cards,merit,None,output,
                    regular_font=FONT_DIR/'Vera.ttf',bold_font=FONT_DIR/'VeraBd.ttf')
    assert result['students']==2
    assert result['exam_year']=='2026'
    assert result['rendered_pdf_audit']['students']==2
    assert result['rendered_pdf_audit']['card_numeric_cells']==2*10*11
    assert result['rendered_pdf_audit']['merit_all_cells']==2*16
    assert len(list(output.glob('*Final_Result_Cards_A4.pdf')))==1
    assert len(list(output.glob('*Final_Merit_List_A4.pdf')))==1


def test_source_year_mismatch_blocks_without_partial_output(tmp_path):
    cards,merit=make_source_pair(tmp_path,exam_year='2025')
    output=tmp_path/'blocked'
    with pytest.raises(PolicyError,match='Exam year mismatch'):
        finalize(cards,merit,None,output,exam_year='2026',
                 regular_font=FONT_DIR/'Vera.ttf',bold_font=FONT_DIR/'VeraBd.ttf')
    assert not output.exists()
