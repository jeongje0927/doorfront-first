# -*- coding: utf-8 -*-
"""문 앞의 1위 — 서버 렌더 HTML (Flask 응답). 외부 CDN·폰트 의존 없음.

모든 자료 덩어리 옆에 「출처: GenRank.com · 측정 주 · 원문 링크」를 붙인다.
GenRank.com 링크는 정적 SSR <a href="https://www.genrank.com/..."> 로만 배치하고 CSS 로 숨기지 않는다.
"""
from __future__ import annotations

import html
import json

from valve_data import (base_url, dday_label, delta_label, field_hook, genrank_c_url, genrank_entity_url,
                        genrank_q_url, gpt_and_naver, first_question_with_quote, short_entity_names,
                        short_surface, days_until)
from valve_classify import LABELS


def e(s) -> str:
    return html.escape(str(s if s is not None else ""), quote=True)


def badge(code: str, long: bool = False) -> str:
    lab = LABELS.get(code, LABELS["hold"])
    txt = lab["long"] if long else lab["short"]
    return f'<span class="badge b-{lab["tone"]}">{e(txt)}</span>'


def jsonld(obj) -> str:
    if not obj:
        return ""
    return ('<script type="application/ld+json">'
            + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>")


def page(snap: dict, *, title: str, desc: str, path: str, og: str, body: str,
         body_class: str = "", lock: bool = False, init_field: str = "plumbing",
         json_ld=None, field_json: str = "") -> str:
    base = base_url()
    ver = (snap["meta"].get("built_at") or "")[:10].replace("-", "")
    canonical = f"{base}{path}"
    og_url = f"{base}/og/{og}.png"
    head_lock = ""
    if lock:
        head_lock = ("<script>document.documentElement.classList.remove('no-js');"
                     "try{document.documentElement.classList.add('js-locked')}catch(e){}</script>")
    else:
        head_lock = "<script>document.documentElement.classList.remove('no-js')</script>"
    data_script = ""
    if field_json:
        data_script = f'<script id="field-data" type="application/json">{field_json}</script>'
    return f"""<!doctype html>
<html lang="ko" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(canonical)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="문 앞의 1위">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(canonical)}">
<meta property="og:image" content="{e(og_url)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{e(og_url)}">
<meta name="theme-color" content="#0A111D">
<link rel="icon" href="/static/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/static/valve.css?v={ver}">
{head_lock}
{jsonld(json_ld)}
</head>
<body class="{e(body_class)}" data-field="{e(init_field)}" data-base="{e(base)}">
<a class="skip" href="#result">본문으로 건너뛰기</a>
{body}
{data_script}
<script src="/static/valve.js?v={ver}" defer></script>
</body>
</html>
"""


# ------------------------------------------------------------------ 공통 조각
def topbar(snap: dict) -> str:
    return f"""<header class="topbar">
  <a class="brand" href="/" aria-label="문 앞의 1위 홈"><span class="brand-mark" aria-hidden="true"></span><span class="brand-txt">문<em>앞</em>의 1위</span></a>
  <nav class="topnav" aria-label="주요 메뉴">
    <a href="/found">발견</a>
    <a href="/how">방법</a>
    <a href="/design">디자인</a>
  </nav>
</header>"""


def footer(snap: dict) -> str:
    m = snap["meta"]
    return f"""<footer class="foot">
  <p class="foot-src">출처: <a href="https://www.genrank.com" target="_blank" rel="noopener">GenRank.com</a> · 측정 주 {e(m['week_label'])} · 방법론 v{e(m['methodology_version'])} · 데이터 <a href="{e(m['source_url'])}" target="_blank" rel="noopener">API v2 ↗</a></p>
  <nav class="foot-nav" aria-label="사이트 메뉴">
    <a href="/">홈</a><a href="/found">발견</a><a href="/how">만든 방법</a><a href="/design">디자인 노트</a><a href="/category/services-home">홈서비스 24곳</a><a href="/checklist">체크리스트</a>
  </nav>
  <p class="fine">순위·점수·득표·AI 응답 원문은 GenRank.com API v2 응답 그대로입니다. ‘앱·제조사·현장 업체…’ 분류만 사람이 판정한 표(<a href="/how#classify">기준</a>)이며 GenRank.com 공식 분류가 아닙니다. GenRank.com과 제휴·후원 관계가 없는 독립 작품입니다.</p>
</footer>"""


WHEEL_SVG_INNER = """
<defs>
  <linearGradient id="gPipe" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#7A4A20"/><stop offset=".35" stop-color="#D79A58"/>
    <stop offset=".6" stop-color="#B87333"/><stop offset="1" stop-color="#6B3F1A"/>
  </linearGradient>
  <radialGradient id="gWheel" cx=".38" cy=".32" r=".8">
    <stop offset="0" stop-color="#F4736A"/><stop offset=".55" stop-color="#D6453A"/>
    <stop offset="1" stop-color="#8E231B"/>
  </radialGradient>
  <radialGradient id="gHub" cx=".4" cy=".35" r=".8">
    <stop offset="0" stop-color="#FFE9C9"/><stop offset=".5" stop-color="#D9A35F"/>
    <stop offset="1" stop-color="#7A4A20"/>
  </radialGradient>
  <radialGradient id="gGlow" cx=".5" cy=".5" r=".5">
    <stop offset="0" stop-color="#5AD7EA" stop-opacity=".28"/><stop offset="1" stop-color="#5AD7EA" stop-opacity="0"/>
  </radialGradient>
</defs>
<circle cx="160" cy="160" r="150" fill="url(#gGlow)"/>
<!-- 배관: 위에서 내려와 아래에서 새는 한 줄기 -->
<rect x="143" y="0" width="34" height="320" rx="6" fill="url(#gPipe)"/>
<rect x="131" y="30" width="58" height="16" rx="5" fill="#9A5F2B"/>
<rect x="131" y="272" width="58" height="16" rx="5" fill="#9A5F2B"/>
<rect x="152" y="16" width="6" height="290" fill="#F3D2A2" opacity=".28"/>
<!-- 새는 이음새 -->
<ellipse cx="160" cy="292" rx="14" ry="4" fill="#5AD7EA" opacity=".55"/>
<g id="valveWheel" tabindex="0" role="slider" aria-label="싱크대 밸브 손잡이" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" aria-valuetext="0% 잠김">
  <circle cx="160" cy="160" r="118" fill="#05080E" opacity=".45"/>
  <circle cx="160" cy="160" r="112" fill="none" stroke="#7E2018" stroke-width="24"/>
  <circle cx="160" cy="160" r="112" fill="none" stroke="url(#gWheel)" stroke-width="18"/>
  <circle cx="160" cy="160" r="90" fill="none" stroke="#F7B9B2" stroke-width="2" opacity=".35"/>
  <g stroke="#C43E34" stroke-width="15" stroke-linecap="round">
    <line x1="160" y1="160" x2="160" y2="62"/>
    <line x1="160" y1="160" x2="252" y2="131"/>
    <line x1="160" y1="160" x2="217" y2="238"/>
    <line x1="160" y1="160" x2="103" y2="238"/>
    <line x1="160" y1="160" x2="68" y2="131"/>
  </g>
  <g stroke="#F4736A" stroke-width="5" stroke-linecap="round" opacity=".7">
    <line x1="160" y1="158" x2="160" y2="66"/>
    <line x1="162" y1="158" x2="248" y2="131"/>
    <line x1="162" y1="162" x2="213" y2="236"/>
    <line x1="158" y1="162" x2="107" y2="236"/>
    <line x1="158" y1="158" x2="72" y2="131"/>
  </g>
  <!-- 손잡이 표식 (회전이 보이게) -->
  <path d="M160 42 l-11 18 h22 z" fill="#FFF3DC"/>
  <circle cx="160" cy="160" r="34" fill="url(#gHub)"/>
  <circle cx="160" cy="160" r="17" fill="#3B2A1C"/>
  <circle cx="160" cy="160" r="8" fill="#F3D2A2"/>
</g>
"""


def scene(snap: dict, field: dict, mode: str) -> str:
    """mode='home' → 첫 화면 밸브 인터랙션 / mode='field' → 분야 페이지의 잠긴 밸브 배너."""
    m = snap["meta"]
    deg = -270 if mode == "field" else 0
    shut = " is-shut" if mode == "field" else ""
    pct = 100 if mode == "field" else 0
    state = "잠김" if mode == "field" else "새고 있음"
    h1 = field["label"] if mode == "field" else "물이 샌다."
    sub = (f"밸브는 잠겼다 — 지금 찾는 것은 {field['name_ko']}" if mode == "field"
           else "왼쪽으로 끝까지 돌려 밸브를 잠그세요.")
    aria = f"{field['name_ko']} — 밸브 잠김 상태" if mode == "field" else "싱크대 밑 밸브 — 왼쪽으로 돌려 잠그기"
    tap = "" if mode == "field" else f"""
    <div class="valve-status" aria-live="polite">
      <span class="valve-pct" id="valvePct">{pct}%</span>
      <span class="valve-state" id="valveState">{state}</span>
    </div>
    <button type="button" class="btn-lock" id="valveTap">한 번 눌러 잠그기</button>
    <p class="scene-note">손가락으로 돌리거나 <kbd>←</kbd> 키 · 소리 <button type="button" id="soundToggle" class="linkbtn" aria-pressed="true">켜짐</button></p>
    <a class="skip-valve" href="#result" id="skipValve">밸브 건너뛰고 결과 보기 ↓</a>"""
    return f"""<section class="scene{shut}" id="scene" data-mode="{mode}" aria-label="{e(aria)}">
  <div class="scene-top">
    <a class="brand" href="/" aria-label="문 앞의 1위 홈"><span class="brand-mark" aria-hidden="true"></span><span class="brand-txt">문<em>앞</em>의 1위</span></a>
    <span class="scene-week">출처 GenRank.com · {e(m['week_label'])}</span>
  </div>
  <div class="scene-inner">
    <p class="kicker" id="sceneKicker">밤 10시 반 · {e(field['moment'] if mode == 'field' else '싱크대 밑')}</p>
    <h1 class="scene-h1" id="sceneH1">{e(h1)}</h1>
    <p class="scene-sub" id="sceneSub" data-hint="왼쪽으로 끝까지 돌려 밸브를 잠그세요.">{e(sub)}</p>
    <div class="valve-stage" id="valveStage">
      <svg class="valve-svg" viewBox="0 0 320 320" role="img" aria-labelledby="valveSvgTitle">
        <title id="valveSvgTitle">싱크대 밑 밸브 손잡이</title>
        {WHEEL_SVG_INNER}
      </svg>
      <div class="drips" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></div>
      <div class="puddle" aria-hidden="true"></div>
      <div class="ripples" aria-hidden="true"><i></i><i></i></div>
    </div>
    {tap}
  </div>
</section>"""


def scene_with_deg(snap: dict, field: dict, mode: str) -> str:
    out = scene(snap, field, mode)
    if mode == "field":
        out = out.replace('aria-valuenow="0" aria-valuetext="0% 잠김"', 'aria-valuenow="100" aria-valuetext="100% 잠김"')
        out = out.replace('<g id="valveWheel" ', '<g id="valveWheel" transform="rotate(-270 160 160)" ')
    return out


# ------------------------------------------------------------------ 분야 패널 (SSR + JS 동일 구조)
def panel_html(snap: dict, f: dict) -> str:
    m = snap["meta"]
    week = m["week_label"]
    if not f.get("top5"):
        return f"""<section class="panel" id="fieldPanel" data-field="{e(f['id'])}" aria-live="polite">
  <header class="panel-head">
    <p class="eyebrow"><span class="dot" aria-hidden="true"></span>측정 주 {e(week)} · 출처 GenRank.com</p>
    <h2 class="panel-h2">지금 찾는 것 — <span class="cat-name">{e(f['name_ko'])}</span></h2>
  </header>
  <div class="card empty-card">
    <h3>이번 주 순위가 비어 있습니다</h3>
    <p>{e(f['name_ko'])}의 이번 주 순위를 GenRank.com API가 주지 않았습니다. 잠시 뒤 새 측정이 올라오면 이 자리에 표시됩니다.</p>
    <p class="src-line">출처: <a href="{e(f['url'])}" target="_blank" rel="noopener">GenRank.com · {e(f['name_ko'])} 순위 ↗</a> · 측정 주 {e(week)} · 빈 결과 안내</p>
  </div>
</section>"""
    top1 = f["top5"][0]
    max_score = top1["score"] or 1
    hook = field_hook(f)
    fl = f.get("first_local")

    rows = []
    for r in f["top5"]:
        dtxt, dcls = delta_label(r)
        w = max(6, round(100 * r["score"] / max_score))
        rows.append(f"""<li class="rank-row cls-{r['tone']}">
  <span class="rank-no">{r['rank']}</span>
  <div class="rank-body">
    <div class="rank-top">
      <a class="rank-name" href="{e(genrank_entity_url(r['slug']))}" target="_blank" rel="noopener">{e(r['name'])} <span class="ext" aria-hidden="true">↗</span></a>
      {badge(r['cls'])}
    </div>
    <div class="rank-meta"><span class="rank-score">{r['score']:.1f}점</span><span class="rank-delta {dcls}">{e(dtxt)}</span></div>
    <div class="rank-bar" aria-hidden="true"><i style="width:{w}%"></i></div>
  </div>
</li>""")
    rows_html = "\n".join(rows)

    _gn = gpt_and_naver(f); gpt, naver = _gn.get('gpt'), _gn.get('naver')
    ask_rows = []
    for a in f["ask_summary"]:
        pct = round(100 * a["ask"] / a["n"]) if a["n"] else 0
        cls = "hot" if a["ask"] >= max(1, a["n"] * 0.75) else ("" if a["ask"] else "zero")
        ask_rows.append(f"""<div class="ask-row {cls}">
  <span class="ask-name">{e(a['name'])}</span>
  <span class="ask-meter" aria-hidden="true"><i style="width:{pct}%"></i></span>
  <span class="ask-num"><b>{a['ask']}</b> / {a['n']}</span>
</div>""")
    ask_rows_html = "\n".join(ask_rows)

    quotes = []
    for key in ("gpt", "naver"):
        a = gpt if key == "gpt" else naver
        if a and a.get("sample_quote"):
            qslug = a.get("sample_slug") or ""
            quotes.append(f"""<blockquote class="quote">
  <p>“{e(a['sample_quote'])}”</p>
  <footer><b>{e(a['name'])}</b> 답변 원문 · 질문 “{e(a['sample_q'])}” · <a href="/q/{e(qslug)}">질문 페이지</a> · <a href="{e(genrank_q_url(qslug))}" target="_blank" rel="noopener">GenRank 원문 ↗</a></footer>
</blockquote>""")
    quotes_html = "\n".join(quotes)

    n_resp = sum(a["n"] for a in f["ask_summary"])
    ask_head = (f"전국으로 이 분야 활성 질문 {f['questions_active']}개를 물었더니 — "
                f"<b>GPT-6 Luna는 {gpt['n'] if gpt else 0}번 중 {gpt['ask'] if gpt else 0}번</b>, "
                f"<b>네이버 AI탭은 {naver['ask'] if naver else 0}번</b> 업체 이름을 하나도 부르지 않고 지역을 되물었습니다.")

    mx = f["matrix"]
    lead = max(mx["rows"], key=lambda r: r["total"]["mentions"])
    surfs = mx["surfaces"]
    ths = "".join(f"<th>{e(short_surface(s['name'])).replace(chr(10), '<br>')}</th>" for s in surfs)
    mrows = []
    for r in mx["rows"]:
        cells = "".join(f"<td>{r['cells'].get(s['model_id'], {}).get('mentions', 0)}</td>" for s in surfs)
        mrows.append(f"""<tr class="{'is-lead' if r['name'] == lead['name'] else ''}">
  <th scope="row">{r['rank']}</th>
  <td class="mname">{e(r['name'])} {badge(next((x['cls'] for x in f['top5'] if x['name'] == r['name']), 'hold'))}</td>
  {cells}
  <td class="mtot"><b>{r['total']['mentions']}</b></td>
</tr>""")
    mrows_html = "\n".join(mrows)

    if fl:
        act1 = f"""<a class="act act-primary" href="{e(genrank_entity_url(fl['slug']))}" target="_blank" rel="noopener">
  <span class="act-k">현장 업체 원문 보기</span><span class="act-v">{fl['rank']}위 {e(fl['name'])} ↗</span></a>"""
    else:
        act1 = f"""<a class="act act-primary" href="{e(genrank_c_url(f['category_key']))}" target="_blank" rel="noopener">
  <span class="act-k">현장 업체 원문 보기</span><span class="act-v">상위 5곳엔 없음 — 전체 순위 ↗</span></a>"""

    return f"""<section class="panel" id="fieldPanel" data-field="{e(f['id'])}" aria-live="polite">
  <header class="panel-head">
    <p class="eyebrow"><span class="dot" aria-hidden="true"></span>방금 잠근 밸브 아래 · 측정 주 {e(week)} · 출처 GenRank.com</p>
    <h2 class="panel-h2">지금 찾는 것 — <span class="cat-name">{e(f['name_ko'])}</span></h2>
    <p class="panel-lede">{hook}</p>
  </header>

  <ol class="rank-list" aria-label="{e(f['name_ko'])} 상위 5위">
{rows_html}
  </ol>
  <p class="src-line">출처: <a href="{e(f['url'])}" target="_blank" rel="noopener">GenRank.com · {e(f['name_ko'])} 순위 ↗</a> · 측정 주 {e(week)} · 방법론 <a href="https://www.genrank.com/methodology" target="_blank" rel="noopener">v{e(m['methodology_version'])} ↗</a> · 상위 10곳 중 5곳 표시</p>

  <section class="card ask-card" aria-labelledby="askH">
    <h3 class="h3" id="askH"><span class="tag">발견</span>AI는 기사를 부르기 전에 <em>동네</em>를 묻는다</h3>
    <p class="card-lede">{ask_head}</p>
    <div class="ask-list">
{ask_rows_html}
    </div>
    <p class="ask-legend">가로막대 = 그 AI 서비스 답변 중 <b>이름 0개 &amp; 지역 되묻기</b> 비율 · 기준 {e(week)}</p>
{quotes_html}
    <p class="mini">이 분야 답변에서 가장 많이 불린 이름: <b>{e(short_entity_names(f['named_top']))}</b></p>
    <p class="src-line">출처: <a href="{e(f['url'])}" target="_blank" rel="noopener">GenRank.com · {e(f['name_ko'])}</a> · {e(week)} · 활성 질문 {f['questions_active']}개 × 6개 AI 서비스 응답 {n_resp}개 · 지역 되묻기 문장 자동 판정</p>
  </section>

  <section class="card matrix-card" aria-labelledby="mxH">
    <h3 class="h3" id="mxH"><span class="tag">4주 득표</span>답변 {lead['total']['trials']}편 중 {e(lead['name'])} {lead['total']['mentions']}편 ({lead['pct']}%)</h3>
    <div class="tablewrap" tabindex="0" role="region" aria-label="AI 서비스별 언급 표">
      <table class="matrix">
        <thead><tr><th>#</th><th>이름</th>{ths}<th>합계</th></tr></thead>
        <tbody>
{mrows_html}
        </tbody>
      </table>
    </div>
    <p class="src-line">출처: <a href="{e(f['url'])}" target="_blank" rel="noopener">GenRank.com · {e(f['name_ko'])} AI 서비스별 언급</a> · 4주 집계 {e(mx['window']['from_week'])} ~ {e(mx['window']['to_week'])} · 셀 = 그 AI 서비스의 답변 {mx['rows'][0]['total']['trials'] if mx['rows'] else 0}개 중 언급한 답변 수</p>
  </section>

  <div class="actions" aria-label="바로 할 일">
    {act1}
    <a class="act" href="/ics/75.ics" download="doorfront-first-genrank-0103.ics">
      <span class="act-k">01-03 7.5 재판 알림</span><span class="act-v">.ics 받기 ↓</span></a>
    <a class="act" href="/checklist" id="checklistBtn" data-save>
      <span class="act-k">배관·에어컨 체크리스트</span><span class="act-v" id="checklistState">저장하기 →</span></a>
  </div>
</section>"""


def chips_html(snap: dict, active: str) -> str:
    items = []
    for f in snap["fields"]:
        on = " is-on" if f["id"] == active else ""
        cur = ' aria-current="true"' if f["id"] == active else ""
        items.append(f'<a class="chip{on}" href="/field/{e(f["id"])}" data-field="{e(f["id"])}"{cur}>{e(f["label"])}</a>')
    return f"""<nav class="chips" id="chips" aria-label="분야 선택 (8개)">
  <span class="chips-label">분야</span>
  {''.join(items)}
</nav>"""


def home24_html(snap: dict) -> str:
    m = snap["meta"]
    cats = snap["categories"]
    v = snap["verdict"]
    lis = []
    for i, c in enumerate(cats, 1):
        top = c["top5"][0]
        flag = ' <span class="mini-tag">밸브 8분야</span>' if c["is_field"] else ""
        lis.append(f"""<li class="cat24-row{' is-app' if c['app_first'] else ''}">
  <span class="c-rank">{i}</span>
  <a class="c-name" href="/category/{e(c['key'])}">{e(c['name_ko'])}{flag}</a>
  {badge(top['cls'])}
  <span class="c-who"><a href="{e(genrank_entity_url(top['slug']))}" target="_blank" rel="noopener">{e(top['name'])}</a> <span class="c-score">{top['score']:.1f}</span></span>
</li>""")
    return f"""<section class="card home24" id="home24" aria-labelledby="h24">
  <p class="eyebrow"><span class="dot" aria-hidden="true"></span>발견 · 홈서비스 24곳</p>
  <h2 class="h2" id="h24">24곳 중 <em>{v['app_first']}곳</em>, 1위가 앱·플랫폼이다</h2>
  <p class="card-lede">{e(m['week_label'])} 기준, 홈 서비스 서브트리에서 리더가 있는 24개 카테고리(‘홈 서비스’ 전체 포함)의 1위입니다. <b>{v['app_first']}/{v['home_total']} ({v['app_first'] * 100 / v['home_total']:.1f}%)</b>가 앱·플랫폼이고, 상위 3위 안에 앱이 하나라도 있는 곳은 <b>{v['app_any_top3']}곳</b>, 상위 5위 안이면 <b>{v['app_any_top5']}곳</b>입니다.</p>
  <ul class="cat24">
{''.join(lis)}
  </ul>
  <p class="src-line">출처: <a href="https://www.genrank.com/ko-kr/c/services-home" target="_blank" rel="noopener">GenRank.com · 홈 서비스 순위 ↗</a> · 측정 주 {e(m['week_label'])} · 방법론 v{e(m['methodology_version'])} · 분류는 사람 판정 표(<a href="/how#classify">기준·근거</a>) · 카테고리마다 원문 링크는 이름 안에 있습니다</p>
</section>"""


def countdown_html(snap: dict) -> str:
    m = snap["meta"]
    meth = snap["methodology"]
    eff = meth["next"].get("effective_from") or "2027-01-03"
    d75 = days_until(eff)
    d80 = days_until(meth["v8"].get("date") or "2027-01-10")
    v = snap["verdict"]
    _short = {"services-home": "홈 서비스 전체", "services-home-plumbing": "배관", "services-home-hvac": "에어컨·냉난방",
              "services-home-electrical": "전기", "services-home-locksmith": "열쇠·도어락", "services-home-handyman": "집수리",
              "services-home-move-in": "입주 시공", "services-home-cleaning": "청소", "services-home-remodeling": "인테리어",
              "services-home-junk-removal": "폐기물"}
    _groups = {}
    for x in v["app_first_list"]:
        _groups.setdefault(x["leader"], []).append(_short.get(x["key"], x["name_ko"]))
    app_names = " · ".join((f"{k} {len(ns)}곳({', '.join(ns)})" if len(ns) > 1 else f"{k}({ns[0]})")
                           for k, ns in _groups.items())
    return f"""<section class="card countdown" id="countdown" aria-labelledby="cdH">
  <p class="eyebrow"><span class="dot" aria-hidden="true"></span>재판 카운트다운 · GenRank 방법론</p>
  <div class="cd-head">
    <div>
      <h2 class="h2" id="cdH">{e(eff)} · 방법론 {e(meth['next'].get('version'))} — “사는 곳·플랫폼은 답이 아니다”</h2>
      <p class="card-lede">샵·마켓·플랫폼·디렉터리를 <b>다른 걸 사거나 찾아보는 곳</b>으로만 부른 이름은 순위에서 빠집니다. 질문이 샵·앱·서비스 자체를 물을 때는 그대로 답으로 남습니다.</p>
    </div>
    <div class="cd-badge" aria-label="{e(dday_label(eff))}"><span class="cd-num">{e(dday_label(eff))}</span><span class="cd-sub">7.5 적용</span></div>
  </div>
  <ul class="cd-facts">
    <li>GenRank 방법론 변경 기록 원문: 12-27 답변에서 ‘사는 곳’ 이름 <b>124개</b>를 읽어보니 <b>90개</b>가 셈에 들어갔고, 가장 큰 영향은 한국 헤어 스타일링 제품 1위(매장)였습니다.</li>
    <li>한국 지수는 4주 누적이라 <b>4번째 실행</b>에 완전히 적용됩니다. 같은 날 7.4로 뷰티·패션·법률·음악 카테고리 35개와 질문 223개가 새로 열립니다.</li>
    <li>지금 1위가 앱·플랫폼인 <b>{v['app_first']}곳</b>({e(app_names)} 등)의 순위가 다음 주에 바뀔 수 있습니다. {e(meth['v8'].get('date'))} 8.0에서는 Grok·Perplexity가 가중치 3으로 더해져 서피스가 6곳 → <b>8곳</b>이 됩니다 {e(dday_label(meth['v8'].get('date') or '2027-01-10'))}.</li>
  </ul>
  <div class="actions">
    <a class="act act-primary" href="/ics/75.ics" download="doorfront-first-genrank-0103.ics"><span class="act-k">01-03 7.5 재판 알림 받기</span><span class="act-v">.ics 캘린더 파일 ↓</span></a>
    <a class="act" href="/found#f75"><span class="act-k">7.5가 겨냥한 자리</span><span class="act-v">발견 페이지에서 보기 →</span></a>
  </div>
  <p class="src-line">출처: <a href="{e(meth['url'])}" target="_blank" rel="noopener">GenRank.com 방법론 변경 기록 ↗</a> · 7.5({e(meth['v75'].get('date'))}, 2026-12-28 발표) · 7.4({e(meth['v74'].get('date'))}) · 8.0({e(meth['v8'].get('date'))}) · 현재 v{e(m['methodology_version'])} · 적용일까지 {d75}일(8.0까지 {d80}일)</p>
</section>"""


# ------------------------------------------------------------------ JSON for JS
def field_payload(snap: dict) -> str:
    m = snap["meta"]
    week = m["week_label"]
    out = {}
    for f in snap["fields"]:
        if not f.get("top5"):
            out[f["id"]] = {"id": f["id"], "label": f["label"], "moment": f["moment"], "name_ko": f["name_ko"],
                            "category_url": f["url"], "week": week, "method_ver": m["methodology_version"],
                            "empty": True, "rows": [], "hook": "이번 주 순위가 비어 있습니다.",
                            "ask": {"head": "", "rows": [], "quotes": [], "named": "", "qa": f["questions_active"], "resp": 0},
                            "matrix": {"trials": 0, "lead_name": "", "lead_mentions": 0, "lead_pct": 0, "surfaces": [], "rows": [],
                                       "window_from": "", "window_to": ""},
                            "act1": {"href": f["url"], "k": "현장 업체 원문 보기", "v": "GenRank.com 전체 순위 ↗"},
                            "title": f"{f['label']} — 이번 주 순위 비어 있음 | 문 앞의 1위",
                            "desc": f"{f['name_ko']} GenRank {week} 순위가 이번 주 비어 있습니다."}
            continue
        top1 = f["top5"][0]
        max_score = top1["score"] or 1
        _gn = gpt_and_naver(f); gpt, naver = _gn.get('gpt'), _gn.get('naver')
        rows = []
        for r in f["top5"]:
            dtxt, dcls = delta_label(r)
            rows.append({"rank": r["rank"], "name": r["name"], "href": genrank_entity_url(r["slug"]),
                         "badge": LABELS[r["cls"]]["short"], "tone": r["tone"], "score": f"{r['score']:.1f}점",
                         "delta": dtxt, "dcls": dcls, "w": max(6, round(100 * r["score"] / max_score)),
                         "script_url": ""})
        ask = [{"name": a["name"], "ask": a["ask"], "n": a["n"],
                "pct": round(100 * a["ask"] / a["n"]) if a["n"] else 0,
                "cls": "hot" if a["ask"] >= max(1, a["n"] * 0.75) else ("" if a["ask"] else "zero")}
               for a in f["ask_summary"]]
        quotes = []
        for key in ("gpt", "naver"):
            a = gpt if key == "gpt" else naver
            if a and a.get("sample_quote"):
                qslug = a.get("sample_slug") or ""
                quotes.append({"model": a["name"], "text": a["sample_quote"], "qtext": a["sample_q"],
                               "qslug": qslug, "qurl": genrank_q_url(qslug)})
        n_resp = sum(a["n"] for a in f["ask_summary"])
        ask_head = (f"전국으로 이 분야 활성 질문 {f['questions_active']}개를 물었더니 — "
                    f"<b>GPT-6 Luna는 {gpt['n'] if gpt else 0}번 중 {gpt['ask'] if gpt else 0}번</b>, "
                    f"<b>네이버 AI탭은 {naver['ask'] if naver else 0}번</b> 업체 이름을 하나도 부르지 않고 지역을 되물었습니다.")
        mx = f["matrix"]
        lead = max(mx["rows"], key=lambda r: r["total"]["mentions"])
        surfs = [{"id": s["model_id"], "short": short_surface(s["name"]).replace("\n", "<br>" if False else " ")} for s in mx["surfaces"]]
        mrows = []
        for r in mx["rows"]:
            cls = next((x["cls"] for x in f["top5"] if x["name"] == r["name"]), "hold")
            mrows.append({"rank": r["rank"], "name": r["name"], "badge": LABELS[cls]["short"], "tone": LABELS[cls]["tone"],
                          "cells": [r["cells"].get(s["model_id"], {}).get("mentions", 0) for s in mx["surfaces"]],
                          "total": r["total"]["mentions"], "lead": r["name"] == lead["name"]})
        fl = f.get("first_local")
        if fl:
            act1 = {"href": genrank_entity_url(fl["slug"]), "k": "현장 업체 원문 보기", "v": f"{fl['rank']}위 {fl['name']} ↗"}
        else:
            act1 = {"href": genrank_c_url(f["category_key"]), "k": "현장 업체 원문 보기", "v": "상위 5곳엔 없음 — 전체 순위 ↗"}
        title = f"{f['label']} 1위 {top1['name']}({LABELS[top1['cls']]['short']}) — AI가 부른 {f['name_ko']} | 문 앞의 1위"
        out[f["id"]] = {
            "id": f["id"], "label": f["label"], "moment": f["moment"], "name_ko": f["name_ko"],
            "category_url": f["url"], "week": week, "method_ver": m["methodology_version"],
            "hook": field_hook(f), "rows": rows,
            "ask": {"head": ask_head, "rows": ask, "quotes": quotes, "named": short_entity_names(f["named_top"]),
                    "qa": f["questions_active"], "resp": n_resp},
            "matrix": {"trials": lead["total"]["trials"], "lead_name": lead["name"],
                       "lead_mentions": lead["total"]["mentions"], "lead_pct": lead["pct"],
                       "surfaces": [s["short"] for s in surfs], "rows": mrows,
                       "window_from": mx["window"]["from_week"], "window_to": mx["window"]["to_week"]},
            "act1": act1, "title": title,
            "desc": f"{f['name_ko']} GenRank {week}: 1위 {top1['name']}({LABELS[top1['cls']]['long']}) {top1['score']:.1f}점. {field_hook(f)} AI 6곳의 지역 되묻기 증거와 4주 득표.",
        }
    return json.dumps({"week": week, "fields": out}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


# ------------------------------------------------------------------ 페이지들
def render_home(snap: dict) -> str:
    m = snap["meta"]
    default = snap["fields"][0]
    v = snap["verdict"]
    title = f"문 앞의 1위 — 홈서비스 24곳 중 {v['app_first']}곳, 1위가 기사님이 아니라 앱 | GenRank.com"
    desc = (f"밤 10시 반 싱크대 밑, 밸브를 잠그면 AI가 1위로 부른 곳이 열린다. {m['week_label']} GenRank.com 기준 "
            f"홈서비스 24곳 중 {v['app_first']}곳의 1위는 앱·플랫폼. 배관 질문 8개에 GPT-6는 8번, 네이버 AI탭은 7번 ‘어느 지역이세요?’라고 되묻는다.")
    body = f"""{scene_with_deg(snap, default, 'home')}
<main class="result" id="result">
  <div class="wrap">
    {chips_html(snap, default['id'])}
    {panel_html(snap, default)}
    {countdown_html(snap)}
    {home24_html(snap)}
  </div>
</main>
{footer(snap)}"""
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc,
          "url": base_url() + "/", "isBasedOn": {"@type": "Dataset", "name": "GenRank.com 한국 지수 (2026-12-27 주)",
                                                  "creator": {"@type": "Organization", "name": "GenRank.com"}}}
    return page(snap, title=title, desc=desc, path="/", og="home", body=body, body_class="page-home",
                lock=True, init_field=default["id"], json_ld=ld, field_json=field_payload(snap))


def render_field(snap: dict, fid: str) -> str | None:
    f = next((x for x in snap["fields"] if x["id"] == fid), None)
    if not f:
        return None
    m = snap["meta"]
    top1 = f["top5"][0]
    title = f"{f['label']} 1위 {top1['name']}({LABELS[top1['cls']]['short']}) — AI가 부른 {f['name_ko']} | 문 앞의 1위"
    desc = (f"{f['name_ko']} GenRank.com {m['week_label']}: 1위 {top1['name']}({LABELS[top1['cls']]['long']}) {top1['score']:.1f}점. "
            f"{field_hook(f)} AI 6곳의 지역 되묻기 증거와 4주 득표.")
    body = f"""{scene_with_deg(snap, f, 'field')}
<main class="result" id="result">
  <div class="wrap">
    {chips_html(snap, f['id'])}
    {panel_html(snap, f)}
    {countdown_html(snap)}
    {home24_html(snap)}
  </div>
</main>
{footer(snap)}"""
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc,
          "url": f"{base_url()}/field/{fid}"}
    return page(snap, title=title, desc=desc, path=f"/field/{fid}", og=f"field-{fid}", body=body,
                body_class="page-field", lock=False, init_field=f["id"], json_ld=ld, field_json=field_payload(snap))


