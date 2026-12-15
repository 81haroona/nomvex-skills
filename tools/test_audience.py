"""Offline tests with fictional GitHub REST release data."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
import sys
import unittest
from unittest.mock import patch

from audience import LIMIT, MAX_SAFE, main, snapshot, summarize

ROLES = ("developers", "founders", "creators", "coaches")


def release():
    assets = [
        {"id": 20 + i, "name": f"nomvex-{role}.md", "state": "uploaded",
         "size": 500 + i, "download_count": i * 5} for i, role in enumerate(ROLES)
    ]
    assets.append({"id": 31, "name": "SHA256SUMS", "state": "uploaded",
                   "size": 300, "download_count": 1000})
    return {"id": 14, "draft": False, "tag_name": "v1.1.0", "assets": assets}


def read(data):
    return snapshot(io.BytesIO(json.dumps(data).encode()))


class Audience(unittest.TestCase):
    def test_distinct_releases_never_have_a_shared_baseline(self):
        older = release()
        for version in ("v1.2.0", "v1.2.1"):
            newer = {**older, "tag_name": version}
            for row in summarize(read(newer), read(older)).values():
                self.assertEqual(row["status"], "replaced")
                self.assertIsNone(row["delta"])
            older = newer

    def test_exact_tracks_zero_and_extra_asset(self):
        data = release()
        data["assets"].reverse()
        report = summarize(read(data))
        self.assertEqual(tuple(report), ROLES)
        self.assertEqual(report["developers"],
                         {"downloads": 0, "delta": None, "status": "no-baseline"})
        self.assertEqual(report["coaches"]["downloads"], 15)

    def test_changes_are_independent(self):
        data = release()
        data["assets"][0]["download_count"] = 4
        data["assets"][1]["download_count"] = 1
        data["assets"][2]["id"] = 70
        result = summarize(read(data), read(release()))
        self.assertEqual([r["delta"] for r in result.values()], [4, None, None, 0])
        self.assertEqual([r["status"] for r in result.values()],
                         ["comparable", "unknown", "replaced", "comparable"])

    def test_size_and_release_changes(self):
        data = release()
        data["assets"][0]["size"] += 1
        result = summarize(read(data), read(release()))
        self.assertEqual(result["developers"]["status"], "replaced")
        self.assertIsNone(result["developers"]["delta"])
        data["id"] += 1
        result = summarize(read(data), read(release()))
        self.assertTrue(all(r["status"] == "replaced" and r["delta"] is None
                            for r in result.values()))

    def test_ambiguous_names_and_ids(self):
        for key, value in (("id", 20), ("name", "nomvex-developers.md"),
                           ("name", "NOMVEX-DEVELOPERS.md"), ("name", " ")):
            data = release()
            data["assets"][-1][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                read(data)

    def test_release_and_asset_contract(self):
        data = release()
        for key, value in (("tag_name", "v1.0.0"), ("draft", True), ("draft", 0),
                           ("assets", data["assets"][1:]), ("assets", {}),
                           ("id", None), ("id", True), ("id", MAX_SAFE + 1)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                read({**data, key: value})
        for key in ("id", "state", "download_count", "size", "name"):
            broken = release()
            del broken["assets"][0][key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                read(broken)
        data["assets"][1]["state"] = "new"
        with self.assertRaises(ValueError):
            read(data)

    def test_integer_limits(self):
        for key in ("id", "size", "download_count"):
            data = release()
            data["assets"][0][key] = MAX_SAFE
            read(data)
            for bad in [None, "5", True, False, 4.0, -1, MAX_SAFE + 1]:
                data["assets"][0][key] = bad
                with self.subTest(key=key, value=bad), self.assertRaises(ValueError):
                    read(data)
            if key != "download_count":
                data["assets"][0][key] = 0
                with self.assertRaises(ValueError):
                    read(data)

    def test_ambiguous_json_and_input_limits(self):
        raw = json.dumps(release()).encode()
        for bad in (b'{"id": 1,' + raw[1:],
                    raw.replace(b'"id": 20', b'"id": 11, "\\u0069d": 20'),
                    b'{"x": NaN,' + raw[1:], raw + b"{}", raw + b" " * LIMIT,
                    b"null", b"[]", bytes([128])):
            with self.assertRaises(ValueError):
                snapshot(io.BytesIO(bad))
        snapshot(io.BytesIO(raw.ljust(LIMIT)))

    def test_cli_reads_local_snapshot_and_shows_only_counts(self):
        data = release()
        data["body"] = "PRIVATE-MARKER"
        data["assets"][2]["download_count"] += 8
        out, err = io.StringIO(), io.StringIO()
        with (io.TextIOWrapper(io.BytesIO(json.dumps(data).encode())) as stream,
              patch.object(sys, "stdin", stream), redirect_stdout(out), redirect_stderr(err),
              patch("audience.Path.is_file", return_value=True),
              patch("audience.Path.open", return_value=io.BytesIO(json.dumps(release()).encode()))):
            self.assertEqual(main(["--baseline", "before.json"]), 0)
        self.assertEqual(err.getvalue(), "")
        self.assertNotIn("PRIVATE-MARKER", out.getvalue())
        self.assertEqual(json.loads(out.getvalue())["creators"],
                         {"downloads": 18, "delta": 8, "status": "comparable"})

    def test_cli_makes_no_input_visible_on_error(self):
        for args in ([], ["--baseline", "PRIVATE-MARKER-does-not-exist"], ["PRIVATE-MARKER"]):
            out, err = io.StringIO(), io.StringIO()
            stream = io.TextIOWrapper(io.BytesIO(b"PRIVATE-MARKER"))
            with patch.object(sys, "stdin", stream), redirect_stdout(out), redirect_stderr(err):
                self.assertEqual(main(args), 2)
            self.assertEqual(out.getvalue(), "")
            self.assertNotIn("PRIVATE-MARKER", err.getvalue())
            stream.close()


if __name__ == "__main__":
    unittest.main()
