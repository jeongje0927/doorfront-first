# -*- coding: utf-8 -*-
"""문 앞의 1위 — 스냅샷 로더와 조회 도우미 (Flask 앱이 읽는 유일한 데이터 입구).

화면의 모든 숫자는 data/snapshot.json (GenRank.com API v2 응답에서 만든 것)만 읽는다.
런타임에 GenRank.com 을 호출하지 않는다 → 지연·키 노출 위험 없음. 주 1회 weekly_refresh 가 갱신.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone, timedelta
from urllib.parse import quote

APP_DIR = os.path.dirname(os.path.abspath(__file__))
SNAP_PATH = os.path.join(APP_DIR, "data", "snapshot.json")
KST = timezone(timedelta(hours=9))

GENRANK = "https://www.genrank.com"
_UNSET = object()


def base_url() -> str:
    return (os.environ.get("PUBLIC_BASE_URL") or "https://doorfront-first.vercel.app").rstrip("/")


def genrank_entity_url(slug: str) -> str:
    return f"{GENRANK}/ko-kr/e/{quote(str(slug), safe='')}"


def genrank_q_url(slug: str) -> str:
    return f"{GENRANK}/ko-kr/q/{quote(str(slug), safe='')}"


def genrank_c_url(key: str) -> str:
    return f"{GENRANK}/ko-kr/c/{quote(str(key), safe='')}"


def now_kst() -> datetime:
    return datetime.now(KST)


def today_kst_str() -> str:
    return now_kst().strftime("%Y-%m-%d")


class SnapshotMissing(Exception):
    pass


_cache = {"mtime": None, "data": None}


def load_snapshot() -> dict:
    try:
        mt = os.path.getmtime(SNAP_PATH)
    except OSError as exc:
        raise SnapshotMissing("data/snapshot.json 이 없습니다") from exc
    if _cache["mtime"] != mt or _cache["data"] is None:
        try:
            with open(SNAP_PATH, encoding="utf-8") as f:
                _cache["data"] = json.load(f)
        except Exception as exc:  # JSON 깨짐 → 안내 화면
            raise SnapshotMissing("data/snapshot.json 을 읽지 못했습니다") from exc
        _cache["mtime"] = mt
    return _cache["data"]


def get_field(snap: dict, fid: str):
    return next((f for f in snap["fields"] if f["id"] == fid), None)


def get_category(snap: dict, key: str):
    return next((c for c in snap["categories"] if c["key"] == key), None)


def get_question(snap: dict, slug: str):
    for f in snap["fields"]:
        for q in f["questions"]:
            if q["slug"] == slug:
                return q, f
    return None, None


def days_until(date_str: str) -> int:
    target = datetime.strptime(date_str, "%Y-%m-%d").date()
    return (target - now_kst().date()).days


def dday_label(date_str: str) -> str:
    d = days_until(date_str)
    if d > 0:
        return f"D-{d}"
    if d == 0:
        return "D-DAY"
    return f"D+{-d}"


def delta_label(r: dict) -> tuple[str, str]:
    """(문구, css class) — 전주 순위 대비."""
    prev = r.get("previous_rank")
    if prev is None:
        return ("이번 주 첫 측정", "new")
    if r["rank"] < prev:
        return (f"전주 {prev}위 → {r['rank']}위 ▲{prev - r['rank']}", "up")
    if r["rank"] > prev:
        return (f"전주 {prev}위 → {r['rank']}위 ▼{r['rank'] - prev}", "down")
    return (f"전주 {prev}위 유지", "flat")


def gpt_and_naver(field: dict) -> dict:
    """되묻기 대표 두 서피스 요약."""
    out = {}
    for a in field["ask_summary"]:
        if a["model_id"] == "openai/gpt-6-luna":
            out["gpt"] = a
        elif a["model_id"] == "serpapi/naver-ai-mode":
            out["naver"] = a
    return out


def first_question_with_quote(field: dict, model_id: str):
    for q in field["questions"]:
        for r in q["responses"]:
            if r["model_id"] == model_id and r.get("asks_region") and r.get("quote"):
                return q, r
    return None, None


def field_hook(field: dict) -> str:
    """분야 한 줄 요약 (숫자는 전부 스냅샷에서 계산)."""
    top5 = field["top5"]
    app_n = field["app_top5_count"]
    fl = field.get("first_local")
    if app_n == 5:
        return "상위 5곳이 전부 앱·플랫폼 — 현장 업체는 6위 밖에 있습니다."
    if not fl:
        kinds = {}
        for r in top5:
            kinds[r["cls_long"]] = kinds.get(r["cls_long"], 0) + 1
        parts = " + ".join(f"{k} {v}" for k, v in kinds.items())
        return f"1~5위에 현장 업체가 없습니다 — {parts}."
    name = top5[0]["name"]
    if app_n == 0:
        return f"1위는 {name}({top5[0]['cls_short']}) — 상위 5곳에 앱은 없습니다."
    return (f"상위 5곳 중 {app_n}곳({app_n * 20}%)이 앱 — 실제 현장 업체는 "
            f"{fl['rank']}위 {fl['name']}부터.")


def short_entity_names(items, n=4) -> str:
    return " · ".join(f"{x['name']} {x['n']}회" for x in items[:n])


def short_surface(name: str) -> str:
    return {"GPT-6 Luna": "GPT", "네이버 AI 브리핑": "네이버\n브리핑", "Claude Haiku 5.5": "Claude",
            "Gemini 3.5 Flash-Lite": "Gemini", "구글 AI 개요": "구글\n개요", "네이버 AI탭": "네이버\n탭"}.get(name, name)
