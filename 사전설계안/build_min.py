# -*- coding: utf-8 -*-
"""사전설계안_최종_워드형.md 를 읽어 PDF + DOCX 생성. 디스크 절약형."""
import os, re
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_LEFT, TA_JUSTIFY, TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Paragraph, Spacer, Image, PageBreak,
                                  Table, TableStyle, KeepTogether)
from reportlab.platypus.frames import Frame
from reportlab.platypus.doctemplate import (PageTemplate, BaseDocTemplate,
                                              NextPageTemplate)
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, 'assets')
MD = os.path.join(BASE, '사전설계안_최종_워드형.md')
PDF = os.path.join(BASE, '사전설계안_최종_워드형.pdf')
DOCX = os.path.join(BASE, '사전설계안_최종_워드형.docx')

pdfmetrics.registerFont(TTFont('B', 'C:/Windows/Fonts/malgun.ttf'))
pdfmetrics.registerFont(TTFont('BB', 'C:/Windows/Fonts/malgunbd.ttf'))

INK = HexColor('#1a1a1a')
H = HexColor('#222222')
META = HexColor('#6b6b6b')
LINE = HexColor('#cccccc')
SUB = HexColor('#4a4a4a')

PAGE_W, PAGE_H = A4
MARGIN = 23 * mm
CW = PAGE_W - 2 * MARGIN


def mk(name, **kw):
    base = dict(fontName='B', fontSize=11, leading=17, textColor=INK,
                spaceBefore=0, spaceAfter=6)
    base.update(kw)
    return ParagraphStyle(name=name, **base)


S = {
    'h1':   mk('h1', fontName='BB', fontSize=15.5, leading=22, textColor=H,
               spaceBefore=22, spaceAfter=10),
    'h2':   mk('h2', fontName='BB', fontSize=12.5, leading=18, textColor=H,
               spaceBefore=16, spaceAfter=6),
    'h3':   mk('h3', fontName='BB', fontSize=11, leading=16, textColor=H,
               spaceBefore=12, spaceAfter=4),
    'h4':   mk('h4', fontName='BB', fontSize=10.5, leading=15, textColor=H,
               spaceBefore=8, spaceAfter=2),
    'body': mk('body', fontSize=11, leading=17, alignment=TA_JUSTIFY,
               spaceAfter=8),
    'bullet': mk('bullet', fontSize=11, leading=16, leftIndent=14,
                 bulletIndent=2, spaceAfter=2),
    'quote':  mk('quote', fontSize=11, leading=17, leftIndent=18, rightIndent=10,
                 textColor=SUB, spaceBefore=4, spaceAfter=8),
    'cap':    mk('cap', fontSize=9, leading=12, textColor=META,
                 alignment=TA_CENTER, spaceAfter=2),
    'src':    mk('src', fontSize=8, leading=11, textColor=META,
                 alignment=TA_CENTER, spaceAfter=10),
    'ctitle': mk('ctitle', fontName='BB', fontSize=20, leading=28,
                 textColor=H, spaceAfter=10),
    'csub':   mk('csub', fontName='BB', fontSize=12.5, leading=18,
                 textColor=INK, spaceAfter=14),
    'cmeta':  mk('cmeta', fontSize=10.5, leading=15, textColor=INK, spaceAfter=2),
    'tdr':    mk('tdr', fontSize=9.5, leading=13),
    'tdrh':   mk('tdrh', fontName='BB', fontSize=9.5, leading=13),
}


def fp(c, d):
    c.saveState()
    c.setFont('B', 9)
    c.setFillColor(META)
    c.drawCentredString(PAGE_W / 2, 12 * mm, f'{d.page}')
    c.restoreState()


def fc(c, d): pass


def img_(name, w_cm=10, cap=None, src=None):
    p = os.path.join(ASSETS, name)
    if not os.path.exists(p):
        return Paragraph(f'<i>[없음: {name}]</i>', S['cap'])
    from PIL import Image as PI
    pi = PI.open(p)
    r = pi.height / pi.width
    w = min(w_cm * cm, CW * 0.78)
    h = w * r
    mh = (PAGE_H - 2 * MARGIN) * 0.38
    if h > mh:
        h = mh
        w = h / r
    fl = [Image(p, width=w, height=h)]
    if cap:
        fl.append(Paragraph(cap, S['cap']))
    if src:
        fl.append(Paragraph(f'<i>{src}</i>', S['src']))
    return KeepTogether(fl)


