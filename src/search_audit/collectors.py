"""Pluggable search-engine collectors.

Each collector returns a :class:`Capture` with a ``status`` and a list of
normalized organic results.  Collection order for every engine:

1. An official / licensed API when the matching environment variable is set
   (``BRAVE_API_KEY``, ``SERPAPI_API_KEY`` / ``SERPAPI_KEY``, legacy ``BING_API_KEY``).
2. The engine's public HTML results page requested with ``requests``.
3. (Google only, optional) a headless Chrome ``--dump-dom`` fallback, because
   Google serves a JavaScript challenge to plain HTTP clients.

Collectors never try to solve or bypass CAPTCHAs or bot challenges; a blocked
response is recorded honestly as ``blocked`` / ``captcha`` / ``rate_limited``.
"""
from __future__ import annotations

import base64
import os
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable
from urllib.parse import quote_plus

import requests
from bs4 import BeautifulSoup

from .normalize import hostname, registrable_domain, unwrap_redirect

DEFAULT_UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

STATUS_OK = "ok"
STATUS_EMPTY = "empty"
STATUS_BLOCKED = "blocked"
STATUS_CAPTCHA = "captcha"
STATUS_RATE_LIMITED = "rate_limited"
STATUS_NEEDS_API_KEY = "needs_api_key"
STATUS_ERROR = "error"

FAILURE_STATUSES = {
    STATUS_BLOCKED, STATUS_CAPTCHA, STATUS_RATE_LIMITED, STATUS_NEEDS_API_KEY, STATUS_ERROR,
}


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


@dataclass
class Result:
    rank: int
    title: str
    url: str
    domain: str
    snippet: str
    engine: str
    captured_at: str


@dataclass
class Capture:
    engine: str
    query: str
    status: str
    method: str
    captured_at: str
    http_status: int | None = None
    note: str = ""
    results: list[Result] = field(default_factory=list)

    def to_dict(self) -> dict:
        from .degraded import capture_method_label
        d = asdict(self)
        d["capture_method"] = capture_method_label(self.method)
        return d


def make_result(rank: int, title: str, url: str, snippet: str, engine: str, captured_at: str) -> Result:
    url = unwrap_redirect(url)
    return Result(
        rank=rank,
        title=" ".join((title or "").split()),
        url=url,
        domain=registrable_domain(url),
        snippet=" ".join((snippet or "").split())[:500],
        engine=engine,
        captured_at=captured_at,
    )


class RateLimiter:
    """Simple per-engine polite delay between requests."""

    def __init__(self, delay: float = 3.0):
        self.delay = max(0.0, delay)
        self._last: dict[str, float] = {}

    def wait(self, engine: str) -> None:
        last = self._last.get(engine)
        if last is not None:
            remaining = self.delay - (time.monotonic() - last)
            if remaining > 0:
                time.sleep(remaining)
        self._last[engine] = time.monotonic()


def detect_block(html: str, http_status: int | None, engine: str) -> tuple[str | None, str]:
    """Return (status, note) if the response looks blocked, else (None, "")."""
    if http_status == 429:
        return STATUS_RATE_LIMITED, "HTTP 429 Too Many Requests"
    low = (html or "").lower()
    captcha_markers = [
        "unusual traffic", "not a robot", "g-recaptcha", "recaptcha", "hcaptcha",
        "captcha", "verify you are human", "are you a robot", "challenge-platform",
        "bots use duckduckgo", "anomaly-modal", "cf-chl", "flagged as being suspicious",
        "quick check before you continue searching", "schedule a captcha",
    ]
    for m in captcha_markers:
        if m in low:
            return STATUS_CAPTCHA, f"bot-challenge marker: '{m}'"
    if engine == "google" and ("/sorry/" in low or "detected unusual traffic" in low):
        return STATUS_CAPTCHA, "Google 'unusual traffic' interstitial (/sorry/)"
    if http_status in (401, 403):
        return STATUS_BLOCKED, f"HTTP {http_status}"
    if "enablejs" in low and engine == "google":
        return STATUS_BLOCKED, "JavaScript-required interstitial (enablejs)"
    if http_status is not None and http_status >= 500:
        return STATUS_ERROR, f"HTTP {http_status}"
    return None, ""


