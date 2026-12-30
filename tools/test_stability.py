#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""문 앞의 1위 — 안정성·가드 자동 점검 → docs/stability-check.md

    python3 tools/test_stability.py

빈 결과 / 스냅샷 없음 / API 오류(갱신 실패 시 이전 스냅샷 유지) / 새 측정 주 판별 / 데이터 불변식을 실제로 확인한다.
"""
from __future__ import annotations

import copy
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.dirname(HERE)
sys.path.insert(0, APP_DIR)
sys.path.insert(0, HERE)

import valve_data as vd  # noqa: E402
import valve_render as vr  # noqa: E402
from app import app  # noqa: E402
import weekly_refresh as wr  # noqa: E402

OUT = os.path.join(APP_DIR, "docs", "stability-check.md")
CASES = []


def check(name, cond, detail=""):
    CASES.append((name, bool(cond), str(detail)))
    return bool(cond)


def main():
    snap = vd.load_snapshot()
    orig_bytes = open(vd.SNAP_PATH, "rb").read()
    client = app.test_client()

    # 1) 데이터 불변식
    v = snap["verdict"]
    check("홈서비스 카테고리 24개 (전체 포함)", len(snap["categories"]) == 24, len(snap["categories"]))
    check("‘1위가 앱’ 집계 = 카테고리에서 app_first 센 값", v["app_first"] == sum(1 for c in snap["categories"] if c["top"][0]["cls"] == "app") == 10, v["app_first"])
    check("모든 카테고리 상위 10위 · 점수 내림차순", all(len(c["top"]) == 10 and all(c["top"][i]["score"] >= c["top"][i + 1]["score"] for i in range(9)) for c in snap["categories"]))
    check("대표 8개 분야 · 각 상위 5위 · 점수 내림차순", len(snap["fields"]) == 8 and all(len(f["top5"]) == 5 and all(f["top5"][i]["score"] >= f["top5"][i + 1]["score"] for i in range(4)) for f in snap["fields"]))
    check("모든 분야 4주 득표 5행 × 6개 서피스", all(len(f["matrix"]["rows"]) == 5 and len(f["matrix"]["surfaces"]) == 6 and all(len(r["cells"]) == 6 for r in f["matrix"]["rows"]) for f in snap["fields"]))
    check("활성 질문 46개 · 측정 45 · 빈 응답 1", snap["meta"]["questions_active"] == 46 and snap["meta"]["questions_measured"] == 45, f'{snap["meta"]["questions_active"]}/{snap["meta"]["questions_measured"]}')
    measured_ok = True
    for f in snap["fields"]:
        for q in f["questions"]:
            if q["measured"] and len(q["responses"]) != 6:
                measured_ok = False
    check("측정된 질문은 모두 6개 AI 서비스 응답", measured_ok)
    check("모든 분류 코드가 분류표 6종 안 (보류 1건)", all(r["cls"] in ("app", "maker", "local", "national", "public", "hold") for c in snap["categories"] for r in c["top5"]) and sum(1 for c in snap["categories"] for r in c["top5"] if r["cls"] == "hold") == 1)

    # 1-1) 되묻기 문구 분자/분모 순서 — ‘N번 중 M번’에서 M > N인 경우 0건이어야 한다
    bad_turns = []
    pages_checked = [("home", vr.render_home(snap))] + [("field/" + f["id"], vr.render_field(snap, f["id"]) or "") for f in snap["fields"]] + [("found", vr.render_found(snap))]
    for pname, phtml in pages_checked:
        bare = re.sub(r"<[^>]+>", "", phtml)
        for mm in re.finditer(r"(\d+)번 중 (\d+)번", bare):
            if int(mm.group(2)) > int(mm.group(1)):
                bad_turns.append(f"{pname}: {mm.group(0)}")
    for f in snap["fields"]:
        g = next((a for a in f["ask_summary"] if a["model_id"] == "openai/gpt-6-luna"), None)
        if g and f"{g['n']}번 중 {g['ask']}번" not in re.sub(r"<[^>]+>", "", vr.render_field(snap, f["id"]) or ""):
            bad_turns.append(f"field/{f['id']}: {g['n']}번 중 {g['ask']}번 누락")
    check("되묻기 문구 순서: ‘N번 중 M번’(M>N) 0건 · 분야별 ‘n번 중 ask번’ 표시", not bad_turns, bad_turns[:3])

    # 2) 빈 결과 가드 — 상위 5위가 비어 있는 분야로 렌더
    snap_empty = copy.deepcopy(snap)
    snap_empty["fields"][0]["top5"] = []
    snap_empty["fields"][0]["top10"] = []
    try:
        html = vr.render_home(snap_empty)
        ok = "이번 주 순위가 비어 있습니다" in html and "빈 결과 안내" in html and "GenRank.com" in html
    except Exception as exc:
        html, ok = "", False
        print("empty guard exc:", exc)
    check("빈 순위 가드: 홈이 빈 결과 안내 카드 + 출처 링크로 렌더", ok)

    html_q = vr.render_question(snap, "home-repair-quote-platforms")
    check("빈 응답 질문 가드: /q/home-repair-quote-platforms 안내 카드", "응답이 비어 있습니다" in html_q and "GenRank.com" in html_q)

    # 3) 스냅샷 없음 가드 — 파일을 잠시 치우고 503 안내 화면 확인
    backup = tempfile.mktemp(suffix=".json")
    shutil.move(vd.SNAP_PATH, backup)
    try:
        vd._cache["mtime"] = None
        vd._cache["data"] = None
        r = client.get("/")
        missing_ok = r.status_code == 503 and "지금은 순위를 열 수 없습니다" in r.get_data(as_text=True)
        r2 = client.get("/healthz")
        hz_ok = r2.status_code == 503 and (r2.get_json(silent=True) or {}).get("ok") is False
    finally:
        shutil.move(backup, vd.SNAP_PATH)
        vd._cache["mtime"] = None
        vd._cache["data"] = None
    check("스냅샷 없음: 홈 503 + ‘지금은 순위를 열 수 없습니다’ 안내", missing_ok)
    check("스냅샷 없음: /healthz 503 ok:false", hz_ok)
    check("스냅샷 복원 후 홈 200", client.get("/").status_code == 200)

    # 4) 새 측정 주 판별 (스텁 응답)
    stub = {"meta": {"methodology_version": "7.5"}, "runs": [
        {"week_start": "2027-01-03", "scope": "national", "language": "ko", "status": "failed", "completed_at": None},
        {"week_start": "2026-12-27", "scope": "national", "language": "ko", "status": "completed", "completed_at": "2026-12-26T16:00:00Z"},
        {"week_start": "2027-01-03", "scope": "national", "language": "ko", "status": "completed", "completed_at": "2027-01-02T15:20:00Z", "methodology_version": "7.5"},
        {"week_start": "2027-02-01", "scope": "regional", "language": "ko", "status": "completed", "completed_at": "2027-02-01T00:00:00Z"},
        {"week_start": "2027-02-01", "scope": "national", "language": "ja", "status": "completed", "completed_at": "2027-02-01T00:00:00Z"},
    ]}
    w, ver = wr.latest_completed_week(stub)
    check("latest_completed_week: 완료·national·ko 중 최신(2027-01-03, v7.5) 선택", w == "2027-01-03" and ver == "7.5", f"{w} {ver}")

    # 5) 주간 갱신: API 오류 → 이전 스냅샷 유지 + 로그
    tmplog = tempfile.mktemp(suffix=".md")
    env = dict(os.environ, GENRANK_API_BASE="http://127.0.0.1:9/api/v2", GENRANK_API_KEY="offline-test",
               VALVE_REFRESH_LOG=tmplog, GENRANK_PACE="0")
    p = subprocess.run([sys.executable, os.path.join(HERE, "weekly_refresh.py")], cwd=APP_DIR, env=env,
                       capture_output=True, text=True, timeout=120)
    after = open(vd.SNAP_PATH, "rb").read()
    logtxt = open(tmplog, encoding="utf-8").read() if os.path.exists(tmplog) else ""
    if os.path.exists(tmplog):
        os.remove(tmplog)
    check("갱신 실패(API 연결 불가): 종료코드 0 · 스냅샷 그대로",
          p.returncode == 0 and after == orig_bytes, f"exit {p.returncode}")
    check("갱신 실패: 로그에 실패 사유 기록", "실패" in logtxt and "이전 스냅샷 유지" in logtxt)

    # 6) 주간 갱신: 키 없음 → fetch_snapshot 이 명확한 오류(비밀값 미출력)
    env2 = dict(os.environ, GENRANK_API_KEY="")
    p2 = subprocess.run([sys.executable, os.path.join(HERE, "fetch_snapshot.py")], cwd=APP_DIR, env=env2,
                        capture_output=True, text=True, timeout=60)
    check("키 없이 fetch_snapshot 실행: 0 아닌 종료 + 안내 메시지", p2.returncode != 0 and "GENRANK_API_KEY" in (p2.stderr + p2.stdout))

    # 7) 아카이브 함수 — history 에 이전 주 보관(임시 경로로 확인)
    tmp_hist = tempfile.mkdtemp()
    old_hist, wr.HIST = wr.HIST, tmp_hist
    try:
        dst = wr.archive_current(snap["meta"]["week_start"])
        ok = os.path.exists(dst) and json.load(open(dst, encoding="utf-8"))["meta"]["week_start"] == snap["meta"]["week_start"]
    finally:
        wr.HIST = old_hist
        shutil.rmtree(tmp_hist, ignore_errors=True)
    check("archive_current: 이전 스냅샷을 data/history/<주>.json 으로 보관", ok)

    # 8) 다른 주요 라우트 상태
    for path, sc in [("/", 200), ("/found", 200), ("/design", 200), ("/how", 200), ("/checklist", 200),
                     ("/ics/75.19.ics", 404), ("/field/unknown", 404), ("/category/unknown", 404), ("/q/unknown", 404)]:
        r = client.get(path)
        check(f"라우트 {path} → {sc}", r.status_code == sc, r.status_code)
    r = client.get("/ics/75.ics")
    check("ICS 응답 Content-Type text/calendar", r.status_code == 200 and "text/calendar" in r.headers.get("Content-Type", ""))

    # 9) Vercel entrypoint(api/index.py) __page → PATH_INFO 복원
    try:
        from werkzeug.test import Client as WClient
        from api.index import app as vercel_app
        vc = WClient(vercel_app)
        v_ok = all(vc.get(q).status_code == 200 for q in [
            "/api/index.py?__page=home", "/api/index.py?__page=field&__id=hvac",
            "/api/index.py?__page=category&__key=services-home-cleaning",
            "/api/index.py?__page=q&__slug=home-plumbing-best-drain-unblocking",
            "/api/index.py?__page=found", "/api/index.py?__page=ics&__name=75.ics",
            "/api/index.py?__page=og&__name=home.png", "/api/index.py?__page=sitemap",
            "/api/index.py?__page=robots", "/api/index.py?__page=healthz"])
        v_ok = v_ok and vc.get("/api/index.py?__page=404").status_code == 404
        check("Vercel api/index.py: __page rewrite 12종 → 200/404 정상", v_ok)
    except Exception as exc:
        check("Vercel api/index.py: __page rewrite 12종 → 200/404 정상", False, str(exc))

    # ---------- 보고서 ----------
    npass = sum(1 for _, ok, _ in CASES if ok)
    lines = ["# 문 앞의 1위 — 안정성·가드 점검 결과\n",
             f"- 실행: `python3 tools/test_stability.py` · {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M')} KST",
             f"- 결과: **{npass} / {len(CASES)} PASS**" + (" — **ALL PASS**" if npass == len(CASES) else " — FAIL"), "",
             "| # | 케이스 | 결과 | 비고 |", "|---|---|---|---|"]
    for i, (n, ok, d) in enumerate(CASES, 1):
        lines.append(f"| {i} | {n} | {'PASS' if ok else 'FAIL'} | {d.replace('|', '/')[:120]} |")
    open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"test_stability: {npass}/{len(CASES)} PASS")
    if npass != len(CASES):
        for n, ok, d in CASES:
            if not ok:
                print("  FAIL:", n, "|", d)
        sys.exit(1)


if __name__ == "__main__":
    main()
