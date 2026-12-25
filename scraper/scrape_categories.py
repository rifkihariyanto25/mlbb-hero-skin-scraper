import requests
from bs4 import BeautifulSoup
import json
import html as html_module
import re
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "mlbb_heroes.json"
BASE_URL = "https://mobile-legends.fandom.com"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

CATEGORY_URLS = {
    "Common": "https://mobile-legends.fandom.com/wiki/Common_skins",
    "Exceptional": "https://mobile-legends.fandom.com/wiki/Exceptional_skins",
    "Deluxe": "https://mobile-legends.fandom.com/wiki/Deluxe_skins",
    "Exquisite": "https://mobile-legends.fandom.com/wiki/Exquisite_skins",
    "Grand": "https://mobile-legends.fandom.com/wiki/Grand_skins",
    "Supreme": "https://mobile-legends.fandom.com/wiki/Supreme_skins",
}


def fetch(url):
    """Ambil HTML dari URL"""
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return resp.text


def scrape_category(category_name, url):
    """Scrape skins dari kategori tertentu"""
    print(f"\n{'='*60}")
    print(f"🔍 Scraping {category_name} skins...")
    print(f"{'='*60}")

    html = fetch(url)
    soup = BeautifulSoup(html, "html.parser")

    category_skins = {}

    # Cari semua gallery items
    gallery_items = soup.find_all("div", class_="wikia-gallery-item")
    print(f"📊 Found {len(gallery_items)} gallery items")

    for item in gallery_items:
        # Cari gambar dalam gallery item
        img = item.find("img", class_="thumbimage")
        if not img:
            continue

        # Method 1: Ambil dari alt attribute
        alt_text = img.get("alt", "")

        # Method 2: Ambil dari data-caption (untuk Supreme yang punya tanggal)
        data_caption = img.get("data-caption", "")

        hero_name = None
        skin_name = None

        # Parse dari data-caption jika ada (lebih akurat untuk Supreme)
        if data_caption:
            decoded_caption = html_module.unescape(data_caption)
            caption_soup = BeautifulSoup(decoded_caption, "html.parser")
            caption_text = caption_soup.get_text()

            lines = caption_text.split("\n")
            if lines:
                first_line = lines[0].strip()

                if " - " in first_line:
                    parts = first_line.split(" - ", 1)
                    hero_name = parts[0].strip()
                    skin_name = parts[1].strip()

                    # Hapus tanggal jika ada (untuk Supreme)
                    skin_name = re.sub(
                        r"(January|February|March|April|May|June|July|August|September|October|November|December)\s*\d{4}$",
                        "",
                        skin_name,
                    ).strip()

        # Fallback ke alt text jika data-caption tidak ada
        if not hero_name and " - " in alt_text:
            parts = alt_text.split(" - ", 1)
            hero_name = parts[0].strip()
            skin_name = parts[1].strip()

        # Simpan ke dictionary
        if hero_name and skin_name:
            if hero_name not in category_skins:
                category_skins[hero_name] = []

            if skin_name not in category_skins[hero_name]:
                category_skins[hero_name].append(skin_name)

    return category_skins


def recheck_all_categories(json_file=DATA_FILE):
    """Re-check dan update semua kategori"""

    # Scrape semua kategori
    all_categories = {}
    for category_name, url in CATEGORY_URLS.items():
        all_categories[category_name] = scrape_category(category_name, url)

    # Load existing data
    print(f"\n{'='*60}")
    print("📂 Loading mlbb_heroes.json...")
    print(f"{'='*60}")

    with open(json_file, "r", encoding="utf-8") as f:
        heroes_data = json.load(f)

    # Reset semua kategori ke "Other" dulu
    print("\n🔄 Resetting all categories to 'Other'...")
    for hero in heroes_data:
        for skin in hero.get("skins", []):
            skin["category"] = "Other"

    # Update dengan kategori baru
    print("\n✅ Updating categories from wiki data...\n")

    category_stats = {cat: 0 for cat in CATEGORY_URLS.keys()}
    matched_details = {cat: [] for cat in CATEGORY_URLS.keys()}
    unmatched_details = {cat: [] for cat in CATEGORY_URLS.keys()}

    for category_name, category_skins in all_categories.items():
        print(f"\n--- Processing {category_name} ---")

        for hero in heroes_data:
            hero_name = hero.get("hero_name", "")

            # Cari skins untuk hero ini di kategori ini
            skins_in_category = category_skins.get(hero_name, [])

            # Update setiap skin dengan kategori
            for skin in hero.get("skins", []):
                skin_name = skin.get("skin_name", "")

                # Check apakah skin ini termasuk kategori ini
                if skin_name in skins_in_category:
                    skin["category"] = category_name
                    category_stats[category_name] += 1
                    matched_details[category_name].append(f"{hero_name} - {skin_name}")

        # Cari yang tidak match
        for hero_name, skin_names in category_skins.items():
            # Cari hero di dataset
            hero_found = None
            for hero in heroes_data:
                if hero.get("hero_name", "") == hero_name:
                    hero_found = hero
                    break

            if not hero_found:
                for skin_name in skin_names:
                    unmatched_details[category_name].append(
                        f"❌ Hero not found: {hero_name} - {skin_name}"
                    )
                continue

            # Cek setiap skin
            for skin_name in skin_names:
                skin_found = False
                for skin in hero_found.get("skins", []):
                    if skin.get("skin_name", "") == skin_name:
                        skin_found = True
                        break

                if not skin_found:
                    unmatched_details[category_name].append(
                        f"⚠️ Skin not found: {hero_name} - {skin_name}"
                    )

    # Simpan kembali ke file
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(heroes_data, f, indent=2, ensure_ascii=False)

    # Print hasil
    print(f"\n{'='*60}")
    print("📊 FINAL RESULTS")
    print(f"{'='*60}\n")

    total_skins = sum(len(hero.get("skins", [])) for hero in heroes_data)
    total_categorized = sum(category_stats.values())
    total_other = total_skins - total_categorized

    print(f"Total skins: {total_skins}")
    print(
        f"Total categorized: {total_categorized} ({total_categorized/total_skins*100:.1f}%)"
    )
    print(f"Total Other: {total_other} ({total_other/total_skins*100:.1f}%)\n")

    for category_name in CATEGORY_URLS.keys():
        count = category_stats[category_name]
        percentage = count / total_skins * 100 if total_skins > 0 else 0
        print(f"{category_name:12}: {count:3} skins ({percentage:5.1f}%)")

    # Print unmatched details
    print(f"\n{'='*60}")
    print("⚠️ UNMATCHED SKINS (wiki vs dataset)")
    print(f"{'='*60}\n")

    for category_name in CATEGORY_URLS.keys():
        if unmatched_details[category_name]:
            print(f"\n--- {category_name} ---")
            for detail in unmatched_details[category_name][:10]:  # Show first 10
                print(f"  {detail}")

            if len(unmatched_details[category_name]) > 10:
                print(f"  ... and {len(unmatched_details[category_name]) - 10} more")

    print(f"\n✅ Data saved to {json_file}")


if __name__ == "__main__":
    recheck_all_categories()
