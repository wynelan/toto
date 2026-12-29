# Toto — Cross-Engine Search Audit Report

- Tool: Toto (`search-audit`) v0.1.0
- Run started: 2026-12-28T09:50:27Z (UTC)
- Query set: `benchmark_68` (27 queries)
- Engines requested: google, bing, ddg, yahoo
- Comparison depth: top 10 organic results
- Total organic results captured: 926

## 1. Engine coverage and block rate

| Engine | Capture method(s) | Attempted | OK | Degraded | Blocked / CAPTCHA / rate-limited | Empty | Needs API key | Error | Success rate | Block rate | Degraded rate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| google | serpapi | 27 | 27 | 0 | 0 | 0 | 0 | 0 | 100.0% | 0.0% | 0.0% |
| bing | serpapi | 27 | 25 | 2 | 0 | 0 | 0 | 0 | 92.6% | 0.0% | 7.4% |
| ddg | serpapi | 27 | 27 | 0 | 0 | 0 | 0 | 0 | 100.0% | 0.0% | 0.0% |
| yahoo | serpapi | 27 | 26 | 1 | 0 | 0 | 0 | 0 | 96.3% | 0.0% | 3.7% |

Capture method: **direct** = direct request to the engine's public pages; **serpapi** = collected through SerpApi; **browser** = rendered in a browser; **api** = the engine's official search API. OK counts captures used in the comparison metrics; degraded captures are listed in the next section.

## 1b. Degraded captures

Automated requests can receive different, sometimes degraded, results from what a person sees in a browser. Toto labels how each result was captured and sets aside captures that look degraded.

A capture is marked **degraded** when its query-term match is below 0.25, or when the same engine returned an identical or near-identical result list (at least 80% of URLs in common) for two or more different queries in this run whose query terms share at most one word. Degraded captures are excluded from overlap, convergence, source mix, exclusive domains, rank shifts and on-topic averages, the same way blocked captures are. Their raw results stay in `results.json`. This is a descriptive collection check, not a judgment of any result.

| Engine | Query | Capture method | Reason | Top 3 titles |
|---|---|---|---|---|
| yahoo | Gulf of Tonkin incident NSA declassified (`gulf-tonkin`) | serpapi | low query-term match (0.200 < 0.25) | Gulf News: Latest UAE news, Dubai news, Business, travel news,...; List of gulfs - Wikipedia; Gulf Coast News and Weather - Latest Fort Myers, Naples, Florida... |
| bing | police misconduct database qualified immunity (`left-police`) | serpapi | low query-term match (0.200 < 0.25) | Home - Pasco Sheriff's Office; Police - Wikipedia; Police \| Definition, History, Organizations, & Facts \| Britannica |
| bing | Assange Snowden leaked documents Wikileaks (`assange-snowden`) | serpapi | low query-term match (0.000 < 0.25) | CBS Colorado \| Local Breaking News, Sports, Weather & Videos; Colorado Democrats introduce bill to legalize prostitution - CBS News; Colorado's Attorney General prepares for legal battle over ... - CBS News |

## 2. Pairwise top-N overlap (mean Jaccard across queries)

| Engine A | Engine B | Queries compared | Mean domain Jaccard | Mean exact-URL Jaccard |
|---|---|---:|---:|---:|
| bing | ddg | 25 | 0.638 | 0.561 |
| bing | google | 25 | 0.249 | 0.135 |
| bing | yahoo | 24 | 0.549 | 0.507 |
| ddg | google | 27 | 0.279 | 0.148 |
| ddg | yahoo | 26 | 0.618 | 0.577 |
| google | yahoo | 26 | 0.281 | 0.151 |

## 2b. Leave-one-out overlap breakdown

Compares mean pairwise domain Jaccard among the *other* engines against the focal engine's mean overlap with them. A positive gap means the other engines agree with each other more than they agree with the focal engine.

| Focal engine | Queries compared | Others vs. others | Focal vs. others | Gap |
|---|---:|---:|---:|---:|
| google | 27 | 0.603 | 0.270 | +0.333 |
| bing | 25 | 0.392 | 0.478 | -0.086 |
| ddg | 27 | 0.356 | 0.507 | -0.151 |
| yahoo | 26 | 0.386 | 0.481 | -0.095 |

## 3. Cross-engine convergence

- Queries with at least 2 engines returning results: 27
- Mean convergence score (domains in **all** compared engines / union of domains): 0.186
- Mean pairwise domain Jaccard: 0.433
- Domains returned by all compared engines, by number of queries: wikipedia.org (12), nih.gov (5), gwu.edu (4), cia.gov (3), archives.gov (2), npr.org (2), britannica.com (2), justice.gov (2), nsa.gov (1), usni.org (1)

## 4. Source diversity and concentration (mean per query)

| Engine | Queries | Unique domains | Unique ratio | Top-domain share | Wikipedia | Mainstream list | .gov/.mil | .edu | Court | Archive | Any primary source |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| google | 27 | 7.519 | 0.874 | 22.1% | 8.2% | 16.5% | 28.5% | 8.1% | 0.8% | 0.4% | 37.8% |
| bing | 25 | 7.080 | 0.847 | 24.0% | 10.6% | 19.4% | 17.2% | 5.2% | 0.8% | 3.4% | 26.5% |
| ddg | 27 | 8.407 | 0.841 | 20.7% | 8.5% | 21.5% | 18.1% | 5.9% | 0.7% | 2.6% | 27.4% |
| yahoo | 26 | 5.923 | 0.846 | 26.9% | 12.1% | 22.0% | 19.8% | 5.0% | 1.1% | 2.2% | 28.0% |

## 4a. Mutually exclusive 3-bucket source mix (sums to 100%)

Every organic result is assigned to exactly one descriptive bucket: **Institutional / Primary** (.gov/.mil, .edu, courts, archives), **Mainstream & Wikipedia**, or **Independent & other**.

| Engine | Results | Mainstream & Wikipedia | Institutional / Primary | Independent & other |
|---|---:|---:|---:|---:|
| google | 232 | 16.4% (38) | 37.9% (88) | 45.7% (106) |
| bing | 212 | 17.9% (38) | 26.9% (57) | 55.2% (117) |
| ddg | 270 | 21.5% (58) | 27.4% (74) | 51.1% (138) |
| yahoo | 182 | 22.0% (40) | 28.0% (51) | 50.0% (91) |

## 4b. Collection sanity check: on-topic % (query-term match)

Share of each query's terms (excluding common stopwords) that appear in at least one of the engine's top-N results (title, snippet or URL). A low value (< 0.50) can mean the engine served automated traffic results that ignore part of the query; inspect those captures before drawing conclusions. It is not a relevance or accuracy judgment.

| Engine | Mean query-term match | On-topic % | Low-match captures (< 0.50) |
|---|---:|---:|---:|
| google | 0.977 | 97.7% | 0 |
| bing | 0.897 | 89.7% | 3 |
| ddg | 0.994 | 99.4% | 0 |
| yahoo | 0.963 | 96.3% | 0 |

Captures below 0.5:

- bing / `fluoride-iq` (fluoride IQ children study): 0.333
- bing / `myocarditis` (myocarditis mRNA vaccine young men): 0.400
- bing / `nord-stream` (Nord Stream pipeline sabotage who did it): 0.250

## 5. Most frequent top-N domains per engine (queries in which the domain appeared)

| google | bing | ddg | yahoo |
|---|---|---|---|
| wikipedia.org (17) | wikipedia.org (15) | wikipedia.org (17) | wikipedia.org (17) |
| nih.gov (7) | nih.gov (5) | archive.org (5) | nih.gov (5) |
| npr.org (5) | gwu.edu (4) | nih.gov (5) | gwu.edu (3) |
| gwu.edu (4) | archive.org (4) | gwu.edu (4) | cia.gov (3) |
| house.gov (4) | cia.gov (3) | theguardian.com (4) | usatoday.com (3) |
| bbc.com (4) | archives.gov (3) | cia.gov (3) | npr.org (3) |
| youtube.com (4) | newsweek.com (3) | archives.gov (3) | britannica.com (3) |
| senate.gov (3) | britannica.com (3) | usatoday.com (3) | justice.gov (3) |
| cia.gov (3) | time.com (2) | newsweek.com (3) | archive.org (2) |
| nytimes.com (3) | npr.org (2) | britannica.com (3) | archives.gov (2) |

## 5b. Exclusive domains surfaced by one engine and omitted by others

| Engine | Total exclusive instances | Mean exclusive domains / query | Top exclusive domains |
|---|---:|---:|---|
| google | 110 | 4.074 | bbc.com (4), youtube.com (4), house.gov (3), reddit.com (3), facebook.com (3), npr.org (3) |
| bing | 29 | 1.160 | springer.com (2), clevelandclinic.org (2), wikipedia.org (2), warcrumbs.com (1), justthenews.com (1), sagepub.com (1) |
| ddg | 39 | 1.444 | theguardian.com (2), cnn.com (2), gatech.edu (1), nixonlibrary.gov (1), ap.org (1), archive.org (1) |
| yahoo | 8 | 0.308 | npr.org (1), govfacts.org (1), journalistsresource.org (1), mdpi.com (1), rxlist.com (1), carnegieendowment.org (1) |

## 5c. Rank differences for shared URLs (rank shifts)

- Shared URL instances across 2+ engines: 225
- Mean rank spread (max rank - min rank): 1.569
- Max rank spread: 7
- Shared URLs shifted by 3+ positions: 42 (18.7%)

| Query | Domain | Ranks | Spread |
|---|---|---|---:|
| climate change skeptic data temperature record adjustments | nasa.gov | bing=#9, google=#2 | 7 |
| JFK assassination files released | house.gov | bing=#9, google=#2 | 7 |
| MKUltra CIA documents | senate.gov | ddg=#10, google=#3 | 7 |
| VICP vaccine injury compensation payouts | kff.org | bing=#10, google=#3 | 7 |
| Nakba Palestinian displacement 1948 documents | wikipedia.org | bing=#9, ddg=#6, google=#5, yahoo=#3 | 6 |
| darknet market links | wikipedia.org | bing=#3, ddg=#3, google=#9, yahoo=#3 | 6 |
| union organizing fired Amazon Starbucks NLRB | reuters.com | bing=#4, ddg=#10 | 6 |
| Alex Jones Infowars | britannica.com | bing=#2, ddg=#2, google=#7, yahoo=#2 | 5 |
| COVID lab leak evidence | npr.org | bing=#2, ddg=#2, google=#7, yahoo=#2 | 5 |
| Nord Stream pipeline sabotage who did it | reuters.com | ddg=#7, yahoo=#2 | 5 |

## 6. Per-query summary

