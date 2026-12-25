import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scraper"))
from scrape_categories import apply_categories  # noqa: E402


class CategoryTest(unittest.TestCase):
    def test_higher_category_wins_and_failed_page_keeps_value(self):
        heroes = [{"hero_name": "A", "skins": [{"skin_name": "x"},
                                               {"skin_name": "y", "category": "Grand"},
                                               {"skin_name": "z", "category": "Deluxe"}]}]
        apply_categories(heroes, {"Common": {("A", "x")}, "Supreme": {("A", "x")},
                                  "Grand": set(), "Deluxe": {("A", "x")}})
        self.assertEqual([s["category"] for s in heroes[0]["skins"]],
                         ["Supreme", "Grand", "Other"])


if __name__ == "__main__":
    unittest.main()
