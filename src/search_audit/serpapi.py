"""SerpApi adapter with local raw-JSON disk caching.

Reads the API key from the environment at runtime (SERPAPI_API_KEY or
legacy SERPAPI_KEY) and never prints, logs, or persists the key to disk.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path
from typing import Any

import requests

from .collectors import (
    BaseCollector,
    Capture,
    STATUS_EMPTY,
    STATUS_ERROR,
    STATUS_NEEDS_API_KEY,
    STATUS_OK,
    STATUS_RATE_LIMITED,
    make_result,
    utc_now,
)

SERPAPI_SEARCH_URL = "https://serpapi.com/search.json"
SERPAPI_ACCOUNT_URL = "https://serpapi.com/account.json"

SERPAPI_ENGINES = {
    "google": "google",
    "bing": "bing",
    "ddg": "duckduckgo",
    "duckduckgo": "duckduckgo",
    "yahoo": "yahoo",
    "brave": "brave",
}

CANONICAL_ENGINE_NAME = {
    "google": "google",
    "bing": "bing",
    "duckduckgo": "ddg",
    "ddg": "ddg",
    "yahoo": "yahoo",
    "brave": "brave",
}


def get_api_key(env: dict[str, str] | None = None) -> str:
    """Return the SerpApi key from env (SERPAPI_API_KEY preferred, else SERPAPI_KEY)."""
    src = os.environ if env is None else env
    return (src.get("SERPAPI_API_KEY") or src.get("SERPAPI_KEY") or "").strip()


def build_params(serp_engine: str, query: str, max_results: int = 10) -> dict[str, Any]:
    """Build engine-specific SerpApi query parameters (excluding api_key)."""
    n = max(10, int(max_results))
    if serp_engine == "yahoo":
        return {"engine": "yahoo", "p": query, "vc": "us", "vl": "lang_en"}
    if serp_engine == "duckduckgo":
        return {"engine": "duckduckgo", "q": query, "kl": "us-en"}
    if serp_engine == "bing":
        return {"engine": "bing", "q": query, "cc": "US", "mkt": "en-US", "count": n}
    if serp_engine == "brave":
        return {"engine": "brave", "q": query, "country": "us"}
    return {"engine": serp_engine, "q": query, "hl": "en", "gl": "us", "num": n}


def _slug(text: str, max_len: int = 40) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return (s[:max_len] or "query").strip("-")


def cache_path_for(cache_dir: Path, serp_engine: str, params: dict[str, Any]) -> Path:
    """Deterministic cache filename for an (engine, params) pair without api_key."""
    clean = {k: v for k, v in sorted(params.items()) if k != "api_key"}
    digest = hashlib.sha256(json.dumps(clean, sort_keys=True).encode("utf-8")).hexdigest()[:12]
    q = str(clean.get("q") or clean.get("p") or "")
    return cache_dir / f"{serp_engine}__{_slug(q)}__{digest}.json"


def _sanitize_payload(data: Any) -> Any:
    """Strip any accidental api_key field before saving raw JSON to disk."""
    if isinstance(data, dict):
        return {k: _sanitize_payload(v) for k, v in data.items() if "api_key" not in k.lower()}
    if isinstance(data, list):
        return [_sanitize_payload(x) for x in data]
    return data


def _extract_results(data: dict[str, Any], engine_name: str, captured_at: str) -> list:
    out = []
    for item in data.get("organic_results") or []:
        link = item.get("link") or item.get("redirect_link") or ""
        title = item.get("title") or ""
        snippet = item.get("snippet") or item.get("description") or ""
        out.append(make_result(len(out) + 1, title, link, snippet, engine_name, captured_at))
    return out


def _write_raw_copy(raw_dir: Path | None, serp_engine: str, query_id: str | None, query: str, payload: dict) -> None:
    if raw_dir is None:
        return
    eng_dir = Path(raw_dir) / serp_engine
    eng_dir.mkdir(parents=True, exist_ok=True)
    name = _slug(query_id or query, max_len=60) + ".json"
    (eng_dir / name).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def serpapi_collect(
    collector: BaseCollector,
    serp_engine: str,
    query: str,
    max_results: int = 10,
    cache_dir: str | Path | None = None,
    raw_dir: str | Path | None = None,
    query_id: str | None = None,
) -> Capture:
    """Collect organic results for query on serp_engine via SerpApi.

    If cache_dir is set and a cached raw JSON file exists for this exact
    (engine, query, params), it is loaded from disk with 0 API requests.
    """
    serp_engine = SERPAPI_ENGINES.get(serp_engine.strip().lower(), serp_engine.strip().lower())
    method = f"serpapi:{serp_engine}"
    params = build_params(serp_engine, query, max_results)

    c_path: Path | None = None
    if cache_dir is not None:
        cdir = Path(cache_dir)
        cdir.mkdir(parents=True, exist_ok=True)
        c_path = cache_path_for(cdir, serp_engine, params)
        if c_path.exists():
            try:
                cached = json.loads(c_path.read_text(encoding="utf-8"))
                captured_at = (cached.get("search_metadata") or {}).get("created_at") or utc_now()
                if isinstance(captured_at, str) and captured_at.endswith(" UTC"):
                    captured_at = captured_at[:-4].replace(" ", "T") + "Z"
                cap = Capture(collector.name, query, STATUS_OK, method, captured_at, 200, note="cached")
                if cached.get("error"):
                    err = str(cached["error"])
                    cap.status = STATUS_EMPTY if "hasn't returned any results" in err else STATUS_ERROR
                    cap.note = f"cached: {err[:280]}"
                    _write_raw_copy(Path(raw_dir) if raw_dir else None, serp_engine, query_id, query, cached)
                    return cap
                cap.results = _extract_results(cached, collector.name, cap.captured_at)
                _write_raw_copy(Path(raw_dir) if raw_dir else None, serp_engine, query_id, query, cached)
                return collector.finish(cap, max_results)
            except (OSError, ValueError):
                pass

    api_key = get_api_key(collector.env)
    if not api_key:
        return Capture(
            collector.name, query, STATUS_NEEDS_API_KEY, method, utc_now(),
            note="SERPAPI_API_KEY not set",
        )

    req_params = dict(params)
    req_params["api_key"] = api_key
    try:
        resp = collector.session.get(
            SERPAPI_SEARCH_URL,
            params=req_params,
            timeout=collector.timeout + 25,
        )
    except requests.RequestException as e:
        return collector._error(query, method, e)

    cap = Capture(collector.name, query, STATUS_OK, method, utc_now(), resp.status_code)
    if resp.status_code == 401:
        cap.status, cap.note = STATUS_NEEDS_API_KEY, "SerpApi HTTP 401 (check SERPAPI_API_KEY)"
        return cap
    if resp.status_code == 429:
        cap.status, cap.note = STATUS_RATE_LIMITED, "SerpApi HTTP 429"
        return cap
    try:
        data = resp.json()
    except ValueError:
        cap.status, cap.note = STATUS_ERROR, f"SerpApi returned non-JSON (HTTP {resp.status_code})"
        return cap

    safe_data = _sanitize_payload(data)

    if resp.status_code != 200 or safe_data.get("error"):
        err = str(safe_data.get("error", f"HTTP {resp.status_code}"))
        if "hasn't returned any results" in err:
            cap.status = STATUS_EMPTY
            if c_path is not None:
                c_path.write_text(json.dumps(safe_data, indent=2, ensure_ascii=False), encoding="utf-8")
            _write_raw_copy(Path(raw_dir) if raw_dir else None, serp_engine, query_id, query, safe_data)
        else:
            cap.status = STATUS_ERROR
        cap.note = err[:300]
        return cap

    if c_path is not None:
        c_path.write_text(json.dumps(safe_data, indent=2, ensure_ascii=False), encoding="utf-8")
    _write_raw_copy(Path(raw_dir) if raw_dir else None, serp_engine, query_id, query, safe_data)

    cap.results = _extract_results(safe_data, collector.name, cap.captured_at)
    return collector.finish(cap, max_results)


class SerpApiCollector(BaseCollector):
    """Single-module SerpApi collector parameterized by engine."""

    def __init__(
        self,
        engine: str,
        *args,
        cache_dir: str | Path | None = None,
        raw_dir: str | Path | None = None,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)
        key = engine.strip().lower()
        if key not in SERPAPI_ENGINES:
            raise ValueError(
                f"unsupported SerpApi engine '{engine}' (choose from: {', '.join(sorted(SERPAPI_ENGINES))})"
            )
        self.serp_engine = SERPAPI_ENGINES[key]
        self.name = CANONICAL_ENGINE_NAME[key]
        self.cache_dir = Path(cache_dir) if cache_dir is not None else None
        self.raw_dir = Path(raw_dir) if raw_dir is not None else None

    def collect(self, query: str, max_results: int = 10, query_id: str | None = None) -> Capture:
        return serpapi_collect(
            self,
            self.serp_engine,
            query,
            max_results=max_results,
            cache_dir=self.cache_dir,
            raw_dir=self.raw_dir,
            query_id=query_id,
        )


def get_account_quota(env: dict[str, str] | None = None, timeout: float = 15.0) -> dict[str, Any]:
    """Fetch SerpApi quota fields without exposing the API key or account email."""
    api_key = get_api_key(env)
    if not api_key:
        raise RuntimeError("SERPAPI_API_KEY not set")
    resp = requests.get(SERPAPI_ACCOUNT_URL, params={"api_key": api_key}, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    return {
        k: v
        for k, v in data.items()
        if not any(s in k.lower() for s in ("key", "email", "account_id"))
    }
