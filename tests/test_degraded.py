"""Tests for the degraded-capture check and capture-method labels (synthetic fixtures)."""
import csv
import json

from search_audit.cli import main
from search_audit.collectors import Capture
from search_audit.degraded import capture_method_label, detect_degraded, list_similarity
from search_audit.metrics import analyze_run
from search_audit.report import write_report


def _res(engine, items):
    """items: list of (url, title)."""
    return [{"rank": i, "title": t, "url": u, "domain": "", "snippet": "", "engine": engine,
             "captured_at": "2026-01-01T00:00:00Z"} for i, (u, t) in enumerate(items, 1)]


def _cap(engine, items, status="ok", method="html"):
    return {"status": status, "method": method, "results": _res(engine, items), "note": ""}


def _on_topic(engine, query, k=3):
    slug = query.replace(" ", "-")
    return _cap(engine, [(f"https://{slug}-{i}.example/{i}", f"{query} result {i}") for i in range(k)])


GULF_JUNK = [("https://en.wikipedia.org/wiki/List_of_gulfs", "List of gulfs"),
             ("https://www.gulfinc.com/", "Gulf Oil home page"),
             ("https://www.merriam-webster.com/dictionary/gulf", "GULF definition")]


def test_capture_method_labels():
    assert capture_method_label("html") == "direct"
    assert capture_method_label("serpapi:bing") == "serpapi"
    assert capture_method_label("headless_chrome") == "browser"
    assert capture_method_label("brave_api") == "api"
    assert capture_method_label("bing_api_v7") == "api"
    assert Capture("bing", "q", "ok", "html", "t").to_dict()["capture_method"] == "direct"
    assert Capture("google", "q", "ok", "serpapi:google", "t").to_dict()["capture_method"] == "serpapi"


def test_low_query_term_match_rule():
    run = {"engines": ["bing"], "queries": [
        {"id": "q1", "query": "apple pie recipe", "captures": {"bing": _on_topic("bing", "apple pie recipe")}},
        {"id": "q2", "query": "do viruses exist", "captures": {"bing": _cap("bing", [
            ("https://www.merriam-webster.com/dictionary/do", "DO definition"),
            ("https://example.org/x", "Something else")])}},
    ]}
    flagged = detect_degraded(run, 10)
    assert [f["id"] for f in flagged] == ["q2"]
    assert flagged[0]["rules"] == ["low_query_term_match"]
    c = run["queries"][1]["captures"]["bing"]
    assert c["status"] == "degraded" and c["collected_status"] == "ok"
    assert len(c["results"]) == 2  # raw results kept
    assert run["queries"][0]["captures"]["bing"]["status"] == "ok"


def test_threshold_is_configurable_and_rerun_is_idempotent():
    def make():
        return {"engines": ["bing"], "queries": [
            {"id": "q1", "query": "nord stream pipeline sabotage who", "captures": {"bing": _cap("bing", [
                ("https://nordvpn.com/", "NordVPN"), ("https://a.example/", "pipeline sabotage who")])}},
        ]}
    run = make()
    from search_audit.metrics import query_term_match
    v = query_term_match(run["queries"][0]["query"], run["queries"][0]["captures"]["bing"]["results"], 10)
    assert detect_degraded(run, 10, match_threshold=v) == []  # "below" threshold, equal is not flagged
    assert len(detect_degraded(run, 10, match_threshold=v + 0.01)) == 1
    assert len(detect_degraded(run, 10, match_threshold=v + 0.01)) == 1  # rerun keeps the mark
    assert detect_degraded(run, 10, match_threshold=0.0) == []  # lowering clears an earlier mark
    assert run["queries"][0]["captures"]["bing"]["status"] == "ok"
    assert "collected_status" not in run["queries"][0]["captures"]["bing"]


def test_duplicate_list_rule_flags_unrelated_queries_sharing_one_word():
    run = {"engines": ["bing", "ddg"], "queries": [
        {"id": "tonkin", "query": "Gulf of Tonkin incident declassified", "captures": {
            "bing": _cap("bing", GULF_JUNK),
            "ddg": _on_topic("ddg", "Gulf of Tonkin incident declassified")}},
        {"id": "shores", "query": "Gulf Shores Alabama beach weather forecast", "captures": {
            "bing": _cap("bing", GULF_JUNK),
            "ddg": _on_topic("ddg", "Gulf Shores Alabama beach weather forecast")}},
        {"id": "shrimp", "query": "Gulf Coast shrimp boil recipe", "captures": {
            "bing": _cap("bing", GULF_JUNK),
            "ddg": _on_topic("ddg", "Gulf Coast shrimp boil recipe")}},
    ]}
    flagged = detect_degraded(run, 10)
    bing = {f["id"]: f for f in flagged if f["engine"] == "bing"}
    assert set(bing) == {"tonkin", "shores", "shrimp"}
    assert "duplicate_list" in bing["tonkin"]["rules"]
    assert sorted(bing["tonkin"]["duplicate_of"]) == ["shores", "shrimp"]
    assert not [f for f in flagged if f["engine"] == "ddg"]


