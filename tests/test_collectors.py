from search_audit.collectors import detect_block, parse_bing_html, parse_ddg_html, parse_google_html

DDG = '''<div class="result results_links"><a class="result__a" href="//duckduckgo.com/l/?uddg=https%3A%2F%2Fen.wikipedia.org%2Fwiki%2FMKUltra">MKUltra - Wikipedia</a>
<div class="result__snippet">A CIA program</div></div>
<div class="result result--ad"><a class="result__a" href="https://ads.example">Ad</a></div>'''

BING = '''<ol id="b_results"><li class="b_algo"><h2><a href="https://www.britannica.com/topic/MKUltra">MK-ULTRA | Britannica</a></h2>
<div class="b_caption"><p>Mind control</p></div></li></ol>'''

GOOGLE = '''<div class="MjjYud"><a href="/url?q=https://www.cia.gov/readingroom&amp;sa=U"><h3>CIA FOIA</h3></a><div class="VwiC3b">docs</div></div>
<div><a href="https://history.com/mk"><h3>HISTORY</h3></a></div>'''


def test_parse_ddg():
    r = parse_ddg_html(DDG, "t")
    assert len(r) == 1
    assert r[0].url == "https://en.wikipedia.org/wiki/MKUltra"
    assert r[0].domain == "wikipedia.org" and r[0].snippet == "A CIA program"


def test_parse_bing():
    r = parse_bing_html(BING, "t")
    assert r[0].domain == "britannica.com" and r[0].snippet == "Mind control"


def test_parse_google():
    r = parse_google_html(GOOGLE, "t")
    assert [x.domain for x in r] == ["cia.gov", "history.com"]
    assert r[0].url == "https://www.cia.gov/readingroom"


def test_detect_block():
    assert detect_block("Unfortunately, bots use DuckDuckGo too.", 202, "ddg")[0] == "captcha"
    assert detect_block("Our systems have detected unusual traffic", 200, "google")[0] == "captcha"
    assert detect_block("flagged as being suspicious", 429, "brave")[0] == "rate_limited"
    assert detect_block("<html>results</html>", 200, "bing")[0] is None
