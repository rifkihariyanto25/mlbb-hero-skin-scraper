import requests
from bs4 import BeautifulSoup
import json

BASE_URL = "https://mobile-legends.fandom.com"
SUPREME_SKINS_URL = "https://mobile-legends.fandom.com/wiki/Supreme_skins"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def fetch(url):
    """Ambil HTML dari URL"""
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return resp.text


def scrape_supreme_skins():
    """Scrape daftar Supreme skins dari halaman Supreme_skins"""
    print("🔍 Fetching Supreme skins page...")
    html = fetch(SUPREME_SKINS_URL)

    # Simpan untuk debug
    with open("debug_supreme.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("✅ HTML saved to debug_supreme.html")

    soup = BeautifulSoup(html, "html.parser")

    supreme_skins = {}

    # Cari semua gallery items
    gallery_items = soup.find_all("div", class_="wikia-gallery-item")

    print(f"📊 Found {len(gallery_items)} gallery items")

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
                if hero_name not in supreme_skins:
                    supreme_skins[hero_name] = []

                if skin_name not in supreme_skins[hero_name]:
                    supreme_skins[hero_name].append(skin_name)

    return supreme_skins


def update_heroes_json_with_supreme(json_file="mlbb_heroes.json"):
    """Update mlbb_heroes.json dengan menambahkan kategori Supreme"""

    # Scrape supreme skins
    supreme_skins = scrape_supreme_skins()
    print(f"\n✅ Found {len(supreme_skins)} heroes with Supreme skins\n")

    # Load existing data
    with open(json_file, "r", encoding="utf-8") as f:
        heroes_data = json.load(f)

    # Update dengan kategori
    updated_count = 0
    for hero in heroes_data:
        hero_name = hero.get("hero_name", "")

        # Cari supreme skins untuk hero ini
        supreme_skin_names = supreme_skins.get(hero_name, [])

        # Update setiap skin dengan kategori
        for skin in hero.get("skins", []):
            skin_name = skin.get("skin_name", "")

            # Check apakah skin ini termasuk Supreme
            if skin_name in supreme_skin_names:
                # Update kategori menjadi Supreme
                skin["category"] = "Supreme"
                updated_count += 1

    # Simpan kembali ke file
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(heroes_data, f, indent=2, ensure_ascii=False)

    print(f"✅ Updated {updated_count} skins dengan kategori Supreme")
    print(f"✅ Data tersimpan kembali ke {json_file}")

    # Print sample supreme skins yang ditemukan
    print("\n📋 Sample Supreme skins yang ditemukan:")
    for hero_name, skins in list(supreme_skins.items())[:5]:
        print(f"   {hero_name}: {', '.join(skins[:3])}")


if __name__ == "__main__":
    update_heroes_json_with_supreme()