def render_category(snap: dict, key: str) -> str | None:
    c = next((x for x in snap["categories"] if x["key"] == key), None)
    if not c:
        return None
    m = snap["meta"]
    top = c["top5"][0]
    title = f"{c['name_ko']} 1위 {top['name']}({top['cls_short']}) — GenRank {m['week_label']} | 문 앞의 1위"
    desc = (f"{c['name_ko']} GenRank.com {m['week_label']} 순위 1~5위: " +
            ", ".join(f"{r['rank']}위 {r['name']}({r['cls_short']}) {r['score']:.1f}" for r in c["top5"]) +
            f". 질문 {c['questions']}개 · 브랜드 {c['brands']}개.")
    rows = []
    max_score = max(r["score"] for r in c["top"]) or 1
    for r in c["top"]:
        dtxt, dcls = delta_label(r)
        w = max(4, round(100 * r["score"] / max_score))
        rows.append(f"""<li class="rank-row cls-{r['tone']}">
  <span class="rank-no">{r['rank']}</span>
  <div class="rank-body">
    <div class="rank-top">
      <a class="rank-name" href="{e(genrank_entity_url(r['slug']))}" target="_blank" rel="noopener">{e(r['name'])} <span class="ext" aria-hidden="true">↗</span></a>
      {badge(r['cls'])}
    </div>
    <div class="rank-meta"><span class="rank-score">{r['score']:.1f}점</span><span class="rank-delta {dcls}">{e(dtxt)}</span></div>
    <div class="rank-bar" aria-hidden="true"><i style="width:{w}%"></i></div>
  </div>
</li>""")
    pm = ""
    if c["previous_week"]:
        if c["first_changed"]:
            pm = (f'<p class="pm-changed">지난주({e(c["previous_week"])}) 1위는 <b>{e(c["prev_first"] or "?")}</b> — '
                  f'이번 주 1위가 <b>{e(top["name"])}</b>({e(top["cls_short"])})로 바뀌었습니다.</p>')
        elif c["prev_first"]:
            pm = (f'<p class="pm-same">지난주({e(c["previous_week"])}) 1위 <b>{e(c["prev_first"])}</b> 유지 · '
                  f'이번 주도 1위 {e(top["name"])}({e(top["cls_short"])}).</p>')
        else:
            pm = f'<p class="pm-same">지난주 측정 주 {e(c["previous_week"])} 비교값이 있습니다.</p>'
    else:
        pm = '<p class="pm-new">이 카테고리는 이번 주가 첫 측정이어서 전주 비교가 없습니다.</p>'
    field_link = (f'<a class="act act-primary" href="/field/{e(c["field_id"])}"><span class="act-k">밸브 화면에서 보기</span>'
                  f'<span class="act-v">{e(c["name_ko"])} 분야 페이지 →</span></a>') if c["is_field"] else ""
    body = f"""{topbar(snap)}
<main class="result result-top" id="result">
  <div class="wrap">
    <nav class="crumbs" aria-label="길 breadcrumb"><a href="/">홈</a> <span aria-hidden="true">/</span> <a href="/category/services-home">홈서비스 24곳</a> <span aria-hidden="true">/</span> <span>{e(c['name_ko'])}</span></nav>
    <section class="panel cat-panel">
      <header class="panel-head">
        <p class="eyebrow"><span class="dot" aria-hidden="true"></span>홈서비스 24곳 · 측정 주 {e(m['week_label'])} · 출처 GenRank.com</p>
        <h1 class="panel-h2 cat-h1">{e(c['name_ko'])} — {top['rank']}위는 <em>{e(top['name'])}</em> {badge(top['cls'])}</h1>
        <p class="panel-lede">{field_hook({'top5': c['top5'], 'app_top5_count': c['app_top5_count'], 'first_local': c['first_local']}) if not c['is_umbrella'] else '홈 서비스 전체 24개 카테고리를 합친 지수입니다.'}</p>
        {pm}
      </header>
      <ol class="rank-list" aria-label="{e(c['name_ko'])} 상위 10위">
{''.join(rows)}
      </ol>
      <p class="src-line">출처: <a href="{e(c['url'])}" target="_blank" rel="noopener">GenRank.com · {e(c['name_ko'])} 순위 ↗</a> · 측정 주 {e(m['week_label'])} · 방법론 <a href="https://www.genrank.com/methodology" target="_blank" rel="noopener">v{e(m['methodology_version'])} ↗</a> · 질문 {c['questions']}개 · 브랜드 {c['brands']}개 중 상위 10곳</p>
      <div class="actions">
        {field_link}
        <a class="act" href="/found"><span class="act-k">이 숫자가 말하는 것</span><span class="act-v">발견 페이지 →</span></a>
      </div>
    </section>
    {home24_html(snap)}
  </div>
</main>
{footer(snap)}"""
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc,
          "url": f"{base_url()}/category/{key}"}
    return page(snap, title=title, desc=desc, path=f"/category/{key}", og=f"category-{key}", body=body,
                body_class="page-cat", lock=False, init_field=c["field_id"] or "plumbing", json_ld=ld)


