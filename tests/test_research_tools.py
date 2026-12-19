from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from research_core import (  # noqa: E402
    derive_financial_metrics,
    validate_fact_pack,
    validate_report,
)


def reported_fact(
    period: str,
    metric: str,
    label: str,
    value: float,
    unit: str = "CNY_million",
) -> dict:
    return {
        "id": f"F-{period}-{metric.upper()}",
        "category": "financial",
        "metric": metric,
        "label": label,
        "value": value,
        "unit": unit,
        "period": period,
        "period_type": "FY",
        "data_date": f"{period.removeprefix('FY')}-12-31",
        "disclosed_at": f"{int(period.removeprefix('FY')) + 1}-03-28",
        "source_ids": ["SRC-FIN-001"],
        "source_field": metric,
        "status": "reported",
        "calculation": None,
        "restated": False,
        "confidence": "high",
        "notes": "合成测试数据，不代表真实公司",
    }


def build_raw_pack() -> dict:
    facts = [reported_fact("FY2021", "equity_parent", "归母净资产", 500)]
    annual_values = {
        "FY2022": {
            "revenue": 1000,
            "gross_profit": 400,
            "net_profit_parent": 100,
            "equity_parent": 600,
            "total_liabilities": 700,
            "total_assets": 1400,
            "adjusted_net_profit": 90,
            "cfo": 130,
            "cfi": -80,
            "cff": -20,
        },
        "FY2023": {
            "revenue": 1200,
            "gross_profit": 504,
            "net_profit_parent": 132,
            "equity_parent": 720,
            "total_liabilities": 780,
            "total_assets": 1600,
            "adjusted_net_profit": 120,
            "cfo": 160,
            "cfi": -100,
            "cff": -25,
        },
        "FY2024": {
            "revenue": 1500,
            "gross_profit": 660,
            "net_profit_parent": 180,
            "equity_parent": 880,
            "total_liabilities": 820,
            "total_assets": 1800,
            "adjusted_net_profit": 165,
            "cfo": 220,
            "cfi": -140,
            "cff": -30,
        },
    }
    labels = {
        "revenue": "营业收入",
        "gross_profit": "毛利",
        "net_profit_parent": "归母净利润",
        "equity_parent": "归母净资产",
        "total_liabilities": "总负债",
        "total_assets": "总资产",
        "adjusted_net_profit": "扣非净利润",
        "cfo": "经营活动现金流量净额",
        "cfi": "投资活动现金流量净额",
        "cff": "筹资活动现金流量净额",
    }
    for period, values in annual_values.items():
        for metric, value in values.items():
            facts.append(reported_fact(period, metric, labels[metric], value))

    return {
        "schema_version": "1.0.0",
        "research": {
            "company_name": "合成测试公司",
            "ticker": "TEST001",
            "exchange": "TEST",
            "as_of_date": "2025-11-30",
            "financials_through": "2024-12-31",
            "market_data_as_of": "2025-11-29T15:00:00+08:00",
            "currency": "CNY",
            "unit": "million",
            "accounting_standard": "中国企业会计准则",
        },
        "sources": [
            {
                "id": "SRC-FIN-001",
                "type": "financial_skill",
                "name": "synthetic-financial-skill",
                "title": "合成财务字段查询",
                "url": None,
                "queried_at": "2025-11-30T10:00:00+08:00",
                "published_at": None,
                "period": "FY2021-FY2024",
                "locator": "test-query-001",
                "coverage": [
                    "revenue",
                    "gross_profit",
                    "net_profit_parent",
                    "equity_parent",
                    "total_liabilities",
                    "total_assets",
                    "adjusted_net_profit",
                    "cfo",
                    "cfi",
                    "cff",
                ],
                "notes": "仅用于测试",
            },
            {
                "id": "SRC-REL-001",
                "type": "company_filing",
                "name": "测试公告",
                "title": "客户与供应商公告",
                "url": "https://example.invalid/relationship",
                "queried_at": None,
                "published_at": "2024-08-01",
                "period": "FY2024",
                "locator": "第 8 页",
                "coverage": ["customer", "supplier"],
                "notes": "仅用于测试",
            },
            {
                "id": "SRC-INS-001",
                "type": "exchange",
                "name": "测试交易所",
                "title": "增持结果公告与检索页",
                "url": "https://example.invalid/insider",
                "queried_at": "2025-11-30T10:30:00+08:00",
                "published_at": "2024-06-01",
                "period": "2022-11-30/2025-11-30",
                "locator": "公告编号 TEST-001",
                "coverage": ["insider_transactions"],
                "insider_directions": ["increase", "decrease"],
                "notes": "仅用于测试",
            },
        ],
        "facts": facts,
        "products": [
            {
                "id": "P-PRODUCT-001",
                "name": "测试工业控制器 X1",
                "type": "product",
                "use": "用于测试生产线控制",
                "charging_model": "按设备销售",
                "revenue_contribution": None,
                "evidence_period": "FY2024",
                "status": "confirmed",
                "source_ids": ["SRC-REL-001"],
                "notes": "仅用于测试",
            }
        ],
        "relationships": [
            {
                "id": "REL-CUSTOMER-001",
                "subject": "合成测试公司",
                "relation": "customer",
                "counterparty": "测试客户股份有限公司",
                "evidence_period": "FY2024",
                "status": "confirmed",
                "source_ids": ["SRC-REL-001"],
                "notes": "仅用于测试",
            },
            {
                "id": "REL-SUPPLIER-001",
                "subject": "合成测试公司",
                "relation": "supplier",
                "counterparty": "测试供应商股份有限公司",
                "evidence_period": "FY2024",
                "status": "confirmed",
                "source_ids": ["SRC-REL-001"],
                "notes": "仅用于测试",
            },
        ],
        "insider_transactions": [
            {
                "id": "INS-2024-001",
                "person": "测试实控人",
                "role": "actual_controller",
                "action": "increase",
                "plan_announced_at": "2024-01-10",
                "executed_at": "2024-05-31",
                "shares": 100000,
                "amount": 1200000,
                "currency": "CNY",
                "status": "completed",
                "passive": False,
                "source_ids": ["SRC-INS-001"],
                "notes": "仅用于测试",
            }
        ],
        "insider_coverage": {
            "start_date": "2022-11-30",
            "end_date": "2025-11-30",
            "source_ids": ["SRC-INS-001"],
            "no_records_statement": None,
        },
        "assumptions": [],
        "conflicts": [],
    }


