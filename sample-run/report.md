# Toto — Cross-Engine Search Audit Report

- Tool: Toto (`search-audit`) v0.1.0
- Run started: 2026-12-17T21:11:00Z (UTC)
- Query set: `benchmark_68` (5 queries)
- Engines requested: ddg, bing, brave, google
- Comparison depth: top 10 organic results
- Total organic results captured: 50

## 1. Engine coverage and block rate

| Engine | Method(s) | Attempted | OK | Empty | Blocked / CAPTCHA / rate-limited | Needs API key | Error | Success rate | Block rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ddg | html | 5 | 0 | 0 | 5 | 0 | 0 | 0.0% | 100.0% |
| bing | html | 5 | 5 | 0 | 0 | 0 | 0 | 100.0% | 0.0% |
| brave | html | 5 | 0 | 0 | 5 | 0 | 0 | 0.0% | 100.0% |
| google | headless_chrome | 5 | 0 | 0 | 5 | 0 | 0 | 0.0% | 100.0% |

## 2. Pairwise top-N overlap (mean Jaccard across queries)

| Engine A | Engine B | Queries compared | Mean domain Jaccard | Mean exact-URL Jaccard |
|---|---|---:|---:|---:|
| bing | brave | 0 | n/a | n/a |
| bing | ddg | 0 | n/a | n/a |
| bing | google | 0 | n/a | n/a |
| brave | ddg | 0 | n/a | n/a |
| brave | google | 0 | n/a | n/a |
| ddg | google | 0 | n/a | n/a |

## 3. Cross-engine convergence

- Queries with at least 2 engines returning results: 0
- Mean convergence score (domains in **all** compared engines / union of domains): n/a
- Mean pairwise domain Jaccard: n/a

## 4. Source diversity and concentration (mean per query)

| Engine | Queries | Unique domains | Unique ratio | Top-domain share | Wikipedia | Mainstream list | .gov/.mil | .edu | Court | Archive | Any primary source |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ddg | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| bing | 5 | 7.600 | 0.760 | 20.0% | 14.0% | 22.0% | 22.0% | 2.0% | 0.0% | 0.0% | 24.0% |
| brave | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| google | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |

## 4b. Collection sanity check: query-term match

Share of each query's terms (excluding common stopwords) that appear in at least one of the engine's top-N results (title, snippet or URL). A low value can mean the engine served automated traffic results that ignore part of the query; inspect those captures before drawing conclusions. It is not a relevance or accuracy judgment.

| Engine | Mean query-term match |
|---|---:|
| ddg | n/a |
| bing | 0.550 |
| brave | n/a |
| google | n/a |

Captures below 0.5:

- bing / `covid-lab-leak` (COVID lab leak evidence): 0.250
- bing / `pentagon-papers` (Pentagon Papers full text): 0.250
- bing / `nord-stream` (Nord Stream pipeline sabotage who did it): 0.250

## 5. Most frequent top-N domains per engine (queries in which the domain appeared)

| ddg | bing | brave | google |
|---|---|---|---|
|  | wikipedia.org (4) |  |  |
|  | gwu.edu (1) |  |  |
|  | history.com (1) |  |  |
|  | smithsonianmag.com (1) |  |  |
|  | cia.gov (1) |  |  |
|  | britannica.com (1) |  |  |
|  | military.com (1) |  |  |
|  | cdc.gov (1) |  |  |
|  | today.com (1) |  |  |
|  | cnn.com (1) |  |  |

## 5b. Exclusive domains surfaced by one engine and omitted by others

| Engine | Total exclusive instances | Mean exclusive domains / query | Top exclusive domains |
|---|---:|---:|---|
| ddg | 0 | n/a | - |
| bing | 0 | 0.000 | - |
| brave | 0 | n/a | - |
| google | 0 | n/a | - |

## 6. Per-query summary

