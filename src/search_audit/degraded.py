"""Degraded-capture detection and capture-method labels.

Search engines can answer automated requests with results that differ from what a
person sees in a browser, sometimes results that ignore most of the query.  Toto
therefore labels how every capture was obtained and sets aside captures that look
degraded, the same way blocked captures are set aside.  The checks are descriptive
collection checks; they say nothing about why an engine returned a given page.

Two rules mark an ``ok`` capture as degraded:

* ``low_query_term_match`` - the capture's query-term match is below a threshold
  (default 0.25).
* ``duplicate_list`` - the same engine returned an identical or near-identical
  result list (at least 80% of the URLs in common) for two or more different
  queries in the same run whose query terms share at most one word.
"""
from __future__ import annotations

from itertools import combinations

from .metrics import _tokens, query_term_match, top_n, url_set

DEGRADED_STATUS = "degraded"
DEFAULT_DEGRADED_MATCH_THRESHOLD = 0.25
DUPLICATE_LIST_SIMILARITY = 0.8
MAX_SHARED_QUERY_TERMS = 1

RULE_LOW_MATCH = "low_query_term_match"
RULE_DUPLICATE = "duplicate_list"


def capture_method_label(method: str | None) -> str:
    """Map a collector's raw ``method`` string to a capture-method label.

    * ``direct``  - a direct request to the engine's public HTML pages.
    * ``serpapi`` - collected through the SerpApi service.
    * ``browser`` - rendered in a (headless) browser.
    * ``api``     - an engine's official search API (e.g. Brave Search API).
    """
    m = (method or "").strip().lower()
    if not m:
        return "unknown"
    if m.startswith("serpapi"):
        return "serpapi"
    if "headless" in m or "browser" in m or "chrome" in m or "playwright" in m:
        return "browser"
    if m in ("html", "direct", "http"):
        return "direct"
    if m.endswith("_api") or m.startswith("api") or "_api_" in m:
        return "api"
    return m


def collected_status(capture: dict) -> str:
    """Status as collected, ignoring any degraded mark applied by an earlier analysis."""
    st = capture.get("status")
    if st == DEGRADED_STATUS:
        return capture.get("collected_status", "ok")
    return st


def _clear_previous_marks(run: dict) -> None:
    for q in run.get("queries", []):
        for c in (q.get("captures") or {}).values():
            if c.get("status") == DEGRADED_STATUS:
                c["status"] = c.pop("collected_status", "ok")
            c.pop("collected_status", None)
            c.pop("degraded_reasons", None)


def list_similarity(a: set[str], b: set[str]) -> float:
    """Share of URLs in common: |A n B| / max(|A|, |B|).  1.0 for identical sets."""
    if not a or not b:
        return 0.0
    return len(a & b) / max(len(a), len(b))


def _same_query(a: str, b: str) -> bool:
    return " ".join((a or "").lower().split()) == " ".join((b or "").lower().split())


def label_capture_methods(run: dict) -> None:
    """Ensure every capture records ``capture_method`` (direct / serpapi / browser / api)."""
    for q in run.get("queries", []):
        for c in (q.get("captures") or {}).values():
            c["capture_method"] = capture_method_label(c.get("method"))


def detect_degraded(run: dict, n: int = 10,
                    match_threshold: float = DEFAULT_DEGRADED_MATCH_THRESHOLD,
                    duplicate_similarity: float = DUPLICATE_LIST_SIMILARITY) -> list[dict]:
    """Mark degraded captures in ``run`` in place and return the list of degraded captures.

    Raw results are never removed.  A marked capture keeps its collected status in
    ``collected_status`` and gets ``status = "degraded"`` plus ``degraded_reasons``.
    Marks from an earlier analysis are cleared first, so re-running with a different
    threshold is safe.
    """
    _clear_previous_marks(run)
    engines = run["engines"]
    marks: dict[tuple[int, str], dict] = {}

    def mark(qi: int, e: str, rule: str, reason: str, **extra) -> None:
        m = marks.setdefault((qi, e), {"rules": [], "reasons": [], "details": {}})
        if rule not in m["rules"]:
            m["rules"].append(rule)
        m["reasons"].append(reason)
        m["details"].update(extra)

    for e in engines:
        usable = []  # (query index, query text, url set, query-term match)
        for qi, q in enumerate(run["queries"]):
            c = (q.get("captures") or {}).get(e)
            if not c or collected_status(c) != "ok" or not c.get("results"):
                continue
            v = query_term_match(q["query"], c["results"], n)
            usable.append((qi, q["query"], url_set(c["results"], n), v))
            if v is not None and v < match_threshold:
                mark(qi, e, RULE_LOW_MATCH,
                     f"low query-term match ({v:.3f} < {match_threshold:g})",
                     query_term_match=v)

        dup_partners: dict[int, list[tuple[int, float]]] = {}
        for a, b in combinations(usable, 2):
            if _same_query(a[1], b[1]):
                continue
            sim = list_similarity(a[2], b[2])
            if sim < duplicate_similarity:
                continue
            if len(_tokens(a[1]) & _tokens(b[1])) > MAX_SHARED_QUERY_TERMS:
                continue
            dup_partners.setdefault(a[0], []).append((b[0], sim))
            dup_partners.setdefault(b[0], []).append((a[0], sim))
        for qi, partners in dup_partners.items():
            ids = [run["queries"][p]["id"] for p, _ in partners]
            best = max(s for _, s in partners)
            kind = "identical" if best >= 0.999 else "near-identical"
            mark(qi, e, RULE_DUPLICATE,
                 f"{kind} result list ({best:.0%} of URLs in common) also returned for "
                 f"{len(ids)} other quer{'y' if len(ids) == 1 else 'ies'} sharing at most one query term: "
                 + ", ".join(ids),
                 duplicate_of=ids, duplicate_similarity=round(best, 3))

    out = []
    for (qi, e), m in sorted(marks.items(), key=lambda kv: (kv[0][0], engines.index(kv[0][1]))):
        q = run["queries"][qi]
        c = q["captures"][e]
        c["collected_status"] = c.get("status", "ok")
        c["status"] = DEGRADED_STATUS
        c["degraded_reasons"] = m["reasons"]
        rs = top_n(c.get("results") or [], n)
        out.append({
            "id": q["id"],
            "query": q["query"],
            "engine": e,
            "method": c.get("method", ""),
            "capture_method": capture_method_label(c.get("method")),
            "rules": m["rules"],
            "reasons": m["reasons"],
            "query_term_match": query_term_match(q["query"], c.get("results") or [], n),
            "top_titles": [r.get("title", "") for r in rs[:3]],
            **{k: v for k, v in m["details"].items() if k != "query_term_match"},
        })
    return out
