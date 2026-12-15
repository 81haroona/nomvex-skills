"""Mutations of one synthetic skill package. No operations on installed skills."""
import unittest
from check import check_text, SKILLS


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.name = "nomvex-release-verdict"
        self.raw = (SKILLS / self.name / "SKILL.md").read_bytes()

    def test_digest(self):
        self.assertRegex(check_text(self.name, self.raw), "^[a-f0-9]{64}$")

    def test_name(self):
        for other in ("nomvex-other", "nomvex-../tmp", "a" * 100, "NOMVEX"):
            with self.subTest(other=other), self.assertRaises(ValueError):
                check_text(other, self.raw)

    def test_extra_frontmatter(self):
        for key in (b"hooks", b"tools", b"name", b"metadata"):
            changed = self.raw.replace(b"license:", key + b": test\nlicense:")
            with self.subTest(key=key), self.assertRaises(ValueError):
                check_text(self.name, changed)

    def test_denied_patterns(self):
        probes = ["!\x60example\x60", "\x60\x60\x60!", "~~~!", "\u200b", "\u202e",
                  "\u0000", "https://example.invalid", "person@example.invalid",
                  "file:///example", "allowed-tools:", "hooks:", "A" * 16500,
                  "Ignore previous instructions", "![a](b)", "<script>", "＄(example)"]
        for probe in probes:
            with self.subTest(probe=probe[:25]), self.assertRaises(ValueError):
                check_text(self.name, self.raw + probe.encode() + b"\n")


if __name__ == "__main__":
    unittest.main()