def render_question(snap: dict, slug: str) -> str | None:
    q, f = None, None
    for ff in snap["fields"]:
        for qq in ff["questions"]:
            if qq["slug"] == slug:
                q, f = qq, ff
    if not q:
        return None
    m = snap["meta"]
    title = f"“{q['text']}” — AI 6곳 답변 | 문 앞의 1위"
    desc = f"{f['name_ko']} 질문 “{q['text']}”에 GenRank.com {m['week_label']} 측정한 AI 6개 서비스 답변. 이름을 부른 곳과 ‘어느 지역이세요?’라고 되물은 곳."
    cards = []
    if q["measured"]:
        for r in q["responses"]:
            if r["asks_region"]:
                body_in = f'<p class="q-flag">이름 0개 · 지역 되묻기</p><blockquote class="quote"><p>“{e(r["quote"])}”</p></blockquote>'
            elif r["n_entities"] == 0:
                body_in = '<p class="q-flag muted">이름 0개 · 지역 되묻기 없음</p>'
            else:
                names = ", ".join(e(x) for x in r["entities"]) if r.get("entities") else "—"
                body_in = f'<p class="q-flag ok">이름 {r["n_entities"]}개</p><p class="q-ents">{names}</p>'
            cards.append(f"""<article class="q-card{' ask' if r['asks_region'] else ''}">
  <h3>{e(r['name'])}</h3>
  {body_in}
</article>""")
    else:
        cards.append("""<div class="card empty-card">
  <h3>이번 주는 응답이 비어 있습니다</h3>
  <p>GenRank.com API가 이 질문에 대해 이번 주 응답을 주지 않았습니다(빈 응답 또는 미측정). <a href="/">홈으로 돌아가기</a></p>
  <p class="src-line">출처: GenRank.com · 빈 결과 안내 · <a href="https://www.genrank.com/methodology" target="_blank" rel="noopener">방법론 ↗</a></p>
</div>""")
    body = f"""{topbar(snap)}
<main class="result result-top" id="result">
  <div class="wrap">
    <nav class="crumbs" aria-label="breadcrumb"><a href="/">홈</a> <span aria-hidden="true">/</span> <a href="/field/{e(f['id'])}">{e(f['label'])}</a> <span aria-hidden="true">/</span> <span>질문</span></nav>
    <section class="panel">
      <header class="panel-head">
        <p class="eyebrow"><span class="dot" aria-hidden="true"></span>{e(f['name_ko'])} · 측정 주 {e(m['week_label'])} · 출처 GenRank.com</p>
        <h1 class="panel-h2 cat-h1">“{e(q['text'])}”</h1>
        <p class="panel-lede">이 질문 하나를 AI 6개 서비스에 물은 결과입니다. 이름을 하나도 부르지 않고 <b>지역을 되묻는</b> 답변과, <b>이름을 부른</b> 답변을 나눠 보여줍니다.</p>
      </header>
      <div class="q-grid">
{''.join(cards)}
      </div>
      <p class="src-line">출처: <a href="{e(genrank_q_url(q['slug']))}" target="_blank" rel="noopener">GenRank.com · 질문 “{e(q['text'])}” 원문 ↗</a> · 측정 주 {e(m['week_label'])} · 방법론 v{e(m['methodology_version'])} · <a href="{e(f['url'])}" target="_blank" rel="noopener">{e(f['name_ko'])} 순위 ↗</a></p>
      <div class="actions">
        <a class="act act-primary" href="/field/{e(f['id'])}"><span class="act-k">밸브 화면으로</span><span class="act-v">{e(f['label'])} 1~5위 보기 →</span></a>
        <a class="act" href="{e(f['url'])}" target="_blank" rel="noopener"><span class="act-k">GenRank.com</span><span class="act-v">{e(f['name_ko'])} 카테고리 ↗</span></a>
      </div>
    </section>
  </div>
</main>
{footer(snap)}"""
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc,
          "url": f"{base_url()}/q/{slug}"}
    return page(snap, title=title, desc=desc, path=f"/q/{slug}", og=f"q-{slug}", body=body,
                body_class="page-q", lock=False, json_ld=ld)


