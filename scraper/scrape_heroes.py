import requests
from bs4 import BeautifulSoup
import json
import time
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "mlbb_heroes.json"
BASE_URL = "https://mobile-legends.fandom.com"
LIST_URL = "https://mobile-legends.fandom.com/wiki/List_of_heroes"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def fetch(url):
    """Ambil HTML dari URL"""
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return resp.text


def get_hero_links(html):
    """Parse halaman List_of_heroes, ambil nama + link setiap hero"""
    soup = BeautifulSoup(html, "html.parser")
    heroes = []

    # Cari tabel hero dengan class wikitable
    table = soup.find("table", class_="wikitable")
    if not table:
        print("⚠️ Tabel hero tidak ditemukan!")
        return heroes

    # Ambil semua baris dalam tbody
    rows = (
        table.find("tbody").find_all("tr")
        if table.find("tbody")
        else table.find_all("tr")
    )

    for row in rows:
        # Ambil semua cell dalam row
        cells = row.find_all(["td", "th"])

        # Skip header row atau row dengan cell < 3
        if len(cells) < 3:
            continue

        # Cell ke-1 berisi icon/gambar dengan link ke hero
        icon_cell = cells[1]
        name_cell = cells[2]

        # Cari link di kolom icon
        link = icon_cell.find("a", href=True)
        if not link:
            continue

        href = link.get("href")
        # Ambil nama dari cell ke-2 (nama lengkap hero)
        name_text = name_cell.get_text(strip=True)
        # Ambil nama hero saja (sebelum koma)
        hero_name = name_text.split(",")[0].strip() if "," in name_text else name_text

        # Filter: harus link ke halaman hero (/wiki/Nama_Hero)
        if (
            href
            and "/wiki/" in href
            and ":" not in href
            and hero_name
            and len(hero_name) > 1
        ):

            full_url = BASE_URL + href if href.startswith("/") else href
            heroes.append({"name": hero_name, "url": full_url})

    return heroes


def scrape_hero_detail(url):
    """Scrape nama hero, gambar hero, dan daftar skin dari halaman hero"""
    html = fetch(url)
    soup = BeautifulSoup(html, "html.parser")

    data = {"url": url}

    # 1. Nama Hero
    title_tag = soup.find("h1", class_="page-header__title")
    data["hero_name"] = title_tag.get_text(strip=True) if title_tag else "Unknown"

    # 2. Gambar Hero utama (dari infobox)
    hero_img = soup.select_one("aside.portable-infobox figure.pi-item a.image img")
    data["hero_image"] = hero_img.get("src") if hero_img else None

    # 3. Daftar Skin (nama + gambar) - Cari dari section "Gallery" > "Artwork" atau "Splash Arts"
    skins = []

    # Cari heading "Gallery"
    gallery_main_heading = None
    for heading in soup.find_all("h2"):
        span = heading.find("span", class_="mw-headline")
        if span and "gallery" in span.get_text(strip=True).lower():
            gallery_main_heading = heading
            break

    if gallery_main_heading:
        # Cari sub-heading "Splash Arts" atau "Artwork" setelah heading Gallery
        artwork_heading = None
        current = gallery_main_heading.find_next_sibling()

        while current and current.name != "h2":
            if current.name in ["h3", "h4"]:
                span = current.find("span", class_="mw-headline")
                if span:
                    text = span.get_text(strip=True).lower()
                    if "splash" in text or "artwork" in text:
                        artwork_heading = current
                        break
            current = current.find_next_sibling()

        # Jika dapat heading Artwork/Splash Arts, cari gallery setelahnya
        if artwork_heading:
            gallery_div = artwork_heading.find_next_sibling(
                "div", class_="wikia-gallery"
            )

            if gallery_div:
                gallery_items = gallery_div.find_all("div", class_="wikia-gallery-item")

                for item in gallery_items:
                    img = item.find("img")
                    if img:
                        skin_url = img.get("src") or img.get("data-src")

                        # Cari nama skin dari div.lightbox-caption atau alt img
                        caption = item.find("div", class_="lightbox-caption")
                        if caption:
                            skin_name = caption.get_text(strip=True)
                        else:
                            skin_name = img.get("alt", "").strip()

                        if skin_url and skin_name:
                            skins.append(
                                {"skin_name": skin_name, "skin_image": skin_url}
                            )

    data["skins"] = skins
    data["total_skins"] = len(skins)

    return data


def main():
    print("🔍 Fetching hero list...")
    html = fetch(LIST_URL)
    hero_links = get_hero_links(html)
    print(f"✅ Found {len(hero_links)} heroes\n")

    all_data = []
    for i, hero in enumerate(hero_links, 1):  # Scrape semua hero
        print(f"[{i}/{len(hero_links)}] Scraping: {hero['name']}")
        try:
            detail = scrape_hero_detail(hero["url"])
            all_data.append(detail)
            print(f"   ✅ Hero: {detail['hero_name']}, Skins: {detail['total_skins']}")
            time.sleep(1)  # Delay 1 detik untuk menghormati server
        except Exception as e:
            print(f"   ❌ Error: {e}")
            continue

    # Simpan ke JSON
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(all_data, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Scraping selesai! Data tersimpan di mlbb_heroes.json")
    print(f"   Total heroes scraped: {len(all_data)}")


if __name__ == "__main__":
    main()