class BaseCollector:
    name = "base"

    def __init__(self, session: requests.Session | None = None, timeout: float = 20.0,
                 user_agent: str = DEFAULT_UA, env: dict | None = None,
                 cache_dir: str | Path | None = None, raw_dir: str | Path | None = None):
        self.session = session or requests.Session()
        self.timeout = timeout
        self.user_agent = user_agent
        self.env = os.environ if env is None else env
        self.cache_dir = Path(cache_dir) if cache_dir is not None else None
        self.raw_dir = Path(raw_dir) if raw_dir is not None else None

    def headers(self) -> dict:
        return {
            "User-Agent": self.user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        }

    def get(self, url: str, **kw) -> requests.Response:
        headers = self.headers()
        headers.update(kw.pop("headers", {}))
        return self.session.get(url, headers=headers, timeout=self.timeout, **kw)

    def finish(self, cap: Capture, max_results: int) -> Capture:
        # de-duplicate by URL keeping first occurrence, then re-rank
        seen, out = set(), []
        for r in cap.results:
            if not r.url or not r.url.startswith("http") or r.url in seen:
                continue
            seen.add(r.url)
            out.append(r)
        out = out[:max_results]
        for i, r in enumerate(out, 1):
            r.rank = i
        cap.results = out
        if cap.status == STATUS_OK and not out:
            cap.status = STATUS_EMPTY
            cap.note = cap.note or "no organic results parsed"
        return cap

    def _serpapi(self, serp_engine: str, query: str, max_results: int, query_id: str | None = None) -> Capture | None:
        from .serpapi import get_api_key, serpapi_collect
        if not get_api_key(self.env):
            return None
        return serpapi_collect(
            self, serp_engine, query, max_results=max_results,
            cache_dir=self.cache_dir, raw_dir=self.raw_dir, query_id=query_id,
        )

    def collect(self, query: str, max_results: int = 10, query_id: str | None = None) -> Capture:  # pragma: no cover
        raise NotImplementedError

    def _error(self, query: str, method: str, exc: Exception) -> Capture:
        return Capture(self.name, query, STATUS_ERROR, method, utc_now(),
                       note=f"{type(exc).__name__}: {exc}"[:300])


# --------------------------------------------------------------------------- #
# DuckDuckGo
# --------------------------------------------------------------------------- #
class DuckDuckGoCollector(BaseCollector):
    """DuckDuckGo via its no-JavaScript HTML endpoint (html.duckduckgo.com/html/)."""

    name = "ddg"

    def collect(self, query: str, max_results: int = 10, query_id: str | None = None) -> Capture:
        cap = self._serpapi("duckduckgo", query, max_results, query_id=query_id)
        if cap is not None:
            return cap
        method = "html"
        try:
            resp = self.session.post(
                "https://html.duckduckgo.com/html/",
                data={"q": query, "kl": "us-en"},
                headers=self.headers(), timeout=self.timeout,
            )
        except requests.RequestException as e:
            return self._error(query, method, e)
        cap = Capture(self.name, query, STATUS_OK, method, utc_now(), resp.status_code)
        st, note = detect_block(resp.text, resp.status_code, self.name)
        if st:
            cap.status, cap.note = st, note
            return cap
        cap.results = parse_ddg_html(resp.text, cap.captured_at)
        return self.finish(cap, max_results)


def parse_ddg_html(html: str, captured_at: str) -> list[Result]:
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for res in soup.select("div.result, div.web-result"):
        classes = " ".join(res.get("class", []))
        if "result--ad" in classes or res.select_one(".badge--ad"):
            continue
        a = res.select_one("a.result__a")
        if not a:
            continue
        sn = res.select_one(".result__snippet")
        out.append(make_result(len(out) + 1, a.get_text(" ", strip=True), a.get("href", ""),
                               sn.get_text(" ", strip=True) if sn else "", "ddg", captured_at))
    return out


