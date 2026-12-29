"""Command-line interface for Toto (cross-engine search audit tool)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .collectors import RateLimiter, get_collector, utc_now
from .report import write_report


def load_queries(path: str) -> tuple[str, list[dict]]:
    p = Path(path)
    if p.suffix.lower() == ".json":
        data = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return data.get("name", p.stem), list(data["queries"])
        return p.stem, list(data)
    # plain text: one query per line
    qs = [{"id": f"q{i}", "category": "", "query": line.strip()}
          for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1) if line.strip()]
    return p.stem, qs


def cmd_run(args) -> int:
    name, queries = load_queries(args.queries)
    if args.ids:
        wanted = [s.strip() for s in args.ids.split(",") if s.strip()]
        by_id = {q["id"]: q for q in queries}
        missing = [w for w in wanted if w not in by_id]
        if missing:
            print(f"unknown query ids: {', '.join(missing)}", file=sys.stderr)
            return 2
        queries = [by_id[w] for w in wanted]
    if args.offset:
        queries = queries[args.offset:]
    if args.limit:
        queries = queries[: args.limit]
    engines = [e.strip().lower() for e in args.engines.split(",") if e.strip()]
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    cache_dir = None if args.no_cache else Path(args.cache_dir or (out.parent / ".serpapi_cache"))
    raw_dir = out / "raw"
    raw_collectors = [get_collector(e, headless=not args.no_headless, cache_dir=cache_dir, raw_dir=raw_dir) for e in engines]
    collectors = {c.name: c for c in raw_collectors}
    engines = list(collectors.keys())
    limiter = RateLimiter(args.delay)
    run = {
        "tool": "search-audit", "tool_version": __version__, "started_at": utc_now(),
        "query_set": name, "engines": engines, "max_results": args.max_results,
        "top_n": args.top_n, "delay_seconds": args.delay, "queries": [],
    }
    for i, q in enumerate(queries, 1):
        entry = {"id": q.get("id", f"q{i}"), "category": q.get("category", ""), "query": q["query"], "captures": {}}
        for e, col in collectors.items():
            limiter.wait(e)
            cap = col.collect(q["query"], max_results=args.max_results, query_id=entry["id"])
            entry["captures"][e] = cap.to_dict()
            print(f"[{i}/{len(queries)}] {entry['id']:<24} {e:<7} {cap.status:<13} "
                  f"{len(cap.results):>2} results via {cap.method}" + (f"  ({cap.note})" if cap.note else ""),
                  flush=True)
        run["queries"].append(entry)
        # checkpoint after every query so partial runs are not lost
        (out / "results.json").write_text(json.dumps(run, indent=2, ensure_ascii=False), encoding="utf-8")
    run["finished_at"] = utc_now()
    (out / "results.json").write_text(json.dumps(run, indent=2, ensure_ascii=False), encoding="utf-8")
    analysis = write_report(out, args.top_n, args.degraded_match_threshold)
    print(f"\nWrote {out / 'results.json'}, {out / 'summary.csv'}, {out / 'report.md'}")
    for e, c in analysis["coverage"].items():
        print(f"  {e:<7} ok {c['ok']}/{c['attempted']}  degraded {c.get('degraded', 0)}  "
              f"blocked {c['blocked_or_captcha_or_rate_limited']}  "
              f"needs_api_key {c['needs_api_key']}  error {c['error']}")
    return 0


def cmd_report(args) -> int:
    d = Path(args.run_dir)
    if not d.is_dir():
        d = d.parent
    analysis = write_report(d, args.top_n, args.degraded_match_threshold)
    print(f"Wrote {d / 'summary.csv'} and {d / 'report.md'}")
    c = analysis["convergence"]
    print(f"  queries: {analysis['queries']}; mean convergence score: {c['mean_convergence_score']}; "
          f"mean pairwise Jaccard: {c['mean_pairwise_jaccard']}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="search-audit",
                                description="Toto: cross-engine search audit tool. Measures where search engines "
                                "agree, differ, and which sources dominate.")
    p.add_argument("--version", action="version", version=f"Toto (search-audit) {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    r = sub.add_parser("run", help="collect results from engines and write a report")
    r.add_argument("--queries", required=True, help="JSON query set (e.g. queries/benchmark_68.json) or text file")
    r.add_argument("--engines", default="ddg,bing,brave,google", help="comma list: google,bing,ddg,yahoo,brave")
    r.add_argument("--limit", type=int, default=0, help="only run the first N queries")
    r.add_argument("--offset", type=int, default=0, help="skip the first N queries")
    r.add_argument("--ids", default="", help="comma list of query ids to run (in the given order)")
    r.add_argument("--max-results", type=int, default=10, help="organic results to keep per engine (default 10)")
    r.add_argument("--top-n", type=int, default=10, help="depth used for overlap metrics (default 10)")
    r.add_argument("--delay", type=float, default=3.0, help="polite delay in seconds between requests to the same engine")
    r.add_argument("--no-headless", action="store_true", help="disable the headless Chrome fallback for Google")
    r.add_argument("--cache-dir", default="", help="directory to cache raw SerpApi JSON (default: <out>/../.serpapi_cache)")
    r.add_argument("--no-cache", action="store_true", help="disable disk caching of raw SerpApi JSON")
    r.add_argument("--degraded-match-threshold", type=float, default=0.25,
                   help="mark ok captures whose query-term match is below this as degraded (default 0.25)")
    r.add_argument("--out", default="./run", help="output directory")
    r.set_defaults(func=cmd_run)

    rp = sub.add_parser("report", help="(re)generate summary.csv and report.md from a run directory")
    rp.add_argument("run_dir", help="directory containing results.json")
    rp.add_argument("--top-n", type=int, default=None, help="override comparison depth")
    rp.add_argument("--degraded-match-threshold", type=float, default=0.25,
                    help="mark ok captures whose query-term match is below this as degraded (default 0.25)")
    rp.set_defaults(func=cmd_report)
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
