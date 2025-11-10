import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

# Test dengan Zilong
url = "https://mobile-legends.fandom.com/wiki/Zilong"
resp = requests.get(url, headers=HEADERS, timeout=15)
soup = BeautifulSoup(resp.text, "html.parser")

print("=== Mencari semua heading yang ada ===")
for heading in soup.find_all(["h2", "h3", "h4"]):
    span = heading.find("span", class_="mw-headline")
    if span:
        print(f"{heading.name}: {span.get_text(strip=True)}")

print("\n=== Mencari div.wikia-gallery ===")
galleries = soup.find_all("div", class_="wikia-gallery")
print(f"Found {len(galleries)} galleries")

for i, gallery in enumerate(galleries):
    print(f"\nGallery {i+1}:")
    print(f"  ID: {gallery.get('id')}")

    # Cari heading sebelumnya
    prev = gallery.find_previous(["h2", "h3", "h4"])
    if prev:
        span = prev.find("span", class_="mw-headline")
        if span:
            print(f"  Previous heading: {span.get_text(strip=True)}")

    items = gallery.find_all("div", class_="wikia-gallery-item")
    print(f"  Total items: {len(items)}")

    if items:
        first_img = items[0].find("img")
        first_caption = items[0].find("div", class_="lightbox-caption")
        print(f"  First item:")
        print(
            f"    Caption: {first_caption.get_text(strip=True) if first_caption else 'N/A'}"
        )
        print(f"    Alt: {first_img.get('alt') if first_img else 'N/A'}")