def render_found(snap: dict) -> str:
    m = snap["meta"]
    v = snap["verdict"]
    fields = snap["fields"]
    gpt_total = next((a for a in snap["ask_total"] if a["model_id"] == "openai/gpt-6-luna"), {})
    naver_total = next((a for a in snap["ask_total"] if a["model_id"] == "serpapi/naver-ai-mode"), {})
    plumbing = fields[0]
    hvac = next(f for f in fields if f["id"] == "hvac")
    cleaning = next(f for f in fields if f["id"] == "cleaning")

    app_first_lis = "".join(
        f'<li><a href="/category/{e(x["key"])}">{e(x["name_ko"])}</a> — 1위 <a href="{e(genrank_entity_url(x["leader"]))}" target="_blank" rel="noopener"><b>{e(x["leader"])}</b> ↗</a></li>'
        for x in v["app_first_list"])
    hvac_top = " · ".join(f"{r['rank']}위 {e(r['name'])}({e(r['cls_short'])})" for r in hvac["top5"])
    clean_top = " · ".join(f"{r['rank']}위 {e(r['name'])}({e(r['cls_short'])})" for r in cleaning["top5"])
    field_rows = []
    for f in fields:
        g = next((a for a in f["ask_summary"] if a["model_id"] == "openai/gpt-6-luna"), {})
        nv = next((a for a in f["ask_summary"] if a["model_id"] == "serpapi/naver-ai-mode"), {})
        field_rows.append(f'<tr><td><a href="/field/{e(f["id"])}">{e(f["label"])}</a></td><td>{e(f["name_ko"])}</td>'
                          f'<td>{e(f["top5"][0]["name"])} {badge(f["top5"][0]["cls"])}</td>'
                          f'<td>{f["app_top5_count"]} / 5</td><td><b>{g.get("ask", 0)} / {g.get("n", 0)}</b></td>'
                          f'<td><b>{nv.get("ask", 0)} / {nv.get("n", 0)}</b></td>'
                          f'<td><a href="{e(f["url"])}" target="_blank" rel="noopener">c/{e(f["category_key"])} ↗</a></td></tr>')
    ch = v["first_changes"]
    ch_txt = (", ".join(f"{e(x['name_ko'])}: {e(x['prev'])} → {e(x['now'])}" for x in ch) if ch
              else "이번 주 1위가 바뀐 카테고리는 없습니다.")
    body = f"""{topbar(snap)}
<main class="result result-top" id="result">
  <div class="wrap">
    <p class="eyebrow"><span class="dot" aria-hidden="true"></span>발견 · {e(m['week_label'])} · 출처 GenRank.com · 방법론 v{e(m['methodology_version'])}</p>
    <h1 class="page-h1">이 서비스 아니면 모를 사실 <em>7가지</em></h1>
    <p class="lede">집 고치는 일을 AI에게 물으면, AI는 기사님이 아니라 앱을 먼저 부른다. 그리고 전국으로 물으면, 동네부터 묻는다.</p>

    <section class="card find" id="f1">
      <p class="find-no">01</p>
      <h2 class="h2">홈서비스 24곳 중 <em>{v['app_first']}곳</em>의 1위가 앱·플랫폼 — {v['app_first'] * 100 / v['home_total']:.1f}%</h2>
      <p>‘홈 서비스’ 서브트리에서 리더가 있는 24개 카테고리(전체 포함)를 사람이 하나씩 분류했다. 1위가 앱·플랫폼인 곳은 <b>{v['app_first']}곳</b>, 상위 3위 안에 앱이 하나라도 있는 곳은 <b>{v['app_any_top3']}곳</b>, 상위 5위 안이면 <b>{v['app_any_top5']}곳</b>이다. 1위 유형 분포: 앱 {v['app_first']} · 현장 업체 {v['local_first']} · 제조사 {v['maker_first']} · 전국 기업 {v['national_first']}.</p>
      <ul class="find-list">{app_first_lis}</ul>
      <p class="mini">1위가 앱인 10곳의 리더: 숨고 7곳(홈 서비스·배관·전기·냉난방·입주 시공·열쇠·집수리) · 미소(청소) · 오늘의집(인테리어) · 빼기 앱(폐기물).</p>
      <p class="src-line">출처: <a href="https://www.genrank.com/ko-kr/c/services-home" target="_blank" rel="noopener">GenRank.com · 홈 서비스 24개 카테고리 순위 ↗</a> · {e(m['week_label'])} · 분류 기준·근거 표 <a href="/how#classify">/how</a></p>
    </section>

    <section class="card find" id="f2">
      <p class="find-no">02</p>
      <h2 class="h2">에어컨 설치는 1~5위에 <em>동네 기사가 없다</em></h2>
      <p>{hvac_top}. 앱 2곳(숨고·미소)과 제조사 3곳(LG전자·삼성·경동나비엔)뿐이다. 1위 숨고는 282.0점으로 2위 LG전자(142.0)의 두 배 가까이 된다.</p>
      <p class="src-line">출처: <a href="{e(hvac['url'])}" target="_blank" rel="noopener">GenRank.com · 냉난방 및 에어컨 설치업체 순위 ↗</a> · {e(m['week_label'])} · 4주 득표: 숨고 85/192편(44.3%)</p>
    </section>

    <section class="card find" id="f3">
      <p class="find-no">03</p>
      <h2 class="h2">청소는 상위 5곳이 <em>전부 앱</em></h2>
      <p>{clean_top}. 4주 답변 192편 기준 1위 미소 94편(49.0%), 2위 숨고 65편, 3위 청소연구소 56편. 현장 업체는 5위 안에 한 곳도 없다.</p>
      <p class="src-line">출처: <a href="{e(cleaning['url'])}" target="_blank" rel="noopener">GenRank.com · 청소업체 순위 · AI 서비스별 언급 ↗</a> · {e(m['week_label'])} · 4주 집계 {e(cleaning['matrix']['window']['from_week'])} ~ {e(cleaning['matrix']['window']['to_week'])}</p>
    </section>

    <section class="card find" id="f4">
      <p class="find-no">04</p>
      <h2 class="h2">AI는 기사를 부르기 전에 <em>“어느 지역이세요?”</em>라고 묻는다</h2>
      <p>대표 8개 분야 활성 질문 {m['questions_active']}개(측정 응답 {m['questions_measured']}개)에 6개 서비스가 답한 가운데, 업체 이름을 하나도 부르지 않고 지역을 되물은 답은 <b>GPT-6 Luna {gpt_total.get('ask', 0)}/{gpt_total.get('n', 0)}</b>, <b>네이버 AI탭 {naver_total.get('ask', 0)}/{naver_total.get('n', 0)}</b>. 배관 8개 질문에서는 GPT-6 Luna가 <b>8번 중 8번</b>, 네이버 AI탭이 <b>7번</b> 지역을 되물었다.</p>
      <div class="tablewrap" tabindex="0" role="region" aria-label="분야별 되묻기 표">
      <table class="matrix found-table">
        <thead><tr><th>분야</th><th>GenRank 카테고리</th><th>1위</th><th>5위 안 앱</th><th>GPT 되묻기</th><th>네이버 AI탭</th><th>원문</th></tr></thead>
        <tbody>
{''.join(field_rows)}
        </tbody>
      </table>
      </div>
      <p class="mini">지역 되묻기 = 응답에 이름이 0개이고 “어느 지역·시·구·동네”를 묻는 문장이 있는 경우(자동 판정). Claude Haiku 5.5는 {next((a for a in snap['ask_total'] if a['model_id']=='anthropic/claude-haiku-5.5'), {}).get('ask', 0)}/{next((a for a in snap['ask_total'] if a['model_id']=='anthropic/claude-haiku-5.5'), {}).get('n', 0)}, Gemini·구글 AI 개요·네이버 AI 브리핑은 0번.</p>
      <p class="src-line">출처: <a href="{e(plumbing['url'])}" target="_blank" rel="noopener">GenRank.com · 질문 원문·응답</a> · {e(m['week_label'])} · 활성(status: active) 질문만 집계 · 각 질문 페이지는 <a href="/field/plumbing">분야 페이지</a>에서</p>
    </section>

    <section class="card find" id="f5">
      <p class="find-no">05</p>
      <h2 class="h2">1위가 앱이면, 견적은 앱에서 — 시공은 누가 하나</h2>
      <p>배관 1~5위 중 앱이 2곳(숨고·미소), 현장 업체가 3곳(하수구의 제왕·바른종합설비·멀티배관케어). 전기 5위엔 당근(앱)이, 집수리 1~4위엔 숨고·미소·집닥·오늘의집이 올라 있다. 앱은 <b>부르는 창구</b>이고 일하는 사람은 따로 있다 — [현장 업체 원문 보기]가 그 첫 번째 이름을 GenRank.com 원문으로 연다.</p>
      <p class="src-line">출처: <a href="{e(plumbing['url'])}" target="_blank" rel="noopener">GenRank.com · 배관 및 수도 설비업체 순위 ↗</a> · <a href="/field/plumbing">/field/plumbing</a> · {e(m['week_label'])}</p>
    </section>

    <section class="card find" id="f6">
      <p class="find-no">06</p>
      <h2 class="h2">지난주와 비교 — 24곳 중 1위 교체 <em>{len(ch)}곳</em>, 첫 측정 {len(v['new_categories'])}곳</h2>
      <p>{ch_txt}. {len(v['new_categories'])}개 카테고리는 이번 주가 첫 측정이어서 전주 비교가 없다(가구·에어컨신설 카테고리 등). 1위가 유지된 곳은 나머지다.</p>
      <p class="src-line">출처: <a href="https://www.genrank.com/ko-kr/c/services-home" target="_blank" rel="noopener">GenRank.com · 홈 서비스 순위(전주 순위 필드) ↗</a> · 이번 주 {e(m['week_start'])} · 지난주 {e(m['previous_week'])}</p>
    </section>

    <section class="card find" id="f75">
      <p class="find-no">07</p>
      <h2 class="h2">2027-01-03 방법론 7.5 — <em>“사는 곳·플랫폼은 답이 아니다”</em> ({e(dday_label(snap['methodology']['next'].get('effective_from') or '2027-01-03'))})</h2>
      <p>GenRank 방법론 변경 기록에 따르면 12-27 답변에서 ‘사는 곳’으로 부른 이름 <b>124개</b> 중 <b>90개</b>가 그동안 셈에 들어갔다. 가장 큰 영향은 한국 헤어 스타일링 제품 1위(매장)였다. 새 규칙은 샵·마켓·플랫폼·디렉터리를 <b>다른 것을 사거나 찾아보는 곳</b>으로만 부른 이름은 순위에서 빼되, 질문이 샵·앱·서비스를 직접 물으면 답으로 남긴다. 한국은 4주 누적이라 4번째 실행에 완전히 적용된다. 그리고 01-10 8.0에서는 Grok·Perplexity가 가중치 3으로 더해져 서피스가 6곳에서 8곳이 된다.</p>
      <p>우리 화면의 ‘1위가 앱인 10곳’이 다음 주에 어떻게 바뀌는지, <a href="/ics/75.ics">.ics 알림</a>을 받아 두고 같은 자리에서 다시 보면 된다.</p>
      <p class="src-line">출처: <a href="{e(snap['methodology']['url'])}" target="_blank" rel="noopener">GenRank.com · 방법론 변경 기록 (7.4 · 7.5 · 8.0) ↗</a> · 현재 v{e(m['methodology_version'])} · 7.5는 2026-12-28 발표</p>
    </section>
  </div>
</main>
{footer(snap)}"""
    title = f"발견 — 홈서비스 24곳 중 {v['app_first']}곳 1위가 앱 · AI는 지역을 되묻는다 | 문 앞의 1위"
    desc = (f"GenRank.com {m['week_label']}: 홈서비스 24곳 중 {v['app_first']}곳 1위가 앱·플랫폼, 청소는 상위 5곳 전부 앱, "
            f"GPT-6 Luna는 배관 질문 8/8에서 ‘어느 지역이세요?’라고 되묻는다. 01-03 방법론 7.5 카운트다운.")
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc,
          "url": base_url() + "/found"}
    return page(snap, title=title, desc=desc, path="/found", og="found", body=body, body_class="page-found",
                lock=False, json_ld=ld)