# --------------------------------------------------------------------------- #
# Bing
# --------------------------------------------------------------------------- #
class BingCollector(BaseCollector):
    """Bing via SerpApi (SERPAPI_API_KEY / SERPAPI_KEY), legacy BING_API_KEY, or the public HTML page."""

    name = "bing"

    def collect(self, query: str, max_results: int = 10, query_id: str | None = None) -> Capture:
        cap = self._serpapi("bing", query, max_results, query_id=query_id)
        if cap is not None:
            return cap
        if self.env.get("BING_API_KEY"):
            cap = self._legacy_api(query, max_results)
            if cap.status == STATUS_OK and cap.results:
                return cap
            # fall through to HTML if the legacy key is rejected (API retired Aug 2025)
        method = "html"
        try:
            resp = self.get("https://www.bing.com/search",
                            params={"q": query, "count": max(10, max_results), "setlang": "en-US", "cc": "US"})
        except requests.RequestException as e:
            return self._error(query, method, e)
        cap = Capture(self.name, query, STATUS_OK, method, utc_now(), resp.status_code)
        st, note = detect_block(resp.text, resp.status_code, self.name)
        if st:
            cap.status, cap.note = st, note
            return cap
        cap.results = parse_bing_html(resp.text, cap.captured_at)
        return self.finish(cap, max_results)

    def _legacy_api(self, query: str, max_results: int) -> Capture:
        method = "bing_api_v7"
        try:
            resp = self.session.get(
                "https://api.bing.microsoft.com/v7.0/search",
                params={"q": query, "count": max_results, "mkt": "en-US"},
                headers={"Ocp-Apim-Subscription-Key": self.env["BING_API_KEY"]},
                timeout=self.timeout,
            )
        except requests.RequestException as e:
            return self._error(query, method, e)
        cap = Capture(self.name, query, STATUS_OK, method, utc_now(), resp.status_code)
        if resp.status_code != 200:
            cap.status = STATUS_NEEDS_API_KEY if resp.status_code in (401, 403, 404, 410) else STATUS_ERROR
            cap.note = f"legacy Bing API HTTP {resp.status_code} (Bing Search APIs were retired Aug 2025)"
            return cap
        for item in (resp.json().get("webPages") or {}).get("value", []):
            cap.results.append(make_result(len(cap.results) + 1, item.get("name", ""), item.get("url", ""),
                                           item.get("snippet", ""), self.name, cap.captured_at))
        return self.finish(cap, max_results)


def decode_bing_redirect(url: str) -> str:
    """Bing wraps result links as bing.com/ck/a?...&u=a1<base64url>."""
    if "bing.com/ck/a" not in url:
        return url
    try:
        from urllib.parse import parse_qs, urlparse
        u = parse_qs(urlparse(url).query).get("u", [""])[0]
        if u.startswith("a1"):
            b = u[2:]
            b += "=" * (-len(b) % 4)
            return base64.urlsafe_b64decode(b).decode("utf-8", "replace")
    except Exception:
        pass
    return url


def parse_bing_html(html: str, captured_at: str) -> list[Result]:
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for li in soup.select("li.b_algo"):
        a = li.select_one("h2 a") or li.select_one("a")
        if not a:
            continue
        href = decode_bing_redirect(a.get("href", ""))
        # Bing sometimes shows a cite URL instead; prefer decoded href
        p = li.select_one(".b_caption p") or li.select_one("p")
        out.append(make_result(len(out) + 1, a.get_text(" ", strip=True), href,
                               p.get_text(" ", strip=True) if p else "", "bing", captured_at))
    return out


