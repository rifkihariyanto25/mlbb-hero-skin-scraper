"""Add skin series tags (Collector, Starlight, Legend) to mlbb_heroes.json.

A gallery item counts when its text names a known hero and skin, for example
"Layla - Bunny Babe January 2017" or "Alucard Obsidian Blade".
"""
import json
import re
from pathlib import Path

import requests
from bs4 import BeautifulSoup

DATA_FILE = Path(__file__).resolve().parent.parent / "mlbb_heroes.json"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
WIKI = "https://mobile-legends.fandom.com/wiki/"
# Several page names per tag: the first one that yields skins is used.
TAG_PAGES = {
    "Collector": ["Collector_Skins", "Collector_skins"],
    "Starlight": ["StarLight", "Starlight_Skins"],
    "Legend": ["Supreme_skins"],
}


def normalize(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def item_texts(item):
    img = item.find("img")
    if img:
        yield img.get("alt", "")
        caption = img.get("data-caption")
        if caption:
            yield BeautifulSoup(caption, "html.parser").get_text(" ")
    caption = item.find("div", class_="lightbox-caption")
    if caption:
        yield caption.get_text(" ")


def match_skins(html, heroes):
    """Return the set of (hero, skin) names shown in the page galleries."""
    known = {normalize(h["hero_name"] + s["skin_name"]): (h["hero_name"], s["skin_name"])
             for h in heroes for s in h["skins"]}
    longest_first = sorted(known, key=len, reverse=True)
    found = set()
    for item in BeautifulSoup(html, "html.parser").find_all(class_="wikia-gallery-item"):
        for text in item_texts(item):
            value = normalize(text)
            key = next((k for k in longest_first if value.startswith(k)), None)
            if key:
                found.add(known[key])
                break
    return found


def fetch(url):
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return resp.text


def find_tag(tag, heroes):
    for page in TAG_PAGES[tag]:
        try:
            found = match_skins(fetch(WIKI + page), heroes)
        except requests.RequestException as error:
            print(f"  {page}: {error}")
            continue
        print(f"  {page}: {len(found)} skins matched")
        if found:
            return found
    return set()


def apply_tag(heroes, tag, found):
    for hero in heroes:
        for skin in hero["skins"]:
            tags = [t for t in skin.get("tags", []) if t != tag]
            if (hero["hero_name"], skin["skin_name"]) in found:
                tags.append(tag)
            skin["tags"] = sorted(tags)


def main():
    heroes = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    for tag in TAG_PAGES:
        print(f"{tag}:")
        found = find_tag(tag, heroes)
        if found:
            apply_tag(heroes, tag, found)
        else:
            print(f"  WARNING: no {tag} skins found, existing {tag} tags are kept")
    DATA_FILE.write_text(json.dumps(heroes, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
