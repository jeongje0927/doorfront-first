#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""문 앞의 1위 — 주간 자동 갱신 (GenRank.com 새 측정 주 확인 → 스냅샷 교체 → OG 재생성 → 로그).

흐름 (GitHub Actions: 매일 15:20 UTC = 00:20 KST · 또는 수동):
  1) GET /runs?language=ko&weeks=8  로 최신 '완료' 한국 national 주를 고른다.
  2) 지금 data/snapshot.json 의 week_start 보다 새 주가 없으면: 로그 없이 종료(0).
  3) 새 주가 있으면:
       - data/snapshot.json → data/history/<이전 주>.json 으로 보관 (지난주 대비 비교용)
       - tools/fetch_snapshot.py (45~60회 호출, 분당 30 한도 지킴) → data/raw/<새 주>/
       - tools/build_snapshot.py → data/snapshot.json · docs/classify.md
       - tools/make_og.py → public/og/*.png
       - docs/weekly-refresh-log.md 에 한 줄 기록
  4) 어느 단계에서 실패해도 **이전 스냅샷을 그대로 두고** 로그에 실패를 남긴다(종료코드 0 — 사이트는 옛 데이터로 계속 열림).

환경변수: GENRANK_API_KEY (필수, 값은 출력·저장하지 않음) · GENRANK_API_BASE(선택) · VALVE_REFRESH_LOG(선택, 테스트용 로그 경로)
사용법:  python3 tools/weekly_refresh.py            # 평소
        python3 tools/weekly_refresh.py --check    # 확인만 (변경 없음)
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone, timedelta

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.dirname(HERE)
SNAP = os.path.join(APP_DIR, "data", "snapshot.json")
HIST = os.path.join(APP_DIR, "data", "history")
LOG = os.environ.get("VALVE_REFRESH_LOG") or os.path.join(APP_DIR, "docs", "weekly-refresh-log.md")
BASE = os.environ.get("GENRANK_API_BASE", "https://www.genrank.com/api/v2").rstrip("/")
KST = timezone(timedelta(hours=9))


def now_kst() -> str:
    return datetime.now(KST).strftime("%Y-%m-%d %H:%M KST")


def latest_completed_week(runs_doc: dict):
    """완료된 national·ko 주간 측정 중 가장 최신 (week_start, methodology_version)."""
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
        return None, None
    run = best[1]
    ver = run.get("methodology_version") or (runs_doc.get("meta") or {}).get("methodology_version")
    return run["week_start"], ver


def get_runs():
    key = (os.environ.get("GENRANK_API_KEY") or "").strip()
    if not key:
        raise RuntimeError("GENRANK_API_KEY 환경변수가 없습니다")
    r = requests.get(f"{BASE}/runs", params={"language": "ko", "weeks": 8},
                     headers={"Authorization": f"Bearer {key}", "Accept": "application/json"},
                     timeout=25)
    if r.status_code != 200:
        raise RuntimeError(f"/runs HTTP {r.status_code}")
    return r.json()


def current_week():
    with open(SNAP, encoding="utf-8") as f:
        return json.load(f)["meta"]["week_start"]


def append_log(status: str, detail: str):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    if not os.path.exists(LOG):
        with open(LOG, "w", encoding="utf-8") as f:
            f.write("# 문 앞의 1위 — 주간 갱신 로그\n\n"
                    "- `tools/weekly_refresh.py` 가 매일 00:20 KST(15:20 UTC)에 `/runs?language=ko` 를 확인합니다.\n"
                    "- 새 완료 주가 있을 때만 스냅샷·OG를 다시 만들고, 실패하면 이전 스냅샷을 유지합니다.\n\n"
                    "| 시각(KST) | 상태 | 내용 |\n|---|---|---|\n")
    row = f"| {now_kst()} | {status} | {detail.replace('|', '/')} |\n"
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(row)


def run_tool(script: str, env: dict):
    p = subprocess.run([sys.executable, os.path.join(HERE, script)], cwd=APP_DIR, env=env,
                       capture_output=True, text=True, timeout=900)
    if p.returncode != 0:
        raise RuntimeError(f"{script} 실패(exit {p.returncode}): {(p.stderr or p.stdout)[-300:]}")
    return p.stdout


def archive_current(week: str):
    os.makedirs(HIST, exist_ok=True)
    dst = os.path.join(HIST, f"{week}.json")
    if not os.path.exists(dst):
        shutil.copyfile(SNAP, dst)
    return dst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="확인만 하고 변경하지 않음")
    ap.add_argument("--week", help="강제로 이 주를 새 주로 취급(테스트용)")
    args = ap.parse_args()

    try:
        cur = current_week()
    except Exception as exc:
        append_log("실패", f"현재 스냅샷을 읽지 못했습니다: {exc}")
        print("현재 스냅샷 없음:", exc)
        return 0

    try:
        runs = get_runs()
        new_week, ver = latest_completed_week(runs)
    except Exception as exc:
        append_log("실패", f"GenRank.com /runs 확인 실패 — 이전 스냅샷 유지: {exc}")
        print("확인 실패 — 이전 스냅샷 유지:", exc)
        return 0

    if args.week:
        new_week = args.week
    if not new_week:
        append_log("대기", "완료된 한국 national 측정 주가 /runs 응답에 없습니다 — 이전 스냅샷 유지")
        print("완료 주 없음")
        return 0
    if new_week <= cur:
        print(f"새 측정 주 없음 (현재 {cur} · 최신 완료 {new_week})")
        return 0
    if args.check:
        print(f"새 측정 주 발견: {cur} → {new_week}")
        return 0

    print(f"새 측정 주: {cur} → {new_week}")
    archived = archive_current(cur)
    env = dict(os.environ)
    try:
        out1 = run_tool("fetch_snapshot.py", env)
        out2 = run_tool("build_snapshot.py", env)
        out3 = run_tool("make_og.py", env)
    except Exception as exc:
        append_log("실패", f"{cur} → {new_week} 갱신 실패 — 이전 스냅샷 유지: {exc}")
        print("갱신 실패 — 이전 스냅샷 유지:", exc)
        return 0

    append_log("성공", f"{cur} → {new_week} (v{ver or '?'}) · 이전 스냅샷 보관 data/history/{os.path.basename(archived)} · 홈서비스 24곳·8분야·질문 스냅샷 재수집 · OG 재생성")
    print("완료:", new_week)
    print(out1.strip().splitlines()[-1] if out1.strip() else "")
    print(out2.strip().splitlines()[0] if out2.strip() else "")
    print(out3.strip().splitlines()[-1] if out3.strip() else "")
    return 0


if __name__ == "__main__":
    sys.exit(main())
