from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import archive_card  # noqa: E402

BASE_CARD = {
    "href": "reports/demo-000000-20260101.html",
    "title": "示例公司（000000.SZ）深度研究",
    "tags": "A 股 · 示例 · 制造",
    "verdict": "watch",
    "industry": "manufacturing",
    "date_line": "研究日 2026-01-01 · 财报截至 2025-09-30 · 币种人民币",
    "facts": "收盘价 10.00 元 · 总市值 100.0 亿元 · 护城河：比较窄（2026-01-01 查询，非实时）",
    "judgment": "示例判断。价格判断：折价不足。",
    "valuation": "FCFF 折现，要求 25% 安全边际；基准 120.0 亿元",
    "verdict_rule": "price-gap",
    "basis": {
        "price": "基准权益价值 120.0 亿元，比总市值 100.0 亿元高 20.0%；要求 25% 安全边际，最高观察市值 90.0 亿元，现价仍比上限高 11.1%。",
        "quality": "五年平均 ROIC 10.0%，高于 8.0% 的资本成本。",
        "governance": "观察期无已执行的主动减持，未触发。",
        "conclusion": "→ 观察中：折价 20.0%，未达 25% 门槛。",
    },
}


def card(**overrides) -> dict:
    merged = json.loads(json.dumps(BASE_CARD))
    for key, value in overrides.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict) and key != "basis":
            merged[key].update(value)
        else:
            merged[key] = value
    return merged


class CheckCardTests(unittest.TestCase):
    def test_accepts_card_with_basis(self) -> None:
        archive_card.check_card(card())

    def test_rejects_missing_basis(self) -> None:
        broken = card()
        del broken["basis"]
        with self.assertRaises(SystemExit):
            archive_card.check_card(broken)

    def test_rejects_incomplete_basis(self) -> None:
        with self.assertRaises(SystemExit):
            archive_card.check_card(card(basis={"price": "基准 120.0 亿元，要求 25% 安全边际，最高观察市值 90.0 亿元"}))

    def test_rejects_rule_contradicting_verdict(self) -> None:
        with self.assertRaises(SystemExit):
            archive_card.check_card(card(verdict="worth", verdict_rule="price-gap"))

    def test_rejects_conclusion_without_label(self) -> None:
        with self.assertRaises(SystemExit):
            archive_card.check_card(card(basis={"conclusion": "→ 等待更好价格"}))

    def test_governance_requires_price_tag(self) -> None:
        gov = card(verdict="avoid", verdict_rule="governance")
        gov["basis"]["conclusion"] = "→ 不考虑：治理否决。"
        with self.assertRaises(SystemExit):
            archive_card.check_card(gov)
        gov["basis"]["price_tag"] = "价格通过"
        archive_card.check_card(gov)

    def test_price_tag_rejected_outside_governance(self) -> None:
        with self.assertRaises(SystemExit):
            archive_card.check_card(card(basis={"price_tag": "价格通过"}))

    def test_rejects_missing_industry(self) -> None:
        broken = card()
        del broken["industry"]
        with self.assertRaises(SystemExit):
            archive_card.check_card(broken)

    def test_rejects_unknown_industry(self) -> None:
        with self.assertRaises(SystemExit):
            archive_card.check_card(card(industry="白酒"))

    def test_requires_moat_in_facts(self) -> None:
        with self.assertRaises(SystemExit):
            archive_card.check_card(card(facts="收盘价 10.00 元 · 总市值 100.0 亿元（2026-01-01 查询，非实时）"))


