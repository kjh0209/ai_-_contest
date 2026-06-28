# -*- coding: utf-8 -*-
"""
사전 설계안 차트 v2. 깔끔한 디자인.
- KAIST DS Lab 톤(navy + warm orange + beige + soft gray)
- 둥근 모서리, 큰 여백, 일관된 typography
- 모든 차트 캡션에 출처 명시
"""
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np
import os

# 한글 폰트
mpl.rcParams['font.family'] = ['Malgun Gothic', 'Arial']
mpl.rcParams['axes.unicode_minus'] = False
mpl.rcParams['savefig.dpi'] = 160
mpl.rcParams['figure.dpi'] = 100
mpl.rcParams['savefig.facecolor'] = 'white'
mpl.rcParams['axes.facecolor'] = 'white'

OUT = os.path.dirname(os.path.abspath(__file__))

# Palette
NAVY = '#1f3a5f'
NAVY_LIGHT = '#3b5a85'
ORANGE = '#c0392b'
ORANGE_LIGHT = '#e67e6f'
BEIGE = '#f5e6d3'
BEIGE_DARK = '#e8d3b6'
GRAY = '#7f8c8d'
GRAY_LIGHT = '#bdc3c7'
TEXT = '#2c3e50'
INK = '#222222'

def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, bbox_inches='tight', facecolor='white', pad_inches=0.3)
    plt.close(fig)
    print(f'saved: {name}')


def style_axis(ax, hide_left=False, hide_bottom=False):
    """공통 axis 스타일."""
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    if hide_left:
        ax.spines['left'].set_visible(False)
    if hide_bottom:
        ax.spines['bottom'].set_visible(False)
    ax.spines['left'].set_color(GRAY_LIGHT)
    ax.spines['bottom'].set_color(GRAY_LIGHT)
    ax.tick_params(colors=GRAY, labelsize=9)


def footer(fig, text):
    fig.text(0.02, -0.01, text, fontsize=7.5, color=GRAY, style='italic',
             ha='left', va='top')


# ============================================================
# Chart 1. MIT NANDA. Enterprise GenAI Pilot Abandonment
# ============================================================
fig, ax = plt.subplots(figsize=(7.5, 4))
years = ['2024', '2025']
abandonment = [17, 42]
bars = ax.bar(years, abandonment, color=[GRAY_LIGHT, ORANGE], width=0.45,
               edgecolor='white', linewidth=2)
ax.set_ylim(0, 100)
ax.set_ylabel('AI 파일럿 폐기율 (%)', fontsize=11, color=TEXT)
ax.set_title('기업 생성형 AI 파일럿 폐기율: 2024 → 2025',
             fontsize=13, color=NAVY, fontweight='bold', pad=15, loc='left')
for b, v in zip(bars, abandonment):
    ax.text(b.get_x() + b.get_width()/2, v + 2.5, f'{v}%',
            ha='center', fontsize=15, fontweight='bold', color=TEXT)
# 강조 박스
ax.text(0.5, 80, '전체 파일럿의 95%가\n측정 가능한\n비즈니스 임팩트 실패',
        ha='center', fontsize=10, color=NAVY,
        bbox=dict(boxstyle='round,pad=0.6', facecolor=BEIGE,
                   edgecolor=NAVY, linewidth=0.5))
style_axis(ax)
ax.grid(axis='y', alpha=0.15, linestyle='--')
ax.set_axisbelow(True)
footer(fig, 'Source: MIT Media Lab NANDA (2025) "The GenAI Divide: State of AI in Business 2025"')
save(fig, 'chart_01_mit_genai_pilot_failure.png')


