"""Read wiki pages through the official MediaWiki API of the Fandom wiki."""
import html
import time
from urllib.parse import unquote

import requests
from bs4 import BeautifulSoup

API_URL = "https://mobile-legends.fandom.com/api.php"
HEADERS = {
    "User-Agent": "mlbb-hero-skin-scraper/1.0 "
    "(https://github.com/rifkihariyanto25/mlbb-hero-skin-scraper)"
}


def prepare(title, body):
    """Make the API HTML look like the parts of a wiki page that the scrapers read."""
    soup = BeautifulSoup(body, "html.parser")
    for img in soup.find_all("img"):
        # Lazy loaded images keep the real address in data-src.
        if img.get("data-src") and img.get("src", "data:").startswith("data:"):
            img["src"] = img["data-src"]
    return f'<h1 class="page-header__title">{html.escape(title)}</h1>{soup}'


def fetch(url):
    """Return the HTML of a wiki page URL such as .../wiki/Miya."""
    page = unquote(url.split("/wiki/", 1)[1].split("#")[0])
    params = {"action": "parse", "page": page, "prop": "text",
              "redirects": 1, "format": "json"}
    time.sleep(0.5)
    resp = requests.get(API_URL, params=params, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    if "error" in data:
        raise requests.RequestException(f"{page}: {data['error'].get('info')}")
    return prepare(data["parse"]["title"], data["parse"]["text"]["*"])
