"""Tests for photo credit sidecars and the treatment-motion closing card.

Run: .venv/bin/python scripts/test_photo_credits.py   (standard library only)
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "examples" / "treatment-motion"))
from photo_credits import CreditError, load_credit  # noqa: E402
import prepare  # noqa: E402

GOOD = {"creator": "Jane Doe", "source_url": "https://commons.wikimedia.org/wiki/File:X.jpg",
        "license": "CC BY-SA 4.0", "license_url": "https://creativecommons.org/licenses/by-sa/4.0/"}


class SidecarTests(unittest.TestCase):
    def load(self, data):
        with tempfile.TemporaryDirectory() as tmp:
            photo = Path(tmp) / "p.jpg"
            photo.touch()
            if data is not None:
                (Path(tmp) / "p.credit.json").write_text(data if isinstance(data, str) else json.dumps(data))
            return load_credit(photo)

    def rejects(self, data, needle):
        with self.assertRaises(CreditError) as cm:
            self.load(data)
        self.assertIn(needle, str(cm.exception))

    def test_valid(self):
        self.assertEqual(self.load(GOOD), GOOD)
        self.assertEqual(self.load({**GOOD, "license_url": ""})["creator"], "Jane Doe")

    def test_missing_file_and_bad_json(self):
        self.rejects(None, "is missing")
        self.rejects("{", "not readable JSON")
        self.rejects("[]", "JSON object")

    def test_fields_must_be_nonblank_strings(self):
        self.rejects({**GOOD, "creator": {"name": "x"}}, "creator must be a nonblank string")
        self.rejects({**GOOD, "license": 4}, "license must be a nonblank string")
        self.rejects({**GOOD, "creator": "  "}, "creator must be a nonblank string")
        self.rejects({k: v for k, v in GOOD.items() if k != "license"}, "missing license")
        self.rejects({**GOOD, "creator": "a\nb"}, "single line")

    def test_urls_need_http_scheme_and_host(self):
        for bad in ("https://", "ftp://example.org/x", "example.org/x", "https:///path", "javascript:alert(1)"):
            self.rejects({**GOOD, "source_url": bad}, "source_url")
        self.rejects({**GOOD, "license_url": "http:/x"}, "license_url")
        self.rejects({**GOOD, "source_url": "https://[::1"}, "not a valid URL")


class ClosingCardTests(unittest.TestCase):
    def test_every_line_fits_the_card(self):
        long_names = [{"creator": "National Institute of Dental and Craniofacial Research", "license": "Public domain"},
                      {"creator": "Wellcome Collection Digital Imaging Unit", "license": "CC BY 4.0"}]
        cases = [[], [{"creator": "Jane Doe", "license": "CC BY 4.0"}], long_names,
                 [{"creator": "W" * 60, "license": "Creative Commons Attribution-ShareAlike 4.0 International"}],
                 [{"creator": c, "license": l} for c, l in zip("ABCD", ("CC0", "CC BY 4.0", "CC BY-SA 3.0", "CC BY-SA 4.0"))]]
        for supplied in cases:
            card = prepare.on_screen(supplied)
            for key, text in card.items():
                self.assertTrue(prepare.fits(text, key), (key, text))

    def test_short_credits_are_shown_in_full(self):
        card = prepare.on_screen([{"creator": "Jane Doe", "license": "CC BY 4.0"}])
        self.assertEqual(card["title"], "Photos · Jane Doe")
        self.assertEqual(card["line"], "CC BY 4.0")

    def test_long_credits_become_compact(self):
        card = prepare.on_screen([{"creator": "National Institute of Dental and Craniofacial Research", "license": "Public domain"},
                                  {"creator": "Wellcome Collection Digital Imaging Unit", "license": "CC BY 4.0"}])
        self.assertEqual(card["title"], "Photos · 2 credited sources")
        self.assertIn("C_credits.txt", card["small"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