class BuildCardTests(unittest.TestCase):
    def test_renders_basis_block_and_rule(self) -> None:
        html = archive_card.build_card(card())
        self.assertIn('data-rule="price-gap"', html)
        self.assertIn('<div class="row-basis" data-rule="price-gap">', html)
        self.assertIn('<span class="basis-tag">折价不足</span>', html)
        self.assertIn('<span class="basis-tag">生意质量</span>', html)
        self.assertIn('<span class="basis-tag">治理筛选</span>', html)
        self.assertIn('class="row-summary basis-result"><span class="basis-tag">折价不足</span>→ 观察中', html)

    def test_renders_compact_row_with_details(self) -> None:
        """整卡改成一屏能扫完的一行：标题、元信息、一行结论，完整依据折进 <details>。"""
        html = archive_card.build_card(card())
        self.assertIn('<details class="row-detail">', html)
        self.assertIn("<summary>结论依据与关键数据</summary>", html)
        self.assertIn('<div class="row-main">', html)
        self.assertIn('<span class="verdict verdict--watch">观察中</span>', html)
        self.assertNotIn('class="row-head"', html)
        # 依据里的长段落在折叠区，不在第一屏
        head, detail = html.split("<details", 1)
        self.assertNotIn('class="row-facts"', head)
        self.assertIn('class="row-facts"', detail)

    def test_renders_data_industry(self) -> None:
        html = archive_card.build_card(card(industry="consumer"))
        self.assertIn('data-industry="consumer"', html.splitlines()[0])

    def test_renders_data_moat(self) -> None:
        html = archive_card.build_card(card())
        self.assertIn('data-moat="narrow"', html.splitlines()[0])
        wide = archive_card.build_card(card(facts="总市值 100.0 亿元 · 护城河：宽阔（2026-01-01 查询，非实时）"))
        self.assertIn('data-moat="wide"', wide.splitlines()[0])

    def test_renders_data_markets_with_dual_listing(self) -> None:
        html = archive_card.build_card(
            card(
                title="比亚迪（002594.SZ / 01211.HK）深度研究",
                tags="A+H · 汽车与零部件",
            )
        )
        self.assertIn('data-markets="a,hk"', html.splitlines()[0])

    def test_governance_tag_follows_price_tag(self) -> None:
        gov = card(verdict="avoid", verdict_rule="governance")
        gov["basis"].update({"price_tag": "价格溢价", "conclusion": "→ 不考虑：治理否决。"})
        html = archive_card.build_card(gov)
        self.assertIn('<span class="basis-tag">价格溢价</span>', html)

    def test_rejects_duplicate_href(self) -> None:
        index = (
            '<h2 id="reports-title"></h2>\n'
            '<article class="report-row" data-verdict="watch">\n'
            '<a href="reports/demo-000000-20260101.html">x</a>\n'
            "</article>\n"
        )
        with self.assertRaises(SystemExit):
            archive_card.insert_card(index, "", "reports/demo-000000-20260101.html")


