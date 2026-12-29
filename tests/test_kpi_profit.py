"""顶部两张净利润卡的回归测试：年报口径、TTM 口径与历史页面回填。"""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import patch_kpi_profit as patch_mod  # noqa: E402
from test_delivery_contract import delivery_pack  # noqa: E402
from render_report import _kpi_strip  # noqa: E402
from valuation import assess_price  # noqa: E402


def _with_interim(pack: dict) -> dict:
    template = next(fact for fact in pack["facts"] if fact["metric"] == "net_profit_parent")
    for ident, period, value in (
        ("F-FY2025-NP", "FY2025", 500.0),
        ("F-2026Q3-NP", "Q32026", 480.0),
        ("F-2025Q3-NP", "Q32025", 300.0),
    ):
        pack["facts"].append(dict(
            template, id=ident, period=period, value=value,
            data_date=period[-4:] + "-09-30" if period.startswith("Q") else period[-4:] + "-12-31",
        ))
    return pack


def _values(html: str) -> dict:
    found = {}
    for label, value in re.findall(
            r'<div class="kpi"><dt>([^<]+)</dt><dd class="kpi-value">([^<]+)</dd>', html):
        found[label] = value
    return found


class KpiProfitTest(unittest.TestCase):
    def test_fiscal_and_ttm_cards_are_both_rendered(self) -> None:
        pack = _with_interim(delivery_pack())
        cards = _values(_kpi_strip(pack, assess_price(pack)))
        self.assertEqual(cards["归母净利润（年报）"], "5 亿元")
        # 500 + 480 − 300 = 680 百万元
        self.assertEqual(cards["归母净利润（TTM）"], "6.8 亿元")
        self.assertIn("最近四个季度合计", _kpi_strip(pack, assess_price(pack)))

    def test_pe_note_does_not_repeat_the_amount(self) -> None:
        pack = _with_interim(delivery_pack())
        html = _kpi_strip(pack, assess_price(pack))
        pe_note = re.search(r'PE（TTM）</dt>.*?</div>', html, re.S).group(0)
        self.assertIn("总市值 ÷ 最近四个季度归母净利润", pe_note)
        self.assertNotIn("滚动归母净利", pe_note)

    def test_loss_makes_no_pe_card_but_keeps_profit_cards(self) -> None:
        pack = _with_interim(delivery_pack())
        for fact in pack["facts"]:
            if fact["metric"] == "net_profit_parent":
                fact["value"] = -abs(fact["value"])
        html = _kpi_strip(pack, assess_price(pack))
        cards = _values(html)
        self.assertNotIn("PE（TTM）", cards)
        self.assertIn("归母净利润（TTM）", cards)

    def test_latest_period_is_a_fiscal_year_renders_one_card(self) -> None:
        pack = delivery_pack()
        cards = _values(_kpi_strip(pack, assess_price(pack)))
        self.assertIn("归母净利润（年报）", cards)
        self.assertNotIn("归母净利润（TTM）", cards)


FY_TABLE = (
    '<table><thead><tr><th scope="col">指标</th>'
    '<th scope="col">2024 财年</th><th scope="col">2025 财年</th></tr></thead><tbody>'
    '<tr><th scope="row">归母净利润（百万人民币）</th>'
    '<td>60,120 <sup class="ev-mark"><a class="ev" href="#ev-F-F-FY2024-NP" '
    'title="查看证据：F:F-FY2024-NP">F</a></sup></td>'
    '<td>72,201 <sup class="ev-mark"><a class="ev" href="#ev-F-F-FY2025-NP" '
    'title="查看证据：F:F-FY2025-NP">F</a></sup></td></tr></tbody></table>'
)
PE_CARD = (
    '<dl class="kpi-strip" aria-label="关键指标"><div class="kpi"><dt>PE（TTM）</dt>'
    '<dd class="kpi-value">10.9 倍</dd><dd class="kpi-note">滚动归母净利 876.97 亿元'
    '（FY2025<sup class="ev-mark"><a class="ev" href="#ev-F-F-FY2025-NP">F</a></sup> + '
    '2026 前三季 − 2025 前三季）</dd></div>'
    '<div class="kpi"><dt>PB</dt><dd class="kpi-value">2.5 倍</dd>'
    '<dd class="kpi-note">2026-09-30 归母净资产</dd></div></dl>'
)
BUNDLED_FACT = (
    '<li id="ev-F-F-TTM"><span class="evidence-id">F:F-TTM</span>'
    '<span>TTM 营收/净利/自由现金流（TTM 2026Q3）1,084.04 百万美元 · 来源 SRC-10Q</span></li>'
)


class PatchKpiProfitTest(unittest.TestCase):
    def test_patch_reads_fiscal_row_and_pe_note(self) -> None:
        html, _ = patch_mod.patch(FY_TABLE + PE_CARD)
        cards = _values(html)
        self.assertEqual(cards["归母净利润（年报）"], "722.01 亿元")
        self.assertEqual(cards["归母净利润（TTM）"], "876.97 亿元")
        self.assertIn("总市值 ÷ 最近四个季度归母净利润", html)

    def test_patch_is_idempotent(self) -> None:
        once, _ = patch_mod.patch(FY_TABLE + PE_CARD)
        twice, _ = patch_mod.patch(once)
        self.assertEqual(once, twice)

    def test_fiscal_only_pe_note_makes_no_duplicate_ttm_card(self) -> None:
        html = FY_TABLE + re.sub(
            r"滚动归母净利 [\d.]+ 亿元（.*?）", "滚动归母净利 722.01 亿元（2025 年报）", PE_CARD, flags=re.S)
        new, _ = patch_mod.patch(html)
        cards = _values(new)
        self.assertEqual(cards["归母净利润（年报）"], "722.01 亿元")
        self.assertNotIn("归母净利润（TTM）", cards)

    def test_bundled_revenue_and_profit_fact_is_not_used_as_profit(self) -> None:
        html = ('<dl class="kpi-strip" aria-label="关键指标">'
                '<div class="kpi"><dt>PB</dt><dd class="kpi-value">2 倍</dd>'
                '<dd class="kpi-note">净资产</dd></div></dl>'
                '<ul class="evidence-list">' + BUNDLED_FACT + "</ul>")
        new, _ = patch_mod.patch(html)
        self.assertEqual(new, html)


if __name__ == "__main__":
    unittest.main()