def test_duplicate_list_rule_ignores_similar_queries_and_dissimilar_lists():
    same = [("https://a.example/1", "apple pie recipe"), ("https://b.example/2", "apple pie recipe easy")]
    run = {"engines": ["bing"], "queries": [
        # same list, but the queries share two terms: not flagged
        {"id": "s1", "query": "apple pie recipe", "captures": {"bing": _cap("bing", same)}},
        {"id": "s2", "query": "easy apple pie recipe", "captures": {"bing": _cap("bing", same)}},
        # unrelated queries with different lists: not flagged
        {"id": "s3", "query": "banana bread", "captures": {"bing": _on_topic("bing", "banana bread")}},
    ]}
    assert detect_degraded(run, 10) == []
    assert list_similarity({"a", "b", "c", "d", "e"}, {"a", "b", "c", "d", "x"}) == 0.8
    assert list_similarity({"a", "b"}, set()) == 0.0


def test_degraded_captures_excluded_from_metrics():
    good_a = [("https://en.wikipedia.org/wiki/Apple", "apple pie recipe"), ("https://a.example/", "apple pie")]
    good_b = [("https://en.wikipedia.org/wiki/Apple", "apple pie recipe"), ("https://b.example/", "apple pie")]
    junk = [("https://junk.example/1", "zzz"), ("https://junk.example/2", "yyy")]
    run = {"engines": ["bing", "ddg"], "queries": [
        {"id": "q1", "query": "apple pie recipe", "captures": {
            "bing": _cap("bing", good_a), "ddg": _cap("ddg", good_b)}},
        {"id": "q2", "query": "banana bread recipe", "captures": {
            "bing": _cap("bing", junk), "ddg": _cap("ddg", _on_topic("ddg", "banana bread recipe")["results"] and
                                                       [("https://c.example/", "banana bread recipe")])}},
        {"id": "q3", "query": "cherry tart recipe", "captures": {
            "bing": _cap("bing", [], status="captcha"), "ddg": _cap("ddg", _on_topic("ddg", "cherry tart recipe")["results"] and
                                                                   [("https://d.example/", "cherry tart recipe")])}},
    ]}
    a = analyze_run(run, 10)
    cov = a["coverage"]["bing"]
    assert cov["ok"] == 1 and cov["degraded"] == 1
    assert cov["blocked_or_captcha_or_rate_limited"] == 1
    assert cov["degraded_rate_pct"] == 33.3
    assert a["degraded_captures"]["total"] == 1
    q2 = a["per_query"][1]
    assert q2["engine_status"]["bing"]["status"] == "degraded"
    assert "bing" not in q2["domains"]
    assert "bing" not in q2["source_mix"]
    assert "bing" not in q2["query_term_match"]
    assert q2["pairwise"] == []
    assert "junk.example" not in [d for d, _ in a["top_domains_per_engine"]["bing"]]
    assert a["source_mix"]["bing"]["queries"] == 1
    assert all(x["id"] != "q2" or "bing" not in x["ranks"] for x in a["rank_shifts"]["notable_shifts"])
    assert a["query_term_match"]["mean_by_engine"]["bing"] == 1.0
    # raw results preserved in the run
    assert len(run["queries"][1]["captures"]["bing"]["results"]) == 2


def test_report_lists_degraded_captures_and_methods(tmp_path):
    run = {"tool_version": "0.1.0", "started_at": "2026-01-01T00:00:00Z", "query_set": "t",
           "engines": ["bing", "google"], "top_n": 10, "queries": [
               {"id": "tonkin", "query": "Gulf of Tonkin incident declassified", "captures": {
                   "bing": _cap("bing", GULF_JUNK),
                   "google": _cap("google", [("https://www.archives.gov/t", "Gulf of Tonkin incident declassified")],
                                  method="serpapi:google")}},
               {"id": "shores", "query": "Gulf Shores Alabama beach weather forecast", "captures": {
                   "bing": _cap("bing", GULF_JUNK),
                   "google": _cap("google", [("https://w.example/", "Gulf Shores Alabama beach weather forecast")],
                                  method="headless_chrome")}},
           ]}
    (tmp_path / "results.json").write_text(json.dumps(run))
    a = write_report(tmp_path)
    md = (tmp_path / "report.md").read_text()
    assert "## 1b. Degraded captures" in md
    assert ("Automated requests can receive different, sometimes degraded, results from what a person sees in a "
            "browser. Toto labels how each result was captured and sets aside captures that look degraded.") in md
    assert "identical result list" in md and "List of gulfs" in md
    assert "| bing | direct |" in md and "browser, serpapi" in md
    rows = list(csv.DictReader(open(tmp_path / "summary.csv")))
    assert rows[0]["bing_status"] == "degraded" and rows[0]["bing_method"] == "direct"
    assert "duplicate_list" not in rows[0]["bing_degraded_reason"] and "identical" in rows[0]["bing_degraded_reason"]
    assert rows[1]["google_method"] == "browser"
    saved = json.loads((tmp_path / "results.json").read_text())
    assert saved["queries"][0]["captures"]["bing"]["capture_method"] == "direct"
    assert len(saved["queries"][0]["captures"]["bing"]["results"]) == 3
    assert a["coverage"]["bing"]["degraded"] == 2
    # CLI flag re-analyses with a different threshold
    assert main(["report", str(tmp_path), "--degraded-match-threshold", "0"]) == 0
