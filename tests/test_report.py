import csv
import json

from search_audit.report import write_report


def _res(urls):
    return [{"rank": i, "title": f"Title {i}", "url": u, "domain": "", "snippet": "", "engine": "e",
             "captured_at": "2026-01-01T00:00:00Z"} for i, u in enumerate(urls, 1)]


def test_write_report_outputs(tmp_path):
    run = {
        "tool_version": "0.1.0", "started_at": "2026-01-01T00:00:00Z", "query_set": "test",
        "engines": ["bing", "ddg", "google"], "top_n": 10,
        "queries": [{
            "id": "mkultra", "category": "History", "query": "MKUltra CIA documents",
            "captures": {
                "bing": {"status": "ok", "method": "html", "note": "",
                         "results": _res(["https://en.wikipedia.org/wiki/MKUltra", "https://www.cia.gov/x"])},
                "ddg": {"status": "ok", "method": "html", "note": "",
                        "results": _res(["https://en.wikipedia.org/wiki/MKUltra", "https://example.org/y"])},
                "google": {"status": "captcha", "method": "headless_chrome", "note": "challenge", "results": []},
            },
        }],
    }
    (tmp_path / "results.json").write_text(json.dumps(run))
    analysis = write_report(tmp_path)
    assert (tmp_path / "summary.csv").exists()
    md = (tmp_path / "report.md").read_text()
    assert "Engine coverage" in md and "MKUltra CIA documents" in md
    assert "captcha" in md
    rows = list(csv.DictReader(open(tmp_path / "summary.csv")))
    assert len(rows) == 1
    assert rows[0]["google_status"] == "captcha"
    assert rows[0]["shared_by_all_domains"] == "wikipedia.org"
    saved = json.loads((tmp_path / "results.json").read_text())
    assert "analysis" in saved
    assert analysis["coverage"]["google"]["blocked_or_captcha_or_rate_limited"] == 1


def test_write_report_includes_new_metrics(tmp_path):
    run = {
        "tool_version": "0.1.0", "started_at": "2026-01-01T00:00:00Z", "query_set": "test",
        "engines": ["google", "bing", "yahoo"], "top_n": 10,
        "queries": [{
            "id": "mkultra", "category": "History", "query": "MKUltra CIA documents",
            "captures": {
                "google": {"status": "ok", "method": "serpapi:google", "note": "",
                           "results": _res(["https://en.wikipedia.org/wiki/MKUltra", "https://example.org/a"])},
                "bing": {"status": "ok", "method": "serpapi:bing", "note": "",
                         "results": _res(["https://www.cia.gov/mkultra", "https://en.wikipedia.org/wiki/MKUltra"])},
                "yahoo": {"status": "ok", "method": "serpapi:yahoo", "note": "",
                          "results": _res(["https://www.cia.gov/mkultra", "https://en.wikipedia.org/wiki/MKUltra"])},
            },
        }],
    }
    (tmp_path / "results.json").write_text(json.dumps(run))
    analysis = write_report(tmp_path)
    md = (tmp_path / "report.md").read_text()
    assert "Leave-one-out overlap breakdown" in md
    assert "Mutually exclusive 3-bucket source mix" in md
    assert "On-topic %" in md
    rows = list(csv.DictReader(open(tmp_path / "summary.csv")))
    assert rows[0]["google_mainstream_wikipedia_pct"] == "50.0"
    assert rows[0]["google_independent_other_pct"] == "50.0"
    assert rows[0]["bing_institutional_primary_pct"] == "50.0"
    assert "leave_one_out" in analysis
    assert "source_mix" in analysis