def tbl(rows, cw=None):
    n = len(rows[0])
    if cw is None:
        cw = [CW / n] * n
    out = [[Paragraph(str(c).replace('&', '&amp;'),
                       S['tdrh'] if i == 0 else S['tdr']) for c in r]
           for i, r in enumerate(rows)]
    t = Table(out, colWidths=cw)
    t.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 0.4, LINE),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#f2f2f2')),
    ]))
    return t


def md_to_html(t):
    """Inline markdown → reportlab markup."""
    t = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', t)
    t = re.sub(r'\*([^*]+)\*', r'<i>\1</i>', t)
    return t


def parse_md(path):
    """MD를 (type, content) 리스트로."""
    with open(path, encoding='utf-8') as f:
        lines = f.read().split('\n')
    out = []
    i = 0
    in_table = False
    table_buf = []
    while i < len(lines):
        ln = lines[i]
        # 표
        if ln.startswith('|'):
            if not in_table:
                in_table = True
                table_buf = []
            table_buf.append(ln)
            i += 1
            continue
        elif in_table:
            in_table = False
            out.append(('table', table_buf))
            table_buf = []
        # 헤딩
        if ln.startswith('#### '):
            out.append(('h4', ln[5:].strip()))
        elif ln.startswith('### '):
            out.append(('h3', ln[4:].strip()))
        elif ln.startswith('## '):
            out.append(('h2', ln[3:].strip()))
        elif ln.startswith('# '):
            out.append(('h1', ln[2:].strip()))
        elif ln.startswith('> '):
            out.append(('quote', ln[2:].strip()))
        elif ln.startswith('- '):
            out.append(('bullet', ln[2:].strip()))
        elif ln.startswith('!['):
            m = re.match(r'!\[([^\]]*)\]\(([^)]+)\)', ln)
            if m:
                out.append(('img', m.group(2)))
        elif re.match(r'그림 \d+\.\s', ln):
            out.append(('cap_para', ln))
        elif ln.strip() == '---':
            out.append(('hr', None))
        elif ln.strip() == '':
            out.append(('blank', None))
        else:
            out.append(('p', ln))
        i += 1
    if in_table:
        out.append(('table', table_buf))
    return out


def parse_table(lines):
    rows = []
    for ln in lines:
        if re.match(r'\|[\s\-:|]+\|$', ln):
            continue
        cells = [c.strip() for c in ln.strip('|').split('|')]
        rows.append(cells)
    return rows


# 차트별 캡션 매핑
CHART_META = {
    'chart_07_experiment_design.png':
        ('[그림 1] 세 가지 리뷰 방식이 4개 도메인의 같은 판단 상황에 적용된다.', None),
    'cb_insights_startup_failure.png':
        ('[그림 4] CB Insights의 폐업 사례 분석. '
         'Poor product-market fit가 주요 폐업 사유 중 하나로 보고된다.',
         'Source: CB Insights, 2024 refresh.'),
    'chart_06_oss_maintainer_burnout.png':
        ('[그림 2] OSS 메인테이너 번아웃. 무급 60%, 관두었거나 관둘 것을 고민 60%.',
         'Source: Tidelift (2024) State of the Open Source Maintainer Report (n=437).'),
    'chart_03_neurips_submission_explosion.png':
        ('[그림 3] NeurIPS 제출 논문 추이 (2017-2024).',
         'Source: NeurIPS Blog; Paper Copilot NeurIPS Statistics (2024).'),
}
CHART_W = {
    'cb_insights_startup_failure.png': 8,
    'chart_06_oss_maintainer_burnout.png': 10,
    'chart_03_neurips_submission_explosion.png': 11,
    'chart_07_experiment_design.png': 12,
}


