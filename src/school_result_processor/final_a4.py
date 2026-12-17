"""Deterministic, print-ready 2026 A4 layout approved from the Shapla sample.

Use with only native-text source PDFs matching the verified school template.
No real student information or private signature assets are included in the repo.
"""
from __future__ import annotations

import math
from collections import Counter
from decimal import Decimal
from io import BytesIO
from pathlib import Path
from typing import Any

import fitz
from PIL import Image, ImageFilter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

D = Decimal
INK, WHITE, LIGHT, HAIR = colors.black, colors.white, colors.HexColor('#F6F6F6'), colors.HexColor('#888888')
FIELDS = ('cq', 'mcq', 'practical', 'assessment')
DEFAULT_COLUMNS = ('BN1', 'BN2', 'EN1', 'EN2', 'Math', 'Sci', 'BGS', 'Rel', 'ICT', 'Home')
DISPLAY = {
    'mathmaties': 'Mathematics',
    'bangladesh and global studies': 'Bangladesh & Global Studies',
    'information and communications technology': 'Information & Communication Technology',
}

class LayoutError(ValueError):
    """Cannot print with this schema without risking a wrong or clipped result."""


def _font_setup(regular: Path, bold: Path):
    for label, file in [('SRP-Lato', regular), ('SRP-Lato-Bold', bold)]:
        if not file.is_file():
            raise LayoutError(f'Missing exact print font: {file}. Pass --font-regular and --font-bold.')
        if label not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(label, str(file)))
    return 'SRP-Lato', 'SRP-Lato-Bold'


def fmt(value):
    if value is None:
        return '-'
    d = D(str(value))
    return str(int(d)) if d == d.to_integral_value() else format(d, '.2f')


def norm(label):
    return ' '.join(str(label).casefold().split())


def comment(fails: int) -> str:
    return ('PASS' if fails == 0 else 'FAILED (PROMOTED)' if fails == 1
            else 'FAILED (SPECIALLY PROMOTED)' if fails == 2 else 'FAILED')


def header_from_original_cards(cards_path: Path) -> BytesIO:
    """Convert original school's 975x136 header artwork to black transparent ink.

    The split background is specific to the verified school PDF artwork. Unknown
    images are blocked rather than using a generic transparent-background guess.
    """
    with fitz.open(cards_path) as doc:
        if not doc.page_count:
            raise LayoutError('Empty source Result Card PDF')
        pics = doc[0].get_image_info(xrefs=True)
        matches = [p for p in pics if p['width'] == 975 and p['height'] == 136]
        if len(matches) != 1:
            raise LayoutError('Could not uniquely identify the original 975x136 school header image')
        raw = doc.extract_image(matches[0]['xref'])['image']
    im = Image.open(BytesIO(raw)).convert('RGB')
    if im.size != (975, 136):
        raise LayoutError(f'Unrecognized school logo bitmap: {im.size}')
    output = Image.new('RGBA', im.size)
    src = im.load()
    dst = output.load()
    for y in range(im.height):
        for x in range(im.width):
            red = src[x, y][0]
            alpha = (151.5 - red) / 140.5 if x < 137 else (255.0 - red) / 244.0
            alpha = min(1.0, max(0.0, alpha))
            alpha = 0 if alpha < .042 else min(1.0, max(0.0, (alpha - .025) / .975))
            dst[x, y] = (0, 0, 0, round(alpha * 255))
    if output.getpixel((0, 0))[3] > 10:
        raise LayoutError('Original logo background did not become transparent')
    buf = BytesIO()
    output.save(buf, format='PNG')
    buf.seek(0)
    return buf