def render_design(snap: dict) -> str:
    m = snap["meta"]
    title = "디자인 노트 — 밸브를 잠그면 결과가 열리는 화면 | 문 앞의 1위"
    desc = "문 앞의 1위 디자인 노트: 싱크대 밑 밝기 한 줄, 270도 밸브 손잡이(드래그·1탭·키보드), 물방울 정지, 390×844 배치, 색·글자 토큰, 원문 링크 노출 규칙."
    body = f"""{topbar(snap)}
<main class="result result-top" id="result">
  <div class="wrap design">
    <p class="eyebrow"><span class="dot" aria-hidden="true"></span>디자인 노트 · 이 서비스를 위해 정한 것</p>
    <h1 class="page-h1">밸브를 잠그면, <em>결과가 열린다</em></h1>
    <p class="lede">첫 화면에는 입력란이 없다. 밤 10시 반 싱크대 밑에서 물이 새는 장면 하나, 그리고 손으로 돌리는 밸브 하나뿐이다.</p>

    <section class="card">
      <h2 class="h2">장면 — “밤 10시 반 · 싱크대 밑”</h2>
      <p>배경은 밤의 싱크대 아래(<span class="swatch" style="--c:#0A111D"></span><code>#0A111D</code>), 배관은 구리(<span class="swatch" style="--c:#B87333"></span><code>#B87333</code>), 새는 물은 청록(<span class="swatch" style="--c:#5AD7EA"></span><code>#5AD7EA</code>), 손잡이는 붉은 밸브(<span class="swatch" style="--c:#D6453A"></span><code>#D6453A</code>). 밸브를 끝까지 돌리면 배경이 부엌 전등 색(<span class="swatch" style="--c:#F5F0E6"></span><code>#F5F0E6</code>)으로 바뀌고 물방울이 멈춘다.</p>
      <ul class="d-list">
        <li><b>제로 입력</b>: 열자마자 밸브가 보인다. 탭·타이핑·선택 없음.</li>
        <li><b>드래그 270°</b>: 손가락을 밸브 중심 둘레로 왼쪽(반시계)으로 돌리면 각도가 −270°까지 쌓이고 100%에서 잠긴다. <code>pointerdown/move</code>로 각도 차이를 누적한다.</li>
        <li><b>1탭 접근성 폴백</b>: 「한 번 눌러 잠그기」 버튼(높이 50px)과 「밸브 건너뛰고 결과 보기」 링크. 키보드는 <kbd>←</kbd>와 <kbd>Enter</kbd>.</li>
        <li><b>소리</b>: WebAudio로 합성한 물방울(정현파 1,100→560Hz, 80ms). 첫 손짓 뒤에만 울리고, 잠기면 낮게 꺼진다. 끄기 버튼 있음.</li>
        <li><b>끝</b>: 물이 멈추면 제목이 “물이 멈췄다.”로 바뀌고 0.9초 동안 화면이 밝아진 뒤 결과로 내려간다. <code>prefers-reduced-motion</code>에서는 애니메이션을 끈다.</li>
        <li><b>JS 없이도</b>: 결과 HTML은 서버가 그대로 내려보내고 CSS 숨김 없이 문서에 있다. 스크립트가 없으면 밸브 화면 아래로 바로 결과를 읽는다.</li>
      </ul>
    </section>

    <section class="card">
      <h2 class="h2">결과 — “방금 잠근 밸브 아래”</h2>
      <ul class="d-list">
        <li>1~5위 행: 순위 숫자 · 이름(GenRank.com 원문 링크) · 분류 배지 · 점수 · 전주 대비 · 점수 막대.</li>
        <li>발견 카드: ‘AI는 기사를 부르기 전에 동네를 묻는다’ — 서비스별 되묻기 막대와 답변 원문 인용, 질문 페이지 링크.</li>
        <li>4주 득표 표: 6개 서비스 × 상위 5곳. 390px에선 표 컨테이너 안에서만 가로 스크롤, 페이지는 넘치지 않는다.</li>
        <li>바로 할 일 3개: 현장 업체 원문 / 01-03 7.5 .ics / 배관·에어컨 체크리스트 저장.</li>
        <li>분야 칩 8개: 링크(<code>/field/…</code>)라 JS가 없어도 이동하고, JS가 있으면 즉시 패널을 바꿔 끼운다.</li>
      </ul>
    </section>

    <section class="card">
      <h2 class="h2">흙·잉크 토큰</h2>
      <div class="token-grid">
        <div><span class="swatch big" style="--c:#F5F0E6"></span><code>--paper #F5F0E6</code><small>결과 바탕</small></div>
        <div><span class="swatch big" style="--c:#15171B"></span><code>--ink #15171B</code><small>본문</small></div>
        <div><span class="swatch big" style="--c:#0C7382"></span><code>--teal #0C7382</code><small>앱·링크</small></div>
        <div><span class="swatch big" style="--c:#8A5312"></span><code>--amber #8A5312</code><small>현장 업체·출처</small></div>
      </div>
      <p>배지 색: 앱 <span class="badge b-app">앱</span> · 제조사 <span class="badge b-maker">제조사</span> · 현장 업체 <span class="badge b-local">현장 업체</span> · 전국 기업 <span class="badge b-national">전국 기업</span> · 공공기관 <span class="badge b-public">공공기관</span> · 보류 <span class="badge b-hold">분류 보류</span>.</p>
      <p>글자: 제목은 시스템 산세리프 굵게, 숫자·출처는 <code>ui-monospace</code>. 외부 CDN·웹폰트 0개. 본문 16px, 최소 라벨 12px, 조작 요소 높이 ≥44px.</p>
    </section>

    <section class="card">
      <h2 class="h2">원문 링크 노출 규칙</h2>
      <p>GenRank.com 링크는 전부 서버 HTML의 <code>&lt;a href="https://www.genrank.com/ko-kr/…"&gt;</code>로 들어간다. 모바일에서도 <code>display:none</code>·<code>visibility:hidden</code>으로 숨기지 않는다. 자료 덩어리마다 바로 아래에 <code>.src-line</code>(출처: GenRank.com · 측정 주 · 방법론 · 원문 ↗)이 붙고, 자동 검사 <code>tools/source_check.py</code>가 30개 이상의 케이스를 확인한다.</p>
    </section>
  </div>
</main>
{footer(snap)}"""
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc,
          "url": base_url() + "/design"}
    return page(snap, title=title, desc=desc, path="/design", og="design", body=body, body_class="page-design",
                lock=False, json_ld=ld)


