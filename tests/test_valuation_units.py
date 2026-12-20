"""估值金额单位与倍数复算的回归测试：防止百万元、亿元口径混用再次静默发布。"""

from __future__ import annotations

import re
import unittest

from test_delivery_contract import delivery_draft, delivery_pack
from render_report import render_html
from valuation import assess_price

PE_PATTERN = re.compile(r"PE（TTM）</dt><dd class=\"kpi-value\">([\d,.]+) 倍")


def _millions_pack() -> dict:
    """现金流写成百万元、并用 unit 显式标注的等价事实包。"""
    pack = delivery_pack()
    for scenario in pack["valuation"]["scenarios"].values():
        for row in scenario["cash_flows"]:
            row["amount"] = row["amount"] / 1_000_000
    pack["valuation"]["unit"] = "CNY_million"
    return pack


def _reported_pe(pack: dict) -> float:
    html = render_html(delivery_draft(pack), pack)
    match = PE_PATTERN.search(html)
    if not match:
        raise AssertionError("顶部指标未渲染 PE（TTM）")
    return float(match.group(1).replace(",", ""))


def _with_pe_fact(pack: dict, pe: float) -> dict:
    template = next(fact for fact in pack["facts"] if fact.get("metric") == "net_profit_parent")
    pack["facts"].append(dict(
        template, id="F-MKT-PETTM", metric="pe_ttm", label="市盈率", value=pe, unit="x",
        period="2026-12-18", period_type="point", data_date="2026-12-18",
        source_ids=["MARKET"], source_field="pe_ttm", status="reported",
        calculation=None, restated=False, confidence="high", notes="合成测试数据",
    ))
    return pack


class ValuationUnitTests(unittest.TestCase):
    def test_explicit_unit_matches_base_unit_pack(self) -> None:
        base = assess_price(delivery_pack())
        millions = assess_price(_millions_pack())
        self.assertAlmostEqual(base.values["base"], millions.values["base"], places=6)

    def test_unlabelled_millions_are_rejected(self) -> None:
        pack = _millions_pack()
        pack["valuation"].pop("unit")
        with self.assertRaisesRegex(ValueError, "量级不符"):
            assess_price(pack)

    def test_currency_mismatched_unit_is_rejected(self) -> None:
        pack = _millions_pack()
        pack["valuation"]["unit"] = "HKD_million"
        with self.assertRaisesRegex(ValueError, "valuation.unit"):
            assess_price(pack)


class MultipleCrossCheckTests(unittest.TestCase):
    def test_pe_is_rendered_from_facts(self) -> None:
        self.assertIsInstance(_reported_pe(delivery_pack()), float)

    def test_inconsistent_pe_fact_is_rejected(self) -> None:
        pack = _with_pe_fact(delivery_pack(), 999.0)
        with self.assertRaisesRegex(ValueError, "相差超过 30%"):
            render_html(delivery_draft(pack), pack)


if __name__ == "__main__":
    unittest.main()
