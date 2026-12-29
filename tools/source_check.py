#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""문 앞의 1위 — SSR '자료 옆 출처·원문 링크' 자동 검사 → docs/source-check.md

    python3 tools/source_check.py

Flask 테스트 클라이언트로 83개 페이지 SSR HTML을 받아 검사한다. 하나라도 빠지면 FAIL(종료코드 1).
"""
from __future__ import annotations

import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.dirname(HERE)
sys.path.insert(0, APP_DIR)

import valve_data as vd  # noqa: E402
from app import app  # noqa: E402

OUT = os.path.join(APP_DIR, "docs", "source-check.md")


class Node:
    def __init__(self, tag, attrs=None, parent=None):
        self.tag = tag
        self.attrs = dict(attrs or [])
        self.parent = parent
        self.children = []
        self.text_parts = []

    @property
    def cls(self):
        return (self.attrs.get("class") or "").split()

    @property
    def id(self):
        return self.attrs.get("id") or ""

    def text(self, skip_script=True):
        out = []
        for ch in self.children:
            if isinstance(ch, str):
                out.append(ch)
            elif ch.tag not in ("script", "style") or not skip_script:
                out.append(ch.text(skip_script))
        return re.sub(r"\s+", " ", "".join(out)).strip()

    def iter(self):
        for ch in self.children:
            if isinstance(ch, Node):
                yield ch
                yield from ch.iter()

    def find_all(self, pred):
        return [n for n in self.iter() if pred(n)]

    def ancestors(self):
        p = self.parent
        while p is not None:
            yield p
            p = p.parent


VOID = {"meta", "link", "br", "hr", "img", "input", "area", "base", "col", "embed", "source", "track", "wbr"}


class DOMParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root")
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        cur = self.cur
        while cur is not None and cur.tag != tag:
            cur = cur.parent
        if cur is not None and cur.parent is not None:
            self.cur = cur.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def parse(html_text):
    p = DOMParser()
    p.feed(html_text)
    return p.root


def hidden_in_tree(n):
    for a in [n] + list(n.ancestors()):
        if "hidden" in a.attrs:
            return True
        st = (a.attrs.get("style") or "").replace(" ", "").lower()
        if "display:none" in st or "visibility:hidden" in st:
            return True
    return False


CASES = []


def check(name, cond, detail=""):
    CASES.append((name, bool(cond), detail))
    return bool(cond)


def meta_content(root, key, prop=False):
    attr = "property" if prop else "name"
    for m in root.find_all(lambda n: n.tag == "meta" and n.attrs.get(attr) == key):
        return m.attrs.get("content") or ""
    return ""


def links(root, pred=None):
    ls = root.find_all(lambda n: n.tag == "a" and n.attrs.get("href"))
    if pred:
        ls = [a for a in ls if pred(a.attrs["href"])]
    return ls


def main():
    snap = vd.load_snapshot()
    m = snap["meta"]
    week = m["week_label"]
    client = app.test_client()
    base = vd.base_url()

    def get(path):
        r = client.get(path)
        return r.status_code, r.get_data(as_text=True)

    # ---------- 0) 사이트맵·라우트 ----------
    st, sm = get("/sitemap.xml")
    locs = re.findall(r"<loc>([^<]+)</loc>", sm)
    expect_n = 1 + 4 + len(snap["fields"]) + len(snap["categories"]) + sum(len(f["questions"]) for f in snap["fields"])
    check("sitemap 200 · URL 수", st == 200 and len(locs) == expect_n, f"{len(locs)} / {expect_n}")
    check("sitemap 모든 URL 이 base 로 시작", all(u.startswith(base) for u in locs), base)

    pages = {}
    bad = []
    for u in locs:
        path = u[len(base):] or "/"
        code, html = get(path)
        pages[path] = (code, html)
        if code != 200:
            bad.append((path, code))
    check("사이트맵 83페이지 전부 HTTP 200", not bad, f"{len(locs)}개 · 실패 {bad[:5]}")

    # ---------- 1) 공통 SEO ----------
    titles, descs, canons, ogs = {}, {}, {}, {}
    for path, (code, html) in pages.items():
        root = parse(html)
        t = root.find_all(lambda n: n.tag == "title")
        title = t[0].text() if t else ""
        titles[path] = title
        descs[path] = meta_content(root, "description")
        can = root.find_all(lambda n: n.tag == "link" and n.attrs.get("rel") == "canonical")
        canons[path] = can[0].attrs.get("href") if can else ""
        ogs[path] = meta_content(root, "og:image", prop=True)
    check("모든 페이지 <title> 있음·고유", len(titles) == expect_n and len(set(titles.values())) == expect_n, f"고유 {len(set(titles.values()))}/{expect_n}")
    check("모든 페이지 meta description 있음", all(len(v) >= 30 for v in descs.values()), f"최소 {min(len(v) for v in descs.values())}자")
    check("모든 페이지 canonical = base+경로", all(canons[p] == base + p for p in pages), f"예: {canons.get('/')}")
    check("모든 페이지 고유 og:image", len(set(ogs.values())) == expect_n and all(o.startswith(base + "/og/") for o in ogs.values()), f"고유 {len(set(ogs.values()))}")
    og_files = {p: os.path.join(APP_DIR, "public", "og", o[len(base) + 4:]) for p, o in ogs.items()}
    missing_og = [p for p, f in og_files.items() if not os.path.exists(f)]
    check("og:image 파일 83장 실제 존재", not missing_og, f"없음 {missing_og[:3]}")

    # ---------- 2) 홈 ----------
    _, home = pages["/"]
    root = parse(home)
    check("홈: 밸브 인터랙션 요소(#valveWheel·#valveTap·#skipValve)",
          root.find_all(lambda n: n.id == "valveWheel") and root.find_all(lambda n: n.id == "valveTap") and root.find_all(lambda n: n.id == "skipValve"))
    check("홈: 밸브 손잡이 role=slider + aria-valuenow", any(n.attrs.get("role") == "slider" and "aria-valuenow" in n.attrs for n in root.iter()))
    check("홈: 첫 화면 문구 ‘밤 10시 반 · 싱크대 밑’ · ‘물이 샌다.’", "밤 10시 반 · 싱크대 밑" in home and "물이 샌다." in home)
    check("홈: 가로 넘침 방지 viewport meta", 'name="viewport"' in home and "width=device-width" in home)
    g_links = links(root, lambda h: h.startswith("https://www.genrank.com/"))
    check("홈: GenRank.com 절대 링크 ≥ 35개", len(g_links) >= 35, f"{len(g_links)}개")
    check("홈: GenRank 링크 숨김(display:none·hidden) 없음", all(not hidden_in_tree(a) for a in g_links))
    check("홈: 카테고리(/ko-kr/c/) 링크", any("/ko-kr/c/services-home-plumbing" in a.attrs["href"] for a in g_links))
    check("홈: 엔티티(/ko-kr/e/) 링크 — 숨고·미소·하수구의 제왕",
          all(any(f"/ko-kr/e/{x}" in a.attrs["href"] for a in g_links) for x in ["%EC%88%A8%EA%B3%A0", "%EB%AF%B8%EC%86%8C", "%ED%95%98%EC%88%98%EA%B5%AC%EC%9D%98-%EC%A0%9C%EC%99%95"]))
    check("홈: 질문(/ko-kr/q/) 원문 링크", any("/ko-kr/q/home-plumbing-best-drain-unblocking" in a.attrs["href"] for a in g_links))
    check("홈: 방법론 링크", any(a.attrs["href"] == "https://www.genrank.com/methodology" for a in g_links))
    src_lines = root.find_all(lambda n: "src-line" in n.cls)
    check("홈: .src-line 5개 이상 (순위·발견·득표·카운트다운·24곳)", len(src_lines) >= 5, f"{len(src_lines)}개")
    check("홈: 모든 .src-line 이 ‘출처: GenRank.com’ 으로 시작", all(n.text().startswith("출처: GenRank.com") for n in src_lines),
          "; ".join(n.text()[:28] for n in src_lines[:2]))
    check("홈: 모든 .src-line 에 GenRank 링크 있음", all(links(n, lambda h: "genrank.com" in h) for n in src_lines))
    check("홈: 측정 주 문구", week in home and m["methodology_version"] in home)
    rows = root.find_all(lambda n: "rank-row" in n.cls)
    check("홈: 배관 1~5위 행 5개", len(rows) == 5, f"{len(rows)}")
    check("홈: 각 순위 행에 GenRank 원문 링크 + 분류 배지",
          all(links(r, lambda h: "/ko-kr/e/" in h) and r.find_all(lambda n: "badge" in n.cls) for r in rows))
    check("홈: 1위 숨고·2위 미소·3위 하수구의 제왕", [r.find_all(lambda n: "rank-name" in n.cls)[0].text().replace("↗", "").strip() for r in rows[:3]] == ["숨고", "미소", "하수구의 제왕"])
    check("홈: 앱 배지 2개 (숨고·미소) · 현장 업체 배지 3개", sum(1 for r in rows if r.find_all(lambda n: "b-app" in n.cls)) == 2 and sum(1 for r in rows if r.find_all(lambda n: "b-local" in n.cls)) == 3)
    home_text = root.text()
    check("홈: 발견 카드 ‘AI는 기사를 부르기 전에 동네를 묻는다’ + 8/8 · 7/8", "기사를 부르기 전에 동네를 묻는다" in home_text and "8 / 8" in home_text and "7 / 8" in home_text)
    check("홈: 답변 원문 인용(어느 지역이세요) + 질문 페이지 링크", "어느 지역이세요?" in home and any(a.attrs["href"].startswith("/q/") for a in links(root)))
    check("홈: 4주 득표 표 (답변 192편 중 숨고 52편)", "답변 192편 중" in home and "숨고" in home)
    check("홈: 분야 칩 8개 (<a href=/field/…>)", len(root.find_all(lambda n: "chip" in n.cls)) == 8 and all(a.attrs["href"].startswith("/field/") for a in root.find_all(lambda n: "chip" in n.cls)))
    acts = root.find_all(lambda n: "act" in n.cls)
    check("홈: 바로 할 일 3개 (현장 업체 원문·.ics·체크리스트)", len(acts) >= 3 and any("/ics/75.ics" in a.attrs.get("href", "") for a in acts) and any("/checklist" in a.attrs.get("href", "") for a in acts) and any("/ko-kr/e/" in a.attrs.get("href", "") or "/ko-kr/c/" in a.attrs.get("href", "") for a in acts))
    check("홈: 24곳 목록 24행 · 1위 앱 10행", len(root.find_all(lambda n: "cat24-row" in n.cls)) == 24 and sum(1 for n in root.find_all(lambda n: "cat24-row" in n.cls) if "is-app" in n.cls) == 10)
    check("홈: 24곳 각 행에 카테고리 내부 링크 + GenRank 엔티티 링크", all(links(r, lambda h: h.startswith("/category/")) and links(r, lambda h: "/ko-kr/e/" in h) for r in root.find_all(lambda n: "cat24-row" in n.cls)))
    check("홈: 카운트다운 ‘2027-01-03’ · ‘7.5’ · D-day", "2027-01-03" in home and "방법론 7.5" in home and re.search(r"D-\d+|D-DAY", home))
    check("홈: 124개 중 90개 · 헤어 스타일링 근거", "124개" in home and "90개" in home)
    ext_assets = (re.search(r'<script[^>]+src="https?://', home) or re.search(r'<link[^>]+rel="stylesheet"[^>]+href="https?://', home) or re.search(r'<img[^>]+src="https?://', home))
    check("홈: 외부 CDN·웹폰트·외부 이미지 0개", not ext_assets)

    # ---------- 3) 분야 페이지 8 ----------
    for f in snap["fields"]:
        p = f"/field/{f['id']}"
        code, html = pages.get(p, (0, ""))
        r = parse(html)
        ok = (code == 200 and f["name_ko"] in html and len(r.find_all(lambda n: "rank-row" in n.cls)) == 5
              and len(r.find_all(lambda n: "src-line" in n.cls)) >= 4
              and all(links(n, lambda h: "genrank.com" in h) for n in r.find_all(lambda n: "src-line" in n.cls))
              and any(a.attrs["href"].startswith("/q/") for a in links(r))
              and "어느 지역" in html)
        check(f"분야 /field/{f['id']}: 5행·src-line 4+·질문 링크·되묻기 문장", ok)
        gl = links(r, lambda h: h.startswith("https://www.genrank.com/"))
        check(f"분야 /field/{f['id']}: GenRank 링크 숨김 없음 ({len(gl)}개)", all(not hidden_in_tree(a) for a in gl))

    # ---------- 4) 카테고리 24 ----------
    for c in snap["categories"]:
        p = f"/category/{c['key']}"
        code, html = pages.get(p, (0, ""))
        r = parse(html)
        ok = (code == 200 and c["name_ko"] in html and len(r.find_all(lambda n: "rank-row" in n.cls)) == 10
              and any(f"/ko-kr/c/{c['key']}" in a.attrs["href"] for a in links(r, lambda h: "genrank.com" in h))
              and all(links(n, lambda h: "genrank.com" in h) for n in r.find_all(lambda n: "src-line" in n.cls)))
        check(f"카테고리 /category/{c['key']}: 10행·원문 링크", ok)
    # 카테고리 첫 측정/변동 문구
    _, hc = pages["/category/services-home-security"]
    check("카테고리 변동 문구: 홈시큐리티 1위 교체(에스원→ADT캡스)", "에스원" in hc and "ADT캡스" in hc and "바뀌었습니다" in hc)

    # ---------- 5) 질문 46 ----------
    q_ok, q_empty = 0, 0
    for f in snap["fields"]:
        for q in f["questions"]:
            p = f"/q/{q['slug']}"
            code, html = pages.get(p, (0, ""))
            r = parse(html)
            gq = any(f"/ko-kr/q/{q['slug']}" in a.attrs["href"] for a in links(r, lambda h: "genrank.com" in h))
            if q["measured"]:
                ok = code == 200 and len(r.find_all(lambda n: "q-card" in n.cls)) == 6 and gq and len(r.find_all(lambda n: "src-line" in n.cls)) >= 1
                q_ok += 1 if ok else 0
                if not ok:
                    check(f"질문 /q/{q['slug']}", False)
            else:
                ok = code == 200 and "응답이 비어 있습니다" in html and gq
                q_empty += 1 if ok else 0
                if not ok:
                    check(f"질문(빈 응답) /q/{q['slug']}", False)
    check(f"질문 {q_ok}개: 6개 서비스 카드 + GenRank 질문 원문 링크", q_ok == m["questions_measured"], f"{q_ok}/{m['questions_measured']}")
    check(f"빈 응답 질문 {q_empty}개: 빈 결과 안내 카드", q_empty == m["questions_active"] - m["questions_measured"], f"{q_empty}")

    # ---------- 6) /found /design /how /checklist ----------
    for path, must, glink in [
        ("/found", ["이 서비스 아니면 모를 사실", "24곳", "10곳", "27/45", "28/45", "2027-01-03", "7.5", "124개", "90개", "방법론 7.5"], True),
        ("/design", ["밸브를 잠그면", "270", "한 번 눌러 잠그기", "prefers-reduced-motion", "display:none"], False),
        ("/how", ["GenRank.com API v2", "분류표", "status: active", "weekly_refresh.py", "/api/v2", "한계"], True),
        ("/checklist", ["밤 10시 반", "밸브", "영수증", "관리실"], True),
    ]:
        code, html = pages.get(path, (0, ""))
        r = parse(html)
        miss = [x for x in must if x not in html]
        check(f"{path}: 핵심 문구 {len(must)}개", code == 200 and not miss, f"빠짐 {miss}")
        if glink:
            check(f"{path}: 출처 GenRank.com 링크", bool(links(r, lambda h: "genrank.com" in h)))
    _, hf = pages["/found"]
    check("/found: 발견 7개 섹션 모두 .src-line", len([n for n in parse(hf).find_all(lambda n: "src-line" in n.cls)]) >= 7)
    check("/found: 되묻기 표 8개 분야 행", hf.count("<tr><td><a href=\"/field/") == 8)

    # ---------- 7) .ics / robots / healthz ----------
    code, ics = get("/ics/75.ics")
    check("ICS: VCALENDAR·20270103·VALID", code == 200 and "BEGIN:VCALENDAR" in ics and "DTSTART:20270103T010000Z" in ics and "VALARM" in ics and ics.rstrip().endswith("END:VCALENDAR"))
    code, rb = get("/robots.txt")
    check("robots.txt: Sitemap", code == 200 and f"Sitemap: {base}/sitemap.xml" in rb)
    code, hz = get("/healthz")
    check("healthz: ok + week", code == 200 and '"ok":true' in hz.replace(" ", ""), hz[:80])
    code, nf = get("/definitely-not-a-page")
    check("404 안내 페이지", code == 404 and "그 주소에는 없습니다" in nf)

    # ---------- 8) 키·비밀값 흔적 ----------
    secret_hits = []
    for base_dir in [APP_DIR]:
        for dirpath, dirs, files in os.walk(base_dir):
            dirs[:] = [d for d in dirs if d not in (".git", ".run", "__pycache__", "raw", "node_modules", "og")]
            for fn in files:
                if fn.endswith((".py", ".html", ".css", ".js", ".md", ".json", ".yml", ".yaml", ".txt", ".svg")):
                    fp = os.path.join(dirpath, fn)
                    try:
                        t = open(fp, encoding="utf-8", errors="ignore").read()
                    except Exception:
                        continue
                    if re.search(r"grk_[A-Za-z0-9]", t) or re.search(r"GENRANK_API_KEY\s*=\s*['\"][A-Za-z0-9_-]{16,}", t):
                        secret_hits.append(os.path.relpath(fp, APP_DIR))
    check("소스·문서·데이터에 키 값/grk_ 토큰 0건", not secret_hits, str(secret_hits[:5]))

    # ---------- 결과 ----------
    npass = sum(1 for _, ok, _ in CASES if ok)
    nfail = len(CASES) - npass
    lines = ["# 문 앞의 1위 — source_check 결과\n",
             f"- 검사: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M')} KST · 대상 스냅샷 {m['week_start']} 주(v{m['methodology_version']})",
             f"- 대상: 사이트맵 {len(locs)}페이지 SSR HTML · 홈 · 분야 8 · 카테고리 24 · 질문 46 · /found /design /how /checklist · /ics /robots /healthz /404",
             f"- 결과: **{npass} / {len(CASES)} PASS**" + (" — **ALL PASS**" if nfail == 0 else f" — FAIL {nfail}"),
             "", "| # | 케이스 | 결과 | 비고 |", "|---|---|---|---|"]
    for i, (name, ok, detail) in enumerate(CASES, 1):
        lines.append(f"| {i} | {name} | {'PASS' if ok else 'FAIL'} | {str(detail).replace('|', '/')} |")
    open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"source_check: {npass}/{len(CASES)} PASS", "— ALL PASS" if nfail == 0 else "— FAIL")
    if nfail:
        for name, ok, detail in CASES:
            if not ok:
                print("  FAIL:", name, "|", detail)
        sys.exit(1)


if __name__ == "__main__":
    main()