# --------------------------------------------------------------------------- #
# Brave
# --------------------------------------------------------------------------- #
class BraveCollector(BaseCollector):
    """Brave Search via the official API (BRAVE_API_KEY), SerpApi, or the public HTML page."""

    name = "brave"

    def collect(self, query: str, max_results: int = 10, query_id: str | None = None) -> Capture:
        if self.env.get("BRAVE_API_KEY"):
            return self._api(query, max_results)
        cap = self._serpapi("brave", query, max_results, query_id=query_id)
        if cap is not None:
            return cap
        method = "html"
        try:
            resp = self.get("https://search.brave.com/search",
                            params={"q": query, "source": "web", "country": "us"})
        except requests.RequestException as e:
            return self._error(query, method, e)
        cap = Capture(self.name, query, STATUS_OK, method, utc_now(), resp.status_code)
        st, note = detect_block(resp.text, resp.status_code, self.name)
        if st:
            cap.status, cap.note = st, note
            return cap
        cap.results = parse_brave_html(resp.text, cap.captured_at)
        return self.finish(cap, max_results)

    def _api(self, query: str, max_results: int) -> Capture:
        method = "brave_api"
        try:
            resp = self.session.get(
                "https://api.search.brave.com/res/v1/web/search",
                params={"q": query, "count": min(20, max(10, max_results)), "country": "us"},
                headers={"Accept": "application/json",
                         "X-Subscription-Token": self.env["BRAVE_API_KEY"]},
                timeout=self.timeout,
            )
        except requests.RequestException as e:
            return self._error(query, method, e)
        cap = Capture(self.name, query, STATUS_OK, method, utc_now(), resp.status_code)
        if resp.status_code == 429:
            cap.status, cap.note = STATUS_RATE_LIMITED, "Brave API HTTP 429"
            return cap
        if resp.status_code in (401, 403, 422):
            cap.status, cap.note = STATUS_NEEDS_API_KEY, f"Brave API HTTP {resp.status_code} (check BRAVE_API_KEY)"
            return cap
        if resp.status_code != 200:
            cap.status, cap.note = STATUS_ERROR, f"Brave API HTTP {resp.status_code}"
            return cap
        for item in (resp.json().get("web") or {}).get("results", []):
            cap.results.append(make_result(len(cap.results) + 1, item.get("title", ""), item.get("url", ""),
                                           BeautifulSoup(item.get("description", ""), "html.parser").get_text(" "),
                                           self.name, cap.captured_at))
        return self.finish(cap, max_results)


def parse_brave_html(html: str, captured_at: str) -> list[Result]:
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for div in soup.select("div.snippet[data-type='web'], #results div.snippet"):
        a = div.select_one("a[href^='http']")
        if not a:
            continue
        href = a.get("href", "")
        if "search.brave.com" in hostname(href) or hostname(href).endswith("brave.com") and "/search" in href:
            continue
        t = div.select_one(".title, .snippet-title, div.title")
        title = (t.get("title") if t and t.get("title") else (t.get_text(" ", strip=True) if t else a.get_text(" ", strip=True)))
        d = div.select_one(".snippet-description, .snippet-content, p")
        out.append(make_result(len(out) + 1, title, href, d.get_text(" ", strip=True) if d else "",
                               "brave", captured_at))
    return out


# --------------------------------------------------------------------------- #
# Google
# --------------------------------------------------------------------------- #
class GoogleCollector(BaseCollector):
    """Google via SERPAPI_KEY, else plain HTTP, else optional headless Chrome."""

    name = "google"

    def __init__(self, *a, headless: bool = True, **kw):
        super().__init__(*a, **kw)
        self.headless = headless

    def collect(self, query: str, max_results: int = 10, query_id: str | None = None) -> Capture:
        cap = self._serpapi("google", query, max_results, query_id=query_id)
        if cap is not None:
            return cap
        method = "html"
        try:
            resp = self.get("https://www.google.com/search",
                            params={"q": query, "hl": "en", "gl": "us", "num": max(10, max_results)})
            cap = Capture(self.name, query, STATUS_OK, method, utc_now(), resp.status_code)
            st, note = detect_block(resp.text, resp.status_code, self.name)
            results = [] if st else parse_google_html(resp.text, cap.captured_at)
            if not st and not results and ("enablejs" in resp.text.lower() or "javascript" in resp.text.lower()[:5000]):
                st, note = STATUS_BLOCKED, "JavaScript-required interstitial"
            if results:
                cap.results = results
                return self.finish(cap, max_results)
        except requests.RequestException as e:
            cap = self._error(query, method, e)
            st, note = cap.status, cap.note
        if self.headless:
            hc = self._headless(query, max_results)
            if hc is not None:
                return hc
        cap.status = st or STATUS_EMPTY
        cap.note = note or "no organic results parsed"
        if self.headless is False and cap.status != STATUS_OK:
            cap.note += " (headless fallback disabled)"
        return cap

    def _headless(self, query: str, max_results: int) -> Capture | None:
        from .headless import HeadlessChrome, find_chrome

        method = "headless_chrome"
        if not find_chrome():
            return None
        url = f"https://www.google.com/search?q={quote_plus(query)}&hl=en&gl=us&num={max(10, max_results)}"
        try:
            with HeadlessChrome(user_agent=self.user_agent) as hc:
                final_url, html = hc.render(url)
        except Exception as e:  # chrome missing libs, startup failure, timeouts
            return self._error(query, method, e)
        cap = Capture(self.name, query, STATUS_OK, method, utc_now(), None)
        st, note = detect_block(html + " " + final_url, None, self.name)
        if st:
            cap.status, cap.note = st, note
            return cap
        cap.results = parse_google_html(html, cap.captured_at)
        return self.finish(cap, max_results)


