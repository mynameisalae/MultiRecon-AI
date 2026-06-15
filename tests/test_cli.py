from __future__ import annotations

import unittest

from multiRecon.main import _resolve_formats


class CliFormatTests(unittest.TestCase):
    def test_json_is_default_format(self) -> None:
        self.assertEqual(_resolve_formats(None), ["json"])

    def test_additional_formats_keep_json(self) -> None:
        self.assertEqual(_resolve_formats(["md", "pdf"]), ["json", "md", "pdf"])

    def test_duplicate_json_is_not_repeated(self) -> None:
        self.assertEqual(_resolve_formats(["json", "md", "json"]), ["json", "md"])


if __name__ == "__main__":
    unittest.main()
