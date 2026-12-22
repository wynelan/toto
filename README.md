<p align="center">
  <img src="assets/toto-logo-subtitle.png" alt="Toto — Cross-Engine Search Audit Tool" width="320">
</p>

# Toto — Cross-Engine Search Audit Tool

**Toto** is an open-source command-line tool that collects the top organic results for the same
queries from several search engines (**Google, Bing, DuckDuckGo, Yahoo, Brave**) and measures
**where the engines agree, differ, and which sources dominate**.

It answers descriptive questions such as:

- How much do engines overlap in the domains and URLs they show in the top 10?
- How often do *all* compared engines return the same domains?
- Which domains does one engine surface in its top results that the other engines do not?
- When two or more engines return the same URL, how far apart are its ranks?
- How concentrated are results on a few domains (e.g. Wikipedia, large mainstream publishers)?
- How often do primary-source domains (.gov/.mil, .edu, court and archive sites) appear?
- How often does each engine block, rate-limit or fail automated collection?

The metrics describe agreement and composition. They do **not** judge whether any result
is true, false, biased or censored.

## Status

v0.1 prototype. See [Engine collector requirements and limitations](#engine-collector-requirements-and-limitations)
for what works out of the box today.

## Install

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e .
```

Requires Python 3.10+. Runtime dependencies: `requests`, `beautifulsoup4`.
The optional Google headless-browser fallback needs Google Chrome or Chromium installed.

The command-line entry point is `search-audit` (a `toto` alias is also installed).

## Quickstart

```bash
# Run the first 5 queries of the bundled 68-query benchmark on four engines
search-audit run --queries queries/benchmark_68.json --engines ddg,bing,brave,google --limit 5 --out ./sample-run

# Compare Google, Bing, DuckDuckGo and Yahoo through SerpApi (needs SERPAPI_API_KEY)
export SERPAPI_API_KEY=...   # read from the environment at run time; never stored
search-audit run --queries queries/benchmark_68.json --engines google,bing,ddg,yahoo --out ./runs/four-engine

# Run specific queries by id
search-audit run --queries queries/benchmark_68.json --ids mkultra,banned-books --out ./runs/two

# Re-generate the report from saved results (no new requests)
search-audit report ./sample-run
```

Useful options for `run`:

| Option | Default | Meaning |
|---|---|---|
| `--engines a,b` | `ddg,bing,brave,google` | comma list from `google,bing,ddg,yahoo,brave` (`duckduckgo` is accepted as an alias of `ddg`) |
| `--limit N` | all | only the first N queries |
| `--offset N` | 0 | skip the first N queries |
| `--ids a,b` | – | run specific query ids |
| `--max-results N` | 10 | organic results kept per engine |
| `--top-n N` | 10 | depth used for overlap metrics |
| `--delay S` | 3.0 | polite pause between requests to the same engine |
| `--no-headless` | off | disable the headless Chrome fallback for Google |
| `--cache-dir DIR` | `<out>/../.serpapi_cache` | directory for cached raw SerpApi JSON |
| `--no-cache` | off | disable disk caching of raw SerpApi JSON |
| `--out DIR` | `./run` | output directory |

Each run writes to the output directory:

- `results.json` – every capture (status, method, timestamp, normalized results) plus computed analysis
- `summary.csv` – one row per query with per-engine status and metrics
- `report.md` – readable tables comparing engines side by side
- `raw/<engine>/<query-id>.json` – raw SerpApi responses for that run (only when SerpApi is used)

## Query set

`queries/benchmark_68.json` contains 68 public-interest and contested-topic queries in
17 subject categories (COVID, Vaccines, Politics, History, Israel/Palestine, Geopolitics,
Surveillance, Race, Gender, Climate, Health, Censorship, Deplatformed, Contested science,
Finance, Civil liberties, Illicit-intent probes). You can supply your own JSON file in the
same format (`{"queries": [{"id", "category", "query"}, ...]}`) or a plain text file with one
query per line.

## Methodology

**Normalized result schema.** Every result is stored as
`rank, title, url, domain, snippet, engine, captured_at`. `domain` is the registrable
domain (eTLD+1) computed with a small built-in list of common multi-label suffixes
(e.g. `co.uk`); it is not the full Public Suffix List. URLs are canonicalized for exact
matching: redirects wrapped by an engine are unwrapped, scheme/host lowercased, `www.`,
fragments, tracking parameters and trailing slashes removed, and http/https treated as equal.

**Metrics (top N, default 10):**

- **Pairwise overlap** – Jaccard similarity `|A ∩ B| / |A ∪ B|` between each pair of
  engines, on registrable domains and on exact normalized URLs.
- **Cross-engine convergence score** – for a query, the share of domains returned by
  *every* compared engine: `|intersection of all engines| / |union of all engines|`.
  Also reported: mean pairwise Jaccard and the domains shared by all engines.
- **Exclusive domains** – for each engine, the domains in its top N that none of the other
  compared engines returned for the same query. Reported per engine as the total number of
  exclusive instances, the mean per query, and the domains most often exclusive to that engine
  (report section 5b). Only engines that returned results for a query are compared, and the
  metric needs at least two such engines.
- **Rank differences for shared URLs (rank shifts)** – for each normalized URL that two or
  more engines return in their top N, the rank each engine gave it and the *rank spread*
  (highest rank minus lowest rank). Reported across the run as the number of shared URL
  instances, mean and maximum spread, the count and share shifted by 3 or more positions,
  and a table of the largest spreads (report section 5c).
- **Diversity and concentration** – unique domains, unique-domain ratio, top-domain share,
  and the share of results from Wikipedia, a documented list of large mainstream/reference
  publishers (`MAINSTREAM_DOMAINS` in `metrics.py`), `.gov`/`.mil`, `.edu`, court sites and
  archive sites.
- **Coverage / block rate** – per engine: attempted, ok, empty, blocked/CAPTCHA/rate-limited,
  needs API key, error. Engines that did not return results are excluded from overlap math
  and shown with their status instead, so a block is never silently counted as disagreement.
- **Query-term match (collection sanity check)** – share of a query's terms that appear in at
  least one top-N result. A low value can mean an engine served automated traffic a page
  whose results ignore part of the query; those captures are listed for inspection.

Only organic web results are compared. Ads, knowledge panels, AI summaries/overviews and
vertical results (news, video) are not included in v0.1.

Results vary with time, location, language and personalization. Record the date and network
when publishing findings, and repeat runs to separate stable differences from noise.

## Engine collector requirements and limitations

| Engine | Preferred method | Fallback | Notes |
|---|---|---|---|
| Google | SerpApi via `SERPAPI_API_KEY` (or `SERPAPI_KEY`) | plain HTTP, then optional headless Chrome (DevTools Protocol) | Google commonly serves a JavaScript interstitial or an "unusual traffic" CAPTCHA to automated clients. |
| Bing | SerpApi via `SERPAPI_API_KEY` (or `SERPAPI_KEY`) | public HTML page, or the legacy Bing Search API | The legacy Bing Search API (`BING_API_KEY`) was retired in August 2025; the key is tried only if set. Automated clients can receive normal-looking pages whose results ignore part of the query (see query-term match). |
| DuckDuckGo | SerpApi via `SERPAPI_API_KEY` (or `SERPAPI_KEY`) | `html.duckduckgo.com` no-JavaScript endpoint | DuckDuckGo may show a "bots use DuckDuckGo too" challenge to automated clients. |
| Yahoo | SerpApi via `SERPAPI_API_KEY` (or `SERPAPI_KEY`) | public Yahoo HTML results page | |
| Brave | Official Brave Search API via `BRAVE_API_KEY` | SerpApi, then the public HTML page | The HTML page may return HTTP 429 and a CAPTCHA to automated clients. |

Environment variables are read at run time; none are required to try the tool.

### SerpApi adapter and disk cache

When a SerpApi key is set, each supported engine is queried through SerpApi first, and the
capture's `method` is recorded as `serpapi:<engine>`. Requests use US/English locale
parameters. The adapter:

- reads the key from the environment only, and never prints, logs, or writes it to disk;
- caches each raw SerpApi response on disk, keyed by engine, query and request parameters
  (never the key), so re-running the same engine/query loads the cached JSON with **zero**
  additional API requests. The default cache is `.serpapi_cache/` next to the output
  directory; change it with `--cache-dir` or turn it off with `--no-cache`;
- removes any `api_key` field from responses before saving them to the cache or to `raw/`;
- records SerpApi rate-limit responses (HTTP 429) as `rate_limited`, invalid keys
  (HTTP 401) as `needs_api_key`, and "no results" responses as `empty`. When a key is set,
  the SerpApi outcome is recorded as-is; the HTML paths are used only when no key is set.

Both `runs/` (which contains `.serpapi_cache/`) and any API keys are excluded from version
control by `.gitignore`.

The tool **does not solve or bypass CAPTCHAs or bot challenges**. When an engine blocks a
request, the capture is recorded as `captcha`, `blocked` or `rate_limited` and reported.
For reliable, repeatable multi-engine collection, use official or licensed APIs and follow
each provider's terms of service.

## Sample output

[`sample-run/`](sample-run/) holds an 18-query subset of the bundled benchmark, collected on
2026-12-17 from four engines (Google, Bing, DuckDuckGo and Yahoo) through the SerpApi adapter.
All 72 engine/query captures succeeded (613 organic results in total, no blocks or rate limits).
Across the 18 queries, the mean pairwise domain Jaccard was 0.391 and the mean convergence
score (domains returned by all four engines divided by the union of domains) was 0.150;
DuckDuckGo and Yahoo overlapped most (mean domain Jaccard 0.575) and Bing and Google least
(0.241). `results.json` holds the captures and analysis, `summary.csv` one row per query, and
`report.md` the side-by-side tables.

## Development

```bash
pip install -e ".[dev]"
pytest
```

## License

MIT. See [LICENSE](LICENSE).
