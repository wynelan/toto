import json
from unittest.mock import MagicMock

from search_audit.collectors import STATUS_EMPTY, STATUS_OK
from search_audit.metrics import analyze_run
from search_audit.serpapi import SerpApiCollector, build_params, cache_path_for


def test_build_params_engine_specific():
    assert build_params("google", "mkultra")["q"] == "mkultra"
    assert build_params("bing", "mkultra")["cc"] == "US"
    assert build_params("duckduckgo", "mkultra")["kl"] == "us-en"
    yahoo = build_params("yahoo", "mkultra")
    assert yahoo["p"] == "mkultra" and "q" not in yahoo


def test_serpapi_caches_raw_json_and_strips_api_key(tmp_path):
    fake_resp = MagicMock()
    fake_resp.status_code = 200
    fake_resp.json.return_value = {
        "search_metadata": {"created_at": "2026-12-17 22:00:00 UTC"},
        "search_parameters": {"engine": "google", "q": "mkultra", "api_key": "SECRET_SHOULD_NOT_BE_SAVED"},
        "organic_results": [
            {"position": 1, "title": "CIA FOIA", "link": "https://www.cia.gov/readingroom/mkultra", "snippet": "Declassified."},
            {"position": 2, "title": "Wikipedia", "link": "https://en.wikipedia.org/wiki/MKUltra", "snippet": "Project MKUltra."},
        ],
    }
    session = MagicMock()
    session.get.return_value = fake_resp

    cache_dir = tmp_path / "cache"
    raw_dir = tmp_path / "raw"
    col = SerpApiCollector(
        "google",
        session=session,
        env={"SERPAPI_API_KEY": "SECRET_SHOULD_NOT_BE_SAVED"},
        cache_dir=cache_dir,
        raw_dir=raw_dir,
    )

    # First call hits network
    cap1 = col.collect("mkultra", max_results=10, query_id="mkultra")
    assert cap1.status == STATUS_OK
    assert len(cap1.results) == 2
    assert session.get.call_count == 1

    # Cache file exists and does NOT contain the secret key
    cpath = cache_path_for(cache_dir, "google", build_params("google", "mkultra", 10))
    assert cpath.exists()
    raw_text = cpath.read_text(encoding="utf-8")
    assert "SECRET_SHOULD_NOT_BE_SAVED" not in raw_text
    assert (raw_dir / "google" / "mkultra.json").exists()

    # Second call uses cache -> 0 additional HTTP requests
    cap2 = col.collect("mkultra", max_results=10, query_id="mkultra")
    assert cap2.status == STATUS_OK
    assert cap2.note == "cached"
    assert len(cap2.results) == 2
    assert session.get.call_count == 1


def test_serpapi_empty_response(tmp_path):
    fake_resp = MagicMock()
    fake_resp.status_code = 200
    fake_resp.json.return_value = {"error": "Google hasn't returned any results for this query."}
    session = MagicMock()
    session.get.return_value = fake_resp

    col = SerpApiCollector("google", session=session, env={"SERPAPI_API_KEY": "k"}, cache_dir=tmp_path)
    cap = col.collect("zzzzzz_empty", max_results=10)
    assert cap.status == STATUS_EMPTY


def test_exclusive_domains_and_rank_shifts():
    run = {
        "engines": ["google", "bing"],
        "queries": [{
            "id": "q1", "category": "History", "query": "mkultra",
            "captures": {
                "google": {"status": "ok", "method": "serpapi:google", "results": [
                    {"rank": 1, "title": "Wiki", "url": "https://en.wikipedia.org/wiki/MKUltra", "domain": "wikipedia.org", "snippet": ""},
                    {"rank": 2, "title": "CIA", "url": "https://www.cia.gov/doc", "domain": "cia.gov", "snippet": ""},
                ]},
                "bing": {"status": "ok", "method": "serpapi:bing", "results": [
                    {"rank": 1, "title": "Britannica", "url": "https://www.britannica.com/mkultra", "domain": "britannica.com", "snippet": ""},
                    {"rank": 2, "title": "Other", "url": "https://example.org/a", "domain": "example.org", "snippet": ""},
                    {"rank": 3, "title": "Other2", "url": "https://example.org/b", "domain": "example.org", "snippet": ""},
                    {"rank": 4, "title": "Wiki", "url": "https://en.wikipedia.org/wiki/MKUltra", "domain": "wikipedia.org", "snippet": ""},
                ]},
            },
        }],
    }
    a = analyze_run(run, n=10)
    assert a["per_query"][0]["exclusive_domains"]["google"] == ["cia.gov"]
    assert a["per_query"][0]["exclusive_domains"]["bing"] == ["britannica.com", "example.org"]
    assert a["rank_shifts"]["shared_url_instances"] == 1
    assert a["rank_shifts"]["max_rank_spread"] == 3
    assert a["rank_shifts"]["shifted_by_3plus"] == 1
