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

    def test_limited_report_with_explicit_valuation_gap_skips_chart(self) -> None:
        doc = (
            '<html><body><aside class="limitations"><strong>受限交付</strong>'
            "<ul><li>缺少可核验预测，未建立可靠FCFF估值。</li></ul></aside></body></html>"
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "limited.html"
            path.write_text(doc, encoding="utf-8")
            _, issues = smoke_target(str(path))
            errors = [issue for issue in issues if issue.severity == "error"]
            self.assertEqual(errors, [])
            self.assertIn("SMOKE_LIMITED_DELIVERY", [issue.code for issue in issues])


if __name__ == "__main__":
    unittest.main()
