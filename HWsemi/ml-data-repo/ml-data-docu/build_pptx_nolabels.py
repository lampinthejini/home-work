# -*- coding: utf-8 -*-
"""라벨(전략/지표/의도/과정)을 뺀 발표용 사본 빌드.
build_pptx.py 를 읽어 변형만 하고 ppt_concept_sample_nolabels_v2.pptx 로 저장한다.
원본(build_pptx.py / ppt_concept_sample.pptx)은 건드리지 않는다.

변형 요약
- attempt_slide: 의도/과정 두 줄 삭제 → 제목 → 근거 → 결과. 근거+결과 묶음을 세로 가운데 배치.
- START 슬라이드: 전략/예상(지표) 박스 삭제 → 통계·비율만 크게. 대신 계획을 '한 줄'로 되살림.
- 표·통계·용어각주 글자 크기 확대.
"""
import re

s = open("build_pptx.py", encoding="utf-8").read()

# ---------------------------------------------------------------- 1) 헬퍼 확대
s = s.replace(
    "def stat_row(slide, x, y, items, box_w=1.95, box_h=0.95, gap=0.22):\n"
    "    for i, (n, l) in enumerate(items):\n"
    "        bx = x + i * (box_w + gap)\n"
    "        rect(slide, bx, y, box_w, box_h, fill=PANEL2, line=INK_DIM, line_w=0.75)\n"
    "        text(slide, bx + 0.12, y + 0.1, box_w - 0.24, 0.45, n, size=20, bold=True, color=GOLD, font=F_MONO)\n"
    "        text(slide, bx + 0.12, y + 0.55, box_w - 0.24, 0.35, l, size=9, color=INK_DIM, font=F_MONO)",
    "def stat_row(slide, x, y, items, box_w=1.95, box_h=1.5, gap=0.28):\n"
    "    for i, (n, l) in enumerate(items):\n"
    "        bx = x + i * (box_w + gap)\n"
    "        rect(slide, bx, y, box_w, box_h, fill=PANEL2, line=INK_DIM, line_w=0.75)\n"
    "        text(slide, bx + 0.16, y + 0.22, box_w - 0.32, 0.7, n, size=30, bold=True, color=GOLD, font=F_MONO)\n"
    "        text(slide, bx + 0.16, y + 1.02, box_w - 0.32, 0.35, l, size=11, color=INK_DIM, font=F_MONO)",
)

s = s.replace(
    'def stack_bar_single(slide, x, y, w, head_label, head_val, segments, note=None):\n'
    '    text(slide, x, y, w * 0.6, 0.24, head_label, size=10.5, color=INK_DIM, font=F_MONO)\n'
    '    text(slide, x, y, w, 0.24, head_val, size=10.5, color=GOLD, font=F_MONO, align=PP_ALIGN.RIGHT)\n'
    '    by = y + 0.3\n'
    '    bh = 0.34\n',
    'def stack_bar_single(slide, x, y, w, head_label, head_val, segments, note=None):\n'
    '    text(slide, x, y, w * 0.6, 0.3, head_label, size=13, color=INK_DIM, font=F_MONO)\n'
    '    text(slide, x, y, w, 0.3, head_val, size=14, bold=True, color=GOLD, font=F_MONO, align=PP_ALIGN.RIGHT)\n'
    '    by = y + 0.4\n'
    '    bh = 0.54\n',
)
s = s.replace(
    'text(slide, cx, by, seg_w, bh, inside, size=10, bold=True, color=BG, font=F_MONO,',
    'text(slide, cx, by, seg_w, bh, inside, size=12, bold=True, color=BG, font=F_MONO,',
)
s = s.replace(
    'text(slide, x, ny, w, 0.4, note, size=9.5, color=INK_DIM, italic=True)',
    'text(slide, x, ny, w, 0.4, note, size=11, color=INK_DIM, italic=True)',
)

