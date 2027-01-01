from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from test_delivery_contract import delivery_draft, delivery_pack
from test_research_tools import reported_fact
from forecast import compare, save, snapshot, summary
from operating_model import compile_model
from render_report import render_html
from research_core import validate_fact_pack, validate_report
from site_audit import audit_forecasts
from valuation import assess_price, sensitivity_grid


def sample(method="fcff", regulated=False):
    pack = delivery_pack()
    pack["facts"].append(reported_fact("FY2024", "operating_profit", "经营利润", 300))
    pack["facts"].append(reported_fact("FY2024", "cash", "经核准的非经营性现金", 100))
    pack["sources"][0]["coverage"].extend(["operating_profit", "cash"])
    pack["quote"].update(market_cap=1_500_000_000, price=15)
    pack["price_assessment"].update(verdict="wait", reason="合成压力测试，等待经营兑现。")
    model = {
        "version": 1, "regulated": regulated, "revenue_id": "F-FY2024-REVENUE",
        "profit_id": "F-FY2024-" + ("OPERATING_PROFIT" if method == "fcff" else "NET_PROFIT_PARENT"),
        "timing_basis": "首年仅余一个月，按比例近似，之后年末折现。",
        "bridge_basis": "仅加回未用于经营的现金。",
        "bridge": [{"fact_id": "F-FY2024-CASH", "name": "闲置现金",
                    "kind": "non_operating", "basis": "合成现金明细"}],
        "judgments": [{"id": "J1", "claim": "若客户流失", "basis": "客户续约压力测试",
                       "fact_ids": ["F-FY2024-REVENUE"], "changes": {"volume_growth": [-.1, 0]},
                       "period_end": "2025-12-31", "watch": "revenue", "breach": "below",
                       "threshold": 1500, "review_on": "2026-04-15", "action": "下调续约率并重估"}]
    }
    pack["operating_model"] = model
    pack["assumptions"] = [dict(id="DISCOUNT", name="合成折现率", scenario="base",
                                basis="示例取 10%，不对应实际公司。", source_ids=[])]
    v = pack["valuation"]
    v.update(unit="CNY_million", method=method)
    for name, growth in (("bear", -.05), ("base", .1), ("bull", .2)):
        drivers = dict(volume_growth=growth, price_growth=0, margin_change=0)
        if regulated:
            drivers["retention_rate"] = .2
        else:
            drivers.update(da_rate=.03, capex_rate=.05, wc_rate=.1)
            if method == "fcff":
                drivers["tax_rate"] = .2
            else:
                drivers["borrowing_rate"] = .01
        v["scenarios"][name] = dict(
            basis="合成订单情景", discount_rate=.10,
            terminal=dict(type="perpetuity", growth_rate=.02,
                          incremental_return=.12, basis="合成稳态假设"),
            forecast=[dict(period_end="2025-12-31", years=.08, remaining=1/12, drivers=drivers),
                      dict(period_end="2026-12-31", years=1.08, drivers=drivers.copy())])
    return pack


def actuals(pack):
    return dict(research=dict(pack["research"], as_of_date="2026-04-30"),
                sources=[dict(pack["sources"][0], coverage=["revenue", "operating_profit",
                         "depreciation_amortization", "capex", "working_capital_change", "operating_tax"],
                              queried_at="2026-04-30T16:00:00+08:00")],
                facts=[reported_fact("FY2025", key, key, value) for key, value in
                       dict(revenue=1400, operating_profit=280, depreciation_amortization=42,
                            capex=70, working_capital_change=-10, operating_tax=56).items()])


