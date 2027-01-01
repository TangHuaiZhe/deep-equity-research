"""发布门禁 site_audit.py 的回归测试：覆盖估值口径、正文/图表一致性、负权益措辞与 CLI 退出码。"""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import site_audit  # noqa: E402


DEFAULT_CHART = {
    "当前总市值": 120.0,
    "悲观权益价值": 50.0,
    "基准权益价值": 100.0,
    "乐观权益价值": 150.0,
    "概率加权权益价值": 95.0,
    "最高观察市值": 80.0,
}

DEFAULT_PROB_TABLE = """<table>
<thead><tr><th>情景</th><th>权益价值（亿元）</th><th>概率</th></tr></thead>
<tbody>
<tr><td>悲观</td><td>50</td><td>30%</td></tr>
<tr><td>基准</td><td>100</td><td>50%</td></tr>
<tr><td>乐观</td><td>150</td><td>20%</td></tr>
</tbody></table>"""


def _details(label: str, equity: float, pv: float, adjustment: float = 10.0,
             next_cf: float = 10.0, last_cf: float = 10.5) -> str:
    return f"""<details open><summary>{label}情景逐期折现和权益桥接</summary>
<p>首期现金流 {next_cf} 亿元</p>
<table><tr><td>年度</td><td>现金流（亿元）</td></tr>
<tr><td>2027</td><td>{next_cf}</td></tr>
<tr><td>2028</td><td>{last_cf}</td></tr></table>
<table><tr><td>项目</td><td>金额（亿元）</td></tr>
<tr><td>现金流合计现值</td><td>{pv}</td></tr>
<tr><td>加：净现金</td><td>{adjustment}</td></tr>
<tr><td>普通股权益价值</td><td>{equity}</td></tr></table>
</details>"""


def build_report(
    chart: dict[str, float] | None = None,
    *,
    margin: str = "20%",
    conclusion: str = "基准情景权益价值 100 亿元；概率加权权益价值 95 亿元；最高观察市值 80 亿元。",
    probability_table: str = DEFAULT_PROB_TABLE,
    extra_body: str = "",
    details: dict[str, str] | None = None,
) -> str:
    values = dict(DEFAULT_CHART if chart is None else chart)
    chart_items = "".join(
        f'<li><span>{label}</span><span class="chart-value">{value}</span></li>'
        for label, value in values.items()
    )
    if details is None:
        details = {
            "悲观": _details("悲观", values["悲观权益价值"], values["悲观权益价值"] - 10.0),
            "基准": _details("基准", values["基准权益价值"], values["基准权益价值"] - 10.0),
            "乐观": _details("乐观", values["乐观权益价值"], values["乐观权益价值"] - 10.0),
        }
    details_html = "".join(details[label] for label in ("悲观", "基准", "乐观") if label in details)
    return f"""<!doctype html><html><body>
<figure class="data-chart"><figcaption><strong>公司市值与内在价值</strong></figcaption><ul>{chart_items}</ul></figure>
<p>安全边际采用基准情景，要求折价 {margin}。</p>
<h2>结论速览</h2><p>{conclusion}</p>
<h2>估值</h2>{probability_table}{extra_body}
{details_html}
</body></html>"""


class SiteAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.site = Path(self.tmp.name) / "site"
        (self.site / "reports").mkdir(parents=True)

    def _audit(self, html: str) -> list[str]:
        path = self.site / "reports" / "sample.html"
        path.write_text(html, encoding="utf-8")
        checked, issues = site_audit.audit_report(path)
        self.assertTrue(checked)
        return [issue.code for issue in issues]

    def _main(self, *args: str) -> tuple[int, str]:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = site_audit.main(list(args))
        return code, stdout.getvalue()

    def test_valid_report_passes(self) -> None:
        self.assertEqual(self._audit(build_report()), [])

    def test_ceiling_formula_mismatch(self) -> None:
        chart = dict(DEFAULT_CHART, 最高观察市值=90.0)
        html = build_report(
            chart,
            conclusion="基准情景权益价值 100 亿元；概率加权权益价值 95 亿元；最高观察市值 90 亿元。",
        )
        self.assertIn("VAL_CEILING_FORMULA", self._audit(html))

    def test_weighted_value_mismatch(self) -> None:
        chart = dict(DEFAULT_CHART, 概率加权权益价值=100.0)
        html = build_report(
            chart,
            conclusion="基准情景权益价值 100 亿元；概率加权权益价值 100 亿元；最高观察市值 80 亿元。",
        )
        self.assertIn("VAL_WEIGHTED_MISMATCH", self._audit(html))

    def test_base_and_weighted_nonpositive(self) -> None:
        chart = dict(DEFAULT_CHART, 基准权益价值=-10.0, 概率加权权益价值=-5.0)
        self.assertIn("VAL_BASE_NONPOSITIVE", self._audit(build_report(chart)))
        self.assertIn("VAL_WEIGHTED_NONPOSITIVE", self._audit(build_report(chart)))

    def test_conclusion_text_chart_mismatch(self) -> None:
        html = build_report(
            conclusion="基准情景权益价值 130 亿元；概率加权权益价值 95 亿元；最高观察市值 80 亿元。",
        )
        self.assertIn("TEXT_CHART_MISMATCH", self._audit(html))

    def test_usd_conclusion_unit_mismatch(self) -> None:
        html = build_report(
            conclusion="基准情景权益价值 11,247 亿美元；概率加权权益价值 95 亿美元；最高观察市值 80 亿美元。",
        )
        self.assertIn("TEXT_CHART_MISMATCH", self._audit(html))

    def test_reverse_fcf_million_yi_unit_mismatch(self) -> None:
        html = build_report(
            extra_body=(
                "<p>现价要求 2036 年自由现金流达到 30,750 亿美元。</p>"
                "<p>另一口径为 2036 年自由现金流约 307.5 亿美元。</p>"
            )
        )
        self.assertIn("FCFF_TEXT_UNIT_MISMATCH", self._audit(html))

    def test_evidence_million_unit_scale_mismatch(self) -> None:
        evidence = (
            '<ul><li id="ev-F-F-VAL-BASE">'
            "<span>F:F-VAL-BASE</span>"
            "<span>基准情景权益价值 100.0 百万美元</span></li></ul>"
        )
        codes = self._audit(build_report(extra_body=evidence))
        self.assertIn("EVIDENCE_UNIT_SCALE_MISMATCH", codes)

    def test_evidence_exact_id_ignores_peer_market_cap(self) -> None:
        doc = (
            '<li id="ev-F-F-PEER-NARI-MCAP"><span>同业市值 1,979.83 亿人民币</span></li>'
            '<li id="ev-F-F-MCAP"><span>本公司总市值 100.0 亿人民币</span></li>'
        )
        values = site_audit._evidence_amounts_yi(doc, "MCAP")
        self.assertEqual(values, [100.0])

    def test_reverse_fcf_evidence_unit_mismatch(self) -> None:
        issues: list[site_audit.Issue] = []
        site_audit._check_reverse_fcf_text(
            "现价要求 2036 年自由现金流达到 30,750 亿美元。",
            issues,
            expected_yi=307.5,
        )
        self.assertIn("FCFF_EVIDENCE_UNIT_MISMATCH", [issue.code for issue in issues])

    def test_sensitivity_table_scale_mismatch(self) -> None:
        table = """
        <p>折现率 11.0%，永续增速 3.0%。</p>
        <table>
        <thead><tr><th>折现率＼永续增速</th><th>2.0%</th><th>3.0%</th></tr></thead>
        <tbody><tr><td>11.0%</td><td>900.0</td><td>1,000.0</td></tr></tbody>
        </table>
        """
        html = build_report(extra_body=table)
        self.assertIn("SENSITIVITY_SCALE_MISMATCH", self._audit(html))

    def test_negative_bear_wording_and_explanation(self) -> None:
        chart = dict(DEFAULT_CHART, 悲观权益价值=-5.0, 概率加权权益价值=78.5)
        html = build_report(
            chart,
            conclusion="基准情景权益价值 100 亿元；概率加权权益价值 78.5 亿元；最高观察市值 80 亿元。",
            extra_body="<p>悲观 -5 亿元（股权归零）。</p>",
        )
        codes = self._audit(html)
        self.assertIn("NEG_BEAR_WORDING", codes)
        self.assertIn("NEG_BEAR_EXPLANATION", codes)

    def test_negative_bear_zero_wording_is_blocked(self) -> None:
        chart = dict(DEFAULT_CHART, 悲观权益价值=-5.0, 概率加权权益价值=78.5)
        html = build_report(
            chart,
            conclusion="基准情景权益价值 100 亿元；概率加权权益价值 78.5 亿元；最高观察市值 80 亿元。",
            extra_body="<p>悲观情景权益按 0 计，企业价值低于净负债。</p>",
        )
        codes = self._audit(html)
        self.assertIn("NEG_BEAR_WORDING", codes)
        self.assertNotIn("NEG_BEAR_EXPLANATION", codes)

    def test_negative_bear_with_net_debt_explanation_passes(self) -> None:
        chart = dict(DEFAULT_CHART, 悲观权益价值=-5.0, 概率加权权益价值=78.5)
        html = build_report(
            chart,
            conclusion="基准情景权益价值 100 亿元；概率加权权益价值 78.5 亿元；最高观察市值 80 亿元。",
            extra_body="<p>悲观情景股东权益为负：企业价值不足以覆盖净负债。</p>",
        )
        self.assertEqual(self._audit(html), [])

    def test_details_terminal_scale(self) -> None:
        details = {
            "悲观": _details("悲观", 50.0, 40.0),
            "基准": _details("基准", 100.0, 90.0, next_cf=0.01, last_cf=10.5),
            "乐观": _details("乐观", 150.0, 140.0),
        }
        self.assertIn("DETAIL_TERMINAL_SCALE", self._audit(build_report(details=details)))

    def test_details_bridge_mismatch(self) -> None:
        details = {
            "悲观": _details("悲观", 50.0, 40.0),
            "基准": _details("基准", 100.0, 90.0, adjustment=1.0),
            "乐观": _details("乐观", 150.0, 140.0),
        }
        self.assertIn("DETAIL_BRIDGE_MISMATCH", self._audit(build_report(details=details)))

    def test_details_missing(self) -> None:
        details = {"悲观": _details("悲观", 50.0, 40.0), "基准": _details("基准", 100.0, 90.0)}
        self.assertIn("DETAIL_MISSING", self._audit(build_report(details=details)))

    def test_transposed_probability_table(self) -> None:
        table = """<table>
<tr><th>假设</th><th>基准</th><th>悲观</th><th>乐观</th></tr>
<tr><td>概率</td><td>50%</td><td>30%</td><td>20%</td></tr>
</table>"""
        html = build_report(probability_table=table)
        doc_path = self.site / "reports" / "transposed.html"
        doc_path.write_text(html, encoding="utf-8")
        probs, source = site_audit.extract_probability_tables(html)
        self.assertEqual(source, "table")
        self.assertEqual(probs, {"悲观": 30.0, "基准": 50.0, "乐观": 20.0})
        self.assertEqual(self._audit(html), [])

    def test_probability_table_tolerates_evidence_superscript(self) -> None:
        table = """<table>
<thead><tr><th>情景</th><th>权益价值（亿元）</th><th>概率</th></tr></thead>
<tbody>
<tr><td>悲观 <sup class="ev-mark">F</sup></td><td>50</td><td>30%</td></tr>
<tr><td>基准 <sup class="ev-mark">F</sup></td><td>100</td><td>50%</td></tr>
<tr><td>乐观 <sup class="ev-mark">F</sup></td><td>150</td><td>20%</td></tr>
</tbody></table>"""
        probs, _ = site_audit.extract_probability_tables(build_report(probability_table=table))
        self.assertEqual(probs, {"悲观": 30.0, "基准": 50.0, "乐观": 20.0})

    def test_pipe_probability_table_fallback(self) -> None:
        table = """<p>
| 情景 | 权益价值（亿元） | 概率 |
| 悲观 | 50 | 30% |
| 基准 | 100 | 50% |
| 乐观 | 150 | 20% |
</p>"""
        probs, _ = site_audit.extract_probability_tables(build_report(probability_table=table))
        self.assertEqual(probs, {"悲观": 30.0, "基准": 50.0, "乐观": 20.0})

    def test_text_probabilities_prefer_candidate_matching_chart(self) -> None:
        chart = {
            "悲观权益价值": 9.08,
            "基准权益价值": 36.77,
            "乐观权益价值": 321.36,
            "概率加权权益价值": 99.61,
        }
        text = (
            "概率设悲观 30%、基准 45%、乐观 25%。"
            "±10 个百分点情景概率的敏感性为：悲观 20%/基准 50%/乐观 30%，对应概率加权权益价值 116.6 亿元。"
        )
        probs = site_audit.extract_text_probabilities(text, chart)
        self.assertEqual(probs, {"悲观": 30.0, "基准": 45.0, "乐观": 25.0})

    def test_sensitivity_only_text_still_reports_mismatch(self) -> None:
        chart = dict(DEFAULT_CHART, 概率加权权益价值=99.61)
        html = build_report(
            chart,
            conclusion="基准情景权益价值 100 亿元；概率加权权益价值 99.61 亿元；最高观察市值 80 亿元。",
            probability_table="",
            extra_body="<p>情景概率的敏感性为：悲观 20%/基准 50%/乐观 30%。</p>",
        )
        self.assertIn("VAL_WEIGHTED_MISMATCH", self._audit(html))

    def test_cli_exit_codes(self) -> None:
        good = build_report()
        bad = build_report(conclusion="基准情景权益价值 999 亿元；概率加权权益价值 95 亿元；最高观察市值 80 亿元。")
        report_path = self.site / "reports" / "sample.html"
        report_path.write_text(good, encoding="utf-8")
        code, output = self._main(str(self.site))
        self.assertEqual(code, 0, output)
        self.assertIn("发布门禁通过", output)

        report_path.write_text(bad, encoding="utf-8")
        code, output = self._main(str(self.site))
        self.assertEqual(code, 1, output)
        self.assertIn("TEXT_CHART_MISMATCH", output)

        warning_only = build_report(probability_table="")
        report_path.write_text(warning_only, encoding="utf-8")
        code, _ = self._main(str(self.site))
        self.assertEqual(code, 0)
        code, _ = self._main("--strict", str(self.site))
        self.assertEqual(code, 1)

    def test_real_site_has_no_blocking_errors(self) -> None:
        if not (ROOT / "site" / "reports").is_dir():
            self.skipTest("站点报告目录不存在")
        summary = site_audit.audit_site(ROOT / "site")
        self.assertGreater(summary["checked"], 100)
        self.assertFalse(summary["failed"], summary["errors"])
        self.assertEqual(summary["errors"], [])


    # ---- 档案卡片量级门禁（中国移动 2,294 亿 vs 22,940 亿）----
    def _write_card_site(self, card_amount: str, chart: dict[str, float] | None = None) -> None:
        report = self.site / "reports" / "china-mobile-600941-20261223.html"
        report.write_text(build_report(chart), encoding="utf-8")
        card = f"""<article class="report-row" data-verdict="worth">
  <div class="row-main"><h3>中国移动（600941.SH）深度研究</h3>
  <p class="basis-price">A 股 {card_amount} 亿元折价 21.5%。</p>
  <a class="row-link" href="reports/china-mobile-600941-20261223.html">报告全文</a></div>
</article>"""
        (self.site / "index.html").write_text(f"<html><body>{card}</body></html>", encoding="utf-8")

    def test_card_unit_scale_mismatch_is_blocked(self) -> None:
        self._write_card_site("12.0")  # 图表当前总市值 120 亿，卡片少一档
        codes = [i.code for i in site_audit.audit_archive_cards(self.site)]
        self.assertEqual(codes, ["CARD_UNIT_SCALE_MISMATCH"])

    def test_card_matching_report_passes(self) -> None:
        self._write_card_site("120.0")
        self.assertEqual(site_audit.audit_archive_cards(self.site), [])

    def test_card_ah_premium_is_not_flagged(self) -> None:
        # H 股口径与 A 股总市值差 40%，属正常 A/H 溢价，不算量级错误
        self._write_card_site("72.0")
        self.assertEqual(site_audit.audit_archive_cards(self.site), [])


    # ---- 报告↔底稿成对门禁 ----
    def _pairing(self, name: str, *, pack: bool | None = None, limited: bool = False) -> list[str]:
        report = self.site / "reports" / name
        report.write_text(build_report(), encoding="utf-8")
        if limited:
            report.write_text(
                build_report(extra_body='<aside class="limitations"><p>受限交付：无底稿。</p></aside>'),
                encoding="utf-8",
            )
        if pack is not None:
            code = name.split("-")[-2].upper()
            pack_dir = self.site.parent / "research" / code / "2026-01-01"
            pack_dir.mkdir(parents=True, exist_ok=True)
            (pack_dir / "card.json").write_text(
                json.dumps({"href": f"reports/{name}"}), encoding="utf-8"
            )
            if pack:
                (pack_dir / "facts.json").write_text("{}", encoding="utf-8")
        return [issue.code for _, issue in site_audit.audit_research_pairing(self.site)]

    def test_report_past_deadline_without_pack_is_blocked(self) -> None:
        codes = self._pairing("demo-000000-20270201.html")
        self.assertEqual(codes, ["REPORT_WITHOUT_FACT_PACK"])

    def test_report_with_pack_passes(self) -> None:
        self.assertEqual(self._pairing("demo-000000-20270201.html", pack=True), [])

    def test_card_without_facts_pack_counts_as_page_only(self) -> None:
        codes = self._pairing("demo-000000-20270201.html", pack=False)
        self.assertEqual(codes, ["REPORT_WITHOUT_FACT_PACK"])

    def test_limited_delivery_declaration_is_exempt(self) -> None:
        self.assertEqual(self._pairing("demo-000000-20270201.html", limited=True), [])

    def test_old_report_without_pack_is_aggregate_warning(self) -> None:
        codes = self._pairing("demo-000000-20260101.html")
        self.assertEqual(codes, ["PAGE_ONLY_REPORT_COVERAGE"])