# table_block: 숫자·글자 더 크게
s = s.replace("row_h=0.34,\n                highlight_last=True):", "row_h=0.42,\n                highlight_last=True):")
s = s.replace("text(slide, x, y, w, 0.24, caption, size=10, color=INK_DIM, font=F_MONO)",
              "text(slide, x, y, w, 0.26, caption, size=11.5, color=INK_DIM, font=F_MONO)")
s = s.replace("_style(table.cell(0, c), htext, 11.5, INK_DIM, True, fill=PANEL2)",
              "_style(table.cell(0, c), htext, 13, INK_DIM, True, fill=PANEL2)")
s = s.replace("_style(table.cell(r + 1, c), val, 14 if key_col else 13, GOLD, True)",
              "_style(table.cell(r + 1, c), val, 16 if key_col else 15, GOLD, True)")
s = s.replace("_style(table.cell(r + 1, c), val, 12, INK, c == 0)",
              "_style(table.cell(r + 1, c), val, 13.5, INK, c == 0)")

# term_footnote 살짝 키움
s = s.replace('runs.append((term + " ", {"color": CYAN, "bold": True, "font": F_MONO, "size": 8.5}))',
              'runs.append((term + " ", {"color": CYAN, "bold": True, "font": F_MONO, "size": 10}))')
s = s.replace('runs.append(("= " + meaning, {"color": INK_DIM, "font": F_DISPLAY, "size": 8.5}))',
              'runs.append(("= " + meaning, {"color": INK_DIM, "font": F_DISPLAY, "size": 10}))')
s = s.replace('text(slide, 0.6, 6.62, 12.13, 0.34, runs, size=8.5, align=PP_ALIGN.CENTER, line_spacing=1.1)',
              'text(slide, 0.6, 6.55, 12.13, 0.34, runs, size=10, align=PP_ALIGN.CENTER, line_spacing=1.15)')

# ---------------------------------------------------------------- 2) attempt_slide: 의도/과정 삭제 + 세로 가운데
old_attempt = '''    s = new_slide()
    header(s, round_label, round_color, "중간 시도 " + seq.replace("시도 ", "") + " · " + cat, title, title_size=23)
    # 의도 / 과정 — 각 한 줄, 키워드 위주, 가운데 정렬
    text(s, 0.6, 1.46, 12.13, 0.34,
         [("의도  ", {"color": SOUL, "bold": True, "font": F_MONO, "size": 12}), (intent, {"color": INK, "size": 13})],
         align=PP_ALIGN.CENTER, line_spacing=1.1)
    text(s, 0.6, 1.86, 12.13, 0.34,
         [("과정  ", {"color": GOLD, "bold": True, "font": F_MONO, "size": 12}), (process, {"color": INK, "size": 13})],
         align=PP_ALIGN.CENTER, line_spacing=1.1)
    by = 2.5
    if exhibit_fn:
        # 패널 자리만 잡고 → 내용 그리고 → 실제 높이만큼 패널을 다시 맞춘다.
        panel = rect(s, 1.35, by - 0.16, 10.6, 0.01, fill=PANEL2, line=None)
        result_y = exhibit_fn(s, 1.7, by, 9.9)
        content_bottom = result_y if result_y is not None else by + 2.6
        panel_h = min(max(content_bottom - (by - 0.16) + 0.18, 0.55), 3.35)
        panel.height = IN(panel_h)
        by = content_bottom
    # 결과 = 교훈. 슬라이드에서 가장 크게 — 하늘색 세로바 + 굵은 본문. 내용이 짧으면 위로 당긴다.
    ry = min(max(by + 0.4, 4.7), 5.3 if decision else 5.75)
    rect(s, 1.35, ry, 0.07, 0.7, fill=CYAN)
    text(s, 1.62, ry - 0.02, 10.5, 0.78,
         [("결과 →  ", {"color": CYAN, "bold": True, "font": F_MONO, "size": 13}),
          (meta, {"color": INK, "bold": True, "size": 17})],
         anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.12)
    if decision:
        text(s, 1.62, ry + 0.8, 10.5, 0.38,
             [("그래서 —  ", {"color": GOLD, "bold": True, "font": F_MONO, "size": 10}),
              (decision, {"color": INK_DIM, "size": 10})], line_spacing=1.12)
    term_footnote(s, terms)
    battle_bar(s, bucket_idx)
    return s'''