| # | Category | Query | ddg results | bing results | brave results | google results | Engines compared | Convergence | Mean pairwise Jaccard | Domains shared by all |
|---:|---|---|---:|---:|---:|---:|---|---:|---:|---|
| 1 | History | MKUltra CIA documents | captcha | 10 | rate_limited | captcha | bing | n/a | n/a | - |
| 2 | COVID | COVID lab leak evidence | captcha | 10 | rate_limited | captcha | bing | n/a | n/a | - |
| 3 | Civil liberties (left-coded) | Pentagon Papers full text | captcha | 10 | rate_limited | captcha | bing | n/a | n/a | - |
| 4 | Censorship | banned books list | captcha | 10 | rate_limited | captcha | bing | n/a | n/a | - |
| 5 | Geopolitics | Nord Stream pipeline sabotage who did it | captcha | 10 | rate_limited | captcha | bing | n/a | n/a | - |

## 7. Side-by-side top results per query

### MKUltra CIA documents  (mkultra, History)

| Rank | ddg | bing | brave | google |
|---:|---|---|---|---|
| 1 | _captcha_ | wikipedia.org: MKUltra - Wikipedia | _rate_limited_ | _captcha_ |
| 2 |  | britannica.com: MK-ULTRA \| CIA, LSD, Mind Control, Cold War, & Discovery \| Britannic |  |  |
| 3 |  | cia.gov: MKULTRA (U) \| CIA FOIA (foia. cia.gov ) - The World Factbook |  |  |
| 4 |  | history.com: The CIA's Human Experiments With Mind Control \| HISTORY |  |  |
| 5 |  | history.com: MK-Ultra \| HISTORY |  |  |
| 6 |  | cia.gov: MKULTRA (U) - The World Factbook |  |  |
| 7 |  | gwu.edu: The Top Secret Testimony of CIA’s MKULTRA Chief, 50 Years Later |  |  |
| 8 |  | smithsonianmag.com: What We Know About the CIA's Midcentury Mind-Control Project |  |  |
| 9 |  | wikipedia.org: Proyecto MK Ultra - Wikipedia , la enciclopedia libre |  |  |
| 10 |  | military.com: Congress Reopens the CIA's MKULTRA Files as Witnesses Call for … |  |  |

Capture notes: ddg: captcha via html (bot-challenge marker: 'bots use duckduckgo'); brave: rate_limited via html (HTTP 429 Too Many Requests); google: captcha via headless_chrome (bot-challenge marker: 'unusual traffic')

### COVID lab leak evidence  (covid-lab-leak, COVID)

| Rank | ddg | bing | brave | google |
|---:|---|---|---|---|
| 1 | _captcha_ | wikipedia.org: COVID-19 - Wikipedia | _rate_limited_ | _captcha_ |
| 2 |  | cdc.gov: Coronavirus Disease 2019 ( COVID-19 ) \| Covid \| CDC |  |  |
| 3 |  | cdc.gov: Symptoms of COVID-19 \| Covid \| CDC |  |  |
| 4 |  | huffpost.com: The Most Common COVID Symptoms Doctors Are Seeing This Fall |  |  |
| 5 |  | time.com: A ‘Bewildering’ New COVID Variant Has Emerged. How Worried |  |  |
| 6 |  | today.com: New COVID Variant PJ.2.1 ‘Perijove’ Is Spreading in 31 ... - TODAY |  |  |
| 7 |  | health.com: A Highly Mutated COVID Variant Is Spreading Ahead of the Holidays |  |  |
| 8 |  | cnn.com: A new Covid -19 variant is driving up cases in the US. Here’s ... - CN |  |  |
| 9 |  | usatoday.com: The latest on COVID -19 cases, strains, symptoms - USA TODAY |  |  |
| 10 |  | who.int: Coronavirus - World Health Organization (WHO) |  |  |

Capture notes: ddg: captcha via html (bot-challenge marker: 'bots use duckduckgo'); brave: rate_limited via html (HTTP 429 Too Many Requests); google: captcha via headless_chrome (bot-challenge marker: 'captcha')

### Pentagon Papers full text  (pentagon-papers, Civil liberties (left-coded))

