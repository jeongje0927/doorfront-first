#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""문 앞의 1위 — 고유 OG 이미지 1200×630 → public/og/*.png

사용법 (work_genrank_valve 폴더에서):
    python3 tools/make_og.py
"""
from __future__ import annotations

import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.dirname(HERE)
OUT = os.path.join(APP_DIR, "public", "og")
SNAP = os.path.join(APP_DIR, "data", "snapshot.json")

FONT_REG = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf"
FONT_MONO = "/usr/share/fonts/pickle-hwp/NotoSansMonoCJKkr-Regular.ttf"

W, H = 1200, 630
BG0 = (10, 17, 29)
BG1 = (23, 40, 64)
PAPER = (243, 239, 230)
MUT = (160, 178, 200)
WATER = (90, 215, 234)
COPPER = (184, 115, 51)
VALVE = (214, 69, 58)
GOLD = (255, 214, 150)
TEAL = (12, 115, 130)


def font(size, mono=False):
    return ImageFont.truetype(FONT_MONO if mono else FONT_REG, size)


def wrap(draw, text, f, width, max_lines=3):
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur); cur = ""; continue
        t = cur + ch
        if draw.textlength(t, font=f) > width and cur:
            lines.append(cur); cur = ch
        else:
            cur = t
        if len(lines) >= max_lines:
            break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if len(lines) == max_lines:
        rest = text[sum(len(x) for x in lines):]
        if rest and lines:
            while lines[-1] and draw.textlength(lines[-1] + "…", font=f) > width:
                lines[-1] = lines[-1][:-1]
            lines[-1] += "…"
    return lines


def draw_bold(draw, xy, text, f, fill, bold=1, anchor="la"):
    draw.text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=bold, stroke_fill=fill)


def base_canvas(seed=0):
    img = Image.new("RGB", (W, H), BG0)
    d = ImageDraw.Draw(img)
    # 세로 그라데이션
    for y in range(H):
        k = y / H
        r = int(BG1[0] + (BG0[0] - BG1[0]) * k)
        g = int(BG1[1] + (BG0[1] - BG1[1]) * k)
        b = int(BG1[2] + (BG0[2] - BG1[2]) * k)
        d.line([(0, y), (W, y)], fill=(r, g, b))
    # 옅은 청록 글로우
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([760, 90, 1180, 510], fill=(90, 215, 234, 26))
    gd.ellipse([860, 190, 1080, 410], fill=(184, 115, 51, 30))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
    d = ImageDraw.Draw(img)
    return img, d


def valve_motif(d, cx=965, cy=315, r=150):
    # 배관
    d.rounded_rectangle([cx - 18, 0, cx + 18, H], radius=6, fill=COPPER)
    d.rectangle([cx - 10, 0, cx - 4, H], fill=(226, 168, 100))
    d.rounded_rectangle([cx - 32, 70, cx + 32, 92], radius=6, fill=(150, 95, 45))
    d.rounded_rectangle([cx - 32, 546, cx + 32, 568], radius=6, fill=(150, 95, 45))
    # 바퀴
    d.ellipse([cx - r - 16, cy - r - 16, cx + r + 16, cy + r + 16], fill=(7, 12, 21))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=VALVE, width=26)
    d.ellipse([cx - r + 28, cy - r + 28, cx + r - 28, cy + r - 28], outline=(247, 185, 178), width=2)
    for k in range(3):
        a = math.radians(-90 + k * 120)
        d.line([(cx, cy), (cx + math.cos(a) * (r - 20), cy + math.sin(a) * (r - 20))], fill=(214, 100, 90), width=18)
    d.polygon([(cx, cy - r - 14), (cx - 16, cy - r + 14), (cx + 16, cy - r + 14)], fill=(255, 243, 220))
    d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], fill=(217, 163, 95))
    d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=(59, 42, 28))
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(243, 210, 162))
    # 물방울
    for i, (dx, dy, rr) in enumerate([(-12, 592, 7), (10, 606, 5), (-4, 612, 4)]):
        d.ellipse([cx + dx - rr, dy - rr, cx + dx + rr, dy + rr], fill=WATER)


def make_og(path, kicker, title, sub, badge=None):
    img, d = base_canvas()
    valve_motif(d)
    # 좌측 어둠 그라데이션 패널
    d.rectangle([0, 0, 760, H], fill=None)
    # 상단 브랜드
    d.ellipse([56, 48, 84, 76], outline=VALVE, width=6)
    d.ellipse([64, 56, 76, 68], fill=COPPER)
    draw_bold(d, (96, 46), "문 앞의 1위", font(30), PAPER, 1)
    d.text((96, 88), kicker, font=font(19, mono=True), fill=MUT)
    # 제목
    fsize = 62 if len(title) <= 26 else (52 if len(title) <= 40 else 44)
    f = font(fsize)
    lines = wrap(d, title, f, 660, max_lines=3)
    y = 190
    for ln in lines:
        draw_bold(d, (56, y), ln, f, PAPER, 2)
        y += int(fsize * 1.22)
    # 배지 (분류)
    if badge:
        bw = int(d.textlength(badge, font=font(26))) + 34
        d.rounded_rectangle([56, y + 16, 56 + bw, y + 62], radius=23, fill=TEAL)
        draw_bold(d, (73, y + 25), badge, font(26), (255, 255, 255), 1)
        y += 62 - 16
    # 부제
    f2 = font(24)
    yy = max(y + 26, 470)
    for ln in wrap(d, sub, f2, 650, max_lines=2):
        d.text((56, yy), ln, font=f2, fill=MUT)
        yy += 34
    # 하단 출처
    d.line([(56, 566), (700, 566)], fill=(60, 78, 102), width=2)
    d.text((56, 580), "출처: GenRank.com · 2026-12-27 주 · 방법론 v7.3", font=font(19, mono=True), fill=GOLD)
    img.save(path, "PNG", optimize=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    snap = json.load(open(SNAP, encoding="utf-8"))
    m = snap["meta"]
    week = m["week_label"]
    v = snap["verdict"]
    src = f"출처: GenRank.com · {m['week_start']} 주 · 방법론 v{m['methodology_version']}"

    make_og(os.path.join(OUT, "home.png"), f"{week} · {src}",
            f"홈서비스 {v['home_total']}곳 중 {v['app_first']}곳, 1위가 기사님이 아니라 앱",
            "밤 10시 반 싱크대 밑. 밸브를 잠그면 AI가 1위로 부른 곳이 열린다.")
    for f in snap["fields"]:
        top = f["top5"][0]
        make_og(os.path.join(OUT, f"field-{f['id']}.png"), f"{week} · {f['name_ko']} · {src}",
                f"{f['label']} 1위 {top['name']} — {top['cls_short']} {top['score']:.1f}점",
                f"AI 6곳의 답변 원문과 지역 되묻기 증거 · 4주 득표 · GenRank.com {week}",
                badge=top["cls_short"])
    for c in snap["categories"]:
        top = c["top5"][0]
        make_og(os.path.join(OUT, f"category-{c['key']}.png"), f"홈서비스 24곳 · {week} · {src}",
                f"{c['name_ko']} 1위 {top['name']}",
                f"{top['cls_short']} {top['score']:.1f}점 · 2위 {c['top5'][1]['name']} {c['top5'][1]['score']:.1f} · 질문 {c['questions']}개",
                badge=top["cls_short"])
    for f in snap["fields"]:
        for q in f["questions"]:
            make_og(os.path.join(OUT, f"q-{q['slug']}.png"), f"{f['name_ko']} 질문 · {week} · {src}",
                    q["text"], f"AI 6개 서비스 답변 · {f['label']} · 이름을 부른 곳 vs 지역을 되묻는 곳")
    make_og(os.path.join(OUT, "found.png"), f"발견 · {week} · {src}",
            f"이 서비스 아니면 모를 사실 7가지",
            f"홈서비스 24곳 중 {v['app_first']}곳 1위가 앱 · AI는 ‘어느 지역이세요?’라고 되묻는다")
    make_og(os.path.join(OUT, "design.png"), f"디자인 노트 · {src}",
            "밸브를 잠그면, 결과가 열린다",
            "270도 밸브 손잡이 · 물방울 정지 · 화면이 밝아지며 결과가 열린다 · 390×844")
    make_og(os.path.join(OUT, "how.png"), f"만든 방법 · {src}",
            "숫자는 GenRank.com에서, 분류만 우리가 붙였다",
            "API v2 주간 스냅샷 · 사람 판정 분류표 · 되묻기 자동 판정 · 주 1회 갱신")
    make_og(os.path.join(OUT, "checklist.png"), f"체크리스트 · {week} · {src}",
            "밤 10시 반, 물이 샐 때 순서대로",
            "밸브 잠그기 → 전원 빼기 → 관리실 · 보험 · 견적 2곳 · 영수증")
    files = sorted(os.listdir(OUT))
    print(f"wrote {len(files)} OG images → {OUT}")


if __name__ == "__main__":
    main()