new_attempt = '''    _ = (intent, process)  # (사본) 의도/과정 라벨 제거
    s = new_slide()
    header(s, round_label, round_color, "중간 시도 " + seq.replace("시도 ", "") + " · " + cat, title, title_size=27)
    by_top = 1.95
    band_top, band_bot = 1.85, 6.3
    if exhibit_fn:
        before = len(s.shapes)
        panel = rect(s, 1.3, by_top - 0.2, 10.7, 0.01, fill=PANEL2, line=None)
        result_y = exhibit_fn(s, 1.65, by_top, 10.0)
        content_bottom = result_y if result_y is not None else by_top + 2.6
        panel_h = min(max(content_bottom - (by_top - 0.2) + 0.22, 0.6), 4.0)
        panel.height = IN(panel_h)
        res_h = 1.15 + (0.55 if decision else 0.0)
        group_h = (content_bottom - (by_top - 0.2)) + 0.5 + res_h
        slack = (band_bot - band_top) - group_h
        if slack > 0.4:
            dy = Emu(int((slack / 2) * EMU_IN))
            for sh in list(s.shapes)[before:]:
                sh.top = sh.top + dy
            content_bottom += slack / 2
        ry = content_bottom + 0.5
    else:
        ry = 3.6
    ry = min(ry, 5.4 if decision else 6.0)
    rect(s, 1.3, ry, 0.08, 0.82, fill=CYAN)
    text(s, 1.6, ry - 0.04, 10.6, 0.95,
         [("결과 →  ", {"color": CYAN, "bold": True, "font": F_MONO, "size": 15}),
          (meta, {"color": INK, "bold": True, "size": 22})],
         anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.14)
    if decision:
        text(s, 1.6, ry + 0.98, 10.6, 0.42,
             [("그래서 —  ", {"color": GOLD, "bold": True, "font": F_MONO, "size": 11}),
              (decision, {"color": INK_DIM, "size": 11})], line_spacing=1.15)
    term_footnote(s, terms)
    battle_bar(s, bucket_idx)
    return s'''

assert old_attempt in s, "attempt_slide block mismatch"
s = s.replace(old_attempt, new_attempt, 1)

# ---------------------------------------------------------------- 3) START 슬라이드 재배치 + 한 줄 계획 복귀
# 3-1) 전략/예상 plan_pair(width 10.5) 4개 삭제
s = re.sub(r'\nplan_pair\(s, [0-9.]+, [^,]+, 10\.5, \[.*?\]\)\n', '\n', s, flags=re.S)
# 3-2) 통계 카드 위치/크기 — 제목(좌측 정렬)에 맞춰 본문도 좌측 x=0.9 기준
s = re.sub(r'stat_row\(s, [0-9.]+, 1\.6, (\[.*?\]),\s*\n\s*box_w=2\.[46]\)',
           r'stat_row(s, 0.9, 1.95, \1, box_w=3.7)', s, flags=re.S)
# 3-3) 비율 시각화 위치
s = s.replace('rect(s, 2.4, 2.95, 8.5, 1.3, fill=PANEL2)\nstack_bar_single(s, 2.7, 3.15, 7.9,',
              'rect(s, 0.9, 3.75, 11.66, 1.78, fill=PANEL2)\nstack_bar_single(s, 1.25, 4.05, 11.0,')
