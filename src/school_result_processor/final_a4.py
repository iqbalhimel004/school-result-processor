"""Deterministic, print-ready 2026 A4 layout approved from the Shapla sample.

Use with only native-text source PDFs matching the verified school template.
No real student information is included in the repo. The single authorized
Head Teacher signature image is bundled as a verified package asset.
"""
from __future__ import annotations

import math
import hashlib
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
    """Register a font alias unique to each path, avoiding ReportLab process-global clashes."""
    names = []
    for category, file in [('Regular', Path(regular)), ('Bold', Path(bold))]:
        if not file.is_file():
            raise LayoutError(f'Missing exact print font: {file}. Pass --font-regular and --font-bold.')
        digest = hashlib.sha256(str(file.resolve()).encode('utf-8')).hexdigest()[:14]
        label = f'SRP-Lato-{category}-{digest}'
        if label not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(label, str(file)))
        names.append(label)
    return names[0], names[1]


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
        self.medium = str(students[0].get('medium') or '').strip()
        self.shift = str(students[0].get('shift') or '').strip()
        if not self.medium or not self.shift:
            raise LayoutError('Source Result Cards must provide Medium and Shift')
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
        self.merit_legend = self._dynamic_legend_lines()
        rolls, ids = set(), set()
        for index, s in enumerate(students, 1):
            if (s['class'].strip().title(), s['section'].strip().title()) != (self.class_name,self.section):
                raise LayoutError('Multiple sections/classes in one document')
            if (str(s.get('medium','')).strip(),str(s.get('shift','')).strip()) != (self.medium,self.shift):
                raise LayoutError('Mixed or missing Medium/Shift across Result Cards')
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
        for student in students:
            source_year = student.get('exam_year')
            if source_year is not None and str(source_year) != self.year:
                raise LayoutError(f'Exam year discrepancy: source={source_year}, output={self.year}')
        self.highest = [max(s['subjects'][i]['total'] for s in students) for i in range(self.count)]
        self.header = ImageReader(header_from_original_cards(cards_source))
        self.signature = ImageReader(signature_as_black_transparent(signature))

    def _dynamic_legend_lines(self):
        """Explain only abbreviations that occur in this document, without false BGS claims."""
        present = set(self.short_labels)
        entries = []
        covered = set()
        if {'BN1', 'BN2'} <= present:
            entries.append('BN1/2 = Bangla')
            covered.update(('BN1', 'BN2'))
        if {'EN1', 'EN2'} <= present:
            entries.append('EN1/2 = English')
            covered.update(('EN1', 'EN2'))
        for code, original in zip(self.short_labels, self.subject_names):
            if code in covered:
                continue
            if code in ('Math', 'Sci', 'Rel', 'ICT', 'Home'):
                continue
            display = DISPLAY.get(norm(original), original)
            entries.append(f'{code} = {display}')
        if not entries:
            entries = ['Paper abbreviations correspond to table headers']
        limit = landscape(A4)[0] - 64
        lines = []
        current = ''
        for part in entries:
            candidate = f'{current}  |  {part}' if current else part
            if stringWidth(candidate, self.font, 7.1) <= limit:
                current = candidate
            else:
                if current:
                    lines.append(current)
                current = part
                if stringWidth(current, self.font, 7.1) > limit:
                    raise LayoutError(f'Merit abbreviation too long: {part}')
        if current:
            lines.append(current)
        if len(lines) > 2:
            raise LayoutError('Merit abbreviation legend needs more than two lines')
        return lines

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
        self.text(c,w/2,h-157,f'{self.medium}  |  {self.shift} Shift  |  Kishoreganj',8.4,align='center')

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
        top=h-288
        widths=[23,160,31,37,38,38,32,42,44,40,38]
        widths[1]=full-sum(widths)+widths[1]
        if widths[1]<120:raise LayoutError('Subject column too narrow')
        xs=[x]
        for width in widths:xs.append(xs[-1]+width)
        head_h=32
        row_h=min(24.0,244.0/self.count)
        if row_h<19.0:raise LayoutError('Too many subject rows for legible A4 card')
        head_bottom=top-head_h
        self.box(c,x,head_bottom,full,head_h,WHITE,INK,.9)
        for i,label in enumerate(('No.','Subject','Full','CQ','MCQ','Pract.','CA','Total','Highest','Grade','GP')):
            self.text(c,(xs[i]+xs[i+1])/2,head_bottom+12,label,7.8 if i!=1 else 8.4,True,'center',maxw=widths[i]-2)
        for i,subject in enumerate(s['subjects']):
            bottom=head_bottom-(i+1)*row_h
            if i%2==0:
                self.box(c,x,bottom,full,row_h,LIGHT,LIGHT,0)
            values=[str(i+1),DISPLAY.get(norm(subject['subject']),subject['subject']),fmt(subject['full_mark']),
                    *(fmt(subject['components'][field]) for field in FIELDS),
                    fmt(subject['total']),fmt(self.highest[i])]
            group=self.group(s,subject['subject'])
            values += [group['grade'],fmt(group['gp'])]
            self.text(c,(xs[0]+xs[1])/2,bottom+row_h/2-3,values[0],8.1,align='center')
            words=self.wrapped(values[1],widths[1]-9,8.2)
            for index,line in enumerate(words):
                y0=bottom+row_h/2-3+(4.5 if len(words)==2 else 0)-10*index
                self.text(c,xs[1]+5,y0,line,8.2)
            for j,value in enumerate(values[2:],start=2):
                self.text(c,(xs[j]+xs[j+1])/2,bottom+row_h/2-3,value,
                          9 if j in (7,9) else 8.4,j in (7,9),'center',maxw=widths[j]-4,minsize=7.2)
            self.line(c,x,bottom,xs[-1],bottom,.48)
        bottom=head_bottom-len(s['subjects'])*row_h
        values=[sum((r['components'][field] for r in s['subjects'] if r['components'][field] is not None),D(0)) for field in FIELDS]
        if sum(values,D(0))!=s['corrected_total']:
            raise LayoutError('Component sums do not match Grand Total')
        total_bottom=bottom-22
        self.box(c,x,total_bottom,full,22,WHITE,INK,.65)
        self.text(c,xs[1]+5,total_bottom+7.2,'TOTAL MARKS',8.6,True)
        value_row=[fmt(self.max_full),*(fmt(v) for v in values),fmt(s['corrected_total']),'-','-','-']
        for j,value in enumerate(value_row,start=2):
            self.text(c,(xs[j]+xs[j+1])/2,total_bottom+7.2,value,8.9,True,'center',maxw=widths[j]-3,minsize=7.1)
        for i,px in enumerate(xs):
            if i in (0,len(xs)-1,2,7,8,9):self.line(c,px,total_bottom,px,top,.5)
        self.card_bottom(c,s,total_bottom)

    def card_bottom(self,c,s,table_bottom):
        w,h=A4
        x=35;right=w-35;full=right-x
        lang_y=table_bottom-39
        if lang_y<200:raise LayoutError('Not enough vertical space for all card details')
        self.box(c,x,lang_y,full,31,WHITE,INK,.7,r=3)
        mid=x+full/2
        self.line(c,mid,lang_y+5,mid,lang_y+26,.45,INK)
        for left,title,key in ((x,'BANGLA 1ST + 2ND','bangla'),(mid,'ENGLISH 1ST + 2ND','english')):
            groups=[g for g in s['groups'] if norm(g['group'])==key]
            if len(groups)!=1:raise LayoutError(f'Missing language group: {key}')
            g=groups[0]
            self.text(c,left+10,lang_y+19,title,7.3,True)
            self.text(c,left+10,lang_y+6,f"{fmt(g['mark'])} / {fmt(g['full_mark'])}   |   Grade {g['grade']}   |   GP {fmt(g['gp'])}",9,True,maxw=full/2-20)
        title_y=lang_y-12
        self.text(c,x,title_y,'GRADING SCALE  (PERCENTAGE)',7.9,True)
        box_y=title_y-30
        labels=[('A+','80-100%'),('A','70-<80%'),('A-','60-<70%'),
                ('B','50-<60%'),('C','40-<50%'),('D','33-<40%'),('F','Below 33%')]
        self.box(c,x,box_y,full,23,WHITE,INK,.65)
        step=full/7
        for i,(label,boundary) in enumerate(labels):
            mid=x+(i+.5)*step
            if i:self.line(c,x+i*step,box_y,x+i*step,box_y+23,.45,INK)
            self.text(c,mid,box_y+12,label,8.8,True,'center')
            self.text(c,mid,box_y+3,boundary,7.2,align='center')
        self.text(c,x,box_y-12,'CQ, MCQ, Practical and CA are adjusted marks. Bangla/English grades combine both papers.',7.0,maxw=full)
        # Final approved one-line highlighted Comment box. Editable textfield with value.
        y=108; hh=46
        self.box(c,x,y,full,hh,colors.HexColor('#F6F6F6'),INK,.85,r=0)
        self.box(c,x,y,5,hh,INK,INK,.0)
        self.text(c,49,127,'Comment (By Class Teacher):',10.5,True)
        self.line(c,217,117,217,145,.65,colors.HexColor('#8C8C8C'))
        c.acroForm.textfield(name=f"class_teacher_comment_roll_{s['roll']}",
            tooltip=f"Class teacher comment for roll {s['roll']}",
            value=comment(s['fail_count']),x=228,y=115,width=321,height=30,
            borderWidth=0,fillColor=colors.HexColor('#F6F6F6'),textColor=INK,
            fontName='Helvetica',fontSize=11 if s['fail_count']==2 else 12,
            annotationFlags='print',forceBorder=False,maxlen=110)
        sign_y=57
        for xx,label in ((108,'Class Teacher'),(w/2,'Guardian'),(w-109,'Head Teacher')):
            self.line(c,xx-66,sign_y,xx+66,sign_y,.8,INK)
            self.text(c,xx,sign_y-15,label,8.5,align='center')
        principal_x=w-109
        c.drawImage(self.signature,principal_x-39,sign_y+8,78,26,mask='auto')
        self.line(c,x,27,right,27,.42,INK)
        self.text(c,x,15,f'Class {self.class_name} - {self.section} | {self.year}',7.1)
        self.text(c,w/2,15,self.footer,7.2,align='center')
        self.text(c,right,15,f"Sheet {s['section_merit']} of {self.student_count}",7.3,align='right')

    def merit_header(self,c,w,h,page,pages):
        c.drawImage(self.header,32,h-73,444,62,mask='auto')
        self.text(c,506,h-39,f'FINAL EXAMINATION {self.year}',13.6,True,maxw=w-538)
        self.text(c,506,h-61,'SECTION MERIT LIST',12,True)
        self.text(c,506,h-78,f'Class {self.class_name}  |  {self.section} Section',9.2,maxw=w-538)
        self.line(c,32,h-87,w-32,h-87,1,INK)
        passed=sum(s['pass'] for s in self.students)
        labels=[('STUDENTS',str(self.student_count)),('PASSED',f'{passed} ({passed*100/self.student_count:.2f}%)'),
                ('FAILED',f'{self.student_count-passed} ({(self.student_count-passed)*100/self.student_count:.2f}%)'),
                ('FULL MARKS',fmt(self.max_full))]
        step=(w-64)/4
        for i,(label,value) in enumerate(labels):
            left=32+i*step
            self.box(c,left,h-130,step-8,32,WHITE,HAIR,r=5)
            self.text(c,left+11,h-111,label,7,True)
            self.text(c,left+11,h-125,value,10.3,True)
        self.text(c,w-32,30,f'Page {page} of {pages}',8.1,align='right')
        self.text(c,32,43,'Bold mark = failed subject group. Bangla/English 1st+2nd papers graded together.',7.5)
        for j,part in enumerate(self.merit_legend):
            self.text(c,32,34-10*j if len(self.merit_legend)==2 else 30,part,7.1,maxw=w-64)
        self.text(c,w/2,12 if len(self.merit_legend)==2 else 15,self.footer,7.4,align='center')

    def merit(self,path: Path):
        w,h=landscape(A4)
        n=self.count
        if n==10:
            widths=[33,30,162,39,39,39,39,40,40,40,38,35,38,51,43,47]
        else:
            # The page typography is fixed; subject cells distribute remaining space.
            fixed=[33,30,162]; tail=[51,43,47]
            remain=w-2*35-sum(fixed)-sum(tail)
            if remain/n<32:raise LayoutError(f'{n} subject columns cannot fit A4 landscape')
            widths=fixed+[remain/n]*n+tail
        total=sum(widths);start=(w-total)/2
        xs=[start]
        for value in widths:xs.append(xs[-1]+value)
        columns=['Merit','Roll','Student Name',*self.short_labels,'Total','GPA','Grade']
        npp=21; pages=math.ceil(self.student_count/npp)
        c=canvas.Canvas(str(path),pagesize=landscape(A4),pageCompression=1)
        c.setTitle(f'Class {self.class_name} {self.section} Final Examination {self.year} Merit List')
        for page_number in range(pages):
            self.merit_header(c,w,h,page_number+1,pages)
            top=h-143; header_h=26; row_h=18
            self.box(c,start,top-header_h,total,header_h,WHITE,INK,1)
            for i,label in enumerate(columns):
                self.text(c,(xs[i]+xs[i+1])/2,top-17,label,7.6 if i!=2 else 8.4,True,'center',maxw=widths[i]-2)
            batch=self.students[page_number*npp:(page_number+1)*npp]
            for j,s in enumerate(batch):
                bottom=top-header_h-(j+1)*row_h
                if j%2==0:self.box(c,start,bottom,total,row_h,LIGHT,LIGHT,0)
                row=[s['section_merit'],s['roll'],s['name'],
                     *(fmt(x['total']) for x in s['subjects']),fmt(s['corrected_total']),f"{s['gpa']:.2f}",s['grade']]
                for col,value in enumerate(row):
                    if col==2:
                        if stringWidth(value,self.font,8.6) <= widths[col]-10:
                            self.text(c,xs[col]+6,bottom+5.3,value,8.6,maxw=widths[col]-10,minsize=7.7)
                        else:
                            # 18pt row admits two legible 7.7pt baselines for long names.
                            lines = self.wrapped(value,widths[col]-10,7.7)
                            for line_index,segment in enumerate(lines):
                                baseline = bottom+9.6-(7.1*line_index) if len(lines)==2 else bottom+5.3
                                self.text(c,xs[col]+6,baseline,segment,7.7,maxw=widths[col]-10,minsize=7.7)
                    elif 3<=col<3+n:
                        failed=self.group(s,s['subjects'][col-3]['subject'])['grade']=='F'
                        self.text(c,(xs[col]+xs[col+1])/2,bottom+5.3,value,9.4 if failed else 8.6,failed,'center',widths[col]-3,7.7)
                        if failed:self.line(c,xs[col]+10,bottom+3.1,xs[col+1]-10,bottom+3.1,.55,INK)
                    else:
                        self.text(c,(xs[col]+xs[col+1])/2,bottom+5.3,value,8.6,col in (0,3+n,4+n),'center',widths[col]-3,minsize=7.7)
                self.line(c,start,bottom,xs[-1],bottom,.43)
            bottom=top-header_h-len(batch)*row_h
            if bottom<45:raise LayoutError('Merit table extends below footer')
            for col,px in enumerate(xs):
                if col in (0,2,3,3+n,4+n,5+n,len(xs)-1):self.line(c,px,bottom,px,top-header_h,.42)
            self.line(c,start,top-header_h,xs[-1],top-header_h,.8)
            c.showPage()
        c.save()

    def cards(self,path: Path):
        c=canvas.Canvas(str(path),pagesize=A4,pageCompression=1)
        c.setTitle(f'Class {self.class_name} {self.section} Final Examination {self.year} Result Cards')
        for s in self.students:
            self.card(c,s)
            c.showPage()
        c.save()

    def verify(self, card_pdf: Path, merit_pdf: Path) -> dict[str, Any]:
        """Read back every printed field plus image, form and underline integrity.

        This verifies rendered PDFs, not only the in-memory result dictionary.
        It cannot replace a separate source-PDF audit or human print inspection.
        """
        w, h = A4
        card_cells = merit_cells = fail_bold = merit_all_cells = total_row_cells = 0

        def normalized(value):
            return ' '.join(str(value).split())

        def region_lines(page, rect):
            return [normalized(line) for line in
                    page.get_text('text', clip=rect).splitlines()
                    if normalized(line)]

        def assert_lines(page, rect, expected, context):
            actual = region_lines(page, rect)
            wanted = [normalized(line) for line in expected]
            if actual != wanted:
                raise LayoutError(f'{context}: expected {wanted!r}, PDF has {actual!r}')

        # ReportLab writes a PNG color image and, for transparency, a separate
        # /SMask. Compare BOTH image pixels and alpha pixels with the expected
        # authenticated image reader, not merely the XObject count.
        def verify_image(page, doc, reader, bbox, context):
            candidates = [
                info for info in page.get_image_info(xrefs=True)
                if all(abs(a - b) <= .65 for a, b in zip(info['bbox'], bbox))]
            if len(candidates) != 1:
                raise LayoutError(f'{context}: required image not in approved position')
            info = candidates[0]
            if (info['width'], info['height']) != reader.getSize():
                raise LayoutError(f'{context}: unexpected embedded image dimensions')
            expected_rgb = reader.getRGBData()
            expected_alpha_reader = getattr(reader, '_dataA', None)
            if expected_alpha_reader is None or not info['has-mask'] or info['xref'] <= 0:
                raise LayoutError(f'{context}: missing authentic transparency mask')
            images = [item for item in page.get_images(full=True) if item[0] == info['xref']]
            if len(images) != 1 or images[0][1] <= 0:
                raise LayoutError(f'{context}: missing PDF soft-mask XObject')
            rgb = fitz.Pixmap(doc, info['xref'])
            alpha = fitz.Pixmap(doc, images[0][1])
            if (rgb.samples != expected_rgb or
                    alpha.samples != expected_alpha_reader.getRGBData()):
                raise LayoutError(f'{context}: embedded image pixels differ from approved asset')

        widths = [23,160,31,37,38,38,32,42,44,40,38]
        widths[1] = w - 70 - sum(widths) + widths[1]
        xs = [35]
        for v in widths:
            xs.append(xs[-1] + v)
        row_h = min(24.0, 244.0 / self.count)
        top = h - 288
        head_bottom = top - 32

        with fitz.open(card_pdf) as doc:
            if len(doc) != self.student_count:
                raise LayoutError('Result Card PDF page count mismatch')
            for page_index, student in enumerate(self.students):
                page = doc[page_index]
                if abs(page.rect.width - w) > .8 or abs(page.rect.height - h) > .8:
                    raise LayoutError(f'Card {page_index+1}: not A4 portrait')
                who = f'Card {page_index+1}, roll {student["roll"]}'
                assert_lines(page, fitz.Rect(35, 174, w-35, 226),
                    ['STUDENT', student['name'], f"STUDENT ID {student['id']}",
                     f"ROLL {student['roll']}",
                     f"SECTION MERIT {student['section_merit']} / {self.student_count}"],
                    who + ' identity')
                # Explicit rectangle checks reject prefix collisions such as
                # ROLL 1 being changed to ROLL 12.
                header_rect = fitz.Rect(35, 96, w-35, 174)
                header_text = page.get_text('text', clip=header_rect)
                for value in (f'FINAL EXAMINATION {self.year}',
                              f'INDIVIDUAL PROGRESS REPORT  |  CLASS {self.class_name.upper()}  |  {self.section.upper()}',
                              f'{self.medium}  |  {self.shift} Shift  |  Kishoreganj'):
                    if normalized(value) not in normalized(header_text):
                        raise LayoutError(f'{who}: missing or altered exam header {value!r}')

                tile_gap = 8
                tile_width = (w - 70 - 3*tile_gap) / 4
                tile_bottom = h - 279
                tiles = [
                    ('GRAND TOTAL', f"{fmt(student['corrected_total'])} / {fmt(self.max_full)}"),
                    ('GPA', f"{student['gpa']:.2f} / 5.00"),
                    ('OVERALL GRADE', student['grade']),
                    ('RESULT', 'PASS' if student['pass'] else 'FAIL')]
                for i, (label, value) in enumerate(tiles):
                    left = 35 + i*(tile_width + tile_gap)
                    assert_lines(page, fitz.Rect(left, h-(tile_bottom+45),
                                                  left+tile_width, h-tile_bottom),
                                 [label, value], f'{who} summary tile {i+1}')

                images = page.get_image_info(xrefs=True)
                if len(images) != 2:
                    raise LayoutError(f'{who}: unexpected image count {len(images)}')
                verify_image(page, doc, self.header, (39,15,556,87), who + ' school header')
                px = w - 109
                verify_image(page, doc, self.signature,
                             (px-39, h-(57+8+26), px+39, h-(57+8)),
                             who + ' Head Teacher signature')

                widgets = list(page.widgets() or [])
                if (len(widgets) != 1 or
                        widgets[0].field_name != f"class_teacher_comment_roll_{student['roll']}" or
                        widgets[0].field_value != comment(student['fail_count']) or
                        (widgets[0].field_flags or 0) & 1):
                    raise LayoutError(f'{who}: missing, wrong or read-only editable comment')

                for row_index, row in enumerate(student['subjects']):
                    row_top = 320 + row_index*row_h
                    values = [str(row_index+1), DISPLAY.get(norm(row['subject']), row['subject']),
                              fmt(row['full_mark']),
                              *(fmt(row['components'][key]) for key in FIELDS),
                              fmt(row['total']), fmt(self.highest[row_index])]
                    group = self.group(student, row['subject'])
                    values.extend([group['grade'], fmt(group['gp'])])
                    for col, value in enumerate(values):
                        clip = fitz.Rect(xs[col]+1, row_top+.4,
                                         xs[col+1]-1, row_top+row_h-.4)
                        words = page.get_text('words', clip=clip)
                        actual = (' '.join(word[4] for word in words) if col == 1
                                  else ''.join(word[4] for word in words))
                        if normalized(actual) != normalized(value):
                            raise LayoutError(
                                f'{who}, subject {row_index+1}, column {col}: '
                                f'expected {value!r}, PDF has {actual!r}')
                        card_cells += 1
                values = [sum((row['components'][key] for row in student['subjects']
                               if row['components'][key] is not None), D(0))
                          for key in FIELDS]
                aggregate = [fmt(self.max_full), *(fmt(v) for v in values),
                             fmt(student['corrected_total']), '-', '-', '-']
                total_top = 320 + self.count*row_h
                for col, expected in enumerate(aggregate, start=2):
                    clip = fitz.Rect(xs[col]+1, total_top+.4,
                                     xs[col+1]-1, total_top+21.6)
                    actual = ''.join(word[4] for word in page.get_text('words', clip=clip))
                    if actual != expected:
                        raise LayoutError(f'{who} TOTAL MARKS column {col}: '
                                          f'{actual!r} != {expected!r}')
                    total_row_cells += 1
                # Verify the fixed label as well as each computed aggregate.
                if 'TOTAL MARKS' not in region_lines(
                        page, fitz.Rect(xs[1], total_top, xs[2], total_top+22)):
                    raise LayoutError(f'{who}: TOTAL MARKS row label missing')

                table_bottom = head_bottom - self.count*row_h - 22
                lang_y = table_bottom - 39
                half = (w - 70) / 2
                for left, key, title in [
                        (35, 'bangla', 'BANGLA 1ST + 2ND'),
                        (35+half, 'english', 'ENGLISH 1ST + 2ND')]:
                    groups = [g for g in student['groups'] if norm(g['group']) == key]
                    if len(groups) != 1:
                        raise LayoutError(f'{who}: invalid {key} group')
                    group = groups[0]
                    summary = (f"{fmt(group['mark'])} / {fmt(group['full_mark'])}   |   "
                               f"Grade {group['grade']}   |   GP {fmt(group['gp'])}")
                    assert_lines(page, fitz.Rect(left+1, h-(lang_y+31),
                                                  left+half-1, h-lang_y),
                                 [title, summary], f'{who} {key} language summary')

                box_y = lang_y - 42
                grade_labels = [('A+','80-100%'),('A','70-<80%'),('A-','60-<70%'),
                                ('B','50-<60%'),('C','40-<50%'),('D','33-<40%'),
                                ('F','Below 33%')]
                step = (w - 70) / 7
                for i, item in enumerate(grade_labels):
                    left = 35+i*step
                    assert_lines(page, fitz.Rect(left+1,h-(box_y+23),
                                                  left+step-1,h-box_y),
                                 list(item), f'{who} grading scale cell {i+1}')
                footer_text = page.get_text('text', clip=fitz.Rect(25,h-45,w-25,h))
                for required in (self.footer, f'Sheet {student["section_merit"]} of {self.student_count}',
                                 f'Class {self.class_name} - {self.section} | {self.year}'):
                    if normalized(required) not in normalized(footer_text):
                        raise LayoutError(f'{who}: card footer missing/incorrect: {required}')

        W, H = landscape(A4)
        if self.count == 10:
            widths = [33,30,162,39,39,39,39,40,40,40,38,35,38,51,43,47]
        else:
            remain = W - 70 - sum([33,30,162,51,43,47])
            widths = [33,30,162] + [remain/self.count]*self.count + [51,43,47]
        xs = [(W-sum(widths))/2]
        for value in widths:
            xs.append(xs[-1] + value)
        rows_per_page = 21
        page_count = math.ceil(self.student_count / rows_per_page)
        with fitz.open(merit_pdf) as doc:
            if len(doc) != page_count:
                raise LayoutError('Merit PDF page count mismatch')
            for pageno, page in enumerate(doc, 1):
                if abs(page.rect.width-W) > .8 or abs(page.rect.height-H) > .8:
                    raise LayoutError(f'Merit page {pageno}: not A4 landscape')
                who = f'Merit page {pageno}'
                head = normalized(page.get_text('text', clip=fitz.Rect(503,16,W-27,90)))
                for required in (
                    f'FINAL EXAMINATION {self.year}', 'SECTION MERIT LIST',
                    f'Class {self.class_name}  |  {self.section} Section'):
                    if normalized(required) not in head:
                        raise LayoutError(f'{who}: header incorrect: {required}')
                passed = sum(s['pass'] for s in self.students)
                summaries = [('STUDENTS',str(self.student_count)),
                             ('PASSED',f'{passed} ({passed*100/self.student_count:.2f}%)'),
                             ('FAILED',f'{self.student_count-passed} ({(self.student_count-passed)*100/self.student_count:.2f}%)'),
                             ('FULL MARKS',fmt(self.max_full))]
                width = (W-64)/4
                for i,(label,value) in enumerate(summaries):
                    left = 32+i*width
                    assert_lines(page, fitz.Rect(left+1,98,left+width-9,130),
                                 [label,value], f'{who} statistics tile {i+1}')
                footer = normalized(page.get_text('text',clip=fitz.Rect(25,H-49,W-25,H)))
                requirements = [
                    f'Page {pageno} of {page_count}',
                    'Bold mark = failed subject group. Bangla/English 1st+2nd papers graded together.',
                    self.footer, *self.merit_legend]
                for item in requirements:
                    if normalized(item) not in footer:
                        raise LayoutError(f'{who}: footer/legend incorrect: {item}')
                # Actual vector underlines, not merely a bold-font proxy.
                underlines = []
                for drawing in page.get_drawings():
                    for item in drawing['items']:
                        if item[0] == 'l':
                            first, last = item[1], item[2]
                            if abs(first.y-last.y) < .12:
                                underlines.append((first.x,last.x,first.y,drawing.get('width') or 0))
                for local, student in enumerate(
                    self.students[(pageno-1)*rows_per_page:pageno*rows_per_page]):
                    rank = (pageno-1)*rows_per_page+local+1
                    top = 169+local*18
                    row = [str(student['section_merit']),str(student['roll']),student['name'],
                           *(fmt(part['total']) for part in student['subjects']),
                           fmt(student['corrected_total']),f"{student['gpa']:.2f}",
                           student['grade']]
                    for col, expected in enumerate(row):
                        clip = fitz.Rect(xs[col]+1,top+.5,xs[col+1]-1,top+17.5)
                        words = page.get_text('words',clip=clip)
                        actual = (' '.join(word[4] for word in words) if col == 2
                                  else ''.join(word[4] for word in words))
                        if normalized(actual) != normalized(expected):
                            raise LayoutError(f'Merit rank {rank} column {col}: '
                                              f'expected {expected!r}, got {actual!r}')
                        merit_all_cells += 1
                    for col in range(3,3+self.count):
                        paper = student['subjects'][col-3]
                        failed = self.group(student,paper['subject'])['grade']=='F'
                        clip = fitz.Rect(xs[col]+1,top+.5,xs[col+1]-1,top+17.5)
                        spans = [
                            span for block in page.get_text('dict',clip=clip)['blocks']
                            if 'lines' in block for line in block['lines']
                            for span in line['spans']]
                        if len(spans)!=1 or ('Bold' in spans[0]['font'])!=failed:
                            raise LayoutError(f'Merit rank {rank}: wrong bold state column {col}')
                        # PDF underline was drawn at reportlab row baseline +3.1.
                        bottom = (H-143)-26-(local+1)*18
                        y = H-(bottom+3.1)
                        x1, x2 = xs[col]+10, xs[col+1]-10
                        underlined = any(
                            abs(line[0]-x1)<.8 and abs(line[1]-x2)<.8
                            and abs(line[2]-y)<.8 and .3<=line[3]<=.9
                            for line in underlines)
                        if underlined != failed:
                            raise LayoutError(f'Merit rank {rank}: wrong underline column {col}')
                        fail_bold += int(failed)
                        merit_cells += 1

        return {
            'students': self.student_count,
            'card_numeric_cells': card_cells,
            'total_row_cells': total_row_cells,
            'merit_all_cells': merit_all_cells,
            'merit_subject_cells': merit_cells,
            'bold_failed_marks': fail_bold,
            'comment_counts': dict(Counter(comment(s['fail_count']) for s in self.students)),
            'verification': 'numeric, text, grade, original image pixels+mask, editable forms, vector underlines',
        }
