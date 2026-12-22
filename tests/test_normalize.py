from search_audit.normalize import hostname, normalize_url, registrable_domain, unwrap_redirect


def test_hostname_strips_www_and_lowercases():
    assert hostname("https://WWW.Example.COM/path") == "example.com"
    assert hostname("en.wikipedia.org/wiki/X") == "en.wikipedia.org"


def test_registrable_domain():
    assert registrable_domain("https://en.m.wikipedia.org/wiki/MKUltra") == "wikipedia.org"
    assert registrable_domain("https://www.bbc.co.uk/news") == "bbc.co.uk"
    assert registrable_domain("https://foia.cia.gov/x") == "cia.gov"
    assert registrable_domain("https://example.com") == "example.com"
    assert registrable_domain("") == ""


def test_unwrap_ddg_redirect():
    wrapped = "//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.org%2Fa%3Fx%3D1&rut=abc"
    assert unwrap_redirect(wrapped) == "https://example.org/a?x=1"


def test_unwrap_google_redirect():
    assert unwrap_redirect("https://www.google.com/url?q=https://example.org/p&sa=U") == "https://example.org/p"


def test_normalize_url():
    a = normalize_url("http://www.Example.org/Page/?utm_source=x&id=5#section")
    b = normalize_url("https://example.org/Page?id=5")
    assert a == b == "https://example.org/Page?id=5"
    assert normalize_url("https://example.org/") == "https://example.org/"
