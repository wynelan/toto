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
    def cap(status, urls=(), title=""):
        rs = _res("e", list(urls))
        for r in rs:
            r["title"] = title or r["title"]
        return {"status": status, "method": "html", "results": rs, "note": ""}
    # titles repeat the query terms so these captures are not set aside as degraded
    run = {"engines": ["bing", "ddg"], "queries": [
        {"id": "q1", "query": "apple pie", "captures": {"bing": cap("ok", ["https://a.com"], "apple pie"), "ddg": cap("captcha")}},
        {"id": "q2", "query": "banana bread", "captures": {"bing": cap("ok", ["https://b.com"], "banana bread"), "ddg": cap("rate_limited")}},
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


def test_source_bucket_and_mix_sum_to_100():
    from search_audit.metrics import source_bucket, source_mix
    assert source_bucket("https://www.cia.gov/readingroom") == "institutional_primary"
    assert source_bucket("https://en.wikipedia.org/wiki/MKUltra") == "mainstream_wikipedia"
    assert source_bucket("https://www.nytimes.com/2026/01/01/story") == "mainstream_wikipedia"
    assert source_bucket("https://substack.com/p/independent") == "independent_other"

    sm = source_mix(_res("x", [
        "https://en.wikipedia.org/a",
        "https://www.cia.gov/b",
        "https://example.org/c",
    ]), 10)
    assert sm["results"] == 3
    assert sm["mainstream_wikipedia_count"] == 1
    assert sm["institutional_primary_count"] == 1
    assert sm["independent_other_count"] == 1
    total_pct = round(sm["mainstream_wikipedia_pct"] + sm["institutional_primary_pct"] + sm["independent_other_pct"], 1)
    assert total_pct == 100.0
    assert source_mix([], 10) == {"results": 0}


def test_leave_one_out_and_on_topic_summary():
    def cap(urls, titles=None):
        rs = _res("e", urls)
        if titles:
            for r, t in zip(rs, titles):
                r["title"] = t
        return {"status": "ok", "method": "serpapi", "results": rs, "note": ""}

    # bing and yahoo share 2/2 domains (Jaccard 1.0); google shares 0/4 with them (Jaccard 0.0)
    run = {
        "engines": ["google", "bing", "yahoo"],
        "queries": [
            {
                "id": "q1",
                "category": "History",
                "query": "mkultra cia documents",
                "captures": {
                    "google": cap(["https://www.nytimes.com/1", "https://example.org/2"], ["MKUltra CIA documents", "Other"]),
                    "bing": cap(["https://www.cia.gov/1", "https://en.wikipedia.org/2"], ["MKUltra CIA documents", "Wiki"]),
                    "yahoo": cap(["https://www.cia.gov/1", "https://en.wikipedia.org/2"], ["Unrelated shopping", "Random"]),
                },
            }
        ],
    }
    a = analyze_run(run, 10)
    assert a["leave_one_out"]["google"]["others_vs_others"] == 1.0
    assert a["leave_one_out"]["google"]["focal_vs_others"] == 0.0
    assert a["leave_one_out"]["google"]["gap"] == 1.0
    assert a["leave_one_out"]["bing"]["others_vs_others"] == 0.0
    assert a["leave_one_out"]["bing"]["focal_vs_others"] == 0.5
    assert a["leave_one_out"]["bing"]["gap"] == -0.5

    for e in ("google", "bing", "yahoo"):
        sm = a["source_mix"][e]
        assert round(sm["mainstream_wikipedia_pct"] + sm["institutional_primary_pct"] + sm["independent_other_pct"], 1) == 100.0

    qtm = a["query_term_match"]
    assert qtm["mean_pct_by_engine"]["google"] == 100.0
    assert qtm["low_match_count_by_engine"]["google"] == 0
    assert qtm["low_match_count_by_engine"]["yahoo"] == 1
