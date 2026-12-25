"""Build the static JSON API in api/ from mlbb_heroes.json and mlbb_ranks.json.

Run this after every scrape: python tools/build_api.py
Only the Python standard library is needed.
"""
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = "https://mobile-legends.fandom.com"
DISCLAIMER = (
    "Unofficial fan project, not affiliated with Moonton. "
    "Game names and images belong to their owners."
)


def slugify(name):
    """'Chang'e' -> 'change', 'X.Borg' -> 'x-borg', 'Yu Zhong' -> 'yu-zhong'."""
    name = re.sub(r"['\u2019]", "", name.lower())
    return re.sub(r"[^a-z0-9]+", "-", name).strip("-")


def read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))


def build(heroes, ranks, out):
    if out.exists():
        shutil.rmtree(out)

    summaries, skins = [], []
    for hero in heroes:
        name = hero["hero_name"]
        slug = slugify(name)
        hero_skins = [
            {
                "name": s["skin_name"],
                "image": s["skin_image"],
                "category": s.get("category"),
            }
            for s in hero["skins"]
        ]
        summary = {
            "slug": slug,
            "name": name,
            "image": hero.get("hero_image"),
            "total_skins": len(hero_skins),
        }
        summaries.append(summary)
        write(out / "heroes" / f"{slug}.json",
              {**summary, "source": hero.get("url"), "skins": hero_skins})
        skins += [{"hero": name, "hero_slug": slug, **s} for s in hero_skins]

    if len({h["slug"] for h in summaries}) != len(summaries):
        raise ValueError("Two heroes produce the same slug")

    write(out / "heroes.json", summaries)
    write(out / "skins.json", skins)
    write(out / "ranks.json", ranks)

    categories = sorted({s["category"] for s in skins if s["category"]})
    for category in categories:
        write(out / "categories" / f"{slugify(category)}.json",
              [s for s in skins if s["category"] == category])

    write(out / "index.json", {
        "name": "MLBB Hero and Skin API",
        "source": SOURCE,
        "disclaimer": DISCLAIMER,
        "total_heroes": len(summaries),
        "total_skins": len(skins),
        "categories": [slugify(c) for c in categories],
        "endpoints": ["heroes.json", "heroes/{slug}.json", "skins.json", "ranks.json"]
        + (["categories/{category}.json"] if categories else []),
    })
    return len(summaries), len(skins), categories


if __name__ == "__main__":
    n_heroes, n_skins, found = build(
        read(ROOT / "mlbb_heroes.json"), read(ROOT / "mlbb_ranks.json"), ROOT / "api"
    )
    print(f"api/ built: {n_heroes} heroes, {n_skins} skins, categories: {found or 'none'}")
