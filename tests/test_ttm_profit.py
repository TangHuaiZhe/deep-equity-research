"""PE（TTM）滚动归母净利润的取数回归：单季推算值与乱序事实都不能污染累计口径。"""

from __future__ import annotations

import unittest

from render_report import _metrics_index, _ttm_profit


def _fact(ident: str, period: str, value: float, label: str = "归母净利润") -> dict:
    return {"id": ident, "metric": "net_profit_parent", "period": period,
            "value": value, "unit": "CNY_million", "label": label}


class TtmProfitTest(unittest.TestCase):
    def test_single_quarter_fact_is_ignored(self) -> None:
        pack = {"facts": [
            _fact("F-FY2025-NP", "FY2025", 170.945),
            _fact("F-2026Q3-NP", "Q32026", 677.323),
            _fact("F-2025Q3-NP", "Q32025", 130.948),
            _fact("F-2026Q3-SQ-NP", "Q32026", 288.863, "归母净利润（Q3 单季）"),
        ]}
        value, _ = _ttm_profit(_metrics_index(pack), 1_000_000.0)
        self.assertAlmostEqual(value, (170.945 + 677.323 - 130.948) * 1e6, places=0)

    def test_latest_period_chosen_regardless_of_list_order(self) -> None:
        pack = {"facts": [
            _fact("F-FY2025-NP", "FY2025", 515.0),
            _fact("F-2026Q3-NP", "Q32026", 383.2, "归母净利润（单季累计）"),
            _fact("F-2025Q3-NP", "Q32025", 782.6, "归母净利润（单季累计）"),
        ]}
        value, _ = _ttm_profit(_metrics_index(pack), 1_000_000.0)
        self.assertAlmostEqual(value, (515.0 + 383.2 - 782.6) * 1e6, places=0)


if __name__ == "__main__":
    unittest.main()