# ============================================================
# Chart 2. NYU. Copilot Code Vulnerability Rate
# ============================================================
fig, ax = plt.subplots(figsize=(7, 4.2))
labels = ['보안 결함 없음', '보안 결함 포함']
sizes = [60, 40]
colors_pie = [GRAY_LIGHT, ORANGE]
explode = (0, 0.04)
wedges, texts, autotexts = ax.pie(
    sizes, labels=labels, colors=colors_pie, autopct='%1.0f%%',
    startangle=90, explode=explode,
    textprops={'fontsize': 11, 'color': TEXT},
    wedgeprops={'edgecolor': 'white', 'linewidth': 3},
    pctdistance=0.72,
)
for at in autotexts:
    at.set_color('white')
    at.set_fontweight('bold')
    at.set_fontsize(14)
ax.set_title('GitHub Copilot 생성 코드의 보안 결함 비율',
             fontsize=13, color=NAVY, fontweight='bold', pad=15, loc='left')
ax.text(0, -1.35, 'MITRE Top-25 CWE 시나리오, n = 1,689건',
        ha='center', fontsize=9.5, color=GRAY, style='italic')
footer(fig, 'Source: Pearce et al. (NYU, 2022) "Asleep at the Keyboard?" IEEE S&P / arXiv:2108.09293')
save(fig, 'chart_02_nyu_copilot_security.png')


# ============================================================
# Chart 3. NeurIPS Submission Trend (2017-2024)
# ============================================================
fig, ax = plt.subplots(figsize=(8.5, 4.5))
years_n = [2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024]
submissions = [3297, 4856, 6743, 9454, 9122, 10411, 13330, 17491]
ax.fill_between(years_n, submissions, color=NAVY, alpha=0.15)
ax.plot(years_n, submissions, color=NAVY, linewidth=2.5, zorder=3)
ax.scatter(years_n, submissions, color='white', edgecolor=NAVY, s=55,
           linewidth=2, zorder=4)
ax.scatter([years_n[-1]], [submissions[-1]], color=ORANGE, s=110,
           edgecolor='white', linewidth=2.5, zorder=5)
ax.set_xlabel('연도', fontsize=10.5, color=TEXT)
ax.set_ylabel('NeurIPS 제출 논문 수', fontsize=10.5, color=TEXT)
ax.set_ylim(0, 22000)
ax.set_title('NeurIPS 논문 제출 추이 (2017~2024)',
             fontsize=13, color=NAVY, fontweight='bold', pad=22, loc='left')
ax.text(2017, 20500,
        '"활발한 분야 = 좋은 주제"의 함정: 최근 몇 년간 급증',
        fontsize=9.5, color=GRAY, style='italic')
ax.annotate(f'{submissions[-1]:,}편 (2024)',
            xy=(2024, submissions[-1]),
            xytext=(2022.3, 19500),
            fontsize=11, color=ORANGE, fontweight='bold',
            ha='center',
            arrowprops=dict(arrowstyle='->', color=ORANGE, lw=1.5))
ax.text(2017.15, submissions[0] + 800, f'{submissions[0]:,}편 (2017)',
        fontsize=9, color=GRAY)
style_axis(ax)
ax.grid(axis='y', alpha=0.15, linestyle='--')
ax.set_axisbelow(True)
footer(fig, 'Sources: NeurIPS Blog; Paper Copilot NeurIPS Statistics (2024)')
save(fig, 'chart_03_neurips_submission_explosion.png')


# ============================================================
# Chart 4. LLM Citation Hallucination Rates
# ============================================================
fig, ax = plt.subplots(figsize=(8.5, 4.5))
models = ['GPT-3.5\nWalters 2023', 'GPT-4\nWalters 2023',
          'GPT-3.5\nChelli 2024', 'GPT-4\nChelli 2024', 'Bard\nChelli 2024']
fabricated = [55, 18, 39.6, 28.6, 91.4]
colors_bar = []
for v in fabricated:
    if v >= 50: colors_bar.append(ORANGE)
    elif v >= 25: colors_bar.append(ORANGE_LIGHT)
    else: colors_bar.append(GRAY_LIGHT)