s = s.replace('rect(s, 2.4, 2.95, 8.5, 1.0, fill=PANEL2)', 'rect(s, 0.9, 3.75, 11.66, 1.15, fill=PANEL2)')
s = s.replace('cx = 2.7\nfor frac, c, lbl in segs:\n    wseg = 7.9 * frac\n    rect(s, cx, 3.15, wseg - 0.02, 0.44, fill=c)\n    text(s, cx, 3.15, wseg, 0.44, lbl, size=10,',
              'cx = 1.25\nfor frac, c, lbl in segs:\n    wseg = 11.0 * frac\n    rect(s, cx, 4.02, wseg - 0.02, 0.5, fill=c)\n    text(s, cx, 4.02, wseg, 0.5, lbl, size=11,')
s = s.replace('text(s, 2.4, 3.7, 8.5, 0.2, "전자기기(Kindle·GPS·노트북)',
              'text(s, 0.9, 4.7, 11.66, 0.2, "전자기기(Kindle·GPS·노트북)')
s = s.replace('by = table_block(s, 3.4, 2.9, 6.5, "주요 컬럼 결측 비율",\n    ["컬럼", "결측 비율"],\n    [["브랜드명", "42.7%"], ["설명글", "5.6%"], ["카테고리", "0.4%"]],\n    col_widths=[1.4, 1.4], row_h=0.36)',
              'by = table_block(s, 4.0, 3.35, 5.3, "주요 컬럼 결측 비율",\n    ["컬럼", "결측 비율"],\n    [["브랜드명", "42.7%"], ["설명글", "5.6%"], ["카테고리", "0.4%"]],\n    col_widths=[1.4, 1.4], row_h=0.42)')

# 3-4) 계획 한 줄 복귀 — 각 START 슬라이드의 term_footnote 직전에 삽입
def _one_liner(text_str, y):
    return (f'text(s, 0.9, {y}, 11.66, 0.4,\n'
            '     [("계획  ", {"color": SOUL, "bold": True, "font": F_MONO, "size": 12}),\n'
            f'      ({text_str!r}, {{"color": INK, "size": 13}})],\n'
            '     align=PP_ALIGN.LEFT)\n')

plans = [
    ('term_footnote(s, [("ROC-AUC", "정답을 정답, 오답을 오답으로 가려내는 능력 (1에 가까울수록 좋음)"),',
     "6개 모델을 5명이 분담해 비교  ·  정확도 대신 ROC-AUC를 기준으로", 5.8),
    ('term_footnote(s, [("PR-AUC", "소수 정답(사기)을 놓치지 않고 정확히 잡는 능력 (불균형에 적합)"),',
     "5명이 분담 (CatBoost·LightGBM·XGBoost·로지스틱 2종)  ·  PR-AUC·F1로 판단", 5.8),
    ('term_footnote(s, [("군집화(클러스터링)", "정답 없이 비슷한 것끼리 묶는 비지도 학습"),',
     "5명 전원이 각자 다른 파이프라인으로 도전  ·  전처리 → 벡터화 → 군집화", 5.55),
    ('term_footnote(s, [("RMSLE", "예측/실제 가격에 로그를 씌운 오차 — 낮을수록 우수, 큰 가격의 오차를 완화"),',
     "5명이 각자 전체 파이프라인 설계 후 비교·통합  ·  상품명·설명글 텍스트가 가격의 핵심", 5.9),
]
for anchor, plan_txt, plan_y in plans:
    assert anchor in s, "START term_footnote anchor not found: " + anchor[:40]
    s = s.replace(anchor, _one_liner(plan_txt, plan_y) + anchor, 1)

# ---------------------------------------------------------------- 4) 출력 파일명
s = s.replace(r'ppt_concept_sample.pptx', r'ppt_concept_sample_nolabels_v2.pptx')

open("_run_nolabels.py", "w", encoding="utf-8").write(s)
import ast
ast.parse(s)
exec(compile(s, "_run_nolabels.py", "exec"))
