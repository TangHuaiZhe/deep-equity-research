from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from test_research_tools import ROOT, build_complete_pack, build_raw_pack, build_report
from research_core import (
    REPORT_BLOCKS, ValidationResult, _validate_accounting_flags, _validate_buffett_check,
    _validate_concise_structure, _validate_conciseness, _validate_insider_claims,
    _validate_mental_audit_chapter, derive_financial_metrics, governance_screen,
    validate_fact_pack, validate_report,
)
from render_report import render_html
from valuation import assess_price


def delivery_pack(pack=None):
    pack = build_complete_pack() if pack is None else pack
    research = pack["research"]
    research.update(delivery_mode="complete", security_class="ordinary")
    security = {key: research[key] for key in ("ticker", "exchange", "security_class", "currency")}
    pack["insider_coverage"]["status"] = "complete"
    for trade in pack["insider_transactions"]:
        trade.update(nature="active", disclosed_at=trade["executed_at"])
    pack["quote"] = dict(security, market_cap=700.0, price=70.0,
                         as_of=research["market_data_as_of"], source_ids=["MARKET"])
    pack["sources"].append({"id": "MARKET", "type": "exchange", "name": "合成交易所", "title": "合成行情"})
    pack["valuation"] = dict(
        security, unit="CNY", as_of_date=research["as_of_date"], method="fcff",
        benchmark_scenario="base", required_discount=0.25,
        margin_basis="合成压力情景现金流变化较大。",
        scenarios={
            key: {"cash_flows": [{"years": 1, "amount": amount}], "terminal": {"type": "finite"},
                  "discount_rate": 0.1, "equity_adjustments": []}
            for key, amount in (("bear", 550), ("base", 1100), ("bull", 1650))
        },
    )
    pack["price_assessment"] = {"verdict": "attractive", "reason": "合成样本的现价低于最高观察价。"}
    for source in pack["sources"]:
        if source["id"] == "SRC-FIN-001" and "roic" not in source["coverage"]:
            source["coverage"] = list(source["coverage"]) + ["roic"]
    template = next(fact for fact in pack["facts"] if fact.get("metric") == "revenue")
    for period, value in (("FY2022", 0.12), ("FY2023", 0.13), ("FY2024", 0.14)):
        pack["facts"].append(dict(
            template, id=f"F-{period}-ROIC", metric="roic", label="投入资本回报率", value=value,
            unit="ratio", period=period, period_type="FY", data_date=f"{period[2:]}-12-31",
            disclosed_at=f"{int(period[2:]) + 1}-03-28", source_ids=["SRC-FIN-001"],
            source_field="roic", status="reported", calculation=None, restated=False,
            confidence="high", notes="合成测试数据，不代表真实公司",
        ))
    return pack


TOP_CONCLUSION_DRAFT = """## 结论速览

{{price_conclusion}}

**概念归属：** 合成测试样本（实质受益，收入占比 100%）。

**护城河档位：比较窄。** 升档条件：合成测试；降档条件：合成测试。

**投资结论：** ==值得进一步研究，等待更好的价格。==

> **买入本质上是在赌：** ==合成样本的模块需求能延续到下一财年。==
>
> **最大预期差：** 合成共识低估了客户更换成本。
>
> **主要赔率来源：** 内在价值增长。
>
> **预计验证窗口：** FY2025 年报。
>
> **最早失败信号：** 模块出货量连续两期下滑。
"""


def delivery_draft(pack):
    text = build_report(pack).replace("研究日期：2025-11-30；最新财报期间：FY2024。", "{{research_scope}}")
    for block, chapter in REPORT_BLOCKS.items():
        if chapter not in text:
            continue
        title = f"## {chapter}\n"
        before, body = text.split(title, 1)
        after = "\n## " + body.split("\n## ", 1)[1] if "\n## " in body else ""
        section = body.split("\n## ", 1)[0]
        if block in {"price_conclusion", "financial_summary"}:
            section = ""
        text = before + title + "\n{{" + block + "}}\n\n" + section.strip() + "\n" + after
    before_sources, sources = text.split("\n## 来源附录", 1)
    before_sources = before_sources.split("\n## 最终结论：当前价格是否具备吸引力", 1)[0].rstrip("\n")
    text = f"{before_sources}\n\n## 来源附录{sources}"
    intro, chapters = text.split("## 一、公司如何赚钱", 1)
    text = f"{intro}{TOP_CONCLUSION_DRAFT}\n## 一、公司如何赚钱{chapters}"
    return text.replace(
        "3. 内部人交易。[S:SRC-INS-001]", "3. 内部人交易。[S:SRC-INS-001]\n4. 交易行情。[S:MARKET]")


