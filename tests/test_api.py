"""Run with: python -m unittest discover tests"""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from build_api import build, read, slugify  # noqa: E402


def snapshot(folder):
    return {p.relative_to(folder).as_posix(): read(p) for p in folder.rglob("*.json")}


class ApiTest(unittest.TestCase):
    def test_slugs(self):
        self.assertEqual(slugify("Chang'e"), "change")
        self.assertEqual(slugify("X.Borg"), "x-borg")
        self.assertEqual(slugify("Yi Sun-shin"), "yi-sun-shin")

    def test_api_folder_is_up_to_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "api"
            build(read(ROOT / "mlbb_heroes.json"), read(ROOT / "mlbb_ranks.json"), out)
            self.assertEqual(snapshot(out), snapshot(ROOT / "api"),
                             "api/ is outdated, run: python tools/build_api.py")

    def test_category_endpoints(self):
        heroes = [{"hero_name": "A", "skins": [
            {"skin_name": "x", "skin_image": "u", "category": "Common", "tags": ["Collector"]},
            {"skin_name": "y", "skin_image": "u"},
        ]}]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "api"
            build(heroes, [], out)
            self.assertEqual([s["name"] for s in read(out / "categories" / "common.json")], ["x"])
            self.assertEqual(read(out / "index.json")["categories"], ["common"])
            self.assertEqual([s["name"] for s in read(out / "tags" / "collector.json")], ["x"])


if __name__ == "__main__":
    unittest.main()
