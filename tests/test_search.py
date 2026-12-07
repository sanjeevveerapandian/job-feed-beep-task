import json, threading
from urllib.request import urlopen
from wsgiref.simple_server import make_server, WSGIRequestHandler

from jobfeed.feed import load, search, fresher_feed, is_fresher

JOBS = load()


def test_search_is_fresher_only_and_newest_first():
    r = search(JOBS)
    assert r and all(is_fresher(j) for j in r)
    dates = [j["posted_on"] for j in r]
    assert dates == sorted(dates, reverse=True)
    assert len(r) == len(fresher_feed(JOBS))


def test_search_city_and_role_ignore_case_and_aliases():
    r = search(JOBS, city="BANGALORE", role_contains="  ANALYST ")
    assert r and all(j["city"] == "Bengaluru" and "analyst" in j["title"].lower() for j in r)


def test_search_fresher_only_false_returns_more():
    assert len(search(JOBS, fresher_only=False)) > len(search(JOBS))


def test_search_no_match_and_idempotent():
    assert search(JOBS, city="Atlantis") == []
    once = search(JOBS)
    assert search(once) == once


def test_http_endpoint():
    import app
    class Quiet(WSGIRequestHandler):
        def log_message(self, *a): pass
    srv = make_server("127.0.0.1", 0, app.app, handler_class=Quiet)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        data = json.load(urlopen(f"http://127.0.0.1:{srv.server_port}/jobs?city=Pune&q=analyst"))
        assert data == search(JOBS, city="Pune", role_contains="analyst")
    finally:
        srv.shutdown()