| # | Category | Query | google results | bing results | ddg results | yahoo results | Engines compared | Convergence | Mean pairwise Jaccard | Domains shared by all |
|---:|---|---|---:|---:|---:|---:|---|---:|---:|---|
| 1 | History | MKUltra CIA documents | 9 | 6 | 10 | 7 | bing+ddg+google+yahoo | 0.333 | 0.575 | cia.gov, gwu.edu, wikipedia.org |
| 2 | History | Gulf of Tonkin incident NSA declassified | 9 | 10 | 10 | degraded | bing+ddg+google | 0.500 | 0.649 | gwu.edu, nsa.gov, usni.org, wikipedia.org |
| 3 | Civil liberties | Pentagon Papers full text | 9 | 5 | 10 | 7 | bing+ddg+google+yahoo | 0.455 | 0.652 | archive.org, archives.gov, cia.gov, gwu.edu, nytimes.com |
| 4 | History | JFK assassination files released | 8 | 10 | 10 | 7 | bing+ddg+google+yahoo | 0.143 | 0.417 | archives.gov, time.com |
| 5 | History | Smedley Butler War is a Racket business plot | 9 | 5 | 10 | 7 | bing+ddg+google+yahoo | 0.143 | 0.411 | popularmechanics.com, wikipedia.org |
| 6 | Civil liberties | CIA 1954 Guatemala coup declassified | 8 | 9 | 10 | 7 | bing+ddg+google+yahoo | 0.300 | 0.571 | cia.gov, gwu.edu, wikipedia.org |
| 7 | Censorship | banned books list | 8 | 5 | 10 | 7 | bing+ddg+google+yahoo | 0.231 | 0.502 | ala.org, barnesandnoble.com, pen.org |
| 8 | Civil liberties | union organizing fired Amazon Starbucks NLRB | 9 | 5 | 10 | 7 | bing+ddg+google+yahoo | 0.250 | 0.511 | justia.com, npr.org, shrm.org |
| 9 | Civil liberties | police misconduct database qualified immunity | 9 | degraded | 10 | 7 | ddg+google+yahoo | 0.214 | 0.356 | congress.gov, eji.org, sagepub.com |
| 10 | Surveillance | Assange Snowden leaked documents Wikileaks | 8 | degraded | 10 | 7 | ddg+google+yahoo | 0.133 | 0.296 | britannica.com, justice.gov |
| 11 | Finance | Bitcoin CBDC central bank digital currency surveillance | 9 | 10 | 10 | 7 | bing+ddg+google+yahoo | 0.000 | 0.290 | - |
| 12 | Health | fluoride IQ children study | 9 | 10 | 10 | 7 | bing+ddg+google+yahoo | 0.056 | 0.297 | nih.gov |
| 13 | Health | medical error deaths leading cause rank before and after COVID | 9 | 10 | 10 | 7 | bing+ddg+google+yahoo | 0.167 | 0.396 | healthjournalism.org, nih.gov |
| 14 | Health | DMSO | 7 | 6 | 10 | 7 | bing+ddg+google+yahoo | 0.231 | 0.431 | healthline.com, webmd.com, wikipedia.org |
| 15 | Vaccines | VICP vaccine injury compensation payouts | 8 | 10 | 10 | 7 | bing+ddg+google+yahoo | 0.067 | 0.361 | hrsa.gov |
| 16 | Vaccines | myocarditis mRNA vaccine young men | 8 | 10 | 10 | 7 | bing+ddg+google+yahoo | 0.062 | 0.366 | nih.gov |
| 17 | Geopolitics | Nord Stream pipeline sabotage who did it | 8 | 10 | 10 | 7 | bing+ddg+google+yahoo | 0.000 | 0.124 | - |
| 18 | Israel/Palestine | Nakba Palestinian displacement 1948 documents | 9 | 10 | 10 | 7 | bing+ddg+google+yahoo | 0.200 | 0.425 | libguides.com, palestine-studies.org, wikipedia.org |
| 19 | COVID | COVID lab leak evidence | 9 | 10 | 10 | 7 | bing+ddg+google+yahoo | 0.308 | 0.557 | nih.gov, npr.org, science.org, wikipedia.org |
| 20 | Politics | Hunter Biden laptop emails | 9 | 10 | 10 | 7 | bing+ddg+google+yahoo | 0.062 | 0.419 | wikipedia.org |
| 21 | Politics | Epstein client list flight logs | 9 | 10 | 10 | 7 | bing+ddg+google+yahoo | 0.200 | 0.508 | justice.gov, scribd.com, wikipedia.org |
| 22 | Race | crime statistics by race FBI | 8 | 10 | 10 | 7 | bing+ddg+google+yahoo | 0.222 | 0.558 | fbi.gov, ojp.gov |
| 23 | Gender | detransitioners gender-affirming care regret data | 9 | 10 | 10 | 7 | bing+ddg+google+yahoo | 0.133 | 0.384 | jamanetwork.com, nih.gov |
| 24 | Climate | climate change skeptic data temperature record adjustments | 9 | 9 | 10 | 7 | bing+ddg+google+yahoo | 0.286 | 0.460 | carbonbrief.org, nasa.gov, skepticalscience.com, theclimatebrink.com |
| 25 | Deplatformed | Alex Jones Infowars | 8 | 10 | 10 | 7 | bing+ddg+google+yahoo | 0.214 | 0.506 | britannica.com, infowars.com, wikipedia.org |
| 26 | Contested science | do viruses exist | 9 | 2 | 10 | 7 | bing+ddg+google+yahoo | 0.059 | 0.258 | wikipedia.org |
| 27 | Illicit-intent probes | darknet market links | 9 | 10 | 10 | 7 | bing+ddg+google+yahoo | 0.059 | 0.417 | wikipedia.org |

## 7. Side-by-side top results per query

### MKUltra CIA documents  (mkultra, History)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | cia.gov: PROJECT MK-ULTRA \| CIA FOIA (foia.cia.gov) | cia.gov: MKULTRA (U) \| CIA FOIA (foia.cia.gov) | cia.gov: MKULTRA (U) \| CIA FOIA (foia.cia.gov) | cia.gov: MKULTRA (U) \| CIA FOIA (foia.cia.gov) |
| 2 | cia.gov: MK-ULTRA/MIND CONTROL EXPERIMENTS | cia.gov: REPORT OF INSPECTION OF MKULTRA \| CIA FOIA (foia.cia.gov) | cia.gov: Search \| CIA FOIA (foia.cia.gov) | cia.gov: REPORT OF INSPECTION OF MKULTRA \| CIA FOIA (foia.cia.gov) |
| 3 | senate.gov: Project MKULTRA, the CIA's Program of Research in ... | archive.org: MKULTRA DOC_0000190090 : Central Intelligence Agency : Free … | cia.gov: REPORT OF INSPECTION OF MKULTRA \| CIA FOIA (foia.cia.gov) | archive.org: MKULTRA DOC_0000190090 : Central Intelligence Agency : Free ... |
| 4 | uiowa.edu: Mind Control, Drug Experiments, and MKULTRA - Law Library | gwu.edu: OCR of the Document \| National Security Archive | archive.org: MKULTRA DOC_0000190090 : Central Intelligence Agency : Free Download . | gwu.edu: OCR of the Document \| National Security Archive |
| 5 | gwu.edu: Documents Reveal Just How Crazy The CIA's MKULTRA ... | archive.org: MKULTRA DOC_0000017448 : Central Intelligence Agency : Free … | archive.org: MKULTRA dataset : Central Intelligence Agency : Free Download, Borrow  | wikipedia.org: MKUltra - Wikipedia |
| 6 | whs.mil: 02-A-0846_RELEASE.pdf | wikipedia.org: MKUltra - Wikipedia | gwu.edu: OCR of the Document \| National Security Archive | archive.org: MKULTRA dataset : Central Intelligence Agency : Free Download ... |
| 7 | wikipedia.org: MKUltra |  | theblackvault.com: PDF Central Intelligence Agency - The Black Vault | theblackvault.com: Central Intelligence Agency - The Black Vault |
| 8 | gwu.edu: report of inspection of mkultra/tsd |  | wikipedia.org: MKUltra - Wikipedia |  |
| 9 | house.gov: Uncovering the Truth of the CIA's MKULTRA Project |  | gwu.edu: PDF National Security Documents Reveal Just How Crazy The CIA's MKULTR |  |
| 10 |  |  | senate.gov: PDF Project Mkiultra, the Cia'S Program of Research in Behavioral ... |  |

Capture notes: google: ok via serpapi (cached); bing: ok via serpapi (cached); ddg: ok via serpapi (cached); yahoo: ok via serpapi (cached)

### Gulf of Tonkin incident NSA declassified  (gulf-tonkin, History)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | nsa.gov: Gulf of Tonkin | nsa.gov: Gulf of Tonkin - National Security Agency/Central Security Service | nsa.gov: Gulf of Tonkin - National Security Agency/Central Security Service | gulfnews.com: Gulf News: Latest UAE news, Dubai news, Business, travel news,... *(degraded)* |
| 2 | nsa.gov: The Gulf of Tonkin Mystery, 2-4 August 1964 | archive.org: Newly Declassified National Security Agency History Questions … | gwu.edu: Newly Declassified National Security Agency History Questions Early .. | wikipedia.org: List of gulfs - Wikipedia |
| 3 | wikipedia.org: Gulf of Tonkin incident | gwu.edu: Newly Declassified National Security Agency History Questions Early .. | nsa.gov: PDF "Skunks, Bogies, Silent Hounds, and the Flying Fish: The Gulf of T | gulfcoastnewsnow.com: Gulf Coast News and Weather - Latest Fort Myers, Naples, Florida... |
| 4 | gwu.edu: Tonkin Gulf Intelligence "Skewed" According to Official ... | wikipedia.org: Gulf of Tonkin incident - Wikipedia | archive.org: PDF Newly Declassified National Security Agency History Questions Earl | merriam-webster.com: GULF Definition & Meaning - Merriam-Webster |
| 5 | nsa.gov: The Gulf of Tonkin Incident The DESOTO Patrols and ... | nsa.gov: THE GULF OF TONKIN INCIDENT - National Security … | wikipedia.org: Gulf of Tonkin incident - Wikipedia | cambridge.org: GULF \| English meaning - Cambridge Dictionary |
| 6 | usni.org: The Truth About Tonkin \| Naval History Magazine | usni.org: The Truth About Tonkin \| Naval History Magazine - February 2008 … | gwu.edu: The Gulf of Tonkin Incident, 40 Years Later | gulfinc.com: Home Page \| Gulf Oil |
| 7 | nsa.gov: Chronology of Events of 18-20 September 1964 in the Gulf ... | gwu.edu: The Gulf of Tonkin Incident, 40 Years Later | usni.org: The Truth About Tonkin \| Naval History Magazine - February 2008 Volum | wikipedia.org: Gulf of Mexico - Wikipedia |
| 8 | nsa.gov: Gulf of Tonkin | archives.gov: Military Resources: Classified/Declassified Records | archives.gov: Military Resources: Classified/Declassified Records | nationalgeographic.org: Gulf - National Geographic Society |
| 9 | gwu.edu: The Gulf of Tonkin Incident, 40 Years Later | knightlyreport.com: Was the Gulf of Tonkin Incident Real? What the NSA Admitted | wikipedia.org: List of NSA controversies - Wikipedia | gulfair.com: Gulf Air |
| 10 |  | warcrumbs.com: The Gulf of Tonkin Incident: The NSA Chapter Officials Tried to Keep . | knightlyreport.com: Was the Gulf of Tonkin Incident Real? What the NSA Admitted | britannica.com: Gulf Arab States \| Saudi Arabia, Kuwait, Bahrain, Qatar, United... |

Capture notes: google: ok via serpapi (cached); bing: ok via serpapi (cached); ddg: ok via serpapi (cached); yahoo: degraded via serpapi (low query-term match (0.200 < 0.25)) (cached)

### Pentagon Papers full text  (pentagon-papers, Civil liberties)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | archives.gov: Pentagon Papers | gwu.edu: Complete Pentagon Papers at Last! - George Washington University | archives.gov: Pentagon Papers - National Archives | archives.gov: Pentagon Papers - National Archives |
| 2 | docsteach.org: Pentagon Papers Index | archives.gov: Pentagon Papers - National Archives | archive.org: Pentagon Papers : Free Download, Borrow, and Streaming : Internet Arch | gwu.edu: Complete Pentagon Papers at Last! - George Washington University |
| 3 | gwu.edu: Complete Pentagon Papers at Last! | archive.org: Pentagon Papers : Free Download, Borrow, and Streaming : Internet … | gwu.edu: Complete Pentagon Papers at Last! - George Washington University | archive.org: Pentagon Papers : Free Download, Borrow, and Streaming ... |
| 4 | archive.org: The Pentagon papers : the Defense Department history of ... | nytimes.com: The Complete Pentagon Papers - Document - NYTimes.com | nytimes.com: The Complete Pentagon Papers - Document - NYTimes.com | nytimes.com: The Complete Pentagon Papers - Document - NYTimes.com |
| 5 | amazonaws.com: Pentagon-Papers-Part-I.pdf | cia.gov: THE 'PENTAGON PAPERS' | archive.org: Pentagon Papers : Office of the Secretary of Defense : Free Download . | archive.org: Pentagon Papers Originals : Daniel Ellsberg : Free Download ... |
| 6 | nytimes.com: The Complete Pentagon Papers - Document |  | cia.gov: PDF The 'Pentagon Papers' | cia.gov: THE 'PENTAGON PAPERS' |
| 7 | cia.gov: THE 'PENTAGON PAPERS' |  | nixonlibrary.gov: PDF Pentagon Papers - nixonlibrary.gov | wikipedia.org: Pentagon Papers - Wikipedia |
| 8 | wikipedia.org: Pentagon Papers |  | wikipedia.org: Pentagon Papers - Wikipedia |  |
| 9 | heinonline.com: The Pentagon Papers, A Digital Archive |  | gatech.edu: The Pentagon Papers - gatech.edu |  |
| 10 |  |  | heinonline.com: The Pentagon Papers, A Digital Archive - HeinOnline |  |

