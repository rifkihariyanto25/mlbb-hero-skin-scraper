import json

# Load data
with open("mlbb_heroes.json", "r", encoding="utf-8") as f:
    heroes_data = json.load(f)

# Hitung statistik
total_heroes = len(heroes_data)
total_skins = 0
common_skins = 0
exceptional_skins = 0
deluxe_skins = 0
exquisite_skins = 0
grand_skins = 0
supreme_skins = 0
other_skins = 0

heroes_with_common = []
heroes_with_exceptional = []
heroes_with_deluxe = []
heroes_with_exquisite = []
heroes_with_grand = []
heroes_with_supreme = []

for hero in heroes_data:
    hero_name = hero.get("hero_name", "")
    hero_common_count = 0
    hero_exceptional_count = 0
    hero_deluxe_count = 0
    hero_exquisite_count = 0
    hero_grand_count = 0
    hero_supreme_count = 0

    for skin in hero.get("skins", []):
        total_skins += 1
        category = skin.get("category", "Other")

        if category == "Common":
            common_skins += 1
            hero_common_count += 1
        elif category == "Exceptional":
            exceptional_skins += 1
            hero_exceptional_count += 1
        elif category == "Deluxe":
            deluxe_skins += 1
            hero_deluxe_count += 1
        elif category == "Exquisite":
            exquisite_skins += 1
            hero_exquisite_count += 1
        elif category == "Grand":
            grand_skins += 1
            hero_grand_count += 1
        elif category == "Supreme":
            supreme_skins += 1
            hero_supreme_count += 1
        else:
            other_skins += 1

    if hero_common_count > 0:
        heroes_with_common.append(
            {
                "name": hero_name,
                "common_count": hero_common_count,
                "total_count": len(hero.get("skins", [])),
            }
        )

    if hero_exceptional_count > 0:
        heroes_with_exceptional.append(
            {
                "name": hero_name,
                "exceptional_count": hero_exceptional_count,
                "total_count": len(hero.get("skins", [])),
            }
        )

    if hero_deluxe_count > 0:
        heroes_with_deluxe.append(
            {
                "name": hero_name,
                "deluxe_count": hero_deluxe_count,
                "total_count": len(hero.get("skins", [])),
            }
        )

    if hero_exquisite_count > 0:
        heroes_with_exquisite.append(
            {
                "name": hero_name,
                "exquisite_count": hero_exquisite_count,
                "total_count": len(hero.get("skins", [])),
            }
        )

    if hero_grand_count > 0:
        heroes_with_grand.append(
            {
                "name": hero_name,
                "grand_count": hero_grand_count,
                "total_count": len(hero.get("skins", [])),
            }
        )

    if hero_supreme_count > 0:
        heroes_with_supreme.append(
            {
                "name": hero_name,
                "supreme_count": hero_supreme_count,
                "total_count": len(hero.get("skins", [])),
            }
        )

# Print statistik
print("=" * 60)
print("STATISTIK DATASET MLBB HEROES")
print("=" * 60)
print(f"\n📊 Total Heroes: {total_heroes}")
print(f"📊 Total Skins: {total_skins}")
print(f"   ├─ Common Skins: {common_skins} ({common_skins/total_skins*100:.1f}%)")
print(
    f"   ├─ Exceptional Skins: {exceptional_skins} ({exceptional_skins/total_skins*100:.1f}%)"
)
print(f"   ├─ Deluxe Skins: {deluxe_skins} ({deluxe_skins/total_skins*100:.1f}%)")
print(
    f"   ├─ Exquisite Skins: {exquisite_skins} ({exquisite_skins/total_skins*100:.1f}%)"
)
print(f"   ├─ Grand Skins: {grand_skins} ({grand_skins/total_skins*100:.1f}%)")
print(f"   ├─ Supreme Skins: {supreme_skins} ({supreme_skins/total_skins*100:.1f}%)")
print(f"   └─ Other Skins: {other_skins} ({other_skins/total_skins*100:.1f}%)")

print(f"\n👥 Heroes dengan Common Skins: {len(heroes_with_common)}")
print(f"👥 Heroes dengan Exceptional Skins: {len(heroes_with_exceptional)}")
print(f"👥 Heroes dengan Deluxe Skins: {len(heroes_with_deluxe)}")
print(f"👥 Heroes dengan Exquisite Skins: {len(heroes_with_exquisite)}")
print(f"👥 Heroes dengan Grand Skins: {len(heroes_with_grand)}")
print(f"👥 Heroes dengan Supreme Skins: {len(heroes_with_supreme)}")

# Sort by common count
heroes_with_common.sort(key=lambda x: x["common_count"], reverse=True)

print("\n🏆 Top 10 Heroes dengan Common Skins terbanyak:")
for i, hero in enumerate(heroes_with_common[:10], 1):
    print(
        f"   {i:2}. {hero['name']:20} - {hero['common_count']} Common / {hero['total_count']} Total"
    )

# Sort by exceptional count
heroes_with_exceptional.sort(key=lambda x: x["exceptional_count"], reverse=True)

print("\n🏆 Top 10 Heroes dengan Exceptional Skins terbanyak:")
for i, hero in enumerate(heroes_with_exceptional[:10], 1):
    print(
        f"   {i:2}. {hero['name']:20} - {hero['exceptional_count']} Exceptional / {hero['total_count']} Total"
    )

# Sort by deluxe count
heroes_with_deluxe.sort(key=lambda x: x["deluxe_count"], reverse=True)

print("\n🏆 Top 10 Heroes dengan Deluxe Skins terbanyak:")
for i, hero in enumerate(heroes_with_deluxe[:10], 1):
    print(
        f"   {i:2}. {hero['name']:20} - {hero['deluxe_count']} Deluxe / {hero['total_count']} Total"
    )

# Sort by exquisite count
heroes_with_exquisite.sort(key=lambda x: x["exquisite_count"], reverse=True)

print("\n🏆 Top 10 Heroes dengan Exquisite Skins terbanyak:")
for i, hero in enumerate(heroes_with_exquisite[:10], 1):
    print(
        f"   {i:2}. {hero['name']:20} - {hero['exquisite_count']} Exquisite / {hero['total_count']} Total"
    )

# Sort by grand count
heroes_with_grand.sort(key=lambda x: x["grand_count"], reverse=True)

print("\n🏆 Top 10 Heroes dengan Grand Skins terbanyak:")
for i, hero in enumerate(heroes_with_grand[:10], 1):
    print(
        f"   {i:2}. {hero['name']:20} - {hero['grand_count']} Grand / {hero['total_count']} Total"
    )

# Sort by supreme count
heroes_with_supreme.sort(key=lambda x: x["supreme_count"], reverse=True)

print("\n🏆 Top 10 Heroes dengan Supreme Skins terbanyak:")
for i, hero in enumerate(heroes_with_supreme[:10], 1):
    print(
        f"   {i:2}. {hero['name']:20} - {hero['supreme_count']} Supreme / {hero['total_count']} Total"
    )

print("\n✅ Dataset telah berhasil diupdate dengan kategori Common!")
print("=" * 60)