def build_complete_pack() -> dict:
    pack, _ = derive_financial_metrics(build_raw_pack())
    return pack


def build_report(pack: dict) -> str:
    financial_tags = " ".join(
        f"[F:{fact['id']}]"
        for fact in pack["facts"]
        if fact.get("period") in {"FY2022", "FY2023", "FY2024"}
        and fact.get("metric")
        in {
            "revenue",
            "gross_margin",
            "net_margin",
            "roe",
            "debt_to_assets",
            "adjusted_net_profit",
            "cfo",
            "cfi",
            "cff",
        }
    )
    return f"""# 合成测试公司研究报告

研究日期：2025-11-30；最新财报期间：FY2024。

## 一、公司如何赚钱
具体产品、客户和上下游关系。[P:P-PRODUCT-001] [REL:REL-CUSTOMER-001] [REL:REL-SUPPLIER-001]

### 行业背景与发展情况
测试行业处于成长期，2024 年全球市场规模约 1200 亿元、国内约 500 亿元、同比增速约 15%，下游应用集中在汽车与工业设备，需求增长主要来自渗透率提升。供给端产能利用率约 80%，在建产能约 15%，关键原材料价格近两年先涨后跌，库存处于中位。竞争格局 CR5 约 60%，前三家份额分别为 25%、18%、10%，国产化率约 70%，竞争以技术迭代与价格并行。政策层面有专项规划与准入标准，未来三年关键变量是渗透率、价格与出口份额。公司处于第二梯队，份额约 8%，行业格局对公司的含义是份额提升依赖新产品放量。

## 二、竞争优势与护城河
测试内容。

## 三、经济特征与护城河类比
测试内容。

## 四、财务质量与资本效率
FY2022、FY2023、FY2024 的营收、毛利率、净利率、ROE、资产负债率、扣非净利润、经营活动现金流、投资活动现金流、筹资活动现金流如下。
{financial_tags}

## 五、管理层与资本配置
实控人增持。[INS:INS-2024-001]

## 六、未来增长与关键变量
测试内容。

## 七、市场预期、估值与安全边际
测试内容。

## 八、核心投资命题与反方论证
测试内容。

## 九、结论与跟踪清单
测试内容。

## 十、巴菲特十二条准则速览

### 企业准则

1. **生意是否简单易懂？** 容易理解。公司靠向设备厂销售控制模块赚钱。
2. **经营历史是否稳定？** 样本期内较稳定。近三年经营现金流均为正。
3. **长期前景是否良好？** 还有待验证。客户自研可能压缩外购需求。

### 管理准则

4. **管理层是否理性？** 证据不足。缺少历史再投资项目的回报数据。
5. **管理层对股东是否坦诚？** 暂无结论。缺少对业绩目标与实际结果的跟踪。
6. **管理层能否抵抗组织惯性？** 证据不足。尚未核对低回报项目的退出记录。

### 财务准则

7. **净资产收益率是否可持续？** 暂无法确认。需进一步核对财务杠杆的贡献。
8. **股东盈余是多少？** 现有数据无法估算。缺少设备维持性投入的披露。
9. **利润率是否高且可持续？** 暂无行业比较依据。尚未取得同业可比数据。
10. **每留存 1 元利润是否创造至少 1 元市值？** 暂不可核验。缺少可比期间的留存利润与市值数据。

### 市场准则

11. **企业值多少钱？** 暂不估值。未来维持性投入缺少依据。
12. **现价是否有安全边际？** 暂无法判断。尚无可用于比较的内在价值基准。

## 十一、理解检验：五个关键问题

1. 客户为什么为控制模块付费？
2. 客户更换控制模块时要承担哪些成本？
3. 下游设备需求如何传导至模块出货量？
4. 模块销量增加会带来多少额外营运资金需求？
5. 哪些证据可以检验客户是否开始自研控制模块？

## 最终结论：当前价格是否具备吸引力

暂无法判断。缺少维持性投入，无法建立可与现价比较的自由现金流折现估值。

## 来源附录

1. 财务数据。[S:SRC-FIN-001]
2. 产业链关系。[S:SRC-REL-001]
3. 内部人交易。[S:SRC-INS-001]
"""


