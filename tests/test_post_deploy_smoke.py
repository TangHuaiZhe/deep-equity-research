from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from post_deploy_smoke import smoke_target  # noqa: E402
from test_site_audit import build_report  # noqa: E402


class PostDeploySmokeTests(unittest.TestCase):
    def test_local_generated_report_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.html"
            path.write_text(build_report(), encoding="utf-8")
            name, issues = smoke_target(str(path))
            self.assertEqual(name, "sample.html")
            self.assertEqual([i.code for i in issues if i.severity == "error"], [])

    def test_report_without_valuation_chart_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "legacy.html"
            path.write_text("<html><body>旧版报告</body></html>", encoding="utf-8")
            _, issues = smoke_target(str(path))
            self.assertIn("SMOKE_NO_VALUATION_CHART", [issue.code for issue in issues])


if __name__ == "__main__":
    unittest.main()