class ArchiveIndexTests(unittest.TestCase):
    """已发布档案的每张卡片都要有依据段，标签与规则自洽。"""

    def test_every_published_card_has_basis(self) -> None:
        import re

        text = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        cards = re.findall(r'<article class="report-row".*?</article>', text, re.S)
        self.assertGreater(len(cards), 40)
        for entry in cards:
            href = re.search(r'href="(reports/[^"]+)"', entry).group(1)
            verdict = re.search(r'data-verdict="(\w+)"', entry).group(1)
            rule = re.search(r'data-rule="([\w-]+)"', entry).group(1)
            self.assertIn(rule, archive_card.ALLOWED_RULES[verdict], href)
            # 档案里可能给 row-basis 追加 data-moat-review 等复核标记，只校验结构存在
            self.assertRegex(entry, r'<div[^>]*\bclass="row-basis"', href)
            result = re.search(r'basis-result">(.*?)</p>', entry, re.S).group(1)
            label = archive_card.VERDICTS[verdict]
            self.assertIn(label, result, href)
            self.assertIn(f'class="verdict verdict--{verdict}">{label}<', entry, href)

    def test_every_published_card_is_compact_row(self) -> None:
        """档案里不再有整卡：每张卡片都是一行摘要加折叠依据。"""
        import re

        text = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        cards = re.findall(r'<article class="report-row".*?</article>', text, re.S)
        self.assertGreater(len(cards), 40)
        for entry in cards:
            href = re.search(r'href="(reports/[^"]+)"', entry).group(1)
            self.assertIn('class="row-main"', entry, href)
            self.assertIn('<details class="row-detail">', entry, href)
            self.assertIn("<summary>结论依据与关键数据</summary>", entry, href)
            self.assertNotIn('class="row-head"', entry, href)
            head, detail = entry.split("<details", 1)
            self.assertIn('class="row-summary', head, href)
            self.assertIn("</details>", detail, href)

    def test_index_has_no_company_index_block(self) -> None:
        text = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("company-index", text)
        self.assertNotIn("company-link", text)

    def test_every_published_card_has_known_industry(self) -> None:
        import re

        text = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        cards = re.findall(r'<article class="report-row".*?</article>', text, re.S)
        counted: dict[str, int] = {}
        for entry in cards:
            href = re.search(r'href="(reports/[^"]+)"', entry).group(1)
            match = re.search(r'data-industry="([a-z]+)"', entry)
            self.assertTrue(match, f"{href} 缺 data-industry")
            key = match.group(1)
            self.assertIn(key, archive_card.INDUSTRIES, href)
            counted[key] = counted.get(key, 0) + 1

        chips = set(re.findall(r'data-industry-filter="([a-z]+)"', text))
        self.assertIn("all", chips)
        for key in counted:
            self.assertIn(key, chips, f"筛选条缺行业 {key}（{archive_card.INDUSTRIES[key]}）")
        for key in chips - {"all"}:
            self.assertIn(key, archive_card.INDUSTRIES, f"筛选条出现未登记行业 {key}")
        self.assertEqual(sum(counted.values()), len(cards))

    def test_every_published_card_has_known_market(self) -> None:
        import re

        text = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        cards = re.findall(r'<article class="report-row".*?</article>', text, re.S)
        self.assertGreater(len(cards), 40)
        for entry in cards:
            href = re.search(r'href="(reports/[^"]+)"', entry).group(1)
            match = re.search(r'data-markets="([^"]+)"', entry)
            self.assertTrue(match, f"{href} 缺 data-markets")
            markets = match.group(1).split(",")
            self.assertTrue(markets, href)
            for market in markets:
                self.assertIn(market, {"a", "hk", "us", "other"}, href)

        for key in ("all", "a", "hk", "us"):
            self.assertIn(f'data-market-filter="{key}"', text)
        self.assertIn("hashKey: 'mk'", text)
        self.assertIn("group.multi ? rawValue.split(',')", text)

    def test_every_published_card_has_known_moat(self) -> None:
        import re

        text = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        cards = re.findall(r'<article class="report-row".*?</article>', text, re.S)
        counted: dict[str, int] = {}
        for entry in cards:
            href = re.search(r'href="(reports/[^"]+)"', entry).group(1)
            match = re.search(r'data-moat="([a-z]+)"', entry)
            self.assertTrue(match, f"{href} 缺 data-moat")
            key = match.group(1)
            self.assertIn(key, archive_card.MOATS, href)
            self.assertEqual(key, archive_card.parse_moat(entry), f"{href} 的 data-moat 与卡片文字不一致")
            counted[key] = counted.get(key, 0) + 1

        chips = set(re.findall(r'data-moat-filter="([a-z]+)"', text))
        self.assertIn("all", chips)
        for key in counted:
            self.assertIn(key, chips, f"筛选条缺护城河档位 {key}（{archive_card.MOATS[key]}）")
        for key in chips - {"all", "unknown"}:
            self.assertIn(key, archive_card.MOATS, f"筛选条出现未登记档位 {key}")

    def test_every_published_card_has_buffett_bucket(self) -> None:
        import re

        import company_list

        text = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        cards = re.findall(r'<article class="report-row".*?</article>', text, re.S)
        buckets = {"top", "good", "fair", "low", "none"}
        counted: set[str] = set()
        for entry in cards:
            href = re.search(r'href="(reports/[^"]+)"', entry).group(1)
            match = re.search(r'data-buffett="([a-z]+)"', entry)
            self.assertTrue(
                match, f"{href} 缺 data-buffett，跑 python3 scripts/company_list.py --sync-index"
            )
            bucket = match.group(1)
            self.assertIn(bucket, buckets, href)
            score = company_list.read_score(ROOT / "site" / href)
            self.assertEqual(bucket, company_list.bucket_of(score), href)
            score_attr = re.search(r'data-buffett-score="(\d+)"', entry)
            if score is None:
                self.assertIsNone(score_attr, f"{href} 无总分时不该写 data-buffett-score")
            else:
                self.assertIsNotNone(score_attr, href)
                self.assertEqual(int(score_attr.group(1)), score, href)
            counted.add(bucket)

        chips = set(re.findall(r'data-buffett-filter="([a-z]+)"', text))
        self.assertIn("all", chips)
        for key in counted:
            self.assertIn(key, chips, f"巴菲特筛选条缺档位 {key}")

    def test_buffett_filter_wired_into_shared_state_machine(self) -> None:
        text = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        # 巴菲特和行业／护城河／结论共用 groups 状态机，深链键为 b
        self.assertIn("chipAttr: 'data-buffett-filter'", text)
        self.assertIn("rowAttr: 'data-buffett'", text)
        self.assertIn("hashKey: 'b'", text)
        self.assertIn("buffett: 'all'", text)
        # 卡片上的具体分数由 JS 读 data-buffett-score 展示
        self.assertIn("data-buffett-score", text)


