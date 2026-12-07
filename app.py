"""GET /jobs?city=Pune&q=analyst[&fresher_only=false] -> JSON list, newest first.

Plain WSGI, no dependencies. Local:  python app.py
Deploy:  gunicorn app:app
"""
import json
from urllib.parse import parse_qs

from jobfeed.feed import load, search

JOBS = load()


def app(environ, start_response):
    if environ["PATH_INFO"].rstrip("/") != "/jobs":
        return _send(start_response, "404 Not Found", {"error": "not found"})
    if environ["REQUEST_METHOD"] != "GET":
        return _send(start_response, "405 Method Not Allowed", {"error": "GET only"})
    qs = parse_qs(environ.get("QUERY_STRING", ""))
    first = lambda k: (qs.get(k) or [None])[0]
    fresher_only = (first("fresher_only") or "true").lower() not in ("false", "0", "no")
    result = search(JOBS, city=first("city"), role_contains=first("q"), fresher_only=fresher_only)
    return _send(start_response, "200 OK", result, {"X-Total-Count": str(len(result))})


def _send(start_response, status, payload, extra=None):
    body = json.dumps(payload).encode()
    headers = [("Content-Type", "application/json"), ("Content-Length", str(len(body))),
               ("Access-Control-Allow-Origin", "*")] + list((extra or {}).items())
    start_response(status, headers)
    return [body]


if __name__ == "__main__":
    import os
    from wsgiref.simple_server import make_server
    port = int(os.environ.get("PORT", 8000))
    print(f"http://localhost:{port}/jobs?city=Pune&q=analyst")
    make_server("", port, app).serve_forever()
