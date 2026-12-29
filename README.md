<p align="center">
  <img src="assets/toto-logo-subtitle.png" alt="Toto — Cross-Engine Search Audit Tool" width="320">
</p>

# Toto — Cross-Engine Search Audit Tool

**Live interactive showcase:** [wynelan.github.io/toto](https://wynelan.github.io/toto/)

**Toto** is an open-source command-line tool that collects the top organic results for the same
queries from several search engines (**Google, Bing, DuckDuckGo, Yahoo, Brave**) and measures
**where the engines agree, differ, and which sources dominate**.

It answers descriptive questions such as:

- How much do engines overlap in the domains and URLs they show in the top 10?
- How much more do the *other* engines agree with each other than with a focal engine (leave-one-out overlap)?
- How often do *all* compared engines return the same domains?
- Which domains does one engine surface in its top results that the other engines do not?
- When two or more engines return the same URL, how far apart are its ranks?
- How do results split across a mutually exclusive 3-bucket source mix (Mainstream & Wikipedia, Institutional / Primary, Independent & other)?
- How often do top results actually match the query's terms (on-topic % collection sanity check)?
- How often does each engine block, rate-limit or fail automated collection?
- Which captures look degraded (results that barely match the query, or the same result
  list returned for unrelated queries) and should be set aside?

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

# Re-generate a report with a different degraded-capture threshold
search-audit report ./sample-run --degraded-match-threshold 0.2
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
| `--degraded-match-threshold T` | 0.25 | mark ok captures whose query-term match is below T as degraded (`run` and `report`) |
| `--out DIR` | `./run` | output directory |

Each run writes to the output directory:

- `results.json` – every capture (status, method, capture method, timestamp, normalized results) plus computed analysis
- `summary.csv` – one row per query with per-engine status, capture method, degraded reason and metrics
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
- **Leave-one-out overlap** – for each focal engine, compares the mean pairwise domain
  Jaccard among the *other* engines (`Others vs. others`) against the focal engine's mean
  overlap with them (`Focal vs. others`), and reports the `Gap`
  (`Others vs. others − Focal vs. others`). A positive gap indicates the other engines
  agree with one another more than they agree with the focal engine (report section 2b).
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
- **Mutually exclusive 3-bucket source mix (sums to 100%)** – assigns every organic result
  to exactly one descriptive bucket: **Institutional / Primary** (`.gov`/`.mil`, `.edu`,
  courts, archives), **Mainstream & Wikipedia** (`MAINSTREAM_DOMAINS` in `metrics.py` plus
  `wikipedia.org`), or **Independent & other** (all remaining domains) (report section 4a).
- **Diversity and concentration** – unique domains, unique-domain ratio, top-domain share,
  and per-label shares for Wikipedia, mainstream publishers, `.gov`/`.mil`, `.edu`, court
  sites and archive sites.
- **On-topic % / Query-term match (collection sanity check)** – mean share of a query's
  non-stopword terms that appear in at least one top-N result (reported as both 0–1 score
  and on-topic %), plus the count of low-match captures (`< 0.50`). A low value can mean
  an engine served automated traffic results that ignore part of the query; those captures
  are listed for inspection (report section 4b).
- **Coverage / block rate** – per engine: attempted, ok, empty, blocked/CAPTCHA/rate-limited,
  needs API key, error. Engines that did not return results are excluded from overlap math
  and shown with their status instead, so a block is never silently counted as disagreement.
- **Capture method** – every capture records how it was obtained: `direct` (a direct request
  to the engine's public pages), `serpapi` (through SerpApi), `browser` (rendered in a
  headless browser) or `api` (an engine's official search API). The raw collector method
  (e.g. `html`, `serpapi:bing`, `headless_chrome`) stays in `results.json`; the report's
  coverage table and `summary.csv` show the label per engine.
- **Degraded captures** – automated requests can receive different, sometimes degraded,
  results from what a person sees in a browser. Toto labels how each result was captured
  and sets aside captures that look degraded. An `ok` capture is marked `degraded` when:
  - its query-term match is **below** `--degraded-match-threshold` (default `0.25`); or
  - the same engine returned an identical or near-identical result list (at least 80% of
    the top-N URLs in common) for two or more **different** queries in the same run whose
    query terms share at most one word (for example three unrelated queries starting with
    "Gulf" that all receive the same list of pages about the word "gulf").

  Degraded captures get status `degraded` plus the reason, and are excluded from overlap,
  convergence, source mix, exclusive domains, rank shifts and on-topic averages, the same
  way blocked captures are. They are counted in their own coverage column, with a degraded
  rate per engine, and listed in report section 1b with engine, query, reason and top 3
  titles. The collected status is kept in `collected_status` and the raw results stay in
  `results.json`, so nothing is lost; re-running `report` with another threshold recomputes
  the marks. Like the other metrics, this is a descriptive collection check, not a judgment
  of any result or of why an engine returned it.

Only organic web results are compared. Ads, knowledge panels, AI summaries/overviews and
vertical results (news, video) are not included in v0.1.

Results vary with time, location, language and personalization. Record the date and network
when publishing findings, and repeat runs to separate stable differences from noise.

## Engine collector requirements and limitations

| Engine | Preferred method | Fallback | Notes |
|---|---|---|---|
| **DuckDuckGo** (`ddg`) | SerpApi (`SERPAPI_API_KEY`) | HTML endpoint (`html.duckduckgo.com`) | Works without a key on residential networks; cloud/datacenter IPs may be rate-limited. |
| **Bing** (`bing`) | SerpApi (`SERPAPI_API_KEY`) | HTML (`bing.com/search`) | Unauthenticated HTML often returns a bot challenge or off-topic page from datacenter IPs (see `query_term_match`). |
| **Google** (`google`) | SerpApi (`SERPAPI_API_KEY`) | Headless Chrome (`--no-headless` disables) | Unauthenticated Google frequently triggers CAPTCHAs from automated clients; SerpApi avoids this. |
| **Yahoo** (`yahoo`) | SerpApi (`SERPAPI_API_KEY`) | – | Requires `SERPAPI_API_KEY`; recorded as `needs_api_key` when unset. |
| **Brave** (`brave`) | Brave Search API (`BRAVE_API_KEY`) | SerpApi (`SERPAPI_API_KEY`) | Uses Brave's official API if `BRAVE_API_KEY` is set, else SerpApi; recorded as `needs_api_key` when neither is set. |

**SerpApi adapter & caching.** When `SERPAPI_API_KEY` (or legacy `SERPAPI_KEY`) is set in
the environment, Toto:

- sends engine-specific parameters (e.g. `p` for Yahoo, `kl=us-en` for DuckDuckGo,
  `cc=US&mkt=en-US` for Bing, `hl=en&gl=us` for Google);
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

## Sample output & live showcase

Explore the interactive 27-query audit in your browser at **[wynelan.github.io/toto](https://wynelan.github.io/toto/)** (source in [`docs/index.html`](docs/index.html)).

[`sample-run/`](sample-run/) holds a **27-query** subset spanning **all 17 categories** of the
bundled benchmark, collected across four engines (Google, Bing, DuckDuckGo and Yahoo) through
the SerpApi adapter (capture method `serpapi`). All 108 engine/query captures succeeded
(926 organic results in total, 0 blocks or rate limits). The degraded-capture check set aside
3 captures whose query-term match was below 0.25 (Bing: "police misconduct database qualified
immunity" and "Assange Snowden leaked documents Wikileaks"; Yahoo: "Gulf of Tonkin incident
NSA declassified"), leaving 105 captures in the comparison metrics:

- **Overlap & leave-one-out:** Mean pairwise domain Jaccard was **0.433** and mean convergence
  score (domains returned by all four engines / union of domains) was **0.186**. DuckDuckGo and
  Yahoo overlapped most (**0.618**) and Bing and Google least (**0.249**). Leave-one-out gap was
  **+0.333** for Google (`Others vs. others` 0.603 vs. `Focal vs. others` 0.270), versus
  negative gaps for Bing (-0.086), Yahoo (-0.095), and DuckDuckGo (-0.151).
- **3-bucket source mix:** Google surfaced the highest share of Institutional / Primary sources
  (**37.9%**) and lowest Mainstream & Wikipedia (**16.4%**, Independent & other **45.7%**); Bing,
  DuckDuckGo, and Yahoo had 17.9%–22.0% Mainstream & Wikipedia, 26.9%–28.0%
  Institutional / Primary, and 50.0%–55.2% Independent & other.
- **On-topic % (query-term match):** DuckDuckGo **99.4%** (0 low-match), Google **97.7%**
  (0 low-match), Yahoo **96.3%** (0 low-match), and Bing **89.7%** (3 low-match captures below
  0.50).
- **Degraded captures:** 3 of 108 (Bing 2, 7.4%; Yahoo 1, 3.7%; Google and DuckDuckGo 0).

`results.json` holds the captures and analysis, `summary.csv` one row per query, and
`report.md` the full side-by-side tables.

## Development

```bash
pip install -e ".[dev]"
pytest
```

## License

MIT. See [LICENSE](LICENSE).
