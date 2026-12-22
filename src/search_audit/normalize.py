"""URL and domain normalization helpers.

Domain comparison uses the *registrable domain* (eTLD+1), e.g. ``en.wikipedia.org``
and ``www.wikipedia.org`` both become ``wikipedia.org``.  A small built-in list of
common multi-label public suffixes is used so the package needs no extra
dependencies; it covers the suffixes that dominate English-language result sets
but is not the full Public Suffix List.
"""
from __future__ import annotations

from urllib.parse import parse_qs, unquote, urlparse, urlunparse

MULTI_LABEL_SUFFIXES = frozenset(
    {
        "co.uk", "org.uk", "gov.uk", "ac.uk", "me.uk", "ltd.uk", "plc.uk", "nhs.uk", "police.uk",
        "com.au", "net.au", "org.au", "edu.au", "gov.au", "asn.au", "id.au",
        "co.nz", "org.nz", "govt.nz", "ac.nz",
        "co.za", "org.za", "gov.za", "ac.za",
        "co.in", "net.in", "org.in", "gov.in", "ac.in", "nic.in",
        "co.jp", "or.jp", "ne.jp", "go.jp", "ac.jp",
        "com.br", "gov.br", "org.br", "edu.br",
        "com.mx", "gob.mx", "org.mx", "edu.mx",
        "com.cn", "gov.cn", "org.cn", "edu.cn", "net.cn",
        "co.kr", "or.kr", "go.kr",
        "com.tr", "gov.tr", "org.tr",
        "co.il", "org.il", "gov.il", "ac.il",
        "com.sg", "gov.sg", "edu.sg",
        "com.ar", "gob.ar", "com.co", "gov.co",
        "gc.ca", "on.ca", "qc.ca", "bc.ca",
        "europa.eu",
    }
)

TRACKING_PARAMS = frozenset(
    {
        "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
        "gclid", "fbclid", "msclkid", "mc_cid", "mc_eid", "ref", "ref_src",
    }
)


def hostname(url: str) -> str:
    """Return the lowercase hostname of ``url`` without a leading ``www.``."""
    if not url:
        return ""
    u = url.strip()
    if "://" not in u and not u.startswith("//"):
        u = "//" + u
    try:
        host = urlparse(u).hostname or ""
    except ValueError:
        return ""
    host = host.lower().rstrip(".")
    while host.startswith("www."):
        host = host[4:]
    return host


def registrable_domain(url_or_host: str) -> str:
    """Return the registrable domain (eTLD+1) for a URL or hostname.

    ``https://en.m.wikipedia.org/wiki/X`` -> ``wikipedia.org``
    ``https://www.bbc.co.uk/news``        -> ``bbc.co.uk``
    """
    host = hostname(url_or_host)
    if not host:
        return ""
    if all(part.isdigit() for part in host.split(".")):
        return host
    labels = host.split(".")
    if len(labels) <= 2:
        return host
    last2 = ".".join(labels[-2:])
    if last2 in MULTI_LABEL_SUFFIXES and len(labels) >= 3:
        return ".".join(labels[-3:])
    return last2


def unwrap_redirect(url: str) -> str:
    """Unwrap common search-engine redirect wrappers (DuckDuckGo, Google)."""
    if not url:
        return ""
    u = url.strip()
    if u.startswith("//"):
        u = "https:" + u
    try:
        p = urlparse(u)
    except ValueError:
        return u
    host = (p.hostname or "").lower()
    qs = parse_qs(p.query)
    if host.endswith("duckduckgo.com") and "uddg" in qs:
        return unquote(qs["uddg"][0])
    if (host.endswith("google.com") or (not host and p.path == "/url")) and p.path == "/url" and ("q" in qs or "url" in qs):
        return (qs.get("q") or qs.get("url"))[0]
    return u


def normalize_url(url: str) -> str:
    """Canonicalize a result URL for exact-URL overlap comparison.

    Lowercases scheme and host, drops ``www.``, fragments, tracking parameters
    and a trailing slash.  Other query-string parameters are kept because they
    often identify the document.  http and https are treated as equivalent.
    """
    u = unwrap_redirect(url)
    if not u:
        return ""
    if "://" not in u:
        u = "https://" + u.lstrip("/")
    try:
        p = urlparse(u)
    except ValueError:
        return u
    host = (p.hostname or "").lower().rstrip(".")
    while host.startswith("www."):
        host = host[4:]
    if p.port and p.port not in (80, 443):
        host = f"{host}:{p.port}"
    path = p.path or "/"
    if len(path) > 1 and path.endswith("/"):
        path = path.rstrip("/")
    kept = []
    if p.query:
        for pair in p.query.split("&"):
            key = pair.split("=", 1)[0].lower()
            if key and key not in TRACKING_PARAMS:
                kept.append(pair)
    query = "&".join(kept)
    scheme = "https" if p.scheme in ("http", "https", "") else p.scheme.lower()
    return urlunparse((scheme, host, path, "", query, ""))


def tld(url_or_host: str) -> str:
    host = hostname(url_or_host)
    return host.rsplit(".", 1)[-1] if "." in host else ""
