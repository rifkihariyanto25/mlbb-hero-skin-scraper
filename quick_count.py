import json

with open("mlbb_heroes.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# Count by category
categories = {}
for hero in data:
    for skin in hero.get("skins", []):
        cat = skin.get("category", "Other")
        categories[cat] = categories.get(cat, 0) + 1

print("Current dataset statistics:")
print("=" * 40)
for cat in sorted(categories.keys()):
    print(f"{cat:15}: {categories[cat]:3}")
print("=" * 40)
print(f"{'TOTAL':15}: {sum(categories.values()):3}")
