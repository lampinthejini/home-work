# -*- coding: utf-8 -*-
"""
"수많은 시도, 최적의 답" 발표자료를 python-pptx로 네이티브 재구성.
ppt_concept_sample.html 과 동일한 데이터/구조를 파워포인트 도형으로 다시 그린다.
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

# ---------------------------------------------------------------- 색상/폰트
BG = RGBColor(0x1E, 0x1E, 0x28)      # 톤 살짝 밝게 (기존 0B0B12)
PANEL = RGBColor(0x28, 0x27, 0x34)   # 기존 16151F
PANEL2 = RGBColor(0x31, 0x30, 0x40)  # 기존 1D1C29
TRACK = RGBColor(0x3E, 0x3D, 0x4C)   # 기존 2A2935 — 새 패널과 대비 확보
INK = RGBColor(0xF2, 0xF0, 0xE8)
INK_DIM = RGBColor(0xD9, 0xD6, 0xE2)  # 밝게 조정 — 회색 대신 굵기/크기로 위계를 준다
SOUL = RGBColor(0xE8, 0x38, 0x4F)
GOLD = RGBColor(0xFF, 0xC9, 0x3C)
MERCY = RGBColor(0x26, 0xA8, 0x8F)
CYAN = RGBColor(0x38, 0xBD, 0xF8)  # 강조 전용 (대비 9.15:1 vs 배경, mercy와 CVD ΔE 14.7 확보)
ORANGE = RGBColor(0xFF, 0x91, 0x42)
BORDER = RGBColor(0xF2, 0xF0, 0xE8)

F_DISPLAY = "맑은 고딕"          # 본문/제목 — 통일
F_MONO = "Consolas"              # 숫자·라벨용 고정폭

EMU_IN = 914400
SW, SH = 13.333, 7.5

prs = Presentation()
prs.slide_width = Inches(SW)
prs.slide_height = Inches(SH)
BLANK = prs.slide_layouts[6]

BUCKETS = ["1 SANTANDER", "2 CREDIT CARD", "3 OPINOSIS", "4 MERCARI"]


def IN(v):
    return Inches(v)


def set_font(run, name):
    """run.font.name은 <a:latin>(서양권 글꼴)만 지정한다. 한글은 <a:ea>(동아시아 글꼴) 슬롯을
    따로 봐서, latin만 맑은 고딕으로 지정해도 한글은 테마 기본값(명조 계열로 떨어짐)으로
    렌더링되는 문제가 있었다. latin/ea/cs 세 슬롯을 전부 같은 폰트로 맞춰 해결한다."""
    run.font.name = name
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = rPr.makeelement(qn(tag), {})
            rPr.append(el)
        el.set("typeface", name)


def new_slide():
    s = prs.slides.add_slide(BLANK)
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG
    bg.line.fill.background()
    bg.shadow.inherit = False
    return s


def rect(slide, x, y, w, h, fill=None, line=None, line_w=1.5, dash=None):
    sp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, IN(x), IN(y), IN(w), IN(h))
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid()
        sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(line_w)
    sp.shadow.inherit = False
    return sp


def oval(slide, x, y, w, h, fill):
    sp = slide.shapes.add_shape(MSO_SHAPE.OVAL, IN(x), IN(y), IN(w), IN(h))
    sp.fill.solid()
    sp.fill.fore_color.rgb = fill
    sp.line.fill.background()
    sp.shadow.inherit = False
    return sp


def heart(slide, x, y, w, h, fill):
    sp = slide.shapes.add_shape(MSO_SHAPE.HEART, IN(x), IN(y), IN(w), IN(h))
    sp.fill.solid()
    sp.fill.fore_color.rgb = fill
    sp.line.fill.background()
    sp.shadow.inherit = False
    return sp


def text(slide, x, y, w, h, runs, size=14, color=INK, bold=False, italic=False,
          font=F_DISPLAY, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.15,
          wrap=True):
    """runs: str 이거나 [(text, {overrides})...] 리스트"""
    tb = slide.shapes.add_textbox(IN(x), IN(y), IN(w), IN(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    if isinstance(runs, str):
        runs = [(runs, {})]
    for t, ov in runs:
        r = p.add_run()
        r.text = t
        r.font.size = Pt(ov.get("size", size))
        r.font.bold = ov.get("bold", bold)
        r.font.italic = ov.get("italic", italic)
        set_font(r, ov.get("font", font))
        r.font.color.rgb = ov.get("color", color)
    return tb


# ---------------------------------------------------------------- 컴포넌트
def header(slide, round_label, round_color, phase, title, title_size=28):
    # 제목/머리글 좌측 정렬 (덱 전체 통일). title이 비면 제목 줄 생략.
    text(slide, 0.9, 0.4, 12.13, 0.35,
         [(round_label + "  ", {"color": round_color, "bold": True, "font": F_MONO, "size": 13}),
          ("· " + phase, {"color": INK_DIM, "font": F_MONO, "size": 13})],
         align=PP_ALIGN.LEFT)
    if title:
        text(slide, 0.9, 0.74, 12.13, 0.82, title, size=title_size, bold=True, color=INK,
             font=F_DISPLAY, align=PP_ALIGN.LEFT, line_spacing=1.1)


def footer_note(slide, txt):
    text(slide, 0.6, 7.05, 8, 0.3, txt, size=10, color=INK_DIM, font=F_MONO)


def term_footnote(slide, pairs):
    """피드백 10 — 발표자가 설명할 수 있게, 슬라이드 하단(배틀바 위)에 용어 한 줄 해설.
    pairs: [(용어, 뜻), ...]  — 슬라이드당 1~2개, 짧게."""
    if not pairs:
        return
    runs = []
    for i, (term, meaning) in enumerate(pairs):
        if i:
            runs.append(("      ", {}))
        runs.append((term + " ", {"color": CYAN, "bold": True, "font": F_MONO, "size": 8.5}))
        runs.append(("= " + meaning, {"color": INK_DIM, "font": F_DISPLAY, "size": 8.5}))
    text(slide, 0.6, 6.62, 12.13, 0.34, runs, size=8.5, align=PP_ALIGN.CENTER, line_spacing=1.1)


def pips(slide, x, y, total, filled):
    for i in range(total):
        c = SOUL if i < filled else TRACK
        rect(slide, x + i * 0.34, y, 0.26, 0.09, fill=c, line=(SOUL if i < filled else INK_DIM), line_w=0.75)


def battle_bar(slide, active_idx):
    n = len(BUCKETS)
    bw, gap = 2.55, 0.12
    total_w = n * bw + (n - 1) * gap
    x0 = (SW - total_w) / 2
    y0 = 7.02
    bh = 0.36
    for i, label in enumerate(BUCKETS):
        x = x0 + i * (bw + gap)
        active = (i == active_idx)
        rect(slide, x, y0, bw, bh, fill=PANEL, line=(ORANGE if active else INK_DIM), line_w=(1.75 if active else 1))
        if active:
            heart(slide, x + 0.1, y0 + 0.075, 0.21, 0.21, SOUL)
        text(slide, x + (0.38 if active else 0.14), y0, bw - 0.4, bh, label,
             size=10.5, color=(ORANGE if active else INK_DIM), font=F_MONO, bold=active,
             anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.LEFT)


def stat_row(slide, x, y, items, box_w=1.95, box_h=0.95, gap=0.22):
    for i, (n, l) in enumerate(items):
        bx = x + i * (box_w + gap)
        rect(slide, bx, y, box_w, box_h, fill=PANEL2, line=INK_DIM, line_w=0.75)
        text(slide, bx + 0.12, y + 0.1, box_w - 0.24, 0.45, n, size=20, bold=True, color=GOLD, font=F_MONO)
        text(slide, bx + 0.12, y + 0.55, box_w - 0.24, 0.35, l, size=9, color=INK_DIM, font=F_MONO)


def bar_list(slide, x, y, w, rows, label_w=1.5, value_w=1.5, row_h=0.32, gap=0.09,
             title=None, note=None):
    cy = y
    if title:
        text(slide, x, cy, w, 0.28, title, size=10.5, color=INK_DIM, font=F_MONO)
        cy += 0.34
    track_x = x + label_w
    track_w = w - label_w - value_w
    for row in rows:
        rect(slide, track_x, cy + row_h * 0.15, track_w, row_h * 0.7, fill=TRACK)
        pct = max(row.get("pct", 0), 1.5) / 100.0
        variant = row.get("variant", "default")
        fill_c = {"win": GOLD, "warn": SOUL, "default": INK_DIM}[variant]
        rect(slide, track_x, cy + row_h * 0.15, track_w * pct, row_h * 0.7, fill=fill_c)
        text(slide, x, cy, label_w - 0.08, row_h, row["label"], size=10.5, color=INK_DIM, font=F_MONO,
             anchor=MSO_ANCHOR.MIDDLE)
        vtxt = row["value"] + (("  " + row["tag"]) if row.get("tag") else "")
        text(slide, track_x + track_w + 0.1, cy, value_w - 0.1, row_h, vtxt, size=10.5, color=INK, font=F_MONO,
             anchor=MSO_ANCHOR.MIDDLE)
        cy += row_h + gap
    if note:
        text(slide, x, cy + 0.02, w, 0.5, note, size=9.5, color=INK_DIM, font=F_DISPLAY, italic=True)
        cy += 0.5
    return cy


def dumb_list(slide, x, y, w, rows, row_h=0.5, gap=0.12):
    cy = y
    track_x = x + 0.1
    track_w = w - 0.2
    for row in rows:
        up = row["dir"] == "up"
        c = MERCY if up else SOUL
        text(slide, x, cy, w * 0.55, 0.22, row["name"], size=10.5, color=INK, font=F_MONO)
        text(slide, x, cy, w, 0.22, row["delta"], size=10, color=c, font=F_MONO, align=PP_ALIGN.RIGHT)
        line_y = cy + 0.32
        rect(slide, track_x, line_y, track_w, 0.02, fill=TRACK)
        bpx = track_x + track_w * row["before_pct"] / 100.0
        apx = track_x + track_w * row["after_pct"] / 100.0
        seg_x, seg_w = min(bpx, apx), abs(apx - bpx)
        rect(slide, seg_x, line_y - 0.01, max(seg_w, 0.02), 0.04, fill=c)
        oval(slide, bpx - 0.045, line_y - 0.045, 0.09, 0.09, INK_DIM)
        oval(slide, apx - 0.06, line_y - 0.06, 0.12, 0.12, c)
        cy += row_h + gap
    return cy


def stack_bar_single(slide, x, y, w, head_label, head_val, segments, note=None):
    text(slide, x, y, w * 0.6, 0.24, head_label, size=10.5, color=INK_DIM, font=F_MONO)
    text(slide, x, y, w, 0.24, head_val, size=10.5, color=GOLD, font=F_MONO, align=PP_ALIGN.RIGHT)
    by = y + 0.3
    bh = 0.34
    cx = x
    for frac, color, inside in segments:
        seg_w = w * frac
        rect(slide, cx, by, max(seg_w - 0.015, 0.01), bh, fill=color)
        if inside:
            text(slide, cx, by, seg_w, bh, inside, size=10, bold=True, color=BG, font=F_MONO,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        cx += seg_w
    ny = by + bh + 0.08
    if note:
        text(slide, x, ny, w, 0.4, note, size=9.5, color=INK_DIM, italic=True)
        ny += 0.4
    return ny


def stat_pair(slide, x, y, w, boxes, box_h=0.85):
    n = len(boxes)
    bw = (w - (n - 1) * 0.3) / n
    for i, b in enumerate(boxes):
        bx = x + i * (bw + 0.3)
        text(slide, bx, y, bw, 0.24, b["label"], size=10, color=INK_DIM, font=F_MONO)
        cy = y + 0.32
        if "before" in b:
            runs = [(b["before"], {"color": INK_DIM, "size": 13}),
                    ("  →  ", {"color": INK_DIM, "size": 13}),
                    (b["after"], {"color": b.get("after_color", GOLD), "bold": True, "size": 16})]
        else:
            runs = [(b["after"], {"color": b.get("after_color", GOLD), "bold": True, "size": 24})]
        text(slide, bx, cy, bw, 0.5, runs, font=F_MONO)
        if b.get("delta"):
            text(slide, bx, cy + 0.38, bw, 0.3, b["delta"], size=9.5, color=MERCY, font=F_MONO)
    return y + box_h


def table_block(slide, x, y, w, caption, headers, rows, col_widths=None, row_h=0.34,
                highlight_last=True):
    if caption:
        text(slide, x, y, w, 0.24, caption, size=10, color=INK_DIM, font=F_MONO)
        ty = y + 0.32
    else:
        ty = y
    ncols = len(headers)
    nrows = len(rows) + 1
    gshape = slide.shapes.add_table(nrows, ncols, IN(x), IN(ty), IN(w), IN(row_h * nrows))
    table = gshape.table
    if col_widths:
        total = sum(col_widths)
        for c, cw in enumerate(col_widths):
            table.columns[c].width = Emu(int(EMU_IN * w * cw / total))

    def _style(cell, txt, size, color, bold, fill=PANEL):
        cell.text = str(txt) if str(txt) != "" else " "
        cell.fill.solid()
        cell.fill.fore_color.rgb = fill
        cell.margin_left = Pt(7); cell.margin_right = Pt(7); cell.margin_top = Pt(3); cell.margin_bottom = Pt(3)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        run = p.runs[0] if p.runs else p.add_run()
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
        set_font(run, F_MONO)

    for c, htext in enumerate(headers):
        _style(table.cell(0, c), htext, 11.5, INK_DIM, True, fill=PANEL2)
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            key_col = highlight_last and c == ncols - 1
            # 피드백 — 표 안 숫자가 중요하다: 수치 셀은 GOLD·굵게·크게 (단, 0번 열=행 이름은 흰색 유지)
            if key_col or (c != 0 and _is_numeric_cell(val)):
                _style(table.cell(r + 1, c), val, 14 if key_col else 13, GOLD, True)
            else:
                _style(table.cell(r + 1, c), val, 12, INK, c == 0)
    return ty + row_h * nrows


def _is_numeric_cell(val):
    """값에 (아라비아) 숫자가 있고 한글이 거의 없으면 '수치 셀'로 본다 (0.8260, 116건, −24.3% 등).
    ①②③ 같은 원문자·단계 표시는 제외한다."""
    t = str(val)
    if not any(ch in "0123456789" for ch in t):
        return False
    return sum(1 for ch in t if "가" <= ch <= "힣") <= 2


def highlight_table_row(slide, row_idx, fill=RGBColor(0x4A, 0x40, 0x22)):
    """가장 최근에 그린 표에서 특정 행 전체 셀 배경을 바꿔 하이라이팅한다 (채택 모델 강조용)."""
    tbl = None
    for sh in slide.shapes:
        if getattr(sh, "has_table", False):
            tbl = sh.table
    if tbl is None:
        return
    for c in range(len(tbl.columns)):
        cell = tbl.cell(row_idx, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = fill


def plan_pair(slide, x, y, w, items, gap=0.7):
    """피드백 — 전략/예상은 박스 없이 라벨 + 키워드로. items: [{tab, color, body}, ...]"""
    n = len(items)
    cw = (w - (n - 1) * gap) / n
    for i, it in enumerate(items):
        cx = x + i * (cw + gap)
        text(slide, cx, y, cw, 0.32, it["tab"], size=12.5, bold=True, color=it["color"],
             font=F_MONO, align=PP_ALIGN.CENTER)
        text(slide, cx, y + 0.4, cw, 1.3, it["body"], size=13, color=INK,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.TOP, line_spacing=1.35)


def key_block(slide, x, y, w, label, label_color, lines, size=12.5, gap=0.46):
    """피드백 — 선정 이유/핵심 등은 박스 없이 라벨 + 불릿 키워드로."""
    text(slide, x, y, w, 0.32, label, size=12, bold=True, color=label_color, font=F_MONO,
         align=PP_ALIGN.CENTER)
    cy = y + 0.44
    for ln in lines:
        text(slide, x, cy, w, 0.6,
             [("·  ", {"color": label_color, "bold": True}), (ln, {"color": INK})],
             size=size, align=PP_ALIGN.CENTER, line_spacing=1.25)
        cy += gap
    return cy


def pill_box(slide, x, y, w, label, label_color, keywords, h=0.86, sep="     ·     "):
    """피드백 — '핵심 3가지'는 박스로 묶고 키워드만 한 줄로."""
    rect(slide, x, y, w, h, fill=PANEL, line=INK, line_w=1.25)
    tw = 0.18 + 0.11 * len(label)
    rect(slide, x + 0.26, y - 0.13, tw, 0.26, fill=BG, line=label_color, line_w=1.25)
    text(slide, x + 0.26, y - 0.13, tw, 0.26, label, size=9, color=label_color, font=F_MONO,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(slide, x + 0.3, y, w - 0.6, h, sep.join(keywords), size=13, color=INK, bold=True,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.25)


def attempt_slide(bucket_idx, round_label, round_color, seq, cat, title, intent, process,
                  exhibit_fn, meta, terms=None, decision=None):
    """피드백 1·5 — 줄글 대신 [의도 → 과정 → 결과] 3단 구조. 피드백 8 — 가운데 정렬.
    피드백 1(결론 강조) — '결과' 줄(하늘색 교훈)을 가장 크고 굵게."""
    s = new_slide()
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
    return s


def end_slide(bucket_idx, round_label, round_color, banner, sub, table_caption, headers, rows,
               col_widths, bullets, footer_txt, bar_rows=None, terms=None):
    """피드백 7 — 코드 박스 제거. 피드백 8 — 배너/부제 가운데. '선정 이유'가 전체 폭 사용."""
    s = new_slide()
    text(s, 0.9, 0.4, 12.13, 0.35, round_label + "  · 끝 · 결론", size=13, color=round_color, bold=True,
         font=F_MONO, align=PP_ALIGN.LEFT)
    text(s, 0.9, 0.74, 12.13, 0.6, banner, size=30, bold=True, color=GOLD, font=F_MONO, align=PP_ALIGN.LEFT)
    text(s, 0.9, 1.36, 12.13, 0.4, sub, size=13, color=INK_DIM, align=PP_ALIGN.LEFT)
    if bar_rows is not None:
        ty = bar_list(s, 0.9, 1.95, 11.5, bar_rows, title=table_caption)
    else:
        ty = table_block(s, 0.9, 1.95, 11.5, table_caption, headers, rows, col_widths=col_widths, row_h=0.34)
    by = ty + 0.4
    key_block(s, 0.9, by, 11.5, "선정 이유", MERCY, bullets)
    term_footnote(s, terms)
    battle_bar(s, bucket_idx)
    return s


def order_slide(bucket_idx, round_label, title, summary, common_steps, model_rows,
                col_widths=(1.5, 3.4, 1.2), terms=None):
    """피드백 14 — '끝(순서)' 슬라이드의 모델→전략 다이어그램을 표로. 피드백 7 — 코드 제거."""
    s = new_slide()
    header(s, round_label, SOUL, "끝 · 어떻게 합쳤는지", title, title_size=24)
    sy = 1.5 if title else 1.05
    text(s, 0.6, sy, 12.13, 0.5, summary, size=13, color=INK, align=PP_ALIGN.CENTER, line_spacing=1.22)
    text(s, 0.6, sy + 0.66, 12.13, 0.34,
         [("공통 단계  ", {"color": GOLD, "bold": True, "font": F_MONO, "size": 11}),
          ("   →   ".join(common_steps), {"color": INK_DIM, "size": 10.5, "font": F_MONO})],
         align=PP_ALIGN.CENTER)
    table_block(s, 1.4, sy + 1.2, 10.5, "모델별 담당 전략과 결과",
                ["모델", "튜닝 · 전략", "결과"], model_rows,
                col_widths=list(col_widths), row_h=0.44)
    term_footnote(s, terms)
    battle_bar(s, bucket_idx)
    return s


def image_slide(bucket_idx, round_label, title, img_path, img_wh, caption, terms=None):
    """피드백 — 앞 슬라이드에서 개념·수치를 잡고, 그림은 이 슬라이드에서 크게 보여준다."""
    s = new_slide()
    header(s, round_label, SOUL, "중간 · 그림으로 크게 보기", title, title_size=24)
    avail_w, avail_h = 12.2, 4.55
    iw, ih = img_wh
    scale = min(avail_w / iw, avail_h / ih)
    w, h = iw * scale, ih * scale
    x = (SW - w) / 2
    y = 1.55
    s.shapes.add_picture(img_path, IN(x), IN(y), width=IN(w), height=IN(h))
    text(s, 0.8, y + h + 0.18, 11.73, 0.7, caption, size=12, color=INK_DIM,
         align=PP_ALIGN.CENTER, line_spacing=1.28)
    term_footnote(s, terms)
    battle_bar(s, bucket_idx)
    return s


# ================================================================== 1. TITLE
# 피드백 2 — 서론(개념 설명) 슬라이드 삭제. 제목은 가운데 정렬로 단순하게.
s = new_slide()
text(s, 0.6, 2.0, 12.13, 2.0, "수많은 시도,\n최적의 답", size=54, bold=True, color=INK, font=F_DISPLAY,
     line_spacing=1.05, align=PP_ALIGN.CENTER)
text(s, 0.6, 4.15, 12.13, 0.5,
     [("데이터셋 4개", {"color": GOLD, "bold": True, "size": 15}),
      ("   ·   처음(계획) → 중간(시행착오) → 끝(결과)", {"color": INK_DIM, "size": 15})],
     align=PP_ALIGN.CENTER)
text(s, 0.6, 4.95, 12.13, 0.4,
     "TEAM PROJECT   ·   산탄데르 · 신용카드 사기 · Opinosis · Mercari",
     size=11, color=INK_DIM, font=F_MONO, align=PP_ALIGN.CENTER)
battle_bar(s, -1)

# ================================================================== 0. 목차
s = new_slide()
text(s, 0.9, 0.62, 12.0, 0.6, "목차", size=30, bold=True, color=INK, font=F_DISPLAY, align=PP_ALIGN.LEFT)
rect(s, 0.9, 1.4, 2.3, 0.05, fill=GOLD, line=None)
_TOC = [
    ("1", "산탄데르 고객만족 예측", "불균형 이진분류"),
    ("2", "신용카드 사기 탐지", "극단적 불균형"),
    ("3", "Opinosis 리뷰 군집화", "비지도"),
    ("4", "Mercari 가격 예측", "회귀"),
]
_ty = 2.05
for _n, _name, _tag in _TOC:
    rect(s, 0.9, _ty, 11.53, 0.9, fill=PANEL2, line=INK_DIM, line_w=0.75)
    text(s, 1.2, _ty, 0.9, 0.9, _n, size=22, bold=True, color=GOLD, font=F_MONO, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 2.15, _ty, 7.4, 0.9, _name, size=18, bold=True, color=INK, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 9.5, _ty, 2.7, 0.9, _tag, size=12, color=INK_DIM, font=F_MONO,
         anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.RIGHT)
    _ty += 1.05
text(s, 0.9, _ty + 0.2, 11.53, 0.4,
     [("각 파트  ", {"color": SOUL, "bold": True, "font": F_MONO, "size": 12}),
      ("처음(계획) → 중간(시행착오) → 끝(결과)", {"color": INK_DIM, "size": 13})],
     align=PP_ALIGN.LEFT)
battle_bar(s, -1)

# ================================================================== 1. SANTANDER START
s = new_slide()
header(s, "1 · SANTANDER", SOUL, "처음 · 계획", "산탄데르 고객 만족 예측 — 불균형 이진 분류")
stat_row(s, 2.85, 1.6, [("76,020", "학습 행 수"), ("369", "익명 수치형 피처"), ("24.3 : 1", "만족 : 불만족")],
         box_w=2.4)
rect(s, 2.4, 2.95, 8.5, 1.3, fill=PANEL2)
stack_bar_single(s, 2.7, 3.15, 7.9, "만족 vs 불만족", "24.3 : 1",
                  [(0.9604, MERCY, "96.0%"), (0.0396, SOUL, None)],
                  note="100명 중 4명이 불만족 — 이 4명을 놓치지 않는 게 관건")
plan_pair(s, 1.4, 4.7, 10.5, [
    {"tab": "전략", "color": SOUL,
     "body": "6개 모델을 5명이 나눠 맡아 비교\n결정트리 · GBM · XGBoost · LightGBM\n랜덤포레스트 · 로지스틱 회귀"},
    {"tab": "지표", "color": GOLD,
     "body": "\"전부 만족\"만 찍어도 정확도 96%\n→ 처음부터 ROC-AUC를 기준으로"},
])
term_footnote(s, [("ROC-AUC", "정답을 정답, 오답을 오답으로 가려내는 능력 (1에 가까울수록 좋음)"),
                  ("클래스 불균형", "한 쪽 정답이 다른 쪽보다 압도적으로 많은 상태")])
battle_bar(s, 0)


def _sant_ex1(s, x, y, w):
    return table_block(s, x, y, w, "결측치를 위장하고 있던 값 — 찾아서 치환",
        ["컬럼", "위장하고 있던 값", "처리"],
        [["var3", "-999999  (116건)", "최빈값 2로 치환"],
         ["delta_* 26개 컬럼", "9999999999", "NaN → 중앙값 대체"]],
        col_widths=[1.5, 1.9, 1.8], row_h=0.46, highlight_last=False)


def _sant_ex3(s, x, y, w):
    return table_block(s, x, y, w, "랜덤포레스트 5단계 튜닝 — 테스트 점수 추적",
        ["단계", "메모", "테스트 ROC-AUC"],
        [["① 기본", "규제 없음", "0.7526"],
         ["② 1차 탐색", "", "0.8143"],
         ["③ 2차 탐색", "검증 0.8455", "0.8225"],
         ["④ 확장 탐색", "검증 0.8464 ↑  ·  테스트 ↓", "0.8197"],
         ["⑤ 재설계", "최종 채택", "0.8231"]],
        col_widths=[1.3, 2.6, 1.7], row_h=0.37)


def _sant_ex4(s, x, y, w):
    return table_block(s, x, y, w, "중요도 0 피처 가지치기 — 모델마다 제거량이 달랐다",
        ["모델", "피처 수", "제거 비율"],
        [["XGBoost", "375 → 111", "−70.4%"],
         ["GBM", "305 → 95", "−68.9%"],
         ["랜덤포레스트", "294 → 219", "−25.5%"]],
        col_widths=[1.4, 1.7, 1.4], row_h=0.44)


def _sant_ex5(s, x, y, w):
    return table_block(s, x, y, w, "LightGBM — 완전 탐색 vs 똑똑한 탐색",
        ["탐색 방법", "CV 점수", "테스트 점수"],
        [["GridSearchCV (729조합)", "0.8394", "0.8253"],
         ["Hyperopt (100회)", "0.8382", "0.8239"]],
        col_widths=[2.2, 1.4, 1.6], row_h=0.46)


def _sant_ex6(s, x, y, w):
    return table_block(s, x, y, w, "class_weight='balanced' 적용 전후 — 랜덤포레스트 ROC-AUC",
        ["구분", "ROC-AUC"],
        [["적용 전", "0.8006"],
         ["적용 후", "0.7954  (−0.0052)"]],
        col_widths=[1.5, 2.4], row_h=0.48)


SANTANDER_ATTEMPTS = [
    ("시도 01", "결측치 0건이라더니, −999999 위장값이 숨어 있었다",
     "isnull()이 0건이라고 끝내지 말고, describe()로 min/max까지 확인",
     "var3의 -999999(116건), delta_* 26개 컬럼의 9999999999를 결측값으로 보고 치환",
     _sant_ex1,
     "\"0건\"이라는 숫자를 그대로 믿었으면 놓칠 뻔했다."),
    ("시도 02", "같은 방식으로 튜닝했는데 개선폭이 모델마다 크게 달랐다",
     "6개 모델을 모두 같은 방식으로 튜닝하면 개선폭도 비슷할 것",
     "RandomizedSearchCV·Hyperopt를 동일하게 적용하고 ROC-AUC 상승폭 비교",
     lambda s, x, y, w: dumb_list(s, x, y, w, [
         {"name": "결정트리", "delta": "0.5676 → 0.8034 (+0.2358)", "before_pct": 5.9, "after_pct": 84.5, "dir": "up"},
         {"name": "랜덤포레스트", "delta": "0.7800 → 0.8231 (+0.0431)", "before_pct": 76.7, "after_pct": 91.0, "dir": "up"},
         {"name": "LightGBM", "delta": "0.8011 → 0.8253 (+0.0242)", "before_pct": 83.7, "after_pct": 91.8, "dir": "up"},
         {"name": "GBM", "delta": "0.8198 → 0.8256 (+0.0058)", "before_pct": 89.9, "after_pct": 91.9, "dir": "up"},
     ], row_h=0.42),
     "기본기가 부족한 모델일수록 튜닝의 힘이 크게 작용했다."),
    ("시도 03", "검증 점수만 보고 판단 → 실제 테스트 점수는 하락",
     "랜덤포레스트를 5단계로 다듬으며 검증 점수로 개선 여부를 판단",
     "단계별 테스트 ROC-AUC를 함께 추적 — ④단계에서 역전 발생",
     _sant_ex3,
     "검증 점수판 숫자가 오른다고, 진짜로 나아졌다는 뜻은 아니었다."),
    ("시도 04", "중요도 0 피처 제거량이 모델마다 −25~−70%로 갈렸다",
     "예측에 기여도 0인 피처를 쳐내면 모델이 가벼워질 것",
     "모델별로 중요도 0 피처를 가지치기하고 남은 피처 수 비교",
     _sant_ex4,
     "같은 데이터를 보고도, 모델마다 \"쓸모없다\"고 판단한 기준이 달랐다."),
    ("시도 05", "전수 탐색 vs 똑똑한 탐색 — GridSearch가 근소 우세",
     "Hyperopt(똑똑한 탐색)가 GridSearch(전수 탐색)보다 나을 것",
     "LightGBM에 GridSearchCV(729조합)와 Hyperopt(100회)를 정면 비교",
     _sant_ex5,
     "탐색을 영리하게 하는 것보다, 얼마나 넓게 훑는지가 더 중요할 때도 있었다."),
    ("시도 06", "소수 클래스 가중치를 강제로 키웠더니 ROC-AUC 하락",
     "소수 클래스(불만족)에 가중치를 더 실으면 더 잘 잡을 것",
     "랜덤포레스트에 class_weight='balanced' 적용 전후 ROC-AUC 비교",
     _sant_ex6,
     "불균형을 손보는 게 늘 도움이 되는 건 아니었다."),
]
SANTANDER_CATS = ["전처리", "하이퍼파라미터", "하이퍼파라미터", "전처리", "하이퍼파라미터", "하이퍼파라미터"]
SANTANDER_DECISIONS = [None, None, None, None,
                        "튜닝은 GridSearchCV로 시작하고, 시간이 급할 때만 Hyperopt를 보조로.",
                        "class_weight는 기본값 유지, 필요해 보일 때만 검증셋으로 먼저 확인 후 적용."]
SANTANDER_TERMS = [
    [("결측치", "값이 비어 있는 칸"), ("최빈값", "가장 자주 나온 값")],
    [("Hyperopt", "좋은 하이퍼파라미터를 확률적으로 빠르게 찾는 탐색법"),
     ("하이퍼파라미터", "학습 전에 사람이 정해주는 모델 설정값")],
    [("검증(CV) 점수", "학습 중 성능을 가늠하려 떼어둔 데이터로 낸 점수"),
     ("테스트 점수", "한 번도 안 쓴 데이터로 낸 최종 점수")],
    [("피처", "모델이 입력으로 쓰는 변수(칸)"),
     ("피처 중요도", "그 피처가 예측에 얼마나 기여했는지 점수")],
    [("GridSearchCV", "가능한 하이퍼파라미터 조합을 전부 시험하는 완전 탐색"),
     ("729조합", "3^6 — 6개 값을 3단계씩 격자로")],
    [("class_weight='balanced'", "적은 쪽 클래스의 오답에 벌점을 더 크게 주는 옵션")],
]
for (seq, title, intent, process, exhibit_fn, meta), cat, dec, terms in zip(
        SANTANDER_ATTEMPTS, SANTANDER_CATS, SANTANDER_DECISIONS, SANTANDER_TERMS):
    attempt_slide(0, "1 · SANTANDER", SOUL, seq, cat, title, intent, process, exhibit_fn, meta,
                  terms=terms, decision=dec)

# ================================================================== 1. SANTANDER END (ORDER → 표)
order_slide(0, "1 · SANTANDER",
            "",
            "각 팀원의 노트북 파일을 검토해, 중복 코드는 공용 함수로 묶고 모델별 최적 전략만 남겨 하나로 합쳤다.",
            ["공용 함수 정리 (이상치·파생변수·분할·PCA·Hyperopt)", "전처리 갈래 분기", "모델별 튜닝"],
            [["XGBoost", "중요도 0 가지치기 → Hyperopt 200회", "0.8254"],
             ["GBM", "Hyperopt 30회", "0.8247"],
             ["LightGBM", "2단계 튜닝 → PCA 재적용", "0.8260"],
             ["Decision Tree", "RandomizedSearchCV 100회", "0.8034"],
             ["Random Forest", "refit=False로 수정", "0.8231"],
             ["Logistic Regression", "WOE 인코딩 → 그리드 탐색", "0.8083"]],
            terms=[("PCA", "여러 피처를 정보 손실 최소로 몇 개 축으로 압축하는 기법"),
                   ("WOE 인코딩", "범주값을 'good/bad 비율의 로그'로 바꿔 로지스틱 회귀에 맞추는 방법")])

# ================================================================== 1. SANTANDER END (RESULT)
s = new_slide()
text(s, 0.9, 0.4, 12.13, 0.3, "1 · SANTANDER  · 끝 · 결론", size=13, color=SOUL, bold=True,
     font=F_MONO, align=PP_ALIGN.LEFT)
text(s, 0.9, 0.74, 12.13, 0.55, "LightGBM · ROC-AUC 0.8260", size=30, bold=True, color=GOLD,
     font=F_MONO, align=PP_ALIGN.LEFT)
text(s, 0.9, 1.4, 12.13, 0.4, "부스팅 3종 + 랜덤포레스트는 0.82대에서 사실상 동률 (차이 0.001 안팎)",
     size=13, color=INK_DIM, align=PP_ALIGN.LEFT)
by = table_block(s, 1.4, 2.1, 10.5, "모델별 최종 테스트 ROC-AUC",
    ["모델", "튜닝 · 파라미터", "ROC-AUC"],
    [["LightGBM", "2단계 튜닝 → PCA 재적용", "0.8260"],
     ["XGBoost", "중요도 0 피처 가지치기 → Hyperopt 200회", "0.8254"],
     ["GBM", "Hyperopt 30회 탐색", "0.8247"],
     ["랜덤포레스트", "refit 수정 → 5단계 재설계", "0.8231"],
     ["로지스틱 회귀", "WOE 인코딩 → 그리드 탐색", "0.8083"],
     ["결정트리", "RandomizedSearchCV 100회 탐색", "0.8034"]],
    col_widths=[1.9, 3.0, 1.5], row_h=0.52)
highlight_table_row(s, 1)  # LightGBM = 채택 모델 강조
term_footnote(s, [("과적합", "학습 데이터에만 너무 맞춰져 새 데이터에서 성능이 떨어지는 상태")])
battle_bar(s, 0)

# ================================================================== 2. CREDIT CARD START
s = new_slide()
header(s, "2 · CREDIT CARD", SOUL, "처음 · 계획", "신용카드 사기 탐지 — 극단적 불균형 이진 분류")
stat_row(s, 2.5, 1.6, [("284,807", "전체 거래"), ("578 : 1", "정상 : 사기"), ("0.173%", "사기 비율")],
         box_w=2.6)
rect(s, 2.4, 2.95, 8.5, 1.3, fill=PANEL2)
stack_bar_single(s, 2.7, 3.15, 7.9, "정상 vs 사기", "578 : 1",
                  [(0.99827, MERCY, "99.8%"), (0.00173, SOUL, None)],
                  note="\"전부 정상\"만 찍어도 정확도 99.8% — 정확도는 여기서 아무 말도 못 한다")
plan_pair(s, 1.4, 4.7, 10.5, [
    {"tab": "전략", "color": SOUL,
     "body": "5명이 나눠 맡아 비교\nCatBoost · LightGBM · XGBoost · 로지스틱 회귀 2종"},
    {"tab": "지표", "color": GOLD,
     "body": "정확도는 무의미\n→ PR-AUC · F1으로 판단"},
])
term_footnote(s, [("PR-AUC", "소수 정답(사기)을 놓치지 않고 정확히 잡는 능력 (불균형에 적합)"),
                  ("F1", "정밀도와 재현율의 조화평균 — 둘 다 좋아야 높다")])
battle_bar(s, 1)

CC_FN_IMG = r"C:\big21\ml-data-repo\ml-data-docu\Catboost_놓친_FN_산점도.png"
CC_CM_IMG = r"C:\big21\ml-data-repo\ml-data-docu\혼동행렬_비교.png"


def _cc_ex1(s, x, y, w):
    return table_block(s, x, y, w, "데이터 누수 발견 전후 — XGBoost",
        ["구분", "중복행", "ROC-AUC"],
        [["누수 상태", "1,081건 (Time 포함)", "0.9916"],
         ["재구성 후", "9,144건 (Time 제외)", "0.9773"]],
        col_widths=[1.3, 2.4, 1.4], row_h=0.46)


def _cc_ex2(s, x, y, w):
    # FN/FP 비교 — 표 대신 혼동행렬_비교.png (기준 AUC · 원비율 가중치 · 최종 채택 F1)
    iw_px, ih_px = 1807, 925
    asp = iw_px / ih_px
    ih = 3.0
    iw = min(w, ih * asp)
    ih = iw / asp
    ix = x + (w - iw) / 2
    s.shapes.add_picture(CC_CM_IMG, IN(ix), IN(y), width=IN(iw), height=IN(ih))
    return y + ih


def _cc_ex3(s, x, y, w):
    # 개념·수치만 크게 — t-SNE 그림은 다음 슬라이드에서 크게 본다
    by = stat_pair(s, x, y, w, [
        {"label": "CatBoost가 끝까지 놓친 사기 (FN)", "after": "12건", "after_color": SOUL},
        {"label": "이상탐지 3종을 다 더해 추가로 잡은 건수", "after": "0건", "after_color": SOUL},
    ], box_h=1.05)
    text(s, x, by + 0.2, w, 0.5,
         [("29개 숫자 피처만으로는 ", {"color": INK, "size": 13}),
          ("이 12건을 분리할 수 없다", {"color": GOLD, "bold": True, "size": 14})],
         align=PP_ALIGN.CENTER)
    return by + 0.7


def _cc_ex4(s, x, y, w):
    return table_block(s, x, y, w, "LightGBM 실험별 F1-Score",
        ["실험", "메모", "F1"],
        [["Baseline", "", "0.8757"],
         ["균형 샘플 앙상블", "ROC-AUC는 최고였음", "0.6556"],
         ["Early Stopping", "", "0.5600"],
         ["임곗값 최적화", "최고", "0.8824"]],
        col_widths=[1.8, 2.0, 1.2], row_h=0.4)


def _cc_ex5(s, x, y, w):
    return table_block(s, x, y, w, "단독 vs 스태킹 vs 가중평균 — Average Precision",
        ["구성", "메모", "AP"],
        [["로지스틱 회귀 단독", "", "0.6606"],
         ["LightGBM 단독", "최고", "0.8255"],
         ["LR + LGBM 스태킹", "합쳤더니 하락", "0.8145"],
         ["가중평균 (LR 10%)", "", "0.8154"]],
        col_widths=[1.9, 1.8, 1.2], row_h=0.4)


def _cc_ex6(s, x, y, w):
    return table_block(s, x, y, w, "모델별 수동/GridSearchCV vs Hyperopt (ROC-AUC)",
        ["모델", "수동/Grid", "Hyperopt", "승자"],
        [["LightGBM", "0.9681", "0.9687", "Hyperopt"],
         ["로지스틱 회귀", "0.9683", "0.9606", "GridSearchCV"],
         ["XGBoost", "0.9839", "0.9728", "수동/5-Fold"]],
        col_widths=[1.3, 1.1, 1.1, 1.3], row_h=0.42, highlight_last=False)


CREDITCARD_ATTEMPTS = [
    ("시도 01", "ROC-AUC 0.9916, 너무 높았던 이유는 데이터 누수였다",
     "점수가 비정상적으로 높으면, 축하 전에 원인부터 의심",
     "분할 전에 전처리를 먼저 한 데이터 누수를 바로잡고 재측정",
     _cc_ex1,
     "점수가 너무 잘 나올 땐, 축하하기 전에 먼저 의심해야 했다."),
    ("시도 02", "재현율을 끝까지 올렸더니 정밀도가 무너졌다",
     "놓치는 사기(FN)를 최대한 줄이는 쪽으로 — 재현율을 우선했다",
     "재현율을 올린 뒤 정밀도와 오탐(FP) 건수가 어떻게 변하는지 확인",
     _cc_ex2,
     "재현율만 끌어올리면 정밀도는 그만큼 무너진다 — 둘은 시소 관계."),
    ("시도 03", "CatBoost가 놓친 12건, 이상탐지로도 0건 더 잡았다",
     "지도학습이 놓친 12건을, 라벨 없이 보는 이상탐지로 건질 수 있을까",
     "이상탐지 3종을 모두 동원해 12건을 재탐색",
     _cc_ex3,
     "이 방법이 안 통한다는 걸, 완전히 다른 방식으로도 확인했다."),
    ("시도 04", "ROC-AUC 1위 실험이 F1으로는 꼴찌 — 지표 따라 순위가 바뀐다",
     "ROC-AUC가 가장 높은 실험이 실제로도 가장 좋을 것",
     "LightGBM 7개 실험을 F1으로 다시 줄세우기",
     _cc_ex4,
     "지표 하나만 보고 우승자를 정하면, 완전히 다른 결론이 나올 뻔했다."),
    ("시도 05", "스태킹으로 합쳤더니 단일 LightGBM보다 나빠졌다",
     "로지스틱 회귀 + LightGBM을 스태킹하면 더 좋아질 것",
     "단독 / 스태킹 / 가중평균을 Average Precision으로 비교",
     _cc_ex5,
     "\"합치면 낫다\"는 생각부터가, 확인 없이는 믿을 게 못 됐다."),
    ("시도 06", "이기는 튜닝법(수동/Grid/Hyperopt)은 모델마다 달랐다",
     "셋 중 한 튜닝법(Hyperopt 등)이 항상 이길 것",
     "3개 모델에서 수동/GridSearchCV vs Hyperopt를 각각 대결",
     _cc_ex6,
     "셋 다 다른 답을 냈다 — \"이 방법이 항상 낫다\"는 결론은 애초에 없었다."),
]
CREDITCARD_CATS = ["전처리", "하이퍼파라미터", "모델 선정", "하이퍼파라미터", "모델 선정", "하이퍼파라미터"]
CREDITCARD_DECISIONS = [None, None, None, None,
                         "최종 파이프라인에서 스태킹을 빼고 LightGBM 단일 모델로.", None]
CREDITCARD_TERMS = [
    [("데이터 누수", "테스트 정보가 학습에 새어 들어가 점수가 부풀려지는 것")],
    [("재현율 recall", "실제 사기 중 몇 %를 잡아냈나 — 놓치지 않는 능력"),
     ("정밀도 precision", "사기라고 판정한 것 중 진짜 사기 비율 — 헛발질 안 하는 능력")],
    [("이상탐지", "정답 라벨 없이 '평소와 다른' 데이터를 찾는 방법"),
     ("t-SNE", "고차원 데이터를 2D로 눌러 눈으로 보게 하는 시각화")],
    [("앙상블", "여러 모델의 예측을 합쳐 더 안정적인 결과를 내는 것"),
     ("임곗값", "확률 몇 % 이상을 사기로 볼지 정하는 경계선")],
    [("스태킹", "여러 모델의 예측을 입력 삼아 최종 모델이 한 번 더 예측"),
     ("Average Precision", "PR 곡선 아래 넓이 — PR-AUC와 사실상 같은 지표")],
    [("5-Fold 교차검증", "데이터를 5등분해 번갈아 검증하며 평균 성능을 보는 법")],
]
for i, (((seq, title, intent, process, exhibit_fn, meta), cat, dec, terms)) in enumerate(zip(
        CREDITCARD_ATTEMPTS, CREDITCARD_CATS, CREDITCARD_DECISIONS, CREDITCARD_TERMS)):
    attempt_slide(1, "2 · CREDIT CARD", SOUL, seq, cat, title, intent, process, exhibit_fn, meta,
                  terms=terms, decision=dec)
    if i == 2:  # 시도 03 뒤 — t-SNE 그림을 크게
        image_slide(1, "2 · CREDIT CARD", "CatBoost가 놓친 12건 — 피처 공간에서 본 모습",
                    CC_FN_IMG, (1457, 1366),
                    "파란 점(잡은 사기)은 정상 거래 점군 가장자리에 무리 짓지만, 붉은 ◆(놓친 12건)는 정상 거래 한가운데 흩어져 있다 — 29개 숫자만으로는 분리 불가능.",
                    terms=[("t-SNE", "고차원 데이터를 2D로 눌러 눈으로 보게 하는 시각화")])

# ================================================================== 2. CREDIT CARD END (ORDER → 표)
order_slide(1, "2 · CREDIT CARD",
            "5갈래를 그대로 — 공통 전처리 없이 5명이 각자 완성",
            "각자 _raw.copy()로 독립적으로 시작해, 5명이 서로 다른 모델을 끝까지 각자 완성했다. \"한 셀에서 비교해 하나만 채택\"하는 구조가 아니다 — 절대 순위를 매기지 않는다는 원칙 그대로.",
            ["공통 데이터 로드 (creditcard.csv, 284,807건, 1회만)", "이후 5갈래로 완전 분리"],
            [["CatBoost", "8가지 실험 → eval_metric='F1' 채택", "0.8898"],
             ["LightGBM", "7가지 실험 → Hyperopt 50회", "0.8421"],
             ["XGBoost", "데이터 누수 발견 → 5-Fold 재검증", "0.8401"],
             ["Logistic Reg. A", "AP 기준 C 재탐색 → 스태킹 검증", "미측정"],
             ["Logistic Reg. B", "전처리 8조합 → Grid/Hyperopt", "0.6606"]],
            terms=[("eval_metric", "학습이 스스로 성능을 재는 잣대 — 여기선 F1로 바꿈"),
                   ("CatBoost", "범주형 변수를 자동 처리하는 그래디언트 부스팅 모델")])

end_slide(1, "2 · CREDIT CARD", SOUL, "CatBoost · PR-AUC 0.8898",
          "트리 부스팅(CatBoost·XGBoost·LightGBM)이 로지스틱 회귀보다 전반적으로 우세",
          "모델별 PR-AUC  (팀원마다 검증 방식이 달라 절대 순위는 아님)",
          ["모델", "비고", "PR-AUC"],
          [["CatBoost", "최고", "0.8898"],
           ["LightGBM", "", "0.8421"],
           ["XGBoost", "", "0.8401"],
           ["로지스틱 회귀 B", "", "0.6606"]],
          [1.6, 1.6, 1.3],
          ["트리 부스팅이 로지스틱 회귀보다 다섯 실험 전반에서 앞섰다",
           "사기 0.173% 데이터에서 ROC-AUC 혼자로는 부족 → PR-AUC·F1 병행",
           "재학습 없는 조정(임곗값·eval_metric 변경)이 튜닝보다 확실한 개선을 준 경우가 많았다"],
          "ROUND 2/4 완료",
          terms=[("PR-AUC", "소수 정답(사기)을 정확히 잡는 능력 (불균형에 적합)"),
                 ("부스팅", "약한 트리를 순차로 쌓아 앞 트리의 실수를 보완해가는 방식")])

# ================================================================== 3. OPINOSIS START
s = new_slide()
header(s, "3 · OPINOSIS", SOUL, "처음 · 계획", "OPINOSIS 리뷰 텍스트 — 비지도 토픽 군집화")
stat_row(s, 2.85, 1.6, [("51", "전체 문서"), ("5", "도전한 팀원"), ("3", "실제 도메인")], box_w=2.4)
rect(s, 2.4, 2.95, 8.5, 1.0, fill=PANEL2)
segs = [(25 / 51, MERCY, "전자기기 25"), (16 / 51, GOLD, "호텔 16"), (10 / 51, SOUL, "자동차 10")]
cx = 2.7
for frac, c, lbl in segs:
    wseg = 7.9 * frac
    rect(s, cx, 3.15, wseg - 0.02, 0.44, fill=c)
    text(s, cx, 3.15, wseg, 0.44, lbl, size=10, bold=True, color=BG, font=F_MONO, align=PP_ALIGN.CENTER,
         anchor=MSO_ANCHOR.MIDDLE)
    cx += wseg
text(s, 2.4, 3.7, 8.5, 0.2, "전자기기(Kindle·GPS·노트북) · 호텔(Best Western·Holiday Inn) · 자동차(Accord·Camry)",
     size=9.5, color=INK_DIM, align=PP_ALIGN.CENTER)
plan_pair(s, 1.4, 4.55, 10.5, [
    {"tab": "전략", "color": SOUL, "body": "전처리 → 벡터화 → 군집화 파이프라인 탐색\n5명 전원이 각자 다른 방식으로 도전"},
    {"tab": "예상", "color": GOLD, "body": "문서가 자연스럽게\n호텔 · 자동차 · 전자기기 3개 도메인으로 갈릴 것"},
])
term_footnote(s, [("군집화(클러스터링)", "정답 없이 비슷한 것끼리 묶는 비지도 학습"),
                  ("TF-IDF", "흔한 단어는 낮게, 그 문서에만 자주 나오는 단어는 높게 매기는 벡터화")])
battle_bar(s, 2)


def _op_ex1(s, x, y, w):
    return table_block(s, x, y, w, "같은 'TF-IDF+KMeans'인데 토크나이저가 달라 피처 공간부터 달랐다",
        ["노트북", "토크나이저", "피처 수"],
        [["이혜현", "LemNormalize", "4,139"],
         ["김소현", "7단계 전처리", "4,498  (희소도 87.6%)"]],
        col_widths=[1.3, 1.8, 2.0], row_h=0.46, highlight_last=False)


def _op_ex2(s, x, y, w):
    return table_block(s, x, y, w, "Count vs TF-IDF (이진희, 동일 조건: ngram(1,2)·min_df=0.05·max_df=0.85)",
        ["벡터화", "클러스터 분포", "Silhouette", "정성 평가"],
        [["CountVec k=3", "(48, 2, 1)", "0.561", "한 군집에 쏠림 — 가짜 승리"],
         ["CountVec k=4", "(46, 2, 2, 1)", "0.437", "여전히 심한 불균형"],
         ["TF-IDF k=4", "(18, 15, 10, 8)", "0.067", "균형적이나 점수는 낮음"]],
        col_widths=[1.3, 1.6, 1.1, 2.4], row_h=0.4, highlight_last=False)


def _op_ex3(s, x, y, w):
    return dumb_list(s, x, y, w, [
        {"name": "KMeans", "delta": "0.1035 → 0.1083 (+0.0048)", "before_pct": 47.0, "after_pct": 49.2, "dir": "up"},
        {"name": "Agglomerative", "delta": "0.1271 → 0.1518 (+0.0247)", "before_pct": 57.8, "after_pct": 69.0, "dir": "up"},
        {"name": "GMM", "delta": "0.0898 → 0.0838 (−0.0060)", "before_pct": 40.8, "after_pct": 38.1, "dir": "down"},
        {"name": "DBSCAN", "delta": "0.1900 → 0.1911 (+0.0011)", "before_pct": 86.4, "after_pct": 86.9, "dir": "up"},
    ], row_h=0.42)


def _op_ex4(s, x, y, w):
    # 피드백 13 — 25p(원래 방식이 제일 나았다) 삭제 → 팀원 5명 전처리 다양성 체크로 교체
    return table_block(s, x, y, w, "\"다 같은 TF-IDF+KMeans\"라 했지만 — 팀원별 실제 접근 (보고서 표 4-3)",
        ["팀원", "유형", "전처리 · 벡터화 접근"],
        [["이혜현", "A+B", "표제어+TF-IDF(1,2) 고정 → 3모델 + 54조합 그리드서치"],
         ["이진희", "B", "표제어 생략(소문자+정규식+불용어만) · Count→TF-IDF→PCA→GMM→DBSCAN 순차"],
         ["김소현", "A", "7단계 전처리 + TF-IDF(1,2) 고정 → 5모델 비교  (최종 채택)"],
         ["전유경", "A", "LemNormalize+TF-IDF(1,2)+영어불용어 고정 → KMeans k=2~5"],
         ["권용우", "B", "표제어 전/후 ablation · 5알고리즘 · PCA vs SVD · linkage/metric 튜닝"]],
        col_widths=[1.0, 0.8, 4.4], row_h=0.44, highlight_last=False)


def _op_ex5(s, x, y, w):
    return table_block(s, x, y, w, "이혜현 — 54조합(ngram×min_df×max_df×k) 그리드서치 전후",
        ["항목", "전 → 후", "변화"],
        [["벡터화 피처 수", "6,258 → 1,106", "−83%"],
         ["Silhouette", "0.0872 → 0.1587", "+82%"]],
        col_widths=[1.6, 2.0, 1.2], row_h=0.46)


OP_DBSCAN_IMG = r"C:\big21\ml-data-repo\ml-data-docu\opinosis_dbscan_eps.png"


def _op_ex6(s, x, y, w):
    # 개념·수치만 크게 — DBSCAN 산점도는 다음 슬라이드에서 크게 본다
    by = stat_pair(s, x, y, w, [
        {"label": "eps=0.5 — 이상치로 버려진 문서", "after": "34개 · 66.7%", "after_color": SOUL},
        {"label": "eps=0.8 — 이상치는 줄지만 도메인 혼합", "after": "16개 · 31%", "after_color": SOUL},
    ], box_h=1.05)
    text(s, x, by + 0.2, w, 0.5,
         [("문서 51개 소표본에선 대부분이 '이상치'로 버려진다 → 최종 ", {"color": INK, "size": 13}),
          ("elbow 기준 eps=1.2로 절충", {"color": GOLD, "bold": True, "size": 14})],
         align=PP_ALIGN.CENTER)
    return by + 0.7


OPINOSIS_ATTEMPTS = [
    ("시도 01", "'같은 방법'이라 했지만 토크나이저가 달라 피처 수부터 달랐다",
     "다들 같은 방법을 썼다고 생각 — 정말 같은지 피처 수부터 확인",
     "두 노트북의 최종 피처 수를 같은 설정에서 비교",
     _op_ex1,
     "'같은 방법'이라 믿었지만, 토크나이저 하나 차이로 출발점부터 달랐다."),
    ("시도 02", "Silhouette 0.561 최고점 → 실은 48개가 한 군집에 쏠린 가짜",
     "점수가 높으면 군집이 잘 나뉜 것으로 봐도 될까",
     "CountVec와 TF-IDF의 점수와 실제 클러스터 분포를 함께 확인",
     _op_ex2,
     "점수판 숫자가 높다고, 군집이 의미 있게 나뉜 건 아니었다."),
    ("시도 03", "표제어 추출은 대부분 알고리즘에서 성능↑ — GMM에서만 하락",
     "표제어 추출(running→run)을 하면 모든 알고리즘에서 좋아질 것",
     "권용우 노트북에서 알고리즘별 적용 전/후 Silhouette 비교(ablation)",
     _op_ex3,
     "이 방법이 여기선 통했지만, 저기선 안 통했다."),
    ("시도 04", "'같은 방법'이라던 5명의 전처리, 뜯어보니 5갈래였다",
     "'다 같은 TF-IDF+KMeans'라는 말이 실제로 얼마나 같은지 정리",
     "팀원 5명의 축약형·불용어·표제어·벡터화 선택을 한 표로 비교",
     _op_ex4,
     "'같은 방법'이 통계적으로는 5개의 서로 다른 파이프라인이었다."),
    ("시도 05", "벡터화 54조합 전수 탐색 → 피처 −83%, 점수 +82%",
     "작은 데이터셋일수록 벡터화 파라미터 최적화가 클 것",
     "ngram×min_df×max_df×k 54개 조합을 전수 탐색",
     _op_ex5,
     "작은 데이터에서는 파라미터 정제 하나가 점수를 크게 끌어올렸다."),
    ("시도 06", "DBSCAN·HDBSCAN — 문서 51개로는 대부분이 이상치가 된다",
     "밀도 기반 군집이 도메인 경계를 잘 잡아줄 것",
     "eps 값을 바꿔가며 노이즈 비율 확인 (세 명이 각자)",
     _op_ex6,
     "이 방법은 이 데이터에 안 통한다는 걸 세 명이 각자 따로 확인했다."),
]
OPINOSIS_CATS = ["전처리", "전처리", "전처리", "전처리", "하이퍼파라미터", "모델 선정"]
OPINOSIS_TERMS = [
    [("토크나이저", "문장을 단어(토큰) 단위로 쪼개는 규칙"),
     ("희소도", "행렬에서 0이 차지하는 비율 — 텍스트 벡터는 대부분 0")],
    [("Silhouette", "군집이 얼마나 조밀하고 서로 떨어져 있는지 점수 (−1~1)"),
     ("CountVectorizer", "단어 출현 '횟수'만 세는 단순 벡터화")],
    [("표제어 추출(Lemmatization)", "running·ran → run처럼 단어를 사전형 원형으로"),
     ("GMM", "데이터가 여러 정규분포에서 나왔다고 보고 묶는 군집법")],
    [("ablation", "한 요소를 뺐다 넣었다 하며 그 효과만 떼어 보는 실험"),
     ("n-gram", "붙어 있는 n개 단어를 한 덩어리로 (battery life)")],
    [("그리드서치", "격자처럼 짠 모든 조합을 전수로 시험"),
     ("min_df / max_df", "너무 드물거나(min) 너무 흔한(max) 단어를 잘라내는 기준")],
    [("DBSCAN", "가까이 모인 점을 군집으로, 외톨이는 노이즈로 처리"),
     ("eps", "'가깝다'고 볼 반경 — DBSCAN의 핵심 파라미터")],
]
for (seq, title, intent, process, exhibit_fn, meta), cat, terms in zip(
        OPINOSIS_ATTEMPTS, OPINOSIS_CATS, OPINOSIS_TERMS):
    attempt_slide(2, "3 · OPINOSIS", SOUL, seq, cat, title, intent, process, exhibit_fn, meta, terms=terms)

# 시도 06 뒤 — DBSCAN 산점도를 크게
image_slide(2, "3 · OPINOSIS", "DBSCAN — 이상치(파란 ×)와 군집 배정을 눈으로",
            OP_DBSCAN_IMG, (1272, 566),
            "eps를 낮추면(왼쪽) 대부분이 이상치로 버려지고, 높이면(오른쪽) 노이즈는 줄지만 서로 다른 도메인이 한 군집에 섞인다 — 최종 elbow 기준 eps=1.2로 절충.",
            terms=[("PCA 2D", "고차원 벡터를 눈으로 볼 수 있게 2차원으로 압축한 투영")])

# ================================================================== 3. OPINOSIS END (ORDER → 표)
order_slide(2, "3 · OPINOSIS",
            "5개 파이프라인을 비교 검증 → 채택된 코드만 재구성",
            "5명이 각자 시도한 파이프라인을 비교 검증한 뒤, 최종 채택된 코드만 모아 25개 셀짜리 대표 노트북으로 재구성했다.",
            ["데이터 로드 (문서 51개)", "기초 EDA", "7단계 전처리", "TF-IDF (ngram(1,2)·min_df=0.05·max_df=0.85)"],
            [["Track ① KMeans k=3", "원본 공간, 도메인 대분류 — 메인", "ARI/NMI = 1.00"],
             ["Track ② KMeans k=5", "그리드서치 최적 파라미터, 세분화 — 보조", "5개 테마 분리"]],
            col_widths=(2.0, 3.2, 1.6),
            terms=[("ARI / NMI", "군집 결과가 실제 정답 분류와 얼마나 일치하는지 (1이면 완전 일치)")])

end_slide(2, "3 · OPINOSIS", SOUL, "KMeans 2-Track — 대분류(k=3) + 세분화(k=5)",
          "같은 데이터에서 나온, 목적이 다른 두 결론",
          "Two-Track 결과 요약",
          ["Track", "방식", "결과", "용도"],
          [["① 대분류", "KMeans k=3", "ARI/NMI = 1.00", "고객센터 VOC 자동 라우팅"],
           ["② 세분화", "KMeans k=5", "5개 테마 분리", "제품 개선 · 마케팅"]],
          [1, 1.3, 1.5, 2.4],
          ["서로 다른 5개 파이프라인이 같은 결론에 수렴 — 다르게 시작해 같은 곳에 닿은 것이 가장 강한 교차검증",
           "Silhouette 하나로는 승패를 못 가른다는 것을 직접 확인",
           "\"실패한 시도\"도 유의미한 검증 — 공통 전처리 함수 부족은 아쉬운 점"],
          "ROUND 3/4 완료",
          terms=[("교차검증", "데이터를 나눠 번갈아 검증해 결과가 우연이 아님을 확인하는 것")])

# ================================================================== 4. MERCARI START
s = new_slide()
header(s, "4 · MERCARI", SOUL, "처음 · 계획", "MERCARI 중고거래 가격 예측 — 텍스트 기반 회귀")
stat_row(s, 2.5, 1.6, [("1,482,535", "전체 거래"), ("4,808", "브랜드 종류"), ("861+", "소분류 카테고리")],
         box_w=2.6)
by = table_block(s, 3.4, 2.9, 6.5, "주요 컬럼 결측 비율",
    ["컬럼", "결측 비율"],
    [["브랜드명", "42.7%"], ["설명글", "5.6%"], ["카테고리", "0.4%"]],
    col_widths=[1.4, 1.4], row_h=0.36)
plan_pair(s, 1.4, by + 0.25, 10.5, [
    {"tab": "전략", "color": SOUL, "body": "5명이 각자 독립적으로 전체 파이프라인 설계\n전처리 → 피처 엔지니어링 → 모델링 → 이후 비교·통합"},
    {"tab": "예상", "color": GOLD, "body": "브랜드·카테고리가 성기다\n→ 상품명·설명글 텍스트가 가격 설명의 핵심일 것"},
])
term_footnote(s, [("RMSLE", "예측/실제 가격에 로그를 씌운 오차 — 낮을수록 우수, 큰 가격의 오차를 완화"),
                  ("Ridge", "계수가 커지면 벌점을 줘 과적합을 막는 선형 회귀 (L2 규제)")])
battle_bar(s, 3)


def _mc_ex1(s, x, y, w):
    return table_block(s, x, y, w, "같은 Ridge인데 피처 만드는 방식이 달라 갈렸다 (팀원별 최적 alpha)",
        ["팀원", "메모", "RMSLE"],
        [["진희", "최고", "0.4331"],
         ["용우", "", "0.4545"],
         ["유경", "", "0.4560"],
         ["혜현", "", "0.4591"],
         ["소현", "", "0.4707"]],
        col_widths=[1.0, 1.4, 1.3], row_h=0.36)


def _mc_ex2(s, x, y, w):
    return table_block(s, x, y, w, "피처를 줄이는 Lasso vs Ridge",
        ["모델", "학습 시간", "RMSLE"],
        [["Lasso  (8만+ 중 152개만 남김)", "528.6초", "0.6082"],
         ["Ridge", "54~95초", "0.4560"]],
        col_widths=[3.0, 1.3, 1.3], row_h=0.46)


def _mc_ex3(s, x, y, w):
    return table_block(s, x, y, w, "LightGBM 4단계 개선 흐름 (라운드↑·정규화·피처 추가)",
        ["단계", "한 일", "RMSLE"],
        [["1단계", "기본", "0.4922"],
         ["2단계", "라운드 확장", "0.4736"],
         ["3단계", "정규화 조정", "0.4288"],
         ["4단계", "피처 추가 — 최종", "0.4239"]],
        col_widths=[1.0, 2.4, 1.3], row_h=0.4)


def _mc_ex4(s, x, y, w):
    return table_block(s, x, y, w, "숫자 토큰 보존 여부 — 두 팀원이 각자 비교 (RMSLE)",
        ["팀원", "숫자 제거", "숫자 보존"],
        [["유경", "0.48787", "0.48463"],
         ["용우", "0.45892", "0.45597"]],
        col_widths=[1.0, 1.6, 1.6], row_h=0.46, highlight_last=False)


def _mc_ex5(s, x, y, w):
    return table_block(s, x, y, w, "텍스트 쪼개는 단위 — RMSLE (낮을수록 우수)",
        ["단위", "메모", "RMSLE"],
        [["글자 단위 (char n-gram)", "두 배 가까이 악화", "0.898"],
         ["단어 단위", "최종 채택", "0.4331"]],
        col_widths=[2.0, 1.8, 1.2], row_h=0.46)


def _mc_ex6(s, x, y, w):
    return table_block(s, x, y, w, "설명글에서 브랜드 역매칭 — 브랜드 보유율",
        ["구분", "보유율"],
        [["역매칭 전", "57%"],
         ["역매칭 후", "84%   (+27%p)"]],
        col_widths=[1.4, 2.2], row_h=0.48)


MERCARI_ATTEMPTS = [
    ("시도 01", "같은 Ridge인데 피처 만드는 방식 따라 RMSLE가 갈렸다",
     "피처를 만드는 방식이 결과를 얼마나 가르는지 보기",
     "벡터화·브랜드 인코딩 조합만 바꾸고 모두 Ridge로 통일해 비교",
     _mc_ex1,
     "같은 알고리즘이어도, 피처를 어떻게 만드느냐로 결과가 갈렸다."),
    ("시도 02", "Lasso로 피처 8만→152개로 줄였더니 성능이 크게 하락",
     "8만+ 피처를 Lasso로 확 줄이면 더 가볍고 빠를 것",
     "Lasso와 Ridge의 RMSLE·학습 시간을 비교",
     _mc_ex2,
     "피처를 줄이는 게 항상 답은 아니었다."),
    ("시도 03", "LightGBM은 처음엔 Ridge보다 못했지만 4단계 튜닝으로 역전",
     "LightGBM이 처음엔 Ridge보다 못했다 — 끝까지 밀어붙이면?",
     "라운드 확장 → 정규화 조정 → 피처 추가를 4단계로 반복",
     _mc_ex3,
     "한 번에 되는 튜닝은 없었다 — 라운드·정규화·피처를 반복해 따라잡았다."),
    ("시도 04", "상품명의 숫자 토큰, 지우기보다 남기는 쪽이 근소하게 우수",
     "상품명의 숫자(용량·사이즈)를 지워야 할지 남겨야 할지",
     "두 팀원이 각자 제거/보존을 비교",
     _mc_ex4,
     "작은 디테일 하나가 다섯 명 모두에게 같은 방향으로 영향을 줬다."),
    ("시도 05", "글자 단위(char n-gram)로 쪼갰더니 RMSLE 두 배 악화",
     "단어 대신 글자 단위(char n-gram)가 오타·변형에 강할 것",
     "글자 단위와 단어 단위의 RMSLE를 비교",
     _mc_ex5,
     "다르게 쪼갠다고 늘 나아지는 건 아니었다."),
    ("시도 06", "비어 있던 브랜드명(42.7%)을 설명글에서 역추적 → 57→84%",
     "브랜드명이 42.7% 비어 있다 — 설명글 안에 흔적이 있지 않을까",
     "설명글 텍스트를 뒤져 브랜드명을 역으로 채움",
     _mc_ex6,
     "없는 데이터도, 다른 데이터 안에 흔적이 남아 있을 때가 있었다."),
]
MERCARI_CATS = ["하이퍼파라미터", "모델 선정", "하이퍼파라미터", "전처리", "전처리", "전처리"]
MERCARI_DECISIONS = [None, None, None, None,
                      "채택하지 않고 기록만 — 최종은 단어 단위 그대로.",
                      "못 채운 나머지는 억지로 채우지 않고 'Unknown'으로."]
MERCARI_TERMS = [
    [("alpha", "Ridge에서 규제를 얼마나 세게 걸지 정하는 값"),
     ("피처 엔지니어링", "원본에서 예측에 도움 되는 새 변수를 만들어내는 작업")],
    [("Lasso", "덜 중요한 피처의 계수를 아예 0으로 만드는 선형 회귀 (L1 규제)")],
    [("LightGBM", "가볍고 빠른 그래디언트 부스팅 트리 모델"),
     ("정규화(규제)", "모델이 과하게 복잡해지지 않도록 거는 제약")],
    [("토큰", "텍스트를 쪼갠 최소 단위 (대개 단어)")],
    [("char n-gram", "단어가 아니라 인접한 n개 '글자'를 한 덩어리로")],
    [("역매칭", "빈 칸을 다른 컬럼(설명글)에서 규칙으로 되채우는 것")],
]
for (seq, title, intent, process, exhibit_fn, meta), cat, dec, terms in zip(
        MERCARI_ATTEMPTS, MERCARI_CATS, MERCARI_DECISIONS, MERCARI_TERMS):
    attempt_slide(3, "4 · MERCARI", SOUL, seq, cat, title, intent, process, exhibit_fn, meta,
                  terms=terms, decision=dec)

# ================================================================== 4. MERCARI END (ORDER → 표)
order_slide(3, "4 · MERCARI",
            "세 모델을 각자 유리한 표현으로 키운 뒤 하나로 블렌드",
            "공통 전처리·벡터화 후, 세 모델을 각자 유리한 피처 표현으로 따로 학습하고 마지막에 가중 평균으로 섞었다.",
            ["전처리 10단계 (이상치→log1p→카테고리 분할→Other_Null)", "벡터화·결합 (Count/Tfidf/OneHot → hstack)"],
            [["Ridge", "alpha 튜닝", "0.46971"],
             ["LightGBM", "네이티브 categorical + n-gram → 2000라운드", "≈0.429"],
             ["FM_FTRL", "numpy/scipy 직접 구현, 60 epoch", "—"],
             ["가중 블렌드", "valid로 가중치 결정 → test 1회 평가 (누수 차단)", "0.41778"]],
            col_widths=(1.5, 4.0, 1.2),
            terms=[("블렌드(앙상블)", "여러 모델 예측을 가중 평균해 더 나은 최종 예측을 만드는 것"),
                   ("FM_FTRL", "희소한 텍스트 피처의 상호작용까지 학습하는 온라인 선형 모델")])

end_slide(3, "4 · MERCARI", SOUL, "가중 블렌드 · RMSLE 0.41778",
          "Ridge + LightGBM + FM_FTRL — 어느 하나보다 나은 최종 답",
          "팀원별 최종 성능 (절대 비교용은 아님)",
          ["구성", "비고", "RMSLE"],
          [["1위 블렌드", "최종", "0.41778"],
           ["2위 LightGBM", "", "0.4291"],
           ["3위 Ridge", "", "0.4331"],
           ["4위 Ridge", "", "0.4545"],
           ["5위 Ridge", "", "0.4560"]],
          [1.5, 1.3, 1.3],
          ["각자 유리한 피처 표현을 그대로 쓴 채 섞으니, 단일 모델 어느 것보다 나았다",
           "블렌드에서 Ridge 가중치가 0으로 수렴 → LightGBM·FM_FTRL이 Ridge 신호를 대부분 포괄",
           "test는 맨 마지막 딱 한 번만 사용하는 2단계 검증 → \"점수에 맞춰 고른 결과\"가 아님을 보장"],
          "ROUND 4/4 완료",
          terms=[("2단계 검증", "valid로 모든 선택을 끝내고 test는 마지막에 한 번만 채점")])

# ================================================================== 5. FINAL CONCLUSION (집대성)
# 피드백 1 — 4개 데이터셋의 결과를 한 표로 집대성. 피드백 4 — 'I러닝' 삭제. 피드백 5 — 줄글 제거.
s = new_slide()
text(s, 0.9, 0.35, 12.13, 0.35, "결론 · 네 라운드의 집대성", size=13, color=SOUL, bold=True,
     font=F_MONO, align=PP_ALIGN.LEFT)
text(s, 0.9, 0.7, 12.13, 0.6, "정답이 아니라, 최선의 답", size=30, bold=True, color=GOLD,
     font=F_MONO, align=PP_ALIGN.LEFT)
table_block(s, 0.9, 1.5, 11.5, "데이터셋 4개 — 문제 · 최종 선택 · 교훈",
    ["데이터셋", "문제 유형", "최종 선택", "지표", "한 줄 교훈"],
    [["산탄데르", "불균형 이진분류", "LightGBM", "ROC-AUC 0.8260", "튜닝 효과는 모델마다 다르다"],
     ["신용카드 사기", "극단 불균형 분류", "CatBoost", "PR-AUC 0.8898", "지표 하나로 우승자를 정하지 마라"],
     ["OPINOSIS", "비지도 군집화", "KMeans 2-Track", "ARI/NMI 1.00", "다르게 시작해 같은 곳에 닿으면 검증이다"],
     ["MERCARI", "가격 회귀", "3모델 블렌드", "RMSLE 0.41778", "각자 강한 표현 그대로 섞을 때 최고"]],
    col_widths=[1.4, 1.8, 1.6, 1.7, 3.4], row_h=0.5, highlight_last=False)
# 피드백 1 · '하늘색 결론' 강조 — 슬라이드에서 가장 크게
ry = 4.5
rect(s, 1.4, ry, 0.08, 1.0, fill=CYAN)
text(s, 1.7, ry, 10.4, 1.05,
     [("우리가 배운 건 정답 하나를 맞히는 능력이 아니라,\n", {"color": INK, "bold": True, "size": 19}),
      ("새로운 문제 앞에서 다시 이 판단을 해내는 능력이다.", {"color": CYAN, "bold": True, "size": 19})],
     anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.25)
pill_box(s, 1.2, 5.7, 10.93, "핵심 3가지", MERCY,
         ["정답 1개보다 '다시 판단하는 능력'", "실패한 시도도 검증이다", "숫자가 좋아 보여도 먼저 의심"])
battle_bar(s, -1)

# ================================================================== 6. FINAL RETRO (후기 — 키워드만)
s = new_slide()
header(s, "후기", SOUL, "팀으로 남긴 것", "다섯이서 돌아보며")
plan_pair(s, 0.9, 2.4, 11.5, [
    {"tab": "좋았던 점", "color": MERCY,
     "body": "협업·분업의 의미\n같은 데이터를 다른 시야로\n의견 충돌 → 못 본 답을 찾는 촉진제"},
    {"tab": "아쉬웠던 점", "color": SOUL,
     "body": "시야 분산 → 통일성 부족\n발언 기회 불균형\n타 데이터셋 이해도 편차\n첫 주자는 선례 없이 고생"},
    {"tab": "다음엔", "color": GOLD,
     "body": "재미 + 구조 두 가지\n가설·목적·결과·피드백 체계화\n많이 시도해도 방향은 유지"},
], gap=0.6)
text(s, 0.6, 6.5, 12.13, 0.2, "TEAM PROJECT · 전체 4라운드 완료", size=10, color=INK_DIM,
     font=F_MONO, align=PP_ALIGN.CENTER)
battle_bar(s, -1)

prs.save(r"C:\big21\ml-data-repo\ml-data-docu\ppt_concept_sample.pptx")
print("saved:", len(prs.slides), "slides")
