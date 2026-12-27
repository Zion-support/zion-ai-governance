import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOCALES = ("en", "pt", "es", "fr", "de")
FREE = "https://ziontechgroup.com/en/discovery/#dq"

class Landing(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids = []
        self.hrefs = []
        self.elements = []
        self.feed(html)
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.elements.append((tag, attrs))
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "a" and "href" in attrs:
            self.hrefs.append(attrs["href"])

class GovernanceGuide(unittest.TestCase):
    def setUp(self):
        self.html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.md = (ROOT / "README.md").read_text(encoding="utf-8")
        self.landing = Landing(self.html)
        self.network_docs = [(ROOT / name).read_text(encoding="utf-8") for name in ("NETWORK.md", "ZION_APP_NETWORK.md")]

    def test_free_discovery(self):
        self.assertNotIn("$99", self.html + self.md)
        self.assertNotIn("8x214o8NW35l5Xp3hm4ZG0b", self.html + self.md)
        self.assertGreaterEqual(self.landing.hrefs.count(FREE), 3)
        self.assertIn(FREE, self.md)
        for href in self.landing.hrefs:
            if "/discovery/" in href:
                self.assertEqual(href, FREE)

    def test_published_paid_plan_links_and_scope(self):
        plans = "https://ziontechgroup.com/en/plans/"
        consulting = "https://buy.stripe.com/4gM14ofck0Xd1H94lq4ZG08"
        starter = "https://buy.stripe.com/eVqcN6fck5dtfxZdW04ZR26"
        paid_links = [href for href in self.landing.hrefs if href.startswith("https://buy.stripe.com/")]
        self.assertCountEqual(paid_links, [consulting, starter])
        self.assertIn(plans, self.landing.hrefs)
        for href in (plans, consulting, starter):
            self.assertIn(href, self.md)
        for doc in (self.html, self.md, *self.network_docs):
            for obsolete in ("$99", "8x214o8NW35l5Xp3hm4ZG0b", "ZG06"):
                self.assertNotIn(obsolete, doc)
        for obsolete in ("Full governance review", "1 compliance framework"):
            self.assertNotIn(obsolete, self.html + self.md)
        self.assertIn("<li>Strategy</li><li>Roadmap</li><li>3 sessions</li>", self.html)
        self.assertIn("<li>1 automation</li><li>30 days support</li>", self.html)
        self.assertEqual(self.html.count("<li>Scope agreed with the team</li>"), 2)
        self.assertIn("Consulting $499 USD", self.md)
        self.assertIn("Starter $2,500 USD", self.md)
        for doc in (self.html, self.md):
            self.assertIn("automatic governance review or legal certification", doc)

    def test_localized_resources(self):
        for locale in LOCALES:
            with self.subTest(locale=locale):
                guide = f"https://ziontechgroup.com/{locale}/ai-governance-checklist/"
                discovery = f"https://ziontechgroup.com/{locale}/discovery/#dq"
                self.assertIn(guide, self.landing.hrefs)
                self.assertIn(guide, self.md)
                self.assertIn(discovery, self.md)
                for doc in self.network_docs:
                    self.assertIn(guide, doc)
                    self.assertIn(discovery, doc)
                    self.assertNotIn("Live app:", doc)

    def test_internal_targets_and_accessibility(self):
        self.assertEqual(len(self.landing.ids), len(set(self.landing.ids)))
        for href in self.landing.hrefs:
            if href.startswith("#"):
                self.assertIn(href[1:], self.landing.ids)
        self.assertIn("#main", self.landing.hrefs)
        self.assertIn("a:focus-visible", self.html)
        menu = next(a for tag, a in self.landing.elements if tag == "button" and a.get("class") == "menu")
        self.assertEqual(menu.get("aria-expanded"), "false")
        self.assertIn(menu.get("aria-controls"), self.landing.ids)
        self.assertEqual(menu.get("type"), "button")
        self.assertIn("setAttribute('aria-expanded'", menu.get("onclick", ""))

    def test_planning_not_compliance_guarantee(self):
        self.assertIn("does not establish compliance or perform automated audits", self.html)
        self.assertIn("not legal advice", self.html)
        self.assertNotIn("Faster audit prep", self.html)
        self.assertNotIn("Full compliance path", self.html)
        self.assertNotIn("24/7</strong>", self.html)

if __name__ == "__main__":
    unittest.main()
