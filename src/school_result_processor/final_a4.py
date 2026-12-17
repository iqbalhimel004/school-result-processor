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
