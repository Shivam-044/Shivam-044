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
        local = [r for r in refs if not re.match(r"(https?:|mailto:|#)", r)]
        self.assertTrue(local, "README should reference local assets")
        for r in local:
            with self.subTest(r):
                self.assertTrue(os.path.exists(r), f"missing {r}")

    def test_no_banned_third_party_hosts(self):
        for host in BANNED:
            with self.subTest(host):
                self.assertNotIn(host, self.text)

    def test_every_img_has_alt(self):
        imgs = re.findall(r"<img\b[^>]*>", self.text)
        self.assertGreaterEqual(len(imgs), 6)
        for tag in imgs:
            with self.subTest(tag[:60]):
                m = re.search(r'alt="([^"]+)"', tag)
                self.assertIsNotNone(m)
                self.assertTrue(m.group(1).strip())

    def test_sections_in_order(self):
        marks = ["01 / ABOUT", "02 / BEST WORK", "03 / CONSISTENCY"]
        idx = [self.text.find(m) for m in marks]
        self.assertTrue(all(i >= 0 for i in idx), idx)
        self.assertEqual(idx, sorted(idx))

    def test_three_project_links(self):
        for url in PROJECT_URLS:
            with self.subTest(url):
                self.assertIn(f'href="{url}"', self.text)

    def test_careerforge_named(self):
        self.assertIn("CareerForge", self.text)
        self.assertNotIn("Career Development System", self.text)

    def test_link_row_present(self):
        self.assertIn("https://github.com/Shivam-044", self.text)
        self.assertIn("https://www.linkedin.com/in/shivam-kumar-cgc", self.text)
        self.assertIn("mailto:shivamkumar440991@gmail.com", self.text)

    def test_about_is_short(self):
        start = self.text.index("01 / ABOUT")
        end = self.text.index("assets/chips.svg")
        body = re.sub(r"<[^>]+>|`|#+", "", self.text[start:end])
        body = body.replace("01 / ABOUT", "")
        sentences = re.findall(r"[.!?](?:\s|$)", body.strip())
        self.assertLessEqual(len(sentences), 2)

    def test_removed_files_gone(self):
        for path in ("profile-3d-contrib", ".github/workflows/profile-3d.yml",
                     ".github/workflows/snake.yml"):
            with self.subTest(path):
                self.assertFalse(os.path.exists(path))


if __name__ == "__main__":
    unittest.main()
