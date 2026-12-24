import glob
import os
import re
import textwrap
import unittest
import xml.etree.ElementTree as ET

from scripts import build_cards

ASSETS = sorted(glob.glob("assets/*.svg"))
XMLNS = 'xmlns="http://www.w3.org/2000/svg"'


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def reduced_motion_block(text):
    """Return the body of the reduced-motion media query, or None."""
    match = re.search(r"@media\s*\(prefers-reduced-motion:\s*reduce\)\s*\{", text)
    if not match:
        return None
    depth, index = 1, match.end()
    while index < len(text) and depth:
        depth += {"{": 1, "}": -1}.get(text[index], 0)
        index += 1
    return text[match.end():index - 1]


class EverySvgTests(unittest.TestCase):
    def test_assets_exist(self):
        names = {os.path.basename(path) for path in ASSETS}
        for needed in ("hero.svg", "chips.svg", "pulse.svg", "card-gridsentinel.svg",
                       "card-minisiem.svg", "card-careerforge.svg"):
            self.assertIn(needed, names)

    def test_well_formed(self):
        for path in ASSETS:
            with self.subTest(path=path):
                ET.fromstring(read(path))

    def test_no_script_or_external_refs(self):
        for path in ASSETS:
            with self.subTest(path=path):
                text = read(path).replace(XMLNS, "")
                self.assertNotIn("<script", text)
                self.assertNotIn("http", text)

    def test_every_asset_respects_reduced_motion(self):
        for path in ASSETS:
            with self.subTest(path=path):
                self.assertIsNotNone(reduced_motion_block(read(path)))

    def test_min_font_size_12(self):
        for path in ASSETS:
            with self.subTest(path=path):
                text = read(path)
                sizes = [float(value) for value in re.findall(r"font-size:\s*([\d.]+)px", text)]
                sizes += [float(value) for value in re.findall(r'font-size="([\d.]+)"', text)]
                self.assertTrue(sizes, "no font sizes declared")
                self.assertGreaterEqual(min(sizes), 12)

    def test_uses_font_stack(self):
        for path in ASSETS:
            with self.subTest(path=path):
                self.assertIn('ui-monospace, "JetBrains Mono", Consolas, monospace', read(path))


class HeroTests(unittest.TestCase):
    def setUp(self):
        self.text = read("assets/hero.svg")

    def test_hero_viewbox_and_name(self):
        self.assertIn('viewBox="0 0 900 260"', self.text)
        self.assertIn("SHIVAM KUMAR", self.text)

    def test_hero_reduced_motion_shows_static_name(self):
        block = reduced_motion_block(self.text)
        rule = re.search(r"\.name\s*\{([^}]*)\}", block)
        self.assertIsNotNone(rule, ".name rule missing in reduced-motion block")
        self.assertIn("opacity:1", rule.group(1).replace(" ", ""))
        self.assertIn("animation:none", rule.group(1).replace(" ", ""))

    def test_hero_animation_is_looped(self):
        self.assertIn("stage 14s linear infinite", self.text)
        self.assertIn("flow 6s linear infinite", self.text)


class CardTests(unittest.TestCase):
    def test_card_titles(self):
        titles = {card["title"] for card in build_cards.CARDS.values()}
        self.assertEqual(titles, {"GridSentinel-Edge", "Mini-SIEM", "CareerForge"})

    def test_project_card_copy_matches_current_scope(self):
        grid = build_cards.CARDS["gridsentinel"]
        mini = build_cards.CARDS["minisiem"]
        career = build_cards.CARDS["careerforge"]

        self.assertIn("anomaly detection", grid["line"].lower())
        self.assertIn("telemetry", grid["line"].lower())
        self.assertIn("SSH logs", mini["line"])
        self.assertIn("failed logins", mini["line"])
        self.assertIn("IPv4", mini["tags"])
        self.assertNotIn("GeoIP", mini["line"])
        self.assertNotIn("dashboard", mini["line"].lower())
        self.assertIn("applications", career["line"].lower())
        self.assertIn("interviews", career["line"].lower())

    def test_card_text_and_tags_fit(self):
        for slug, card in build_cards.CARDS.items():
            with self.subTest(slug=slug):
                self.assertLessEqual(len(card["title"]), 24)
                self.assertLessEqual(len(card["line"]), 110)
                self.assertLessEqual(len(card["tags"]), build_cards.MAX_TAGS)
                tag_right = 24 + sum(
                    len(tag) * build_cards.TAG_CHAR + 18 for tag in card["tags"]
                ) + 8 * (len(card["tags"]) - 1)
                self.assertLessEqual(tag_right, build_cards.TAG_RIGHT)
                self.assertLessEqual(
                    len(textwrap.wrap(card["line"], build_cards.WRAP)),
                    build_cards.MAX_LINES,
                )

    def test_card_files_match_renderer(self):
        for slug, card in build_cards.CARDS.items():
            with self.subTest(slug=slug):
                self.assertEqual(read(f"assets/card-{slug}.svg"), build_cards.render_card(card))

    def test_card_viewbox(self):
        for card in build_cards.CARDS.values():
            self.assertIn('viewBox="0 0 264 170"', build_cards.render_card(card))


if __name__ == "__main__":
    unittest.main()
