# Search Transparency & Convergence Audit Tool

An open-source command-line tool that collects the top organic results for the same
queries from several search engines (**Google, Bing, DuckDuckGo, Brave**) and measures
**where the engines agree, differ, and which sources dominate**.

It answers descriptive questions such as:

- How much do engines overlap in the domains and URLs they show in the top 10?
- How often do *all* compared engines return the same domains?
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

## Quickstart

```bash
# Run the first 5 queries of the bundled 68-query benchmark on all four engines
search-audit run --queries queries/benchmark_68.json --engines ddg,bing,brave,google --limit 5 --out ./sample-run

# Run specific queries by id
search-audit run --queries queries/benchmark_68.json --ids mkultra,banned-books --out ./runs/two

# Re-generate the report from saved results (no new requests)
search-audit report ./sample-run
```

Useful options for `run`:

| Option | Default | Meaning |
|---|---|---|
| `--limit N` | all | only the first N queries |
| `--offset N` | 0 | skip the first N queries |
| `--ids a,b` | – | run specific query ids |
| `--max-results N` | 10 | organic results kept per engine |
| `--top-n N` | 10 | depth used for overlap metrics |
| `--delay S` | 3.0 | polite pause between requests to the same engine |
| `--no-headless` | off | disable the headless Chrome fallback for Google |

Each run writes to the output directory:

- `results.json` – every capture (status, method, timestamp, normalized results) plus computed analysis
- `summary.csv` – one row per query with per-engine status and metrics
- `report.md` – readable tables comparing engines side by side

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
| Brave | Official Brave Search API via `BRAVE_API_KEY` | public HTML page | The HTML page may return HTTP 429 and a CAPTCHA to automated clients. |
| Google | Licensed SERP API via `SERPAPI_KEY` | plain HTTP, then optional headless Chrome (DevTools Protocol) | Google commonly serves a JavaScript interstitial or an "unusual traffic" CAPTCHA to automated clients. |
| DuckDuckGo | Licensed SERP API via `SERPAPI_KEY` | `html.duckduckgo.com` no-JavaScript endpoint | DuckDuckGo may show a "bots use DuckDuckGo too" challenge to automated clients. |
| Bing | Licensed SERP API via `SERPAPI_KEY` | public HTML page | The legacy Bing Search API (`BING_API_KEY`) was retired in August 2025; the key is tried only if set. Automated clients can receive normal-looking pages whose results ignore part of the query (see query-term match). |

Environment variables are read at run time; none are required to try the tool.

The tool **does not solve or bypass CAPTCHAs or bot challenges**. When an engine blocks a
request, the capture is recorded as `captcha`, `blocked` or `rate_limited` and reported.
For reliable, repeatable multi-engine collection, use official or licensed APIs and follow
each provider's terms of service.

## Development

```bash
pip install -e ".[dev]"
pytest
```

## License

MIT. See [LICENSE](LICENSE).
