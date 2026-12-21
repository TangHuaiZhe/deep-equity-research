from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import archive_card  # noqa: E402
import company_index  # noqa: E402

INDEX = ROOT / "site" / "index.html"


def card_article(href: str, title: str, verdict: str = "watch", industry: str = "manufacturing", moat: str = "narrow") -> str:
    return (
        f'      <article class="report-row" data-verdict="{verdict}" data-rule="price-gap" '
        f'data-industry="{industry}" data-moat="{moat}">\n'
        "        <header class=\"row-head\">\n"
        "          <div>\n"
        '            <p class="row-tags">A 股 · 示例 <span class="verdict verdict--watch">观察中</span></p>\n'
        f'            <h3><a href="{href}">{title}</a></h3>\n'
        "          </div>\n"
        '          <p class="row-date">研究日 2026-01-01 · 财报截至 2025-09-30 · 币种人民币</p>\n'
        "        </header>\n"
        "      </article>\n"
    )


def fixture(*articles: str) -> str:
    body = "".join(articles)
    return (
        "<html><body>\n"
        '  <main class="home-shell">\n'
        '      <div class="filter-bar" id="report-filter" hidden>\n'
        "      </div>\n"
        '    <section aria-labelledby="reports-title">\n'
        '      <h2 id="reports-title" class="visually-hidden">研究报告清单</h2>\n'
        f"{body}"
        "    </section>\n"
        "  </main>\n"
        "</body></html>\n"
    )


class RenderTests(unittest.TestCase):
    def test_index_lists_every_card_once(self) -> None:
        text = INDEX.read_text(encoding="utf-8")
        cards = re.findall(r'<article class="report-row".*?</article>', text, re.S)
        links = re.findall(r'<a class="company-link"[^>]*href="([^"]+)"', text)
        self.assertGreater(len(cards), 40)
        self.assertEqual(len(links), len(cards))
        self.assertEqual(len(set(links)), len(links))
        for href in links:
            self.assertIn(f'href="{href}"', text)
            if href.startswith("reports/"):
                self.assertTrue((ROOT / "site" / href).exists(), href)

    def test_total_and_groups_agree_with_entries(self) -> None:
        text = INDEX.read_text(encoding="utf-8")
        total = int(re.search(r'id="company-index-total">(\d+)<', text).group(1))
        entries = len(re.findall(r'<a class="company-link"', text))
        counts = [int(value) for value in re.findall(r'class="company-group__count">(\d+)<', text)]
        self.assertEqual(total, entries)
        self.assertEqual(sum(counts), entries)

    def test_groups_follow_industry_order(self) -> None:
        text = INDEX.read_text(encoding="utf-8")
        labels = [archive_card.INDUSTRIES[key] for key in archive_card.INDUSTRIES]
        found = re.findall(r'class="company-group__title">([^<]+)<', text)
        self.assertEqual(found, [label for label in labels if label in found])
        self.assertEqual(len(found), len(set(found)))

    def test_entries_carry_filter_attributes(self) -> None:
        text = INDEX.read_text(encoding="utf-8")
        for entry in re.findall(r"<a class=\"company-link\"[^>]*>", text):
            verdict = re.search(r'data-verdict="(\w+)"', entry).group(1)
            industry = re.search(r'data-industry="([\w-]+)"', entry).group(1)
            moat = re.search(r'data-moat="([\w-]+)"', entry).group(1)
            self.assertIn(verdict, archive_card.VERDICTS, entry)
            self.assertIn(industry, archive_card.INDUSTRIES, entry)
            self.assertIn(moat, list(archive_card.MOATS) + ["unknown"], entry)

    def test_rerender_is_idempotent(self) -> None:
        text = INDEX.read_text(encoding="utf-8")
        once, count = company_index.render(text)
        twice, _ = company_index.render(once)
        self.assertEqual(once, twice)
        self.assertEqual(once, text)
        self.assertEqual(count, len(re.findall(r'<a class="company-link"', text)))


