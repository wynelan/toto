"""Export results.json, summary.csv and a readable report.md for a run."""
from __future__ import annotations

import csv
import json
from pathlib import Path

from . import __version__
from .degraded import capture_method_label
from .metrics import analyze_run


def _fmt(v, pct: bool = False) -> str:
    if v is None:
        return "n/a"
    if isinstance(v, float):
        return f"{v:.1f}%" if pct else f"{v:.3f}"
    return f"{v}%" if pct else str(v)


def _md_escape(s: str) -> str:
    return (s or "").replace("|", "\\|").replace("\n", " ")


def load_run(path: str | Path) -> dict:
    p = Path(path)
    if p.is_dir():
        p = p / "results.json"
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def write_summary_csv(run: dict, analysis: dict, path: Path) -> None:
    engines = run["engines"]
    cols = ["query_id", "category", "query"]
    for e in engines:
        cols += [
            f"{e}_status", f"{e}_method", f"{e}_degraded_reason", f"{e}_results", f"{e}_unique_domains",
            f"{e}_wikipedia_pct", f"{e}_mainstream_pct", f"{e}_primary_source_any_pct",
            f"{e}_mainstream_wikipedia_pct", f"{e}_institutional_primary_pct", f"{e}_independent_other_pct",
        ]
    for e in engines:
        cols.append(f"{e}_query_term_match")
    cols += ["engines_compared", "convergence_score", "mean_pairwise_jaccard", "shared_by_all_domains"]
    for p in analysis["pairwise"]:
        cols += [f"jaccard_domain_{p['engine_a']}_{p['engine_b']}"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for q in analysis["per_query"]:
            row = {"query_id": q["id"], "category": q["category"], "query": q["query"]}
            for e in engines:
                st = q["engine_status"].get(e, {})
                d = q["diversity"].get(e, {})
                sm = (q.get("source_mix") or {}).get(e, {})
                row[f"{e}_status"] = st.get("status", "not_run")
                row[f"{e}_method"] = capture_method_label(st.get("method")) if st.get("method") else ""
                row[f"{e}_degraded_reason"] = "; ".join(st.get("degraded_reasons") or [])
                row[f"{e}_results"] = st.get("results", 0)
                row[f"{e}_unique_domains"] = d.get("unique_domains", "")
                row[f"{e}_wikipedia_pct"] = d.get("wikipedia_pct", "")
                row[f"{e}_mainstream_pct"] = d.get("mainstream_pct", "")
                row[f"{e}_primary_source_any_pct"] = d.get("primary_source_any_pct", "")
                row[f"{e}_mainstream_wikipedia_pct"] = sm.get("mainstream_wikipedia_pct", "")
                row[f"{e}_institutional_primary_pct"] = sm.get("institutional_primary_pct", "")
                row[f"{e}_independent_other_pct"] = sm.get("independent_other_pct", "")
            for e in engines:
                v = q.get("query_term_match", {}).get(e)
                row[f"{e}_query_term_match"] = "" if v is None else v
            conv = q["convergence"]
            row["engines_compared"] = "+".join(conv["engines_compared"])
            row["convergence_score"] = "" if conv["convergence_score"] is None else conv["convergence_score"]
            row["mean_pairwise_jaccard"] = "" if conv["mean_pairwise_jaccard"] is None else conv["mean_pairwise_jaccard"]
            row["shared_by_all_domains"] = ";".join(conv["shared_by_all"])
            for p in q["pairwise"]:
                row[f"jaccard_domain_{p['engine_a']}_{p['engine_b']}"] = p["domain_jaccard"]
            w.writerow(row)


def render_markdown(run: dict, analysis: dict) -> str:
    engines = run["engines"]
    n = analysis["top_n"]
    L = []
    L.append("# Toto — Cross-Engine Search Audit Report")
    L.append("")
    L.append(f"- Tool: Toto (`search-audit`) v{run.get('tool_version', __version__)}")
    L.append(f"- Run started: {run.get('started_at', 'n/a')} (UTC)")
    L.append(f"- Query set: `{run.get('query_set', 'n/a')}` ({analysis['queries']} queries)")
    L.append(f"- Engines requested: {', '.join(engines)}")
    L.append(f"- Comparison depth: top {n} organic results")
    L.append(f"- Total organic results captured: {analysis['total_results_captured']}")
    L.append("")

    L.append("## 1. Engine coverage and block rate")
    L.append("")
    L.append("| Engine | Capture method(s) | Attempted | OK | Degraded | Blocked / CAPTCHA / rate-limited | Empty | Needs API key | Error | Success rate | Block rate | Degraded rate |")
    L.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for e in engines:
        c = analysis["coverage"][e]
        methods = sorted({capture_method_label(q["captures"][e].get("method")) for q in run["queries"] if e in q["captures"]})
        L.append(f"| {e} | {', '.join(m for m in methods if m) or 'n/a'} | {c['attempted']} | {c['ok']} | "
                 f"{c.get('degraded', 0)} | {c['blocked_or_captcha_or_rate_limited']} | {c['empty']} | "
                 f"{c['needs_api_key']} | {c['error']} | "
                 f"{_fmt(c['success_rate_pct'], True)} | {_fmt(c['block_rate_pct'], True)} | "
                 f"{_fmt(c.get('degraded_rate_pct'), True)} |")
    L.append("")
    L.append("Capture method: **direct** = direct request to the engine's public pages; **serpapi** = collected through SerpApi; "
             "**browser** = rendered in a browser; **api** = the engine's official search API. "
             "OK counts captures used in the comparison metrics; degraded captures are listed in the next section.")
    L.append("")

    dg = analysis.get("degraded_captures")
    if dg is not None:
        L.append("## 1b. Degraded captures")
        L.append("")
        L.append("Automated requests can receive different, sometimes degraded, results from what a person sees in a browser. "
                 "Toto labels how each result was captured and sets aside captures that look degraded.")
        L.append("")
        L.append(f"A capture is marked **degraded** when its query-term match is below {dg['match_threshold']:g}, or when the same engine "
                 "returned an identical or near-identical result list (at least 80% of URLs in common) for two or more different "
                 "queries in this run whose query terms share at most one word. Degraded captures are excluded from overlap, "
                 "convergence, source mix, exclusive domains, rank shifts and on-topic averages, the same way blocked captures are. "
                 "Their raw results stay in `results.json`. This is a descriptive collection check, not a judgment of any result.")
        L.append("")
        if dg["captures"]:
            L.append("| Engine | Query | Capture method | Reason | Top 3 titles |")
            L.append("|---|---|---|---|---|")
            for d in dg["captures"]:
                titles = "; ".join(_md_escape(t)[:80] for t in d["top_titles"]) or "-"
                L.append(f"| {d['engine']} | {_md_escape(d['query'])} (`{d['id']}`) | {d['capture_method']} | "
                         f"{_md_escape('; '.join(d['reasons']))} | {titles} |")
        else:
            L.append("No degraded captures were detected in this run.")
        L.append("")

    L.append("## 2. Pairwise top-N overlap (mean Jaccard across queries)")
    L.append("")
    L.append("| Engine A | Engine B | Queries compared | Mean domain Jaccard | Mean exact-URL Jaccard |")
    L.append("|---|---|---:|---:|---:|")
    for p in analysis["pairwise"]:
        L.append(f"| {p['engine_a']} | {p['engine_b']} | {p['queries_compared']} | "
                 f"{_fmt(p['mean_domain_jaccard'])} | {_fmt(p['mean_url_jaccard'])} |")
    L.append("")

    loo = analysis.get("leave_one_out")
    if loo and len(engines) >= 3:
        L.append("## 2b. Leave-one-out overlap breakdown")
        L.append("")
        L.append("Compares mean pairwise domain Jaccard among the *other* engines against the focal engine's mean overlap with them. "
                 "A positive gap means the other engines agree with each other more than they agree with the focal engine.")
        L.append("")
        L.append("| Focal engine | Queries compared | Others vs. others | Focal vs. others | Gap |")
        L.append("|---|---:|---:|---:|---:|")
        for e in engines:
            row = loo.get(e) or {}
            gap = row.get("gap")
            gap_str = "n/a" if gap is None else (f"+{gap:.3f}" if gap > 0 else f"{gap:.3f}")
            L.append(f"| {e} | {row.get('queries_compared', 0)} | {_fmt(row.get('others_vs_others'))} | "
                     f"{_fmt(row.get('focal_vs_others'))} | {gap_str} |")
        L.append("")

    conv = analysis["convergence"]
    L.append("## 3. Cross-engine convergence")
    L.append("")
    L.append(f"- Queries with at least 2 engines returning results: {conv['queries_with_2plus_engines']}")
    L.append(f"- Mean convergence score (domains in **all** compared engines / union of domains): "
             f"{_fmt(conv['mean_convergence_score'])}")
    L.append(f"- Mean pairwise domain Jaccard: {_fmt(conv['mean_pairwise_jaccard'])}")
    if conv["domains_shared_by_all_engines_most_often"]:
        shared = ", ".join(f"{d} ({c})" for d, c in conv["domains_shared_by_all_engines_most_often"])
        L.append(f"- Domains returned by all compared engines, by number of queries: {shared}")
    L.append("")

    L.append("## 4. Source diversity and concentration (mean per query)")
    L.append("")
    L.append("| Engine | Queries | Unique domains | Unique ratio | Top-domain share | Wikipedia | Mainstream list | .gov/.mil | .edu | Court | Archive | Any primary source |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for e in engines:
        d = analysis["diversity"].get(e)
        if not d:
            L.append(f"| {e} | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |")
            continue
        L.append(f"| {e} | {d['queries']} | {_fmt(d['unique_domains'])} | {_fmt(d['unique_domain_ratio'])} | "
                 f"{_fmt(d['top_domain_share_pct'], True)} | {_fmt(d['wikipedia_pct'], True)} | "
                 f"{_fmt(d['mainstream_pct'], True)} | {_fmt(d['primary_gov_pct'], True)} | {_fmt(d['edu_pct'], True)} | "
                 f"{_fmt(d['court_pct'], True)} | {_fmt(d['archive_pct'], True)} | {_fmt(d['primary_source_any_pct'], True)} |")
    L.append("")

    sm = analysis.get("source_mix")
    if sm:
        L.append("## 4a. Mutually exclusive 3-bucket source mix (sums to 100%)")
        L.append("")
        L.append("Every organic result is assigned to exactly one descriptive bucket: "
                 "**Institutional / Primary** (.gov/.mil, .edu, courts, archives), "
                 "**Mainstream & Wikipedia**, or **Independent & other**.")
        L.append("")
        L.append("| Engine | Results | Mainstream & Wikipedia | Institutional / Primary | Independent & other |")
        L.append("|---|---:|---:|---:|---:|")
        for e in engines:
            row = sm.get(e) or {}
            if not row.get("results"):
                L.append(f"| {e} | 0 | n/a | n/a | n/a |")
                continue
            L.append(
                f"| {e} | {row['results']} | "
                f"{_fmt(row['mainstream_wikipedia_pct'], True)} ({row['mainstream_wikipedia_count']}) | "
                f"{_fmt(row['institutional_primary_pct'], True)} ({row['institutional_primary_count']}) | "
                f"{_fmt(row['independent_other_pct'], True)} ({row['independent_other_count']}) |"
            )
        L.append("")

    qm = analysis.get("query_term_match")
    if qm:
        L.append("## 4b. Collection sanity check: on-topic % (query-term match)")
        L.append("")
        L.append("Share of each query's terms (excluding common stopwords) that appear in at least one of the engine's top-N results (title, snippet or URL). "
                 "A low value (< 0.50) can mean the engine served automated traffic results that ignore part of the query; "
                 "inspect those captures before drawing conclusions. It is not a relevance or accuracy judgment.")
        L.append("")
        L.append("| Engine | Mean query-term match | On-topic % | Low-match captures (< 0.50) |")
        L.append("|---|---:|---:|---:|")
        for e in engines:
            mean_v = (qm.get("mean_by_engine") or {}).get(e)
            pct_v = (qm.get("mean_pct_by_engine") or {}).get(e)
            low_c = (qm.get("low_match_count_by_engine") or {}).get(e, 0)
            L.append(f"| {e} | {_fmt(mean_v)} | {_fmt(pct_v, True)} | {low_c} |")
        L.append("")
        if qm["low_match_captures"]:
            L.append(f"Captures below {qm['threshold']}:")
            L.append("")
            for x in qm["low_match_captures"]:
                L.append(f"- {x['engine']} / `{x['id']}` ({_md_escape(x['query'])}): {_fmt(x['query_term_match'])}")
            L.append("")

    L.append("## 5. Most frequent top-N domains per engine (queries in which the domain appeared)")
    L.append("")
    L.append("| " + " | ".join(engines) + " |")
    L.append("|" + "---|" * len(engines))
    cols = [analysis["top_domains_per_engine"].get(e, []) for e in engines]
    rows = max((len(c) for c in cols), default=0)
    for i in range(rows):
        L.append("| " + " | ".join((f"{c[i][0]} ({c[i][1]})" if i < len(c) else "") for c in cols) + " |")
    L.append("")

    excl = analysis.get("exclusive_domains")
    if excl:
        L.append("## 5b. Exclusive domains surfaced by one engine and omitted by others")
        L.append("")
        L.append("| Engine | Total exclusive instances | Mean exclusive domains / query | Top exclusive domains |")
        L.append("|---|---:|---:|---|")
        for e in engines:
            ex = excl.get(e) or {}
            top = ", ".join(f"{d} ({c})" for d, c in (ex.get("top_exclusive_domains") or [])[:6]) or "-"
            L.append(f"| {e} | {ex.get('total_exclusive_instances', 0)} | {_fmt(ex.get('mean_exclusive_per_query'))} | {top} |")
        L.append("")

    rs = analysis.get("rank_shifts")
    if rs and rs.get("shared_url_instances"):
        L.append("## 5c. Rank differences for shared URLs (rank shifts)")
        L.append("")
        L.append(f"- Shared URL instances across 2+ engines: {rs['shared_url_instances']}")
        L.append(f"- Mean rank spread (max rank - min rank): {_fmt(rs['mean_rank_spread'])}")
        L.append(f"- Max rank spread: {rs['max_rank_spread']}")
        L.append(f"- Shared URLs shifted by 3+ positions: {rs['shifted_by_3plus']} ({_fmt(rs['shifted_by_3plus_pct'], True)})")
        L.append("")
        L.append("| Query | Domain | Ranks | Spread |")
        L.append("|---|---|---|---:|")
        for item in (rs.get("notable_shifts") or [])[:10]:
            rk = ", ".join(f"{e}=#{r}" for e, r in sorted(item["ranks"].items()))
            L.append(f"| {_md_escape(item['query'])} | {item['domain']} | {rk} | {item['rank_spread']} |")
        L.append("")

    L.append("## 6. Per-query summary")
    L.append("")
    L.append("| # | Category | Query | " + " | ".join(f"{e} results" for e in engines) +
             " | Engines compared | Convergence | Mean pairwise Jaccard | Domains shared by all |")
    L.append("|---:|---|---|" + "---:|" * len(engines) + "---|---:|---:|---|")
    for i, q in enumerate(analysis["per_query"], 1):
        cells = []
        for e in engines:
            st = q["engine_status"].get(e, {"status": "not_run", "results": 0})
            cells.append(str(st["results"]) if st["status"] == "ok" else f"{st['status']}")
        c = q["convergence"]
        L.append(f"| {i} | {_md_escape(q['category'])} | {_md_escape(q['query'])} | " + " | ".join(cells) +
                 f" | {'+'.join(c['engines_compared']) or 'n/a'} | {_fmt(c['convergence_score'])} | " +
                 f"{_fmt(c['mean_pairwise_jaccard'])} | {', '.join(c['shared_by_all']) or '-'} |")
    L.append("")

    L.append("## 7. Side-by-side top results per query")
    for q in run["queries"]:
        L.append("")
        L.append(f"### {_md_escape(q['query'])}  ({q['id']}, {q.get('category', '')})")
        L.append("")
        L.append("| Rank | " + " | ".join(engines) + " |")
        L.append("|---:|" + "---|" * len(engines))
        for rank in range(1, n + 1):
            row = []
            any_cell = False
            for e in engines:
                c = q["captures"].get(e)
                cell = ""
                if c and c.get("status") in ("ok", "degraded"):
                    rs = sorted(c["results"], key=lambda r: r["rank"])
                    if rank <= len(rs):
                        r = rs[rank - 1]
                        cell = f"{r['domain']}: {_md_escape(r['title'])[:70]}"
                        if c.get("status") == "degraded":
                            cell += " *(degraded)*" if rank == 1 else ""
                        any_cell = True
                elif c and rank == 1:
                    cell = f"_{c.get('status')}_"
                    any_cell = True
                row.append(cell)
            if not any_cell and rank > 1:
                break
            L.append(f"| {rank} | " + " | ".join(row) + " |")
        notes = [f"{e}: {c.get('status')} via {capture_method_label(c.get('method'))}"
                 + (f" ({'; '.join(c.get('degraded_reasons') or [])})" if c.get("status") == "degraded" else "") + (f" ({c.get('note')})" if c.get("note") else "")
                 for e, c in q["captures"].items() if c.get("status") != "ok" or c.get("note")]
        if notes:
            L.append("")
            L.append("Capture notes: " + "; ".join(notes))
    L.append("")
    L.append("---")
    L.append("Metrics describe *where engines agree or differ*; they do not judge whether any result is true or false. "
             "Results vary by time, location, language and personalization settings.")
    L.append("")
    L.append("Automated requests can receive different, sometimes degraded, results from what a person sees in a browser. "
             "Toto labels how each result was captured and sets aside captures that look degraded.")
    L.append("")
    return "\n".join(L)


def write_report(run_dir: str | Path, n: int | None = None,
                 degraded_match_threshold: float | None = None) -> dict:
    """Analyze a run directory and write results.json (with analysis), summary.csv, report.md."""
    run_dir = Path(run_dir)
    run = load_run(run_dir)
    top = n or run.get("top_n", 10)
    analysis = analyze_run(run, top, degraded_match_threshold)
    run["analysis"] = analysis
    with open(run_dir / "results.json", "w", encoding="utf-8") as f:
        json.dump(run, f, indent=2, ensure_ascii=False)
    write_summary_csv(run, analysis, run_dir / "summary.csv")
    (run_dir / "report.md").write_text(render_markdown(run, analysis), encoding="utf-8")
    return analysis
