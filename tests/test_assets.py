import glob
import os
import re
import unittest
import xml.etree.ElementTree as ET

from scripts import build_cards

ASSETS = sorted(glob.glob("assets/*.svg"))
XMLNS = 'xmlns="http://www.w3.org/2000/svg"'


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def reduced_motion_block(text):
    """Return the body of the @media (prefers-reduced-motion) block, or None."""
    m = re.search(r"@media\s*\(prefers-reduced-motion:\s*reduce\)\s*\{", text)
    if not m:
        return None
    depth, i = 1, m.end()
    while i < len(text) and depth:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return text[m.end():i - 1]


class EverySvgTests(unittest.TestCase):
    def test_assets_exist(self):
        names = {os.path.basename(p) for p in ASSETS}
        for needed in ("hero.svg", "chips.svg", "pulse.svg", "card-gridsentinel.svg",
                       "card-minisiem.svg", "card-careerforge.svg"):
            self.assertIn(needed, names)

    def test_well_formed(self):
        for p in ASSETS:
            with self.subTest(p):
                ET.fromstring(read(p))

    def test_no_script_or_external_refs(self):
        for p in ASSETS:
            with self.subTest(p):
                text = read(p).replace(XMLNS, "")
                self.assertNotIn("<script", text)
                self.assertNotIn("http", text)

    def test_has_reduced_motion_block(self):
        for p in ASSETS:
            with self.subTest(p):
                self.assertIsNotNone(reduced_motion_block(read(p)))

    def test_min_font_size_12(self):
        for p in ASSETS:
            with self.subTest(p):
                text = read(p)
                sizes = [float(s) for s in re.findall(r"font-size:\s*([\d.]+)px", text)]
                sizes += [float(s) for s in re.findall(r'font-size="([\d.]+)"', text)]
                self.assertTrue(sizes, "no font sizes declared")
                self.assertGreaterEqual(min(sizes), 12)

    def test_uses_font_stack(self):
        for p in ASSETS:
            with self.subTest(p):
                self.assertIn('ui-monospace, "JetBrains Mono", Consolas, monospace', read(p))


class HeroTests(unittest.TestCase):
    def setUp(self):
        self.text = read("assets/hero.svg")

    def test_hero_viewbox_and_name(self):
        self.assertIn('viewBox="0 0 900 260"', self.text)
        self.assertIn("SHIVAM KUMAR", self.text)

    def test_hero_reduced_motion_shows_final_frame(self):
        block = reduced_motion_block(self.text)
        rule = re.search(r"\.name\s*\{([^}]*)\}", block)
        self.assertIsNotNone(rule, ".name rule missing in reduced-motion block")
        self.assertIn("opacity:1", rule.group(1).replace(" ", ""))
        self.assertIn("animation:none", rule.group(1).replace(" ", ""))

    def test_hero_loop_is_14s(self):
        self.assertIn("14s", self.text)


class CardTests(unittest.TestCase):
    def test_card_titles(self):
        titles = {c["title"] for c in build_cards.CARDS.values()}
        self.assertEqual(titles, {"GridSentinel-Edge", "Mini-SIEM", "CareerForge"})

    def test_cards_text_is_condensed_readme_copy(self):
        keywords = {"gridsentinel": "anomalous", "minisiem": "GeoIP", "careerforge": "interview"}
        for slug, kw in keywords.items():
            with self.subTest(slug):
                self.assertIn(kw, build_cards.CARDS[slug]["line"])

    def test_card_text_fits(self):
        for slug, c in build_cards.CARDS.items():
            with self.subTest(slug):
                self.assertLessEqual(len(c["title"]), 24)
                self.assertLessEqual(len(c["line"]), 110)
                self.assertLessEqual(len(c["tags"]), 3)

    def test_card_files_match_renderer(self):
        for slug, c in build_cards.CARDS.items():
            with self.subTest(slug):
                self.assertEqual(read(f"assets/card-{slug}.svg"), build_cards.render_card(c))

    def test_card_viewbox(self):
        for slug, c in build_cards.CARDS.items():
            with self.subTest(slug):
                self.assertIn('viewBox="0 0 264 170"', build_cards.render_card(c))


if __name__ == "__main__":
    unittest.main()