class EvidenceRegressionTests(unittest.TestCase):
    def test_normalizes_amount_scales_and_rejects_wrong_derived_value(self):
        pack = build_raw_pack()
        gross = next(f for f in pack["facts"] if f["id"] == "F-FY2024-GROSS_PROFIT")
        gross.update(value=660_000, unit="CNY_thousand")
        pack, _ = derive_financial_metrics(pack)
        ratio = next(f for f in pack["facts"] if f["id"] == "F-FY2024-GROSS_MARGIN")
        self.assertAlmostEqual(ratio["value"], 0.44)
        self.assertTrue(validate_fact_pack(pack).ok)
        ratio["value"] = 440
        self.assertTrue(any("统一口径复算" in error for error in validate_fact_pack(pack).errors))

    def test_rejects_ambiguous_versions_and_mixed_currency(self):
        pack = build_raw_pack()
        gross = next(f for f in pack["facts"] if f["id"] == "F-FY2024-GROSS_PROFIT")
        pack["facts"].append(dict(gross, id="SECOND-VERSION"))
        with self.assertRaisesRegex(ValueError, "多个版本"):
            derive_financial_metrics(pack)
        pack["facts"].pop()
        gross["unit"] = "HKD_million"
        with self.assertRaisesRegex(ValueError, "币种不一致"):
            derive_financial_metrics(pack)

    def test_requires_each_input_to_reach_a_covered_financial_field(self):
        pack = build_raw_pack()
        gross = next(f for f in pack["facts"] if f["id"] == "F-FY2024-GROSS_PROFIT")
        pack["sources"][0]["coverage"].remove("gross_profit")
        pack["sources"].append({"id": "MEDIA", "type": "media", "name": "合成媒体", "title": "合成新闻"})
        gross["source_ids"].append("MEDIA")
        derived, _ = derive_financial_metrics(pack)
        self.assertTrue(any("gross_margin 未追溯" in error for error in validate_fact_pack(derived).errors))

    def test_forecasts_reject_future_unknown_source_and_empty_aggregate(self):
        pack = build_complete_pack()
        pack["institution_forecasts"] = [
            {"id": "UNVERIFIED", "kind": "aggregate", "value": 12, "sample_count": 0,
             "source_ids": ["UNREGISTERED"], "published_at": "2026-01-01"}
        ]
        errors = " ".join(validate_fact_pack(pack).errors)
        for message in ("晚于研究基准日", "不存在的来源", "样本数须大于零"):
            self.assertIn(message, errors)

    def test_reconciles_internal_forecast_statistics(self):
        pack = build_complete_pack()
        base = {"kind": "estimate", "source_ids": ["SRC-REL-001"], "period": "FY2026",
                "period_type": "FY", "metric": "归母净利润", "currency": "CNY", "unit": "CNY_million",
                "published_at": "2025-11-01", "locator": "合成预测表"}
        forecasts = [dict(base, id=f"EST{n}", institution=f"合成机构 {n}", value=n) for n in range(1, 4)]
        aggregate = dict(base, id="ALL", institution="研究样本", kind="aggregate", value=2, aggregation="median",
                         calculation={"input_forecast_ids": ["EST1", "EST2", "EST3"]},
                         estimate_as_of="2025-11-30", sample_window=["2025-11-01", "2025-11-30"], sample_count=3)
        pack["institution_forecasts"] = [*forecasts, aggregate]
        self.assertTrue(validate_fact_pack(pack).ok)
        aggregate["value"] = 20
        self.assertTrue(any("样本复算不符" in error for error in validate_fact_pack(pack).errors))

    def test_governance_checks_date_and_keeps_parent_trades_separate(self):
        pack = delivery_pack()
        trade = pack["insider_transactions"][0]
        trade["action"] = "decrease"
        pack["insider_transactions"].append(dict(trade, id="DIRECTOR", role="independent_director", action="increase"))
        self.assertTrue(validate_fact_pack(pack).ok)
        conclusion, rows = governance_screen(pack)
        self.assertEqual((conclusion, rows), ("exclude", [trade]))
        trade["executed_at"] = "2026-01-01"
        self.assertTrue(any("executed_at 晚于" in err for err in validate_fact_pack(pack).errors))
        trade["executed_at"] = trade["disclosed_at"]
        pack["insider_coverage"].update(start_date="2021-11-30", end_date="2024-11-30")
        self.assertIn("增减持检索未覆盖至研究基准日", validate_fact_pack(pack).errors)
        pack["insider_coverage"].update(status="limited", limitation="最新披露未取得")
        self.assertTrue(validate_fact_pack(pack).ok)
        self.assertEqual(governance_screen(pack)[0], "undetermined")

    def test_archive_accepts_older_forecast_fields_and_transaction_ranges(self):
        pack = build_complete_pack()
        pack["insider_transactions"][0]["trade_date"] = "2024-05-29 至 2024-05-31"
        pack["institution_forecasts"] = [
            {"id": "LEGACY", "institution": "合成机构", "period": "FY2026", "metric": "归母净利润",
             "currency": "CNY", "unit": "CNY_million", "value": 20, "published_at": "2025-11-01",
             "source_id": "SRC-REL-001", "locator": "合成预测表"}
        ]
        self.assertTrue(validate_fact_pack(pack).ok)
        pack["insider_transactions"][0]["trade_date"] = "2025-11-29 至 2025-12-01"
        self.assertTrue(any("trade_date 晚于" in error for error in validate_fact_pack(pack).errors))


