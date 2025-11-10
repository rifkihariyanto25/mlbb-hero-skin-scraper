from bs4 import BeautifulSoup

with open("debug_html.html", encoding="utf-8") as f:
    soup = BeautifulSoup(f.read(), "html.parser")

# Cari tabel dengan class wikitable
table = soup.find("table", class_="wikitable")
print(f"Table found: {table is not None}\n")

if table:
    print(f"Table classes: {table.get('class')}")

    # Cek tbody
    tbody = table.find("tbody")
    print(f"Has tbody: {tbody is not None}")

    # Ambil rows
    if tbody:
        rows = tbody.find_all("tr")
    else:
        rows = table.find_all("tr")

    print(f"Total rows: {len(rows)}\n")

    # Analisis 3 baris pertama
    for i, row in enumerate(rows[:5]):
        print(f"Row {i}:")
        cells = row.find_all(["td", "th"])
        print(f"  Cells: {len(cells)}")

        if cells:
            for j, cell in enumerate(cells[:3]):
                links = cell.find_all("a", href=True)
                print(f"  Cell {j}: {cell.get_text(strip=True)[:50]}")
                if links:
                    print(
                        f"    Links: {[(l.get_text(strip=True)[:30], l.get('href')) for l in links[:2]]}"
                    )
        print()