def signature_as_black_transparent(path: Path) -> BytesIO:
    """Use an explicitly supplied genuine signature, never draw or fabricate one."""
    if not path.is_file():
        raise LayoutError(f'Principal signature asset not found: {path}')
    rgba = Image.open(path).convert('RGBA')
    extrema = rgba.getchannel('A').getextrema()
    if extrema[0] == 255:  # white paper background (user-supplied original scan)
        gray = Image.open(path).convert('L').filter(ImageFilter.MedianFilter(3))
        rgba = Image.new('RGBA', gray.size, (0, 0, 0, 0))
        gr, out = gray.load(), rgba.load()
        for y in range(gray.height):
            for x in range(gray.width):
                level = gr[x, y]
                alpha = 0 if level >= 209 else min(255, round((209-level)*255/150))
                out[x, y] = (0, 0, 0, alpha)
    else:
        alpha = rgba.getchannel('A')
        black = Image.new('RGBA', rgba.size, (0, 0, 0, 0))
        black.putalpha(alpha)
        rgba = black
    bbox = rgba.getchannel('A').getbbox()
    if not bbox:
        raise LayoutError('Supplied signature has no visible ink')
    l,t,r,b = bbox
    rgba = rgba.crop((max(0,l-8),max(0,t-8),min(rgba.width,r+8),min(rgba.height,b+8)))
    buf = BytesIO()
    rgba.save(buf, format='PNG')
    buf.seek(0)
    return buf


