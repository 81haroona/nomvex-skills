"""Regressions for stable, localized examples and their public links."""
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import unittest
from xml.etree import ElementTree

from build_site import BASE, LANGS, build

ROOT = Path(__file__).resolve().parents[1]


class Index(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.tags = []
        self.locale = None

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        fields = dict(attrs)
        if tag == "a":
            self.links.append(fields["href"])
        if tag == "html":
            self.locale = (fields["lang"], fields["dir"])


class ExamplePages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = build()
        js = cls.files["catalog.js"].decode()
        cls.catalog = json.loads(js.split("const CATALOG = ", 1)[1].strip().removesuffix(";"))

    def test_published_files_match_sources(self):
        for name, payload in self.files.items():
            self.assertEqual((ROOT / "docs" / name).read_bytes(), payload, name)

    def test_permalinks_across_languages(self):
        for lang in LANGS:
            page = Index()
            page.feed(self.files[f"examples-{lang}.html"].decode())
            self.assertEqual(page.locale, (lang, "rtl" if lang == "ar" else "ltr"))
            self.assertFalse({"script", "iframe", "form", "object"}.intersection(page.tags))
            expected = [f"./#{lang}/skills/{key}/{i}" for key, entry in self.catalog.items()
                        for i, _ in enumerate(entry["cases"]["en"])]
            self.assertEqual([link for link in page.links if "/skills/" in link], expected)
            self.assertEqual(page.tags.count("details"), len(expected))

    def test_source_bytes_and_translated_boundaries(self):
        for slug, entry in self.catalog.items():
            source = ROOT / f"skills/nomvex-{slug}/SKILL.md"
            self.assertEqual(source.read_bytes(), entry["skill"].encode())
            self.assertEqual(entry["cases"].keys(), LANGS.keys())
            for lang in LANGS:
                for (_, ref), (_, actual) in zip(entry["cases"]["en"], entry["cases"][lang]):
                    if ref.startswith(("UNKNOWN.", "HOLD.")):
                        self.assertEqual(ref.split(".")[0], actual.split(".")[0])

    def test_assets_use_content_hashes(self):
        for path, body in self.files.items():
            if not path.endswith(".html"):
                continue
            names = ["site.css"]
            if path == "memory.html":
                names = ["memory.css", "memory.js"]
            elif not path.startswith("examples-"):
                names.extend(["app.js", "engine.js", "catalog.js"])
            for name in names:
                original = (ROOT / "docs" / name).read_bytes()
                fingerprint = hashlib.sha256(original).hexdigest()[:16]
                self.assertIn(f'"{name}?v={fingerprint}"', body.decode())

    def test_sitemap(self):
        urls = ElementTree.fromstring(self.files["sitemap.xml"]).findall(".//{*}loc")
        self.assertCountEqual([node.text for node in urls],
                              [BASE] + [BASE + p for p in self.files if p.endswith(".html") and p != "index.html"])
