# Mobile Legends Heroes Scraper

Script Python untuk scraping data hero dan skin dari [Mobile Legends Wiki (Fandom)](https://mobile-legends.fandom.com/wiki/List_of_heroes).

## 📋 Deskripsi

Project ini adalah web scraper yang mengumpulkan informasi lengkap tentang hero Mobile Legends: Bang Bang, termasuk:

- Nama hero
- Gambar/portrait hero
- Daftar skin lengkap (nama + gambar)

Data hasil scraping disimpan dalam format JSON untuk kemudahan pengolahan lebih lanjut.

## 🚀 Fitur

- ✅ Scraping otomatis 130+ heroes dari Mobile Legends Wiki
- ✅ Mengambil nama dan gambar hero
- ✅ Mengambil semua skin beserta gambarnya
- ✅ **Kategorisasi skin Common** - Menambahkan kategori "Common" untuk skin-skin tertentu
- ✅ Output dalam format JSON terstruktur
- ✅ Rate limiting (delay 1 detik antar request) untuk menghormati server
- ✅ Error handling untuk koneksi yang tidak stabil

## 📦 Requirements

- Python 3.7+
- requests
- beautifulsoup4

## 🔧 Instalasi

1. Clone atau download repository ini

2. Buat virtual environment (opsional tapi direkomendasikan):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Install dependencies:

```powershell
pip install -r requirements.txt
```

## 📖 Cara Penggunaan

### 1. Scraping Data Hero dan Skin

Jalankan script scraper:

```powershell
python scrape_mlbb_heroes.py
```

Script akan:

1. Mengambil daftar semua hero dari halaman utama
2. Mengunjungi halaman detail setiap hero
3. Scraping data hero dan skin
4. Menyimpan hasil ke `mlbb_heroes.json`

**Estimasi waktu:** ~2-3 menit untuk scraping semua hero (dengan delay 1 detik antar request).

### 2. Menambahkan Kategori Common Skins

Setelah melakukan scraping hero, jalankan script untuk menambahkan kategori:

```powershell
python scrape_common_skins.py
```

Script ini akan:

1. Scraping halaman Common Skins dari wiki
2. Mencocokkan skin dengan data yang sudah ada
3. Menambahkan field `category` untuk setiap skin
4. Update file `mlbb_heroes.json`

**Hasil:**

- Skin yang termasuk Common akan diberi kategori `"category": "Common"`
- Skin lainnya akan diberi kategori `"category": "Other"`

### 3. Melihat Statistik Kategori

Untuk melihat ringkasan dan statistik kategori:

```powershell
python check_categories.py
```

## 📊 Format Output

Data disimpan dalam `mlbb_heroes.json` dengan struktur:

```json
[
  {
    "url": "https://mobile-legends.fandom.com/wiki/Miya",
    "hero_name": "Miya",
    "hero_image": "https://static.wikia.nocookie.net/.../Hero011-portrait.png",
    "skins": [
      {
        "skin_name": "Moonlight Archer",
        "skin_image": "https://static.wikia.nocookie.net/.../Miya_Moonlight_Archer.jpg",
        "category": "Other"
      },
      {
        "skin_name": "Burning Bow",
        "skin_image": "https://static.wikia.nocookie.net/.../Miya_Burning_Bow.jpg",
        "category": "Common"
      },
      {
        "skin_name": "Jungle Ranger",
        "skin_image": "https://static.wikia.nocookie.net/.../Miya_Jungle_Ranger.jpg",
        "category": "Common"
      }
    ],
    "total_skins": 13
  }
]
```

### Statistik Dataset

Berdasarkan data terbaru (setelah kategorisasi):

- **Total Heroes:** 130
- **Total Skins:** 985
  - Common Skins: 203 (20.6%)
  - Other Skins: 782 (79.4%)
- **Heroes dengan Common Skins:** 121

## 🛠️ Struktur File

```
.
├── scrape_mlbb_heroes.py     # Script utama untuk scraping hero & skin
├── scrape_common_skins.py    # Script untuk menambahkan kategori Common
├── check_categories.py        # Script untuk melihat statistik kategori
├── requirements.txt           # Dependencies Python
├── mlbb_heroes.json           # Output hasil scraping (dengan kategori)
├── analyze_html.py            # Script debug untuk analisis HTML
├── debug_skin.py              # Script debug untuk skin
├── debug_zilong.py            # Script debug untuk hero spesifik
├── debug_common_structure.py # Script debug untuk struktur Common skins
├── debug_common_skins.html    # HTML debug hasil fetch
└── README.md                  # Dokumentasi ini
```

## 🔍 Detail Teknis

### Cara Kerja Scraper

1. **Ambil Daftar Hero:**

   - Mengakses halaman `List_of_heroes`
   - Parsing tabel hero dengan class `wikitable`
   - Mengambil nama dan URL setiap hero

2. **Scrape Detail Hero:**

   - Mengunjungi halaman detail setiap hero
   - Mengambil nama dari tag `<h1 class="page-header__title">`
   - Mengambil gambar dari infobox (`aside.portable-infobox`)
   - Mencari section "Gallery" → "Artwork" atau "Splash Arts"
   - Mengambil semua skin dari `div.wikia-gallery-item`

3. **Scrape Common Skins:**

   - Mengakses halaman `Common_skins`
   - Parsing gallery items
   - Mengambil data dari atribut `alt` image (format: "HeroName - SkinName")
   - Mencocokkan dengan data yang sudah ada

4. **Update Kategori:**

   - Membaca file `mlbb_heroes.json`
   - Menambahkan field `category` untuk setiap skin
   - Menyimpan kembali dengan data yang sudah diupdate

5. **Error Handling:**
   - Try-catch untuk setiap request
   - Timeout 15 detik per request
   - Continue ke hero berikutnya jika terjadi error

### Selector CSS yang Digunakan

```python
# Tabel hero (di List_of_heroes)
table.wikitable

# Nama hero
h1.page-header__title

# Gambar hero
aside.portable-infobox figure.pi-item a.image img

# Gallery skin (di halaman hero)
div.wikia-gallery > div.wikia-gallery-item

# Gallery Common skins (di halaman Common_skins)
div.wikia-gallery-item > img.thumbimage
```

## ⚠️ Catatan Penting

1. **Rate Limiting:** Script menggunakan delay 1 detik antar request. Jangan mengurangi delay ini untuk menghormati server Fandom.

2. **Struktur HTML:** Website Fandom bisa mengubah struktur HTML kapan saja. Jika scraper tidak berfungsi, mungkin perlu update selector CSS.

3. **Legal:** Scraping dilakukan untuk tujuan edukasi. Pastikan mengikuti Terms of Service dari Fandom.

4. **Data Accuracy:** Beberapa hero mungkin tidak memiliki gallery skin di halaman mereka (akan menghasilkan `total_skins: 0`).

## 🐛 Debugging

Jika scraper tidak berfungsi dengan baik:

1. Jalankan script debug untuk melihat struktur HTML:

```powershell
python analyze_html.py
python debug_skin.py
python debug_zilong.py
```

2. Periksa `debug_html.html` untuk melihat struktur halaman lengkap

3. Update selector CSS di `scrape_mlbb_heroes.py` sesuai struktur terbaru

## 📝 To-Do / Future Improvements

- [ ] Scraping data tambahan (role, specialty, release date)
- [ ] Scraping stats hero (HP, damage, dll)
- [ ] Export ke format lain (CSV, SQLite)
- [ ] Parallel scraping untuk performa lebih cepat
- [ ] Web interface untuk menampilkan data
- [ ] Update incremental (hanya scrape hero baru)

## 👨‍💻 Author

Created for Computing Project - Semester 7

## 📄 License

This project is for educational purposes only.

---

**⭐ Tips:** Jalankan scraper saat koneksi internet stabil untuk hasil terbaik!
