"""估值金额单位与倍数复算的回归测试：防止百万元、亿元口径混用再次静默发布。"""

from __future__ import annotations

import re
import unittest

from test_delivery_contract import delivery_draft, delivery_pack
from render_report import (
    _combined_market_cap,
    _discount_details,
    _financials,
    _kpi_strip,
    _market_caps,
    _market_table,
    _reverse_dcf,
    _sensitivity_table,
    render_html,
)
from research_core import validate_fact_pack
from valuation import (
    DiscountedScenario,
    PriceAssessment,
    assess_price,
    reverse_terminal_cash_flow,
    sensitivity_grid,
)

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
    def test_dual_listings_separate_combined_issue_market_cap(self):
        pack = delivery_pack()
        assessment = assess_price(pack)
        pack["quote"]["total_shares"] = 100
        pack["quote"]["markets"] = [
            dict(label="A股", price=10, currency="CNY", fx_to_report=1, shares=75),
            dict(label="H股", price=20, currency="HKD", fx_to_report=.8, shares=25),
        ]
        caps = _market_caps(pack)
        self.assertEqual([item["cap"] for item in caps], [1000, 1600])
        self.assertEqual(_combined_market_cap(pack, caps), 1150)
        self.assertIn("按报价合计", _market_table(pack, assessment))
        pack["quote"]["markets"][1]["shares"] = 45
        self.assertIsNone(_combined_market_cap(pack, _market_caps(pack)))
        self.assertNotIn("<th scope=\"row\">按报价合计", _market_table(pack, assessment))

    def test_roe_labels_follow_the_underlying_facts(self) -> None:
        pack = delivery_pack()
        assessment = assess_price(pack)
        self.assertIn("期初期末平均归母权益", _kpi_strip(pack, assessment))
        self.assertIn("期初期末平均归母权益", _financials(pack))
        latest = max((f for f in pack["facts"] if f["metric"] == "roe"),
                     key=lambda f: f["period"])
        latest.update(status="reported", calculation=None, source_field="ROEJQ")
        self.assertIn("加权平均", _kpi_strip(pack, assessment))
        self.assertIn("口径不同", _financials(pack))

    def test_explicit_unit_matches_base_unit_pack(self) -> None:
        base = assess_price(delivery_pack())
        millions = assess_price(_millions_pack())
        self.assertAlmostEqual(base.values["base"], millions.values["base"], places=6)

    def test_unlabelled_millions_are_rejected(self) -> None:
        pack = _millions_pack()
        pack["valuation"].pop("unit")
        with self.assertRaisesRegex(ValueError, "量级不符"):
            assess_price(pack)

    def test_sensitivity_grid_and_reverse_fcf_use_same_model(self) -> None:
        pack = delivery_pack()
        for scenario in pack["valuation"]["scenarios"].values():
            scenario["terminal"] = {
                "type": "perpetuity", "growth_rate": 0.02, "next_cash_flow": 88
            }
        assessment = assess_price(pack)
        grid = sensitivity_grid(pack)
        rate_index = grid["rates"].index(0.10)
        growth_index = grid["growths"].index(0.02)
        self.assertAlmostEqual(
            grid["values"][rate_index][growth_index],
            assessment.values["base"],
            places=6,
        )
        table_html = _sensitivity_table(pack)
        self.assertIn("<table>", table_html)
        self.assertIn("折现率＼永续增速", table_html)

        reverse = reverse_terminal_cash_flow(
            pack, assessment, target_equity=3000.0, scenario_key="base"
        )
        self.assertAlmostEqual(reverse["required_next_cash_flow"], 176.0, places=6)
        self.assertIn("反向 DCF", _reverse_dcf(pack, assessment))
        self.assertNotIn("美元", _reverse_dcf(pack, assessment))

    def test_currency_mismatched_unit_is_rejected(self) -> None:
        pack = _millions_pack()
        pack["valuation"]["unit"] = "HKD_million"
        with self.assertRaisesRegex(ValueError, "valuation.unit"):
            assess_price(pack)

    def test_fact_pack_requires_explicit_valuation_unit(self) -> None:
        pack = delivery_pack()
        pack["valuation"].pop("unit")
        errors = validate_fact_pack(pack).errors
        self.assertTrue(any("valuation.unit 缺失" in error for error in errors), errors)

    def test_tiny_terminal_cash_flow_is_rejected(self) -> None:
        """终值现金流与末期现金流差几个数量级，须报错而不是把终值静默算成零。"""
        pack = delivery_pack()
        pack["valuation"]["scenarios"]["base"]["terminal"] = {
            "type": "perpetuity", "growth_rate": 0.02, "next_cash_flow": 1.0,
        }
        with self.assertRaisesRegex(ValueError, "核对单位"):
            assess_price(pack)

    def test_discount_details_scales_declared_units(self) -> None:
        """估值用 unit=CNY_million 时，明细里的首期现金流与权益调整也要按同口径展示。"""
        valuation = {
            "unit": "CNY_million", "currency": "CNY",
            "scenarios": {"base": {
                "terminal": {"type": "perpetuity", "growth_rate": 0.02, "next_cash_flow": 51000},
                "equity_adjustments": [{
                    "name": "加：净现金", "basis": "测试", "amount": 10000, "kind": "non_operating",
                }],
            }},
        }
        assessment = PriceAssessment(
            "wait", "测试", 3000e8, None, None, "CNY", None,
            {"base": DiscountedScenario(((1.0, 500e8, 454.5e8),), 2550e8, 2318e8, 600e8, 700e8)},
            "base", 0.25,
        )
        html = _discount_details("base", assessment, valuation, "亿元")
        self.assertIn("首期现金流 510 亿元", html)
        self.assertIn(">100</td>", html)

    def test_calendar_year_discount_is_rejected(self) -> None:
        """折现年数写成日历年会让现值归零，须报错而不是静默产出负权益价值。"""
        pack = delivery_pack()
        for scenario in pack["valuation"]["scenarios"].values():
            for i, row in enumerate(scenario["cash_flows"], start=1):
                row["years"] = 2026 + i
        with self.assertRaisesRegex(ValueError, "不是日历年"):
            assess_price(pack)


