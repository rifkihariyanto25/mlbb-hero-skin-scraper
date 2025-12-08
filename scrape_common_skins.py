import requests
from bs4 import BeautifulSoup
import json

BASE_URL = "https://mobile-legends.fandom.com"
COMMON_SKINS_URL = "https://mobile-legends.fandom.com/wiki/Common_skins"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def fetch(url):
    """Ambil HTML dari URL"""
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return resp.text


def scrape_common_skins():
    """Scrape daftar Common skins dari halaman Common_skins"""
    html = fetch(COMMON_SKINS_URL)
    soup = BeautifulSoup(html, "html.parser")

    common_skins = {}

    # Cari semua gallery items
    gallery_items = soup.find_all("div", class_="wikia-gallery-item")

    for item in gallery_items:
        # Cari gambar dalam gallery item
        img = item.find("img", class_="thumbimage")
        if not img:
            continue

        # Ambil alt text yang berisi "HeroName - SkinName"
        alt_text = img.get("alt", "")

        # Parse hero name dan skin name dari alt text
        if " - " in alt_text:
            parts = alt_text.split(" - ", 1)
            hero_name = parts[0].strip()
            skin_name = parts[1].strip()

            # Simpan ke dictionary
            if hero_name and skin_name:
                if hero_name not in common_skins:
                    common_skins[hero_name] = []

                if skin_name not in common_skins[hero_name]:
                    common_skins[hero_name].append(skin_name)

    return common_skins


def update_heroes_json_with_categories(json_file="mlbb_heroes.json"):
    """Update mlbb_heroes.json dengan menambahkan kategori untuk setiap skin"""

    # Scrape common skins
    print("🔍 Scraping Common skins...")
    common_skins = scrape_common_skins()
    print(f"✅ Found {len(common_skins)} heroes with Common skins\n")

    # Load existing data
    with open(json_file, "r", encoding="utf-8") as f:
        heroes_data = json.load(f)

    # Update dengan kategori
    updated_count = 0
    for hero in heroes_data:
        hero_name = hero.get("hero_name", "")

        # Cari common skins untuk hero ini
        common_skin_names = common_skins.get(hero_name, [])

        # Update setiap skin dengan kategori
        for skin in hero.get("skins", []):
            skin_name = skin.get("skin_name", "")

            # Check apakah skin ini termasuk Common
            if skin_name in common_skin_names:
                skin["category"] = "Common"
                updated_count += 1
            else:
                # Jika tidak termasuk Common, beri kategori default atau kosong
                skin["category"] = "Other"

    # Simpan kembali ke file
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(heroes_data, f, indent=2, ensure_ascii=False)

    print(f"✅ Updated {updated_count} skins dengan kategori Common")
    print(f"✅ Data tersimpan kembali ke {json_file}")

    # Print sample common skins yang ditemukan
    print("\n📋 Sample Common skins yang ditemukan:")
    for hero_name, skins in list(common_skins.items())[:5]:
        print(f"   {hero_name}: {', '.join(skins)}")


if __name__ == "__main__":
    update_heroes_json_with_categories()