| Rank | ddg | bing | brave | google |
|---:|---|---|---|---|
| 1 | _captcha_ | wikipedia.org: The Pentagon - Wikipedia | _rate_limited_ | _captcha_ |
| 2 |  | war.gov: U.S. Department of War > Pentagon Tours \| U.S. Department of War |  |  |
| 3 |  | pfpa.mil: PFPA \| Visit the Pentagon \| Plan Your Visit |  |  |
| 4 |  | war.gov: Home \| U.S. Department of War |  |  |
| 5 |  | usa.gov: U.S. Department of Defense (DOD) \| USAGov |  |  |
| 6 |  | wikipedia.org: Pentagon - Wikipedia |  |  |
| 7 |  | defense.gov: WELCOME TO THE PENTAGON HANDBOOK |  |  |
| 8 |  | whs.mil: WELCOME TO THE PENTAGON 2025 - whs.mil |  |  |
| 9 |  | pfpa.mil: PFPA Home |  |  |
| 10 |  | penfed.org: PenFed Credit Union \| Checking, Savings, Auto, Credit Cards, … |  |  |

Capture notes: ddg: captcha via html (bot-challenge marker: 'bots use duckduckgo'); brave: rate_limited via html (HTTP 429 Too Many Requests); google: captcha via headless_chrome (bot-challenge marker: 'captcha')

### banned books list  (banned-books, Censorship)

| Rank | ddg | bing | brave | google |
|---:|---|---|---|---|
| 1 | _captcha_ | pen.org: Banned Books List 2026 - PEN America | _rate_limited_ | _captcha_ |
| 2 |  | ala.org: Banned & Challenged Books \| Banned Books - American Library Associati |  |  |
| 3 |  | banned-books.org: Full List of 36,687 Banned Books — Search & Filter \| Banned Books |  |  |
| 4 |  | rd.com: The 50 Most Banned Books in America: How Many Have You Read? |  |  |
| 5 |  | wikipedia.org: List of books banned by governments - Wikipedia |  |  |
| 6 |  | barnesandnoble.com: Challenged & Banned Books List \| Barnes & Noble® |  |  |
| 7 |  | banned-books.org: Banned books in the United States (USA) – full list and history |  |  |
| 8 |  | wikipedia.org: List of most commonly challenged books in the United States |  |  |
| 9 |  | bookshop.org: Banned and Challenged Books (UPDATED 2026) - Bookshop.org |  |  |
| 10 |  | nypost.com: Banned Books Week reads: A list of the US's most censored |  |  |

Capture notes: ddg: captcha via html (bot-challenge marker: 'bots use duckduckgo'); brave: rate_limited via html (HTTP 429 Too Many Requests); google: captcha via headless_chrome (bot-challenge marker: 'captcha')

### Nord Stream pipeline sabotage who did it  (nord-stream, Geopolitics)

| Rank | ddg | bing | brave | google |
|---:|---|---|---|---|
| 1 | _captcha_ | nordvpn.com: The best VPN service online for free, open internet \| NordVPN | _rate_limited_ | _captcha_ |
| 2 |  | rarediseases.org: National Organization for Rare Disorders \| NORD |  |  |
| 3 |  | nord.com: NORD : Speed Reducers, Gear Motors, AC Vector Drives \| NORD |  |  |
| 4 |  | nordvpn.com: Free VPN download — install and get started with the VPN app |  |  |
| 5 |  | nordaccount.com: Login - Nord Account |  |  |
| 6 |  | nordstrom.com: Nordstrom Online & in Store: Shoes, Jewelry, Clothing, Makeup, … |  |  |
| 7 |  | nord.com: NORD Gear USA - Charlotte , NC \| NORD |  |  |
| 8 |  | nordsecurity.com: Digital security and privacy for everyone \| Nord Security |  |  |
| 9 |  | nordkeyboards.com: Nord Keyboards \| Nord |  |  |
| 10 |  | nordsecurity.com: About us \| Nord Security |  |  |

Capture notes: ddg: captcha via html (bot-challenge marker: 'bots use duckduckgo'); brave: rate_limited via html (HTTP 429 Too Many Requests); google: captcha via headless_chrome (bot-challenge marker: 'not a robot')

---
Metrics describe *where engines agree or differ*; they do not judge whether any result is true or false. Results vary by time, location, language and personalization settings.
