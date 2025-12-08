import requests
from bs4 import BeautifulSoup
import json
import os

BASE_URL = "https://mobile-legends.fandom.com"
RANKS_URL = "https://mobile-legends.fandom.com/wiki/Ranked"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def fetch(url):
    """Ambil HTML dari URL"""
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return resp.text


def download_image(img_url, save_path):
    """Download image dari URL"""
    try:
        response = requests.get(img_url, headers=HEADERS, timeout=15)
        response.raise_for_status()

        with open(save_path, "wb") as f:
            f.write(response.content)

        return True
    except Exception as e:
        print(f"  Error downloading image: {e}")
        return False


def scrape_ranks():
    """Scrape rank images dari halaman Ranked"""
    print("Fetching Ranked page...")
    html = fetch(RANKS_URL)

    # Save HTML for debugging
    with open("debug_ranks.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Debug HTML saved to debug_ranks.html")

    soup = BeautifulSoup(html, "html.parser")

    ranks_data = []

    # Cari section yang berisi rank information
    # Biasanya ada di table atau gallery

    # Method 1: Cari dari table
    tables = soup.find_all("table", class_="wikitable")

    for table in tables:
        rows = table.find_all("tr")

        for row in rows:
            cells = row.find_all(["td", "th"])

            if len(cells) < 2:
                continue

            # Cari image dalam cell
            for cell in cells:
                img = cell.find("img")
                if img:
                    img_url = img.get("data-src") or img.get("src", "")

                    # Get alt text atau caption sebagai nama rank
                    rank_name = img.get("alt", "").strip()

                    # Jika tidak ada alt, coba dari text cell
                    if not rank_name:
                        rank_name = cell.get_text(strip=True)

                    if img_url and rank_name:
                        # Clean rank name
                        rank_name = (
                            rank_name.replace(".png", "")
                            .replace(".jpg", "")
                            .replace(".webp", "")
                        )

                        ranks_data.append(
                            {"rank_name": rank_name, "rank_image": img_url}
                        )

                        print(f"Found: {rank_name}")

    # Method 2: Cari dari gallery jika ada
    galleries = soup.find_all("div", class_="wikia-gallery")

    for gallery in galleries:
        items = gallery.find_all("div", class_="wikia-gallery-item")

        for item in items:
            img = item.find("img", class_="thumbimage")
            if not img:
                continue

            img_url = img.get("data-src") or img.get("src", "")

            # Get name from caption
            caption = item.find("div", class_="lightbox-caption")
            if caption:
                rank_name = caption.get_text(strip=True)
            else:
                rank_name = img.get("alt", "").strip()

            if img_url and rank_name:
                # Clean rank name
                rank_name = (
                    rank_name.replace(".png", "")
                    .replace(".jpg", "")
                    .replace(".webp", "")
                )

                # Check if not duplicate
                if not any(r["rank_name"] == rank_name for r in ranks_data):
                    ranks_data.append({"rank_name": rank_name, "rank_image": img_url})

                    print(f"Found: {rank_name}")

    return ranks_data


def save_ranks_data(ranks_data, download_images=False):
    """Save ranks data to JSON and optionally download images"""

    # Save to JSON
    output_file = "mlbb_ranks.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(ranks_data, f, indent=2, ensure_ascii=False)

    print(f"\nData saved to {output_file}")
    print(f"Total ranks: {len(ranks_data)}")

    # Download images if requested
    if download_images:
        print("\nDownloading rank images...")

        # Create directory for images
        img_dir = "rank_images"
        os.makedirs(img_dir, exist_ok=True)

        for i, rank in enumerate(ranks_data, 1):
            rank_name = rank["rank_name"]
            img_url = rank["rank_image"]

            # Clean filename
            filename = rank_name.replace(" ", "_").replace("/", "_")

            # Get extension from URL
            ext = ".png"
            if ".jpg" in img_url:
                ext = ".jpg"
            elif ".webp" in img_url:
                ext = ".webp"

            save_path = os.path.join(img_dir, f"{filename}{ext}")

            print(f"[{i}/{len(ranks_data)}] Downloading: {rank_name}... ", end="")

            if download_image(img_url, save_path):
                print("OK")
            else:
                print("FAILED")

        print(f"\nImages saved to {img_dir}/")


if __name__ == "__main__":
    print("=" * 60)
    print("MLBB RANKS SCRAPER")
    print("=" * 60)
    print()

    ranks_data = scrape_ranks()

    if ranks_data:
        print(f"\n{'='*60}")
        print(f"Found {len(ranks_data)} ranks")
        print(f"{'='*60}\n")

        # Ask if want to download images
        print("Download images? (y/n): ", end="")
        choice = input().strip().lower()

        download = choice == "y" or choice == "yes"
        save_ranks_data(ranks_data, download_images=download)
    else:
        print("\nNo ranks found. Check debug_ranks.html for HTML structure.")