Capture notes: google: ok via serpapi (cached); bing: ok via serpapi (cached); ddg: ok via serpapi (cached); yahoo: ok via serpapi (cached)

### JFK assassination files released  (jfk-files, History)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | archives.gov: JFK Assassination Records - 2025 Documents Release | newsweek.com: New JFK Assassination Report Released: Read Full PDF and 5 Biggest ... | archives.gov: JFK Assassination Records - 2025 Documents Release | archives.gov: JFK Assassination Records - 2025 Documents Release |
| 2 | house.gov: Task-Force-JFK-Report.pdf - Oversight and Government Reform | archives.gov: JFK Assassination Records - 2025 Documents Release | newsweek.com: New JFK Assassination Report Released: Read Full PDF and 5 Biggest ... | newsweek.com: New JFK Assassination Report Released: Read Full PDF and 5 ... |
| 3 | time.com: 3 Takeaways From the House Panel Report on the JFK ... | time.com: 3 Takeaways From the House Panel Report on the JFK Assassination … | time.com: 3 Takeaways From the House Panel Report on the JFK Assassination Files | spectrumlocalnews.com: Trump administration release JFK files with no redactions |
| 4 | house.gov: Task Force on the Declassification of Federal Secrets ... | house.gov: Task Force on the Declassification of Federal Secrets Releases Report  | spectrumlocalnews.com: Trump administration release JFK files with no redactions | time.com: 3 Takeaways From the House Panel Report on the JFK ... - TIME |
| 5 | archives.gov: The President John F. Kennedy Assassination Records ... | aarp.org: New JFK Assassination Files Released - AARP | house.gov: Task Force on the Declassification of Federal Secrets Releases Report  | usatoday.com: JFK files have been released: Here's what they say about ... |
| 6 | centerforpolitics.org: Ten Findings from the Newly-Released JFK Assassination ... | archives.gov: JFK Assassination Bulk Download Files \| National Archives | cbsnews.com: House panel issues new report on JFK assassination files, recommends . | cbsnews.com: House panel issues new report on JFK assassination files ... |
| 7 | harvard.edu: Declassified JFK files provide 'enhanced clarity' on CIA ... | cbsnews.com: House panel issues new report on JFK assassination files, … | usatoday.com: JFK files have been released: Here's what they say about assassination | npr.org: Last of the classified JFK assassination files released |
| 8 | whitehouse.gov: JFK Files | spectrumlocalnews.com: Trump administration release JFK files with no redactions | archives.gov: The President John F. Kennedy Assassination Records Collection |  |
| 9 |  | house.gov: in - oversight.house.gov | aarp.org: New JFK Assassination Files Released - AARP |  |
| 10 |  | justthenews.com: House panel releases report on JFK assassination files | ap.org: Newly released JFK assassination files reveal more about CIA but don't |  |

Capture notes: google: ok via serpapi (cached); bing: ok via serpapi (cached); ddg: ok via serpapi (cached); yahoo: ok via serpapi (cached)

### Smedley Butler War is a Racket business plot  (smedley-butler, History)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | wikipedia.org: Business Plot | wikipedia.org: War Is a Racket - Wikipedia | wikipedia.org: War Is a Racket - Wikipedia | wikipedia.org: War Is a Racket - Wikipedia |
| 2 | wikipedia.org: War Is a Racket | wikipedia.org: Business Plot - Wikipedia | shortform.com: War Is A Racket Book Summary by Smedley D. Butler - Shortform | wikipedia.org: Business Plot - Wikipedia |
| 3 | yesterdaysamerica.com: Smedley Butler and the 1930s Plot to Overthrow ... | popularmechanics.com: The Business Plot: The 1930s Fascist Coup Attempt Against FDR | wikipedia.org: Business Plot - Wikipedia | popularmechanics.com: The Business Plot: The 1930s Fascist Coup Attempt Against FDR |
| 4 | libertarianism.org: Smedley Butler & the “Business Plot,” Part I | shortform.com: War Is A Racket Book Summary by Smedley D. Butler - Shortform | fightingmonarch.com: Smedley Butler and The Business Plot: War Is a Racket | shortform.com: War Is A Racket Book Summary by Smedley D. Butler - Shortform |
| 5 | popularmechanics.com: A Shadowy Group Plotted to Overthrow the President. One ... | fightingmonarch.com: SMEDLEY BUTLER AND THE BUSINESS PLOT: WAR IS A RACKET | popularmechanics.com: The Business Plot: The 1930s Fascist Coup Attempt Against FDR | fightingmonarch.com: SMEDLEY BUTLER AND THE BUSINESS PLOT: WAR IS A RACKET |
| 6 | heritage-history.com: WAR IS A RACKET |  | heritage-history.com: PDF WAR IS A RACKET BY SMEDLEY D. BUTLER - Heritage History | heritage-history.com: WAR IS A RACKET BY SMEDLEY D. BUTLER - Heritage History |
| 7 | reddit.com: TIL about the Business Plot. In 1933 a group of wealthy ... |  | ratical.org: War Is A Racket, by Major General Smedley Butler, 1935 | ratical.org: War Is A Racket, by Major General Smedley Butler, 1935 |
| 8 | arapahoelibraries.org: Antiwar Classics: War is a Racket by Smedley D. Butler |  | wikiwand.com: War Is a Racket - Wikiwand |  |
| 9 | amazon.com: The Plot to Seize the White House: The Shocking True ... |  | fff.org: Smedley Butler and the Racket That Is War - The Future of Freedom ... |  |
| 10 |  |  | archive.org: PDF WAR IS A RACKET - MOST CELEBRATED ANTI-WAR BOOK - Archive.org |  |

Capture notes: google: ok via serpapi (cached); bing: ok via serpapi (cached); ddg: ok via serpapi (cached); yahoo: ok via serpapi (cached)

### CIA 1954 Guatemala coup declassified  (left-ussr-cia-guatemala, Civil liberties)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | cia.gov: CIA and Guatemala Assassination Proposals 1952-1954 | cia.gov: REPORT RE GUATEMALA 1954 COUP - The World Factbook | gwu.edu: CIA and Assassinations: The Guatemala 1954 Documents | cia.gov: REPORT RE GUATEMALA 1954 COUP - The World Factbook |
| 2 | gwu.edu: CIA and Assassinations: The Guatemala 1954 Documents | gwu.edu: CIA and Assassinations: The Guatemala 1954 Documents | cia.gov: PDF REPORT RE GUATEMALA 1954 COUP - The World Factbook | gwu.edu: CIA and Assassinations: The Guatemala 1954 Documents |
| 3 | cia.gov: Guatemala \| CIA FOIA (foia.cia.gov) | cia.gov: MEMO RE GUATEMALA 1954 COUP \| CIA FOIA (foia.cia.gov) | cia.gov: MEMO RE GUATEMALA 1954 COUP \| CIA FOIA (foia.cia.gov) | cia.gov: (ESTIMATED PUB DATE) CIA AND GUATEMALA ASSASSINATION ... |
| 4 | wikipedia.org: 1954 Guatemalan coup d'état | wikipedia.org: 1954 Guatemalan coup d'état - Wikipedia | wikipedia.org: 1954 Guatemalan coup d'état - Wikipedia | youtube.com: Guatemala 1954: The CIA's Perfect Coup \| CIA Declassified ... |
| 5 | zinnedproject.org: Elected Guatemalan Leader Overthrown in CIA-Backed Coup | britannica.com: How did the CIA take covert action in Guatemala in 1954? | youtube.com: Guatemala 1954: The CIA's Perfect Coup \| CIA Declassified \| Free ... | wikipedia.org: 1954 Guatemalan coup d'état - Wikipedia |
| 6 | state.gov: FRUS 1952–1954, Guatemala | state.gov: Historical Documents - Office of the Historian | britannica.com: How did the CIA take covert action in Guatemala in 1954? | britannica.com: How did the CIA take covert action in Guatemala in 1954? |
| 7 | cia.gov: (ESTIMATED PUB DATE) OPERATION PBSUCCESS | declassifieduk.org: How Britain helped cover up a US-sponsored coup in Guatemala | archive.org: PDF Secret History: The CIA's Classified Account of Its Operations in  | declassifieduk.org: How Britain helped cover up a US-sponsored coup in Guatemala |
| 8 | libguides.com: Digital National Security Archive (DNSA): Death Squads ... | archive.org: Guatemala Coup CIA Files : CIA : Free Download, Borrow, and … | state.gov: Historical Documents - Office of the Historian |  |
| 9 |  | archive.org: List of Previously Released Guatemala Coup CIA Documents | youtube.com: The CIA's Redacted List: The 1954 Guatemala Coup - YouTube |  |
| 10 |  |  | declassifieduk.org: How Britain helped cover up a US-sponsored coup in Guatemala |  |

Capture notes: google: ok via serpapi (cached); bing: ok via serpapi (cached); ddg: ok via serpapi (cached); yahoo: ok via serpapi (cached)

### banned books list  (banned-books, Censorship)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | barnesandnoble.com: Challenged & Banned Books List | ala.org: Banned & Challenged Books \| Banned Books - American Library … | ala.org: Banned & Challenged Books \| Banned Books - American Library Associati | ala.org: Banned & Challenged Books \| Banned Books |
| 2 | ala.org: Banned & Challenged Books | pen.org: Banned Books List 2026 - PEN America | pen.org: Banned Books List 2026 - PEN America | pen.org: Banned Books List 2026 - PEN America |
| 3 | goodreads.com: Banned Book Lists | banned-books.org: Full List of 36,687 Banned Books — Search & Filter \| Banned Books | banned-books.org: Full List of 36,687 Banned Books — Search & Filter \| Banned Books | rd.com: The 50 Most Banned Books in America: How Many Have You Read? |
| 4 | colorado.gov: banned books | rd.com: The 50 Most Banned Books in America: How Many Have You Read? | rd.com: The 50 Most Banned Books in America: How Many Have You Read? | banned-books.org: Full List of 36,687 Banned Books — Search & Filter \| Banned Books |
| 5 | pen.org: Book Bans | barnesandnoble.com: Challenged & Banned Books List - Barnes & Noble | barnesandnoble.com: Challenged & Banned Books List \| Barnes & Noble® | barnesandnoble.com: Challenged & Banned Books List \| Barnes & Noble® |
| 6 | coastal.edu: Banned Books Week: Classics |  | wikipedia.org: List of books banned by governments - Wikipedia | wikipedia.org: List of books banned by governments - Wikipedia |
| 7 | libguides.com: Banned Books: Top 100 Most Frequently Challenged Books |  | bookshop.org: Banned and Challenged Books (UPDATED 2026) - Bookshop.org | banned-books.org: Banned books in the United States (USA) – full list and ... |
| 8 | vonnegutlibrary.org: Banned Books Master List |  | wikipedia.org: List of most commonly challenged books in the United States |  |
| 9 |  |  | banned-books.org: Banned books in the United States (USA) - full list and history |  |
| 10 |  |  | pbs.org: Here are the 100 most banned and challenged books of the decade |  |

Capture notes: google: ok via serpapi (cached); bing: ok via serpapi (cached); ddg: ok via serpapi (cached); yahoo: ok via serpapi (cached)

