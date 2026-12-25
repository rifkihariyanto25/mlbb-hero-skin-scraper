# MLBB Hero and Skin API

A free static JSON API for Mobile Legends: Bang Bang heroes, skins, and ranks, plus the Python scraper that collects the data from the [Mobile Legends Wiki (Fandom)](https://mobile-legends.fandom.com/wiki/List_of_heroes).

No API key, no server, no sign up.

> Unofficial fan project, not affiliated with Moonton. Game names and images belong to their owners.

## Using the API

Base URL:

```
https://raw.githubusercontent.com/rifkihariyanto25/mlbb-hero-skin-scraper/main/api
```

| Endpoint | Content |
| --- | --- |
| `/index.json` | Totals and the endpoint list |
| `/heroes.json` | All heroes: `slug`, `name`, `image`, `total_skins` |
| `/heroes/{slug}.json` | One hero with all skins, for example `/heroes/miya.json` |
| `/skins.json` | All skins in one list, each with `hero` and `hero_slug` |
| `/ranks.json` | Rank tiers, divisions, and star ranges |

A slug is the hero name in lowercase with `-` between words: `yu-zhong`, `x-borg`, `change` (Chang'e).

### JavaScript

```js
const BASE = "https://raw.githubusercontent.com/rifkihariyanto25/mlbb-hero-skin-scraper/main/api";

const res = await fetch(`${BASE}/heroes/miya.json`);
if (!res.ok) throw new Error(`Hero not found (${res.status})`);
const miya = await res.json();

console.log(miya.name, miya.skins.map((s) => s.name));
```

### Python

```python
import requests

BASE = "https://raw.githubusercontent.com/rifkihariyanto25/mlbb-hero-skin-scraper/main/api"

res = requests.get(f"{BASE}/skins.json", timeout=15)
res.raise_for_status()
print([s["name"] for s in res.json() if s["hero_slug"] == "miya"])
```

### Example response (`/heroes/miya.json`, shortened)

```json
{
  "slug": "miya",
  "name": "Miya",
  "image": "https://static.wikia.nocookie.net/...",
  "total_skins": 13,
  "source": "https://mobile-legends.fandom.com/wiki/Miya",
  "skins": [
    { "name": "Moonlight Archer", "image": "https://static.wikia.nocookie.net/...", "category": null }
  ]
}
```

### Things to know

- **Skin categories are not filled in yet.** `category` is `null` until the category scraper is run (see below). After that, `/categories/{category}.json` appears automatically.
- The data is a snapshot. It changes only when the scraper is run again and the result is pushed.
- Images are hosted by Fandom. Their links can change or be blocked at any time.
- The API has no search or filtering on the server. Filter the JSON in your app.
- Raw GitHub is rate limited. Cache the response in apps with many users.

## Updating the data

Requires Python 3.7+.

```bash
pip install -r requirements.txt

python scraper/scrape_heroes.py       # 1. heroes and skins (about 3 minutes)
python scraper/scrape_categories.py   # 2. skin categories
python tools/build_api.py             # 3. rebuild api/
python -m unittest discover tests     # 4. check the result
```

Then commit and push `mlbb_heroes.json` and `api/`.

Step 1 replaces `mlbb_heroes.json`, so always run step 2 after it. Run `python scraper/stats.py` to count skins per category.

## Project structure

```
api/                  generated JSON API (do not edit by hand)
scraper/              scrape_heroes.py, scrape_categories.py, stats.py
tools/build_api.py    builds api/ from the data files
tests/                API tests
mlbb_heroes.json      hero and skin data
mlbb_ranks.json       rank data
rank_images/          rank images
```

## Optional: GitHub Pages

To get a shorter address, open **Settings > Pages**, choose **Deploy from a branch**, then `main` and `/ (root)`. The API is then also available at `https://rifkihariyanto25.github.io/mlbb-hero-skin-scraper/api/`.

## Scraping etiquette

The scraper waits 1 second between hero pages. Do not reduce this delay, and follow Fandom's Terms of Use. If the wiki changes its page layout, the selectors in `scraper/` need to be updated.

## Author

Created for Computing Project, Semester 7.

## License

[MIT License](LICENSE). Copyright (c) 2025 Rifki Aditya Hariyanto. The license covers the source code only. It does not cover the scraped data or images, which belong to their respective owners.
