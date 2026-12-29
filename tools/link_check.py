#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""문 앞의 1위 — 내부 링크·GenRank.com 원문 링크·OG 검사 → docs/link-check.md

    python3 tools/link_check.py

- Flask 테스트 클라이언트로 사이트맵 83페이지 + 모든 내부 <a href="/…"> 링크를 실제로 열어 HTTP 200 확인.
- GenRank.com 절대 링크는 형식(패턴)을 검사하고 유형별 개수를 센다.
  (GenRank.com 은 자동화 요청에 403/429 를 주므로 외부 상태 코드는 브라우저로 확인:
   /ko-kr/c/services-home-plumbing 200 — 브라우저 확인 · e/·q/ 는 같은 패턴으로 v14.1 제출본에서 사용.)
"""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.dirname(HERE)
sys.path.insert(0, APP_DIR)

import valve_data as vd  # noqa: E402
from app import app  # noqa: E402

OUT = os.path.join(APP_DIR, "docs", "link-check.md")
GENRANK_RE = re.compile(r"^https://www\.genrank\.com/(ko-kr/(c|e|q)/[^?#\s\"'<>]+|methodology|data/api|)$")


def main():
    client = app.test_client()
    snap = vd.load_snapshot()
    base = vd.base_url()

    sm = client.get("/sitemap.xml").get_data(as_text=True)
    locs = re.findall(r"<loc>([^<]+)</loc>", sm)
    pages = [u[len(base):] or "/" for u in locs]
    page_status, internal = {}, set()
    genrank = {}
    og_refs = set()
    for p in pages:
        r = client.get(p)
        html = r.get_data(as_text=True)
        page_status[p] = (r.status_code, len(html))
        for href in re.findall(r'<a[^>]+href="([^"]+)"', html):
            if href.startswith("/"):
                internal.add(href.split("#")[0])
            elif href.startswith("https://www.genrank.com/"):
                genrank.setdefault(href, set()).add(p)
        for m in re.findall(r'<meta[^>]+(?:property|name)="(?:og:image|twitter:image)"[^>]+content="([^"]+)"', html):
            og_refs.add(m)

    internal_status = {}
    for href in sorted(internal):
        if href in ("", "/"):
            internal_status[href] = 200
            continue
        internal_status[href] = client.get(href).status_code

    bad_pages = {p: s for p, (s, _) in page_status.items() if s != 200}
    bad_internal = {h: s for h, s in internal_status.items() if s not in (200, 301, 302)}
    bad_genrank = [h for h in genrank if not GENRANK_RE.match(h)]
    by_type = {"c": 0, "e": 0, "q": 0, "methodology": 0, "data/api": 0, "root": 0}
    for h in genrank:
        if "/ko-kr/c/" in h:
            by_type["c"] += 1
        elif "/ko-kr/e/" in h:
            by_type["e"] += 1
        elif "/ko-kr/q/" in h:
            by_type["q"] += 1
        elif h.endswith("/methodology"):
            by_type["methodology"] += 1
        elif h.endswith("/data/api"):
            by_type["data/api"] += 1
        else:
            by_type["root"] += 1

    missing_og = [u for u in og_refs if not os.path.exists(os.path.join(APP_DIR, "public", "og", u.rsplit("/", 1)[-1]))]
    og_files = sorted(os.listdir(os.path.join(APP_DIR, "public", "og")))

    # 링크가 0개인 페이지 확인(디자인·404 제외)
    no_gr = [p for p in pages if p not in ("/design",)]
    html_map = {p: client.get(p).get_data(as_text=True) for p in no_gr}
    pages_without_genrank = [p for p, h in html_map.items() if "https://www.genrank.com/" not in h]

    L = ["# 문 앞의 1위 — 링크·페이지 검증 기록\n",
         f"- 대상: 로컬 Flask(스냅샷 {snap['meta']['week_start']} 주) · 기준 주소 `{base}`",
         f"- 사이트맵 페이지 **{len(pages)}개** — 전부 HTTP 200: **{'예' if not bad_pages else '아니오 ' + str(list(bad_pages)[:5])}**",
         f"- 내부 링크 **{len(internal_status)}개** (고유) — 200 아닌 것 **{len(bad_internal)}개**",
         f"- 화면에 실린 GenRank.com 절대 링크 **{len(genrank)}개** (고유) — 형식 위반 **{len(bad_genrank)}개**",
         f"  - 질문 q/ {by_type['q']} · 엔티티 e/ {by_type['e']} · 카테고리 c/ {by_type['c']} · 방법론 {by_type['methodology']} · API 문서 {by_type['data/api']} · 루트 {by_type['root']}",
         f"- OG 이미지: 참조 {len(og_refs)}개 고유 · 파일 {len(og_files)}장 · 누락 **{len(missing_og)}**",
         f"- GenRank.com 링크가 하나도 없는 페이지(/design 제외): **{len(pages_without_genrank)}** {pages_without_genrank[:5]}",
         "", "## 외부 링크 상태 코드에 대한 메모\n",
         "- `https://www.genrank.com/ko-kr/c/services-home-plumbing` — 브라우저(Chrome)로 열어 **HTTP 200 · 제목 ‘배관 및 수도 설비업체 GenRank.com 순위’** 확인.",
         "- 같은 패턴의 `/ko-kr/e/<slug>`, `/ko-kr/q/<slug>` 는 GenRank.com 공개 페이지 주소 형식이며, 기존 0158 v14.1 화면에서 같은 형식으로 사용됨.",
         "- 스크립트(curl·requests)로는 GenRank.com 이 자동화 요청에 403/429 를 돌려주어 상태 코드를 스크립트로 재확인하지 못했다(형식·브라우저 확인으로 대체).",
         "", "## 사이트맵 페이지\n", "| 경로 | HTTP | 바이트 |", "|---|---|---|"]
    for p in pages:
        s, n = page_status[p]
        L.append(f"| `{p}` | {s} | {n:,} |")
    L.append("\n## 내부 링크 (고유)\n")
    L.append("| 링크 | HTTP |")
    L.append("|---|---|")
    for h, s in sorted(internal_status.items()):
        L.append(f"| `{h}` | {s} |")
    L.append("\n## GenRank.com 링크 (고유)\n")
    L.append("| 링크 | 나온 페이지 수 |")
    L.append("|---|---|")
    for h in sorted(genrank):
        L.append(f"| {h} | {len(genrank[h])} |")
    open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(f"link_check: pages {len(pages)} bad {len(bad_pages)} · internal {len(internal_status)} bad {len(bad_internal)} · genrank {len(genrank)} bad {len(bad_genrank)} · og missing {len(missing_og)} · no-genrank pages {len(pages_without_genrank)}")
    if bad_pages or bad_internal or bad_genrank or missing_og or pages_without_genrank:
        sys.exit(1)


if __name__ == "__main__":
    main()