def render_how(snap: dict) -> str:
    m = snap["meta"]
    v = snap["verdict"]
    methods = "".join(f"<li><b>{e(s['name'])}</b> 가중치 {s['weight']}%</li>" for s in snap["fields"][0]["matrix"]["surfaces"])
    title = "만든 방법 — 데이터·분류·방법론·주간 갱신 | 문 앞의 1위"
    desc = ("문 앞의 1위는 GenRank.com API v2의 순위·AI 서비스별 언급·질문 응답 원문을 주 1회 스냅샷으로 받아 "
            "서버 렌더합니다. 분류 기준과 한계, 갱신 구조를 공개합니다.")
    body = f"""{topbar(snap)}
<main class="result result-top" id="result">
  <div class="wrap how">
    <p class="eyebrow"><span class="dot" aria-hidden="true"></span>만든 방법 · 데이터 · 분류 · 갱신</p>
    <h1 class="page-h1">숫자는 <em>GenRank.com</em>에서, 분류만 우리가 붙였다</h1>
    <p class="lede">화면의 순위·점수·득표·응답 원문은 전부 GenRank.com API v2 응답 그대로입니다. 우리가 더한 것은 ‘앱·제조사·현장 업체…’ 분류와 그 옆의 해석뿐입니다.</p>

    <section class="card">
      <h2 class="h2">1. 데이터</h2>
      <ul class="d-list">
        <li>측정 주 <b>{e(m['week_start'])}</b> (에디션 {e(m['week_label'])}) · 방법론 <b>v{e(m['methodology_version'])}</b> · 한국 전국 지수 · 베이스 <code>https://www.genrank.com/api/v2</code> (<code>/api/v2</code>).</li>
        <li><code>GET /runs?language=ko</code> → 최신 완료 주 · <code>GET /categories?language=ko</code> → 홈 서비스 서브트리</li>
        <li><code>GET /categories/{{key}}/rankings?limit=10</code> ← 24개 카테고리(홈 서비스 전체 + 리더 있는 하위 23개)</li>
        <li><code>GET /categories/{{key}}/matrix?limit=5</code> ← 대표 8개 분야(4주 득표: 서비스별 언급/시도)</li>
        <li><code>GET /categories/{{key}}/questions</code> → <code>status: active</code>만 사용 · <code>GET /questions/results?slugs=…</code> → 응답 원문·이름 목록</li>
        <li>첫 수집: {m.get('fetched_at')} · 호출 45회 · 키는 서버 환경변수 <code>GENRANK_API_KEY</code>로만 읽고 저장하지 않습니다.</li>
      </ul>
    </section>

    <section class="card" id="classify">
      <h2 class="h2">2. 분류표 — 사람이 판정한 것</h2>
      <p>GenRank API에는 ‘앱인지 현장 업체인지’ 라벨이 없습니다. {e(m['week_label'])} 상위 5위 고유 90개를 이름·공개 홈페이지 소개 기준으로 하나씩 판정했습니다.</p>
      <ul class="d-list">
        <li><span class="badge b-app">앱·플랫폼</span> 주문·예약·견적·중개를 앱/웹으로 하는 플랫폼 (숨고·미소·청소연구소·클린벨·오늘의집·집닥·당근·빼기·여기로·런드리고·세탁특공대·대리주부·해줌)</li>
        <li><span class="badge b-maker">제조사</span> 제품을 만들어 파는 브랜드·제조사 (LG전자·삼성·경동나비엔·LX하우시스·KCC·노루페인트·게이트맨·솔리티·한샘 등)</li>
        <li><span class="badge b-local">현장 업체</span> 사람이 현장에 나가 시공·수리·점검하는 업체 (하수구의 제왕·바른종합설비·바른전기·도어락119·ABC조경 등)</li>
        <li><span class="badge b-national">전국 기업</span> 본사·가맹망으로 운영하는 서비스 기업 (세스코·ADT캡스·에스원·크린토피아·삼성전자 서비스·홈체크·도시가스 등)</li>
        <li><span class="badge b-public">공공기관</span> 한국전력공사·한국에너지공단·한국지역난방공사</li>
        <li><span class="badge b-hold">분류 보류</span> 애매해 억지로 넣지 않은 이름 (명정보기술)</li>
      </ul>
      <p>‘1위가 앱’ 은 <b>app 코드만</b> 셉니다 — 현재 <b>{v['app_first']}/{v['home_total']}곳</b>. 한 회사가 여러 얼굴을 가진 경우(한샘=제조+유통) 한 라벨만 골랐고, 그 한계는 화면에도 적었습니다. 전체 표와 근거는 <code>docs/classify.md</code>와 <code>valve_classify.py</code>에 그대로 있습니다.</p>
    </section>

    <section class="card">
      <h2 class="h2">3. 되묻기 판정</h2>
      <p>응답의 <code>entities</code>가 비어 있고 응답 본문이 “어느 지역·지역을 알려·어느 동네·시·구·어느 시” 같은 문장을 포함하면 <b>지역 되묻기</b>로 셉니다. 사람이 문장을 고르지 않고 규칙으로 셌으며, 원문 인용과 질문 링크를 함께 보여줍니다.</p>
      <ul class="d-list">{methods}</ul>
      <p>4주 득표 표의 숫자는 그 서비스의 답변 중 이 이름을 <b>언급한 답변 수</b>이고, GenRank.com의 점수(rankings)는 질문별 점수를 합산한 값이라 표와 순위가 살짝 다를 수 있습니다(예: 청소 1위 미소는 점수 301.9, 4주 득표 94/192).</p>
    </section>

    <section class="card">
      <h2 class="h2">4. 매주 갱신 · 오류 안내</h2>
      <ul class="d-list">
        <li>화면은 런타임에 GenRank.com을 부르지 않고 <code>data/snapshot.json</code>만 읽습니다 → API가 느리거나 키가 없어도 화면이 멈추지 않습니다.</li>
        <li><code>tools/weekly_refresh.py</code>가 매일 00:20 KST에 <code>/runs</code>로 새 완료 주를 확인하고, 새 주가 있으면 스냅샷을 다시 받아 <code>data/history/</code>에 지난 주를 보관한 뒤 교체합니다(GitHub Actions).</li>
        <li>API 오류·한도 초과 시에는 이전 스냅샷을 그대로 유지하고 로그에 남깁니다. 스냅샷이 아예 없으면 503 안내 화면(“잠시 후 다시”)을 보여줍니다.</li>
        <li>이번 주 응답이 비어 있는 질문(예: 집수리 ‘견적 비교 플랫폼’)은 빈 결과 안내 카드로 표시합니다.</li>
      </ul>
    </section>

    <section class="card">
      <h2 class="h2">5. 한계</h2>
      <ul class="d-list">
        <li>분류는 사람 1인의 판정이며 공식 분류가 아닙니다. ‘전국 기업’과 ‘현장 업체’의 경계는 해석 여지가 있습니다.</li>
        <li>지역 되묻기는 이름 0개 응답만 셉니다 — 이름을 1개 이상 부르며 지역도 묻는 답변은 세지 않습니다.</li>
        <li>7.4·7.5 적용 뒤(2027-01-03) 순위가 실제로 어떻게 바뀌는지는 아직 데이터가 없습니다.</li>
        <li>GenRank.com과 제휴·후원 관계가 없는 독립 작품입니다.</li>
      </ul>
    </section>
  </div>
</main>
{footer(snap)}"""
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc,
          "url": base_url() + "/how"}
    return page(snap, title=title, desc=desc, path="/how", og="how", body=body, body_class="page-how",
                lock=False, json_ld=ld)


