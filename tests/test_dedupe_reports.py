from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import dedupe_reports  # noqa: E402

INDEX = """<h2 id="reports-title" class="visually-hidden">研究报告清单</h2>


      <article class="report-row" data-verdict="avoid">
        <h3><a href="reports/demo-600887-20261217.html">伊利股份 1217</a></h3>
      </article>

      <article class="report-row" data-verdict="avoid">
        <h3><a href="reports/other-600519-20261216.html">贵州茅台</a></h3>
      </article>

      <article class="report-row" data-verdict="avoid">
        <h3><a href="reports/demo-600887-20261215.html">伊利股份 1215</a></h3>
      </article>

      <article class="report-row" data-verdict="watch">
        <h3><a href="reports/demo-600887-20261216.html">伊利股份 1216</a></h3>
      </article>
"""


class PlanTests(unittest.TestCase):
    def test_keeps_latest_by_date_and_ignores_single_card(self) -> None:
        removed, files = dedupe_reports.plan(INDEX)
        self.assertEqual(
            removed,
            [
                ("600887", "reports/demo-600887-20261217.html", "reports/demo-600887-20261215.html"),
                ("600887", "reports/demo-600887-20261217.html", "reports/demo-600887-20261216.html"),
            ],
        )
        self.assertEqual(len(files), 2)

    def test_keep_override_selects_older_version(self) -> None:
        removed, _ = dedupe_reports.plan(INDEX, {"600887": "20261216"})
        drops = {drop for _, _, drop in removed}
        self.assertEqual(
            drops,
            {"reports/demo-600887-20261215.html", "reports/demo-600887-20261217.html"},
        )


class ApplyTests(unittest.TestCase):
    def test_removes_only_duplicate_cards(self) -> None:
        removed, _ = dedupe_reports.plan(INDEX)
        updated = dedupe_reports.apply(INDEX, {drop for _, _, drop in removed})
        self.assertEqual(updated.count('<article class="report-row"'), 2)
        self.assertIn("demo-600887-20261217.html", updated)
        self.assertIn("other-600519-20261216.html", updated)
        self.assertNotIn("demo-600887-20261216.html", updated)


if __name__ == "__main__":
    unittest.main()