class DeliveryContractTests(unittest.TestCase):
    def test_compares_market_cap_with_equity_value_and_enforces_the_threshold(self):
        pack = delivery_pack()
        result = assess_price(pack)
        self.assertAlmostEqual(result.values["base"], 1000)
        self.assertAlmostEqual(result.ceiling, 750)
        self.assertAlmostEqual(result.margin, 0.3)
        self.assertAlmostEqual(result.change("bear"), 500 / 700 - 1)
        self.assertAlmostEqual(result.market_cap, 700)
        self.assertAlmostEqual(result.price, 70)
        pack["quote"]["market_cap"] = 760
        with self.assertRaisesRegex(ValueError, "安全边际"):
            assess_price(pack)
        pack["price_assessment"]["verdict"] = "wait"
        pack["quote"]["currency"] = "HKD"
        with self.assertRaisesRegex(ValueError, "币种不同"):
            assess_price(pack)

    def test_finite_and_perpetuity_paths_and_cash_flow_alignment(self):
        pack = delivery_pack()
        for scenario in pack["valuation"]["scenarios"].values():
            scenario["terminal"] = {"type": "perpetuity", "growth_rate": 0.02, "next_cash_flow": 88}
        result = assess_price(pack)
        self.assertAlmostEqual(result.values["base"], 2000)
        self.assertAlmostEqual(result.scenarios["base"].terminal_present_value, 1000)
        pack["valuation"]["scenarios"]["base"]["terminal"]["growth_rate"] = 0.1
        with self.assertRaisesRegex(ValueError, "永续增速"):
            assess_price(pack)

    def test_no_false_verdict_and_no_free_form_prices(self):
        pack = delivery_pack()
        draft = delivery_draft(pack)
        self.assertTrue(validate_report(draft, pack).ok, validate_report(draft, pack).errors)
        for substitution in ("现价 10 元，合理价值 100 元", "{{price_conclusion}}\n\n新增价格 160 元"):
            self.assertFalse(validate_report(draft.replace("{{price_conclusion}}", substitution), pack).ok)
        scope_conflict = draft.replace("{{research_scope}}", "{{research_scope}}\n\n现价：99 元")
        self.assertFalse(validate_report(scope_conflict, pack).ok)
        pack["valuation"] = None
        self.assertFalse(validate_fact_pack(pack).ok)

    def test_valid_short_history_and_valid_limited_report(self):
        raw = build_raw_pack()
        raw["facts"] = [f for f in raw["facts"] if f["period"] not in ("FY2021", "FY2022")
                        or (f["period"] == "FY2022" and f["metric"] == "equity_parent")]
        short, _ = derive_financial_metrics(raw)
        pack = delivery_pack(short)
        pack["research"].update(listed_at="2023-08-01", financial_history_note="只取得两个完整财年")
        self.assertTrue(validate_fact_pack(pack).ok, validate_fact_pack(pack).errors)
        pack["research"].update(delivery_mode="limited", limitations=["行情未取得，暂不判断价格"])
        pack["quote"] = None
        pack["price_assessment"] = {"verdict": "undetermined", "reason": "行情未取得。"}
        draft = delivery_draft(pack).replace("## 二、竞争优势与护城河\n测试内容。\n\n", "")
        self.assertNotIn("竞争优势与护城河", draft)
        self.assertTrue(validate_report(draft, pack).ok, validate_report(draft, pack).errors)

    @unittest.skipUnless(importlib.util.find_spec("markdown_it"), "HTML 测试需要网页依赖")
    def test_real_output_keeps_tables_charts_and_verdict_and_detects_tampering(self):
        pack = delivery_pack()
        pack["insider_transactions"][0]["action"] = "decrease"
        draft = delivery_draft(pack).replace("测试内容。", "|指标|情况|\n|---|---|\n|研发|合成记录|", 1)
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            facts, markdown, html = [folder / name for name in ("facts.json", "report.md", "report.html")]
            facts.write_text(json.dumps(pack, ensure_ascii=False), encoding="utf-8")
            markdown.write_text(draft, encoding="utf-8")
            names = ["--facts", str(facts), "--report", str(markdown)]
            render = [sys.executable, str(ROOT / "scripts" / "render_report.py"), *names, "--output", str(html)]
            output = subprocess.run(render, capture_output=True, text=True)
            self.assertEqual(output.returncode, 0, output.stdout + output.stderr)
            document = html.read_text(encoding="utf-8")
            for expected in ("<td>合成记录</td>", "营收趋势", "营收同比", "公司市值与内在价值", "最高观察市值",
                             "研究口径", "逐期折现和权益桥接", "终值现值", "投资结论：不考虑"):
                self.assertIn(expected, document)
            verify = [sys.executable, str(ROOT / "scripts" / "validate_report.py"), *names, "--html", str(html)]
            result = subprocess.run(verify, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            html.write_text(document.replace("<td>合成记录</td>", ""), encoding="utf-8")
            result = subprocess.run(verify, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("最终 HTML 网页与底稿及模型不一致", result.stdout)


class GuardrailTests(unittest.TestCase):
    def test_exclusion_requires_bidirectional_insider_source(self):
        pack = delivery_pack()
        pack["insider_transactions"][0]["action"] = "decrease"
        source = next(item for item in pack["sources"] if item["id"] == "SRC-INS-001")
        source.pop("insider_directions")
        errors = " ".join(validate_fact_pack(pack).errors)
        self.assertIn("未声明双向覆盖", errors)
        self.assertEqual(governance_screen(pack)[0], "undetermined")
        source["insider_directions"] = ["decrease"]
        self.assertEqual(governance_screen(pack)[0], "undetermined")
        source["insider_directions"] = ["increase", "decrease"]
        self.assertTrue(validate_fact_pack(pack).ok, validate_fact_pack(pack).errors)
        self.assertEqual(governance_screen(pack)[0], "exclude")

    def test_insider_directions_field_shape_is_validated(self):
        pack = delivery_pack()
        source = next(item for item in pack["sources"] if item["id"] == "SRC-INS-001")
        source["insider_directions"] = ["increase", "hold"]
        self.assertTrue(any("insider_directions" in error for error in validate_fact_pack(pack).errors))

    def test_zero_claim_checker_blocks_contradiction_and_accepts_hedged_text(self):
        pack = delivery_pack()
        draft = delivery_draft(pack)
        anchor = "实控人增持。[INS:INS-2024-001]"
        contradiction = draft.replace(anchor, anchor + " 控制层五年只有减持，没有一次增持。")
        errors = " ".join(validate_report(contradiction, pack).errors)
        self.assertIn("类绝对表述", errors)
        self.assertIn("与底稿矛盾", errors)
        hedged = draft.replace(anchor, anchor + " 已核实的主动交易并非全部为减持，未触发「只有主动减持」的治理否决。")
        self.assertNotIn("类绝对表述", " ".join(validate_report(hedged, pack).errors))

    def test_zero_claim_requires_bidirectional_source_when_no_opposite_trades(self):
        pack = delivery_pack()
        pack["insider_transactions"][0]["action"] = "decrease"
        source = next(item for item in pack["sources"] if item["id"] == "SRC-INS-001")
        source.pop("insider_directions")
        result = ValidationResult()
        _validate_insider_claims("控制层五年只有减持，零增持。", pack, result)
        self.assertTrue(any("未提供声明双向覆盖" in error for error in result.errors))
        source["insider_directions"] = ["increase", "decrease"]
        result = ValidationResult()
        _validate_insider_claims("控制层五年只有减持，零增持。", pack, result)
        self.assertEqual(result.errors, [])

    def test_zero_claim_scoped_to_controlling_shareholder_allows_director_increase(self):
        pack = delivery_pack()
        parent = pack["insider_transactions"][0]
        parent.update(person="测试控股股东", role="controlling_shareholder", action="decrease",
                      nature="active", status="executed")
        source = next(item for item in pack["sources"] if item["id"] == "SRC-INS-001")
        source["insider_directions"] = ["increase", "decrease"]
        pack["insider_transactions"].append(dict(
            parent, id="INS-2024-002", person="测试董事", role="director", action="increase",
            shares=100, price=10.0, source_ids=["SRC-INS-001"],
        ))
        result = ValidationResult()
        _validate_insider_claims("观察期内控股股东没有增持，只有主动减持。", pack, result)
        self.assertEqual(result.errors, [])
        result = ValidationResult()
        _validate_insider_claims("内部人只有减持，没有增持。", pack, result)
        self.assertTrue(any("类绝对表述" in error for error in result.errors))

    def test_fold_block_renders_as_details_and_keeps_tables(self):
        pack = delivery_pack()
        draft = delivery_draft(pack) + (
            "\n:::details 展开：测试明细\n\n"
            "| 项目 | 数值 |\n|---|---|\n| A | 1 |\n\n:::\n"
        )
        html = render_html(draft, pack)
        self.assertIn('<details class="report-fold"><summary>展开：测试明细</summary>', html)
        self.assertNotIn("REPORTFOLDOPEN", html)
        self.assertIn("<table>", html)

    def test_concise_structure_requires_buffett_table_and_five_questions_and_budget(self):
        body = """## 结论速览

结论与核心赌注。

**投资结论：不考虑（缺乏吸引力）。**

**巴菲特标准：** 不符合（生意质量硬否决；五维 27/100）。体检标签不替代投资结论。

## 一、生意与行业

生意。

## 二、护城河与经济特征

护城河。

## 三、财务质量与资本效率

财务。

## 四、管理层、治理与资本配置

治理。

## 五、增长与关键变量

增长。

## 六、估值与安全边际

估值。

## 七、巴菲特标准体检

| 闸门 | 结果 | 证据 |
|---|---|---|
| 1 能力圈（自检） | 可理解性：相对容易（7/10） | 测试可理解；是否在你的能力圈内由你判断 |
| 2 生意质量 | 否决 | 增量 ROIC 为负 |
| 3 管理层治理 | 通过 | 未发现诚信否决 |
| 4 价格安全边际 | 不通过 | 安全边际不足 |

**五维评分：27/100**（可理解性 7/10 · 生意质量 7/25 · 资本回报 3/20 · 管理层 7/20 · 价格 3/25）

owner earnings 约 0.6 亿元；反向 DCF 隐含增速过高；安全边际为负。

### 巴菲特十二条准则速览

| # | 判断 |
|---:|---|
""" + "".join(f"| {i} | 测试 |\n" for i in range(1, 13)) + """
## 八、核心赌注、反方与跟踪

核心赌注与反方。

### 理解检验：五个关键问题

1. 问题一？
2. 问题二？
3. 问题三？
4. 问题四？
5. 问题五？

## 来源附录

- [S:SRC-FIN-001] 测试来源。
"""
        headings = list(re.finditer(r"^ {0,3}#{1,2}[ \t]+(.+?)[ \t]*$", body, re.MULTILINE))
        titles = [heading[1] for heading in headings]
        result = ValidationResult()
        _validate_concise_structure(body, headings, titles, result)
        self.assertEqual(result.errors, [])
        result = ValidationResult()
        _validate_buffett_check(body, headings, titles, result)
        self.assertEqual(result.errors, [])
        result = ValidationResult()
        _validate_conciseness(body, headings, titles, result)
        self.assertEqual(result.errors, [])
        mismatch = body.replace("五维 27/100", "五维 28/100")
        result = ValidationResult()
        _validate_buffett_check(mismatch, headings, titles, result)
        self.assertTrue(any("不一致" in error for error in result.errors))
        gate_status = body.replace("可理解性：相对容易（7/10）", "通过（7/10）")
        result = ValidationResult()
        _validate_buffett_check(gate_status, headings, titles, result)
        self.assertTrue(any("能力圈通过" in error for error in result.errors))
        no_self_judge = body.replace("；是否在你的能力圈内由你判断", "")
        result = ValidationResult()
        _validate_buffett_check(no_self_judge, headings, titles, result)
        self.assertTrue(any("由你判断" in error for error in result.errors))
        long_body = body.replace("生意。", "生意。" + "很长" * 6000)
        headings = list(re.finditer(r"^ {0,3}#{1,2}[ \t]+(.+?)[ \t]*$", long_body, re.MULTILINE))
        titles = [heading[1] for heading in headings]
        result = ValidationResult()
        _validate_conciseness(long_body, headings, titles, result)
        self.assertTrue(any("超过简洁预算" in error for error in result.errors))

    def test_market_cap_scale_must_match_price_and_share_count(self):
        pack = delivery_pack()
        pack["facts"].append({
            "id": "F-SHARES", "category": "market", "metric": "total_shares", "label": "总股本",
            "period": "2025-11-30", "period_type": "point", "unit": "shares", "value": 10,
            "status": "reported", "confidence": "high", "source_ids": ["MARKET"],
            "disclosed_at": "2025-11-30", "data_date": "2025-11-30",
        })
        self.assertAlmostEqual(assess_price(pack).market_cap, 700)
        pack["quote"]["market_cap"] = 70000.0
        with self.assertRaisesRegex(ValueError, "量级不符"):
            assess_price(pack)
        pack["quote"]["market_cap"] = 7.0
        with self.assertRaisesRegex(ValueError, "量级不符"):
            assess_price(pack)

    def test_ratio_unit_rejects_multiple_style_values(self):
        pack = delivery_pack()
        sample = {
            "id": "F-PE-BAD", "category": "market", "metric": "pe_ttm", "label": "市盈率测试",
            "period": "2025-11-30", "period_type": "point", "unit": "ratio", "value": 70.08,
            "status": "reported", "confidence": "high", "source_ids": ["MARKET"],
            "disclosed_at": "2025-11-30", "data_date": "2025-11-30",
        }
        pack["facts"].append(sample)
        errors = " ".join(validate_fact_pack(pack).errors)
        self.assertIn("unit=ratio", errors)
        sample["unit"] = "x"
        self.assertNotIn("unit=ratio", " ".join(validate_fact_pack(pack).errors))



NINE_CHAPTER_BODY = """## 结论速览

结论与核心赌注。

## 一、生意与行业

生意。

## 二、护城河与经济特征

护城河。

## 三、财务质量与资本效率

财务。

## 四、管理层、治理与资本配置

治理。

## 五、增长与关键变量

增长。

## 六、估值与安全边际

估值。

## 七、巴菲特标准体检

| 闸门 | 结果 | 证据 |
|---|---|---|
| 1 能力圈（自检） | 可理解性：相对容易（7/10） | 测试可理解；是否在你的能力圈内由你判断 |
| 2 生意质量 | 否决 | 增量 ROIC 为负 |
| 3 管理层治理 | 通过 | 未发现诚信否决 |
| 4 价格安全边际 | 不通过 | 安全边际不足 |

**五维评分：27/100**（可理解性 7/10 · 生意质量 7/25 · 资本回报 3/20 · 管理层 7/20 · 价格 3/25）

owner earnings 约 0.6 亿元；反向 DCF 隐含增速过高；安全边际为负。

### 巴菲特十二条准则速览

| # | 判断 |
|---:|---|
""" + "".join(f"| {i} | 测试 |\n" for i in range(1, 13)) + """
## 八、思维模型审查

**思维模型审查结论：** 不改变投资结论。最脆弱假设：客户自研让外购需求在三年内萎缩。

### 基本面审查

要回答的问题：这门生意、这份报表和这套激励机制哪里最可能看错？

| 模型 | 相关性 | 机制与证据 | 对结论 | 证伪条件 |
|---|---|---|---|---|
| 095 竞争优势与护城河 | Material | 转换成本依赖客户产线适配，客户自研会削弱[F:F-FY2024-REVENUE] | 削弱 | 连续两年自研型号出货占比超过 30% |
| 044 激励相容与委托代理 | Secondary | 管理层持股低，再投资决策的激励约束弱 | 不变 | 出现回报率低于资本成本的并购 |

### 行业审查

要回答的问题：行业均衡会不会被打破？

| 模型 | 相关性 | 机制与证据 | 对结论 | 证伪条件 |
|---|---|---|---|---|
| 066 进化军备竞赛 | Material | 同业扩产会压低价格，需求增长依赖渗透率提升[F:F-FY2024-REVENUE] | 削弱 | 行业产能利用率跌破 70% |
| 047 网络效应 | Secondary | 存量设备生态形成局部锁定，但证据来自访谈 | 强化 | 竞品在同等客户群体份额过半 |

### 未来审查

要回答的问题：未来 3–5 年最可能失效的一环是什么？

| 模型 | 相关性 | 机制与证据 | 对结论 | 证伪条件 |
|---|---|---|---|---|
| 031 基础概率与基准率 | Material | 同类电子件的替代周期通常三到五年[F:F-FY2024-REVENUE] | 削弱 | 第五年外购需求同比仍为正 |
| 067 路径依赖与历史偶然 | Secondary | 早期绑定单一客户形成路径依赖，结构脆弱 | 不变 | 前两大客户收入占比升至 60% |

### 关键未知与偏差自检

- 关键未知：客户自研良率未知；若良率超过 80% 则外购需求下降。
- 偏差自检：最可能犯锚定偏差，用 FY2024 年毛利率线性外推；客户资本开支指引连续两期上升可削弱它。

## 九、核心赌注、反方与跟踪

核心赌注与反方。

### 理解检验：五个关键问题

1. 问题一？
2. 问题二？
3. 问题三？
4. 问题四？
5. 问题五？

## 来源附录

- [S:SRC-FIN-001] 测试来源。
"""


def _nine_headers(body):
    headings = list(re.finditer(r"^ {0,3}#{1,2}[ \t]+(.+?)[ \t]*$", body, re.MULTILINE))
    return headings, [heading[1] for heading in headings]


class AIImpactTests(unittest.TestCase):
    SECTION = "### 未来五年 AI 影响\n\n**净影响：** 双向。新增收费可能被席位流失抵消。"

    def errors(self, section, *, mode="complete", date="2027-01-01", slot="增长。"):
        pack = delivery_pack()
        pack["research"].update(delivery_mode=mode, as_of_date=date)
        if mode == "limited":
            pack["research"]["limitations"] = ["未披露智能体独立收入，无法测算增量利润"]
        pack["insider_coverage"]["end_date"] = date
        pack["valuation"]["as_of_date"] = date
        self.assertEqual(validate_fact_pack(pack).errors, [])
        report = NINE_CHAPTER_BODY.replace(slot, section)
        return [e for e in validate_report(report, pack).errors if "未来五年 AI 影响" in e]

    def test_all_directions_and_uncertainty(self):
        for label in ("双向", "利好", "利空", "中性", "证据不足"):
            with self.subTest(label=label):
                self.assertEqual(self.errors(self.SECTION.replace("双向", label)), [])

    def test_not_a_theme_label_or_an_empty_heading(self):
        self.assertTrue(self.errors("**概念归属：** AI 算力"))
        self.assertTrue(self.errors(self.SECTION, slot="估值。"))
        self.assertTrue(self.errors(self.SECTION.split("。")[0] + "。"))
        self.assertTrue(self.errors(self.SECTION.replace("双向", "看涨")))
        self.assertTrue(self.errors(self.SECTION + "\n" + self.SECTION))

    def test_historical_and_limited_reports(self):
        self.assertEqual(self.errors("", date="2026-12-31"), [])
        for mode in ("archive", "limited"):
            self.assertEqual(self.errors("", mode=mode), [])


class AccountingFlagsTests(unittest.TestCase):
    SECTION = """### 财务美化与造假风险标注

**财务美化与造假风险标注：** 未见异常（十项已核）

本期十项均未触发，逐项数值与判定见折叠核对表。[F:F-FY2024-REVENUE]

:::details 展开：财务美化与造假风险十项核对表

| # | 指标 | 最近值 | 对照阈值 | 判定 | 证据或缺口 |
|---:|---|---:|---|---|---|
| 1 | 研发费用资本化 | 资本化率 0% | 关注线 15% | 正常 | [F:F-FY2024-REVENUE] |
| 2 | 无形资产与商誉膨胀 | 占净资产 5% | 关注线 20% | 正常 | [F:F-FY2024-REVENUE] |
| 3 | 非经常性损益依赖 | 占归母净利 3% | 关注线 10% | 正常 | [F:F-FY2024-REVENUE] |
| 4 | 应收与营收背离 | 增速差 1pp | 关注线 10pp | 正常 | [F:F-FY2024-REVENUE] |
| 5 | 存货与营收背离 | 增速差 2pp | 关注线 15pp | 正常 | [F:F-FY2024-REVENUE] |
| 6 | 现金流与利润背离 | 净现比 1.2 | 关注线 0.8 | 正常 | [F:F-FY2024-REVENUE] |
| 7 | 存贷双高 | 货币资金 10%、有息负债 5% | 两项均 >15% | 正常 | [F:F-FY2024-REVENUE] |
| 8 | 其他应收款与预付款异常 | 占净资产 2% | 关注线 10% | 正常 | [F:F-FY2024-REVENUE] |
| 9 | 在建工程与折旧政策 | 在建工程/固定资产 8% | 关注线 30% | 正常 | [F:F-FY2024-REVENUE] |
| 10 | 审计监管与治理信号 | 标准无保留意见 | 非标或立案为异常 | 正常 | [S:SRC-FIN-001] |

:::
"""

    def _body(self, section=None):
        text = NINE_CHAPTER_BODY.replace("## 三、财务质量与资本效率\n\n财务。",
                                         "## 三、财务质量与资本效率\n\n" + (section or self.SECTION))
        return _nine_headers(text) + (text,)

    def test_valid_accounting_flags_section_passes(self):
        headings, titles, body = self._body()
        result = ValidationResult()
        _validate_accounting_flags(body, headings, titles, result)
        self.assertEqual(result.errors, [])

    def test_missing_section_or_rows_fail(self):
        headings, titles = _nine_headers(NINE_CHAPTER_BODY)
        result = ValidationResult()
        _validate_accounting_flags(NINE_CHAPTER_BODY, headings, titles, result)
        self.assertTrue(any("财务美化与造假风险标注" in error for error in result.errors))

        no_inventory = "\n".join(
            line for line in self.SECTION.splitlines() if "存货与营收背离 |" not in line
        )
        headings, titles, body = self._body(no_inventory)
        result = ValidationResult()
        _validate_accounting_flags(body, headings, titles, result)
        self.assertTrue(any("存货与营收背离" in error for error in result.errors))

    def test_flagged_conclusion_requires_quantification(self):
        flagged = self.SECTION.replace(
            "**财务美化与造假风险标注：** 未见异常（十项已核）",
            "**财务美化与造假风险标注：** 高风险（1 项异常）：研发费用资本化",
        ).replace("| 1 | 研发费用资本化 | 资本化率 0% | 关注线 15% | 正常 |",
                  "| 1 | 研发费用资本化 | 资本化率 45% | 异常线 30% | 异常 |")
        headings, titles, body = self._body(flagged)
        result = ValidationResult()
        _validate_accounting_flags(body, headings, titles, result)
        self.assertTrue(any("剔除" in error for error in result.errors))
        quantified = flagged.replace("本期十项均未触发，逐项数值与判定见折叠核对表。",
                                     "研发资本化 1.2 亿元，剔除费用化后归母净利少 25%、ROE 从 12% 降到 9%。")
        headings, titles, body = self._body(quantified)
        result = ValidationResult()
        _validate_accounting_flags(body, headings, titles, result)
        self.assertEqual(result.errors, [])

    def test_two_watch_items_without_abnormal_is_high_risk(self):
        high = (
            self.SECTION
            .replace(
                "**财务美化与造假风险标注：** 未见异常（十项已核）",
                "**财务美化与造假风险标注：** 高风险（2 项关注）：存货与营收背离、现金流与利润背离",
            )
            .replace("| 5 | 存货与营收背离 | 增速差 2pp | 关注线 15pp | 正常 |",
                     "| 5 | 存货与营收背离 | 增速差 20pp | 关注线 15pp | 关注 |")
            .replace("| 6 | 现金流与利润背离 | 净现比 1.2 | 关注线 0.8 | 正常 |",
                     "| 6 | 现金流与利润背离 | 净现比 0.6 | 关注线 0.8 | 关注 |")
            .replace("本期十项均未触发，逐项数值与判定见折叠核对表。",
                     "调整后存货补提跌价使归母净利少 5%，调整后净现比 0.6。")
        )
        headings, titles, body = self._body(high)
        result = ValidationResult()
        _validate_accounting_flags(body, headings, titles, result)
        self.assertEqual(result.errors, [])

    def test_high_risk_with_single_watch_item_still_fails(self):
        bad = self.SECTION.replace(
            "**财务美化与造假风险标注：** 未见异常（十项已核）",
            "**财务美化与造假风险标注：** 高风险（1 项关注）：存货与营收背离",
        ).replace("| 5 | 存货与营收背离 | 增速差 2pp | 关注线 15pp | 正常 |",
                  "| 5 | 存货与营收背离 | 增速差 20pp | 关注线 15pp | 关注 |")
        headings, titles, body = self._body(bad)
        result = ValidationResult()
        _validate_accounting_flags(body, headings, titles, result)
        self.assertTrue(any("高风险" in error for error in result.errors))


class MentalAuditChapterTests(unittest.TestCase):
    def test_nine_chapter_body_passes_concise_structure_and_audit_checks(self):
        headings, titles = _nine_headers(NINE_CHAPTER_BODY)
        result = ValidationResult()
        _validate_concise_structure(NINE_CHAPTER_BODY, headings, titles, result)
        self.assertEqual(result.errors, [])
        result = ValidationResult()
        _validate_mental_audit_chapter(NINE_CHAPTER_BODY, headings, titles, result)
        self.assertEqual(result.errors, [])
        result = ValidationResult()
        _validate_conciseness(NINE_CHAPTER_BODY, headings, titles, result)
        self.assertEqual(result.errors, [])

    def test_audit_chapter_requires_sections_models_falsification_and_conclusion_line(self):
        cases = {
            "第八章须含小节「### 未来审查」": NINE_CHAPTER_BODY.replace("### 未来审查", "### 其他"),
            "思维模型审查结论": NINE_CHAPTER_BODY.replace(
                "**思维模型审查结论：** 不改变投资结论。", "审查结论见正文。"),
            "已同步": NINE_CHAPTER_BODY.replace("不改变投资结论。", "需下调投资结论。"),
            "偏差": NINE_CHAPTER_BODY.replace("偏差", ""),
        }
        for expected, body in cases.items():
            headings, titles = _nine_headers(body)
            result = ValidationResult()
            _validate_mental_audit_chapter(body, headings, titles, result)
            self.assertTrue(any(expected in error for error in result.errors), (expected, result.errors))
        synced = NINE_CHAPTER_BODY.replace(
            "**思维模型审查结论：** 不改变投资结论。",
            "**思维模型审查结论：** 需下调投资结论。已同步更新结论速览与第六章。")
        headings, titles = _nine_headers(synced)
        result = ValidationResult()
        _validate_mental_audit_chapter(synced, headings, titles, result)
        self.assertEqual(result.errors, [])
        no_falsify = NINE_CHAPTER_BODY.replace("| 对结论 | 证伪条件 |", "| 对结论 | 备注 |", 1)
        headings, titles = _nine_headers(no_falsify)
        result = ValidationResult()
        _validate_mental_audit_chapter(no_falsify, headings, titles, result)
        self.assertTrue(any("证伪" in error for error in result.errors))

    def test_complete_report_dated_after_cutoff_requires_audit_chapter(self):
        pack = delivery_pack()
        pack["research"]["as_of_date"] = "2026-12-26"
        pack["insider_coverage"]["end_date"] = "2026-12-26"
        pack["valuation"]["as_of_date"] = "2026-12-26"
        self.assertTrue(validate_fact_pack(pack).ok, validate_fact_pack(pack).errors)
        result = validate_report(delivery_draft(pack), pack)
        self.assertIn("报告缺少章节：八、思维模型审查", result.errors)

    def test_legacy_eight_chapter_dated_report_still_validates(self):
        pack = delivery_pack()
        self.assertEqual(pack["research"]["as_of_date"], "2025-11-30")
        result = validate_report(delivery_draft(pack), pack)
        self.assertTrue(result.ok, result.errors)


if __name__ == "__main__":
    unittest.main()
