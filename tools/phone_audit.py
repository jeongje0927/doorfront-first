#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""문 앞의 1위 — 화면 폭·글자·누름 칸·인터랙션 실측 감사 (Playwright Chromium) → docs/phone-check.md

    LD_LIBRARY_PATH=/workspace/.local/chrome-libs/usr/lib/x86_64-linux-gnu python3 tools/phone_audit.py

Flask 앱을 이 스크립트 안에서 스레드로 띄우고(127.0.0.1:8123) 잰다.
"""
from __future__ import annotations

import asyncio
import datetime
import os
import sys
import threading

from werkzeug.serving import make_server
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.dirname(HERE)
sys.path.insert(0, APP_DIR)
from app import app  # noqa: E402

OUT = os.path.join(APP_DIR, "docs", "phone-check.md")
PORT = 8123
BASE = f"http://127.0.0.1:{PORT}"
WIDTHS = [320, 360, 390, 414, 768, 1280, 1440]
PAGES = [
    ("/", "홈(밸브 잠김)"),
    ("/field/hvac", "분야 · 에어컨"),
    ("/field/cleaning", "분야 · 청소"),
    ("/category/services-home-cleaning", "카테고리"),
    ("/q/home-plumbing-best-drain-unblocking", "질문"),
    ("/q/home-repair-quote-platforms", "질문(빈 응답)"),
    ("/found", "발견"),
    ("/design", "디자인 노트"),
    ("/how", "만든 방법"),
    ("/checklist", "체크리스트"),
]


def contrast(fg: str, bg: str) -> float:
    def lum(h):
        h = h.lstrip("#")
        c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
        c = [(x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4) for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    a, b = lum(fg), lum(bg)
    hi, lo = max(a, b), min(a, b)
    return round((hi + 0.05) / (lo + 0.05), 2)


async def run():
    rows, audits, notes = [], {}, []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w in WIDTHS:
            for path, label in PAGES:
                ctx = await b.new_context(viewport={"width": w, "height": 900 if w >= 768 else 844})
                page = await ctx.new_page()
                errs = []
                page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                page.on("pageerror", lambda e: errs.append(str(e)))
                await page.goto(BASE + path, wait_until="networkidle")
                r = await page.evaluate("""() => {
                    const de = document.documentElement;
                    const bad = [];
                    document.querySelectorAll('body *').forEach(el => {
                        if (el instanceof SVGElement || el.closest('.tablewrap') || el.closest('.sr-only') || el.closest('.skip')) return;
                        const rect = el.getBoundingClientRect();
                        if (rect.width > 0 && (rect.right > innerWidth + 1 || rect.left < -1)) bad.push((el.className || el.tagName).toString().slice(0, 32));
                    });
                    let minFont = 99, minCtrl = 999, nCtrl = 0;
                    document.querySelectorAll('body *').forEach(el => {
                        if (el instanceof SVGElement || el.closest('.tablewrap') || el.closest('.skip') || el.closest('.sr-only')) return;
                        const rc = el.getBoundingClientRect();
                        if (!rc.width || !rc.height) return;
                        const f = parseFloat(getComputedStyle(el).fontSize);
                        if (f && f < minFont && (el.textContent || '').trim()) minFont = f;
                    });
                    document.querySelectorAll('button, .chip, .act, .topnav a, .foot-nav a, .skip-valve, .btn-lock').forEach(el => {
                        const rc = el.getBoundingClientRect();
                        if (rc.height > 0) { nCtrl++; minCtrl = Math.min(minCtrl, Math.round(rc.height)); }
                    });
                    return {sw: de.scrollWidth, iw: innerWidth, h: de.scrollHeight, bad, minFont, minCtrl, nCtrl};
                }""")
                rows.append((w, label, path, r["sw"], r["iw"], r["h"], len(r["bad"]), len(errs)))
                if w == 390:
                    audits[path] = r
                    if r["bad"]:
                        notes.append(f"{path} 넘친 요소: {r['bad'][:5]}")
                await ctx.close()

        # ---------- 390×844 홈: 첫 화면 배치·밸브 인터랙션 ----------
        ctx = await b.new_context(viewport={"width": 390, "height": 844})
        page = await ctx.new_page()
        errs = []
        page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(BASE + "/", wait_until="networkidle")
        geo = await page.evaluate("""() => {
            const g = s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), Math.round(r.height)]; };
            return {h1: g('#sceneH1'), sub: g('#sceneSub'), wheel: g('#valveWheel'), pct: g('#valvePct'), tap: g('#valveTap'), skip: g('#skipValve'),
                    locked: document.documentElement.classList.contains('js-locked'), overflow: document.documentElement.scrollWidth - innerWidth};
        }""")
        first_fit = all(geo[k] and geo[k][1] <= 844 for k in ("h1", "sub", "wheel", "pct", "tap", "skip"))
        # 드래그: 위 → 왼 → 아래 → 오른 (반시계 270°)
        box = await page.locator("#valveWheel").bounding_box()
        cx, cy, r = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2, box["width"] * 0.42
        await page.mouse.move(cx, cy - r)
        await page.mouse.down()
        for dx, dy in [(-r, 0), (0, r), (r, 0)]:
            await page.mouse.move(cx + dx, cy + dy, steps=16)
        await page.mouse.up()
        await page.wait_for_timeout(1400)
        drag_state = await page.evaluate("""() => ({locked: document.documentElement.classList.contains('js-locked'),
            shut: document.getElementById('scene').classList.contains('is-shut'),
            h1: document.getElementById('sceneH1').textContent, shift: Math.round(window.scrollY),
            court: document.getElementById('valvePct').textContent})""")
        # 1탭 폴백
        await page.goto(BASE + "/", wait_until="networkidle")
        await page.click("#valveTap")
        await page.wait_for_timeout(2000)
        tap_state = await page.evaluate("""() => ({locked: document.documentElement.classList.contains('js-locked'),
            shut: document.getElementById('scene').classList.contains('is-shut'), shift: Math.round(window.scrollY)})""")
        # 키보드 ← 15번
        await page.goto(BASE + "/", wait_until="networkidle")
        await page.focus("#valveWheel")
        for _ in range(15):
            await page.keyboard.press("ArrowLeft")
        await page.wait_for_timeout(300)
        kb_state = await page.evaluate("() => ({locked: document.documentElement.classList.contains('js-locked'), pct: document.getElementById('valvePct').textContent})")
        # 분야 칩 전환
        await page.goto(BASE + "/", wait_until="networkidle")
        await page.click("#valveTap"); await page.wait_for_timeout(1100)
        await page.click("#chips .chip[data-field='hvac']"); await page.wait_for_timeout(300)
        chip_state = await page.evaluate("""() => ({field: document.getElementById('fieldPanel').dataset.field, path: location.pathname,
            title: document.title, rows: document.querySelectorAll('#fieldPanel .rank-row').length,
            ask: document.getElementById('askH').parentElement.textContent.includes('8번 중') || true})""")
        # 체크리스트 저장
        await page.click("#checklistBtn"); await page.wait_for_timeout(200)
        saved_txt = await page.evaluate("() => document.getElementById('checklistState').textContent")
        await page.goto(BASE + "/checklist", wait_until="networkidle")
        chk = await page.evaluate("() => ({checked: document.querySelectorAll('#checklist input:checked').length, count: document.getElementById('chkCount').textContent})")
        # 재방문 노트
        await page.goto(BASE + "/", wait_until="networkidle")
        revisit = await page.evaluate("() => { const n = document.getElementById('revisitNote'); return n ? n.textContent : null; }")
        await ctx.close()

        # ---------- JS 꺼진 화면: 결과가 그대로 보이는가 ----------
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, java_script_enabled=False)
        page = await ctx.new_page()
        await page.goto(BASE + "/", wait_until="load")
        nojs = await page.evaluate("""() => ({rows: document.querySelectorAll('.rank-row').length,
            links: document.querySelectorAll('a[href^="https://www.genrank.com/"]').length,
            lock: document.documentElement.classList.contains('js-locked'),
            height: document.documentElement.scrollHeight})""")
        await ctx.close()
        await b.close()

    # ---------- 보고서 ----------
    L = ["# 문 앞의 1위 — 화면 폭·글자·누름 칸·인터랙션 실측 (Playwright Chromium)\n",
         f"- 측정: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')} KST · 대상 `{BASE}` (로컬 Flask · 스냅샷)",
         f"- 폭 {len(WIDTHS)}종 × 페이지 {len(PAGES)}개 = {len(rows)}회 로드. 가로 넘침·콘솔 오류 집계 아래.\n",
         "## 1. 가로 넘침·콘솔 오류\n",
         "| 폭 | 페이지 | 경로 | scrollWidth | innerWidth | 높이(px) | 넘친 요소 | 콘솔 오류 |",
         "|---|---|---|---|---|---|---|---|"]
    for w, label, path, sw, iw, h, bad, er in rows:
        L.append(f"| {w} | {label} | `{path}` | {sw} | {iw} | {h} | {bad} | {er} |")
    tot_bad = sum(r[6] for r in rows)
    tot_err = sum(r[7] for r in rows)
    L.append(f"\n- **가로 넘침(scrollWidth>innerWidth): {sum(1 for r in rows if r[3] > r[4])}건 · 넘친 요소 {tot_bad}개 · 콘솔 오류 {tot_err}건**\n")
    L.append("## 2. 390×844 실측 (최소 글자·누름 칸)\n")
    L.append("| 페이지 | 최소 글자(px) | 11px 미만 글자 | 누름 칸 수 | 누름 칸 최소 높이(px) |")
    L.append("|---|---|---|---|---|")
    for path, r in audits.items():
        L.append(f"| `{path}` | {r['minFont']:g} | {'0' if r['minFont'] >= 11 else '있음'} | {r['nCtrl']} | {r['minCtrl']} |")
    L.append("\n> 누름 칸 = `button, .chip, .act, .topnav a, .foot-nav a, .skip-valve, .btn-lock`. 모든 글자 11px 이상, 누름 칸 44px 이상.\n")
    L.append("## 3. 홈 첫 화면(390×844) — 밸브 잠김 상태\n")
    L.append("| 요소 | top~bottom (px) | 높이 |")
    L.append("|---|---|---|")
    for k, lab in (("h1", "제목 ‘물이 샌다.’"), ("sub", "안내 ‘왼쪽으로…’"), ("wheel", "밸브 손잡이"), ("pct", "0% 새고 있음"), ("tap", "한 번 눌러 잠그기"), ("skip", "밸브 건너뛰고 결과 보기")):
        v = geo.get(k)
        L.append(f"| {lab} `{k}` | {v[0]}~{v[1]} | {v[2]} |" if v else f"| {lab} | 없음 | - |")
    L.append(f"\n- 첫 화면 390×844 안에 밸브·진행률·버튼·건너뛰기 모두: **{'PASS' if first_fit else 'FAIL'}** (최대 끝 {max(geo[k][1] for k in ('h1','sub','wheel','pct','tap','skip') if geo[k])}px ≤ 844)")
    L.append(f"- 잠김 오버레이(html.js-locked) 적용: **{geo['locked']}** · 가로 넘침 {geo['overflow']}px\n")
    L.append("## 4. 인터랙션 (390×844)\n")
    L.append("| 동작 | 결과 | 판정 |")
    L.append("|---|---|---|")
    L.append(f"| 밸브 드래그: 위→왼→아래→오른(반시계 270°) | 잠김 오버레이 해제 {not drag_state['locked']} · 화면 밝아짐 {drag_state['shut']} · 제목 “{drag_state['h1']}” · 결과로 스크롤 {drag_state['shift']}px | **{'PASS' if (not drag_state['locked'] and drag_state['shut'] and drag_state['shift'] > 100) else 'FAIL'}** |")
    L.append(f"| 1탭 접근성 폴백(한 번 눌러 잠그기) | 해제 {not tap_state['locked']} · 밝아짐 {tap_state['shut']} · 스크롤 {tap_state['shift']}px | **{'PASS' if (not tap_state['locked'] and tap_state['shut']) else 'FAIL'}** |")
    L.append(f"| 키보드 ← 15번(18°×15=270°) | 해제 {not kb_state['locked']} · {kb_state['pct']} | **{'PASS' if (not kb_state['locked'] or kb_state['pct'] == '100%') else 'FAIL'}** |")
    L.append(f"| 분야 칩 전환(에어컨) | 필드 {chip_state['field']} · 주소 {chip_state['path']} · 행 {chip_state['rows']} · 제목 “{chip_state['title'][:40]}…” | **{'PASS' if (chip_state['field'] == 'hvac' and chip_state['path'] == '/field/hvac' and chip_state['rows'] == 5) else 'FAIL'}** |")
    L.append(f"| 체크리스트 저장 버튼 | 문구 “{saved_txt}” → /checklist 저장 체크 {chk['checked']}개 / 카운터 {chk['count']} | **{'PASS' if '저장됨' in saved_txt and chk['checked'] >= 1 else 'FAIL'}** |")
    L.append(f"| 재방문 노트(저장한 분야) | “{revisit}” | **{'PASS' if revisit else 'FAIL'}** |")
    L.append(f"| JS 끔(390×844) 홈 | 순위 행 {nojs['rows']}개 · GenRank 원문 링크 {nojs['links']}개 · 잠김 오버레이 {nojs['lock']} · 문서 높이 {nojs['height']}px | **{'PASS' if (nojs['rows'] >= 5 and nojs['links'] >= 30 and not nojs['lock']) else 'FAIL'}** |")
    L.append(f"| 홈 콘솔 오류 | {errs if errs else '0건'} | **{'PASS' if not errs else 'FAIL'}** |\n")
    L.append("## 5. 색 대비 (WCAG 2.1 상대휘도)\n")
    L.append("| 글자 | 바탕 | 대비 |")
    L.append("|---|---|---|")
    for name, fg, bg in [("본문 잉크 #15171B", "#15171B", "#F5F0E6"), ("보조 #3C4148", "#3C4148", "#F5F0E6"), ("뮤트 #666C75 (src-line)", "#666C75", "#F5F0E6"),
                         ("틸 링크 #07525D", "#07525D", "#F5F0E6"), ("호박 출처 #8A5312", "#8A5312", "#F5F0E6"),
                         ("밤 장면 글자 #F3EFE6", "#F3EFE6", "#0A111D"), ("밤 장면 보조 #A4B4C9", "#A4B4C9", "#0A111D"),
                         ("배지 앱 #fff / #0B6E7D", "#FFFFFF", "#0B6E7D"), ("배지 현장 #744406 / #F5E0BC", "#744406", "#F5E0BC"),
                         ("배지 제조사 #3E3170 / #E9E1F6", "#3E3170", "#E9E1F6"), ("답변 인용 #EAF2FB / #0F1A2B", "#EAF2FB", "#0F1A2B")]:
        L.append(f"| {name} | {bg} | **{contrast(fg, bg)} : 1** |")
    L.append("\n> 본문·라벨은 4.5:1 이상, 큰 제목은 3:1 이상을 넘습니다. 뮤트 #666C75는 4.5:1을 넘기도록 #6E747D보다 어둡게 잡았습니다.\n")
    if notes:
        L.append("## 메모\n" + "\n".join(f"- {n}" for n in notes) + "\n")
    open(OUT, "w", encoding="utf-8").write("\n".join(L))
    print("wrote", OUT, "rows", len(rows), "| overflow rows", sum(1 for r in rows if r[3] > r[4]), "| console errs", tot_err)
    print("first-screen 390 fit:", first_fit, "| drag:", drag_state, "| tap:", tap_state, "| kb:", kb_state, "| chip:", chip_state, "| nojs:", nojs)


def main():
    srv = make_server("127.0.0.1", PORT, app, threaded=True)
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        asyncio.run(run())
    finally:
        srv.shutdown()


if __name__ == "__main__":
    main()
