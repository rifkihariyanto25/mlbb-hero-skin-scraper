import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

# Test dengan Miya
url = "https://mobile-legends.fandom.com/wiki/Miya"
resp = requests.get(url, headers=HEADERS, timeout=15)
soup = BeautifulSoup(resp.text, "html.parser")

# Simpan HTML untuk analisis
with open("debug_miya.html", "w", encoding="utf-8") as f:
    f.write(resp.text)

# Cari semua div dengan id yang mengandung "gallery"
print("=== Mencari div dengan id yang mengandung 'gallery' ===")
all_divs = soup.find_all("div", id=True)
gallery_divs = [d for d in all_divs if "gallery" in d.get("id", "").lower()]
print(f"Found {len(gallery_divs)} divs dengan 'gallery' di id:")
for div in gallery_divs[:5]:
    print(f"  - id='{div.get('id')}'")

# Cari ul dengan class gallery
print("\n=== Mencari ul.gallery ===")
gallery_ul = soup.find_all("ul", class_="gallery")
print(f"Found {len(gallery_ul)} ul.gallery")
if gallery_ul:
    for i, ul in enumerate(gallery_ul[:2]):
        print(f"\nGallery {i}:")
        items = ul.find_all("li", class_="gallerybox")
        print(f"  Items: {len(items)}")
        if items:
            first = items[0]
            img = first.find("img")
            caption = first.find("div", class_="gallerytext")
            print(f"  First item:")
            print(f"    Caption: {caption.get_text(strip=True) if caption else 'N/A'}")
            print(f"    Img alt: {img.get('alt') if img else 'N/A'}")

# Cari dengan id spesifik
print("\n=== Cek div id='gallery-1' ===")
gallery1 = soup.find("div", id="gallery-1")
print(f"gallery-1 found: {gallery1 is not None}")

if gallery1:
    print(f"\n  HTML content (first 500 chars):")
    print(str(gallery1)[:500])
    print("\n  Children tags:")
    for child in list(gallery1.children)[:5]:
        if hasattr(child, "name"):
            print(f"    - {child.name}: {child.get('class', [])}")

print("\n=== Cek ul id='gallery-1' ===")
gallery1_ul = soup.find("ul", id="gallery-1")
print(f"ul#gallery-1 found: {gallery1_ul is not None}")