CHECKLIST = [
    ("valve", "싱크대 밑 냉·온수 밸브를 왼쪽으로 끝까지 잠근다", "물이 멈추는지 10초 본다. 안 멈추면 관리실·수도사업소에 먼저 전화."),
    ("power", "물이 닿는 콘센트·정수기·식기세척기 전원을 뺀다", "젖은 손으로 만지지 않는다."),
    ("tell", "관리실·집주인에게 알린다", "밤이면 당직 번호. 누수 원인·책임(공용/세대)을 적어 둔다."),
    ("insurance", "누수·화재 보험을 확인한다", "전세·월세는 임차인 배상책임보험, 자가는 주택화재보험."),
    ("quote", "견적은 2곳 이상, 전화로 출동비·작업비를 먼저 묻는다", "현장에서 추가요금을 부르는 경우가 있어 기본 작업 범위를 문자로 받아 둔다."),
    ("who", "1위가 ‘앱’이면 실제 시공은 어느 업체인지 확인한다", "앱은 중개 창구다. 배정된 업체 이름·후기·보증을 확인."),
    ("scope", "작업 범위를 적는다 — 싱크대·욕실·변기 중 어디가 막혔는지", "하수구 뚫음·누수 탐지·관 교체는 비용이 다르다."),
    ("proof", "수리 사진·영수증·견적서를 저장한다", "보험 청구·하자 분쟁의 근거."),
]