bars = ax.bar(models, fabricated, color=colors_bar, width=0.55,
               edgecolor='white', linewidth=2)
ax.set_ylim(0, 105)
ax.set_ylabel('완전 조작된 인용 비율 (%)', fontsize=10.5, color=TEXT)
ax.set_title('AI 논문 요약의 인용 환각 (Hallucination) 비율',
             fontsize=13, color=NAVY, fontweight='bold', pad=15, loc='left')
for b, v in zip(bars, fabricated):
    ax.text(b.get_x() + b.get_width()/2, v + 2, f'{v}%',
            ha='center', fontsize=11, fontweight='bold', color=TEXT)
ax.axhline(50, color=GRAY, linestyle=':', alpha=0.5, linewidth=1)
ax.text(4.5, 51, '50%', fontsize=8, color=GRAY, ha='right')
style_axis(ax)
ax.grid(axis='y', alpha=0.15, linestyle='--')
ax.set_axisbelow(True)
ax.tick_params(axis='x', labelsize=8.5)
footer(fig, 'Sources: Walters & Wilder (2023, Nature Sci Rep) n=636 citations; Chelli et al. (2024, JMIR)')
save(fig, 'chart_04_llm_citation_hallucination.png')


# ============================================================
# Chart 5. Ghost Jobs & JD Mismatch
# ============================================================
fig, ax = plt.subplots(figsize=(8.5, 4.5))
categories = [
    'Ghost Job 지원 경험 (구직자)',
    '회사가 가짜 공고 게시 (HR)',
    '입사 후 JD 불일치 인지 (재직자)',
    'AI 작성 의심 지원자 탈락 (HR)',
]
percents = [60, 40, 37, 53]
sources = ['Greenhouse 2024', 'ResumeBuilder 2024', 'CareerBuilder 2017', 'ResumeBuilder 2025']
colors_bar = [ORANGE, ORANGE_LIGHT, NAVY_LIGHT, NAVY]
y_pos = np.arange(len(categories))
bars = ax.barh(y_pos, percents, color=colors_bar, height=0.55,
                edgecolor='white', linewidth=2)
ax.set_yticks(y_pos)
ax.set_yticklabels(categories, fontsize=10, color=TEXT)
ax.invert_yaxis()
ax.set_xlim(0, 80)
ax.set_xlabel('응답 비율 (%)', fontsize=10.5, color=TEXT)
ax.set_title('JD ↔ 실제 직무 비대칭의 정량적 신호',
             fontsize=13, color=NAVY, fontweight='bold', pad=15, loc='left')
for b, v, s in zip(bars, percents, sources):
    ax.text(v + 1.5, b.get_y() + b.get_height()/2, f'{v}%',
            va='center', fontsize=11, fontweight='bold', color=TEXT)
    ax.text(v + 8, b.get_y() + b.get_height()/2, s,
            va='center', fontsize=8.5, color=GRAY, style='italic')
style_axis(ax)
ax.grid(axis='x', alpha=0.15, linestyle='--')
ax.set_axisbelow(True)
footer(fig, 'Sources: Greenhouse 2024; ResumeBuilder 2024-2025; CareerBuilder/Harris Poll 2017')
save(fig, 'chart_05_jd_reality_gap.png')


# ============================================================
# Chart 6. OSS Maintainer Burnout. clean horizontal bars
# ============================================================
fig, ax = plt.subplots(figsize=(8.5, 4))
labels6 = [
    '메인테이너의\n무급 작업 비율',
    '관두었거나\n관둘 것을 고민',
    '이미 관둠',
    'top 50 패키지의 80%+ 코드를\n책임지는 핵심 개발자 수',
]
values = [60, 60, 20, 136]
display_values = ['60%', '60%', '20%', '단 136명']
colors_bar = [ORANGE, ORANGE, ORANGE_LIGHT, NAVY]
y_pos = np.arange(len(labels6))
# 마지막은 척도가 다르므로 별도 시각화. 막대를 비율로 정규화
bar_lengths = [60, 60, 20, 25]  # 마지막은 시각적 길이
bars = ax.barh(y_pos, bar_lengths, color=colors_bar, height=0.55,
                edgecolor='white', linewidth=2)
