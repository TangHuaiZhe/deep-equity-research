from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from market_utils import market_keys, market_value  # noqa: E402


class MarketUtilsTests(unittest.TestCase):
    def test_single_markets_from_codes(self) -> None:
        self.assertEqual(market_keys("贵州茅台（600519.SH）"), ["a"])
        self.assertEqual(market_keys("腾讯控股（00700.HK）"), ["hk"])
        self.assertEqual(market_keys("Cloudflare（NET.N）"), ["us"])
        self.assertEqual(market_keys("拼多多（PDD.US）"), ["us"])

    def test_beijing_stock_exchange_is_a_share(self) -> None:
        self.assertEqual(market_keys("鸿仕达（920125.BJ）"), ["a"])

    def test_dual_listing_returns_both_markets(self) -> None:
        self.assertEqual(
            market_keys("比亚迪（002594.SZ / 01211.HK）", "A+H · 汽车"),
            ["a", "hk"],
        )

    def test_text_label_fallback(self) -> None:
        self.assertEqual(market_keys("Leonardo DRS（DRS）", "美股 · 国防电子"), ["us"])
        self.assertEqual(market_keys("某 H 股公司", "H 股 · 医药"), ["hk"])
        self.assertEqual(market_value("某创业板公司（300001.SZ）", "创业板"), "a")

    def test_unknown_non_target_market_is_other(self) -> None:
        self.assertEqual(market_keys("SAP SE（SAP.DE）", "德国 DAX · 软件"), ["other"])


if __name__ == "__main__":
    unittest.main()