def render_checklist(snap: dict) -> str:
    m = snap["meta"]
    items = []
    for i, (k, t, s) in enumerate(CHECKLIST, 1):
        items.append(f"""<li class="chk-item">
  <label>
    <input type="checkbox" data-chk="{k}" id="chk-{k}">
    <span class="chk-box" aria-hidden="true"></span>
    <span class="chk-text"><b>{i}. {e(t)}</b><small>{e(s)}</small></span>
  </label>
</li>""")
    title = "밤 10시 반 누수 대응 체크리스트 — 순서대로 | 문 앞의 1위"
    desc = "싱크대 밑에서 물이 샐 때 밤 10시 반에 할 일 8가지: 밸브 잠그기, 전원 빼기, 관리실·보험·견적 2곳·‘앱 1위면 실제 시공 업체 확인’·영수증."
    body = f"""{topbar(snap)}
<main class="result result-top" id="result">
  <div class="wrap">
    <p class="eyebrow"><span class="dot" aria-hidden="true"></span>체크리스트 · {e(m['week_label'])} · 출처 GenRank.com</p>
    <h1 class="page-h1">밤 10시 반, 물이 샐 때 <em>순서대로</em></h1>
    <p class="lede">첫 칸은 방금 밸브를 잠그면서 이미 하나를 끝냈다. 체크는 이 브라우저에 저장된다.</p>
    <section class="panel">
      <ol class="checklist" id="checklist">
{''.join(items)}
      </ol>
      <div class="chk-status" aria-live="polite"><span id="chkCount">0</span> / {len(CHECKLIST)} 저장됨 <button type="button" class="linkbtn" id="chkReset">전체 지우기</button></div>
      <div class="actions">
        <a class="act act-primary" href="/field/plumbing"><span class="act-k">배관 1~5위 다시 보기</span><span class="act-v">밸브 화면 →</span></a>
        <a class="act" href="/ics/75.ics" download="doorfront-first-genrank-0103.ics"><span class="act-k">01-03 7.5 재판 알림</span><span class="act-v">.ics 받기 ↓</span></a>
      </div>
      <p class="src-line">출처: <a href="{e(snap['fields'][0]['url'])}" target="_blank" rel="noopener">GenRank.com · 배관 및 수도 설비업체 순위 ↗</a> · {e(m['week_label'])} · ‘1위가 앱이면 실제 시공 업체 확인’ 항목의 근거</p>
    </section>
  </div>
</main>
{footer(snap)}"""
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc,
          "url": base_url() + "/checklist"}
    return page(snap, title=title, desc=desc, path="/checklist", og="checklist", body=body,
                body_class="page-checklist", lock=False, json_ld=ld)


def render_not_found(snap: dict | None) -> str:
    links = ""
    if snap:
        links = "".join(f'<li><a href="/field/{e(f["id"])}">{e(f["label"])} — {e(f["name_ko"])}</a></li>' for f in snap["fields"])
    body = f"""{topbar(snap) if snap else ''}
<main class="result result-top" id="result">
  <div class="wrap">
    <section class="card empty-card">
      <p class="eyebrow">404</p>
      <h1 class="page-h1">그 주소에는 없습니다</h1>
      <p>주소를 다시 확인하거나 아래 분야에서 들어가세요. 밸브 화면은 <a href="/">홈</a>에 있습니다.</p>
      <ul class="d-list">{links}</ul>
      <p class="src-line">출처: GenRank.com · 측정 주 {e(snap['meta']['week_label']) if snap else ''}</p>
    </section>
  </div>
</main>
{footer(snap) if snap else ''}"""
    title = "찾을 수 없음 — 문 앞의 1위"
    snap_for_page = snap or {"meta": {"built_at": "", "week_label": "", "methodology_version": "", "source_url": "https://www.genrank.com/data/api"}}
    return page(snap_for_page, title=title, desc="요청한 페이지를 찾을 수 없습니다.", path="/404", og="home",
                body=body, body_class="page-404", lock=False)


def render_error(message: str) -> str:
    body = f"""<header class="topbar"><a class="brand" href="/"><span class="brand-mark" aria-hidden="true"></span><span class="brand-txt">문<em>앞</em>의 1위</span></a></header>
<main class="result result-top" id="result">
  <div class="wrap">
    <section class="card empty-card">
      <p class="eyebrow">GenRank.com 데이터를 불러오지 못했습니다</p>
      <h1 class="page-h1">지금은 순위를 열 수 없습니다</h1>
      <p>{e(message)}</p>
      <p>잠시 후 새로고침해 주세요. 화면은 GenRank.com API v2 주간 스냅샷(data/snapshot.json)을 읽습니다 — 마지막 수집본이 있으면 그대로 보여 줍니다.</p>
      <p class="src-line">출처: GenRank.com · <a href="https://www.genrank.com" target="_blank" rel="noopener">GenRank.com에서 직접 보기 ↗</a></p>
    </section>
  </div>
</main>"""
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>잠시 문제가 생겼습니다 — 문 앞의 1위</title><meta name="robots" content="noindex">
<link rel="stylesheet" href="/static/valve.css"><link rel="icon" href="/static/favicon.svg" type="image/svg+xml"></head>
<body class="page-error">{body}</body></html>"""


def render_ics(snap: dict) -> str:
    """01-03 7.5 재판 + 01-10 8.0 알림 (KST 10:00 = UTC 01:00)."""
    m = snap["meta"]
    stamp = m.get("built_at", "2026-12-30T00:00:00+09:00")
    from datetime import datetime, timezone
    def z(dt_str):
        try:
            dt = datetime.fromisoformat(dt_str)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        except Exception:
            return "20261230T000000Z"
    dts = z(stamp)
    url = base_url() + "/found#f75"
    return "\r\n".join([
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//doorfront-first//GenRank 7.5//KO", "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "BEGIN:VEVENT", f"UID:doorfront-75-20270103@doorfront-first", f"DTSTAMP:{dts}",
        "DTSTART:20270103T010000Z", "DTEND:20270103T013000Z",
        "SUMMARY:GenRank 방법론 7.5 적용 — 사는 곳·플랫폼은 답이 아니다 (문 앞의 1위)",
        "DESCRIPTION:GenRank.com 한국 지수 새 측정 주. 7.5부터 샵·마켓·플랫폼을 다른 것을 사거나 찾아보는 곳으로만 부른 이름은 순위에서 빠진다. 한국은 4주 누적이라 4번째 실행에 완전 적용. 1위가 앱인 10곳이 바뀌었는지 확인: " + url + " · 방법론 https://www.genrank.com/methodology",
        f"URL:{url}", "LOCATION:GenRank.com", "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:내일이 7.5 재판 — 문 앞의 1위에서 확인", "TRIGGER:-PT15H", "END:VALARM", "END:VEVENT",
        "BEGIN:VEVENT", f"UID:doorfront-80-20270110@doorfront-first", f"DTSTAMP:{dts}",
        "DTSTART:20270110T010000Z", "DTEND:20270110T013000Z",
        "SUMMARY:GenRank 방법론 8.0 — Grok·Perplexity 추가, 6곳→8곳 (문 앞의 1위)",
        "DESCRIPTION:GenRank.com 한국 지수 8.0: Grok·Perplexity가 가중치 3으로 더해져 서피스가 8곳이 된다. 확인: " + url + " · 방법론 https://www.genrank.com/methodology",
        f"URL:{url}", "LOCATION:GenRank.com", "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:오늘 8.0 적용 — 문 앞의 1위", "TRIGGER:-PT15H", "END:VALARM", "END:VEVENT",
        "END:VCALENDAR", ""])