def parse_google_html(html: str, captured_at: str) -> list[Result]:
    soup = BeautifulSoup(html, "html.parser")
    out, seen = [], set()
    for h3 in soup.select("h3"):
        a = h3.find_parent("a")
        if not a:
            continue
        href = unwrap_redirect(a.get("href", ""))
        if not href.startswith("http"):
            continue
        host = hostname(href)
        if host.endswith("google.com") or host.endswith("googleusercontent.com"):
            continue
        if href in seen:
            continue
        seen.add(href)
        snippet = ""
        block = h3.find_parent("div", class_=lambda c: c and "MjjYud" in c) or a.parent
        if block:
            for sel in ("div.VwiC3b", "div[data-sncf]", "span.aCOpRe"):
                s = block.select_one(sel)
                if s:
                    snippet = s.get_text(" ", strip=True)
                    break
        out.append(make_result(len(out) + 1, h3.get_text(" ", strip=True), href, snippet, "google", captured_at))
    return out


# --------------------------------------------------------------------------- #
# Yahoo
# --------------------------------------------------------------------------- #
class YahooCollector(BaseCollector):
    """Yahoo Search via SerpApi (SERPAPI_API_KEY / SERPAPI_KEY) or public HTML."""

    name = "yahoo"

    def collect(self, query: str, max_results: int = 10, query_id: str | None = None) -> Capture:
        cap = self._serpapi("yahoo", query, max_results, query_id=query_id)
        if cap is not None:
            return cap
        method = "html"
        try:
            resp = self.get("https://search.yahoo.com/search", params={"p": query})
        except requests.RequestException as e:
            return self._error(query, method, e)
        cap = Capture(self.name, query, STATUS_OK, method, utc_now(), resp.status_code)
        st, note = detect_block(resp.text, resp.status_code, self.name)
        if st:
            cap.status, cap.note = st, note
            return cap
        cap.results = parse_yahoo_html(resp.text, cap.captured_at)
        return self.finish(cap, max_results)


def parse_yahoo_html(html: str, captured_at: str) -> list[Result]:
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for div in soup.select("div.dd.algo, div.algo"):
        a = div.select_one("h3 a") or div.select_one("a")
        if not a:
            continue
        href = a.get("href", "")
        if not href.startswith("http"):
            continue
        sn = div.select_one("div.compText p, p")
        out.append(make_result(len(out) + 1, a.get_text(" ", strip=True), href,
                               sn.get_text(" ", strip=True) if sn else "", "yahoo", captured_at))
    return out


COLLECTORS: dict[str, Callable[..., BaseCollector]] = {
    "ddg": DuckDuckGoCollector,
    "bing": BingCollector,
    "brave": BraveCollector,
    "google": GoogleCollector,
    "yahoo": YahooCollector,
}

ENGINE_ALIASES = {
    "duckduckgo": "ddg",
    "google": "google",
    "bing": "bing",
    "brave": "brave",
    "ddg": "ddg",
    "yahoo": "yahoo",
}


def get_collector(name: str, **kw) -> BaseCollector:
    key = ENGINE_ALIASES.get(name.strip().lower())
    if key is None:
        raise ValueError(f"unknown engine '{name}' (choose from: {', '.join(COLLECTORS)})")
    if key != "google":
        kw.pop("headless", None)
    return COLLECTORS[key](**kw)
