#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""문 앞의 1위 — GenRank.com API v2 스냅샷 수집기 (원자료 → data/raw/<week>/).

키는 환경변수 GENRANK_API_KEY 로만 읽는다. 값은 출력·저장하지 않는다(로그에도 남기지 않는다).
호출 수(2026-12-30 첫 수집 기준):
  /runs, /methodology, /models, /categories                     4회
  /categories/{key}/rankings?limit=10  (홈서비스 24개 카테고리)  24회
  /categories/{key}/matrix?limit=5     (대표 8개 분야)           8회
  /categories/{key}/questions          (대표 8개 분야)           8회
  /questions/results?slugs=...         (활성 질문 일괄, 질문당 1건) 질문 수만큼 차감
분당 30회 한도를 지키려고 호출 사이 2.2초 쉰다. 429면 Retry-After 만큼 기다려 최대 3번 재시도.

사용법:
    GENRANK_API_KEY="$GENRANK_API_KEY" python3 tools/fetch_snapshot.py
    python3 tools/fetch_snapshot.py --from-dir /path/to/raw   # API 없이 기존 원자료로 재구성
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone, timedelta

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.dirname(HERE)
RAW_ROOT = os.path.join(APP_DIR, "data", "raw")
BASE = os.environ.get("GENRANK_API_BASE", "https://www.genrank.com/api/v2").rstrip("/")
PACE = float(os.environ.get("GENRANK_PACE", "2.2"))
KST = timezone(timedelta(hours=9))

# 대표 8개 분야: (field id, 카테고리 key, 화면 이름)
FIELDS = [
    ("plumbing", "services-home-plumbing", "배관·누수"),
    ("hvac", "services-home-hvac", "에어컨·냉난방"),
    ("electrical", "services-home-electrical", "전기"),
    ("locksmith", "services-home-locksmith", "열쇠·도어락"),
    ("cleaning", "services-home-cleaning", "청소"),
    ("handyman", "services-home-handyman", "집수리"),
    ("move-in", "services-home-move-in", "입주 시공·점검"),
    ("junk-removal", "services-home-junk-removal", "폐기물 수거"),
]
UMBRELLA = "services-home"


class Fetcher:
    def __init__(self, week_hint=None):
        self.key = (os.environ.get("GENRANK_API_KEY") or "").strip()
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/json",
            "User-Agent": "doorfront-first/1.0 (GenRank API v2 snapshot)",
        })
        self.calls = 0
        self.sleep_between = PACE
        self.quota = []

    def get(self, path: str, params: dict | None = None):
        if not self.key:
            raise SystemExit("GENRANK_API_KEY 환경변수가 없습니다 (vault 명명 비밀값으로만 설정).")
        url = f"{BASE}/{path.lstrip('/')}"
        last = None
        for attempt in range(4):
            r = self.session.get(url, params=params, timeout=40,
                                 headers={"Authorization": f"Bearer {self.key}"})
            self.calls += 1
            q = {k: v for k, v in r.headers.items() if k.lower().startswith(("x-quota", "x-ratelimit", "retry-after"))}
            self.quota.append({"t": datetime.now(KST).isoformat(timespec="seconds"), "path": path,
                               "status": r.status_code, **q})
            if r.status_code == 200:
                if self.sleep_between:
                    time.sleep(self.sleep_between)
                return r.json()
            last = r
            if r.status_code == 429 or r.status_code >= 500:
                ra = r.headers.get("Retry-After")
                wait = float(ra) if ra and ra.isdigit() else min(65, 5 * (attempt + 1) + 2)
                print(f"  {r.status_code} {path} — {wait:.0f}s 대기 후 재시도", flush=True)
                time.sleep(wait)
                continue
            break
        raise RuntimeError(f"API 오류 {last.status_code if last is not None else '?'} @ {path}: "
                           f"{(last.text if last is not None else '')[:200]}")

    def quota_headers(self):
        """마지막 응답의 잔여 한도(값은 헤더 숫자만)."""
        q = self.quota[-1] if self.quota else {}
        return {k.lower(): v for k, v in q.items() if k.lower().startswith("x-quota")}


def dump(path: str, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False)


def latest_completed_week(runs_doc: dict) -> tuple[str, str]:
    """완료된 national·ko 주간 측정 중 가장 최신 주와 방법론 버전."""
    best = None
    for r in runs_doc.get("runs") or []:
        if r.get("scope") != "national" or r.get("language") != "ko":
            continue
        if r.get("status") != "completed" or not r.get("week_start"):
            continue
        k = (r["week_start"], r.get("completed_at") or "")
        if best is None or k > best[0]:
            best = (k, r)
    if not best:
        raise RuntimeError("/runs 에서 완료된 한국 national 측정 주를 찾지 못했습니다.")
    run = best[1]
    ver = run.get("methodology_version") or runs_doc.get("meta", {}).get("methodology_version") or ""
    return run["week_start"], ver


