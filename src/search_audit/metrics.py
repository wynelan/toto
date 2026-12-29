"""Reproducible cross-engine comparison metrics.

All metrics are computed on the top-N organic results of each engine for a
query.  Only captures with status ``ok`` (at least one organic result) are
compared; blocked, rate-limited, empty or failed captures are excluded from
overlap math and counted in the coverage / block-rate table instead.  Captures
marked ``degraded`` by the degraded-capture check (see ``degraded.py``) are
excluded the same way and counted in their own coverage column.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations

from .normalize import hostname, normalize_url, registrable_domain, tld

OK_STATUSES = {"ok"}
LOW_MATCH_THRESHOLD = 0.5

PRIMARY_LABELS = frozenset({"primary_gov", "edu", "court", "archive"})
MAINSTREAM_LABELS = frozenset({"mainstream", "wikipedia"})

# A documented, editable list of widely used mainstream / reference publishers.
# It is a descriptive grouping for concentration statistics, not a quality judgment.
MAINSTREAM_DOMAINS = frozenset(
    {
        "wikipedia.org", "nytimes.com", "washingtonpost.com", "cnn.com", "bbc.com", "bbc.co.uk",
        "reuters.com", "apnews.com", "theguardian.com", "wsj.com", "forbes.com", "bloomberg.com",
        "npr.org", "nbcnews.com", "cbsnews.com", "abcnews.go.com", "foxnews.com", "usatoday.com",
        "britannica.com", "usnews.com", "politico.com", "axios.com", "time.com", "newsweek.com",
        "theatlantic.com", "businessinsider.com", "cnbc.com", "msn.com", "yahoo.com",
    }
)

ARCHIVE_DOMAINS = frozenset(
    {"archive.org", "archive.ph", "archive.is", "webcitation.org", "perma.cc", "loc.gov"}
)

COURT_DOMAINS = frozenset(
    {
        "courtlistener.com", "supremecourt.gov", "uscourts.gov", "justia.com", "casetext.com",
        "oyez.org", "law.cornell.edu", "bailii.org", "canlii.org", "icc-cpi.int", "icj-cij.org",
    }
)

STOPWORDS = frozenset(
    "a an and are as at be by did do does for from how in into is it its of on or that the to was were what "
    "when where which who whom why will with vs versus about after before".split()
)


def _tokens(text: str) -> set[str]:
    import re
    return {t for t in re.findall(r"[a-z0-9]+", (text or "").lower()) if len(t) > 2 and t not in STOPWORDS}


def _matches(term: str, tokens: set[str]) -> bool:
    # prefix match so "stream" matches "streams" etc.
    return any(term == b or (len(term) > 3 and (b.startswith(term) or term.startswith(b))) for b in tokens)


def query_term_match(query: str, results: list[dict], n: int) -> float | None:
    """Share (0..1) of the query's non-stopword terms that appear in at least one of the
    top-N results (title, snippet or URL).

    This is a *sanity check on collection*, not a relevance judgment: some engines
    serve automated clients a normal-looking page whose results ignore part of the
    query (for example results about "NordVPN" / "Nordstrom" for "Nord Stream pipeline
    sabotage").  A low value flags captures that should be inspected before being
    compared.
    """
    qt = _tokens(query)
    rs = top_n(results, n)
    if not qt or not rs:
        return None
    allt: set[str] = set()
    for r in rs:
        allt |= _tokens(f"{r.get('title', '')} {r.get('snippet', '')} {r.get('url', '')}")
    return round(sum(1 for t in qt if _matches(t, allt)) / len(qt), 3)


def jaccard(a: set, b: set) -> float | None:
    """Jaccard similarity |A n B| / |A u B|.  None if both sets are empty."""
    if not a and not b:
        return None
    return len(a & b) / len(a | b)


def top_n(results: list[dict], n: int) -> list[dict]:
    return sorted(results, key=lambda r: r["rank"])[:n]


def domain_set(results: list[dict], n: int) -> set[str]:
    return {registrable_domain(r["url"]) for r in top_n(results, n) if r.get("url")} - {""}


def url_set(results: list[dict], n: int) -> set[str]:
    return {normalize_url(r["url"]) for r in top_n(results, n) if r.get("url")} - {""}


def classify_domain(url_or_domain: str) -> set[str]:
    """Return source-type labels for a domain: primary_gov, edu, court, archive, wikipedia, mainstream."""
    host = hostname(url_or_domain)
    dom = registrable_domain(url_or_domain)
    labels: set[str] = set()
    t = tld(host)
    if t == "gov" or host.endswith(".gov.uk") or ".gov." in host or host.endswith(".mil"):
        labels.add("primary_gov")
    if t == "edu" or host.endswith(".ac.uk") or ".edu." in host:
        labels.add("edu")
    if dom in COURT_DOMAINS or "court" in host:
        labels.add("court")
    if dom in ARCHIVE_DOMAINS:
        labels.add("archive")
    if dom == "wikipedia.org":
        labels.add("wikipedia")
    if dom in MAINSTREAM_DOMAINS:
        labels.add("mainstream")
    return labels


def source_bucket(url_or_domain: str) -> str:
    """Assign a URL or domain to one mutually exclusive descriptive source bucket.

    Precedence:
      1. ``institutional_primary`` (.gov/.mil, .edu/.ac.uk, courts, archives)
      2. ``mainstream_wikipedia`` (major mainstream publishers & Wikipedia)
      3. ``independent_other`` (all remaining domains)
    """
    labs = classify_domain(url_or_domain)
    if labs & PRIMARY_LABELS:
        return "institutional_primary"
    if labs & MAINSTREAM_LABELS:
        return "mainstream_wikipedia"
    return "independent_other"


def _bucket_pcts(main: int, inst: int, other: int) -> tuple[float, float, float]:
    total = main + inst + other
    if total == 0:
        return (0.0, 0.0, 0.0)
    main_pct = round(100.0 * main / total, 1)
    inst_pct = round(100.0 * inst / total, 1)
    other_pct = round(100.0 - main_pct - inst_pct, 1)
    return (main_pct, inst_pct, other_pct)


def source_mix(results: list[dict], n: int) -> dict:
    """Mutually exclusive 3-bucket source composition for one engine's top-N results.

    Every organic result with a URL falls into exactly one bucket so the three
    percentage shares sum to 100.0%.
    """
    rs = [r for r in top_n(results, n) if r.get("url")]
    total = len(rs)
    if not total:
        return {"results": 0}
    counts = Counter(source_bucket(r["url"]) for r in rs)
    main = counts["mainstream_wikipedia"]
    inst = counts["institutional_primary"]
    other = counts["independent_other"]
    main_pct, inst_pct, other_pct = _bucket_pcts(main, inst, other)
    return {
        "results": total,
        "mainstream_wikipedia_count": main,
        "institutional_primary_count": inst,
        "independent_other_count": other,
        "mainstream_wikipedia_pct": main_pct,
        "institutional_primary_pct": inst_pct,
        "independent_other_pct": other_pct,
    }


def diversity(results: list[dict], n: int) -> dict:
    """Unique-domain diversity and concentration for one engine's top-N results."""
    rs = top_n(results, n)
    doms = [registrable_domain(r["url"]) for r in rs if r.get("url")]
    total = len(doms)
    if not total:
        return {"results": 0}
    counts = Counter(doms)
    top_dom, top_count = counts.most_common(1)[0]
    label_counts = Counter()
    primary_any = 0
    for d, r in zip(doms, rs):
        labs = classify_domain(r["url"])
        for lab in labs:
            label_counts[lab] += 1
        if labs & PRIMARY_LABELS:
            primary_any += 1
    pct = lambda c: round(100.0 * c / total, 1)
    return {
        "results": total,
        "unique_domains": len(counts),
        "unique_domain_ratio": round(len(counts) / total, 3),
        "top_domain": top_dom,
        "top_domain_share_pct": pct(top_count),
        "wikipedia_pct": pct(label_counts["wikipedia"]),
        "mainstream_pct": pct(label_counts["mainstream"]),
        "primary_gov_pct": pct(label_counts["primary_gov"]),
        "edu_pct": pct(label_counts["edu"]),
        "court_pct": pct(label_counts["court"]),
        "archive_pct": pct(label_counts["archive"]),
        "primary_source_any_pct": pct(primary_any),
    }


def convergence(engine_domains: dict[str, set[str]]) -> dict:
    """Cross-engine convergence over the engines that returned results.

    * ``shared_by_all`` - domains present in every compared engine's top-N.
    * ``convergence_score`` - |intersection of all| / |union of all| (0..1).
    * ``mean_pairwise_jaccard`` - average Jaccard over all engine pairs.
    Requires at least two engines.
    """
    engines = sorted(e for e, s in engine_domains.items() if s)
    if len(engines) < 2:
        return {"engines_compared": engines, "shared_by_all": [], "convergence_score": None,
                "mean_pairwise_jaccard": None}
    sets = [engine_domains[e] for e in engines]
    inter = set.intersection(*sets)
    union = set.union(*sets)
    pair = [jaccard(engine_domains[a], engine_domains[b]) for a, b in combinations(engines, 2)]
    pair = [p for p in pair if p is not None]
    # how many domains are shared by at least 2 engines
    freq = Counter(d for s in sets for d in s)
    shared_any_pair = sum(1 for c in freq.values() if c >= 2)
    return {
        "engines_compared": engines,
        "shared_by_all": sorted(inter),
        "union_domains": len(union),
        "domains_shared_by_2plus": shared_any_pair,
        "convergence_score": round(len(inter) / len(union), 3) if union else None,
        "mean_pairwise_jaccard": round(sum(pair) / len(pair), 3) if pair else None,
    }


def exclusive_domains(engine_domains: dict[str, set[str]]) -> dict[str, list[str]]:
    """For each engine, return domains it surfaced that no other compared engine returned."""
    engines = sorted(engine_domains)
    if len(engines) < 2:
        return {e: [] for e in engines}
    out = {}
    for e in engines:
        others = set().union(*(engine_domains[o] for o in engines if o != e))
        out[e] = sorted(engine_domains[e] - others)
    return out


def shared_url_ranks(ok_captures: dict[str, dict], n: int = 10) -> list[dict]:
    """For normalized URLs returned by 2+ engines in top-N, compute per-engine ranks and spread."""
    url_ranks: dict[str, dict[str, int]] = defaultdict(dict)
    url_domain: dict[str, str] = {}
    url_title: dict[str, str] = {}
    for e, c in sorted(ok_captures.items()):
        for r in (c.get("results") or [])[:n]:
            u = normalize_url(r.get("url", ""))
            if not u:
                continue
            rank = int(r.get("rank") or 0)
            if e not in url_ranks[u]:
                url_ranks[u][e] = rank
            if u not in url_domain:
                url_domain[u] = r.get("domain") or registrable_domain(u)
            if u not in url_title and r.get("title"):
                url_title[u] = r["title"]
    out = []
    for u, ranks in url_ranks.items():
        if len(ranks) < 2:
            continue
        vals = list(ranks.values())
        spread = max(vals) - min(vals)
        out.append({
            "url": u,
            "domain": url_domain.get(u, ""),
            "title": url_title.get(u, ""),
            "ranks": ranks,
            "min_rank": min(vals),
            "max_rank": max(vals),
            "rank_spread": spread,
        })
    out.sort(key=lambda x: (-x["rank_spread"], x["min_rank"], x["url"]))
    return out


def leave_one_out_overlap(per_query: list[dict], engines: list[str]) -> dict[str, dict]:
    """Leave-one-out overlap breakdown per focal engine.

    For each focal engine ``f``:
      * ``others_vs_others`` - mean pairwise domain Jaccard among the other engines.
      * ``focal_vs_others`` - mean pairwise domain Jaccard between ``f`` and the others.
      * ``gap`` - ``others_vs_others - focal_vs_others`` (positive means the other engines
        agree with each other more than they agree with ``f``).
    """
    out: dict[str, dict] = {}
    for focal in engines:
        others_vals: list[float] = []
        focal_vals: list[float] = []
        q_compared = 0
        for q in per_query:
            q_others: list[float] = []
            q_focal: list[float] = []
            for p in q.get("pairwise") or []:
                jd = p.get("domain_jaccard")
                if jd is None:
                    continue
                a, b = p["engine_a"], p["engine_b"]
                if a == focal or b == focal:
                    q_focal.append(jd)
                else:
                    q_others.append(jd)
            others_vals.extend(q_others)
            focal_vals.extend(q_focal)
            if q_others and q_focal:
                q_compared += 1
        ov = _mean(others_vals)
        fv = _mean(focal_vals)
        gap = round(ov - fv, 3) if (ov is not None and fv is not None) else None
        out[focal] = {
            "queries_compared": q_compared,
            "others_vs_others": ov,
            "focal_vs_others": fv,
            "gap": gap,
        }
    return out


def analyze_query(captures: dict[str, dict], n: int = 10, query: str = "") -> dict:
    """Compute per-query metrics.  ``captures`` maps engine -> capture dict."""
    ok = {e: c for e, c in captures.items() if c.get("status") in OK_STATUSES and c.get("results")}
    doms = {e: domain_set(c["results"], n) for e, c in ok.items()}
    urls = {e: url_set(c["results"], n) for e, c in ok.items()}
    pairwise = []
    for a, b in combinations(sorted(ok), 2):
        jd = jaccard(doms[a], doms[b])
        ju = jaccard(urls[a], urls[b])
        pairwise.append({
            "engine_a": a, "engine_b": b,
            "domain_jaccard": None if jd is None else round(jd, 3),
            "url_jaccard": None if ju is None else round(ju, 3),
            "shared_domains": sorted(doms[a] & doms[b]),
            "shared_urls": len(urls[a] & urls[b]),
        })
    return {
        "top_n": n,
        "engine_status": {e: {"status": c.get("status"), "method": c.get("method"),
                              "capture_method": c.get("capture_method"),
                              "results": len(c.get("results") or []), "note": c.get("note", ""),
                              **({"degraded_reasons": c.get("degraded_reasons", [])}
                                 if c.get("status") == "degraded" else {})}
                          for e, c in captures.items()},
        "domains": {e: sorted(s) for e, s in doms.items()},
        "exclusive_domains": exclusive_domains(doms),
        "shared_url_ranks": shared_url_ranks(ok, n),
        "pairwise": pairwise,
        "convergence": convergence(doms),
        "diversity": {e: diversity(c["results"], n) for e, c in ok.items()},
        "source_mix": {e: source_mix(c["results"], n) for e, c in ok.items()},
        "query_term_match": {e: query_term_match(query, c["results"], n) for e, c in ok.items()},
    }


def _mean(vals):
    vals = [v for v in vals if v is not None]
    return round(sum(vals) / len(vals), 3) if vals else None


def analyze_run(run: dict, n: int = 10,
                degraded_match_threshold: float | None = None) -> dict:
    """Compute per-query and aggregate metrics for a whole run dict.

    Runs the degraded-capture check first (marking captures in ``run``) and labels
    every capture with its capture method.  ``degraded_match_threshold`` defaults to
    ``DEFAULT_DEGRADED_MATCH_THRESHOLD`` (0.25).
    """
    from .degraded import (DEFAULT_DEGRADED_MATCH_THRESHOLD, capture_method_label,
                           detect_degraded, label_capture_methods)
    if degraded_match_threshold is None:
        degraded_match_threshold = DEFAULT_DEGRADED_MATCH_THRESHOLD
    label_capture_methods(run)
    degraded = detect_degraded(run, n, degraded_match_threshold)
    engines = run["engines"]
    per_query = []
    coverage = {e: Counter() for e in engines}
    pair_dom: dict[tuple, list] = defaultdict(list)
    pair_url: dict[tuple, list] = defaultdict(list)
    div_acc: dict[str, list] = defaultdict(list)
    mix_counts: dict[str, Counter] = {e: Counter() for e in engines}
    mix_queries: dict[str, int] = {e: 0 for e in engines}
    conv_scores, pair_means = [], []
    all_shared_counter: Counter = Counter()
    domain_freq: dict[str, Counter] = {e: Counter() for e in engines}
    excl_freq: dict[str, Counter] = {e: Counter() for e in engines}
    excl_counts: dict[str, list[int]] = {e: [] for e in engines}
    all_shared_urls: list[dict] = []
    total_results = 0
    qtm: dict[str, list] = defaultdict(list)
    low_match = []

    for q in run["queries"]:
        caps = q["captures"]
        m = analyze_query(caps, n, q["query"])
        for e in engines:
            c = caps.get(e)
            st = c.get("status") if c else "not_run"
            coverage[e][st] += 1
            if c:
                total_results += len(c.get("results") or [])
                if st == "ok":
                    domain_freq[e].update(domain_set(c["results"], n))
        for p in m["pairwise"]:
            key = (p["engine_a"], p["engine_b"])
            pair_dom[key].append(p["domain_jaccard"])
            pair_url[key].append(p["url_jaccard"])
        for e, d in m["diversity"].items():
            if d.get("results"):
                div_acc[e].append(d)
        for e, sm in m["source_mix"].items():
            if sm.get("results"):
                mix_queries[e] += 1
                mix_counts[e]["mainstream_wikipedia"] += sm["mainstream_wikipedia_count"]
                mix_counts[e]["institutional_primary"] += sm["institutional_primary_count"]
                mix_counts[e]["independent_other"] += sm["independent_other_count"]
        for e, v in m["query_term_match"].items():
            if v is not None:
                qtm[e].append(v)
                if v < LOW_MATCH_THRESHOLD:
                    low_match.append({"id": q["id"], "query": q["query"], "engine": e, "query_term_match": v})
        conv = m["convergence"]
        if conv["convergence_score"] is not None:
            conv_scores.append(conv["convergence_score"])
            all_shared_counter.update(conv["shared_by_all"])
        if conv["mean_pairwise_jaccard"] is not None:
            pair_means.append(conv["mean_pairwise_jaccard"])
        for e, ex in m["exclusive_domains"].items():
            if e in excl_freq:
                excl_freq[e].update(ex)
                excl_counts[e].append(len(ex))
        for item in m["shared_url_ranks"]:
            all_shared_urls.append({"id": q["id"], "query": q["query"], **item})
        per_query.append({"id": q["id"], "category": q.get("category", ""), "query": q["query"], **m})

    nq = len(run["queries"])
    cov_rows = {}
    for e in engines:
        c = coverage[e]
        attempted = nq - c.get("not_run", 0)
        ok = c.get("ok", 0)
        blocked = sum(c.get(s, 0) for s in ("blocked", "captcha", "rate_limited"))
        cov_rows[e] = {
            "attempted": attempted,
            "ok": ok,
            "empty": c.get("empty", 0),
            "blocked_or_captcha_or_rate_limited": blocked,
            "needs_api_key": c.get("needs_api_key", 0),
            "error": c.get("error", 0),
            "success_rate_pct": round(100.0 * ok / attempted, 1) if attempted else None,
            "block_rate_pct": round(100.0 * blocked / attempted, 1) if attempted else None,
            "degraded": c.get("degraded", 0),
            "degraded_rate_pct": round(100.0 * c.get("degraded", 0) / attempted, 1) if attempted else None,
            "methods": sorted({capture_method_label(q["captures"][e].get("method"))
                               for q in run["queries"] if e in (q.get("captures") or {})}),
            "status_counts": dict(c),
        }

    pairwise_summary = []
    for a, b in combinations(sorted(engines), 2):
        key = (a, b)
        pairwise_summary.append({
            "engine_a": a, "engine_b": b,
            "queries_compared": len([v for v in pair_dom.get(key, []) if v is not None]),
            "mean_domain_jaccard": _mean(pair_dom.get(key, [])),
            "mean_url_jaccard": _mean(pair_url.get(key, [])),
        })

    div_summary = {}
    for e, lst in div_acc.items():
        keys = ["unique_domains", "unique_domain_ratio", "top_domain_share_pct", "wikipedia_pct",
                "mainstream_pct", "primary_gov_pct", "edu_pct", "court_pct", "archive_pct",
                "primary_source_any_pct"]
        div_summary[e] = {"queries": len(lst), **{k: _mean([d.get(k) for d in lst]) for k in keys}}

    source_mix_summary = {}
    for e in engines:
        main = mix_counts[e]["mainstream_wikipedia"]
        inst = mix_counts[e]["institutional_primary"]
        other = mix_counts[e]["independent_other"]
        tot = main + inst + other
        if not tot:
            source_mix_summary[e] = {"queries": 0, "results": 0}
            continue
        main_pct, inst_pct, other_pct = _bucket_pcts(main, inst, other)
        source_mix_summary[e] = {
            "queries": mix_queries[e],
            "results": tot,
            "mainstream_wikipedia_count": main,
            "institutional_primary_count": inst,
            "independent_other_count": other,
            "mainstream_wikipedia_pct": main_pct,
            "institutional_primary_pct": inst_pct,
            "independent_other_pct": other_pct,
        }

    qtm_mean = {e: _mean(qtm.get(e, [])) for e in engines}
    qtm_mean_pct = {e: (round(100.0 * v, 1) if v is not None else None) for e, v in qtm_mean.items()}
    low_match_counts = {e: sum(1 for x in low_match if x["engine"] == e) for e in engines}

    all_shared_urls.sort(key=lambda x: (-x["rank_spread"], x["min_rank"], x["id"]))
    spreads = [x["rank_spread"] for x in all_shared_urls]
    rank_shifts_summary = {
        "shared_url_instances": len(all_shared_urls),
        "mean_rank_spread": _mean(spreads),
        "max_rank_spread": max(spreads) if spreads else None,
        "shifted_by_3plus": sum(1 for s in spreads if s >= 3),
        "shifted_by_3plus_pct": round(100.0 * sum(1 for s in spreads if s >= 3) / len(spreads), 1) if spreads else None,
        "notable_shifts": all_shared_urls[:15],
    }

    excl_summary = {
        e: {
            "total_exclusive_instances": sum(excl_counts[e]),
            "mean_exclusive_per_query": _mean(excl_counts[e]),
            "top_exclusive_domains": excl_freq[e].most_common(10),
        }
        for e in engines
    }

    degraded_by_rule = {
        e: {
            "low_query_term_match": sum(1 for d in degraded if d["engine"] == e and "low_query_term_match" in d["rules"]),
            "duplicate_list": sum(1 for d in degraded if d["engine"] == e and "duplicate_list" in d["rules"]),
        }
        for e in engines
    }

    return {
        "top_n": n,
        "queries": nq,
        "total_results_captured": total_results,
        "coverage": cov_rows,
        "degraded_captures": {
            "match_threshold": degraded_match_threshold,
            "duplicate_similarity": 0.8,
            "total": len(degraded),
            "count_by_engine": {e: sum(1 for d in degraded if d["engine"] == e) for e in engines},
            "by_rule_by_engine": degraded_by_rule,
            "captures": degraded,
        },
        "pairwise": pairwise_summary,
        "leave_one_out": leave_one_out_overlap(per_query, engines),
        "convergence": {
            "queries_with_2plus_engines": len(conv_scores),
            "mean_convergence_score": _mean(conv_scores),
            "mean_pairwise_jaccard": _mean(pair_means),
            "domains_shared_by_all_engines_most_often": all_shared_counter.most_common(10),
        },
        "diversity": div_summary,
        "source_mix": source_mix_summary,
        "query_term_match": {
            "threshold": LOW_MATCH_THRESHOLD,
            "mean_by_engine": qtm_mean,
            "mean_pct_by_engine": qtm_mean_pct,
            "low_match_count_by_engine": low_match_counts,
            "low_match_captures": low_match,
        },
        "top_domains_per_engine": {e: domain_freq[e].most_common(10) for e in engines},
        "exclusive_domains": excl_summary,
        "rank_shifts": rank_shifts_summary,
        "per_query": per_query,
    }