class FinalA4Design:
    """One reproducible design contract for Class Six, Seven, Eight and sections."""
    def __init__(self, students: list[dict], cards_source: Path, signature: Path,
                 regular_font: Path, bold_font: Path, exam_year: str='2026',
                 footer: str='Powered by www.iqbalsir.bd', short_labels: list[str] | None=None):
        self.font, self.bold = _font_setup(regular_font,bold_font)
        self.students = students
        if not students:
            raise LayoutError('No students')
        self.class_name = str(students[0]['class']).strip().title()
        self.section = str(students[0]['section']).strip().title()
        if self.class_name not in ('Six', 'Seven', 'Eight'):
            raise LayoutError('This final print design supports Class 6-8 only')
        self.year, self.footer = str(exam_year), str(footer)
        self.student_count = len(students)
        self.subject_names = [r['subject'] for r in students[0]['subjects']]
        self.count = len(self.subject_names)
        if self.count < 7 or self.count > 12:
            raise LayoutError(f'A4 designed for 7-12 subject rows, received {self.count}')
        self.max_full = sum((r['full_mark'] for r in students[0]['subjects']), D(0))
        if self.count == 10 and tuple(norm(s) for s in self.subject_names) == (
            'bangla 1st paper','bangla 2nd paper','english 1st paper','english 2nd paper',
            'mathmaties','science','bangladesh and global studies','religion',
            'information and communications technology','home science'):
            self.short_labels = list(DEFAULT_COLUMNS)
        else:
            if not short_labels or len(short_labels) != self.count:
                raise LayoutError('A new subject roster needs approved short_labels for the Merit List')
            self.short_labels = short_labels
        if len(set(self.short_labels)) != self.count:
            raise LayoutError('Merit short labels must be distinct')
        rolls, ids = set(), set()
        for index, s in enumerate(students, 1):
            if (s['class'].strip().title(), s['section'].strip().title()) != (self.class_name,self.section):
                raise LayoutError('Multiple sections/classes in one document')
            if s['id'] in ids or s['roll'] in rolls:
                raise LayoutError('Duplicate student ID or Roll')
            ids.add(s['id']); rolls.add(s['roll'])
            if [r['subject'] for r in s['subjects']] != self.subject_names:
                raise LayoutError('Subject order changes within section')
            if sum((r['full_mark'] for r in s['subjects']),D(0)) != self.max_full:
                raise LayoutError('Full-mark total differs across students')
            if sum((r['total'] for r in s['subjects']),D(0)) != s['corrected_total']:
                raise LayoutError('Grand Total mismatch')
            if int(s['section_merit']) != index:
                raise LayoutError(f'Section Merit mismatch at PDF page {index}')
        expected = sorted(students,key=lambda s: (-s['gpa'],-s['corrected_total'],s['roll']))
        if [s['id'] for s in students] != [s['id'] for s in expected]:
            raise LayoutError('Students not ordered by GPA, Grand Total and Roll')
        self.highest = [max(s['subjects'][i]['total'] for s in students) for i in range(self.count)]
        self.header = ImageReader(header_from_original_cards(cards_source))
        self.signature = ImageReader(signature_as_black_transparent(signature))

    def text(self,c,x,y,value,size=9,bold=False,align='left',maxw=None,minsize=7.0):
        value = str(value)
        font=self.bold if bold else self.font
        if maxw is not None and stringWidth(value,font,size)>maxw:
            size = max(minsize, size*maxw/stringWidth(value,font,size))
            if stringWidth(value,font,size)>maxw+.2:
                raise LayoutError(f'Text does not fit: {value}')
        c.setFillColor(INK);c.setFont(font,size)
        {'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align](x,y,value)

    @staticmethod
    def box(c,x,y,w,h,fill=WHITE,outline=HAIR,width=.55,r=0):
        c.setFillColor(fill);c.setStrokeColor(outline);c.setLineWidth(width)
        if r: c.roundRect(x,y,w,h,r,fill=1,stroke=1)
        else: c.rect(x,y,w,h,stroke=1,fill=1)

    @staticmethod
    def line(c,x1,y1,x2,y2,width=.55,color=HAIR):
        c.setLineWidth(width);c.setStrokeColor(color);c.line(x1,y1,x2,y2)

    def wrapped(self,value,max_width,size=8.2):
        lines=[];curr=''
        for word in str(value).split():
            test=(curr+' '+word).strip()
            if stringWidth(test,self.font,size)<=max_width:
                curr=test
            else:
                if curr:lines.append(curr)
                curr=word
        if curr:lines.append(curr)
        if len(lines)>2 or any(stringWidth(line,self.font,size)>max_width for line in lines):
            raise LayoutError(f'Subject name does not fit: {value}')
        return lines

    @staticmethod
    def group(s,subject):
        label=norm(subject)
        if label.startswith(('bangla 1st','bangla 2nd')):target='bangla'
        elif label.startswith(('english 1st','english 2nd')):target='english'
        else:target=label
        matching=[g for g in s['groups'] if norm(g['group'])==target]
        if len(matching)!=1:raise LayoutError(f'Grade group mapping ambiguous: {subject}')
        return matching[0]

    def header_cards(self,c,w,h):
        c.drawImage(self.header,39,h-87,517,72,mask='auto')
        self.line(c,35,h-96,w-35,h-96,0.95,color=INK)
        self.text(c,w/2,h-120,f'FINAL EXAMINATION {self.year}',12.6,True,'center')
        self.text(c,w/2,h-141,f'INDIVIDUAL PROGRESS REPORT  |  CLASS {self.class_name.upper()}  |  {self.section.upper()}',8.8,True,'center',maxw=w-78)
        self.text(c,w/2,h-157,'Bangla Medium  |  Day Shift  |  Kishoreganj',8.4,align='center')

    def card(self,c,s):
        w,h=A4
        self.header_cards(c,w,h)
        x=35; full=w-70
        y=h-226
        self.box(c,x,y,full,52,WHITE,HAIR,r=7)
        self.line(c,x,y+49,x+50,y+49,2,INK)
        self.text(c,x+13,y+30,'STUDENT',7.3,True)
        self.text(c,x+84,y+30,s['name'],12.3,True,maxw=full-100,minsize=9.3)
        self.text(c,x+13,y+12,f"STUDENT ID  {s['id']}",9,True)
        self.text(c,x+232,y+12,f"ROLL  {s['roll']}",9,True)
        self.text(c,x+full-13,y+12,f"SECTION MERIT  {s['section_merit']} / {self.student_count}",8.7,True,'right')
        tiles=[('GRAND TOTAL',f"{fmt(s['corrected_total'])} / {fmt(self.max_full)}"),
               ('GPA',f"{s['gpa']:.2f} / 5.00"),('OVERALL GRADE',s['grade']),
               ('RESULT','PASS' if s['pass'] else 'FAIL')]
        gap=8; tw=(full-3*gap)/4; y=h-279
        for i,(label,value) in enumerate(tiles):
            xx=x+i*(tw+gap)
            self.box(c,xx,y,tw,45,WHITE,HAIR,r=6)
            self.line(c,xx,y+43,xx+tw,y+43,3,INK)
            self.text(c,xx+10,y+27,label,7.3,True)
            self.text(c,xx+10,y+9,value,13.0 if i else 12.4,True,maxw=tw-18,minsize=9.0)
