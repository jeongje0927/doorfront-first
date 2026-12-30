#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""문 앞의 1위 (doorfront-first) — GenRank.com 주간 스냅샷 SSR 앱 (Flask).

실행:
    python3 app.py                     # http://127.0.0.1:8000
    PORT=8000 python3 app.py
Vercel: api/index.py 가 이 app 을 그대로 노출한다 (vercel.json rewrites).
런타임에 GenRank.com 을 호출하지 않는다 — data/snapshot.json 만 읽는다.
"""
from __future__ import annotations

import os
from datetime import datetime, timezone, timedelta

from flask import Flask, Response, abort, jsonify, make_response, request, send_from_directory

import valve_data as vd
import valve_render as vr

APP_DIR = os.path.dirname(os.path.abspath(__file__))
KST = timezone(timedelta(hours=9))

app = Flask(__name__, static_folder=os.path.join(APP_DIR, "public", "static"), static_url_path="/static")
app.config["JSON_AS_ASCII"] = False


def _html(body: str, status: int = 200) -> Response:
    resp = make_response(body, status)
    resp.headers["Content-Type"] = "text/html; charset=utf-8"
    resp.headers["Cache-Control"] = "public, max-age=300, stale-while-revalidate=600"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return resp


def _snap_or_error():
    try:
        return vd.load_snapshot(), None
    except vd.SnapshotMissing as exc:
        return None, _html(vr.render_error(str(exc)), 503)


@app.route("/")
def home():
    snap, err = _snap_or_error()
    if err:
        return err
    return _html(vr.render_home(snap))


@app.route("/field/<fid>")
def field(fid: str):
    snap, err = _snap_or_error()
    if err:
        return err
    body = vr.render_field(snap, fid)
    if body is None:
        return _html(vr.render_not_found(snap), 404)
    return _html(body)


@app.route("/category/<key>")
def category(key: str):
    snap, err = _snap_or_error()
    if err:
        return err
    body = vr.render_category(snap, key)
    if body is None:
        return _html(vr.render_not_found(snap), 404)
    return _html(body)


@app.route("/q/<slug>")
def question(slug: str):
    snap, err = _snap_or_error()
    if err:
        return err
    body = vr.render_question(snap, slug)
    if body is None:
        return _html(vr.render_not_found(snap), 404)
    return _html(body)


@app.route("/found")
def found():
    snap, err = _snap_or_error()
    if err:
        return err
    return _html(vr.render_found(snap))


@app.route("/design")
def design():
    snap, err = _snap_or_error()
    if err:
        return err
    return _html(vr.render_design(snap))


@app.route("/how")
def how():
    snap, err = _snap_or_error()
    if err:
        return err
    return _html(vr.render_how(snap))


@app.route("/checklist")
def checklist():
    snap, err = _snap_or_error()
    if err:
        return err
    return _html(vr.render_checklist(snap))


@app.route("/ics/75.ics")
@app.route("/ics/doorfront-first-genrank-0103.ics")
def ics():
    snap, err = _snap_or_error()
    if err:
        return err
    resp = make_response(vr.render_ics(snap), 200)
    resp.headers["Content-Type"] = "text/calendar; charset=utf-8"
    resp.headers["Content-Disposition"] = 'inline; filename="doorfront-first-genrank-0103.ics"'
    resp.headers["Cache-Control"] = "public, max-age=3600"
    return resp


@app.route("/og/<path:name>")
def og(name: str):
    if not name.endswith(".png") or ".." in name:
        abort(404)
    resp = make_response(send_from_directory(os.path.join(APP_DIR, "public", "og"), name))
    resp.headers["Cache-Control"] = "public, max-age=86400"
    return resp


@app.route("/robots.txt")
def robots():
    base = vd.base_url()
    txt = f"User-agent: *\nAllow: /\n\nSitemap: {base}/sitemap.xml\n"
    resp = make_response(txt, 200)
    resp.headers["Content-Type"] = "text/plain; charset=utf-8"
    return resp


@app.route("/sitemap.xml")
def sitemap():
    snap, err = _snap_or_error()
    if err:
        return err
    base = vd.base_url()
    lastmod = snap["meta"].get("built_at", "")[:10]
    urls = ["/", "/found", "/how", "/design", "/checklist"]
    urls += [f"/field/{f['id']}" for f in snap["fields"]]
    urls += [f"/category/{c['key']}" for c in snap["categories"]]
    urls += [f"/q/{q['slug']}" for f in snap["fields"] for q in f["questions"]]
    parts = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        parts.append(f"  <url><loc>{base}{u}</loc><lastmod>{lastmod}</lastmod></url>")
    parts.append("</urlset>")
    resp = make_response("\n".join(parts) + "\n", 200)
    resp.headers["Content-Type"] = "application/xml; charset=utf-8"
    resp.headers["Cache-Control"] = "public, max-age=3600"
    return resp


@app.route("/healthz")
def healthz():
    try:
        snap = vd.load_snapshot()
    except vd.SnapshotMissing as exc:
        return jsonify({"ok": False, "error": str(exc)}), 503
    m = snap["meta"]
    return jsonify({"ok": True, "week_start": m["week_start"], "methodology": m["methodology_version"],
                    "built_at": m["built_at"], "source": m["source"]})


@app.route("/<path:path>")
def rewrite_dispatch(path: str):
    """Vercel rewrite 가 넘긴 __page 로 원래 페이지를 그린다.

    Vercel Python(Flask) 프레임워크 람다는 rewrite 목적지 경로(`/api/index.py`)와
    쿼리(`?__page=…&__id=…`)를 그대로 앱에 넘긴다. 로컬에서는 원래 경로가 직접 매칭된다.
    """
    page = (request.args.get("__page") or "").strip()
    if page == "home":
        return home()
    if page == "found":
        return found()
    if page == "design":
        return design()
    if page == "how":
        return how()
    if page == "checklist":
        return checklist()
    if page == "robots":
        return robots()
    if page == "sitemap":
        return sitemap()
    if page == "healthz":
        return healthz()
    if page == "field":
        return field((request.args.get("__id") or "").strip())
    if page == "category":
        return category((request.args.get("__key") or "").strip())
    if page == "q":
        return question((request.args.get("__slug") or "").strip())
    if page == "ics":
        name = (request.args.get("__name") or "75.ics").strip()
        if name in ("75.ics", "doorfront-first-genrank-0103.ics"):
            return ics()
        abort(404)
    if page == "og":
        return og((request.args.get("__name") or "").strip())
    if page == "404":
        abort(404)

    # __page 없이 경로 자체로 들어온 경우(로컬·직접 요청)
    p = path.strip("/")
    if p == "found":
        return found()
    if p == "design":
        return design()
    if p == "how":
        return how()
    if p == "checklist":
        return checklist()
    segs = p.split("/")
    if len(segs) == 2 and segs[0] == "field":
        return field(segs[1])
    if len(segs) == 2 and segs[0] == "category":
        return category(segs[1])
    if len(segs) == 2 and segs[0] == "q":
        return question(segs[1])
    abort(404)


@app.errorhandler(404)
def not_found(_e):
    try:
        snap = vd.load_snapshot()
        return _html(vr.render_not_found(snap), 404)
    except Exception:
        return _html(vr.render_not_found(None), 404)


@app.errorhandler(Exception)
def server_error(exc):
    if getattr(exc, "code", None) == 404:
        return not_found(exc)
    app.logger.exception("render error")
    return _html(vr.render_error("화면을 그리는 중 문제가 생겼습니다."), 500)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    app.run(host="127.0.0.1", port=port, debug=False, threaded=True)