# ═══════════════════════════════════════════════════════════════════
# PDF
# ═══════════════════════════════════════════════════════════════════
def build_pdf():
    blocks = parse_md(MD)
    doc = BaseDocTemplate(PDF, pagesize=A4,
                          leftMargin=MARGIN, rightMargin=MARGIN,
                          topMargin=MARGIN, bottomMargin=MARGIN,
                          title='AI-Augmented Review Contest 1단계 사전 설계안',
                          author='김지혁 (kjh0209@kaist.ac.kr)')
    fc1 = Frame(MARGIN, MARGIN, CW, PAGE_H - 2*MARGIN, id='c',
                leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    fb = Frame(MARGIN, MARGIN, CW, PAGE_H - 2*MARGIN, id='b',
               leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([
        PageTemplate(id='C', frames=[fc1], onPage=fc),
        PageTemplate(id='B', frames=[fb], onPage=fp),
    ])

    story = []
    # 표지
    story.append(Spacer(1, 5*cm))
    story.append(Paragraph('AI-Augmented Review Contest 1단계 사전 설계안', S['cmeta']))
    story.append(Spacer(1, 1.2*cm))
    story.append(Paragraph('자료가 많아도 좋은 판단은 왜 어려운가', S['ctitle']))
    story.append(Paragraph('창업·개발·연구·커리어 도메인의 구조적 판단 함정 탐색', S['csub']))
    story.append(Paragraph('12개 seed problem과 3가지 AI 리뷰 방식 비교 실험', S['cmeta']))
    story.append(Spacer(1, 5*cm))
    story.append(Paragraph('김지혁', S['cmeta']))
    story.append(Paragraph('kjh0209@kaist.ac.kr', S['cmeta']))
    story.append(Paragraph('2026년 6월 26일', S['cmeta']))
    story.append(Paragraph('KAIST 문술미래전략대학원 DS Lab', S['cmeta']))
    story.append(NextPageTemplate('B'))
    story.append(PageBreak())

    # MD의 h1 'AI-Augmented...' 부분은 스킵 (표지에 있음)
    skip = True
    for typ, content in blocks:
        # 표지 헤더 영역 (첫 h2까지) 스킵
        if skip:
            if typ == 'h2' and content == '구성':
                skip = False
            else:
                continue
        if typ == 'h1':
            story.append(Paragraph(md_to_html(content), S['h1']))
        elif typ == 'h2':
            story.append(Paragraph(md_to_html(content), S['h2']))
        elif typ == 'h3':
            story.append(Paragraph(md_to_html(content), S['h3']))
        elif typ == 'h4':
            story.append(Paragraph(md_to_html(content), S['h4']))
        elif typ == 'p':
            story.append(Paragraph(md_to_html(content), S['body']))
        elif typ == 'bullet':
            story.append(Paragraph(f'• {md_to_html(content)}', S['bullet']))
        elif typ == 'quote':
            story.append(Paragraph(md_to_html(content), S['quote']))
        elif typ == 'img':
            # path = 'assets/chart_xx.png' 형태
            fname = os.path.basename(content)
            cap, src = CHART_META.get(fname, (None, None))
            w = CHART_W.get(fname, 10)
            story.append(img_(fname, w_cm=w, cap=cap, src=src))
        elif typ == 'cap_para':
            story.append(Paragraph(md_to_html(content), S['cap']))
        elif typ == 'table':
            rows = parse_table(content)
            if rows:
                story.append(tbl(rows))
        elif typ == 'hr':
            pass
        # blank → 무시 (paragraph spaceAfter로 처리)

    doc.build(story)
    print(f'PDF : {PDF} ({os.path.getsize(PDF)/1024:.1f} KB)')


# ═══════════════════════════════════════════════════════════════════
# DOCX
# ═══════════════════════════════════════════════════════════════════
def set_font(run, size=11, bold=False, color=(26, 26, 26), italic=False):
    run.font.name = '맑은 고딕'
    rPr = run._element.get_or_add_rPr()
    existing = rPr.find(qn('w:rFonts'))
    if existing is not None:
        rPr.remove(existing)
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:eastAsia'), '맑은 고딕')
    rFonts.set(qn('w:ascii'), '맑은 고딕')
    rFonts.set(qn('w:hAnsi'), '맑은 고딕')
    rPr.append(rFonts)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor(*color)


def build_docx():
    blocks = parse_md(MD)
    d = Document()
    for s in d.sections:
        s.left_margin = Cm(2.3); s.right_margin = Cm(2.3)
        s.top_margin = Cm(2.3); s.bottom_margin = Cm(2.3)
    n = d.styles['Normal']
    n.font.name = '맑은 고딕'
    n.font.size = Pt(11)
    rPr = n.element.get_or_add_rPr()
    rF = OxmlElement('w:rFonts')
    rF.set(qn('w:eastAsia'), '맑은 고딕')
    rF.set(qn('w:ascii'), '맑은 고딕')
    rF.set(qn('w:hAnsi'), '맑은 고딕')
    rPr.append(rF)
    n.paragraph_format.line_spacing = 1.25
    n.paragraph_format.space_after = Pt(6)

    def H_(t, lv=1):
        sz = {1: 15.5, 2: 12.5, 3: 11, 4: 10.5}.get(lv, 11)
        p = d.add_paragraph()
        r = p.add_run(t)
        set_font(r, size=sz, bold=True, color=(34, 34, 34))
        p.paragraph_format.space_before = Pt({1: 20, 2: 14, 3: 10, 4: 8}.get(lv, 6))
        p.paragraph_format.space_after = Pt({1: 10, 2: 6, 3: 4, 4: 2}.get(lv, 4))

    def P_(t):
        p = d.add_paragraph()
        p.paragraph_format.line_spacing = 1.3
        # inline bold/italic 처리
        for chunk, b, i in inline_runs(t):
            r = p.add_run(chunk)
            set_font(r, bold=b, italic=i)

    def B_(t):
        p = d.add_paragraph(style='List Bullet')
        for chunk, b, i in inline_runs(t):
            r = p.add_run(chunk)
            set_font(r, bold=b, italic=i)

    def Q_(t):
        p = d.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.right_indent = Cm(0.5)
        r = p.add_run(t)
        set_font(r, italic=True, color=(74, 74, 74))

    def I_(name, cm_w=10, cap=None, src=None):
        path = os.path.join(ASSETS, name)
        if not os.path.exists(path):
            return
        p = d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(path, width=Cm(cm_w))
        if cap:
            cp = d.add_paragraph()
            cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = cp.add_run(cap)
            set_font(r, size=9, color=(107, 107, 107))
        if src:
            sp = d.add_paragraph()
            sp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = sp.add_run(src)
            set_font(r, size=8, color=(107, 107, 107), italic=True)

    def T_(rows):
        t = d.add_table(rows=len(rows), cols=len(rows[0]))
        t.style = 'Light Grid Accent 1'
        for i, row in enumerate(rows):
            for j, v in enumerate(row):
                cell = t.rows[i].cells[j]
                cell.text = ''
                r = cell.paragraphs[0].add_run(v)
                set_font(r, bold=(i == 0), size=10)

    # 표지
    for _ in range(6):
        d.add_paragraph()
    pp = d.add_paragraph()
    r = pp.add_run('AI-Augmented Review Contest 1단계 사전 설계안')
    set_font(r, size=10.5, color=(107, 107, 107))
    for _ in range(2):
        d.add_paragraph()
    pp = d.add_paragraph()
    r = pp.add_run('자료가 많아도 좋은 판단은 왜 어려운가')
    set_font(r, size=20, bold=True, color=(34, 34, 34))
    pp = d.add_paragraph()
    r = pp.add_run('창업·개발·연구·커리어 도메인의 구조적 판단 함정 탐색')
    set_font(r, size=12.5, bold=True)
    d.add_paragraph()
    pp = d.add_paragraph()
    r = pp.add_run('12개 seed problem과 3가지 AI 리뷰 방식 비교 실험')
    set_font(r, size=10.5)
    for _ in range(8):
        d.add_paragraph()
    P_('김지혁')
    P_('kjh0209@kaist.ac.kr')
    P_('2026년 6월 26일')
    P_('KAIST 문술미래전략대학원 DS Lab')
    d.add_page_break()

    skip = True
    for typ, content in blocks:
        if skip:
            if typ == 'h2' and content == '구성':
                skip = False
            else:
                continue
        if typ in ('h1', 'h2', 'h3', 'h4'):
            H_(content, int(typ[1]))
        elif typ == 'p':
            P_(content)
        elif typ == 'bullet':
            B_(content)
        elif typ == 'quote':
            Q_(content)
        elif typ == 'img':
            fname = os.path.basename(content)
            cap, src = CHART_META.get(fname, (None, None))
            w = CHART_W.get(fname, 10)
            I_(fname, cm_w=w, cap=cap, src=src)
        elif typ == 'cap_para':
            cp = d.add_paragraph()
            cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = cp.add_run(content)
            set_font(r, size=9, color=(107, 107, 107))
        elif typ == 'table':
            rows = parse_table(content)
            if rows:
                T_(rows)

    d.save(DOCX)
    print(f'DOCX: {DOCX} ({os.path.getsize(DOCX)/1024:.1f} KB)')


def inline_runs(text):
    """ '**bold**' / '*italic*' 분해 → (chunk, bold, italic)."""
    parts = []
    i = 0
    cur = ''
    bold = False
    italic = False
    while i < len(text):
        if text[i:i+2] == '**':
            if cur:
                parts.append((cur, bold, italic))
                cur = ''
            bold = not bold
            i += 2
        elif text[i] == '*' and (i + 1 < len(text)) and text[i + 1] != '*':
            if cur:
                parts.append((cur, bold, italic))
                cur = ''
            italic = not italic
            i += 1
        else:
            cur += text[i]
            i += 1
    if cur:
        parts.append((cur, bold, italic))
    return parts if parts else [(text, False, False)]


if __name__ == '__main__':
    build_pdf()
    build_docx()
