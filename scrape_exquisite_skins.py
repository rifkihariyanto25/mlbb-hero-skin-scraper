import requests
from bs4 import BeautifulSoup
import json

BASE_URL = "https://mobile-legends.fandom.com"
EXQUISITE_SKINS_URL = "https://mobile-legends.fandom.com/wiki/Exquisite_skins"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def fetch(url):
    """Ambil HTML dari URL"""
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return resp.text


def scrape_exquisite_skins():
    """Scrape daftar Exquisite skins dari halaman Exquisite_skins"""
    print("🔍 Fetching Exquisite skins page...")
    html = fetch(EXQUISITE_SKINS_URL)

    # Simpan untuk debug
    with open("debug_exquisite.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("✅ HTML saved to debug_exquisite.html")

    soup = BeautifulSoup(html, "html.parser")

    exquisite_skins = {}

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
                if hero_name not in exquisite_skins:
                    exquisite_skins[hero_name] = []

                if skin_name not in exquisite_skins[hero_name]:
                    exquisite_skins[hero_name].append(skin_name)

    return exquisite_skins


def update_heroes_json_with_exquisite(json_file="mlbb_heroes.json"):
    """Update mlbb_heroes.json dengan menambahkan kategori Exquisite"""

    # Scrape exquisite skins
    exquisite_skins = scrape_exquisite_skins()
    print(f"\n✅ Found {len(exquisite_skins)} heroes with Exquisite skins\n")

    # Load existing data
    with open(json_file, "r", encoding="utf-8") as f:
        heroes_data = json.load(f)

    # Update dengan kategori
    updated_count = 0
    for hero in heroes_data:
        hero_name = hero.get("hero_name", "")

        # Cari exquisite skins untuk hero ini
        exquisite_skin_names = exquisite_skins.get(hero_name, [])

        # Update setiap skin dengan kategori
        for skin in hero.get("skins", []):
            skin_name = skin.get("skin_name", "")

            # Check apakah skin ini termasuk Exquisite
            if skin_name in exquisite_skin_names:
                # Update kategori menjadi Exquisite
                skin["category"] = "Exquisite"
                updated_count += 1

    # Simpan kembali ke file
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(heroes_data, f, indent=2, ensure_ascii=False)

    print(f"✅ Updated {updated_count} skins dengan kategori Exquisite")
    print(f"✅ Data tersimpan kembali ke {json_file}")

    # Print sample exquisite skins yang ditemukan
    print("\n📋 Sample Exquisite skins yang ditemukan:")
    for hero_name, skins in list(exquisite_skins.items())[:5]:
        print(f"   {hero_name}: {', '.join(skins[:3])}")


if __name__ == "__main__":
    update_heroes_json_with_exquisite()