class ReplaceCompanyTests(unittest.TestCase):
    """--replace：同一证券代码只留一张卡片。"""

    def test_company_code_from_href(self) -> None:
        self.assertEqual(archive_card.company_code("reports/yili-600887-20261216.html"), "600887")
        self.assertEqual(archive_card.company_code("reports/tencent-00700-20261210.html"), "00700")

    def test_replace_drops_old_card_and_keeps_others(self) -> None:
        index = (
            '<h2 id="reports-title"></h2>\n\n'
            '<article class="report-row" data-verdict="avoid">'
            '<a href="reports/yili-600887-20261216.html">old</a></article>\n\n'
            '<article class="report-row" data-verdict="watch">'
            '<a href="reports/other-600519-20261216.html">keep</a></article>\n'
        )
        text, removed = archive_card.replace_company(index, "600887")
        self.assertEqual(removed, 1)
        self.assertEqual(text.count('<article class="report-row"'), 1)
        self.assertIn("other-600519-20261216.html", text)


class ArchiveSearchTests(unittest.TestCase):
    """档案页的搜索与首字母筛选：结构在、标题可解析、拼音表与生成脚本同步。"""

    def test_index_has_search_and_letter_bar(self) -> None:
        text = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="report-search"', text)
        self.assertIn('id="letter-filter"', text)
        self.assertIn('id="letter-filter-row"', text)
        self.assertIn('<script src="pinyin.js"></script>', text)
        # 搜索与三条筛选条共用一个状态机，深链键要一起写进地址栏
        for key in ("'q='", "'l='"):
            self.assertIn(key, text)

    def test_hash_change_refilters(self) -> None:
        """已经打开的页面改 hash（手输、前进后退）也要重新筛，不能只在首次加载时读一次。"""
        text = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        self.assertIn("function applyHash(", text)
        self.assertIn("addEventListener('hashchange'", text)
        # 样式带版本号，避免浏览器拿旧 CSS（[hidden] 修复曾因此看起来没生效）
        self.assertIn('href="styles.css?v=', text)

    def test_hidden_rows_actually_hide(self) -> None:
        """筛选靠行上的 hidden 属性；行是 display:grid，缺少 [hidden] 规则就会筛不动。"""
        css = (ROOT / "site" / "styles.css").read_text(encoding="utf-8")
        self.assertIn(".report-row[hidden] { display: none; }", css)
        self.assertIn(".filter-bar__row[hidden] { display: none; }", css)

    def test_every_card_title_carries_name_and_code(self) -> None:
        import re

        text = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        titles = re.findall(r"<h3><a [^>]*>(.*?)</a>", text, re.S)
        self.assertGreater(len(titles), 40)
        for title in titles:
            self.assertRegex(title.strip(), r"^[^（(]+[（(][^）)]+[）)]", title[:40])

    def test_pinyin_table_matches_generator(self) -> None:
        import gen_pinyin_table

        try:
            expected = gen_pinyin_table.build()
        except ImportError:  # 生成脚本依赖 pypinyin，只在重新生成或改表时才需要
            self.skipTest("未安装 pypinyin，跳过拼音表比对")

        table = (ROOT / "site" / "pinyin.js").read_text(encoding="utf-8")
        self.assertEqual(table, expected)
        self.assertIn("window.DER_PINYIN", table)
        # 多音字要留候选读音，否则「厦门钨业」只能按 sha 搜到
        self.assertIn('"厦":"xia"', table)


