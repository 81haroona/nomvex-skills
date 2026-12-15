"""Verify the distinct static previews and links on the shared exercises."""
from html.parser import HTMLParser
from pathlib import Path
import struct
import unittest

from build_site import BASE, build

ROOT = Path(__file__).resolve().parents[1]
ROUTES = {"resume": "resume", "developers": "skills/session-resume/0",
          "founders": "skills/scope-change/0", "creators": "skills/template-check/0",
          "coaches": "skills/practice-rotation/0"}


class Preview(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta = {}
        self.languages = {}
        self.tags = []
        self.data = {}

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        fields = dict(attrs)
        if tag == "html":
            self.data = fields
        if tag == "meta" and "property" in fields:
            prop = fields["property"]
            if prop in self.meta:
                raise ValueError(prop)
            self.meta[prop] = fields["content"]
        if tag == "link" and fields.get("rel") == "alternate":
            self.languages[fields["hreflang"]] = fields["href"]
        if tag == "link" and fields.get("rel") == "canonical":
            self.meta["canonical"] = fields["href"]


class SharedExamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = build()

    def test_route_language_and_canonical(self):
        titles = set()
        for name, route in ROUTES.items():
            for lang, loc in (("en", "en_US"), ("fr", "fr_FR")):
                path = f"{name}-{lang}.html"
                page = Preview()
                page.feed(self.files[path].decode())
                with self.subTest(path=path):
                    self.assertEqual(page.data["lang"], lang)
                    self.assertEqual(page.data["data-entry"], lang + "/" + route)
                    self.assertEqual(page.meta["og:url"], BASE + path)
                    self.assertEqual(page.meta["canonical"], BASE + path)
                    self.assertEqual(page.meta["og:locale"], loc)
                    self.assertTrue(page.meta["og:description"])
                    self.assertEqual(page.tags.count("h1"), 1)
                    self.assertEqual(page.tags.count("dd"), 3)
                    self.assertEqual(page.tags.count("title"), 1)
                    self.assertEqual(page.languages, {lc: f"{BASE}{name}-{lc}.html" for lc in ("en", "fr")})
                    titles.add(page.meta["og:title"])
        self.assertEqual(len(titles), 10)

    def test_preview_images(self):
        for name in ROUTES:
            for lang in ("fr", "en"):
                stem = f"{name}-{lang}"
                page = Preview()
                page.feed(self.files[stem + ".html"].decode())
                art = "cards/" + stem + ".png"
                self.assertEqual(page.meta["og:image"], BASE + art)
                self.assertTrue(page.meta["og:image:alt"])
                raw = (ROOT / "docs" / art).read_bytes()
                self.assertEqual(raw[:8], b"\x89PNG\r\n\x1a\n")
                self.assertEqual(struct.unpack(">II", raw[16:24]), (1200, 630))
                self.assertLess(len(raw), 500_000)
