import os
import re
import unittest

BANNED = ("capsule-render", "readme-typing-svg", "vercel.app", "skillicons",
          "shields.io", "streak-stats", "workers.dev")
PROJECT_URLS = (
    "https://github.com/Shivam-044/GridSentinel-Edge",
    "https://github.com/Shivam-044/mini-siem",
    "https://github.com/Shivam-044/Career-Development-Opportunity-Management-System",
)


def readme():
    with open("README.md", encoding="utf-8") as f:
        return f.read()


class ReadmeTests(unittest.TestCase):
    def setUp(self):
        self.text = readme()

    def test_every_local_reference_exists(self):
        refs = re.findall(r'(?:src|href)="([^"]+)"', self.text)
        refs += re.findall(r"\]\(([^)]+)\)", self.text)
        local = [ref for ref in refs if not re.match(r"(https?:|mailto:|#)", ref)]
        self.assertTrue(local, "README should reference local assets")
        for ref in local:
            with self.subTest(ref=ref):
                self.assertTrue(os.path.exists(ref), f"missing {ref}")

    def test_no_banned_third_party_hosts(self):
        for host in BANNED:
            with self.subTest(host=host):
                self.assertNotIn(host, self.text)

    def test_every_img_has_alt(self):
        imgs = re.findall(r"<img\b[^>]*>", self.text)
        self.assertGreaterEqual(len(imgs), 6)
        for tag in imgs:
            with self.subTest(tag=tag[:60]):
                match = re.search(r'alt="([^"]+)"', tag)
                self.assertIsNotNone(match)
                self.assertTrue(match.group(1).strip())

    def test_sections_are_complete_and_ordered(self):
        marks = [
            "01 / ABOUT",
            "02 / SELECTED PROJECTS",
            "03 / CURRENT FOCUS",
            "04 / CONSISTENCY",
        ]
        indexes = [self.text.find(mark) for mark in marks]
        self.assertTrue(all(index >= 0 for index in indexes), indexes)
        self.assertEqual(indexes, sorted(indexes))

    def test_project_links_are_present(self):
        for url in PROJECT_URLS:
            with self.subTest(url=url):
                self.assertIn(f'href="{url}"', self.text)

    def test_project_descriptions_do_not_overstate_features(self):
        self.assertNotIn("GeoIP enrichment", self.text)
        self.assertNotIn("web dashboard", self.text.lower())
        self.assertIn("lab-scale prototype", self.text.lower())
        self.assertIn("not a validated production-grid detection system", self.text.lower())

    def test_careerforge_is_named_correctly(self):
        self.assertIn("CareerForge", self.text)
        self.assertNotIn("Career Development System", self.text)

    def test_contact_links_are_present(self):
        self.assertIn("https://github.com/Shivam-044", self.text)
        self.assertIn("https://www.linkedin.com/in/shivam-kumar-cgc", self.text)
        self.assertIn("mailto:shivamkumar440991@gmail.com", self.text)

    def test_about_is_two_sentences(self):
        start = self.text.index("01 / ABOUT")
        end = self.text.index("assets/chips.svg")
        body = re.sub(r"<[^>]+>|#+", "", self.text[start:end])
        body = body.replace("01 / ABOUT", "")
        sentences = re.findall(r"[.!?](?:\s|$)", body.strip())
        self.assertLessEqual(len(sentences), 2)

    def test_removed_files_stay_removed(self):
        for path in ("profile-3d-contrib", ".github/workflows/profile-3d.yml",
                     ".github/workflows/snake.yml"):
            with self.subTest(path=path):
                self.assertFalse(os.path.exists(path))


if __name__ == "__main__":
    unittest.main()
