# Mobile Legends Heroes Scraper

A Python script for scraping hero and skin data from the [Mobile Legends Wiki (Fandom)](https://mobile-legends.fandom.com/wiki/List_of_heroes).

## 📋 Description

This project is a web scraper that collects information about Mobile Legends: Bang Bang heroes, including:

- Hero name
- Hero image/portrait
- Complete skin list (name + image)

The scraped data is saved as JSON for easier further processing.

## 🚀 Features

- ✅ Automatic scraping of 130+ heroes from the Mobile Legends Wiki
- ✅ Collects hero names and images
- ✅ Collects all skins with their images
- ✅ **Common skin categorization** - Adds the "Common" category to the relevant skins
- ✅ Structured JSON output
- ✅ Rate limiting (1 second delay between requests) to respect the server
- ✅ Error handling for unstable connections

## 📦 Requirements

- Python 3.7+
- requests
- beautifulsoup4

## 🔧 Installation

1. Clone or download this repository

2. Create a virtual environment (optional but recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Install the dependencies:

```powershell
pip install -r requirements.txt
```

## 📖 How to Use

### 1. Scrape Hero and Skin Data

Run the scraper script:

```powershell
python scrape_mlbb_heroes.py
```

The script will:

1. Get the list of all heroes from the main page
2. Visit each hero's detail page
3. Scrape the hero and skin data
4. Save the results to `mlbb_heroes.json`

**Estimated time:** ~2-3 minutes to scrape all heroes (with a 1 second delay between requests).

### 2. Add the Common Skins Category

After scraping the heroes, run the script that adds the category:

```powershell
python scrape_common_skins.py
```

This script will:

1. Scrape the Common Skins page of the wiki
2. Match the skins with the existing data
3. Add a `category` field to every skin
4. Update the `mlbb_heroes.json` file

**Result:**

- Common skins receive `"category": "Common"`
- Other skins receive `"category": "Other"`

### 3. View Category Statistics

To view a summary and the category statistics:

```powershell
python check_categories.py
```

## 📊 Output Format

The data is saved in `mlbb_heroes.json` with this structure:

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

### Dataset Statistics

Counts after the Common categorization step:

- **Total Heroes:** 130
- **Total Skins:** 985
  - Common Skins: 203 (20.6%)
  - Other Skins: 782 (79.4%)
- **Heroes with Common Skins:** 121

## 🛠️ File Structure

```
.
├── scrape_mlbb_heroes.py        # Main script for scraping heroes & skins
├── scrape_common_skins.py       # Adds the Common category
├── scrape_exceptional_skins.py  # Adds the Exceptional category
├── scrape_deluxe_skins.py       # Adds the Deluxe category
├── scrape_exquisite_skins.py    # Adds the Exquisite category
├── scrape_grand_skins.py        # Adds the Grand category
├── scrape_supreme_skins.py      # Adds the Supreme category
├── recheck_all_categories.py    # Rechecks all skin categories
├── check_categories.py          # Displays category statistics
├── quick_count.py               # Counts skins per category
├── requirements.txt             # Python dependencies
├── mlbb_heroes.json             # Scraping output (categories are added by the scripts above)
├── mlbb_ranks.json              # Rank data
├── rank_images/                 # Rank images
├── debug_ranks.html             # Debug HTML of the ranks page
└── README.md                    # This documentation
```

## 🔍 Technical Details

### How the Scraper Works

1. **Get the Hero List:**

   - Opens the `List_of_heroes` page
   - Parses the hero table with the `wikitable` class
   - Gets the name and URL of every hero

2. **Scrape Hero Details:**

   - Visits each hero's detail page
   - Gets the name from the `<h1 class="page-header__title">` tag
   - Gets the image from the infobox (`aside.portable-infobox`)
   - Finds the "Gallery" section → "Artwork" or "Splash Arts"
   - Gets all skins from `div.wikia-gallery-item`

3. **Scrape Common Skins:**

   - Opens the `Common_skins` page
   - Parses the gallery items
   - Gets data from the image `alt` attribute (format: "HeroName - SkinName")
   - Matches it with the existing data

4. **Update Categories:**

   - Reads the `mlbb_heroes.json` file
   - Adds a `category` field to every skin
   - Saves the updated data

5. **Error Handling:**
   - Try-catch for every request
   - 15 second timeout per request
   - Continues to the next hero if an error occurs

### CSS Selectors Used

```python
# Hero table (on List_of_heroes)
table.wikitable

# Hero name
h1.page-header__title

# Hero image
aside.portable-infobox figure.pi-item a.image img

# Skin gallery (on a hero page)
div.wikia-gallery > div.wikia-gallery-item

# Common skins gallery (on Common_skins)
div.wikia-gallery-item > img.thumbimage
```

## ⚠️ Important Notes

1. **Rate Limiting:** The script uses a 1 second delay between requests. Do not reduce this delay, out of respect for the Fandom server.

2. **HTML Structure:** The Fandom website may change its HTML structure at any time. If the scraper stops working, the CSS selectors may need to be updated.

3. **Legal:** Scraping is done for educational purposes. Make sure you follow Fandom's Terms of Service.

4. **Data Accuracy:** Some heroes may not have a skin gallery on their page (this results in `total_skins: 0`).

## 🐛 Debugging

If the scraper does not work properly:

1. Open the hero list and a hero page in a browser and inspect the current HTML structure
2. Compare it with the selectors listed above

3. Update the CSS selectors in `scrape_mlbb_heroes.py` to match the latest structure

## 📝 To-Do / Future Improvements

- [ ] Scrape additional data (role, specialty, release date)
- [ ] Scrape hero stats (HP, damage, etc.)
- [ ] Export to other formats (CSV, SQLite)
- [ ] Parallel scraping for faster performance
- [ ] Web interface for displaying the data
- [ ] Incremental updates (scrape only new heroes)

## 👨‍💻 Author

Created for Computing Project - Semester 7

## 📄 License

[MIT License](LICENSE). Copyright (c) 2025 Rifki Aditya Hariyanto. Keep this copyright notice when you copy or reuse the code. The license covers the source code only, not third-party data.

---

**⭐ Tip:** Run the scraper on a stable internet connection for the best results!