REPORT_WITH_CHART = """<!doctype html><html><body>
<figure class="data-chart"><figcaption><strong>公司市值与内在价值</strong></figcaption><ul>
<li><span>当前总市值</span><span class="chart-value">22,939.86</span></li>
<li><span>悲观权益价值</span><span class="chart-value">20,614.25</span></li>
<li><span>基准权益价值</span><span class="chart-value">29,235.36</span></li>
<li><span>乐观权益价值</span><span class="chart-value">36,656.85</span></li>
<li><span>概率加权权益价值</span><span class="chart-value">28,133.32</span></li>
<li><span>最高观察市值</span><span class="chart-value">20,464.75</span></li>
</ul></figure>
</body></html>"""


class CardAmountTests(unittest.TestCase):
    """卡片金额只从报告图表注入；手写金额按标签与图表对齐。"""

    CONSISTENT_PRICE = "基准权益价值 29,235 亿元，比总市值 22,940 亿元低 27.4%；要求 30% 安全边际，最高观察市值 20,465 亿元。"

    def test_tokens_fill_from_report_chart(self) -> None:
        amounts = archive_card.load_amounts_text(REPORT_WITH_CHART)
        self.assertEqual(amounts["mcap"], "22,940")
        self.assertEqual(amounts["base"], "29,235")
        self.assertEqual(amounts["ceiling"], "20,465")
        filled = archive_card.fill_amounts("A 股 {{mcap}} 亿元、基准 {{base}} 亿元", amounts)
        self.assertEqual(filled, "A 股 22,940 亿元、基准 29,235 亿元")

    def test_used_tokens_walks_nested_fields(self) -> None:
        card = self._card(price="基准权益价值 {{base}} 亿元，最高观察市值 {{ceiling}} 亿元。")
        card["scenarios"] = ["悲观：权益价值 {{bear}} 亿元"]
        self.assertEqual(archive_card.used_tokens(card), {"base", "ceiling", "bear"})

    def test_handwritten_card_with_one_tenth_is_blocked(self) -> None:
        card = self._card(price="基准权益价值 2,923.5 亿元，要求 30% 安全边际，最高观察市值 2,046.5 亿元。")
        problems = archive_card.check_card_amounts(card, REPORT_WITH_CHART)
        self.assertTrue(any(item.startswith("[量级]") for item in problems))

    def test_handwritten_card_matching_chart_passes(self) -> None:
        self.assertEqual(archive_card.check_card_amounts(self._card(), REPORT_WITH_CHART), [])

    def test_unrelated_amount_is_not_flagged(self) -> None:
        # 分红、净现金这类金额报告未必重复，不能当错
        card = self._card(quality="五年累计分红 3,000 亿元，净现金 7,547 亿元，ROIC 11.0%。")
        self.assertEqual(archive_card.check_card_amounts(card, REPORT_WITH_CHART), [])

    def test_celling_wording_is_ignored(self) -> None:
        card = self._card(price="总市值上限约 6.2 亿元；" + self.CONSISTENT_PRICE)
        self.assertEqual(archive_card.check_card_amounts(card, REPORT_WITH_CHART), [])

    def _card(self, price: str | None = None, quality: str | None = None) -> dict:
        base = json.loads(json.dumps(BASE_CARD))
        base["facts"] = "收盘价 105.63 元 · 总市值 22,940 亿元 · 护城河：比较窄（2026-12-23 查询，非实时）"
        base["basis"]["price"] = price or self.CONSISTENT_PRICE
        if quality:
            base["basis"]["quality"] = quality
        return base

if __name__ == "__main__":
    unittest.main()
