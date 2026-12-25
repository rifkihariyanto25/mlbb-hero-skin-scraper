"""Set the category of every skin in mlbb_heroes.json from the wiki category pages."""
import json
from pathlib import Path

from scrape_tags import WIKI, match_skins
from wiki import fetch

DATA_FILE = Path(__file__).resolve().parent.parent / "mlbb_heroes.json"
# A skin listed on two pages gets the later, higher category.
CATEGORIES = ["Common", "Exceptional", "Deluxe", "Exquisite", "Grand", "Supreme"]


def apply_categories(heroes, pages):
    """pages maps a category to its (hero, skin) set. An empty set keeps the old values."""
    for hero in heroes:
        for skin in hero["skins"]:
            key = (hero["hero_name"], skin["skin_name"])
            old = skin.get("category")
            new = next((c for c in reversed(CATEGORIES) if key in pages.get(c, ())), None)
            if not new:
                new = old if old in CATEGORIES and not pages.get(old) else "Other"
            skin["category"] = new


def main():
    heroes = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    pages = {}
    for category in CATEGORIES:
        pages[category] = match_skins(fetch(f"{WIKI}{category}_skins"), heroes)
        print(f"{category:12}: {len(pages[category])} skins matched")
    apply_categories(heroes, pages)
    DATA_FILE.write_text(json.dumps(heroes, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