def _amount_review_errors(pack: dict) -> list[str]:
    return [e for e in validate_fact_pack(pack).errors if "量级" in e]


class AmountMagnitudeReviewTests(unittest.TestCase):
    """财报金额只有几千元、或季报远超全年，须触发单位复核。"""

    def _pack(self) -> dict:
        return delivery_pack()

    def _fy_revenue(self, pack: dict) -> dict:
        return next(
            fact for fact in pack["facts"]
            if fact.get("metric") == "revenue" and fact.get("period_type") == "FY"
        )

    def test_tiny_revenue_is_flagged(self) -> None:
        pack = self._pack()
        fact = self._fy_revenue(pack)
        fact["unit"], fact["value"] = "CNY_unit", 12_800.0
        self.assertTrue(any(fact["id"] in error for error in _amount_review_errors(pack)))

    def test_cumulative_far_above_fiscal_year_is_flagged(self) -> None:
        pack = self._pack()
        fy = self._fy_revenue(pack)
        pack["facts"].append(dict(
            fy, id="F-2026Q3-REV", label="营业收入 2026Q3", value=fy["value"] * 10,
            period="2026Q3", period_type="Q3", data_date="2026-09-30",
            disclosed_at="2026-10-28", notes="合成测试数据",
        ))
        self.assertTrue(any("F-2026Q3-REV" in error for error in _amount_review_errors(pack)))

    def test_consistent_pack_has_no_amount_review_error(self) -> None:
        self.assertEqual(_amount_review_errors(self._pack()), [])


class MultipleCrossCheckTests(unittest.TestCase):
    def test_pe_is_rendered_from_facts(self) -> None:
        self.assertIsInstance(_reported_pe(delivery_pack()), float)

    def test_inconsistent_pe_fact_is_rejected(self) -> None:
        pack = _with_pe_fact(delivery_pack(), 999.0)
        with self.assertRaisesRegex(ValueError, "相差超过 30%"):
            render_html(delivery_draft(pack), pack)


if __name__ == "__main__":
    unittest.main()