class FactPackTests(unittest.TestCase):
    def test_derives_required_ratios_and_validates(self) -> None:
        pack, changes = derive_financial_metrics(build_raw_pack())
        result = validate_fact_pack(pack)

        self.assertTrue(result.ok, result.errors)
        self.assertIn("FY2024:gross_margin", changes)
        self.assertIn("FY2024:roe", changes)
        gross_margin = next(
            fact
            for fact in pack["facts"]
            if fact.get("metric") == "gross_margin" and fact.get("period") == "FY2024"
        )
        self.assertAlmostEqual(gross_margin["value"], 0.44)
        self.assertEqual(gross_margin["status"], "calculated")
        self.assertEqual(
            gross_margin["calculation"]["input_fact_ids"],
            ["F-FY2024-GROSS_PROFIT", "F-FY2024-REVENUE"],
        )

    def test_rejects_required_metric_without_financial_skill_provenance(self) -> None:
        pack = build_complete_pack()
        pack["sources"][0]["type"] = "media"

        result = validate_fact_pack(pack)

        self.assertFalse(result.ok)
        self.assertTrue(
            any("未追溯到 financial_skill" in error for error in result.errors),
            result.errors,
        )

    def test_rejects_missing_required_trend_record(self) -> None:
        pack = build_complete_pack()
        pack["facts"] = [
            fact
            for fact in pack["facts"]
            if not (fact.get("metric") == "cff" and fact.get("period") == "FY2024")
        ]

        result = validate_fact_pack(pack)

        self.assertFalse(result.ok)
        self.assertIn("FY2024 缺少必需趋势字段 cff 的事实记录", result.errors)

    def test_rejects_insider_search_shorter_than_three_years(self) -> None:
        pack = build_complete_pack()
        pack["insider_coverage"]["start_date"] = "2024-01-01"

        result = validate_fact_pack(pack)

        self.assertFalse(result.ok)
        self.assertIn("高管及实控人增减持检索覆盖不足 3 年", result.errors)

    def test_rejects_information_disclosed_after_as_of_date(self) -> None:
        pack = build_complete_pack()
        target = next(
            fact for fact in pack["facts"] if fact.get("id") == "F-FY2024-REVENUE"
        )
        target["disclosed_at"] = "2025-12-01"

        result = validate_fact_pack(pack)

        self.assertFalse(result.ok)
        self.assertTrue(any("违反时点一致性" in error or "不能用于该时点研究" in error for error in result.errors))

    def test_rejects_fact_pack_without_specific_product(self) -> None:
        pack = build_complete_pack()
        pack["products"] = []

        result = validate_fact_pack(pack)

        self.assertFalse(result.ok)
        self.assertIn("事实包至少需要一项具体产品或服务记录", result.errors)


