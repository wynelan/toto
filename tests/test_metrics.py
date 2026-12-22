import pytest

from search_audit.metrics import analyze_query, analyze_run, classify_domain, convergence, diversity, jaccard


def test_jaccard():
    assert jaccard({"a", "b"}, {"b", "c"}) == pytest.approx(1 / 3)
    assert jaccard({"a"}, {"a"}) == 1.0
    assert jaccard({"a"}, {"b"}) == 0.0
    assert jaccard(set(), set()) is None


def test_convergence_all_share():
    c = convergence({"a": {"x.com", "y.com"}, "b": {"x.com", "y.com"}, "c": {"x.com", "y.com"}})
    assert c["convergence_score"] == 1.0
    assert c["shared_by_all"] == ["x.com", "y.com"]
    assert c["mean_pairwise_jaccard"] == 1.0


def test_convergence_partial_and_single_engine():
    c = convergence({"a": {"x.com", "y.com"}, "b": {"y.com", "z.com"}})
    assert c["convergence_score"] == pytest.approx(1 / 3, abs=1e-3)
    assert c["shared_by_all"] == ["y.com"]
    one = convergence({"a": {"x.com"}, "b": set()})
    assert one["convergence_score"] is None
    assert one["engines_compared"] == ["a"]


def test_classify_domain():
    assert "wikipedia" in classify_domain("https://en.wikipedia.org/wiki/A")
    assert "primary_gov" in classify_domain("https://www.cia.gov/readingroom")
    assert "edu" in classify_domain("https://www.gwu.edu/~nsarchiv")
    assert "archive" in classify_domain("https://web.archive.org/web/1/x")
    assert "court" in classify_domain("https://www.courtlistener.com/opinion/1")
    assert "mainstream" in classify_domain("https://www.nytimes.com/a")


def _res(engine, urls):
    return [{"rank": i, "title": u, "url": u, "domain": "", "snippet": "", "engine": engine,
             "captured_at": "2026-01-01T00:00:00Z"} for i, u in enumerate(urls, 1)]


def test_diversity():
    d = diversity(_res("x", ["https://en.wikipedia.org/a", "https://en.wikipedia.org/b",
                             "https://www.cia.gov/c", "https://example.org/d"]), 10)
    assert d["results"] == 4
    assert d["unique_domains"] == 3
    assert d["wikipedia_pct"] == 50.0
    assert d["primary_gov_pct"] == 25.0
    assert d["top_domain"] == "wikipedia.org"


def test_analyze_query_excludes_blocked_engines():
    caps = {
        "bing": {"status": "ok", "method": "html", "results": _res("bing", ["https://a.com/1", "https://en.wikipedia.org/2"])},
        "ddg": {"status": "ok", "method": "html", "results": _res("ddg", ["https://www.a.com/1", "https://b.org/3"])},
        "google": {"status": "captcha", "method": "headless_chrome", "results": [], "note": "challenge"},
    }
    m = analyze_query(caps, 10)
    assert m["convergence"]["engines_compared"] == ["bing", "ddg"]
    assert m["pairwise"][0]["shared_domains"] == ["a.com"]
    assert m["pairwise"][0]["shared_urls"] == 1


def test_analyze_run_coverage():
    def cap(status, urls=()):
        return {"status": status, "method": "html", "results": _res("e", list(urls)), "note": ""}
    run = {"engines": ["bing", "ddg"], "queries": [
        {"id": "q1", "query": "one", "captures": {"bing": cap("ok", ["https://a.com"]), "ddg": cap("captcha")}},
        {"id": "q2", "query": "two", "captures": {"bing": cap("ok", ["https://b.com"]), "ddg": cap("rate_limited")}},
    ]}
    a = analyze_run(run, 10)
    assert a["coverage"]["ddg"]["block_rate_pct"] == 100.0
    assert a["coverage"]["bing"]["success_rate_pct"] == 100.0
    assert a["convergence"]["queries_with_2plus_engines"] == 0
    assert a["total_results_captured"] == 2


def test_query_term_match_flags_off_topic_capture():
    from search_audit.metrics import query_term_match
    on = _res("bing", ["https://example.org/a", "https://example.org/b"])
    on[0]["title"], on[1]["title"] = "Nord Stream pipeline sabotage", "Who sabotaged the pipeline"
    off = _res("bing", ["https://nordvpn.com/", "https://nordstrom.com/"])
    off[0]["title"], off[1]["title"] = "NordVPN best VPN", "Nordstrom online store"
    q = "Nord Stream pipeline sabotage who did it"
    assert query_term_match(q, on, 10) == 1.0
    assert query_term_match(q, off, 10) == 0.25
    assert query_term_match(q, [], 10) is None
