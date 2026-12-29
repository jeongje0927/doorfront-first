"""Vercel Python Serverless entrypoint — 문 앞의 1위.

vercel.json 의 rewrites 가 `/field/…` 같은 경로를 `/api/index.py?__page=…` 로 보낸다.
@vercel/python 은 이 파일의 WSGI `app` 을 부른다. 여기서 __page 쿼리를 원래 PATH_INFO 로 되돌려
Flask 라우팅(app.py)이 로컬과 똑같이 동작하게 한다.
"""
import os
import sys
from urllib.parse import parse_qs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app import app as flask_app  # noqa: E402

_PAGES = {
    "home": lambda q: "/",
    "found": lambda q: "/found",
    "design": lambda q: "/design",
    "how": lambda q: "/how",
    "checklist": lambda q: "/checklist",
    "robots": lambda q: "/robots.txt",
    "sitemap": lambda q: "/sitemap.xml",
    "healthz": lambda q: "/healthz",
    "field": lambda q: f"/field/{q.get('__id', '')}",
    "category": lambda q: f"/category/{q.get('__key', '')}",
    "q": lambda q: f"/q/{q.get('__slug', '')}",
    "ics": lambda q: f"/ics/{q.get('__name', '') or '75.ics'}",
    "og": lambda q: f"/og/{q.get('__name', '')}",
    "404": lambda q: "/__not_found__",
}


class PageRewrite:
    def __init__(self, wsgi):
        self.wsgi = wsgi

    def __call__(self, environ, start_response):
        q = parse_qs(environ.get("QUERY_STRING", ""), keep_blank_values=True)
        if environ.get("HTTP_X_DIAG") == "1":
            import json
            info = {k: environ.get(k) for k in ("PATH_INFO", "SCRIPT_NAME", "QUERY_STRING", "RAW_URI", "REQUEST_URI", "HTTP_HOST", "REQUEST_METHOD", "SERVER_NAME", "SERVER_PORT")}
            info["q"] = q
            body = json.dumps(info, ensure_ascii=False).encode()
            start_response("200 OK", [("Content-Type", "application/json; charset=utf-8")])
            return [body]
        page = (q.get("__page") or [""])[0]
        if page in _PAGES:
            pq = {k: v[0] if v else "" for k, v in q.items() if k != "__page"}
            environ["PATH_INFO"] = _PAGES[page](pq)
            environ["QUERY_STRING"] = ""
            environ["REQUEST_METHOD"] = environ.get("REQUEST_METHOD", "GET")
        return self.wsgi(environ, start_response)


app = PageRewrite(flask_app)
application = app