ax.set_yticks(y_pos)
ax.set_yticklabels(labels6, fontsize=10, color=TEXT)
ax.invert_yaxis()
ax.set_xlim(0, 90)
ax.set_xticks([])
for s in ('top', 'right', 'bottom'):
    ax.spines[s].set_visible(False)
ax.spines['left'].set_color(GRAY_LIGHT)
for b, dv in zip(bars, display_values):
    ax.text(b.get_width() + 2, b.get_y() + b.get_height()/2, dv,
            va='center', fontsize=12, fontweight='bold', color=TEXT)
ax.set_title('오픈소스 메인테이너 번아웃: GitHub Star 뒤의 진짜 상태',
             fontsize=13, color=NAVY, fontweight='bold', pad=15, loc='left')
footer(fig, 'Sources: Tidelift (2024) "State of the Open Source Maintainer Report" (n=437);\n              Linux Foundation + Harvard LISH (2022) "Census II"')
save(fig, 'chart_06_oss_maintainer_burnout.png')


# ============================================================
# Chart 7. ★ 실험 설계 다이어그램 (전면 재디자인)
# ============================================================
fig, ax = plt.subplots(figsize=(11, 6))
ax.set_xlim(0, 11)
ax.set_ylim(0, 6.5)
ax.axis('off')

# 제목
ax.text(0.5, 6.15, '실험 설계. 3가지 AI 리뷰 방식 × 4개 도메인',
         fontsize=14, color=NAVY, fontweight='bold')
ax.plot([0.5, 10.5], [5.85, 5.85], color=NAVY, linewidth=0.5)

# 3개 메서드 박스
methods = [
    {'name': '방식 A', 'sub': '일반 AI 리뷰',
     'desc': '"조사하고 결론을\n정리해줘"',
     'out': '빠른 결론',
     'x': 0.6, 'color': GRAY},
    {'name': '방식 B', 'sub': 'Decision-First',
     'desc': '"판단을 책임 있게 내리려면\n무엇을 확인해야 하나?"',
     'out': '판단 조건 도출',
     'x': 4.05, 'color': NAVY},
    {'name': '방식 C', 'sub': 'Evidence Gap-First',
     'desc': '"이 판단에\n무엇이 부족한가?"',
     'out': '근거 공백 식별',
     'x': 7.5, 'color': ORANGE},
]
box_w = 3.0
box_h = 2.4
header_h = 0.7
for m in methods:
    # 본체
    box = FancyBboxPatch((m['x'], 2.7), box_w, box_h,
                          boxstyle="round,pad=0,rounding_size=0.12",
                          linewidth=1.2, edgecolor=m['color'],
                          facecolor='white')
    ax.add_patch(box)
    # 헤더 색칠
    header = FancyBboxPatch((m['x'], 2.7 + box_h - header_h), box_w, header_h,
                              boxstyle="round,pad=0,rounding_size=0.12",
                              linewidth=0, facecolor=m['color'])
    ax.add_patch(header)
    # 헤더를 위만 둥글게 보이게 가리기 (아래 사각형 추가)
    cover = plt.Rectangle((m['x'], 2.7 + box_h - header_h),
                           box_w, header_h * 0.5,
                           facecolor=m['color'], edgecolor='none')
    ax.add_patch(cover)
    cx = m['x'] + box_w / 2
    # 헤더 텍스트
    ax.text(cx, 2.7 + box_h - 0.3, m['name'], ha='center', va='center',
            fontsize=13, color='white', fontweight='bold')
    # 서브타이틀
    ax.text(cx, 2.7 + box_h - header_h - 0.25, m['sub'],
            ha='center', va='center',
            fontsize=11.5, color=m['color'], fontweight='bold')
    # 설명
    ax.text(cx, 2.7 + box_h - header_h - 0.85, m['desc'],
            ha='center', va='center',
            fontsize=9, color='#555555', style='italic')
    # 산출물
    ax.text(cx, 2.7 + 0.35, m['out'],
            ha='center', va='center',
            fontsize=10, color=TEXT, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.3',
                      facecolor=BEIGE, edgecolor='none'))

