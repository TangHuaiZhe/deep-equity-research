"""insider_ledger 采集器的离线归一、去重、窗口过滤与合计测试。

网络请求不在单测范围内：直接喂东财两个 reportName 的真实结构样本。
"""

from __future__ import annotations

import sys
import unittest
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import insider_ledger as il  # noqa: E402


SHAREHOLDER_ROW = {
    "TRADE_DATE": "2021-10-29 00:00:00",
    "END_DATE": "2021-10-29 00:00:00",
    "NOTICE_DATE": "2021-10-29 00:00:00",
    "HOLDER_NAME": "曾继疆",
    "DIRECTION": "减持",
    "CHANGE_NUM": 200,
    "CHANGE_NUM_SYMBOL": -200,
    "TRADE_AVERAGE_PRICE": 74.41,
    "MARKET": "大宗交易",
    "AFTER_HOLDER_NUM": 2079.8104,
    "HOLD_RATIO": 5.2,
}

EXECUTIVE_ROW = {
    "CHANGE_DATE": "2019-12-26 00:00:00",
    "PERSON_NAME": "钟少卿",
    "CHANGE_SHARES": -205000,
    "AVERAGE_PRICE": 27.35,
    "CHANGE_AMOUNT": -5606750,
    "CHANGE_REASON": "竞价交易",
    "END_HOLD_NUM": 1155000,
    "POSITION_NAME": "高管",
    "PERSON_DSE_RELATION": "本人",
}


class NormalizeTests(unittest.TestCase):
    def test_shareholder_row_units(self) -> None:
        trade = il.normalize_shareholder_row(SHAREHOLDER_ROW)
        self.assertIsNotNone(trade)
        assert trade is not None
        self.assertEqual(trade.trade_date, "2021-10-29")
        self.assertEqual(trade.holder, "曾继疆")
        self.assertEqual(trade.direction, "减持")
        self.assertAlmostEqual(trade.shares_wan, 200.0)
        self.assertAlmostEqual(trade.avg_price, 74.41)
        # 200 万股 × 74.41 元 = 14,882 万元。
        self.assertAlmostEqual(trade.amount_wan, 14882.0)
        self.assertEqual(trade.method, "大宗交易")
        self.assertAlmostEqual(trade.after_shares_wan, 2079.8104)
        self.assertAlmostEqual(trade.after_ratio_pct, 5.2)
        self.assertIn("RPT_SHARE_HOLDER_INCREASE", trade.sources[0])

    def test_shareholder_direction_fallback_from_signed_num(self) -> None:
        raw = dict(SHAREHOLDER_ROW)
        raw["DIRECTION"] = ""
        raw["CHANGE_NUM_SYMBOL"] = 3615.07
        raw["CHANGE_NUM"] = 3615.07
        trade = il.normalize_shareholder_row(raw)
        assert trade is not None
        self.assertEqual(trade.direction, "增持")
        self.assertAlmostEqual(trade.shares_wan, 3615.07)

    def test_executive_row_converts_shares_to_wan(self) -> None:
        trade = il.normalize_executive_row(EXECUTIVE_ROW)
        assert trade is not None
        self.assertEqual(trade.trade_date, "2019-12-26")
        self.assertEqual(trade.direction, "减持")
        self.assertAlmostEqual(trade.shares_wan, 20.5)
        # 金额优先使用接口 CHANGE_AMOUNT：5,606,750 元 = 560.675 万元。
        self.assertAlmostEqual(trade.amount_wan, 560.675)
        self.assertAlmostEqual(trade.after_shares_wan, 115.5)
        self.assertIn("高管", trade.identity)
        self.assertIn("RPT_EXECUTIVE_HOLD_DETAILS", trade.sources[0])

    def test_bad_rows_return_none(self) -> None:
        self.assertIsNone(il.normalize_shareholder_row({"HOLDER_NAME": "x"}))
        self.assertIsNone(il.normalize_executive_row({"PERSON_NAME": "x"}))


class MergeWindowSummaryTests(unittest.TestCase):
    def _trades(self) -> list[il.InsiderTrade]:
        first = il.normalize_shareholder_row(SHAREHOLDER_ROW)
        second_raw = dict(
            SHAREHOLDER_ROW,
            TRADE_DATE="2021-07-09 00:00:00",
            END_DATE="2021-07-09 00:00:00",
            NOTICE_DATE="2021-07-09 00:00:00",
            TRADE_AVERAGE_PRICE=71.10,
            AFTER_HOLDER_NUM=2279.8104,
            HOLD_RATIO=5.7,
        )
        second = il.normalize_shareholder_row(second_raw)
        return [t for t in (first, second) if t is not None]

    def test_dedup_same_trade_across_sources(self) -> None:
        trade = self._trades()[0]
        duplicate = il.InsiderTrade(**{**trade.__dict__, "sources": ["other:api"]})
        merged = il.merge_trades([trade], [duplicate])
        self.assertEqual(len(merged), 1)
        self.assertEqual(set(merged[0].sources), {
            "eastmoney:RPT_SHARE_HOLDER_INCREASE", "other:api"
        })

    def test_window_filter_inclusive(self) -> None:
        trades = self._trades()
        self.assertEqual(len(il.filter_window(trades, "2021-08-01", "2021-12-31")), 1)
        self.assertEqual(len(il.filter_window(trades, "2021-10-29", "2021-10-29")), 1)
        self.assertEqual(len(il.filter_window(trades, "2022-01-01", None)), 0)

    def test_summary_totals(self) -> None:
        summary = il.summarize(self._trades())
        self.assertEqual(summary["count"], 2.0)
        self.assertAlmostEqual(summary["reduce_shares_wan"], 400.0)
        # 14,220 + 14,882 = 29,102 万元（约 2.91 亿元）。
        self.assertAlmostEqual(summary["reduce_amount_wan"], 29102.0)
        self.assertEqual(summary["increase_shares_wan"], 0.0)

    def test_render_markdown_contains_rows_and_caveat(self) -> None:
        ledger = {
            "code": "300726",
            "window": {"start": "2021-01-01", "end": "2026-12-27"},
            "coverage": {
                "status": "covered",
                "shareholder_api": "ok:4",
                "executive_api": "ok:14",
                "cninfo": "ok:15",
                "caveat": "口径说明",
            },
            "totals": il.summarize(self._trades()),
            "trades": [asdict(t) for t in self._trades()],
            "announcements": [],
        }
        md = il.render_markdown(ledger)
        self.assertIn("曾继疆", md)
        self.assertIn("大宗交易", md)
        self.assertIn("29102.00", md)
        self.assertIn("口径说明", md)


if __name__ == "__main__":
    unittest.main()