class ForecastTests(TestCase):
    def setUp(self):
        self.pack, self.report = compile_model(sample(), refresh=True)

    def test_raw_to_equity(self):
        result = validate_fact_pack(self.pack)
        self.assertEqual(result.errors, [])
        base = self.pack["valuation"]["scenarios"]["base"]
        self.assertAlmostEqual(base["cash_flows"][0]["amount"], (264+49.5-82.5-15)/12)
        terminal = 1815*.2*.8*1.02*(1-.02/.12)
        self.assertAlmostEqual(base["terminal"]["next_cash_flow"], terminal)
        value = (216/12/1.1**.08 + (1815*.14-16.5+terminal/.08)/1.1**1.08+100)*1e6
        self.assertAlmostEqual(assess_price(self.pack).values["base"], value, places=5)
        self.assertAlmostEqual(sensitivity_grid(self.pack)["values"][2][2], value, places=5)
        shock = self.report["impacts"][0]
        self.assertAlmostEqual(shock["cash_deltas"][0], -1)
        self.assertLess(shock["equity_delta"], 0)
        self.assertAlmostEqual(shock["stressed_value"]-shock["equity_delta"], value/1e6)

    def test_fcfe_and_retention(self):
        for regulated in (True, False):
            pack, report = compile_model(sample("fcfe", regulated), refresh=True)
            self.assertTrue(assess_price(pack).values)
            self.assertAlmostEqual(report["paths"]["base"][0]["cash_flow"],
                                   198*.8 if regulated else 198-33-15+16.5)

    def test_non_operating_asset_fraction_uses_raw_amount(self):
        pack = sample()
        pack["operating_model"]["bridge"][0]["fraction"] = .4
        built, _ = compile_model(pack, refresh=True)
        base = built["valuation"]["scenarios"]["base"]
        self.assertEqual(base["equity_adjustments"][0]["amount"], 40)
        self.assertIn("40.", base["equity_adjustments"][0]["basis"])
        for fraction in (-.1, 1.5, True):
            pack["operating_model"]["bridge"][0]["fraction"] = fraction
            with self.assertRaises(ValueError):
                compile_model(pack, refresh=True)

    def test_tampering(self):
        for key in ("cash", "bridge", "terminal", "raw", "driver", "unit", "source", "timing"):
            with self.subTest(key=key):
                p = deepcopy(self.pack)
                sc = p["valuation"]["scenarios"]["base"]
                if key == "cash":
                    sc["cash_flows"][0]["amount"] *= 1.2
                elif key == "bridge":
                    sc["equity_adjustments"][0]["amount"] *= -1
                elif key == "terminal":
                    sc["terminal"]["next_cash_flow"] += 1
                elif key == "raw":
                    p["facts"][-2]["value"] *= -1
                elif key == "driver":
                    sc["forecast"][0]["drivers"]["margin_change"] = .01
                elif key == "unit":
                    p["facts"][-1]["unit"] = "USD"
                elif key == "source":
                    p["facts"][-1]["source_ids"] = ["MARKET"]
                else:
                    sc["forecast"][0]["years"] += .5
                self.assertFalse(validate_fact_pack(p).ok)

    def test_review(self):
        lock = snapshot(self.pack)
        actual = actuals(self.pack)
        review = compare(lock, actual)
        self.assertEqual(review["judgments"][0]["status"], "触发复核")
        cash = next(x for x in review["comparisons"] if x["metric"] == "cash_flow")
        self.assertAlmostEqual(cash["forecast"], 216)
        self.assertAlmostEqual(cash["actual"], 206)
        self.assertAlmostEqual(cash["delta"], -10)
        self.assertIn("全年自由现金流 | 216 | 206 | -10", summary(lock, review))
        actual["facts"] = []
        self.assertEqual(compare(lock, actual)["judgments"][0]["status"], "到期待核")
        actual["research"]["as_of_date"] = "2026-01-31"
        self.assertEqual(compare(lock, actual)["judgments"][0]["status"], "未到期")
        actual["research"]["ticker"] = "other"
        with self.assertRaises(ValueError):
            compare(lock, actual)

    def test_mixed_units_duplicate_and_future_result(self):
        actual = actuals(self.pack)
        lock = snapshot(self.pack)
        actual["facts"][0].update(value=1400000, unit="CNY_thousand")
        self.assertEqual(compare(lock, actual)["judgments"][0]["actual"], 1400)
        actual["facts"].append(actual["facts"][0])
        with self.assertRaises(ValueError):
            compare(lock, actual)
        actual["facts"].pop()
        actual["facts"][0]["disclosed_at"] = "2026-05-01"
        with self.assertRaises(ValueError):
            compare(lock, actual)

    def test_limited(self):
        p = delivery_pack()
        p["research"].update(delivery_mode="limited", limitations=["缺乏估值依据"])
        p.update(valuation=None, price_assessment={"verdict":"undetermined", "reason":"缺数据"})
        case = self.pack["operating_model"]["judgments"][0]
        p["watchlist"] = [dict(case, metric="revenue", threshold=1500000000)]
        self.assertEqual(compare(snapshot(p), actuals(p))["judgments"][0]["status"], "触发复核")

    def test_render_freeze_and_pairing(self):
        p = self.pack
        draft = delivery_draft(p)
        self.assertEqual(validate_report(draft, p).errors, [])
        html = render_html(draft, p)
        self.assertIn("商业判断对基准估值的影响", html)
        self.assertIn("下调续约率并重估", html)
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)/"research"/"test"/"2025-11-30"
            site = Path(tmp)/"site"
            folder.mkdir(parents=True)
            (site/"reports").mkdir(parents=True)
            href = "reports/test-20251130.html"
            save(folder/"card.json", {"href": href})
            save(folder/"facts.json", p)
            (folder/"report.md").write_text(draft)
            (site/href).write_text(html)
            lock = folder/"forecast.json"
            save(lock, snapshot(p))
            self.assertEqual(audit_forecasts(site), [])
            with self.assertRaises(FileExistsError):
                save(lock, {})
            (site/href).write_text(html.replace("客户流失", "客户新增"))
            self.assertTrue(audit_forecasts(site))
            (site/href).write_text(html)
            lock.write_text("{}")
            self.assertTrue(audit_forecasts(site))

    def test_after_year_end_before_filing(self):
        p = sample()
        p["research"]["as_of_date"] = p["valuation"]["as_of_date"] = "2026-01-15"
        for sc in p["valuation"]["scenarios"].values():
            sc["roll_forward"] = dict(period_end="2025-12-31", basis="年报待披露",
                                      margin_change=0, revenue_growth=.05)
            sc["forecast"][0].update(period_end="2026-12-31", years=.95, remaining=.95)
            sc["forecast"][1].update(period_end="2027-12-31", years=1.95)
        p["operating_model"]["judgments"][0].update(period_end="2026-12-31", review_on="2027-04-30")
        built, report = compile_model(p, refresh=True)
        self.assertAlmostEqual(report["paths"]["base"][0]["revenue"], 1500*1.05*1.1)
        self.assertEqual(len(built["valuation"]["scenarios"]["base"]["cash_flows"]), 2)

    def test_new_and_legacy_publication(self):
        with TemporaryDirectory() as tmp:
            site = Path(tmp)/"site"
            (site/"reports").mkdir(parents=True)
            (site/"reports/test-20270101.html").write_text("旧版")
            self.assertFalse(audit_forecasts(site))
            (site/"reports/test-20270102.html").write_text("新版")
            self.assertEqual(len(audit_forecasts(site)), 1)

    def test_invalid_judgment_or_bridge(self):
        for change in ({"fact_ids": ["unknown"]}, {"changes": {"price_growth": [.1]}},
                       {"review_on": "2024-01-01"}, {"changes": {"price_growth": [0,0]}}):
            p = sample()
            p["operating_model"]["judgments"][0].update(change)
            with self.assertRaises(ValueError):
                compile_model(p, refresh=True)
        p = sample()
        p["operating_model"]["bridge"][0]["kind"] = "debt"
        with self.assertRaises(ValueError):
            compile_model(p, refresh=True)
