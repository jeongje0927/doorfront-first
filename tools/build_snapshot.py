#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""문 앞의 1위 — 원자료(data/raw/<week>/) → 화면용 스냅샷(data/snapshot.json).

API 호출 없음. 모든 숫자는 GenRank.com API v2 응답에서 그대로 온다.
분류(앱/제조사/현장 업체…)만 valve_classify.py 의 사람 판정 표에서 붙인다.

사용법:
    python3 tools/build_snapshot.py                 # 최신 data/raw/<week>/
    python3 tools/build_snapshot.py --week 2026-12-27
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.dirname(HERE)
sys.path.insert(0, APP_DIR)

from valve_classify import classify, LABELS  # noqa: E402

RAW_ROOT = os.path.join(APP_DIR, "data", "raw")
SNAP = os.path.join(APP_DIR, "data", "snapshot.json")
KST = timezone(timedelta(hours=9))

# 대표 8개 분야 — 화면 순서와 짧은 이름
FIELD_META = [
    ("plumbing", "services-home-plumbing", "배관·누수", "물이 샌다"),
    ("hvac", "services-home-hvac", "에어컨·냉난방", "에어컨이 안 시원하다"),
    ("electrical", "services-home-electrical", "전기", "누전·차단기가 내려갔다"),
    ("locksmith", "services-home-locksmith", "열쇠·도어락", "도어락이 말을 안 듣는다"),
    ("cleaning", "services-home-cleaning", "청소", "입주 청소를 맡겨야 한다"),
    ("handyman", "services-home-handyman", "집수리", "수전·문손잡이를 고쳐야 한다"),
    ("move-in", "services-home-move-in", "입주 시공·점검", "사전점검·줄눈을 맡겨야 한다"),
    ("junk-removal", "services-home-junk-removal", "폐기물 수거", "큰 가구를 버려야 한다"),
]

SURFACE_KO = {
    "openai/gpt-6-luna": "GPT-6 Luna",
    "serpapi/naver-ai-mode": "네이버 AI탭",
    "serpapi/naver-ai-overview": "네이버 AI 브리핑",
    "anthropic/claude-haiku-5.5": "Claude Haiku 5.5",
    "google/gemini-3.5-flash-lite": "Gemini 3.5 Flash-Lite",
    "serpapi/google-ai-overview": "구글 AI 개요",
}

ASK_RE = re.compile(r"(어느\s*지역|지역을?\s*알려|어느\s*동네|시[·\s]*구|어느\s*시|동네만|지역이\s*어디|어디\s*쪽|어느\s*구|지역을\s*알려주시면|어느 지역에서)")


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def week_label(ws: str) -> str:
    y, m, d = ws.split("-")
    return f"{y}년 {int(m)}월 {int(d)}일 주"


def iso_week(ws: str) -> str:
    dt = datetime.strptime(ws, "%Y-%m-%d").date()
    y, w, _ = dt.isocalendar()
    return f"{y}-{w:02d}"


