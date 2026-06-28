# -*- coding: utf-8 -*-
"""
사전 설계안 PDF 빌더 v2. 레이아웃 버그 전면 수정.
- Cover 템플릿이 본문 페이지에 적용되던 문제 → NextPageTemplate 추가
- Cover 좌측 바와 글자 겹침 → frame 좌측 마진을 바 안쪽으로 이동
- 표 셀 한글 줄바꿈 안 됨 → 모든 셀 내용을 Paragraph로 래핑
- SectionBanner가 위 콘텐츠와 겹침 → 양의 y 영역에서만 그리도록 수정
- 이미지가 frame 폭 초과 가능성 → max width 캡
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Paragraph, Spacer, Image, PageBreak,
    Table, TableStyle, KeepTogether, Flowable, HRFlowable,
    NextPageTemplate
)
from reportlab.platypus.frames import Frame
from reportlab.platypus.doctemplate import PageTemplate, BaseDocTemplate

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, 'assets')
OUT_PDF = os.path.join(BASE, '사전설계안.pdf')

# ─────────────────────────────────────
pdfmetrics.registerFont(TTFont('Malgun', 'C:/Windows/Fonts/malgun.ttf'))
pdfmetrics.registerFont(TTFont('MalgunBold', 'C:/Windows/Fonts/malgunbd.ttf'))

NAVY = HexColor('#1f3a5f')
ORANGE = HexColor('#c0392b')
BEIGE = HexColor('#f5e6d3')         # legacy
LIGHTGRAY = HexColor('#ecf0f1')
GRAY = HexColor('#7f8c8d')
DARKBROWN = HexColor('#5d4037')

# 차분한 cool 톤 (콜아웃·표 배경용)
PALE_BG = HexColor('#f6f8fb')
ROW_BG = HexColor('#f4f6f9')
SOFT_NAVY = HexColor('#e8edf4')

# ─────────────────────────────────────
# 페이지 마진 / 프레임 좌표
# ─────────────────────────────────────
PAGE_W, PAGE_H = A4
LEFT_BAR_X = 1.4 * cm        # 좌측 장식 바 X 좌표
CONTENT_LEFT = 2.2 * cm      # 본문/표지 좌측 마진 (바 오른쪽)
CONTENT_RIGHT = 2 * cm       # 우측 마진
CONTENT_TOP = 2 * cm
CONTENT_BOTTOM = 1.8 * cm
CONTENT_W = PAGE_W - CONTENT_LEFT - CONTENT_RIGHT

# ─────────────────────────────────────
def make_style(name, **kwargs):
    base = dict(fontName='Malgun', fontSize=10, leading=15, textColor=HexColor('#222222'))
    base.update(kwargs)
    return ParagraphStyle(name=name, **base)

S = {
    'title':       make_style('title', fontName='MalgunBold', fontSize=24, leading=30,
                               textColor=NAVY, alignment=TA_LEFT, spaceAfter=8),
    'subtitle':    make_style('subtitle', fontName='Malgun', fontSize=12, leading=17,
                               textColor=ORANGE, alignment=TA_LEFT, spaceAfter=20),
    'h1':          make_style('h1', fontName='MalgunBold', fontSize=18, leading=24,
                               textColor=NAVY, spaceBefore=14, spaceAfter=10),
    'h2':          make_style('h2', fontName='MalgunBold', fontSize=14, leading=20,
                               textColor=NAVY, spaceBefore=14, spaceAfter=6),
    'h3':          make_style('h3', fontName='MalgunBold', fontSize=11.5, leading=17,
                               textColor=DARKBROWN, spaceBefore=10, spaceAfter=4),
    'h4':          make_style('h4', fontName='MalgunBold', fontSize=10.5, leading=15,
                               textColor=NAVY, spaceBefore=6, spaceAfter=3),
    'body':        make_style('body', fontSize=9.5, leading=14.5, alignment=TA_JUSTIFY,
                               spaceAfter=5),
    'bodysmall':   make_style('bodysmall', fontSize=9, leading=13, spaceAfter=3),
    'bullet':      make_style('bullet', fontSize=9.5, leading=14, leftIndent=15,
                               bulletIndent=4, spaceAfter=2),
    'quote':       make_style('quote', fontSize=10, leading=15, leftIndent=18,
                               textColor=NAVY, fontName='MalgunBold',
                               spaceBefore=4, spaceAfter=6),
    'calloutP':    make_style('calloutP', fontSize=9.5, leading=14.5,
                               spaceBefore=0, spaceAfter=0),
    'caption':     make_style('caption', fontSize=8, leading=11, textColor=GRAY,
                               alignment=TA_CENTER, spaceBefore=3, spaceAfter=4),
    'source':      make_style('source', fontSize=7.5, leading=10, textColor=GRAY,
                               alignment=TA_LEFT, spaceBefore=1, spaceAfter=10),
    'covertitle':  make_style('covertitle', fontName='MalgunBold', fontSize=30, leading=38,
                               textColor=NAVY, alignment=TA_LEFT),
    'covertitle2': make_style('covertitle2', fontName='MalgunBold', fontSize=16, leading=22,
                               textColor=ORANGE, alignment=TA_LEFT),
    'covermeta':   make_style('covermeta', fontSize=11, leading=16, textColor=GRAY),
    'tdr':         make_style('tdr', fontSize=8.5, leading=12, alignment=TA_LEFT),  # table cell
    'tdr_head':    make_style('tdr_head', fontName='MalgunBold', fontSize=8.5,
                               leading=12, alignment=TA_CENTER, textColor=white),
    'tdr_white':   make_style('tdr_white', fontName='MalgunBold', fontSize=10.5,
                               leading=14, alignment=TA_LEFT, textColor=white),
    'end':         make_style('end', fontSize=9, alignment=TA_CENTER, textColor=GRAY),
}


# ─────────────────────────────────────
# 페이지 데코레이터
# ─────────────────────────────────────
def page_decorator(canv, doc):
    """본문 페이지: 좌측에 얇은 navy 바(콘텐츠와 겹치지 않음) + 상하 라인."""
    canv.saveState()
    # 좌측 얇은 바 (CONTENT_LEFT 바깥에 위치)
    canv.setStrokeColor(NAVY)
    canv.setLineWidth(2)
    canv.line(LEFT_BAR_X, PAGE_H - 3*cm, LEFT_BAR_X, 3*cm)
    # 상단 라인
    canv.setLineWidth(0.5)
    canv.line(CONTENT_LEFT, PAGE_H - 1.4*cm, PAGE_W - CONTENT_RIGHT, PAGE_H - 1.4*cm)
    # 상단 라벨
    canv.setFont('Malgun', 8)
    canv.setFillColor(ORANGE)
    canv.circle(CONTENT_LEFT + 0.15*cm, PAGE_H - 1.15*cm, 2, fill=1, stroke=0)
    canv.setFillColor(NAVY)
    canv.drawString(CONTENT_LEFT + 0.4*cm, PAGE_H - 1.2*cm,
                    'KAIST 문술미래전략대학원 DS Lab · AI-Augmented Review Contest · 1단계 사전 설계안')
    # 페이지 번호
    canv.setFillColor(GRAY)
    canv.drawRightString(PAGE_W - CONTENT_RIGHT, PAGE_H - 1.2*cm, f'{doc.page:02d}')
    # 하단 라인
    canv.setStrokeColor(GRAY)
    canv.setLineWidth(0.3)
    canv.line(CONTENT_LEFT, 1.2*cm, PAGE_W - CONTENT_RIGHT, 1.2*cm)
    canv.setFont('Malgun', 7)
    canv.setFillColor(GRAY)
    canv.drawCentredString(PAGE_W/2, 0.9*cm,
                            '김지혁  ·  kjh0209@kaist.ac.kr  ·  2026.06.26')
    canv.restoreState()


def cover_decorator(canv, doc):
    """표지 페이지: 좌측 두꺼운 바 (콘텐츠 영역 바깥)."""
    canv.saveState()
    canv.setStrokeColor(NAVY)
    canv.setLineWidth(3)
    canv.line(LEFT_BAR_X, PAGE_H - 3*cm, LEFT_BAR_X, 3*cm)
    canv.setStrokeColor(NAVY)
    canv.setLineWidth(1)
    canv.line(PAGE_W - 3*cm, 2*cm, PAGE_W - 2*cm, 2*cm)
    canv.line(PAGE_W - 2*cm, 2*cm, PAGE_W - 2*cm, 3*cm)
    canv.restoreState()


# ─────────────────────────────────────
# Section Banner. 양의 영역만 사용
# ─────────────────────────────────────
class SectionBanner(Flowable):
    def __init__(self, num, ko_title, en_subtitle, width=None):
        Flowable.__init__(self)
        self.num = str(num)
        self.ko = ko_title
        self.en = en_subtitle
        self.width = width if width is not None else CONTENT_W
        self.height = 1.5 * cm  # 충분히 큼

    def wrap(self, availWidth, availHeight):
        return self.width, self.height

    def draw(self):
        c = self.canv
        # 모든 좌표가 0 ~ self.height 사이여야 함
        # 번호
        c.setFont('MalgunBold', 22)
        c.setFillColor(NAVY)
        c.drawString(0, self.height - 24, self.num)
        # 제목
        c.setFont('MalgunBold', 18)
        c.drawString(50, self.height - 24, self.ko)
        # 영문 부제
        c.setFont('Malgun', 8.5)
        c.setFillColor(ORANGE)
        c.drawString(50, self.height - 24 - 13, self.en)
        # 하단 구분선
        c.setStrokeColor(NAVY)
        c.setLineWidth(0.4)
        c.line(0, 0, self.width, 0)


def banner(num, ko, en):
    return [SectionBanner(num, ko, en), Spacer(1, 0.5*cm)]


# ─────────────────────────────────────
# 유틸: 텍스트→Paragraph (표 셀용)
# ─────────────────────────────────────
def P(text, style='tdr'):
    """문자열을 안전하게 Paragraph로 변환. & 등 escape 처리."""
    if isinstance(text, Paragraph):
        return text
    if not isinstance(text, str):
        text = str(text)
    # XML 특수문자 escape
    safe = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    # 원래 의도된 태그(<b>, <font>, <br/>, <i>) 복원
    for tag in ('b', 'i'):
        safe = safe.replace(f'&lt;{tag}&gt;', f'<{tag}>').replace(f'&lt;/{tag}&gt;', f'</{tag}>')
    safe = safe.replace('&lt;br/&gt;', '<br/>').replace('&lt;br /&gt;', '<br/>')
    # font 태그
    import re
    safe = re.sub(r'&lt;font([^&]*?)&gt;', r'<font\1>', safe)
    safe = safe.replace('&lt;/font&gt;', '</font>')
    return Paragraph(safe, S[style])


def callout_box(text):
    """좌측 navy 보더 + 매우 옅은 cool 배경. 본문과 겹치지 않도록 위아래 spacer 포함."""
    p = Paragraph(text, S['calloutP'])
    t = Table([[p]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, 0), PALE_BG),
        ('LINEBEFORE', (0, 0), (0, 0), 2.5, NAVY),
        ('LEFTPADDING', (0, 0), (0, 0), 14),
        ('RIGHTPADDING', (0, 0), (0, 0), 14),
        ('TOPPADDING', (0, 0), (0, 0), 11),
        ('BOTTOMPADDING', (0, 0), (0, 0), 11),
    ]))
    return KeepTogether([Spacer(1, 4), t, Spacer(1, 10)])


def img(name, width_cm=15, caption=None, source=None):
    path = os.path.join(ASSETS, name)
    if not os.path.exists(path):
        return Paragraph(f'<i>[이미지 없음: {name}]</i>', S['caption'])
    from PIL import Image as PILImage
    pil = PILImage.open(path)
    ratio = pil.height / pil.width
    max_w = CONTENT_W - 0.5*cm  # 안전 마진
    w = min(width_cm * cm, max_w)
    h = w * ratio
    # 너무 키 큰 이미지 캡 (페이지 절반 이상이면 줄임)
    max_h = (PAGE_H - CONTENT_TOP - CONTENT_BOTTOM) * 0.55
    if h > max_h:
        h = max_h
        w = h / ratio
    flow = [Image(path, width=w, height=h)]
    if caption:
        flow.append(Paragraph(caption, S['caption']))
    if source:
        flow.append(Paragraph(source, S['source']))
    return KeepTogether(flow)


def example_table(headers, rows, col_widths=None, head_font_size=8.5, body_font_size=8):
    """표. 모든 셀을 Paragraph로 wrap."""
    n = len(headers)
    if col_widths is None:
        col_widths = [CONTENT_W / n] * n
    # head_style
    head_style = ParagraphStyle('h_head', fontName='MalgunBold', fontSize=head_font_size,
                                  leading=head_font_size + 3, alignment=TA_CENTER,
                                  textColor=white)
    body_style = ParagraphStyle('h_body', fontName='Malgun', fontSize=body_font_size,
                                  leading=body_font_size + 3.5, alignment=TA_LEFT)
    head_row = [Paragraph(str(h).replace('&', '&amp;'), head_style) for h in headers]
    data = [head_row]
    for r in rows:
        row = [Paragraph(str(c).replace('&', '&amp;'), body_style) if not isinstance(c, Paragraph) else c
               for c in r]
        data.append(row)
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.3, GRAY),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, LIGHTGRAY]),
    ]))
    return t


# ═══════════════════════════════════════════════════════════════════════════
doc = BaseDocTemplate(
    OUT_PDF, pagesize=A4,
    leftMargin=CONTENT_LEFT, rightMargin=CONTENT_RIGHT,
    topMargin=CONTENT_TOP, bottomMargin=CONTENT_BOTTOM,
    title='AI-Augmented Review Contest 1단계 사전 설계안',
    author='김지혁 (kjh0209@kaist.ac.kr)',
)

frame_cover = Frame(CONTENT_LEFT, CONTENT_BOTTOM,
                     CONTENT_W, PAGE_H - CONTENT_TOP - CONTENT_BOTTOM,
                     id='cover',
                     leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
frame_body = Frame(CONTENT_LEFT, CONTENT_BOTTOM,
                    CONTENT_W, PAGE_H - CONTENT_TOP - CONTENT_BOTTOM - 0.4*cm,
                    id='body',
                    leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)

doc.addPageTemplates([
    PageTemplate(id='Cover', frames=[frame_cover], onPage=cover_decorator),
    PageTemplate(id='Body', frames=[frame_body], onPage=page_decorator),
])

story = []

# ─────────────────────────────────────
# COVER PAGE
# ─────────────────────────────────────
story.append(Spacer(1, 2.5*cm))
story.append(Paragraph('KAIST 문술미래전략대학원 DS Lab', S['covermeta']))
story.append(Paragraph('AI-AUGMENTED REVIEW CONTEST', S['subtitle']))
story.append(Spacer(1, 0.3*cm))
story.append(Paragraph('자료가 많아도', S['covertitle']))
story.append(Paragraph('좋은 판단은 왜 어려운가', S['covertitle']))
story.append(Spacer(1, 0.3*cm))
story.append(Paragraph(' 창업·개발·연구·커리어 도메인의<br/>구조적 판단 함정 탐색', S['covertitle2']))
story.append(Spacer(1, 1.0*cm))
story.append(Paragraph(
    '<b>부제</b>: 12개 seed problem과 3가지 AI 리뷰 방식 '
    '(일반 / Decision-First / Evidence Gap-First) 비교 실험',
    S['body']))
story.append(Spacer(1, 3.5*cm))
story.append(HRFlowable(width='100%', thickness=0.5, color=NAVY))
story.append(Spacer(1, 0.3*cm))
story.append(Paragraph('1단계 사전 설계안 (Submission #1. Experiment Plan)', S['covermeta']))
story.append(Paragraph('마감: 2026년 6월 26일 (금)', S['covermeta']))
story.append(Spacer(1, 0.4*cm))
story.append(Paragraph('<b>참가자</b>: 김지혁  ·  kjh0209@kaist.ac.kr', S['covermeta']))

# ★ 핵심: 다음 페이지부터 Body 템플릿 사용
story.append(NextPageTemplate('Body'))
story.append(PageBreak())

# ─────────────────────────────────────
# 목차
# ─────────────────────────────────────
story.append(Paragraph('목차  ·  TABLE OF CONTENTS', S['h1']))
story.append(HRFlowable(width='100%', thickness=0.5, color=NAVY, spaceAfter=12))

toc_items = [
    ('0', '한 문장 요약', 'ONE-LINE SUMMARY'),
    ('1', '전체 문제의식', 'PROBLEM STATEMENT'),
    ('2', '비교할 AI 리뷰 방식 3종', 'THREE REVIEW METHODS'),
    ('3', 'Seed Problems. 12개 문제 후보', 'SEED PROBLEMS (BASELINE)'),
    ('4', 'Task structure · 워크플로 설계', 'WORKFLOW DESIGN'),
    ('5', 'Human-AI Interface · 역할 분담', 'ROLE DIVISION'),
    ('6', '검증하고자 하는 가설 (Pre-registered)', 'PRE-REGISTERED HYPOTHESES'),
    ('7', '가설 검증 방법', 'VERIFICATION PROTOCOL'),
    ('8', '자료 조사 범위 · 표적 · 검색 전략', 'SEARCH STRATEGY'),
    ('9', '예상 최종 결과물', 'EXPECTED DELIVERABLES'),
    ('10', '기대 효과', 'EXPECTED OUTCOMES'),
    ('A', '사용된 차트 및 에셋 목록', 'ASSETS REFERENCE'),
]
toc_data = []
toc_style = ParagraphStyle('toc', fontName='Malgun', fontSize=10.5, leading=18)
for num, ko, en in toc_items:
    toc_data.append([
        Paragraph(f'<b><font color="#c0392b">{num}</font></b>', toc_style),
        Paragraph(f'<b>{ko}</b>  <font color="#7f8c8d" size="8">· {en}</font>', toc_style),
    ])
toc_tbl = Table(toc_data, colWidths=[1.5*cm, CONTENT_W - 1.5*cm])
toc_tbl.setStyle(TableStyle([
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ('LEFTPADDING', (0, 0), (-1, -1), 0),
    ('TOPPADDING', (0, 0), (-1, -1), 4),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
]))
story.append(toc_tbl)
story.append(PageBreak())

# ─────────────────────────────────────
# 섹션 0
# ─────────────────────────────────────
story += banner('00', '한 문장 요약', 'ONE-LINE SUMMARY')
story.append(callout_box(
    '창업·개발·연구·커리어 도메인에는 자료가 많아도 쉽게 내리기 어려운 판단이 있다. '
    '이 설계안은 같은 판단 문제를 <b>일반 AI 리뷰, Decision-First 리뷰, Evidence '
    'Gap-First 리뷰</b> 세 방식으로 조사해보고, 어떤 방식이 구조적 문제, 검증 질문, '
    '근거 공백, 판단 보류 지점을 더 잘 드러내는지 비교하려는 계획이다.'))

# ─────────────────────────────────────
# 섹션 1
# ─────────────────────────────────────
story += banner('01', '전체 문제의식', 'PROBLEM STATEMENT')
story.append(Paragraph(
    'AI를 쓰면 자료를 찾고 요약하는 속도는 확실히 빨라진다. 그런데 실제 의사결정에서 '
    '더 중요한 질문은 따로 있다.', S['body']))
story.append(Paragraph('"이 자료만 보고 지금 판단해도 되는가?"', S['quote']))
story.append(Spacer(1, 2))
for line in [
    '<b>창업자</b>는 "이 아이디어를 계속 밀어도 되는가?"를 판단해야 한다.',
    '<b>개발자</b>는 "이 라이브러리나 AI 생성 코드를 우리 프로젝트에 넣어도 되는가?"를 판단해야 한다.',
    '<b>연구자</b>는 "이 주제가 진짜 research gap인가?"를 판단해야 한다.',
    '<b>구직자</b>는 "이 JD와 회사가 내 성장에 맞는가?"를 판단해야 한다.',
]:
    story.append(Paragraph(f'• {line}', S['bullet']))

story.append(Spacer(1, 6))
story.append(Paragraph(
    '이 판단들이 어려운 이유는 자료가 부족해서만은 아니다. 오히려 자료가 많기 때문에 '
    '더 헷갈리는 경우도 있다. 이 설계안에서는 그 이유를 세 가지로 본다.', S['body']))

trio = [
    ('1. 검증 부족', 'AI가 그럴듯하게 정리해줘도, 사용자는 무엇을 추가로 확인해야 하는지 모를 수 있다.'),
    ('2. 지표 착시', '시장 규모, GitHub star, citation 수, 회사 브랜드처럼 보기 쉬운 지표가 실제 가치를 대신하는 것처럼 보일 수 있다.'),
    ('3. 근거 공백', '결론을 내리기 위해 꼭 필요한 근거가 빠져 있어도, AI는 일단 그럴듯한 결론을 먼저 만들 수 있다.'),
]
trio_rows = []
for k, v in trio:
    trio_rows.append([
        Paragraph(f'<b><font color="#c0392b">{k}</font></b>', S['bodysmall']),
        Paragraph(v, S['bodysmall']),
    ])
trio_tbl = Table(trio_rows, colWidths=[3.5*cm, CONTENT_W - 3.5*cm])
trio_tbl.setStyle(TableStyle([
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ('BACKGROUND', (0, 0), (-1, -1), PALE_BG),
    ('LINEBEFORE', (0, 0), (0, -1), 2.5, NAVY),
    ('LEFTPADDING', (0, 0), (-1, -1), 12),
    ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ('TOPPADDING', (0, 0), (-1, -1), 8),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ('LINEBELOW', (0, 0), (-1, -2), 0.3, white),
]))
story.append(Spacer(1, 4))
story.append(trio_tbl)

story.append(Spacer(1, 8))
story.append(Paragraph(
    '이 세 가지는 완전히 새롭게 만든 개념이라기보다, 기존 연구에서 오래 다뤄온 문제들이 '
    'AI 자료조사 상황에서 다시 나타나는 형태에 가깝다. 검증 부족은 자동화 편향'
    '(automation bias)과 검증 복잡성(Lyell &amp; Coiera, 2017), 지표 착시는 Goodhart의 '
    '법칙(Manheim &amp; Garrabrant, 2018), 근거 공백은 LLM의 과신(overconfidence)과 '
    '환각(hallucination) 문제(Walters &amp; Wilder, 2023; arXiv:2507.06306 등)와 '
    '연결된다.', S['body']))

story.append(Spacer(1, 6))
story.append(Paragraph('그래서 핵심 질문은 다음과 같다.', S['body']))
story.append(callout_box(
    'AI를 단순 요약 도구로 쓸 때보다, <b>판단 조건과 근거 공백을 먼저 찾게 만들면</b> '
    '더 빠르고 깊은 리뷰가 가능한가?'))
story.append(Paragraph(
    '이 설계안의 목표는 특정 도메인의 해법을 바로 내놓는 것이 아니다. 창업, 개발, 연구, '
    '커리어에서 반복되는 판단 실패 패턴을 먼저 찾고, AI를 어떤 순서로 써야 그 패턴이 '
    '더 잘 보이는지 비교해보려는 것이다.', S['body']))

story.append(PageBreak())

# ─────────────────────────────────────
# 섹션 2
# ─────────────────────────────────────
story += banner('02', '비교할 AI 리뷰 방식 3종', 'THREE REVIEW METHODS')
story.append(img('chart_07_experiment_design.png', width_cm=15.5,
                  caption='실험 설계: 3가지 AI 리뷰 방식 × 4개 도메인 비교'))

story.append(Paragraph('방식 A.  일반 AI 리뷰', S['h2']))
story.append(Paragraph('가장 흔한 방식이다. 사용자는 AI에게 바로 묻는다.', S['body']))
story.append(Paragraph('"이 주제에 대해 조사하고 결론을 정리해줘."', S['quote']))
story.append(Paragraph(
    '장점은 분명하다. 빠르고, 정리가 깔끔하고, 처음 보는 주제의 전체 그림을 잡는 데 도움이 '
    '된다. 하지만 결론이 너무 빨리 나오기 때문에 사용자가 그 결론에 고정될 수 있다. 또 어떤 '
    '근거가 비어 있는지, 어떤 부분은 판단을 보류해야 하는지 잘 드러나지 않는다.', S['body']))
story.append(Spacer(1, 4))
story.append(Paragraph(
    '이 방식은 Tversky &amp; Kahneman(1974)의 anchoring bias와 연결된다. 최근 SynAnchors '
    '벤치마크(arXiv:2505.15392)도 LLM이 anchoring 영향을 받을 수 있음을 보고한다.',
    S['bodysmall']))

story.append(PageBreak())

story.append(Paragraph('방식 B.  Decision-First 리뷰', S['h2']))
story.append(Paragraph('이 방식은 결론보다 먼저 <b>판단 상황과 판단 조건</b>을 정한다.', S['body']))
story.append(Paragraph('"이 판단을 책임 있게 내리려면 무엇을 확인해야 하는가?"', S['quote']))
story.append(Paragraph(
    '예를 들어 "이 라이브러리를 도입해도 되는가?"라는 질문이 있다면, 바로 추천을 받지 않는다. '
    '먼저 유지보수 상태, 보안 위험, 팀 적합성, migration cost처럼 실제 판단에 필요한 조건을 '
    '뽑는다. 그런 다음 그 조건을 채우는 자료를 찾는다.', S['body']))
story.append(Spacer(1, 4))
story.append(Paragraph(
    '<b>주 산출물</b>: Verification Question Map · 판단 조건 목록 · 고위험 검증 질문 목록',
    S['bodysmall']))

story.append(Paragraph('방식 C.  Evidence Gap-First 리뷰', S['h2']))
story.append(Paragraph('이 방식은 한 단계 더 보수적으로 접근한다. 핵심 질문은 다음과 같다.', S['body']))
story.append(Paragraph('"현재 자료만으로 이 판단을 내리기에 무엇이 부족한가?"', S['quote']))
story.append(Paragraph(
    'AI에게 결론을 먼저 요구하지 않고, 결론을 막는 근거 공백부터 찾게 한다. 각 근거는 '
    '"충족 / 부분 충족 / 미충족 / 확인 불가"로 나눈다. 최종 결과도 항상 "추천"일 필요는 없다. '
    '오히려 "판단 보류"나 "추가 조사 필요"가 더 좋은 결론일 수 있다.', S['body']))
story.append(Spacer(1, 4))
story.append(Paragraph(
    '<b>주 산출물</b>: Evidence Gap Ledger · 판단 보류 항목 · 추가 조사 필요 항목 · 근거 충족도 표',
    S['bodysmall']))

story.append(Spacer(1, 8))
story.append(Paragraph('Evidence Gap Ledger 예시', S['h4']))
# 컬럼 폭을 내용에 맞게 조정. 6개 컬럼, 세로 폭 좁힘
egl_cols = [2.4*cm, 2.5*cm, 2.5*cm, 1.8*cm, 4.2*cm, CONTENT_W - 2.4 - 2.5 - 2.5 - 1.8 - 4.2*cm]
# total = CONTENT_W → 마지막 = CONTENT_W - 13.4cm
# CONTENT_W = A4 - 4.2cm ≈ 16.8cm → last = 3.4cm
egl_cols = [2.4*cm, 2.5*cm, 2.5*cm, 1.8*cm, 4.2*cm, 3.4*cm]
story.append(example_table(
    ['판단 상황', 'AI가 낼 법한 결론', '필요한 핵심 근거', '현재 근거', '부족한 근거', '최종 판정'],
    [['이 라이브러리를 도입할까?',
      'Star가 많아 좋아 보임',
      '유지보수, 보안, 팀 적합성',
      '일부 충족',
      'CVE 이력, issue response, migration cost',
      '추가 조사 필요']],
    col_widths=egl_cols, head_font_size=8, body_font_size=8
))

story.append(PageBreak())

# ─────────────────────────────────────
# 섹션 3 도입부
# ─────────────────────────────────────
story += banner('03', 'Seed Problems. 12개 문제 후보', 'SEED PROBLEMS (BASELINE)')
story.append(Paragraph(
    '아래 12개 문제는 최종 결과물이 아니라, <b>실험 설계 단계에서 도메인 grounding과 '
    'prompt 검증을 위해 사전 작성한 seed problems</b>이다.', S['body']))

story.append(Paragraph('이 seed problems의 역할:', S['h4']))
for item in [
    '세 리뷰 방식이 어떤 문제를 재발견하는지 확인하는 기준선',
    'AI-only 방식이 놓치는 문제 유형을 비교하기 위한 출발점',
    'Decision-First / Evidence Gap-First 방식에서 문제가 어떻게 재정의되는지 관찰하기 위한 초기 문제 후보',
    '최종 결과물에 포함될 문제 후보군',
]:
    story.append(Paragraph(f'• {item}', S['bullet']))

story.append(Paragraph('실험 후 가능한 변화:', S['h4']))
for item in [
    '일부 seed problem은 더 정확한 문제 진술로 <b>재정의</b>된다.',
    '일부 seed problem은 근거 부족으로 <b>탈락</b>한다.',
    'AI 리뷰 과정에서 seed에 없던 <b>새로운 문제가 추가</b>된다.',
]:
    story.append(Paragraph(f'• {item}', S['bullet']))

story.append(Paragraph('각 seed problem은 다음 3요소로 작성한다:', S['h4']))
for item in [
    '<b>Failure scenario</b>: 누가, 어떤 판단을 했고, 무엇이 망가졌는가',
    '<b>Mechanism</b>: 왜 이 실패가 구조적으로 반복되는가',
    '<b>Why AI can worsen it</b>: AI가 왜 이 문제를 해결하지 못하고 강화할 수 있는가',
]:
    story.append(Paragraph(f'• {item}', S['bullet']))


# ─────────────────────────────────────
# 도메인별 Seed Problem 작성 헬퍼
# ─────────────────────────────────────
def seed_problem(title, failure, mechanism, ai_worsen, evidence_list):
    out = []
    out.append(Paragraph(title, S['h3']))
    out.append(Paragraph('실패 장면', S['h4']))
    out.append(Paragraph(failure, S['body']))
    out.append(Paragraph('반복되는 구조', S['h4']))
    out.append(Paragraph(mechanism, S['body']))
    out.append(Paragraph('AI가 문제를 키울 수 있는 이유', S['h4']))
    out.append(Paragraph(ai_worsen, S['body']))
    out.append(Paragraph('판단 전에 확인할 근거', S['h4']))
    for item in evidence_list:
        out.append(Paragraph(f'• {item}', S['bullet']))
    return out


# 3.1 창업
story.append(PageBreak())
story.append(Paragraph('3.1  창업 도메인', S['h2']))
story.append(callout_box('<b>대표 판단 상황</b>: 이 창업 아이디어를 계속 밀어도 되는가, 아니면 pivot해야 하는가?'))

story.append(img('cb_insights_startup_failure.png', width_cm=10,
                  caption='CB Insights "Top 9 reasons for startup failure" (385개 폐업 사례 분석, 2023~). '
                          'Poor product-market fit가 43%로 주요 폐업 사유 중 하나로 보고됨.',
                  source='Source: CB Insights, 2024 refresh · cbinsights.com/research/report/startup-failure-reasons-top/'))

story.append(PageBreak())

story += seed_problem(
    '창업 Seed 1.  시장 규모 자료가 고객 pain 검증을 대체하는 문제',
    '초기 창업자가 AI에게 "AI 멘탈헬스 챗봇 시장이 유망한가?"를 묻는다. AI는 글로벌 시장 규모, '
    'CAGR, 경쟁사, 정신건강 수요 증가, AI 상담 사례를 정리해준다. 창업자는 이를 보고 "시장 검증은 '
    '됐다"고 판단하고 MVP 개발에 몇 달을 투입한다. 하지만 출시 후 고객 인터뷰를 해보면 월 구독료를 '
    '낼 의향이 있는 사람은 거의 없고, 많은 사용자는 무료 콘텐츠나 기존 상담 앱으로 충분하다고 답한다.',
    '시장 규모 자료는 주로 <b>공급 측 정보</b>다. 반면 창업자가 확인해야 하는 것은 특정 고객군의 '
    '지불 의사, 문제 빈도, 기존 대안에 대한 불만, 전환 가능성이다. 시장 보고서와 경쟁사 정보는 '
    '온라인에 많지만, 실제 구매 행동은 인터뷰나 실험 없이는 잘 보이지 않는다. 그래서 자료가 '
    '풍부하다는 사실이 근거가 충분하다는 착각으로 이어질 수 있다. 이는 CB Insights가 폐업 '
    '사례 분석에서 반복적으로 지적한 product-market fit 실패 패턴과 같은 방향으로 볼 수 있다.',
    '문제는 AI가 찾기 쉬운 자료가 대부분 시장 보고서, 뉴스, 경쟁사 설명이라는 점이다. 이런 자료가 '
    '깔끔하게 정리되면, 아직 고객 검증을 하지 않았는데도 시장을 충분히 확인한 것처럼 느끼기 쉽다.',
    ['고객이 이미 돈이나 시간을 쓰고 있는 기존 대안',
     '현재 방식에 대한 강한 불만',
     '구매 결정권자 존재 여부',
     '유료 전환 가능성',
     '초기 고객 접근 가능성'])

story += seed_problem(
    '창업 Seed 2.  인터뷰의 긍정 반응이 실제 수요로 오해되는 문제',
    '창업자가 잠재 고객 20명에게 아이디어를 설명하고 "좋네요", "있으면 써볼 것 같아요"라는 답을 '
    '받는다. AI에게 인터뷰 노트를 넣으면 AI는 "대부분의 응답자가 문제에 공감했고 사용 의향을 '
    '보였다"고 요약한다. 창업자는 이를 수요 검증으로 받아들이지만, 실제 pre-order나 유료 파일럿 '
    '제안에는 대부분 응답하지 않는다.',
    '인터뷰에서 긍정 반응은 쉽게 나온다. 응답자는 예의를 차리기도 하고, 무료로 써보는 상황을 '
    '상상하기도 한다. Rob Fitzpatrick(2013)은 The Mom Test에서 '
    '"<b>compliments are the fool\'s gold of customer learning</b>"이라고 표현한다. 창업에서 더 '
    '중요한 신호는 칭찬이 아니라 사실과 약속(facts and commitments), 즉 이미 어떤 대안을 쓰고 '
    '있는지, 돈이나 시간을 실제로 낼 의사가 있는지다.',
    'AI는 인터뷰 텍스트에서 긍정 표현을 잘 추출한다. 하지만 그 표현이 실제 행동으로 이어질지는 '
    '따로 확인하지 못한다. 오히려 인터뷰 요약이 깔끔해질수록 긍정 신호가 더 강한 근거처럼 보일 '
    '수 있다.',
    ['실제 행동 기반 evidence',
     '가격 질문에 대한 반응',
     '기존 대안 사용 여부',
     '문제 발생 빈도',
     '고객이 스스로 해결하려고 시도한 기록'])

story.append(img('chart_01_mit_genai_pilot_failure.png', width_cm=13,
                  caption='AI 트렌드 ≠ 도입 가능성. Seed 3을 뒷받침하는 보조 근거 (기업 GenAI 파일럿 영역).',
                  source='Source: MIT Media Lab NANDA (2025) "The GenAI Divide". B급 보조 근거로 사용하며, 최종 결과물 작성 시 원문 기준으로 재확인 예정.'))

story += seed_problem(
    '창업 Seed 3.  AI 트렌드가 문제 정의를 앞서는 문제',
    '창업자가 "AI를 활용한 B2B 업무 자동화 아이디어"를 찾기 위해 AI에게 유망 아이디어를 묻는다. '
    'AI는 HR, 법무, 영업, 회계 자동화 등 여러 아이디어를 제시하고, 각 아이디어에 대해 시장성·생산성 '
    '향상·자동화 가능성을 설명한다. 창업자는 기술적으로 구현 가능한 아이디어를 선택하지만, 실제 '
    '고객은 해당 업무를 아직 AI에 맡길 만큼 신뢰하지 않거나 기존 workflow 변경 비용을 부담하려 '
    '하지 않는다.',
    'AI 적용 가능성과 고객의 실제 urgency는 다르다. 어떤 업무가 기술적으로 자동화 가능하더라도, '
    '고객이 신뢰·규제·책임·내부 프로세스 문제 때문에 도입하지 않을 수 있다. '
    '<b>MIT Media Lab NANDA(2025)</b> 보고서는 기업 GenAI 도입 영역에서 비슷한 구조를 보여주는 '
    '보조 근거로 활용한다. 다만 이 자료가 창업 Seed 3을 직접 증명하는 것은 아니므로, '
    '"기술 적용 가능성 ≠ 실제 도입 가치"라는 인접 구조의 간접 근거로만 다룬다.',
    'AI는 최신 기술 적용 사례와 자동화 가능성을 많이 제시한다. 반면 실제 도입 장벽, 책임 소재, '
    '조직 내부 승인 과정 같은 비정형 맥락은 덜 드러난다. 그래서 AI가 제시한 "가능한 아이디어"가 '
    '어느새 "해야 할 아이디어"처럼 보일 수 있다.',
    ['기존 방식 대비 AI가 만드는 명확한 개선 폭',
     '고객이 AI 기능 자체가 아니라 결과에 돈을 내는지',
     'AI 없이도 해결 가능한 문제인지',
     '도입 장벽과 신뢰 장벽',
     '데이터 접근 가능성'])

# 3.2 개발
story.append(PageBreak())
story.append(Paragraph('3.2  개발 도메인', S['h2']))
story.append(callout_box('<b>대표 판단 상황</b>: 이 기술, 라이브러리, 또는 AI 생성 코드를 실제 프로젝트에 도입해도 되는가?'))

story.append(img('chart_06_oss_maintainer_burnout.png', width_cm=14,
                  caption='OSS 메인테이너의 60%가 무급, 60%가 관두었거나 관둘 것을 고민 중. 1/5는 이미 관둠.',
                  source='Source: Tidelift (2024) "State of the Open Source Maintainer Report" (n=437); Linux Foundation Census II (2022)'))

story.append(img('chart_02_nyu_copilot_security.png', width_cm=11,
                  caption='GitHub Copilot 생성 코드 1,689건 중 ~40%가 보안 결함 포함 (MITRE Top-25 CWE).',
                  source='Source: Pearce, Ahmad, Tan, Dolan-Gavitt, Karri (NYU, 2022) IEEE S&amp;P / arXiv:2108.09293'))

story.append(PageBreak())

story += seed_problem(
    '개발 Seed 1.  과거 인기 신호가 현재 유지보수 상태를 가리는 문제',
    '개발자가 결제·인증·데이터 처리처럼 중요한 기능에 사용할 OSS 라이브러리를 AI에게 추천받는다. '
    'AI는 "GitHub star가 많고 README가 잘 정리되어 있다"는 이유로 특정 라이브러리를 추천한다. '
    '도입 당시에는 문제없이 작동하지만, 몇 달 뒤 보안 취약점이나 breaking change가 발생했을 때 '
    'maintainer 응답이 느려 팀이 자체 fork를 유지해야 하는 상황이 생긴다.<br/><br/>'
    'faker.js/colors.js 사보타지, xz-utils 백도어, Log4Shell 같은 사례는 모두 오픈소스 의존성이 '
    '넓게 쓰이는 데 비해 유지보수·검증 책임이 소수에게 집중될 수 있음을 보여준다.',
    'GitHub star, 블로그 언급, StackOverflow 답변은 대부분 <b>과거의 누적 관심도</b>다. 반면 '
    '라이브러리 도입에서 중요한 것은 <b>현재의 유지보수 행동</b>이다. 최근 commit, issue response '
    'time, release 주기, maintainer 수, CVE 대응 같은 신호는 과거 인기 신호와 시간축이 다르다. '
    '개발자는 이 두 신호를 같은 평면에서 비교하기 쉽다. Tidelift(2024)와 Linux Foundation '
    'Census II는 오픈소스 유지보수 부담이 소수에게 집중된다는 구조를 뒷받침하는 자료로 사용한다.',
    'LLM은 학습 데이터에 많이 등장한 라이브러리를 더 잘 설명한다. 과거에 인기가 많았던 '
    '라이브러리일수록 AI 답변에 더 자주 등장할 수 있다. 하지만 현재 maintainer health는 최신 '
    '정보 없이는 반영되기 어렵다. 그래서 과거 신호가 풍부한 라이브러리가 현재도 안전한 선택처럼 '
    '보일 수 있다.',
    ['최근 commit과 release 주기', 'issue response time', 'maintainer 수와 bus factor',
     'CVE 및 dependency risk', 'breaking change 빈도', '대체 라이브러리와 migration cost'])

story += seed_problem(
    '개발 Seed 2.  AI 생성 코드의 "작동함"이 production-readiness로 오해되는 문제',
    '개발자가 AI에게 인증 middleware나 파일 업로드 기능을 작성하게 한다. 로컬 테스트에서는 정상 '
    '작동한다. 하지만 실제 서비스에 붙인 뒤 edge case, 권한 검증 누락, rate limit 부재, logging '
    '미흡, 아키텍처 불일치가 드러난다. 처음에는 빨랐지만, 코드 리뷰와 수정 비용이 뒤늦게 커진다.',
    'AI 생성 코드의 첫 번째 품질 신호는 "<b>돌아가는가</b>"다. 그러나 실제 도입 판단에는 보안성, '
    '예외 처리, 테스트 가능성, 아키텍처 일관성, 운영 관측성, 장기 유지보수성이 함께 필요하다. '
    '기능 통과와 production-readiness 사이에는 구조적 간극이 있다.<br/><br/>'
    '이 간극은 Pearce et al.(IEEE S&amp;P 2022)의 Copilot 보안 연구와 GitClear(2024)의 '
    'code churn 분석을 보조 근거로 삼아 확인한다.',
    'AI는 사용자가 요구한 기능을 빠르게 구현하지만, 사용자가 명시하지 않은 운영 조건과 조직 규칙은 '
    '놓칠 수 있다. 코드가 바로 돌아가면 검증 필요성도 작아 보인다. 결국 빠른 생성 속도가 뒤에 '
    '숨어 있는 검증 비용을 가릴 수 있다.',
    ['테스트 통과 여부', 'edge case 처리', '보안 취약점 가능성',
     '기존 아키텍처와의 일관성', '코드 리뷰에서 발견된 수정 필요 항목', '장기 유지보수 비용'])

story += seed_problem(
    '개발 Seed 3.  벤치마크 성능이 실제 서비스 적합성을 대체하는 문제',
    '팀이 새로운 DB, inference framework, vector database, web framework를 고르기 위해 AI에게 '
    '비교를 요청한다. AI는 benchmark 수치와 성능 비교를 정리해준다. 팀은 성능이 가장 높은 도구를 '
    '선택하지만, 실제 운영에서는 observability 부족, 배포 복잡성, 팀 숙련도 부족, 장애 대응 어려움 '
    '때문에 오히려 생산성이 떨어진다.',
    '벤치마크는 통제된 조건에서의 성능을 보여준다. 하지만 실제 서비스 적합성은 latency뿐 아니라 '
    '비용, 운영 난이도, 디버깅 가능성, 팀 역량, 기존 시스템과의 통합 비용에 의해 결정된다. '
    '<b>Stanford CRFM HELM</b>(Liang et al., 2022)은 단일 모델이 모든 metric을 지배하지 않으며, '
    'accuracy와 robustness/fairness 순위가 자주 어긋남을 보인다. 이는 "하나의 수치가 전체 '
    '적합성을 대표하기 어렵다"는 점을 보여주는 참고 근거다.',
    'benchmark 수치는 AI가 가장 쉽게 비교표로 만들 수 있는 자료다. 반면 팀의 운영 역량, 기존 '
    '코드베이스, 장애 대응 경험 같은 맥락은 사용자가 제공하지 않으면 반영하기 어렵다. 그래서 '
    'AI는 비교 가능한 수치 중심으로 결론을 내리기 쉽다.',
    ['실제 서비스 조건과 benchmark 조건의 차이', 'latency, cost, observability, debugging 난이도',
     '팀 숙련도', '운영 사례', '장애 대응 가능성', 'vendor lock-in 또는 migration risk'])

# 3.3 연구
story.append(PageBreak())
story.append(Paragraph('3.3  연구 도메인', S['h2']))
story.append(callout_box('<b>대표 판단 상황</b>: 이 주제가 진짜 연구 gap인가, 아니면 이미 과밀하거나 피상적인 hot topic인가?'))

story.append(img('chart_03_neurips_submission_explosion.png', width_cm=15,
                  caption='NeurIPS 제출 논문 수는 최근 몇 년간 급증한 것으로 보고된다 (예: 2017년 3,297편 → 2024년 약 17,000편 이상).',
                  source='Source: NeurIPS Blog; Paper Copilot NeurIPS Statistics (2024)'))

story.append(img('chart_04_llm_citation_hallucination.png', width_cm=15,
                  caption='AI 논문 요약의 인용 환각률. GPT-3.5가 생성한 인용의 상당 비율이 완전 조작으로 보고됨.',
                  source='Sources: Walters &amp; Wilder (2023) Nature Sci Rep 13:14045; Chelli et al. (2024) JMIR'))

story.append(PageBreak())

story += seed_problem(
    '연구 Seed 1.  "논문이 많다"가 "좋은 연구 주제다"로 오해되는 문제',
    '연구자가 AI에게 특정 분야의 최신 동향과 research gap을 묻는다. AI는 최근 논문 수, 주요 키워드, '
    '많이 인용된 논문, SOTA 모델을 정리해준다. 연구자는 그 분야가 활발하다는 이유로 좋은 주제라고 '
    '판단한다. 하지만 실제로는 이미 연구가 과밀하고, 남은 gap은 데이터 접근이나 계산 자원 없이는 '
    '풀기 어렵다.',
    '논문 수는 연구 커뮤니티의 관심도를 보여주지만, 개인 연구자가 접근 가능한 좋은 gap을 '
    '보장하지 않는다. 연구 주제 선택에는 미해결성, 중요성, 접근 가능성, 평가 가능성이 모두 '
    '필요하다. 많이 연구되는 분야일수록 자료는 풍부하지만, 진입 장벽이 높고 남은 gap이 작거나 '
    '비싼 경우도 많다. Eom &amp; Fortunato(2012)의 인용 분포 연구는 학술 영향력이 극단적으로 '
    '불균등하게 분포한다는 점을 보여주는 참고 근거다.',
    'AI는 많이 출판되고 많이 언급되는 분야를 더 풍부하게 요약한다. 그 결과 연구가 많은 분야일수록 '
    '더 유망해 보이는 설명이 만들어질 수 있다. 하지만 그 풍부함은 기회가 아니라 과밀 신호일 '
    '수도 있다.',
    ['최신 논문들이 반복적으로 언급하는 limitation', '아직 해결되지 않은 failure case',
     '실제 응용에서 남아 있는 bottleneck', '기존 방법의 공통 가정',
     '해결되지 않은 데이터/평가 문제', '내가 가진 자원으로 접근 가능한지'])

story += seed_problem(
    '연구 Seed 2.  SOTA 개선이 실제 연구 기여로 오해되는 문제',
    '연구자가 AI에게 특정 task의 최신 방법을 조사하게 한다. AI는 leaderboard와 SOTA 논문을 '
    '정리한다. 연구자는 성능을 조금 더 올리는 방향으로 연구를 설계한다. 하지만 리뷰 과정에서 '
    '"실질적 기여가 작다", "benchmark overfitting이다", "재현성이 약하다"는 지적을 받는다.',
    'SOTA는 특정 benchmark에서의 상대적 성능을 나타낸다. 그러나 연구 기여는 왜 개선됐는지, 어떤 '
    '조건에서 실패하는지, 다른 데이터에서도 일반화되는지, 실제 문제 해결에 의미가 있는지에 달려 '
    '있다. Lipton &amp; Steinhardt(2018)는 ML 연구 문헌에서 설명과 추측의 혼동, gain의 진짜 출처 '
    '식별 실패, mathiness, 언어 오용 문제를 지적했다. NeurIPS의 Reproducibility Checklist 도입은 '
    '이런 문제가 실제 리뷰 과정에서 중요하게 다뤄지고 있음을 보여준다.',
    'AI는 leaderboard, 성능 수치, 논문 abstract를 빠르게 정리한다. 하지만 error analysis, ablation '
    '품질, 데이터셋 편향, 재현성 문제는 깊이 읽지 않으면 잘 드러나지 않는다. 그래서 성능 수치 '
    '중심의 연구 방향이 필요 이상으로 설득력 있게 보일 수 있다.',
    ['benchmark 외부 데이터에서의 성능', '재현 가능성 보고', 'ablation study 품질',
     'error analysis', '실제 사용 환경과의 차이', '기존 SOTA 대비 의미 있는 개선인지'])

story += seed_problem(
    '연구 Seed 3.  AI 논문 요약이 research gap 이해로 오해되는 문제',
    '학생이 AI에게 논문 20편을 요약하게 하고 공통 한계를 뽑아달라고 한다. AI는 각 논문의 '
    'limitation을 정리하고 몇 가지 gap을 제안한다. 학생은 이를 바탕으로 연구 질문을 정하지만, '
    '실제로는 논문 간 가정이 서로 다르고, 일부 gap은 이미 다른 분야에서 해결되었거나 실험 '
    '설계상 검증하기 어렵다.',
    '요약과 gap 발견은 본질적으로 다른 작업이다. 요약은 각 논문의 내용을 압축하는 작업이고, '
    'research gap 발견은 <b>논문 간 가정, 실패 조건, 평가 기준, 방법론의 충돌을 비교</b>하는 '
    '작업이다. gap은 텍스트에 명시된 limitation만이 아니라, 논문들이 공통적으로 피한 문제나 서로 '
    '다르게 가정한 부분, 평가 방식의 빈틈에서 나온다. 한 편씩의 요약을 모아도 이 비교는 자동으로 '
    '만들어지지 않는다.<br/><br/>'
    '<b>보조 리스크</b>: AI 생성 인용의 신뢰성 문제도 함께 검토한다. Walters &amp; Wilder(2023)는 '
    'GPT 생성 리뷰의 인용 중 상당 비율이 조작되거나 오류를 포함한다고 보고했다. 이 자료는 본 '
    'seed의 핵심 mechanism이 아니라, 깊은 비교를 하지 않고 요약만 믿을 때 생기는 추가 위험으로 '
    '다룬다.',
    'AI는 논문별 요약을 빠르게 생성해 사용자가 "문헌을 이해했다"고 느끼게 한다. 하지만 논문 간 '
    '충돌과 암묵적 가정은 명시적 문장보다 찾기 어렵다. 요약의 편리함이 깊은 비교 작업의 필요성을 '
    '가릴 수 있다.',
    ['논문별 core assumption 비교', '각 방법이 실패하는 조건', '서로 다른 평가 기준의 차이',
     '공통적으로 회피된 문제', '실제로 실험 가능한 gap인지 여부',
     '내가 가진 데이터와 방법론으로 접근 가능한지'])

# 3.4 커리어
story.append(PageBreak())
story.append(Paragraph('3.4  커리어 도메인', S['h2']))
story.append(callout_box('<b>대표 판단 상황</b>: 이 회사/직무에 지원하는 것이 내 커리어 성장에 맞는가?'))

story.append(Paragraph(
    '커리어 도메인의 핵심 구조는 구직자가 실제 업무 정보를 가장 필요로 하는 시점, 즉 '
    '<b>지원 결정 직전에는 그 정보가 가장 적고, 입사 후에야 확인할 수 있다</b>는 점이다. '
    'AI는 공개된 JD와 회사 평판을 잘 요약하지만, 실제 팀·매니저·업무 산출물 정보는 대체로 '
    '비공개다. 따라서 아래 3개 seed는 모두 "공개 신호 ≠ 입사 후 현실"이라는 같은 구조의 변주다.',
    S['body']))

story.append(img('chart_05_jd_reality_gap.png', width_cm=15,
                  caption='JD ↔ 실제 직무 비대칭에 대한 설문 기반 신호 (C급 근거).',
                  source='Sources: Greenhouse 2024; ResumeBuilder 2024-2025; CareerBuilder/Harris Poll 2017'))

story.append(PageBreak())

story += seed_problem(
    '커리어 Seed 1.  JD 키워드가 실제 업무 내용을 가리는 문제',
    '구직자가 AI에게 JD를 넣고 "이 직무가 나에게 맞는지 분석해줘"라고 요청한다. AI는 "AI-driven, '
    'ownership, cross-functional, fast-paced" 같은 키워드를 바탕으로 성장 가능성이 높고 다양한 '
    '경험을 할 수 있는 직무라고 요약한다. 하지만 실제 인터뷰나 입사 후에는 반복 운영 업무가 '
    '대부분이고, 의사결정 권한은 거의 없으며, JD의 키워드는 채용 홍보 문구에 가까웠다는 것을 '
    '알게 된다.',
    'JD는 회사가 후보자를 유인하기 위한 문서이기도 하다. 실제 업무 산출물, 팀 구조, 성과 평가 '
    '기준, 첫 3개월 task는 JD의 추상적 키워드에 잘 드러나지 않는다. 설문 기반 자료들은 이 간극이 '
    '실제로 존재할 수 있음을 보여주는 보조 신호로 활용한다. Greenhouse(2024), ResumeBuilder(2024), '
    'CareerBuilder(2017) 자료는 모두 C급 근거로 두고, 표본과 조사 방식의 한계를 함께 기록한다.',
    'AI는 JD에 적힌 표현을 그대로 정리하는 데는 강하지만, 그 표현이 실제 업무를 얼마나 정확히 '
    '반영하는지는 따로 확인하지 못한다. 그래서 JD의 마케팅 언어가 실제 업무 설명처럼 번역될 '
    '위험이 있다.',
    ['실제 산출물', '팀 구조', '첫 3개월 task', '성과 평가 기준', '협업 대상', '반복적으로 요구되는 skill'])

story += seed_problem(
    '커리어 Seed 2.  회사 브랜드가 개인 성장 가능성을 대체하는 문제',
    '구직자가 유명 빅테크나 빠르게 성장하는 스타트업의 인턴/신입 포지션에 지원한다. AI는 회사의 '
    '브랜드, 투자 규모, 성장률, 산업 내 위치를 정리하며 좋은 기회라고 평가한다. 그러나 해당 '
    '포지션은 개인에게 중요한 역량을 쌓기보다 반복적 운영 업무가 많고, 멘토링이나 ownership이 '
    '제한적일 수 있다.',
    '회사 브랜드는 조직 전체의 신호이고, 개인 성장 가능성은 특정 팀, 매니저, 역할, 프로젝트에 '
    '의존한다. 외부에서 쉽게 보이는 브랜드와 내부에서 실제로 얻게 될 학습 경험은 같은 차원의 '
    '정보가 아니다. Culture Amp와 Glassdoor 기반 연구는 회사 수준의 평판이 개인의 실제 경험을 '
    '충분히 설명하지 못할 수 있음을 보여주는 보조 근거로 사용한다.',
    '유명 회사일수록 공개 자료가 많다. AI는 그 자료를 풍부하게 정리할 수 있고, 그만큼 답변도 더 '
    '확신 있어 보인다. 하지만 특정 역할의 실제 성장 경험은 공개 자료에 적게 남는다. 그래서 브랜드 '
    '신호가 개인의 학습 경험을 가릴 수 있다.',
    ['역할의 ownership 수준', 'mentor 또는 senior와의 접점', '실제 프로젝트 난이도',
     '기술/도메인 학습 가능성', '조직 내 이동 가능성', '퇴사자/재직자 후기의 구체성'])

story += seed_problem(
    '커리어 Seed 3.  AI가 양측 선별 신호를 동시에 최적화하면서 발생하는 '
    '<font color="#c0392b">채용 신호 시장의 degradation</font>',
    '지원자가 AI에게 JD에 맞춰 자기소개서와 이력서를 다듬는다. AI는 JD 키워드를 반영해 문장을 '
    '매끄럽게 만들고 경험을 직무 요구사항에 맞게 재배열한다. 동시에 채용자 측은 ATS와 AI '
    '스크리너로 지원서를 필터링한다. 그 결과 서류상 fit은 더 좋아 보이지만, 인터뷰에서 경험의 '
    '깊이가 부족하거나 입사 후 역할 불일치가 드러날 수 있다.',
    '핵심은 개인 한 명의 fit 문제가 아니라 <b>채용 시장 전체의 신호 degradation</b>이다. 지원자와 '
    '채용자 모두가 같은 키워드 공간을 최적화하기 시작하면, 지원서 언어는 더 정교해지지만 실제 '
    '역량 신호의 신뢰도는 낮아질 수 있다. 이는 Goodhart\'s law의 adversarial variant로 볼 수 있다. '
    'HBS Hidden Workers(Fuller et al., 2021)와 ResumeBuilder 계열 자료는 이 구조를 검토하기 위한 '
    '보조 근거로 사용한다.<br/><br/>'
    '<font color="#7f8c8d">※ ResumeBuilder/Resume Now 등 산업 설문 자료는 표본·조사 방식에 따라 '
    'AI 지원서 탈락률이 다르게 보고되므로, 본 seed에서는 보조 근거(C급)로만 사용한다.</font>',
    'AI는 JD와 이력서의 언어적 alignment를 매우 잘 만든다. 하지만 언어적 alignment가 실제 역량 '
    'alignment를 보장하지 않는다. 지원자와 채용자 모두가 AI로 같은 키워드를 최적화하기 시작하면, '
    '이력서 문장이 좋아지는 것과 실제 역량이 좋아지는 것이 점점 분리될 수 있다.',
    ['JD 요구 역량과 실제 경험의 연결 증거', '프로젝트에서 맡은 구체적 역할', '부족한 skill gap',
     '입사 후 성장 가능성', '지원 동기의 일관성', '과장되거나 검증 불가능한 표현 여부'])

# ─────────────────────────────────────
# 섹션 4. Task structure
# ─────────────────────────────────────
story.append(PageBreak())
story += banner('04', 'Task structure · 워크플로 설계', 'WORKFLOW DESIGN')

story.append(Paragraph('4.1  전체 실험 구조', S['h2']))
story.append(Paragraph('각 도메인에서 하나의 대표 판단 상황을 선정한다.', S['body']))
for line in [
    '<b>창업</b>: 이 아이디어를 계속할지 판단',
    '<b>개발</b>: 이 기술/라이브러리/AI 코드를 도입할지 판단',
    '<b>연구</b>: 이 연구 주제를 선택할지 판단',
    '<b>커리어</b>: 이 직무에 지원할지 판단',
]:
    story.append(Paragraph(f'• {line}', S['bullet']))
story.append(Paragraph(
    '각 판단 상황을 (1) 일반 AI 리뷰, (2) Decision-First 리뷰, (3) Evidence Gap-First 리뷰 세 방식으로 '
    '조사한다. 그 결과를 Section 3의 seed problems와 비교한다. <b>최종 12개 문제는 seed problem, '
    '세 방식의 실험 결과, AI adversary 검토 결과를 통합하여 다시 선정</b>한다.', S['body']))

story.append(Paragraph('4.2  단계별 흐름', S['h2']))
steps = [
    ('도메인별 판단 상황 정의', '각 도메인에서 실제로 중요한 decision을 하나씩 정한다.'),
    ('Seed problem 설정', 'Section 3의 12개 seed problem을 초기 기준선으로 두고, 실험 결과에 따라 유지/재정의/탈락/추가 여부를 기록한다.'),
    ('일반 AI 리뷰 실행', 'AI에게 바로 "조사하고 결론을 내라"고 요청한다.'),
    ('Decision-First 리뷰 실행', 'AI에게 먼저 "이 판단을 내리기 전 필요한 조건은 무엇인가?"를 묻는다. 사람이 조건을 정리하고 우선순위를 둔다. AI가 각 조건에 맞는 자료를 찾는다.'),
    ('Evidence Gap-First 리뷰 실행', 'AI에게 현재 자료에서 부족한 근거를 먼저 찾게 한다. 각 근거를 충족/부분 충족/미충족/확인 불가로 분류한다.'),
    ('세 방식 결과 비교', '결론의 빠르기, 검증 질문의 수와 질, 위험한 proxy 발견 여부, 맥락 질문 발견 여부, 판단 보류/추가 조사 항목 발견 여부, seed problem과의 일치/불일치 여부를 비교한다.'),
    ('최종 문제 선정', 'seed 문제와 세 방식 결과를 비교·통합하여 최종 구조적 문제 12개를 선정한다. 이 중 창업·개발에서 각 2개, 연구·커리어에서 각 1개, 총 6개를 깊이 분석한다.'),
    ('최종 artifact 작성', 'Evidence Gap Ledger · Verification Question Map · Proxy-to-Reality Matrix · Context-to-Decision Template.'),
]
step_rows = []
num_style = ParagraphStyle('num', fontName='MalgunBold', fontSize=10,
                            leading=14, alignment=TA_CENTER, textColor=white)
title_style = ParagraphStyle('stitle', fontName='MalgunBold', fontSize=10,
                              leading=14, textColor=NAVY)
desc_style = ParagraphStyle('sdesc', fontName='Malgun', fontSize=9, leading=12.5,
                             textColor=HexColor('#444444'))
for i, (title, desc) in enumerate(steps, 1):
    step_rows.append([
        Paragraph(f'{i:02d}', num_style),
        [Paragraph(title, title_style), Paragraph(desc, desc_style)],
    ])
step_tbl = Table(step_rows, colWidths=[1.2*cm, CONTENT_W - 1.2*cm])
step_tbl.setStyle(TableStyle([
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ('BACKGROUND', (0, 0), (0, -1), NAVY),
    ('ALIGN', (0, 0), (0, -1), 'CENTER'),
    ('LEFTPADDING', (1, 0), (1, -1), 10),
    ('RIGHTPADDING', (1, 0), (1, -1), 10),
    ('TOPPADDING', (0, 0), (-1, -1), 8),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ('ROWBACKGROUNDS', (1, 0), (1, -1), [white, LIGHTGRAY]),
]))
story.append(step_tbl)

# ─────────────────────────────────────
# 섹션 5
# ─────────────────────────────────────
story.append(PageBreak())
story += banner('05', 'Human-AI Interface · 역할 분담', 'ROLE DIVISION')

cell_head = ParagraphStyle('chead', fontName='MalgunBold', fontSize=11, leading=14,
                             textColor=white, alignment=TA_CENTER)
cell_body = ParagraphStyle('cbody', fontName='Malgun', fontSize=9.5, leading=14)

role_data = [
    [Paragraph('사람의 역할', cell_head), Paragraph('AI의 역할', cell_head)],
    [
        Paragraph('판단 상황과 평가 기준을 정한다.<br/><br/>'
                  '• 어떤 decision을 볼지 선택<br/>'
                  '• seed problem 설정<br/>'
                  '• AI가 만든 판단 조건 중 중요한 것 선별<br/>'
                  '• 근거 공백의 심각도 판단<br/>'
                  '• 도메인별 문제를 구조적 문제로 재정의<br/>'
                  '• 최종 문제 진술 작성<br/>'
                  '• 판단 가능 / 판단 보류 / 추가 조사 필요 판정', cell_body),
        Paragraph('자료를 넓게 찾고, 빠르게 정리하고, 부족한 근거를 드러낸다.<br/><br/>'
                  '• 일반 리뷰 생성<br/>'
                  '• 판단 조건 후보 생성<br/>'
                  '• 필요한 근거 목록 생성<br/>'
                  '• 위험한 proxy 탐색<br/>'
                  '• 맥락 질문 생성<br/>'
                  '• 근거 공백 분류<br/>'
                  '• 관련 자료와 인용 후보 수집<br/>'
                  '• AI adversary로 문제 진술의 약점 공격', cell_body),
    ],
]
role_tbl = Table(role_data, colWidths=[CONTENT_W/2, CONTENT_W/2])
role_tbl.setStyle(TableStyle([
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ('BACKGROUND', (0, 0), (-1, 0), NAVY),
    ('BACKGROUND', (0, 1), (0, 1), PALE_BG),
    ('BACKGROUND', (1, 1), (1, 1), ROW_BG),
    ('LEFTPADDING', (0, 0), (-1, -1), 14),
    ('RIGHTPADDING', (0, 0), (-1, -1), 14),
    ('TOPPADDING', (0, 0), (-1, -1), 12),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
    ('LINEAFTER', (0, 1), (0, 1), 0.3, GRAY),
]))
story.append(role_tbl)

story.append(Spacer(1, 12))
story.append(Paragraph('협업 원칙', S['h3']))
story.append(callout_box(
    'AI에게 결론을 맡기지 않는다. <b>사람이 먼저 "무엇을 의심할지"를 정하고, AI는 그 의심을 넓게 '
    '확장한다.</b> 최종 판단은 사람이 하되, AI는 사람이 혼자서는 찾기 어려운 사례, 반례, 비교 자료를 '
    '빠르게 제공한다.'))

# ─────────────────────────────────────
# 섹션 6. Hypotheses
# ─────────────────────────────────────
story.append(PageBreak())
story += banner('06', '검증하고자 하는 가설 (Pre-registered)', 'PRE-REGISTERED HYPOTHESES')
story.append(callout_box(
    '이하 가설 α~ε는 <b>실험 실행 전에 사전 등록(pre-registered)</b>되며, 실험 노트에 변경 이력을 '
    '기록한다. 결과 해석은 사전 등록된 예상치를 기준으로 한다.'))

# 가설 α
story.append(Paragraph('가설 α.  Anchoring trap 가설', S['h2']))
story.append(Paragraph(
    '일반 AI 리뷰의 한계는 정보 부족만이 아니라 <b>"결론 anchoring"</b>일 수 있다. AI가 결론을 먼저 '
    '내리면 사용자는 그 결론에 고정되어, 이후 등장하는 반례나 부족한 근거를 덜 반영할 수 있다.',
    S['body']))
story.append(Paragraph(
    '<b>이론적 배경</b>: Tversky &amp; Kahneman (1974) anchoring bias; SynAnchors 벤치마크에서 '
    'LLM의 22~61%가 anchoring 영향 (arXiv:2505.15392).', S['bodysmall']))
story.append(Paragraph('예상:', S['h4']))
for item in [
    '일반 AI 리뷰는 가장 빠르게 결론을 낸다.',
    '그러나 이후 반례나 근거 공백이 제시되었을 때 결론 수정률은 낮을 것이다.',
    'Decision-First / Evidence Gap-First 방식은 초기 결론은 늦지만, 반례를 반영한 문제 재정의 비율이 높을 것이다.',
]:
    story.append(Paragraph(f'• {item}', S['bullet']))
story.append(Paragraph(
    '<b>사전 등록 임계값</b>: Human-AI 방식의 결론 수정률이 AI-only 대비 1.5배 이상.', S['bodysmall']))

# 가설 β
story.append(Paragraph('가설 β.  Surfacing-asymmetry 가설', S['h2']))
story.append(Paragraph(
    '세 방식은 단순한 우열 관계가 아니라 <b>서로 다른 종류의 문제를 드러낼 것</b>이다.', S['body']))
for item in [
    '일반 AI 리뷰는 이미 잘 알려진 <b>surface-level 문제</b>를 많이 찾는다.',
    'Decision-First 리뷰는 <b>의사결정 기준의 누락</b>을 더 잘 찾는다.',
    'Evidence Gap-First 리뷰는 사용자가 모르는 줄도 몰랐던 <b>근거 공백</b>을 더 잘 찾는다.',
    '세 방식이 찾아낸 문제의 교집합은 작고, <b>합집합이 가장 가치 있을 것</b>이다.',
]:
    story.append(Paragraph(f'• {item}', S['bullet']))
story.append(Paragraph(
    '<b>사전 등록 임계값</b>: 세 방식 결과의 평균 Jaccard similarity ≤ 0.4.', S['bodysmall']))

# 가설 γ
story.append(Paragraph('가설 γ.  Confidence calibration 가설', S['h2']))
story.append(Paragraph(
    '좋은 리뷰는 항상 빠르게 결론을 내리는 리뷰가 아닐 수 있다. Evidence Gap-First 리뷰는 더 많은 '
    '"판단 보류"와 "추가 조사 필요"를 생성할 것이며, 이 보류 항목 중 상당수는 <b>실제로 중요한 '
    '위험 신호일 가능성이 높다.</b>', S['body']))
story.append(Paragraph(
    '<b>이론적 배경</b>: 최근 LLM 연구 (arXiv:2507.06306 등)는 GPT-4o의 강한 epistemic marker '
    '("definitely", "certainly") 포함 응답 중 상당 비율이 사실상 incorrect임을 보였다. '
    '관련 연구들은 accuracy 기반 평가 metric이 "guessing over admitting uncertainty"를 보상하는 '
    '구조적 문제를 지적한다.', S['bodysmall']))
story.append(Paragraph(
    '<b>사전 등록 임계값</b>: Evidence Gap-First 보류 항목의 60% 이상이 사후 검수에서 고위험 항목으로 분류.',
    S['bodysmall']))
story.append(Paragraph(
    '<b>고위험 항목 정의</b>: 누락 시 되돌리기 어려운 비용이 발생할 수 있는 항목 (예: 법적 리스크, '
    '재무 손실, 보안 결함, 핵심 고객 가설 오류, 연구 방향 오류).', S['bodysmall']))

# 가설 δ
story.append(PageBreak())
story.append(Paragraph('가설 δ.  Reversibility 가설', S['h2']))
story.append(Paragraph(
    '세 방식 간 차이는 <b>도메인의 판단 비가역성이 클수록 커질 것</b>이다. 되돌리기 비용이 큰 '
    '판단일수록 Evidence Gap-First 방식의 가치가 커질 가능성이 높다.', S['body']))
story.append(img('chart_08_reversibility_hypothesis.png', width_cm=14,
                  caption='가설 δ 시각화: 사전 등록 예상치 (개발 5 > 창업 4 > 연구 3 > 커리어 2).'))
story.append(Paragraph(
    '<b>사전 등록 검증 방법</b>: 4개 도메인의 표본 수가 작기 때문에 통계적 유의성 검정 대신 '
    '<b>ordinal pattern check</b>로 검증한다. 사전 예상 순서(개발 &gt; 창업 &gt; 연구 &gt; 커리어)와 '
    '실제 Evidence Gap-First 개선폭 순서가 얼마나 일치하는지 비교한다. 4개 중 최소 3개의 '
    '상대 순위가 사전 예상과 일치하면 가설 지지로 본다.',
    S['bodysmall']))

# 가설 ε
story.append(Paragraph('가설 ε.  도메인 적합성 비대칭 가설 (Contrarian)', S['h2']))
story.append(callout_box(
    '<b>본 가설은 contrarian 가설이다.</b> Evidence Gap-First 방식이 모든 도메인에서 항상 우위는 '
    '아닐 수 있음을 사전에 예상하고 검증한다.'))
story.append(Paragraph(
    '특히 창업처럼 빠른 가설 생성과 기각이 중요한 도메인에서는, 근거 충분성을 꼼꼼히 따지는 방식보다 '
    '일반 AI 리뷰나 Decision-First 리뷰가 더 효율적일 가능성도 있다.', S['body']))
for item in [
    '<b>개발</b>처럼 비가역적 비용이 큰 도메인 → Evidence Gap-First가 가장 유리할 수 있다.',
    '<b>창업</b>처럼 빠른 실험과 pivot이 중요한 도메인 → 일반 AI 리뷰나 Decision-First가 더 많은 가설 후보를 빠르게 생성할 수 있다.',
    '<b>연구·커리어</b>는 판단의 성격에 따라 방식 간 우위가 달라질 수 있다.',
]:
    story.append(Paragraph(f'• {item}', S['bullet']))
story.append(Paragraph(
    '<b>사전 등록 임계값</b>: 적어도 1개 도메인에서 Evidence Gap-First가 다른 방식 대비 효율(품질 '
    '점수 4+ 문제 수 / 30분)에서 우위가 아님.', S['bodysmall']))

# ─────────────────────────────────────
# 섹션 7
# ─────────────────────────────────────
story.append(PageBreak())
story += banner('07', '가설 검증 방법', 'VERIFICATION PROTOCOL')

story.append(Paragraph('7.1  비교 조건', S['h2']))
story.append(Paragraph(
    '같은 도메인, 같은 판단 상황에 대해 세 방식으로 조사한다. 방식 A: 일반 AI 리뷰 · 방식 B: '
    'Decision-First 리뷰 · 방식 C: Evidence Gap-First 리뷰.', S['body']))

story.append(Paragraph('7.2  시간 예산', S['h2']))
budget_rows = [
    ['실험 실행 (4 도메인 × 3 방식 × 30분)', '6시간'],
    ['결과 분석 및 synthesis', '약 10시간'],
    ['최종 결과물 작성', '약 5시간'],
    ['총 예상', '약 20시간'],
]
story.append(example_table(['항목', '소요 시간'], budget_rows,
                            col_widths=[CONTENT_W*0.7, CONTENT_W*0.3]))

story.append(Paragraph('7.3  평가 지표', S['h2']))

story.append(Paragraph(
    '실험노트의 명료성을 위해 정량 지표를 <b>Primary (핵심 판정용 5개)</b>와 '
    '<b>Secondary (보조 관찰용)</b>로 분리한다. Primary 5개로 가설을 1차 판정하고, '
    'Secondary는 해석을 보강하는 용도로 사용한다.', S['bodysmall']))

story.append(Paragraph('정량 지표. Primary (핵심 판정용 5개)', S['h4']))
primary = [
    '<b>방식별 unique problem 수</b>: surfacing-asymmetry 검증의 직접 신호 (가설 β)',
    '<b>방식 간 Jaccard similarity</b>: 세 방식이 surface하는 문제군의 중첩도 (가설 β)',
    '<b>판단 보류율</b>: 방식별 결론 vs 보류 비율 (가설 α, γ)',
    '<b>고위험 근거 공백 수</b>: Evidence Gap-First가 잡은 핵심 누락 (가설 γ)',
    '<b>최종 채택 문제의 평균 품질 점수</b>: 정성 루브릭 6항목 평균 (전체 가설)',
]
for q in primary:
    story.append(Paragraph(f'• {q}', S['bullet']))

story.append(Paragraph('정량 지표. Secondary (보조 관찰용)', S['h4']))
secondary = [
    '생성된 문제 수 · 최종 채택 문제 수',
    '최초 결론 제시 시간 · 반례 제시 후 결론 수정률 (가설 α 보강)',
    '판단 조건 수 · 검증 질문 수 · 고위험 검증 질문 수',
    '위험 proxy 수 · 맥락 질문 수',
    '추가 조사 필요 항목 수',
    '도메인별 방식 효율 (품질 점수 4+ 문제 수 / 30분)',
]
for q in secondary:
    story.append(Paragraph(f'• {q}', S['bullet']))

story.append(Paragraph('정성 지표 (각 최종 문제를 1~5점으로 평가)', S['h4']))
qual = [
    '구조적 문제인가?',
    '해결 시 파급력이 큰가?',
    '왜 어려운지 설명되는가?',
    '기존 방식의 한계가 드러나는가?',
    'AI 활용 잠재성이 구체적인가?',
    '문제 진술이 특정 failure scenario와 연결되는가?',
]
for i, q in enumerate(qual, 1):
    story.append(Paragraph(f'<b>({i})</b> {q}', S['bullet']))

story.append(Paragraph('7.4  품질 검증', S['h2']))
qc = [
    '모든 최종 후보 문제에 대해 AI adversary 검토를 수행한다 <b>(필수)</b>.',
    'GPT-5 + Claude를 cross-rater로 사용하여 문제 진술의 약점, 누락, 과잉 일반화를 검토한다.',
    'AI-only 결과와 Evidence Gap-First 결과를 익명화해 제3자 1인에게 비교 평가를 요청한다.',
    '최종 문제 일부는 원문 근거와 페이지 번호를 확인한다.',
]
for q in qc:
    story.append(Paragraph(f'• {q}', S['bullet']))

# ─────────────────────────────────────
# 섹션 8
# ─────────────────────────────────────
story.append(PageBreak())
story += banner('08', '자료 조사 범위 · 표적 · 검색 전략', 'SEARCH STRATEGY')

story.append(Paragraph('8.1  도메인별 검색 키워드', S['h2']))
kw = [
    ('창업', ['customer discovery failure', 'product-market fit false positive', 'vanity metrics startup',
              'startup idea validation', 'AI market research limitation', 'willingness to pay validation']),
    ('개발', ['open source maintenance risk', 'GitHub stars reliability', 'AI generated code security risk',
              'code generation production readiness', 'software benchmark limitations',
              'technical debt AI coding', 'software supply chain security']),
    ('연구', ['research gap discovery', 'citation bias', 'benchmark chasing', 'reproducibility crisis',
              'AI literature review limitations', 'dataset leakage benchmark overfitting', 'research quality metrics']),
    ('커리어', ['job description ambiguity', 'employer branding career decision', 'AI resume tailoring risk',
                'person-job fit', 'skills-based hiring evidence', 'workplace signaling', 'realistic job preview']),
]
for dom, ks in kw:
    story.append(Paragraph(dom, S['h3']))
    story.append(Paragraph(' · '.join([f'<font color="#1f3a5f">{k}</font>' for k in ks]), S['bodysmall']))

story.append(Paragraph('8.2  앵커 개념 (전 도메인 공통)', S['h2']))
anchors = [
    "Goodhart's Law (Manheim &amp; Garrabrant 2018): Regressional / Extremal / Causal / Adversarial variants",
    "Anchoring bias (Tversky &amp; Kahneman 1974; LLM에서 SynAnchors 2024)",
    "Automation bias (Lyell &amp; Coiera 2017: 잘못된 CDSS가 의료 오진 가능성을 26% 증가)",
    "Confidence calibration in LLMs (arXiv:2507.06306 등. 정식 출판 여부는 본문 인용 전 재확인)",
    "Vanity metrics (Ries 2011)",
    "Human-in-the-loop",
    "Tacit knowledge (Polanyi)",
    "Evidence-based decision-making / Due diligence",
    "Research reproducibility (Pineau et al. 2021)",
    "Technical debt",
    "Reversibility of decisions",
]
for a in anchors:
    story.append(Paragraph(f'• {a}', S['bullet']))

story.append(PageBreak())
story.append(Paragraph('8.3  1차 자료 코퍼스. 신뢰도 등급별 분류', S['h2']))

story.append(callout_box(
    '출처의 무게를 구분하기 위해 코퍼스를 A/B/C/D로 나눈다. 강한 표현("정량적으로 입증했다" 등)은 '
    'A급에만 사용한다. B급은 관련 구조를 보여주는 지원 근거로, C급은 설문 기반 보조 사례로만 사용한다.'))

# A급. 학술 기반 핵심 근거
story.append(Paragraph('A급. 학술 기반 핵심 근거', S['h3']))

story.append(Paragraph('A1. Peer-reviewed 또는 학술지/학회 출판 자료', S['h4']))
a1_grade = [
    'Tversky, A. &amp; Kahneman, D. (1974) "Judgment under Uncertainty" Science 185(4157):1124-1131',
    'Pearce et al. (2022) "Asleep at the Keyboard?" IEEE S&amp;P / arXiv:2108.09293',
    'Pineau et al. (2021) "Improving Reproducibility in ML Research" JMLR 22(164)',
    'Walters &amp; Wilder (2023) "Fabrication and errors in citations generated by ChatGPT" Nature Sci Rep 13:14045',
    'Chelli et al. (2024) "Hallucination Rates and Reference Accuracy of ChatGPT and Bard" JMIR',
    'Lyell &amp; Coiera (2017) "Automation bias and verification complexity" JAMIA 24(2):423-431',
]
for i, a in enumerate(a1_grade, 1):
    story.append(Paragraph(f'<b>A1.{i:02d}</b>  {a}', S['bullet']))

story.append(Paragraph('A2. Preprint / working paper / 학술기관 기반 연구', S['h4']))
a2_grade = [
    'Manheim, D. &amp; Garrabrant, S. (2018) "Categorizing Variants of Goodhart\'s Law" arXiv:1803.04585',
    'Liang et al. (2022) "HELM" Stanford CRFM / arXiv:2211.09110',
    'Lipton &amp; Steinhardt (2018) "Troubling Trends in ML Scholarship" ICML / arXiv:1807.03341',
    'Eom &amp; Fortunato (2012) "Runaway Events Dominate the Heavy Tail of Citation Distributions" arXiv:1206.1999',
    'Fuller, J. et al. (2021) "Hidden Workers: Untapped Talent" HBS working paper',
]
for i, a in enumerate(a2_grade, 1):
    story.append(Paragraph(f'<b>A2.{i:02d}</b>  {a}', S['bullet']))

# B급
story.append(Paragraph('B급. 리서치 기관·산업 보고서 (지원 근거, 원문 검증 필요)', S['h3']))
b_grade = [
    'CB Insights (2024 refresh) "Top 9 reasons for startup failure": 385개 폐업 사례 post-mortem 분석',
    'MIT Media Lab NANDA (2025) "The GenAI Divide". 보고서 원문 PDF 검증 필요',
    'Tidelift (2024) "State of the Open Source Maintainer Report" (n=437)',
    'Linux Foundation + Harvard LISH (2022) "Census II"',
    'GitClear (2024, 2025) "Coding on Copilot" 시리즈',
]
for i, a in enumerate(b_grade, 1):
    story.append(Paragraph(f'<b>B{i:02d}.</b> {a}', S['bullet']))

# C급
story.append(Paragraph('C급 (설문 기반) / 벤더 리포트 (보조 사례로만 사용)', S['h3']))
c_grade = [
    'Greenhouse (2024) "State of Job Hunting Report" (설문 기반)',
    'ResumeBuilder (2024-2025) AI in Hiring 시리즈. 표본·조사 방식에 따라 수치 편차 큼',
    'CareerBuilder/Harris Poll (2017) "Bad Hire Survey"',
    'Culture Amp (2024) "People quit bosses not companies" (메타 분석)',
]
for i, a in enumerate(c_grade, 1):
    story.append(Paragraph(f'<b>C{i:02d}.</b> {a}', S['bullet']))

# 단행본
story.append(Paragraph('D. 단행본 (개념 앵커)', S['h3']))
books = [
    'Fitzpatrick, R. (2013) The Mom Test',
    'Ries, E. (2011) The Lean Startup',
    'Kahneman, D. (2021) Noise',
]
for i, a in enumerate(books, 1):
    story.append(Paragraph(f'<b>D{i:02d}.</b> {a}', S['bullet']))

story.append(Spacer(1, 6))
story.append(Paragraph(
    '<b>인용 정책</b>: 본문에서 "정량적으로 입증했다" 식의 강한 표현은 A급에만 사용한다. '
    'B급은 "관련 구조를 보여준다", "인접 영역에서 보고된다" 등으로 한정한다. '
    'C급은 "설문 신호로 확인된다" 등 표본 한계를 명시한다.', S['bodysmall']))

# ─────────────────────────────────────
# 섹션 9
# ─────────────────────────────────────
story.append(PageBreak())
story += banner('09', '예상 최종 결과물', 'EXPECTED DELIVERABLES')

story.append(Paragraph('9.1  최종 결과물 구성', S['h2']))
deliv = [
    '세 리뷰 방식 비교 실험노트',
    'seed problems의 유지 / 재정의 / 탈락 / 추가 여부 기록',
    '창업·개발·연구·커리어 도메인별 최종 구조적 문제 12개',
    '깊이 분석 문제 6개',
    '각 문제별: 실패 장면 · 반복되는 구조 · AI가 문제를 키울 수 있는 이유 · 문제 진술 · 왜 중요한가 · 왜 어려운가 · 기존 방식의 한계 · AI 활용 잠재성 · 필요한 근거 / 부족한 근거 / 판단 가능 여부',
    '참고자료 목록 (A/B/C/D 등급별)',
    '원문 인용문 및 페이지 번호',
]
for i, d in enumerate(deliv, 1):
    story.append(Paragraph(f'<b>({i})</b> {d}', S['bullet']))

story.append(Paragraph('9.2  핵심 artifact와 역할', S['h2']))

artifacts = [
    ('Evidence Gap Ledger', 'Evidence Gap-First 방식의 주 산출물',
     ['도메인', '판단 상황', '필요한 근거', '현재 근거 상태', '부족한 근거', '최종 판정']),
    ('Verification Question Map', 'Decision-First 방식의 주 산출물',
     ['도메인', 'AI 결과물', '반드시 검증할 질문', '고위험 여부', '실패 시 위험']),
    ('Proxy-to-Reality Matrix', '세 방식의 비교 결과를 종합',
     ['도메인', '보기 쉬운 지표', '실제 가치', '지표의 한계', '대체 판단 기준']),
    ('Context-to-Decision Template', '도메인별 ground truth용',
     ['도메인', '의사결정', '필요한 맥락 질문', '일반 정보 재해석 기준', '최종 분류']),
]
for name, role, headers in artifacts:
    story.append(Paragraph(f'<b>{name}</b>  <font color="#7f8c8d" size="9">← {role}</font>', S['h4']))
    n = len(headers)
    col_widths = [CONTENT_W / n] * n
    head_style = ParagraphStyle('ahead', fontName='MalgunBold', fontSize=8.5,
                                  leading=11, alignment=TA_CENTER, textColor=white)
    head_row = [Paragraph(h, head_style) for h in headers]
    blank_style = ParagraphStyle('ablank', fontName='Malgun', fontSize=8.5,
                                   leading=11, textColor=GRAY, alignment=TA_CENTER)
    blank_row = [Paragraph('<i>(실험 결과로 채워짐)</i>', blank_style)] * n
    t = Table([head_row, blank_row], colWidths=col_widths)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('GRID', (0, 0), (-1, -1), 0.3, GRAY),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(t)
    story.append(Spacer(1, 10))

# ─────────────────────────────────────
# 섹션 10
# ─────────────────────────────────────
story.append(PageBreak())
story += banner('10', '기대 효과', 'EXPECTED OUTCOMES')

story.append(callout_box(
    '본 실험은 AI를 단순히 자료를 많이 모으는 도구로 쓰는 것이 아니라, '
    '<b>판단에 필요한 근거가 충분한지 확인하는 도구</b>로 쓸 수 있는지 검증한다.'))

ms_label = ParagraphStyle('ms_label', fontName='MalgunBold', fontSize=10, leading=14, textColor=NAVY)
ms_desc = ParagraphStyle('ms_desc', fontName='Malgun', fontSize=10, leading=14)
method_summary = [
    [Paragraph('방식 A. 일반 AI 리뷰', ms_label), Paragraph('빠른 요약과 빠른 결론을 제공', ms_desc)],
    [Paragraph('방식 B. Decision-First 리뷰', ms_label), Paragraph('판단 조건을 먼저 드러냄', ms_desc)],
    [Paragraph('방식 C. Evidence Gap-First 리뷰', ms_label), Paragraph('결론을 내리기 전에 부족한 근거를 먼저 보여줌', ms_desc)],
]
ms_tbl = Table(method_summary, colWidths=[CONTENT_W*0.4, CONTENT_W*0.6])
ms_tbl.setStyle(TableStyle([
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ('LEFTPADDING', (0, 0), (-1, -1), 14),
    ('RIGHTPADDING', (0, 0), (-1, -1), 12),
    ('TOPPADDING', (0, 0), (-1, -1), 12),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
    ('BACKGROUND', (0, 0), (-1, -1), PALE_BG),
    ('LINEBEFORE', (0, 0), (0, -1), 2.5, NAVY),
    ('LINEBELOW', (0, 0), (-1, -2), 0.3, white),
]))
story.append(ms_tbl)

story.append(Spacer(1, 10))
story.append(Paragraph('이 세 방식을 비교하면 다음을 확인할 수 있다:', S['body']))
outcomes = [
    '어떤 방식이 더 많은 문제를 찾는가',
    '어떤 방식이 더 깊은 근거 공백을 찾는가',
    '어떤 방식이 결론을 보류해야 하는 상황을 더 잘 드러내는가',
    '어떤 도메인에서 어떤 방식이 더 적합한가',
    'AI와 사람이 어떤 순서로 협업해야 더 빠르고 깊은 리뷰가 가능한가',
]
for i, o in enumerate(outcomes, 1):
    story.append(Paragraph(f'<b>({i})</b> {o}', S['bullet']))

story.append(Spacer(1, 12))
story.append(callout_box(
    '최종적으로 본 실험은 창업·개발·연구·커리어에 국한되지 않고, <b>의료·법률·금융·교육처럼 '
    '판단 비용이 큰 다른 도메인에도 확장 가능한 AI-Augmented Review 방식</b>을 제안하는 것을 '
    '목표로 한다.'))

# ─────────────────────────────────────
# 부록 A
# ─────────────────────────────────────
story.append(PageBreak())
story += banner('A', '사용된 차트 및 에셋 목록', 'ASSETS REFERENCE')
story.append(Paragraph('모든 에셋은 <b>assets/</b> 폴더에 저장됨.', S['body']))

story.append(Paragraph('A.1  다운로드된 외부 자료', S['h3']))
story.append(Paragraph('<b>cb_insights_startup_failure.png</b>', S['h4']))
story.append(Paragraph(
    'CB Insights 공식 인포그래픽<br/>'
    '호스트: <font color="#1f3a5f">research-assets.cbinsights.com</font><br/>'
    '출처: <font color="#1f3a5f">https://www.cbinsights.com/research/report/startup-failure-reasons-top/</font>',
    S['bodysmall']))

story.append(Paragraph('A.2  생성된 차트 (인용 데이터 기반)', S['h3']))
generated = [
    ('chart_01_mit_genai_pilot_failure.png', 'MIT NANDA "GenAI Divide" (2025) 통계 시각화'),
    ('chart_02_nyu_copilot_security.png', 'NYU "Asleep at the Keyboard?" (2022) ~40% 보안 결함 통계'),
    ('chart_03_neurips_submission_explosion.png', 'NeurIPS Blog + Paper Copilot 통계 (2017-2024)'),
    ('chart_04_llm_citation_hallucination.png', 'Walters &amp; Wilder (Nature 2023) + Chelli (JMIR 2024) 환각률 비교'),
    ('chart_05_jd_reality_gap.png', 'Greenhouse 2024 + ResumeBuilder 2024-2025 + CareerBuilder 2017 종합'),
    ('chart_06_oss_maintainer_burnout.png', 'Tidelift "State of the OSS Maintainer" (2024) 60%/60% 통계'),
    ('chart_07_experiment_design.png', '실험 설계 다이어그램 (3 방식 × 4 도메인)'),
    ('chart_08_reversibility_hypothesis.png', '가설 δ 시각화 (사전 등록 예상치)'),
]
fname_style = ParagraphStyle('fname', fontName='Malgun', fontSize=9, leading=12, textColor=NAVY)
desc_style2 = ParagraphStyle('desc2', fontName='Malgun', fontSize=9, leading=12)
asset_rows = []
for fname, desc in generated:
    asset_rows.append([Paragraph(fname, fname_style), Paragraph(desc, desc_style2)])
asset_tbl = Table(asset_rows, colWidths=[CONTENT_W*0.45, CONTENT_W*0.55])
asset_tbl.setStyle(TableStyle([
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ('LEFTPADDING', (0, 0), (-1, -1), 6),
    ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ('TOPPADDING', (0, 0), (-1, -1), 6),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ('GRID', (0, 0), (-1, -1), 0.3, GRAY),
    ('ROWBACKGROUNDS', (0, 0), (-1, -1), [white, LIGHTGRAY]),
]))
story.append(asset_tbl)

story.append(Paragraph('A.3  차트 생성 스크립트', S['h3']))
story.append(Paragraph('<b>generate_charts.py</b>. matplotlib 기반, 모든 차트 재생성 가능.', S['bodysmall']))

story.append(Spacer(1, 20))
story.append(HRFlowable(width='100%', thickness=0.5, color=NAVY))
story.append(Spacer(1, 8))
story.append(Paragraph(
    '<font color="#7f8c8d">참가자: <b>김지혁</b>  ·  <font color="#1f3a5f">kjh0209@kaist.ac.kr</font>  ·  '
    '제출일: 2026년 6월 26일 (금)</font>', S['end']))

# ─────────────────────────────────────
doc.build(story)
print(f'PDF 생성 완료: {OUT_PDF}')
size_kb = os.path.getsize(OUT_PDF) / 1024
print(f'파일 크기: {size_kb:.1f} KB')