class ReportValidationTests(unittest.TestCase):
    def test_complete_report_passes(self) -> None:
        pack = build_complete_pack()
        result = validate_report(build_report(pack), pack)

        self.assertTrue(result.ok, result.errors)

    def test_price_conclusion_precedes_sources_and_has_content(self) -> None:
        pack = build_complete_pack()
        report = build_report(pack)
        heading = "## 最终结论：当前价格是否具备吸引力"
        preceding, conclusion = report.split(heading, 1)
        body, sources = conclusion.split("\n## 来源附录", 1)
        misplaced = f"{preceding}## 来源附录{sources}\n{heading}{body}"

        self.assertNotIn("报告缺少末节", "\n".join(validate_report(report, pack).warnings))
        self.assertIn(
            "价格吸引力结论必须紧接在来源附录之前，来源附录作为报告末节",
            validate_report(misplaced, pack).errors,
        )
        self.assertIn(
            "价格吸引力结论缺少明确判断及依据",
            validate_report(f"{preceding}{heading}\n\n## 来源附录{sources}", pack).errors,
        )
        legacy = validate_report(f"{preceding}## 来源附录{sources}", pack)
        self.assertIn("报告缺少末节", "\n".join(legacy.warnings))

    def test_report_requires_buffett_check_in_new_structure(self) -> None:
        pack = build_complete_pack()
        report = build_report(pack)
        before_buffett, rest = report.split("\n## 十、巴菲特十二条准则速览", 1)
        buffett, remaining = rest.split("\n## 十一、理解检验：五个关键问题", 1)
        without_buffett = f"{before_buffett}\n## 十一、理解检验：五个关键问题{remaining}"

        missing = validate_report(without_buffett, pack)
        self.assertIn("报告缺少章节：十、巴菲特十二条准则速览", missing.errors)

        misplaced = validate_report(
            f"{without_buffett}\n## 十、巴菲特十二条准则速览{buffett}", pack
        )
        self.assertIn("巴菲特准则章必须位于结论与理解检验之间", misplaced.errors)

        legacy = validate_report(without_buffett.replace("## 十一、理解检验", "## 十、理解检验"), pack)
        self.assertTrue(legacy.ok, legacy.errors)

    def test_buffett_check_requires_all_twelve_numbered_items(self) -> None:
        pack = build_complete_pack()
        report = build_report(pack)
        for edited_report in (
            report.replace("12. **现价是否有安全边际？** 暂无法判断。尚无可用于比较的内在价值基准。\n", ""),
            report.replace("12. **现价是否有安全边际", "11. **现价是否有安全边际"),
        ):
            with self.subTest(edited_report=edited_report):
                result = validate_report(edited_report, pack)
                self.assertIn("巴菲特准则章必须按 1–12 连续编号逐题作答", result.errors)

    def test_report_requires_industry_background(self) -> None:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from test_delivery_contract import delivery_draft, delivery_pack

        pack = delivery_pack()
        report = delivery_draft(pack)
        marker = "### 行业背景与发展情况"
        self.assertIn(marker, report)
        start = report.index(marker)
        end = report.index("## 二、竞争优势与护城河")
        missing = validate_report(report[:start] + report[end:], pack)
        self.assertTrue(any("行业背景与发展情况" in error for error in missing.errors))
        short = validate_report(report[:start] + marker + "\n\n太短。\n\n" + report[end:], pack)
        self.assertTrue(any("200 字" in error for error in short.errors))
        qualitative = validate_report(
            report[:start] + marker + "\n\n"
            + "行业处于成长期，竞争格局稳定，政策支持，前景良好，公司份额领先。" * 10
            + "\n\n" + report[end:],
            pack,
        )
        self.assertTrue(any("数字" in error for error in qualitative.errors))

    def test_unknown_evidence_tag_and_missing_chapter_fail(self) -> None:
        pack = build_complete_pack()
        report = build_report(pack).replace("## 六、未来增长与关键变量\n", "")
        report += "\n不存在的事实 [F:F-UNKNOWN]\n"

        result = validate_report(report, pack)

        self.assertFalse(result.ok)
        self.assertTrue(any("六、未来增长与关键变量" in error for error in result.errors))
        self.assertTrue(any("F-UNKNOWN" in error for error in result.errors))

    def test_uncited_financial_year_fails(self) -> None:
        pack = build_complete_pack()
        report = build_report(pack).replace("[F:F-FY2024-REVENUE]", "")

        result = validate_report(report, pack)

        self.assertFalse(result.ok)
        self.assertTrue(any("营收" in error and "FY2024" in error for error in result.errors))

    def test_report_requires_questions_before_conclusion(self) -> None:
        pack = build_complete_pack()
        report = build_report(pack)
        before_questions, content_after_heading = report.split("\n## 十一、理解检验：五个关键问题", 1)
        questions, rest = content_after_heading.split("\n## 最终结论：当前价格是否具备吸引力", 1)

        missing = validate_report(
            f"{before_questions}\n## 最终结论：当前价格是否具备吸引力{rest}", pack
        )
        self.assertIn("报告缺少章节：十一、理解检验：五个关键问题", missing.errors)

        misplaced = validate_report(
            f"{before_questions}\n## 最终结论：当前价格是否具备吸引力{rest}\n"
            f"## 十一、理解检验：五个关键问题{questions}",
            pack,
        )
        self.assertIn(
            "理解检验章必须紧接在来源附录之前，结论已放在开篇", misplaced.errors
        )

    def test_questions_chapter_requires_exactly_five_numbered_items(self) -> None:
        pack = build_complete_pack()
        report = build_report(pack)
        reports = {
            4: report.replace("5. 哪些证据可以检验客户是否开始自研控制模块？\n", ""),
            6: report.replace(
                "\n## 最终结论：当前价格是否具备吸引力",
                "6. 多余的题目？\n\n## 最终结论：当前价格是否具备吸引力",
            ),
        }
        for count, edited_report in reports.items():
            with self.subTest(count=count):
                result = validate_report(edited_report, pack)
                self.assertIn(f"理解检验章必须包含 5 个编号题目，实际为 {count} 个", result.errors)


class CommandLineTests(unittest.TestCase):
    def test_fact_pack_validate_command(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            facts_path = Path(directory) / "facts.json"
            facts_path.write_text(
                json.dumps(build_complete_pack(), ensure_ascii=False), encoding="utf-8"
            )
            completed = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "fact_pack.py"),
                    "validate",
                    str(facts_path),
                ],
                check=False,
                capture_output=True,
                text=True,
            )

        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertTrue(completed.stdout.startswith("PASS"))


if __name__ == "__main__":
    unittest.main()