class CollectTests(unittest.TestCase):
    def test_same_code_keeps_newest_and_counts_versions(self) -> None:
        text = fixture(
            card_article("reports/demo-000000-20260102.html", "示例公司（000000.SZ）深度研究"),
            card_article("reports/demo-000000-20260101.html", "示例公司（000000.SZ）研究报告"),
        )
        companies = company_index.collect(text)
        self.assertEqual(len(companies), 1)
        self.assertEqual(companies[0]["href"], "reports/demo-000000-20260102.html")
        self.assertEqual(companies[0]["versions"], 2)

    def test_name_and_code_split_from_title(self) -> None:
        text = fixture(card_article("reports/a-600519-20260101.html", "贵州茅台（600519.SH）：把需求压进一年报表"))
        item = company_index.collect(text)[0]
        self.assertEqual(item["name"], "贵州茅台")
        self.assertEqual(item["code"], "600519.SH")

    def test_group_sorted_by_code(self) -> None:
        text = fixture(
            card_article("reports/b-688981-20260101.html", "乙公司（688981.SH）深度研究", industry="semiconductor"),
            card_article("reports/a-000001-20260101.html", "甲公司（000001.SZ）深度研究", industry="semiconductor"),
            card_article("reports/c-MRNA-20260101.html", "丙公司（MRNA.O）深度研究", industry="semiconductor"),
        )
        updated, _ = company_index.render(text)
        codes = re.findall(r'company-link__code">([^<]+)<', updated)
        self.assertEqual(codes, ["000001.SZ", "688981.SH", "MRNA.O"])


class RefreshTests(unittest.TestCase):
    def test_insert_card_then_render_lists_new_company(self) -> None:
        text = fixture(card_article("reports/old-600519-20260101.html", "贵州茅台（600519.SH）深度研究", industry="consumer"))
        text, _ = company_index.render(text)
        new_card = archive_card.build_card(
            {
                "href": "reports/new-300750-20260102.html",
                "title": "宁德时代（300750.SZ）深度研究",
                "tags": "A 股 · 动力电池 · 新能源",
                "verdict": "watch",
                "industry": "newenergy",
                "date_line": "研究日 2026-01-02 · 财报截至 2025-09-30 · 币种人民币",
                "facts": "收盘价 10.00 元 · 总市值 100.0 亿元 · 护城河：中等（2026-01-02 查询，非实时）",
                "judgment": "示例判断。",
                "valuation": "FCFF 折现，要求 25% 安全边际；基准 120.0 亿元",
                "verdict_rule": "price-gap",
                "basis": {
                    "price": "基准权益价值 120.0 亿元，比总市值 100.0 亿元高 20.0%；要求 25% 安全边际，最高观察市值 90.0 亿元。",
                    "quality": "五年平均 ROIC 10.0%，高于 8.0% 的资本成本。",
                    "governance": "观察期无已执行的主动减持，未触发。",
                    "conclusion": "→ 观察中：折价 20.0%，未达 25% 门槛。",
                },
            }
        )
        text = archive_card.insert_card(text, new_card, "reports/new-300750-20260102.html")
        updated, count = company_index.render(text)
        self.assertEqual(count, 2)
        self.assertIn("宁德时代", updated)
        self.assertLess(updated.index("消费"), updated.index("新能源与电池"))

    def test_render_requires_filter_anchor(self) -> None:
        with self.assertRaises(SystemExit):
            company_index.render("<html><body></body></html>")

    def test_pipeline_keeps_index_in_sync(self) -> None:
        """插卡后跑一次 refresh，索引条目与卡片一一对应。"""
        text = fixture(card_article("reports/old-600519-20260101.html", "贵州茅台（600519.SH）深度研究", industry="consumer"))
        path = ROOT / "site" / "_tmp_company_index_test.html"
        try:
            path.write_text(text, encoding="utf-8")
            updated, count = company_index.refresh(path)
            self.assertEqual(count, 1)
            self.assertEqual(updated, path.read_text(encoding="utf-8"))
            self.assertTrue(company_index.refresh(path)[1] == 1)
        finally:
            if path.exists():
                path.unlink()


class PageHookTests(unittest.TestCase):
    def test_page_filters_index_with_same_state(self) -> None:
        text = INDEX.read_text(encoding="utf-8")
        self.assertIn('id="company-index-total"', text)
        self.assertIn("document.querySelectorAll('.company-link')", text)
        self.assertIn("applyIndex();", text)


if __name__ == "__main__":
    unittest.main()