def home_service_categories(categories_doc: dict) -> list[dict]:
    cats = categories_doc.get("categories") or []
    out = []
    for c in cats:
        if c.get("key") == UMBRELLA:
            out.append(c)
        elif c.get("parent_key") == UMBRELLA and c.get("level") == 3 and (c.get("leaders") or []):
            out.append(c)
    out.sort(key=lambda c: (0 if c["key"] == UMBRELLA else 1, c.get("name_ko") or c["key"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-dir", help="기존 원자료 폴더(예: downloads/contests/genrank/data_1230)에서 API 없이 재구성")
    ap.add_argument("--week", help="대상 측정 주(기본: /runs 최신 완료 주)")
    ap.add_argument("--force", action="store_true", help="같은 주 폴더가 있어도 다시 받기")
    args = ap.parse_args()

    if args.from_dir:
        return rebuild_from_dir(args.from_dir, args.week)

    fx = Fetcher()
    print("1) /runs, /methodology, /models, /categories", flush=True)
    runs = fx.get("/runs", {"language": "ko", "weeks": 8})
    week, ver = latest_completed_week(runs)
    if args.week:
        week = args.week
    out = os.path.join(RAW_ROOT, week)
    if os.path.isdir(out) and not args.force:
        # 완료 표시가 있으면 skip
        if os.path.exists(os.path.join(out, "_complete.json")):
            print(f"이미 수집 완료: {out} (--force 로 다시 받기)")
            return
    methodology = fx.get("/methodology", {"language": "ko"})
    models = fx.get("/models", {"language": "ko"})
    categories = fx.get("/categories", {"language": "ko"})
    dump(os.path.join(out, "runs.json"), runs)
    dump(os.path.join(out, "methodology.json"), methodology)
    dump(os.path.join(out, "models.json"), models)
    dump(os.path.join(out, "categories.json"), categories)

    hs = home_service_categories(categories)
    print(f"2) 홈서비스 카테고리 {len(hs)}개 rankings (limit=10)", flush=True)
    for i, c in enumerate(hs, 1):
        key = c["key"]
        rk = fx.get(f"/categories/{key}/rankings", {"language": "ko", "limit": 10})
        dump(os.path.join(out, "rankings", f"{key}.json"), rk)
        if i % 6 == 0:
            print(f"   {i}/{len(hs)} — 잔여 {fx.quota_headers().get('x-quota-remaining', '?')}", flush=True)

    print("3) 대표 8개 분야 matrix(limit=5) · questions · results", flush=True)
    all_active = []  # (field_id, category_key, slug)
    qlists = {}
    for fid, key, _label in FIELDS:
        mx = fx.get(f"/categories/{key}/matrix", {"language": "ko", "limit": 5})
        dump(os.path.join(out, "matrix", f"{fid}.json"), mx)
        qs = fx.get(f"/categories/{key}/questions", {"language": "ko", "limit": 100})
        dump(os.path.join(out, "questions", f"{fid}.json"), qs)
        active = [q for q in (qs.get("questions") or []) if q.get("status") == "active"]
        qlists[fid] = active
        for q in active:
            all_active.append((fid, key, q["slug"]))
        print(f"   {fid}: 활성 질문 {len(active)}", flush=True)

    # 활성 질문 결과 — 50개 단위 bulk (질문당 1건 차감)
    slugs = [s for _, _, s in all_active]
    by_field = {fid: [] for fid, _, _ in FIELDS}
    bulk_results = []
    for i in range(0, len(slugs), 50):
        chunk = slugs[i:i + 50]
        res = fx.get("/questions/results", {"slugs": ",".join(chunk), "language": "ko"})
        bulk_results.extend(res.get("results") or [])
        dump(os.path.join(out, f"results_bulk_{i // 50 + 1}.json"), res)
    slug_to_field = {s: fid for fid, _, s in all_active}
    for r in bulk_results:
        s = (r.get("question") or {}).get("slug")
        if s in slug_to_field:
            by_field[slug_to_field[s]].append(r)
    for fid, _, _ in FIELDS:
        dump(os.path.join(out, "results", f"{fid}.json"),
             {"meta": {"week_start": week, "source": "GET /api/v2/questions/results?slugs=... (활성 질문 일괄)"},
              "results": by_field[fid]})

    meta = {
        "week_start": week,
        "methodology_version": ver or (methodology.get("current") or {}).get("version"),
        "fetched_at": datetime.now(KST).isoformat(timespec="seconds"),
        "calls": fx.calls,
        "quota_last": fx.quota_headers(),
        "fields": [{"id": fid, "category_key": key, "label": label} for fid, key, label in FIELDS],
        "home_categories": [c["key"] for c in hs],
        "questions_active": len(all_active),
    }
    dump(os.path.join(out, "_complete.json"), meta)
    dump(os.path.join(out, "_quota_log.json"), fx.quota)
    print(f"완료: {out} · 호출 {fx.calls}회 · 잔여 {fx.quota_headers().get('x-quota-remaining', '?')}")


def rebuild_from_dir(src: str, week: str | None):
    """기존 data_1230 원자료(다른 이름 규칙)로 data/raw/<week>/ 를 만든다 — API 호출 0."""
    runs = json.load(open(os.path.join(src, "runs.json"), encoding="utf-8"))
    w, ver = latest_completed_week(runs)
    week = week or w
    out = os.path.join(RAW_ROOT, week)
    os.makedirs(out, exist_ok=True)
    for name in ("runs.json", "methodology.json", "models.json", "categories.json"):
        dump(os.path.join(out, name), json.load(open(os.path.join(src, name), encoding="utf-8")))
    categories = json.load(open(os.path.join(out, "categories.json"), encoding="utf-8"))
    hs = home_service_categories(categories)
    for c in hs:
        key = c["key"]
        for cand in (os.path.join(src, f"rank10_{key}.json"), os.path.join(src, f"rank_{key}.json")):
            if os.path.exists(cand):
                dump(os.path.join(out, "rankings", f"{key}.json"), json.load(open(cand, encoding="utf-8")))
                break
    for fid, key, _ in FIELDS:
        if os.path.exists(os.path.join(src, f"matrix_{key}.json")):
            dump(os.path.join(out, "matrix", f"{fid}.json"), json.load(open(os.path.join(src, f"matrix_{key}.json"), encoding="utf-8")))
    print("재구성:", out, "rankings", len(os.listdir(os.path.join(out, "rankings"))), "matrix",
          len(os.listdir(os.path.join(out, "matrix"))) if os.path.isdir(os.path.join(out, "matrix")) else 0)


if __name__ == "__main__":
    main()
