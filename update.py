"""Scrape the latest data and rebuild the API with one command: python update.py

The old data is restored if a step fails or the new data looks broken.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "mlbb_heroes.json"


def run(*args):
    # UTF-8 keeps the emoji in the scraper output from crashing Git Bash on Windows.
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    subprocess.run([sys.executable, "-u", *args], cwd=ROOT, check=True, env=env)


def skin_keys(heroes):
    return {(h["hero_name"], s["skin_name"]) for h in heroes for s in h["skins"]}


def check(old, new):
    """Return the reasons why the new data must not replace the old data."""
    problems = []
    if len(new) < len(old):
        problems.append(f"hero count dropped from {len(old)} to {len(new)}")
    old_skins, new_skins = len(skin_keys(old)), len(skin_keys(new))
    if new_skins < old_skins * 0.95:
        problems.append(f"skin count dropped from {old_skins} to {new_skins}")
    skins = [s for h in new for s in h["skins"]]
    if not any(s.get("category") not in (None, "Other") for s in skins):
        problems.append("no skin has a category")
    if any(not (s.get("skin_image") or "").startswith("http") for s in skins):
        problems.append("some skin images have no address")
    if sum(not h.get("hero_image") for h in new) > sum(not h.get("hero_image") for h in old):
        problems.append("some heroes lost their image")
    return problems


def keep_old_tags(old, new):
    """Restore a tag that vanished completely, because its wiki page failed."""
    found = {t for h in new for s in h["skins"] for t in s.get("tags", [])}
    before = {(h["hero_name"], s["skin_name"]): s.get("tags", []) for h in old for s in h["skins"]}
    for hero in new:
        for skin in hero["skins"]:
            lost = [t for t in before.get((hero["hero_name"], skin["skin_name"]), []) if t not in found]
            if lost:
                skin["tags"] = sorted(set(skin.get("tags", [])) | set(lost))


def main():
    backup = DATA_FILE.read_bytes()
    old = json.loads(backup)
    ok = False
    try:
        run("scraper/scrape_heroes.py")
        run("scraper/scrape_categories.py")
        run("scraper/scrape_tags.py")
        new = json.loads(DATA_FILE.read_bytes())
        keep_old_tags(old, new)
        DATA_FILE.write_text(json.dumps(new, indent=2, ensure_ascii=False), encoding="utf-8")
        problems = check(old, new)
        if problems:
            sys.exit("Update cancelled, old data kept: " + "; ".join(problems))
        ok = True
    finally:
        if not ok:
            DATA_FILE.write_bytes(backup)

    run("tools/build_api.py")
    run("-m", "unittest", "discover", "tests")

    added = sorted(skin_keys(new) - skin_keys(old))
    print(f"\nHeroes: {len(old)} -> {len(new)}")
    print(f"New skins: {len(added)}")
    for hero, skin in added:
        print(f"  {hero}: {skin}")
    print("\nNext: git add -A && git commit -m \"data: update\" && git push")


if __name__ == "__main__":
    main()
