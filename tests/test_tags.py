import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scraper"))
sys.path.insert(0, str(ROOT))
from scrape_tags import apply_tag, match_skins  # noqa: E402
from update import keep_old_tags  # noqa: E402

HEROES = [{"hero_name": "Layla", "skins": [{"skin_name": "Bunny Babe"}, {"skin_name": "Bunny"}]},
          {"hero_name": "Alucard", "skins": [{"skin_name": "Obsidian Blade"}]}]

PAGE = """
<div class="wikia-gallery-item"><img alt="Layla - Bunny Babe January 2017"></div>
<div class="wikia-gallery-item"><img alt="x"><div class="lightbox-caption">Alucard <b>Obsidian Blade</b></div></div>
<div class="wikia-gallery-item"><img alt="Unknown - Skin"></div>
"""


class TagTest(unittest.TestCase):
    def test_match_both_caption_styles(self):
        self.assertEqual(match_skins(PAGE, HEROES),
                         {("Layla", "Bunny Babe"), ("Alucard", "Obsidian Blade")})

    def test_apply_tag_keeps_other_tags(self):
        heroes = [{"hero_name": "A", "skins": [{"skin_name": "x", "tags": ["Legend"]}]}]
        apply_tag(heroes, "Collector", {("A", "x")})
        self.assertEqual(heroes[0]["skins"][0]["tags"], ["Collector", "Legend"])

    def test_old_tag_survives_failed_page(self):
        old = [{"hero_name": "A", "skins": [{"skin_name": "x", "tags": ["Legend"]}]}]
        new = [{"hero_name": "A", "skins": [{"skin_name": "x"}]}]
        keep_old_tags(old, new)
        self.assertEqual(new[0]["skins"][0]["tags"], ["Legend"])


if __name__ == "__main__":
    unittest.main()