class InsiderClaimGateTests(unittest.TestCase):
    """增减持绝对否定结论门禁：窗口、多源、台账三要素与免责句排除。"""

    def _audit_named(self, html: str, name: str = "sample-300726-20261228.html"):
        _, issues = site_audit.audit_html(name, html)
        return issues

    def test_window_regex_accepts_chinese_year_month(self) -> None:
        self.assertTrue(
            site_audit._insider_window_ok("2022 年 1 月至 2026 年 12 月窗口内无记录")
        )
        self.assertTrue(
            site_audit._insider_window_ok("2021-12-27 至 2026-12-27 期间无减持")
        )
        self.assertTrue(site_audit._insider_window_ok("2026 年全年零减持"))
        self.assertTrue(site_audit._insider_window_ok("近五年没有增持"))
        # 无截止日的「以来」不构成有界窗口。
        self.assertFalse(site_audit._insider_window_ok("2021 年以来控股股东未减持"))

    def test_exhaustive_claim_without_evidence_is_error_for_new_report(self) -> None:
        html = build_report(
            extra_body="<p>公告全量双向核对显示实际控制人零减持、零增持。</p>"
        )
        issues = self._audit_named(html)
        insider = [i for i in issues if i.code == "INSIDER_ABSOLUTE_CLAIM"]
        self.assertEqual(len(insider), 1)
        self.assertEqual(insider[0].severity, "error")
        self.assertIn("起止窗口", insider[0].message)
        self.assertIn("巨潮", insider[0].message)
        self.assertIn("台账", insider[0].message)

    def test_same_gap_is_warning_for_historical_report(self) -> None:
        html = build_report(
            extra_body="<p>公告全量双向核对显示实际控制人零减持。</p>"
        )
        issues = self._audit_named(html, name="old-300726-20261210.html")
        insider = [i for i in issues if i.code == "INSIDER_ABSOLUTE_CLAIM"]
        self.assertEqual(len(insider), 1)
        self.assertEqual(insider[0].severity, "warning")

    def test_compliant_claim_with_window_sources_and_ledger_passes(self) -> None:
        ledger_table = """
        <table>
        <thead><tr><th>日期</th><th>主体</th><th>方向</th><th>股数(万股)</th><th>均价(元)</th></tr></thead>
        <tbody><tr><td>2021-07-09</td><td>曾继疆</td><td>减持</td><td>200</td><td>71.10</td></tr></tbody>
        </table>
        """
        html = build_report(
            extra_body=(
                "<p>2021-12-27 至 2026-12-27 期间，经全量逐笔核对，"
                "实际控制人没有减持、没有增持。</p>"
                "<p>来源：巨潮资讯公告双向检索；东方财富重要股东与董监高持股变动接口。</p>"
                + ledger_table
            )
        )
        codes = [i.code for i in self._audit_named(html)]
        self.assertNotIn("INSIDER_ABSOLUTE_CLAIM", codes)
        self.assertNotIn("INSIDER_CLAIM_UNSOURCED", codes)

    def test_disclaimer_sentence_is_excluded(self) -> None:
        html = build_report(
            extra_body=(
                "<p>仅查高管持股接口不能据此断言实控人零减持，"
                "需另行核对重要股东大宗交易与巨潮公告。</p>"
            )
        )
        self.assertEqual(
            [i.code for i in self._audit_named(html) if i.code.startswith("INSIDER")],
            [],
        )

    def test_bare_unsourced_claim_is_warning(self) -> None:
        html = build_report(extra_body="<p>实际控制人没有减持。</p>")
        issues = [
            i for i in self._audit_named(html, name="x-300726-20261228.html")
            if i.code == "INSIDER_CLAIM_UNSOURCED"
        ]
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].severity, "warning")

    def test_hongda_report_has_no_blocking_insider_issue(self) -> None:
        report = ROOT / "site" / "reports" / "hongdadianzi-300726-20261227.html"
        if not report.is_file():
            self.skipTest("宏达报告不存在")
        _, issues = site_audit.audit_report(report)
        errors = [
            i for i in issues
            if i.severity == "error" and i.code.startswith("INSIDER")
        ]
        self.assertEqual(errors, [])



if __name__ == "__main__":
    unittest.main()