def norm_quote(t: str, n: int = 150) -> str:
    t = re.sub(r"\s+", " ", (t or "")).strip()
    t = t.replace("**", "")
    return (t[:n] + "…") if len(t) > n else t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--week")
    args = ap.parse_args()
    weeks = sorted(os.listdir(RAW_ROOT))
    week = args.week or weeks[-1]
    raw = os.path.join(RAW_ROOT, week)
    comp = load(os.path.join(raw, "_complete.json"))
    cats_doc = load(os.path.join(raw, "categories.json"))
    cats_by_key = {c["key"]: c for c in cats_doc["categories"]}
    methodology = load(os.path.join(raw, "methodology.json"))

    field_keys = {k for _, k, _, _ in FIELD_META}
    field_by_key = {k: fid for fid, k, _, _ in FIELD_META}

    def row(r, week_prev):
        c = classify(r["name"])
        prev = r.get("previous_rank")
        delta = None if prev is None else prev - r["rank"]
        return {
            "rank": r["rank"], "name": r["name"], "slug": r["slug"], "score": round(float(r["score"]), 1),
            "previous_rank": prev, "delta": delta,
            "cls": c["code"], "cls_short": c["short"], "cls_long": c["long"], "tone": c["tone"],
            "cls_note": c["note"], "cls_conf": c["confidence"],
        }

    # ---------- 24개 홈서비스 카테고리 ----------
    categories = []
    for key in comp["home_categories"]:
        rk = load(os.path.join(raw, "rankings", f"{key}.json"))
        meta_c = rk["category"]
        top = [row(r, rk.get("previous_week")) for r in rk["rankings"][:10]]
        top5 = top[:5]
        prev_week = rk.get("previous_week")
        prev_first = None
        if prev_week:
            cand = [r for r in top if r["previous_rank"] == 1]
            if cand:
                prev_first = cand[0]["name"]
            elif top and top[0]["previous_rank"] == 1:
                prev_first = top[0]["name"]
        app_all = [r for r in top5 if r["cls"] == "app"]
        app_top3 = [r for r in top5[:3] if r["cls"] == "app"]
        cat = {
            "key": key,
            "name_ko": meta_c["name_ko"],
            "level": meta_c.get("level"),
            "is_umbrella": key == "services-home",
            "is_field": key in field_keys,
            "field_id": field_by_key.get(key),
            "questions": cats_by_key.get(key, {}).get("questions"),
            "brands": rk.get("total"),
            "week_start": rk.get("week_start"),
            "previous_week": prev_week,
            "prev_first": prev_first,
            "first_changed": bool(prev_first and top and prev_first != top[0]["name"]),
            "top": top,
            "top5": top5,
            "app_first": bool(top and top[0]["cls"] == "app"),
            "app_top3_count": len(app_top3),
            "app_top5_count": len(app_all),
            "local_top5_count": sum(1 for r in top5 if r["cls"] == "local"),
            "first_local": next((r for r in top5 if r["cls"] == "local"), None),
            "url": f"https://www.genrank.com/ko-kr/c/{key}",
        }
        categories.append(cat)

    # 정렬: 전체(umbrella) 먼저 → 1위가 앱인 곳 → 앱이 top5에 많은 곳 → 이름
    categories.sort(key=lambda c: (0 if c["is_umbrella"] else 1, 0 if c["app_first"] else 1,
                                   -c["app_top5_count"], c["name_ko"]))

    verdict = {
        "home_total": len(categories),
        "app_first": sum(1 for c in categories if c["app_first"]),
        "app_first_list": [{"key": c["key"], "name_ko": c["name_ko"], "leader": c["top"][0]["name"]}
                           for c in categories if c["app_first"]],
        "app_any_top3": sum(1 for c in categories if c["app_top3_count"] > 0),
        "app_any_top5": sum(1 for c in categories if c["app_top5_count"] > 0),
        "local_first": sum(1 for c in categories if c["top"][0]["cls"] == "local"),
        "maker_first": sum(1 for c in categories if c["top"][0]["cls"] == "maker"),
        "national_first": sum(1 for c in categories if c["top"][0]["cls"] == "national"),
        "public_first": sum(1 for c in categories if c["top"][0]["cls"] == "public"),
        "hold_first": sum(1 for c in categories if c["top"][0]["cls"] == "hold"),
        "first_changes": [{"key": c["key"], "name_ko": c["name_ko"], "prev": c["prev_first"],
                           "now": c["top"][0]["name"], "now_cls": c["top"][0]["cls_short"]}
                          for c in categories if c["first_changed"]],
        "new_categories": [c["key"] for c in categories if c["previous_week"] is None],
    }

    # ---------- 대표 8개 분야 (matrix + 질문 원문 + 되묻기 증거) ----------
    fields = []
    all_q = []
    tot_ask = defaultdict(lambda: {"n": 0, "zero": 0, "ask": 0})
    for fid, key, label, moment in FIELD_META:
        cat = next(c for c in categories if c["key"] == key)
        mx = load(os.path.join(raw, "matrix", f"{fid}.json"))
        surfaces = [{"model_id": s["model_id"], "name": SURFACE_KO.get(s["model_id"], s["name"]),
                     "weight": s.get("weight")} for s in mx["surfaces"]]
        mrows = []
        for r in mx["rows"][:5]:
            cells = {c["model_id"]: {"mentions": c["mentions"], "trials": c["trials"]} for c in r["cells"]}
            mrows.append({
                "rank": r["rank"], "name": r["name"], "slug": r["slug"],
                "total": r["total"],
                "pct": round(100.0 * r["total"]["mentions"] / r["total"]["trials"], 1) if r["total"]["trials"] else None,
                "cells": cells,
            })
        qdoc = load(os.path.join(raw, "questions", f"{fid}.json"))
        active = [q for q in qdoc.get("questions") or [] if q.get("status") == "active"]
        resdoc = load(os.path.join(raw, "results", f"{fid}.json"))
        res_by_slug = {r["question"]["slug"]: r for r in resdoc.get("results") or []}

        surf_stats = {s["model_id"]: {"model_id": s["model_id"], "name": s["name"], "weight": s["weight"],
                                      "n": 0, "zero": 0, "ask": 0, "sample_q": None, "sample_slug": None, "sample_quote": None}
                      for s in surfaces}
        named_counter = Counter()
        qlist = []
        for q in active:
            r = res_by_slug.get(q["slug"])
            qrow = {"slug": q["slug"], "text": q["text"], "url": f"https://www.genrank.com/ko-kr/q/{q['slug']}",
                    "measured": bool(r) and bool(r.get("responses")), "responses": []}
            if r:
                for resp in r.get("responses") or []:
                    mid = resp["model_id"]
                    ents = [e for e in (resp.get("entities") or []) if e.get("role") != "place"]
                    txt = resp.get("response_text") or ""
                    asks = bool(ents) is False and bool(ASK_RE.search(txt))
                    st = surf_stats.setdefault(mid, {"model_id": mid, "name": SURFACE_KO.get(mid, mid), "weight": None,
                                                      "n": 0, "zero": 0, "ask": 0, "sample_q": None, "sample_slug": None, "sample_quote": None})
                    st["n"] += 1
                    tot_ask[mid]["n"] += 1
                    if not ents:
                        st["zero"] += 1
                        tot_ask[mid]["zero"] += 1
                    if asks:
                        st["ask"] += 1
                        tot_ask[mid]["ask"] += 1
                        if st["sample_q"] is None:
                            st["sample_q"] = q["text"]
                            st["sample_slug"] = q["slug"]
                            st["sample_quote"] = norm_quote(txt, 170)
                    for e in ents:
                        named_counter[e.get("name") or ""] += 1
                    qrow["responses"].append({"model_id": mid, "name": SURFACE_KO.get(mid, mid),
                                              "n_entities": len(ents),
                                              "entities": [e.get("name") for e in ents[:4]],
                                              "asks_region": asks,
                                              "quote": norm_quote(txt, 170) if asks else None})
            qlist.append(qrow)
            all_q.append(dict(qrow, field_id=fid, field_label=label, category_key=key,
                              category_name=cat["name_ko"]))

        ask_summary = []
        for s in surfaces:
            st = surf_stats[s["model_id"]]
            ask_summary.append(st)
        ask_summary.sort(key=lambda x: -x["ask"])

        fields.append({
            "id": fid, "category_key": key, "name_ko": cat["name_ko"], "label": label, "moment": moment,
            "top5": cat["top5"], "top10": cat["top"], "first_local": cat["first_local"],
            "app_top5_count": cat["app_top5_count"], "app_first": cat["app_first"],
            "prev_first": cat["prev_first"], "first_changed": cat["first_changed"],
            "matrix": {"window": mx.get("window"), "surfaces": surfaces, "rows": mrows},
            "questions_total": qdoc.get("total"), "questions_active": len(active),
            "questions_measured": sum(1 for q in qlist if q["measured"]),
            "questions_empty": [q["slug"] for q in qlist if not q["measured"]],
            "questions": qlist,
            "ask_summary": ask_summary,
            "named_top": [{"name": n, "n": c} for n, c in named_counter.most_common(8)],
            "url": cat["url"],
        })

    total_ask = [{"model_id": mid, "name": SURFACE_KO.get(mid, mid), **v} for mid, v in tot_ask.items()]
    total_ask.sort(key=lambda x: -x["ask"])

    # ---------- 방법론 ----------
    next7 = methodology.get("next") or {}
    ch80 = next((c for c in methodology.get("changelog", []) if c.get("version") == "8.0"), {})
    ch75 = next((c for c in methodology.get("changelog", []) if c.get("version") == "7.5"), {})
    ch74 = next((c for c in methodology.get("changelog", []) if c.get("version") == "7.4"), {})
    method = {
        "current": (methodology.get("current") or {}).get("version"),
        "effective_from": (methodology.get("current") or {}).get("effective_from"),
        "next": {"version": next7.get("version"), "effective_from": next7.get("effective_from"),
                 "announced": next7.get("announced")},
        "v8": {"version": ch80.get("version"), "date": ch80.get("date")},
        "v75": {"version": ch75.get("version"), "date": ch75.get("date")},
        "v74": {"version": ch74.get("version"), "date": ch74.get("date")},
        "url": "https://www.genrank.com/methodology",
    }

    snapshot = {
        "meta": {
            "site": "문 앞의 1위",
            "slug": "doorfront-first",
            "week_start": week,
            "week_label": week_label(week),
            "week_edition": iso_week(week),
            "previous_week": next((c["previous_week"] for c in categories if c["previous_week"]), None),
            "methodology_version": comp.get("methodology_version"),
            "fetched_at": comp.get("fetched_at"),
            "built_at": datetime.now(KST).isoformat(timespec="seconds"),
            "source": "GenRank.com API v2",
            "source_url": "https://www.genrank.com/data/api",
            "questions_active": sum(f["questions_active"] for f in fields),
            "questions_measured": sum(f["questions_measured"] for f in fields),
            "fields": [{"id": fid, "category_key": key, "label": label, "moment": moment}
                       for fid, key, label, moment in FIELD_META],
        },
        "verdict": verdict,
        "categories": categories,
        "fields": fields,
        "ask_total": total_ask,
        "methodology": method,
    }

    with open(SNAP, "w", encoding="utf-8") as f:
        json.dump(snapshot, f, ensure_ascii=False, separators=(",", ":"))
    print("wrote", SNAP, f"{os.path.getsize(SNAP) / 1024:.0f} KB")
    print("verdict:", {k: v for k, v in verdict.items() if isinstance(v, (int, float))})
    print("first_changes:", [(x["name_ko"], x["prev"], "→", x["now"]) for x in verdict["first_changes"]])
    print("ask_total:", [(a["name"], a["ask"], "/", a["n"]) for a in total_ask])
    for f_ in fields:
        print(f"  {f_['label']}: app_top5={f_['app_top5_count']} first_local={f_['first_local']['name'] if f_['first_local'] else None} q={f_['questions_measured']}/{f_['questions_active']}")

    # ---------- docs/classify.md ----------
    docs = os.path.join(APP_DIR, "docs")
    os.makedirs(docs, exist_ok=True)
    L = ["# 문 앞의 1위 — 엔티티 분류표 (사람 판정 · 근거 병기)\n",
         f"- 대상: GenRank.com API v2 `{week}` 주 · 홈서비스 24개 카테고리 상위 5위(고유 {sum(1 for _ in {r['name'] for c in categories for r in c['top5']})}개)",
         "- 숫자(순위·점수·득표)는 API 응답 그대로이고, **분류만** `valve_classify.py` 의 사람 판정 표에서 붙입니다.",
         "- 자동 집계 스크립트는 `tools/build_snapshot.py` → `data/snapshot.json`.\n",
         "## 판정 기준\n",
         "| 코드 | 화면 라벨 | 기준 |", "|---|---|---|"]
    for code, lab in LABELS.items():
        crit = {"app": "주문·예약·견적·중개를 앱/웹으로 하는 플랫폼",
                "maker": "제품을 만들어 파는 브랜드·제조사(본사)",
                "local": "사람이 현장에 나가 시공·수리·점검하는 업체(지역·전문)",
                "national": "전국 본사·가맹망으로 운영하는 서비스 기업(방역·보안·세탁·서비스센터·가스)",
                "public": "공공기관·공기업", "hold": "위 어디로 넣기 애매해 판정 보류"}[code]
        L.append(f"| `{code}` | {lab['long']} | {crit} |")
    L.append("\n## 24개 카테고리 1위 분류 집계\n")
    L.append(f"- 1위가 **앱·플랫폼**: **{verdict['app_first']} / {verdict['home_total']}** ({verdict['app_first'] * 100 / verdict['home_total']:.1f}%)")
    L.append(f"- 상위 3위 안에 앱·플랫폼이 하나 이상: **{verdict['app_any_top3']} / {verdict['home_total']}**")
    L.append(f"- 상위 5위 안에 앱·플랫폼이 하나 이상: **{verdict['app_any_top5']} / {verdict['home_total']}**")
    L.append(f"- 1위 분류 분포 — 앱 {verdict['app_first']} · 현장 업체 {verdict['local_first']} · 제조사 {verdict['maker_first']} · 전국 기업 {verdict['national_first']} · 공공 {verdict['public_first']} · 보류 {verdict['hold_first']}\n")
    L.append("## 전체 분류표 (고유 엔티티)\n")
    L.append("| 엔티티 | 분류 | 근거 | 확실도 | 나온 곳 |")
    L.append("|---|---|---|---|---|")
    ent_locs = defaultdict(list)
    for c in categories:
        for r in c["top5"]:
            ent_locs[r["name"]].append(f"{c['name_ko']} #{r['rank']}")
    for name in sorted(ent_locs, key=lambda n: (LABELS[classify(n)["code"]]["long"], n)):
        cl = classify(name)
        L.append(f"| {name} | [{cl['long']}] | {cl['note']} | { {'high': '확실', 'med': '추정', 'low': '낮음'}[cl['confidence']] } | {', '.join(ent_locs[name])} |")
    L.append("\n## 한계\n")
    L.append("- 이름·공개 홈페이지 소개 기준 사람 1인의 판정이며 공식 사업자 분류가 아닙니다.")
    L.append("- 클린벨(cleanbell.co.kr), 여기로(yeogiro24.co.kr), 홈체크(homecheck.kr), 도어락119(doorlock119.com)는 공개 홈페이지로 확인했습니다.")
    L.append("- 한 회사가 여러 얼굴을 가진 경우(예: 한샘 = 제조+유통) 한 라벨만 골랐습니다. 애매한 이름은 `hold`(분류 보류)로 두었습니다.")
    L.append("- '1위가 앱' 은 `app` 코드만 셉니다. 전국 서비스 기업(national)과 제조사(maker)는 앱에 넣지 않았습니다.")
    with open(os.path.join(docs, "classify.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("wrote docs/classify.md")


if __name__ == "__main__":
    main()