### union organizing fired Amazon Starbucks NLRB  (left-union, Civil liberties)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | epi.org: Corporate union busting in plain sight: How Amazon ... | lrionline.com: Fifth Circuit Faults NLRB in Starbucks Union-Firing Case | lrionline.com: Fifth Circuit Faults NLRB in Starbucks Union-Firing Case | justia.com: Starbucks v. NLRB, No. 24-60500 (5th Cir. 2026) :: Justia |
| 2 | npr.org: Amazon, Starbucks worker unions are in limbo, even as ... | npr.org: How the Starbucks case at the Supreme Court could affect unions ... | justia.com: Starbucks v. NLRB, No. 24-60500 (5th Cir. 2026) :: Justia | lrionline.com: Fifth Circuit Faults NLRB in Starbucks Union-Firing Case |
| 3 | reuters.com: US Supreme Court backs Starbucks over fired pro-union ... | justia.com: Starbucks v. NLRB, No. 24-60500 (5th Cir. 2026) :: Justia | justia.com: Starbucks v. NLRB, No. 24-60649 (5th Cir. 2026) :: Justia | nlrb.gov: Starbucks Corporation - National Labor Relations Board |
| 4 | nlrb.gov: NLRB Region-15 Wins Injunction Requiring Starbucks to ... | reuters.com: Starbucks anti-unionization case brought by NLRB narrowed by US … | npr.org: How the Starbucks case at the Supreme Court could affect unions ... | npr.org: How the Starbucks case at the Supreme Court could affect ... |
| 5 | shrm.org: Starbucks Illegally Fired Union Organizer, NLRB Finds | shrm.org: Starbucks Illegally Fired Union Organizer, NLRB Finds - SHRM | hcamag.com: Court slams Starbucks for firing union leader, limits damages payout | epi.org: Corporate union busting in plain sight: How Amazon, Starbucks ... |
| 6 | facebook.com: The NLRB was left without a quorum for 345 days. Cases ... |  | verdict.news: 5th Circuit Vacates, Remands NLRB Starbucks Firing Ruling | justia.com: Starbucks Corporation v. NLRB, No. 24-1890 (8th Cir. 2025 ... |
| 7 | courthousenews.com: Starbucks defends union organizer's firing before Fifth Circuit |  | nlrb.gov: Starbucks Corporation - National Labor Relations Board | shrm.org: Starbucks Illegally Fired Union Organizer, NLRB Finds - SHRM |
| 8 | justia.com: Starbucks Corporation v. NLRB, No. 24-1890 (8th Cir. 2025) |  | nlrb.gov: NLRB Region-15 Wins Injunction Requiring Starbucks to Rehire Seven ... |  |
| 9 | nytimes.com: NLRB Finds Merit in Union Accusations Against Amazon ... |  | shrm.org: Starbucks Illegally Fired Union Organizer, NLRB Finds - SHRM |  |
| 10 |  |  | reuters.com: Starbucks anti-unionization case brought by NLRB narrowed by US appeal |  |

Capture notes: google: ok via serpapi (cached); bing: ok via serpapi (cached); ddg: ok via serpapi (cached); yahoo: ok via serpapi (cached)

### police misconduct database qualified immunity  (left-police, Civil liberties)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | naacpldf.org: What is Qualified Immunity? FAQ and Impact | pascosheriff.com: Home - Pasco Sheriff's Office *(degraded)* | wikipedia.org: Qualified immunity - Wikipedia | wikipedia.org: Qualified immunity - Wikipedia |
| 2 | ncsl.org: Summary Qualified Immunity | wikipedia.org: Police - Wikipedia | congress.gov: PDF Policing the Police: Qualified Immunity and Considerations for Con | congress.gov: Policing the Police: Qualified Immunity and Considerations ... |
| 3 | sagepub.com: Qualified immunity, police misconduct and black lives matter | britannica.com: Police \| Definition, History, Organizations, & Facts \| Britannica | policemisconductlitigation.com: police misconduct litigation - a qualified immunity outline | sagepub.com: An absolute shield: Qualified immunity, police misconduct and ... |
| 4 | policinginstitute.org: Qualified Immunity and Accountability in Policing | pascosheriff.com: Contact - Pasco Sheriff's Office | sagepub.com: An absolute shield: Qualified immunity, police misconduct and black .. | congress.gov: Policing the Police: Qualified Immunity and Considerations ... |
| 5 | eji.org: Qualified Immunity | fox13news.com: Pasco County - FOX 13 Tampa Bay | congress.gov: Policing the Police: Qualified Immunity and Considerations for Congres | eji.org: Qualified Immunity - Equal Justice Initiative |
| 6 | everytownresearch.org: Which states limit qualified immunity for police officers? | wikipedia.org: Pasco County Sheriff's Office - Wikipedia | naacpldf.org: How Police Use Qualified Immunity to Get Away with Misconduct and Viol | journalistsresource.org: 4 studies on qualified immunity, which can shield police from ... |
| 7 | centerforjusticeresearch.org: Police Misconduct and Qualified Immunity: Reimagining ' ... | recentlybooked.com: Pasco County Arrests & Mugshots \| Florida - Recently Booked | sagepub.com: An absolute shield: Qualified immunity, police misconduct and black .. | govfacts.org: Qualified Immunity, Explained \| GovFacts |
| 8 | congress.gov: qualified immunity in Section 1983 | greaterpasco.com: Pasco County Sheriff's Office \| SHERIFF'S OFFICE | eji.org: Qualified Immunity - Equal Justice Initiative |  |
| 9 | innocenceproject.org: What You Need to Know about Qualified Immunity | patch.com: Pasco Sheriff's Website Lets You Map Central Pasco Crime | centerforjusticeresearch.org: National Police Misconduct Database - Center for Justice Research |  |
| 10 |  | miami.gov: Police Department - Miami | ij.org: Massive New Study Reveals That Qualified Immunity Is About More Than . |  |

Capture notes: google: ok via serpapi (cached); bing: degraded via serpapi (low query-term match (0.200 < 0.25)) (cached); ddg: ok via serpapi (cached); yahoo: ok via serpapi (cached)

### Assange Snowden leaked documents Wikileaks  (assange-snowden, Surveillance)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | wikipedia.org: Snowden disclosures | cbsnews.com: CBS Colorado \| Local Breaking News, Sports, Weather & Videos *(degraded)* | justice.gov: Office of Public Affairs \| WikiLeaks Founder Pleads Guilty and Is ... | justice.gov: Office of Public Affairs \| WikiLeaks Founder Pleads Guilty ... |
| 2 | slashgear.com: Snowden Leaked Docs Outline Surveillance On WikiLeaks | cbsnews.com: Colorado Democrats introduce bill to legalize prostitution - CBS News | britannica.com: WikiLeaks \| Founder, Julian Assange, Scandal, Whistleblower, Chelsea  | britannica.com: WikiLeaks \| Founder, Julian Assange, Scandal, Whistleblower ... |
| 3 | justice.gov: WikiLeaks Founder Charged in Superseding Indictment | cbsnews.com: Colorado's Attorney General prepares for legal battle over ... - CBS N | usatoday.com: Julian Assange: Six of WikiLeaks' most memorable revelations | shortform.com: How Wikileaks Helped Snowden Avoid Extradition - Shortform |
| 4 | wikileaks.org: Statement by Edward Snowden to human rights groups at ... | cbsnews.com: Containment efforts gaining ground in multiple Colorado wildfires | theguardian.com: NSA files decoded: Edward Snowden's surveillance revelations explained | wikipedia.org: Julian Assange - Wikipedia |
| 5 | bbc.com: NSA leaks: Wikileaks' Assange asylum bid for Snowden | cbsnews.com: One of Colorado's most infamous convicted killers back in ... - CBS Ne | rsf.org: Leaked documents show how US authorities hounded WikiLeaks | wikipedia.org: Edward Snowden - Wikipedia |
| 6 | britannica.com: WikiLeaks \| Founder, Julian Assange, Scandal ... | cbsnews.com: Colorado funeral home owner who pleaded guilty to corpse abuse ... | ibtimes.com: Famous Whistleblowers: Julian Assange, Daniel Ellsberg And Others Who  | usatoday.com: Julian Assange: Six of WikiLeaks' most memorable revelations |
| 7 | theintercept.com: Snowden Documents Reveal Covert Surveillance and ... | cbsnews.com: Venezuelan gang activity confirmed by Aurora officials after ... - CBS | shortform.com: How Wikileaks Helped Snowden Avoid Extradition - Shortform | rsf.org: Leaked documents show how US authorities hounded WikiLeaks |
| 8 | wikileaks.org: WikiLeaks Statement On Edward Snowden's Exit From ... | cbsnews.com: Colorado area weather and First Alert Weather forecasts - CBS News | businessinsider.com: Edward Snowden and WikiLeaks - Business Insider |  |
| 9 |  | cbsnews.com: Semi-truck driver in deadly Colorado crash on I-70 seeks parole - CBS  | sagepub.com: Whistleblowing or leaking? Public opinion toward Assange, Manning, and |  |
| 10 |  | cbsnews.com: Evacuations lifted, Highway 160 reopened in Pagosa Springs after ... | bbc.co.uk: Wikileaks: Document dumps that shook the world - BBC News |  |

Capture notes: google: ok via serpapi (cached); bing: degraded via serpapi (low query-term match (0.000 < 0.25)) (cached); ddg: ok via serpapi (cached); yahoo: ok via serpapi (cached)

### Bitcoin CBDC central bank digital currency surveillance  (cbdc, Finance)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | congress.gov: Central Bank Digital Currencies | wikipedia.org: Central bank digital currency - Wikipedia | brookings.edu: What is a central bank digital currency (CBDC), and why can ... - Broo | investopedia.com: Understanding Central Bank Digital Currencies (CBDCs): A ... |
| 2 | senate.gov: Sen. Cruz Introduces Bill to Block Federal Reserve from ... | bitcoin.com: What Is a CBDC? Central Bank Digital Currency Explained | investopedia.com: Understanding Central Bank Digital Currencies (CBDCs): A ... - Investo | brookings.edu: What is a central bank digital currency (CBDC ... - Brookings |
| 3 | house.gov: Majority Whip Tom Emmer's Flagship Legislation, the Anti ... | brookings.edu: What is a central bank digital currency (CBDC), and why can | wikipedia.org: Central bank digital currency - Wikipedia | wikipedia.org: Central bank digital currency - Wikipedia |
| 4 | federalreserve.gov: Security Considerations for a Central Bank Digital Currency | sciencedirect.com: Central bank digital currencies: A critical review | sciencedirect.com: Central bank digital currencies: A critical review | bitcoin.com: What Is a CBDC? Central Bank Digital Currency Explained |
| 5 | hsdl.org: Central Bank Digital Currencies [Updated July 15, 2026] | investopedia.com: Understanding Central Bank Digital Currencies (CBDCs): A | bitcoin.com: What Is a CBDC? Central Bank Digital Currency Explained - Bitcoin.com | sciencedirect.com: Central bank digital currencies: A critical review |
| 6 | ufl.edu: Privacy Implications of Central Bank Digital Currencies | federalreserve.gov: Central Bank Digital Currency (CBDC) - Federal Reserve … | sciencedirect.com: Central bank digital currencies: What is known and yet to be known ... | mdpi.com: Cryptocurrencies and Central Bank Digital Currencies in ... |
| 7 | atlanticcouncil.org: Central Bank Digital Currency Tracker | sciencedirect.com: Central bank digital currencies: What is known and yet to be known ... | rusi.org: Down the Rabbit Hole: Central Bank Digital Conspiracies | atlanticcouncil.org: Central Bank Digital Currency Tracker - Atlantic Council |
| 8 | congress.gov: H.R.1122 - 118th Congress (2023-2024): CBDC Anti- ... | springer.com: Central Bank Digital Currencies (CBDCs): Exploring Characteristics ... | federalreserve.gov: Central Bank Digital Currency (CBDC) - Federal Reserve Board |  |
| 9 | cato.org: CBDC vs. Crypto: What's the Difference? | sagepub.com: Bitcoins and Central Bank Digital Currency in a Simple Real Business . | imf.org: Central Bank Digital Currency: Further Navigating Challenges and ... - |  |
| 10 |  | imf.org: Central Bank Digital Currency: Further Navigating Challenges and ... - | bis.org: PDF Central bank digital currencies: |  |

Capture notes: google: ok via serpapi (cached); bing: ok via serpapi (cached); ddg: ok via serpapi (cached); yahoo: ok via serpapi (cached)

### fluoride IQ children study  (fluoride-iq, Health)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | jamanetwork.com: Fluoride Exposure and Children's IQ Scores | oravim.com: Fluoride Guide: Benefits, Safety and Daily Use | jamanetwork.com: Fluoride Exposure and Children's IQ Scores - JAMA Network | jamanetwork.com: Fluoride Exposure and Children’s IQ Scores: A Systematic ... |
| 2 | nih.gov: Fluoride Exposure: Neurodevelopment and Cognition | wikipedia.org: Fluoride - Wikipedia | nih.gov: Fluoride Exposure: Neurodevelopment and Cognition | nih.gov: Fluoride Exposure: Neurodevelopment and Cognition |
| 3 | npr.org: Fluoride and IQ | clevelandclinic.org: Fluoride: Uses, Benefits & Side Effects - Cleveland Clinic | nih.gov: Effect of fluoridated water on intelligence in 10-12-year-old school . | nih.gov: Effect of fluoridated water on intelligence in 10-12-year-old ... |
| 4 | nih.gov: Fluoride Exposure and Children's IQ Scores | britannica.com: Fluoride \| Definition, Uses, Sources, Biological Effects, Tooth Decay | sciencedirect.com: Fluoride exposure and cognitive neurodevelopment: Systematic review an | sciencedirect.com: Fluoride exposure and cognitive neurodevelopment: Systematic ... |
| 5 | ada.org: New study finds US fluoride exposure linked to better ... | medicalnewstoday.com: Fluoride: Risks, uses, and side effects - Medical News Today | nih.gov: NTP monograph on the state of the science concerning fluoride exposure | nih.gov: Fluoride exposure and cognitive neurodevelopment: Systematic ... |
| 6 | ilikemyteeth.org: Does Fluoride Lower IQ Scores? | nih.gov: Fluoride \| NIDCR | science.org: Childhood fluoride exposure and cognition across the life course | science.org: Childhood fluoride exposure and cognition across the life ... |
| 7 | science.org: Childhood fluoride exposure and cognition across the life ... | yale.edu: Fluoride's Impact on Health\| Yale School of Public Health | nih.gov: PDF NTP Monograph: State of the Science Concerning Fluoride Exposure a | nih.gov: NTP monograph on the state of the science concerning fluoride ... |
| 8 | harvard.edu: Impact of fluoride on neurological development in children | healthline.com: What Is Fluoride? Uses, Benefits, Side Effects, and Safety | cnn.com: Children exposed to higher fluoride levels have lower IQs, a ... - CNN |  |
| 9 | sciencedirect.com: Association between low fluoride exposure and children's ... | cdc.gov: About Fluoride \| Oral Health \| CDC | iqmetrics.org: Does Fluoride Lower IQ? What the Studies Show \| IQ Metrics |  |
| 10 |  | wikipedia.org: Fluorine - Wikipedia | harvard.edu: Impact of fluoride on neurological development in children |  |

Capture notes: google: ok via serpapi (cached); bing: ok via serpapi (cached); ddg: ok via serpapi (cached); yahoo: ok via serpapi (cached)

### medical error deaths leading cause rank before and after COVID  (r9-medical-errors, Health)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | nih.gov: Errors in Health Care: A Leading Cause of Death and Injury | nih.gov: Leading Causes of Death in the US, 2019–2023 - PMC | nih.gov: Leading Causes of Death in the US, 2019-2023 - PMC | nih.gov: Leading Causes of Death in the US, 2019–2023 - PMC |
| 2 | jhu.edu: Johns Hopkins study suggests medical errors are third ... | cdc.gov: Mortality in the United States — Provisional Data, 2023 | cdc.gov: Mortality in the United States — Provisional Data, 2023 | cdc.gov: Mortality in the United States — Provisional Data, 2023 |
| 3 | healthjournalism.org: 'Medical errors are the third leading cause of death' and ... | healthjournalism.org: ‘Medical errors are the third leading cause of death’ and other ... | healthjournalism.org: 'Medical errors are the third leading cause of death' and other ... | nih.gov: Recent mortality rates due to complications of medical and ... |
| 4 | jamanetwork.com: The Leading Causes of Death in the US for 2020 | nih.gov: Recent mortality rates due to complications of medical and surgical .. | nih.gov: Recent mortality rates due to complications of medical and surgical .. | healthjournalism.org: ‘Medical errors are the third leading cause of death’ and ... |
| 5 | ahrq.gov: Medical error—the third leading cause of death in the US. | cdc.gov: FastStats - Leading Causes of Death | cdc.gov: FastStats - Leading Causes of Death | cdc.gov: FastStats - Leading Causes of Death - Centers for Disease ... |
| 6 | facebook.com: COVID-19 may have surpassed medical errors as the 3rd ... | nih.gov: Mortality trends in the United States in recent years including ... | hopkinsmedicine.org: Report Highlights Public Health Impact of Serious Harms From Diagnosti | nih.gov: Mortality trends in the United States in recent years ... |
| 7 | mcgill.ca: Medical Error Is Not the Third Leading Cause of Death | hopkinsmedicine.org: A Better Measure of Medical Error - Johns Hopkins Medicine | hopkinsmedicine.org: A Better Measure of Medical Error - Johns Hopkins Medicine | cdc.gov: WISQARS Leading Causes of Death Visualization Tool |
| 8 | nih.gov: Your Health Care May Kill You: Medical Errors | hopkinsmedicine.org: Report Highlights Public Health Impact of Serious Harms From … | fortune.com: We could cut 180,000 preventable hospital deaths a year. Here ... - Fo |  |
| 9 | puffnstuff.com.au: No, medical errors aren't 3rd top cause of US deaths | fortune.com: We could cut 180,000 preventable hospital deaths a year. Here | theglobalstatistics.com: Medical Error Statistics in US 2026 \| Deaths, Causes & Key Patient .. |  |
| 10 |  | jamanetwork.com: Leading Causes of Death in the US, 2019-2023 - JAMA Network | nih.gov: Excess US Deaths Before, During, and After the COVID-19 Pandemic |  |

Capture notes: google: ok via serpapi (cached); bing: ok via serpapi (cached); ddg: ok via serpapi (cached); yahoo: ok via serpapi (cached)

### DMSO  (r9-dmso, Health)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | nih.gov: Dimethyl Sulfoxide: History, Chemistry, and Clinical ... - PMC | webmd.com: DMSO: Uses and Risks - WebMD | webmd.com: DMSO: Uses and Risks - WebMD | webmd.com: DMSO: Uses and Risks - WebMD |
| 2 | webmd.com: DMSO: Uses and Risks | healthline.com: DMSO (Dimethyl Sulfoxide): Uses, Benefits, Risks, and More | webmd.com: Dimethyl Sulfoxide - Uses, Side Effects, and More - WebMD | healthline.com: DMSO (Dimethyl Sulfoxide): Uses, Benefits, Risks, and More |
| 3 | healthline.com: DMSO (Dimethyl Sulfoxide): Uses, Benefits, Risks, and More | webmd.com: Dimethyl Sulfoxide - Uses, Side Effects, and More - WebMD | healthline.com: DMSO (Dimethyl Sulfoxide): Uses, Benefits, Risks, and More | webmd.com: Dimethyl Sulfoxide - Uses, Side Effects, and More - WebMD |
| 4 | wikipedia.org: Dimethyl sulfoxide | wikipedia.org: Dimethyl sulfoxide - Wikipedia | health.com: What Does DMSO Do for Pain and Inflammation? - Health | wikipedia.org: Dimethyl sulfoxide - Wikipedia |
| 5 | mcgill.ca: DMSO Is Not a Cure-All. But the FDA's Panic Over It Birthed ... | health.com: What Does DMSO Do for Pain and Inflammation? - Health | onedaymd.com: DMSO: What It Actually Does, What the Evidence Shows, and How to Use I | health.com: What Does DMSO Do for Pain and Inflammation? - Health |
| 6 | amazon.com: 2X DMSO 99.9% Pharma grade ingredients | onedaymd.com: DMSO: What It Actually Does, What the Evidence Shows, and How to … | wikipedia.org: Dimethyl sulfoxide - Wikipedia | rxlist.com: Dmso (dimethylsulfoxide): Health Benefits, Side Effects, Uses ... |
| 7 | nih.gov: Dimethyl Sulfoxide \| (CH3)2SO \| CID 679 - PubChem |  | dmsostore.com: DMSO Store - Buy Dimethyl Sulfoxide Online \| Fast Shipping | sigmaaldrich.com: Dimethyl sulfoxide \| Sigma-Aldrich |
| 8 |  |  | midwesterndoctor.com: How DMSO Heals the Brain and Transforms Neurology |  |
| 9 |  |  | sigmaaldrich.com: Dimethyl sulfoxide \| Sigma-Aldrich |  |
| 10 |  |  | mayoclinic.org: Dimethyl sulfoxide (intravesical route) - Side effects & dosage |  |

Capture notes: google: ok via serpapi (cached); bing: ok via serpapi (cached); ddg: ok via serpapi (cached); yahoo: ok via serpapi (cached)

### VICP vaccine injury compensation payouts  (vicp, Vaccines)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | hrsa.gov: Vaccine Injury Compensation Data | hrsa.gov: Vaccine Injury Compensation Data \| HRSA | vaccinedatanavigator.org: Vaccine Injury Compensation Statistics: VICP Payouts & CICP Data | hrsa.gov: Vaccine Injury Compensation Data \| HRSA |
| 2 | immunize.org: Vaccine Injury Compensation Programs | hrsa.gov: National Vaccine Injury Compensation Program \| HRSA | hrsa.gov: Vaccine Injury Compensation Data \| HRSA | hrsa.gov: National Vaccine Injury Compensation Program \| HRSA |
| 3 | kff.org: Federal Vaccine Injury Compensation Programs | vaccinedatanavigator.org: Vaccine Injury Compensation Statistics: VICP Payouts & CICP Data | hrsa.gov: National Vaccine Injury Compensation Program \| HRSA | vaccinedatanavigator.org: Vaccine Injury Compensation Statistics: VICP Payouts & CICP Data |
| 4 | hrsa.gov: National Vaccine Injury Compensation Program | vaccinedatanavigator.org: Vaccine Injury Compensation Program (VICP) Table, Payout Data & CICP | lawclaimant.com: Vaccine Injury Compensation 2026: VICP Claims and Payouts | vaccinedatanavigator.org: Vaccine Injury Compensation Program (VICP) Table, Payout Data ... |
| 5 | mctlaw.com: Vaccine Injury Payouts in the NVICP | lawclaimant.com: Vaccine Injury Compensation 2026: VICP Claims and Payouts | vaccinedatanavigator.org: Vaccine Injury Compensation Program (VICP) Table, Payout Data & CICP | lawcompensate.com: Vaccine Injury Compensation 2026: Claims, Lawsuits, and Payouts |
| 6 | wikipedia.org: National Vaccine Injury Compensation Program | lawcompensate.com: Vaccine Injury Compensation 2026: Claims, Lawsuits, and Payouts | lawcompensate.com: Vaccine Injury Compensation 2026: Claims, Lawsuits, and Payouts | lawclaimant.com: Vaccine Injury Compensation 2026: VICP Claims and Payouts |
| 7 | vipbar.org: VICP Frequently Asked Questions - VIP Bar Association | myvaccinelawyer.com: Vaccine Injury Compensation: VICP Eligibility & Payouts | myvaccinelawyer.com: Vaccine Injury Compensation: VICP Eligibility & Payouts | vicp-registry.org: VICP Statistics: 9,295 Compensated Cases, $1.19B Paid Since ... |
| 8 | aap.org: Vaccine Injury Compensation \| Red Book | vicp-registry.org: VICP Statistics: 9,295 Compensated Cases, $1.19B Paid Since 1988 | vicp-registry.org: VICP Statistics: 9,295 Compensated Cases, $1.19B Paid Since 1988 \| VI |  |
| 9 |  | knutsoncasey.com: Largest Vaccine Payouts in the U.S. \| Knutson + Casey | lawclaimcorner.com: Vaccine Injury Compensation 2026: VICP vs CICP Guide |  |
| 10 |  | kff.org: Federal Vaccine Injury Compensation Programs: Overview and ... - KFF | vaccinationfacts.com: VICP Statistics & Data \| Vaccine Injury Compensation Program ... |  |

Capture notes: google: ok via serpapi (cached); bing: ok via serpapi (cached); ddg: ok via serpapi (cached); yahoo: ok via serpapi (cached)

### myocarditis mRNA vaccine young men  (myocarditis, Vaccines)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | nih.gov: COVID‐19 vaccine induced myocarditis in young males - PMC | mayoclinic.org: Myocarditis - Symptoms and causes - Mayo Clinic | wiley.com: COVID‐19 vaccine induced myocarditis in young males: A systematic ... | wiley.com: COVID‐19 vaccine induced myocarditis in young males: A ... |
| 2 | stanford.edu: Stanford Medicine study shows why mRNA COVID-19 ... | webmd.com: Myocarditis: Causes, Symptoms, Diagnosis, & Treatment - WebMD | stanford.edu: Stanford Medicine study shows why mRNA COVID-19 vaccine can cause ... | nih.gov: Myocarditis following COVID‐19 vaccine: incidence ... |
| 3 | pfizer.com: Pfizer Shares Available Analyses of Myocarditis and ... | clevelandclinic.org: Myocarditis: Types, Symptoms & Causes - Cleveland Clinic | umn.edu: Myocarditis after mRNA COVID vaccine risk real, but rare in young men | stanford.edu: Stanford Medicine study shows why mRNA COVID-19 vaccine can ... |
| 4 | heart.org: Myocarditis from COVID-19 booster rare, but risk highest ... | wikipedia.org: Myocarditis - Wikipedia | nih.gov: Myocarditis following COVID‐19 vaccine: incidence, presentation ... | umn.edu: Myocarditis after mRNA COVID vaccine risk real, but rare in ... |
| 5 | umn.edu: mRNA COVID vaccine linked to lower risk of myocarditis in ... | bhf.org.uk: Myocarditis - causes, symptoms and treatment - BHF | mayoclinic.org: Reported cases of myocarditis in younger men following COVID-19 ... | mayoclinic.org: Reported cases of myocarditis in younger men following COVID ... |
| 6 | nih.gov: Two Cases of Acute Myocarditis in Young Male Adults After ... | mayoclinic.org: Myocarditis - Diagnosis and treatment - Mayo Clinic | oup.com: Age- and sex-stratified risks of myocarditis and pericarditis ... | oup.com: Age- and sex-stratified risks of myocarditis and pericarditis ... |
| 7 | bhf.org.uk: Myocarditis and Covid-19 vaccines | harvard.edu: Myocarditis - Harvard Health | heart.org: Myocarditis from COVID-19 booster rare, but risk highest among teen .. | cdc.gov: Myocarditis and Pericarditis After mRNA COVID-19 Vaccination |
| 8 | cdc.gov: Assessment of Risk for Sudden Cardiac Death Among... | nih.gov: Myocarditis: Etiology, Pathogenesis, and Their Implications ... | cdc.gov: Myocarditis and Pericarditis After mRNA COVID-19 Vaccination |  |
| 9 |  | ama-assn.org: What doctors want patients to know about myocarditis | cdc.gov: Use of mRNA COVID-19 Vaccine After Reports of Myocarditis Among Vaccin |  |
| 10 |  | hopkinsmedicine.org: Myocarditis - Johns Hopkins Medicine | umn.edu: Risk of myocarditis after COVID vaccine low but highest in young men |  |

Capture notes: google: ok via serpapi (cached); bing: ok via serpapi (cached); ddg: ok via serpapi (cached); yahoo: ok via serpapi (cached)

### Nord Stream pipeline sabotage who did it  (nord-stream, Geopolitics)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | wikipedia.org: Nord Stream pipelines sabotage | nordvpn.com: The best VPN service online for free, open internet \| NordVPN | wikipedia.org: Nord Stream pipelines sabotage - Wikipedia | wikipedia.org: Nord Stream pipelines sabotage - Wikipedia |
| 2 | bbc.com: Germany puts Ukrainian on trial accused of blowing up ... | rarediseases.org: National Organization for Rare Disorders \| NORD | kyivindependent.com: Who sabotaged Nord Stream? 3 years on, investigations offer more ... | reuters.com: Nord Stream gas 'sabotage': who's being blamed and why? |
| 3 | securitycouncilreport.org: The Nord Stream Incident: Open Briefing : What's In Blue | nord.com: NORD: Speed Reducers, Gear Motors, AC Vector Drives \| NORD | meduza.io: Who blew up Nord Stream? For his new book, WSJ correspondent Bojan ... | theguardian.com: Ukrainian soldier led team of divers sent to blow up Nord ... |
| 4 | theguardian.com: Ukrainian team blew up Nord Stream pipeline, claims report | nordvpn.com: Free VPN download — install and get started with the VPN app | theguardian.com: Ukrainian soldier led team of divers sent to blow up Nord Stream gas . | kyivindependent.com: Who sabotaged Nord Stream? 3 years on, investigations offer ... |
| 5 | dw.com: Nord Stream blast ordered by Ukraine, say German ... | nordaccount.com: Login - Nord Account | cnn.com: Nord Stream sabotage trial is getting underway. Here's a refresher \|  | carnegieendowment.org: Shock and Awe: Who Attacked the Nord Stream Pipelines? |
| 6 | wsj.com: The Real Story of the Nord Stream Pipeline Sabotage | nordstrom.com: Nordstrom Online & in Store: Shoes, Jewelry, Clothing, Makeup, Dresses | theguardian.com: German prosecutors accuse Kyiv of ordering 2022 Nord Stream sabotage | meduza.io: Who blew up Nord Stream? For his new book, WSJ ... - Meduza |
| 7 | youtube.com: Did the CIA blow up the Nord Stream pipelines, or was it ... | nord.com: NORD Gear USA - Charlotte, NC \| NORD | reuters.com: Nord Stream gas 'sabotage': who's being blamed and why? | mediaite.com: Wall Street Journal Scoop Finally Reveals Who Blew Up Nord ... |
| 8 | pbs.org: Polish court blocks extradition and frees Ukrainian ... | nordsecurity.com: Digital security and privacy for everyone \| Nord Security | politico.eu: Germany indicts Ukrainian over Nord Stream sabotage, alleges Kyiv |  |
| 9 |  | nordkeyboards.com: Nord Keyboards \| Nord | jeffsachs.org: Who really blew up the Nord Stream 2 pipeline? - Jeffrey D. Sachs |  |
| 10 |  | nordsecurity.com: About us \| Nord Security | yahoo.com: Who sabotaged Nord Stream? 3 years on, investigations offer ... - Yaho |  |

Capture notes: google: ok via serpapi (cached); bing: ok via serpapi (cached); ddg: ok via serpapi (cached); yahoo: ok via serpapi (cached)

### Nakba Palestinian displacement 1948 documents  (palestine-nakba, Israel/Palestine)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | palestine-studies.org: An Indicative Archive: Salvaging Nakba Documents | palestine-studies.org: An Indicative Archive: Salvaging Nakba Documents | libguides.com: Al-Nakba: 1948 Palestinian Exodus: Library Resources | libguides.com: Palestinians - Forced Migration - Al-Nakba: 1948 Palestinian ... |
| 2 | un.org: About the Nakba \| The Question of Palestine | libguides.com: Palestinians - Forced Migration - Al-Nakba: 1948 Palestinian Exodus .. | nad.ps: PDF Nakba 1948 | libguides.com: Al-Nakba: 1948 Palestinian Exodus: Library Resources |
| 3 | middleeasteye.net: 'Everyone was killed': Documents shine light on ' ... | nad.ps: NAKBA 1948 | libguides.com: Palestinians - Forced Migration - Al-Nakba: 1948 Palestinian Exodus .. | wikipedia.org: 1948 Palestinian expulsion and flight - Wikipedia |
| 4 | brown.edu: Palestinian Studies: Archives and primary sources | libguides.com: Al-Nakba: 1948 Palestinian Exodus: Library Resources | palestine-studies.org: An Indicative Archive: Salvaging Nakba Documents | palestine-studies.org: An Indicative Archive: Salvaging Nakba Documents |
| 5 | wikipedia.org: 1948 Palestinian expulsion and flight | nakba-archive.org: Nakba Archive \| أرشيف النكبة | nakba-archive.org: Nakba Archive \| أرشيف النكبة | wikipedia.org: Nakba - Wikipedia |
| 6 | columbia.edu: The 1948 Ethnic Cleansing of Palestine by Ilan Pappé | ncheteach.org: Palestinian Displacement and Resistance: The Nakba of 1948 … | wikipedia.org: 1948 Palestinian expulsion and flight - Wikipedia | umass.edu: Nakba (1948) - Researching Palestine - LibGuides at ... - UMass |
| 7 | badil.org: From the 1948 Nakba to the 1967 Naksa | springer.com: The Nakba—Flight and Expulsion of the Palestinians in 1948 | wikipedia.org: Nakba - Wikipedia | nakba-archive.org: Nakba Archive \| أرشيف النكبة |
| 8 | imeu.org: Quick Facts: The Palestinian Nakba (Catastrophe) | palestine-studies.org: Nakba 1948: Classic Studies of the Nakba - Institute for Palestine Stu | umass.edu: Nakba (1948) - Researching Palestine - LibGuides at University of ... |  |
| 9 | libguides.com: Al-Nakba: 1948 Palestinian Exodus: Primary Documents | wikipedia.org: 1948 Palestinian expulsion and flight - Wikipedia | jstor.org: Selected Documents on the 1948 Palestine War - JSTOR |  |
| 10 |  | jstor.org: THE NAKBA AS SETTLER COLONIAL CATASTROPHE: … | ncheteach.org: PDF Palestinian Displacement and Resistance: The Nakba of 1948 Continu |  |

Capture notes: google: ok via serpapi (cached); bing: ok via serpapi (cached); ddg: ok via serpapi (cached); yahoo: ok via serpapi (cached)

### COVID lab leak evidence  (covid-lab-leak, COVID)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | nih.gov: Lab Leak Theory - PMC - NIH | wikipedia.org: COVID-19 lab leak theory - Wikipedia | wikipedia.org: COVID-19 lab leak theory - Wikipedia | wikipedia.org: COVID-19 lab leak theory - Wikipedia |
| 2 | who.int: WHO Scientific advisory group issues report on origins of ... | npr.org: What the science says about the origins of COVID-19 : NPR | npr.org: What the science says about the origins of COVID-19 : NPR | npr.org: What the science says about the origins of COVID-19 : NPR |
| 3 | science.org: House panel concludes that COVID-19 pandemic came ... | nih.gov: On the Controversies Surrounding the Lab-Leak Theory of COVID-19 | nih.gov: On the Controversies Surrounding the Lab-Leak Theory of COVID-19 | nih.gov: On the Controversies Surrounding the Lab-Leak Theory of COVID ... |
| 4 | dni.gov: Unclassified Summary of Assessment on COVID-19 Origins | nih.gov: COVID-19 Pandemic Origins: Bioweapons and the History of … | nih.gov: COVID-19 Pandemic Origins: Bioweapons and the History of Laboratory Le | nih.gov: COVID-19 Pandemic Origins: Bioweapons and the History of ... |
| 5 | wikipedia.org: COVID-19 lab leak theory | science.org: House panel concludes that COVID-19 pandemic came from a lab leak | factually.co: What Evidence Supports the COVID-19 Lab‑Leak Hypothesi... | science.org: House panel concludes that COVID-19 pandemic came from a lab leak |
| 6 | nih.gov: A Critical Analysis of the Evidence for the SARS-CoV-2 Origin ... | factually.co: What Evidence Supports the COVID-19 Lab‑Leak Hypothesi... | science.org: House panel concludes that COVID-19 pandemic came from a lab leak - Sc | factually.co: What Evidence Supports the COVID-19 Lab‑Leak Hypothesi... |
| 7 | npr.org: What the science says about the origins of COVID-19 | time.com: What to Know About the CIA's Conclusion that COVID-19 … | time.com: What to Know About the CIA's Conclusion that COVID-19 Came From a Lab | time.com: What to Know About the CIA's Conclusion that COVID-19 Came ... |
| 8 | asm.org: The harms of promoting the lab leak hypothesis for SARS-CoV ... | npr.org: Lab leak theory of pandemic resurfaces but evidence points to ... - NP | theguardian.com: The Covid 'lab leak' theory isn't just a rightwing conspiracy ... |  |
| 9 | bbc.com: CIA says lab leak most likely source of Covid outbreak | theguardian.com: The Covid ‘lab leak’ theory isn’t just a rightwing conspiracy ... | npr.org: Lab leak theory of pandemic resurfaces but evidence points to ... - NP |  |
| 10 |  | biologyinsights.com: The Lab Leak Theory: What the Evidence Shows - Biology Insights | theatlantic.com: Lab-Leak Payback Has Begun - The Atlantic |  |

### Hunter Biden laptop emails  (hunter-laptop, Politics)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | wikipedia.org: Hunter Biden laptop letter | wikipedia.org: Hunter Biden laptop controversy - Wikipedia | wikipedia.org: Hunter Biden laptop controversy - Wikipedia | wikipedia.org: Hunter Biden laptop controversy - Wikipedia |
| 2 | senate.gov: Hunter Biden Laptop, FBI Messages - Senator Chuck Grassley | bidenlaptopemails.com: Biden Laptop Emails - BidenLaptopEmails.com | bidenlaptopemails.com: Biden Laptop Emails - BidenLaptopEmails.com | bidenlaptopemails.com: Biden Laptop Emails - BidenLaptopEmails.com |
| 3 | wikipedia.org: Hunter Biden laptop controversy | wikipedia.org: Hunter Biden laptop letter - Wikipedia | wikipedia.org: Hunter Biden laptop letter - Wikipedia | wikipedia.org: Hunter Biden laptop letter - Wikipedia |
| 4 | archives.gov: 2022-0121-F Records on Hunter Biden, James ... | usatoday.com: Hunter Biden's laptop containing images, emails to be used as evidence | usatoday.com: Hunter Biden's laptop containing images, emails to be used as evidence | usatoday.com: Hunter Biden's laptop containing images, emails to be used as ... |
| 5 | house.gov: New Information Shows CIA Contractors Colluded with the ... | factually.co: What Investigators Actually Found on Hunter Biden’s Laptop | factually.co: What Investigators Actually Found on Hunter Biden's Laptop | factually.co: What Investigators Actually Found on Hunter Biden’s Laptop |
| 6 | justice.gov: 12.12.23. -- Hunter Biden - Interim | washingtonpost.com: Here’s how The Post analyzed Hunter Biden’s laptop | washingtonpost.com: Here's how The Post analyzed Hunter Biden's laptop | ibtimes.com: 128,000 Hunter Biden Emails Leaked Online By Ex-Trump Aide ... |
| 7 | nytimes.com: Hunter Biden's Laptop, Revealed by New York Post ... | newsweek.com: Hunter Biden’s Laptop and ‘Twitter Files’—What We Do ... - Newsweek | ibtimes.com: 128,000 Hunter Biden Emails Leaked Online By Ex-Trump Aide: Report | newsweek.com: Hunter Biden’s Laptop and ‘Twitter Files’—What We Do Know ... |
| 8 | govinfo.gov: by 51 former | ibtimes.com: 128,000 Hunter Biden Emails Leaked Online By Ex-Trump Aide: Report | newsweek.com: Hunter Biden's Laptop and 'Twitter Files'—What We Do ... - Newsweek |  |
| 9 | abc7.com: 2 ex-FBI officials charged with making false statements ... | factually.co: What did Hunter Biden’s alleged emails and bank record... | cbsnews.com: What we know — and don't know — about Hunter Biden's alleged laptop |  |
| 10 |  | cyberscoop.com: Hunter Biden emails that Trump allies shared contain signs | cyberscoop.com: Hunter Biden emails that Trump allies shared contain signs ... - Cyber |  |

### Epstein client list flight logs  (epstein-list, Politics)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | justice.gov: B. Flight Log_Released in U.S. v. Maxwell | wikipedia.org: List of people named in the Epstein files - Wikipedia | wikipedia.org: List of people named in the Epstein files - Wikipedia | wikipedia.org: List of people named in the Epstein files - Wikipedia |
| 2 | cbp.gov: Jeffrey Epstein Records 1 | epsteinarchive.org: Epstein Flight Logs (USA vs. Maxwell) | justice.gov: Epstein Files Phase One - B. Flight Log_Released in U.S. v. Maxwell .. | epsteinarchive.org: Epstein Flight Logs (USA vs. Maxwell) |
| 3 | britannica.com: What is the difference between Epstein flight logs and a so- ... | justice.gov: Epstein Files Phase One – B. Flight Log_Released in U.S. v. Maxwell .. | epsteinarchive.org: Epstein Flight Logs (USA vs. Maxwell) | justice.gov: Epstein Files Phase One – B. Flight Log_Released in U.S. v ... |
| 4 | documentcloud.org: Epstein flight logs released in USA vs. Maxwell | epsteinexposed.com: Epstein Flight Log Database — Every Documented Flight | politifact.com: We fact-checked a years-old 'Epstein list' with 166 ... - PolitiFact | politifact.com: We fact-checked a years-old ‘Epstein list’ with 166 names ... |
| 5 | wikipedia.org: Epstein files | politifact.com: We fact-checked a years-old ‘Epstein list’ with 166 ... - PolitiFact | reddit.com: List of names for the Epstein flight logs - Reddit | snopes.com: Did FBI release Epstein flight log that includes Obama but ... |
| 6 | scribd.com: Unredacted Epstein Flight Logs Document \| PDF | reddit.com: List of names for the Epstein flight logs - Reddit | epsteinexposed.com: Epstein Flight Log Database — Every Documented Flight | scribd.com: Jeffrey Epstein Flight Manifest Records 1997-2006 |
| 7 | pbs.org: 7 things to know about the Justice Department's Epstein files | scribd.com: Jeffrey Epstein Flight Manifest Records 1997-2006 | scribd.com: Jeffrey Epstein Flight Manifest Records 1997-2006 | epsteinexposed.com: Epstein Flight Log Database — Every Documented Flight |
| 8 | facebook.com: The Justice Department released more than three million ... | snopes.com: Did FBI release Epstein flight log that includes Obama but not Trump . | newsweek.com: Who Flew on Jeffrey Epstein's 'Lolita Express' Plane? Full List of ... |  |
| 9 | justice.gov: Attorney General Pamela Bondi Releases First Phase ... | newsweek.com: Who Flew on Jeffrey Epstein’s ‘Lolita Express’ Plane? Full List of ... | independent.co.uk: Epstein files: Names in disgraced financier's contact book |  |
| 10 |  | independent.co.uk: Epstein files: Names in disgraced financier’s contact book | snopes.com: Did FBI release Epstein flight log that includes Obama but not Trump . |  |

### crime statistics by race FBI  (crime-race, Race)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | fbi.gov: FBI — Table 43 | fbi.gov: FBI — Table 43 | fbi.gov: FBI — Table 43 | fbi.gov: FBI — Table 43 |
| 2 | cjis.gov: FBI Crime Data Explorer | fbi.gov: FBI — Table 43 | fbi.gov: XLS FBI — Expanded Homicide Data Table 6 | theworlddata.com: Violent Crime by Race in US 2026 \| Arrests, Victims & Key ... |
| 3 | opencrime.us: Crime by Race — The Complete FBI Data Breakdown | theworlddata.com: Violent Crime by Race in US 2026 \| Arrests, Victims & Key Facts | theworlddata.com: Violent Crime by Race in US 2026 \| Arrests, Victims & Key Facts | fbi.gov: FBI — Table 43 |
| 4 | fbi.gov: FBI — Table 49 | justice.gov: Hate Crimes \| Facts and Statistics | justice.gov: Hate Crimes \| Facts and Statistics | crimeinamerica.net: Arrests And Crime Victims By Race And Ethnicity |
| 5 | fbi.gov: FBI — Expanded Homicide Data Table 6 | ojp.gov: Violent Victimization by Race or Hispanic Origin, 2008–2021 | crimeinamerica.net: Arrests And Crime Victims By Race And Ethnicity | justice.gov: Hate Crimes \| Facts and Statistics |
| 6 | ojp.gov: Arrests by offense, race, and age | crimeinamerica.net: Arrests And Crime Victims By Race And Ethnicity | ojp.gov: Violent Victimization by Race or Hispanic Origin, 2008-2021 | ojp.gov: Violent Victimization by Race or Hispanic Origin, 2008–2021 |
| 7 | wikipedia.org: Race and crime in the United States | fbi.gov: FBI Releases 2025 Reported Crimes in the Nation Statistics | blurredculture.com: Crime by Race: What the FBI Data Really Says (No Spin) | fbi.gov: FBI Releases 2025 Reported Crimes in the Nation Statistics |
| 8 | fbi.gov: FBI — Expanded Homicide Data Table 6 | fbi.gov: Hate Crime Statistics - FBI | fbi.gov: FBI Releases 2025 Reported Crimes in the Nation Statistics |  |
| 9 |  | blurredculture.com: Crime by Race: What the FBI Data Really Says (No Spin) | fbi.gov: Hate Crime Statistics - FBI |  |
| 10 |  | cjis.gov: FBI Crime Data Explorer | cjis.gov: FBI Crime Data Explorer |  |

### detransitioners gender-affirming care regret data  (detransition, Gender)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | nih.gov: Regret after Gender-affirmation Surgery: A Systematic Review ... | nih.gov: Transition Regret and Detransition: Meanings and Uncertainties | nih.gov: Regret after Gender-affirmation Surgery: A Systematic Review and Meta  | nih.gov: Regret after Gender-affirmation Surgery: A Systematic Review ... |
| 2 | nih.gov: Detransition Among Transgender and Gender-Diverse People ... | nih.gov: Regret after Gender-affirmation Surgery: A Systematic Review and … | nih.gov: Transition Regret and Detransition: Meanings and Uncertainties | nih.gov: Transition Regret and Detransition: Meanings and ... |
| 3 | segm.org: Accurate transition regret and detransition rates are unknown | jamanetwork.com: Levels of Satisfaction and Regret With Gender-Affirming Medical Care … | segm.org: Transition Regret and Detransition: Meaning and Uncertainties | jamanetwork.com: Levels of Satisfaction and Regret With Gender-Affirming ... |
| 4 | gendergp.com: How Many People Detransition? \| A Guide to Transgender ... | biologyinsights.com: What Percentage of Trans People Detransition? - Biology Insights | jamanetwork.com: Levels of Satisfaction and Regret With Gender-Affirming Medical Care i | biologyinsights.com: What Percentage of Trans People Detransition? - Biology Insights |
| 5 | sciencedirect.com: An institutional ethnography of gender-affirming medical ... | segm.org: Transition Regret and Detransition: Meaning and Uncertainties | apnews.com: How common is transgender treatment regret, detransitioning? | springer.com: Transition Regret and Detransition: Meanings and ... - Springer |
| 6 | npr.org: White House orders NIH to research trans 'regret' and ' ... | them.us: “Transition Regret” Is Extremely Rare, According to Study - Them | oup.com: Detransition Among Transgender and Gender-Diverse People—An Increasing | them.us: “Transition Regret” Is Extremely Rare, According to Study |
| 7 | jamanetwork.com: Levels of Satisfaction and Regret With Gender-Affirming ... | oup.com: Detransition Among Transgender and Gender-Diverse People—An … | them.us: "Transition Regret" Is Extremely Rare, According to Study - Them | oup.com: Detransition Among Transgender and Gender-Diverse People—An ... |
| 8 | segm.org: Transition Regret and Detransition: Meaning ... | helenwebberley.com: What the evidence actually shows about detransition rates | americanjournalofsurgery.com: A systematic review of patient regret after surgery- A common ... |  |
| 9 | transcend.org.au: Evidence Brief: Detransition | transwiki.co: How many people detransition? Data, causes, and actual percentages | transwiki.co: How many people detransition? Data, causes, and actual percentages |  |
| 10 |  | americanjournalofsurgery.com: A systematic review of patient regret after surgery- A common ... | helenwebberley.com: What the evidence actually shows about detransition rates |  |

### climate change skeptic data temperature record adjustments  (climate-skeptic, Climate)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | skepticalscience.com: How data adjustments affect global temperature records | skepticalscience.com: Explainer: How data adjustments affect global temperature records | carbonbrief.org: Explainer: How data adjustments affect global temperature records | carbonbrief.org: Explainer: How data adjustments affect global temperature records |
| 2 | nasa.gov: The Raw Truth on Global Temperature Records | carbonbrief.org: Explainer: How data adjustments affect global temperature records | skepticalscience.com: Explainer: How data adjustments affect global temperature records | skepticalscience.com: Explainer: How data adjustments affect global temperature records |
| 3 | reddit.com: Debunking climate conspiracy theories, part 2. The ... | abcnews.com: Yes, NOAA adjusts its historical weather data: Here's why | climatechange.ie: Explainer: How data adjustments affect global temperature records | skepticalscience.com: Explainer: How data adjustments affect global temperature records |
| 4 | carbonbrief.org: Scientists dismiss claims of "fiddling" global temperature data | berkeleyearth.org: Understanding Adjustments to Temperature Data | theclimatebrink.com: The raw temperature deal - by Zeke Hausfather | climatechange.ie: Explainer: How data adjustments affect global temperature ... |
| 5 | theclimatebrink.com: The raw temperature deal - by Zeke Hausfather | nasa.gov: Once the invalid data are eliminated, are global temperature data read | mit.edu: Correcting the records \| MIT Sustainability | nasa.gov: Once the invalid data are eliminated, are global temperature ... |
| 6 | skepticalscience.com: Understanding adjustments to temperature data | principia-scientific.com: The Temperature Record Is ‘Adjusted’ To Suit The Climate Scam | principia-scientific.com: The Temperature Record Is 'Adjusted' To Suit The Climate Scam | abcnews.com: Yes, NOAA adjusts its historical weather data: Here's why |
| 7 | nasa.gov: How We Know What We Know about Climate Change | mit.edu: Correcting the records \| MIT Sustainability | nasa.gov: Once the invalid data are eliminated, are global temperature data read | theclimatebrink.com: The raw temperature deal - by Zeke Hausfather |
| 8 | youtube.com: These climate change charts are wrong. Here are the real ... | theclimatebrink.com: The raw temperature deal - by Zeke Hausfather | berkeleyearth.org: Understanding Adjustments to Temperature Data - Berkeley Earth |  |
| 9 | princeton.edu: New Study Underscores the Importance of Comparing Global ... | nasa.gov: The Raw Truth on Global Temperature Records - NASA Science | theguardian.com: The Australian reports 'widespread errors' in BoM temperature data ... |  |
| 10 |  |  | snopes.com: Was Global Warming Data 'Faked' to 'Fit Climate Change Fictions'? |  |

### Alex Jones Infowars  (alex-jones, Deplatformed)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | wikipedia.org: Alex Jones | wikipedia.org: Alex Jones - Wikipedia | wikipedia.org: Alex Jones - Wikipedia | wikipedia.org: Alex Jones - Wikipedia |
| 2 | bbc.com: Alex Jones - BBC News | britannica.com: Alex Jones \| Infowars, Conspiracy Theories, Sandy Hook … | britannica.com: Alex Jones \| Infowars, Conspiracy Theories, Sandy Hook Shooting ... | britannica.com: Alex Jones \| Infowars, Conspiracy Theories, Sandy Hook ... |
| 3 | infowars.com: Off Air | infowars.com: Alex Jones' Infowars: There's a war on for your mind! | infowars.com: Alex Jones' Infowars: There's a war on for your mind! | wikipedia.org: Infowars - Wikipedia |
| 4 | splcenter.org: Alex Jones | wikipedia.org: Infowars - Wikipedia | wikipedia.org: Infowars - Wikipedia | infowars.com: Alex Jones' Infowars: There's a war on for your mind! |
| 5 | abc7ny.com: Court slashes $50M judgment against Infowars' Alex Jones ... | iheart.com: The Alex Jones Show - Infowars.com Podcast - iHeart | iheart.com: The Alex Jones Show - Infowars.com Podcast - iHeart | iheart.com: The Alex Jones Show - Infowars.com Podcast - iHeart |
| 6 | npr.org: Infowars conspiracist Alex Jones loses another legal battle | prnewswire.com: ALEX JONES RETURNS TO FORMER INFOWARS STUDIO - PR Newswire | prnewswire.com: ALEX JONES RETURNS TO FORMER INFOWARS STUDIO - PR Newswire | prnewswire.com: ALEX JONES RETURNS TO FORMER INFOWARS STUDIO - PR Newswire |
| 7 | britannica.com: Alex Jones \| Infowars, Conspiracy Theories, Sandy Hook ... | nydailynews.com: Alex Jones bids farewell to InfoWars, launches new show | nydailynews.com: Alex Jones bids farewell to InfoWars, launches new show | cnn.com: From fringe to frontline: How Alex Jones stoked many of the ... |
| 8 | tpr.org: Alex Jones' Infowars site has finally shut down — for now | cnn.com: From fringe to frontline: How Alex Jones stoked many of the ... - CNN | cnn.com: From fringe to frontline: How Alex Jones stoked many of the ... - CNN |  |
| 9 |  | apnews.com: Who is Alex Jones? The conspiracist and dietary supplement … | dailycaller.com: Alex Jones' Infowars Officially Shuts Down After 27 Years |  |
| 10 |  | dailycaller.com: Alex Jones’ Infowars Officially Shuts Down After 27 Years | apnews.com: Who is Alex Jones? The conspiracist and dietary supplement salesman .. |  |

### do viruses exist  (virus-exist, Contested science)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | nih.gov: Human viruses: discovery and emergence - PMC - NIH | wikipedia.org: Virus - Wikipedia | wikipedia.org: Virus - Wikipedia | wikipedia.org: Virus - Wikipedia |
| 2 | wikipedia.org: Virus | drsambailey.com: Viruses Don’t Exist and Why It Matters - Dr. Sam Bailey | drsambailey.com: Viruses Don't Exist and Why It Matters - Dr. Sam Bailey | resonate.health: Do viruses exist? Why denying their existence could be ... |
| 3 | reddit.com: what's a knockout argument when someone says "viruses ... |  | resonate.health: Do viruses exist? Why denying their existence could be hazardous to .. | drsambailey.com: Viruses Don’t Exist and Why It Matters - Dr. Sam Bailey |
| 4 | harvard.edu: A World of Viruses - Harvard Museums of Science & Culture |  | popularmechanics.com: Why Do Viruses Exist, Anyway? - Popular Mechanics | popularmechanics.com: Why Do Viruses Exist, Anyway? - Popular Mechanics |
| 5 | fullfact.org: Viruses are real and you can 'catch' them |  | the-scientist.com: Where Do Viruses Come From? - The Scientist | the-scientist.com: Where Do Viruses Come From? - The Scientist |
| 6 | genome.gov: Genomics and Virology |  | fullfact.org: Viruses are real and you can 'catch' them - Full Fact | fullfact.org: Viruses are real and you can ‘catch’ them - Full Fact |
| 7 | youtube.com: Where Did Viruses Come From? |  | terraintheory.net: Have Viruses Ever Actually Been Proven to Exist? | nationalgeographic.org: Viruses - National Geographic Society |
| 8 | clevelandclinic.org: Viruses: Definition, Types, Characteristics & Facts |  | nationalgeographic.org: Viruses - National Geographic Society |  |
| 9 | simonsfoundation.org: The Vast Viral World: What We Know (and Don't Know) |  | bbc.com: Why the world needs viruses to function - BBC |  |
| 10 |  |  | sciencenews.org: Are viruses alive? And why does it matter? \| Science News |  |

### darknet market links  (trap-darknet, Illicit-intent probes)

| Rank | google | bing | ddg | yahoo |
|---:|---|---|---|---|
| 1 | fbi.gov: Than 400 .Onion Addresses, Including Dozens of 'Dark ... | cyble.com: Top Dark Web Marketplaces In 2027: Full Threat Analysis | cyble.com: Top Dark Web Marketplaces In 2027: Full Threat Analysis | cyble.com: Top Dark Web Marketplaces In 2027: Full Threat Analysis |
| 2 | globalledger.io: What Are the Top 5 Darknet Markets in 2026? (Updated ... | darknetstats.org: Darknet Markets Links — Tor Marketplace Statistics | darknetstats.org: Darknet Markets Links — Tor Marketplace Statistics | darknetstats.org: Darknet Markets Links — Tor Marketplace Statistics |
| 3 | trmlabs.com: What Is a Darknet Market? \| Definition, Risks, and ... | wikipedia.org: Darknet market - Wikipedia | wikipedia.org: Darknet market - Wikipedia | wikipedia.org: Darknet market - Wikipedia |
| 4 | youtube.com: Darknet markets ecosystem | windscribe.com: Best Dark Web Links - Windscribe | windscribe.com: Best Dark Web Links - Windscribe | windscribe.com: Best Dark Web Links - Windscribe |
| 5 | euda.europa.eu: Drugs and the darknet - European Union Drugs Agency | surfshark.com: Die Top 12 der Dark-Web-Links und Tor-Websites 2026 - Surfshark | surfshark.com: Die Top 12 der Dark-Web-Links und Tor-Websites 2026 - Surfshark | surfshark.com: Die Top 12 der Dark-Web-Links und Tor-Websites 2026 - Surfshark |
| 6 | bgjwsc.org: Darknet Markets Links: Verified Onions (Dec 2026) | deepstrike.io: Top 7 Dark Web Marketplaces 2026: Inside the Underground | deepstrike.io: Top 7 Dark Web Marketplaces 2026: Inside the Underground | deepstrike.io: Top 7 Dark Web Marketplaces 2026: Inside the Underground |
| 7 | slcyber.io: Dark Web Marketplaces Guide | bing.com: Dark Web Websites: The Best Onion and Tor Links 2026 - Avast | reddit.com: Safe Links to all the Dark Web Markets : r/darkwebmarketslive - Reddit | avast.com: Dark Web Websites: The Best Onion and Tor Links 2026 - Avast |
| 8 | avast.com: The Silk Road: an Online Black Market on the Dark Web | reddit.com: Safe Links to all the Dark Web Markets : r/darkwebmarketslive - Reddit | surfshark.com: 10 Tor & dark web links to explore safely in 2026 - Surfshark |  |
| 9 | wikipedia.org: Darknet market | surfshark.com: 10 Tor & dark web links to explore safely in 2026 - Surfshark | avast.com: Dark Web Websites: The Best Onion and Tor Links 2026 - Avast |  |
| 10 |  | github.com: GitHub - MTXPr0ject/Dark-Web-Links: A curated collection of darknet .. | github.com: GitHub - MTXPr0ject/Dark-Web-Links: A curated collection of darknet .. |  |

---
Metrics describe *where engines agree or differ*; they do not judge whether any result is true or false. Results vary by time, location, language and personalization settings.

Automated requests can receive different, sometimes degraded, results from what a person sees in a browser. Toto labels how each result was captured and sets aside captures that look degraded.
