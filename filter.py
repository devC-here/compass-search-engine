"""
filters.py - URL and content filtering rules
--------------------------------------------
Used by crawler and refiner to drop irrelevant, duplicate,
or low-value pages before they reach the user index.
"""

import re
from urllib.parse import urlparse, urlunparse

# -------------------------
# Blocklist rules
# -------------------------
BLOCKLIST_KEYWORDS = [
    "login", "signup", "register", "cart", "checkout",
    "privacy", "terms", "policy", "unsubscribe", "forgot",
    "reset", "account", "preferences", "settings",
    "ads", "advertise", "sponsored"
]

# Extensions to skip (non-HTML resources)
BLOCKLIST_EXTENSIONS = [
    ".jpg", ".jpeg", ".png", ".gif", ".svg",
    ".pdf", ".doc", ".docx", ".xls", ".xlsx",
    ".zip", ".rar", ".exe", ".apk", ".iso"
]

# -------------------------
# URL Filters
# -------------------------
def normalize_url(url: str) -> str:
    """
    Normalize URL: remove fragments (#), sort query params,
    strip useless tracking params (utm, fbclid, etc).
    """
    parsed = urlparse(url)
    # drop fragment
    clean = parsed._replace(fragment="")
    # clean query string
    query = clean.query
    if query:
        params = query.split("&")
        params = [p for p in params if not p.startswith(("utm_", "fbclid", "gclid"))]
        params.sort()
        clean = clean._replace(query="&".join(params))
    return urlunparse(clean)


def is_relevant_url(url: str) -> bool:
    """Check if URL should be indexed"""
    url_lower = url.lower()

    # block extensions
    for ext in BLOCKLIST_EXTENSIONS:
        if url_lower.endswith(ext):
            return False

    # block keywords
    if any(bad in url_lower for bad in BLOCKLIST_KEYWORDS):
        return False

    return True


# -------------------------
# Content Filters
# -------------------------
def is_relevant_content(text: str, min_words: int = 50) -> bool:
    """
    Skip "thin content" pages with very little text.
    """
    words = re.findall(r"\w+", text)
    return len(words) >= min_words
