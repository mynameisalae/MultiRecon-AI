from __future__ import annotations

import asyncio
import json
import tempfile
import unittest
from pathlib import Path

from multiRecon.reports.generator import ReportGenerator
from multiRecon.state import new_mission_state


class ReportGeneratorTests(unittest.TestCase):
    def test_generates_markdown_json_and_pdf(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            state = new_mission_state(
                target="example.com",
                scope=["example.com"],
                mission_type="passive",
                output_formats=["md", "json", "pdf"],
            )
            state["completed_agents"] = ["osint", "dns"]
            state["correlations"] = [
                {
                    "risk": "info",
                    "title": "No correlated risks identified",
                    "evidence": ["Unit test fixture."],
                    "recommendation": "Review manually.",
                }
            ]
            generator = ReportGenerator(output_dir=Path(tmpdir))

            paths = asyncio.run(generator.generate(state, formats=["md", "json", "pdf"]))

            self.assertEqual(set(paths), {"md", "json", "pdf"})
            self.assertIn("MultiRecon AI", paths["md"].read_text(encoding="utf-8"))
            payload = json.loads(paths["json"].read_text(encoding="utf-8"))
            self.assertEqual(payload["target"], "example.com")
            self.assertTrue(paths["pdf"].read_bytes().startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main()