# 화살표 (세 방식 → 도메인 영역)
for m in methods:
    cx = m['x'] + box_w / 2
    arrow = FancyArrowPatch((cx, 2.6), (cx, 1.85),
                             arrowstyle='-|>', mutation_scale=15,
                             linewidth=1.5, color=m['color'])
    ax.add_patch(arrow)

# 도메인 영역
domain_box = FancyBboxPatch((0.4, 0.2), 10.2, 1.6,
                              boxstyle="round,pad=0,rounding_size=0.12",
                              linewidth=1, edgecolor=NAVY,
                              facecolor=BEIGE)
ax.add_patch(domain_box)
ax.text(5.5, 1.55, '4개 도메인 × 같은 판단 상황',
         ha='center', fontsize=11.5, color=NAVY, fontweight='bold')

domains = [
    ('창업', '이 아이디어를\n계속할까?', 1.85),
    ('개발', '이 기술을\n도입할까?', 4.35),
    ('연구', '이 주제를\n선택할까?', 6.85),
    ('커리어', '이 직무에\n지원할까?', 9.35),
]
for name, q, x in domains:
    db = FancyBboxPatch((x - 0.85, 0.45), 1.7, 0.8,
                          boxstyle="round,pad=0,rounding_size=0.08",
                          linewidth=0, facecolor='white')
    ax.add_patch(db)
    ax.text(x, 1.05, name, ha='center', fontsize=10.5,
            color=NAVY, fontweight='bold')
    ax.text(x, 0.66, q, ha='center', fontsize=8, color=GRAY, style='italic')

save(fig, 'chart_07_experiment_design.png')


# ============================================================
# Chart 8. Hypothesis δ. ordinal pattern (n=4)
# ============================================================
fig, ax = plt.subplots(figsize=(8.5, 4.5))
domains = ['커리어', '연구', '창업', '개발']
reversibility = [2, 3, 4, 5]
evidence_gap_value = [2, 3, 4, 5]
x = np.arange(len(domains))
w = 0.36
ax.bar(x - w/2, reversibility, w, label='판단 비가역성 (사전 예상)',
        color=GRAY_LIGHT, edgecolor='white', linewidth=1.5)
ax.bar(x + w/2, evidence_gap_value, w, label='Evidence Gap-First 가치 (사전 예상)',
        color=ORANGE, edgecolor='white', linewidth=1.5)
ax.set_xticks(x)
ax.set_xticklabels(domains, fontsize=11, color=TEXT)
ax.set_ylim(0, 6)
ax.set_yticks([1, 2, 3, 4, 5])
ax.set_yticklabels(['낮음', '', '중', '', '높음'], color=TEXT)
ax.set_title('가설 δ. 판단 비가역성 ↑  ⇒  Evidence Gap-First 가치 ↑ (사전 예상)',
             fontsize=12.5, color=NAVY, fontweight='bold', pad=15, loc='left')
ax.legend(loc='upper left', frameon=False, fontsize=9.5)
style_axis(ax)
ax.grid(axis='y', alpha=0.15, linestyle='--')
ax.set_axisbelow(True)
footer(fig, '※ 사전 등록 ordinal pattern. n=4 도메인으로 통계검정 대신 순서 일치 여부로 검증.')
save(fig, 'chart_08_reversibility_hypothesis.png')

print('\n모든 차트 생성 완료.')
