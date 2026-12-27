from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import company_list  # noqa: E402

INDEX = ROOT / "site" / "index.html"
PAGE = ROOT / "site" / "companies.html"
REPORTS = ROOT / "site" / "reports"


class RenderTests(unittest.TestCase):
    def setUp(self) -> None:
        self.index_text = INDEX.read_text(encoding="utf-8")
        self.page = company_list.render(self.index_text, REPORTS)

    def test_one_entry_per_card(self) -> None:
        cards = re.findall(r'<article class="report-row"', self.index_text)
        self.assertEqual(self.page.count('<li data-verdict="'), len(cards))
        self.assertIn(f"共 {len(cards)} 家公司", self.page)

    def test_every_link_points_to_a_report(self) -> None:
        hrefs = re.findall(
            r'<li data-verdict="[^"]+" data-industry="[a-z]+" data-markets="[^"]+"><a href="(reports/[^"]+)"',
            self.page,
        )
        self.assertEqual(len(hrefs), len(set(hrefs)), "同一份报告只该出现一次")
        for href in hrefs:
            self.assertTrue((ROOT / "site" / href).is_file(), href)

    def test_names_codes_and_verdict_dots_follow_cards(self) -> None:
        cards = re.findall(r'<article class="report-row".*?</article>', self.index_text, re.S)
        self.assertTrue(cards)
        for block in cards:
            link = re.search(r'<h3><a href="([^"]+)"[^>]*>([^<]+)</a></h3>', block)
            href, raw = link.group(1), link.group(2)
            verdict = re.search(r'data-verdict="(\w+)"', block).group(1)
            industry = re.search(r'data-industry="([a-z]+)"', block).group(1)
            market = re.search(r'data-markets="([^"]+)"', block).group(1)
            match = company_list.NAME.match(raw)
            name = match.group(1).strip()
            code = match.group(2).split("/")[0].strip()
            score = company_list.read_score(ROOT / "site" / href)
            score_html = (
                f'<span class="company-score" title="巴菲特标准体检 五维 {score}/100">{score}</span>'
                if score is not None
                else ""
            )
            expected = (
                f'<li data-verdict="{verdict}" data-industry="{industry}"'
                f' data-markets="{market}" data-buffett="{company_list.bucket_of(score)}"><a href="{href}">'
                f'<span class="verdict-dot verdict-dot--{verdict}"'
                f' role="img" aria-label="{company_list.VERDICT_LABELS[verdict]}"'
                f' title="{company_list.VERDICT_LABELS[verdict]}"></span><span class="company-name">{name}</span>'
                f"{score_html}"
                f'<span class="company-code">{code}</span></a>'
            )
            self.assertIn(expected, self.page, href)

    def test_legend_covers_every_verdict(self) -> None:
        for key in ("worth", "watch", "avoid"):
            self.assertIn(f'verdict-dot verdict-dot--{key}" aria-hidden="true"', self.page)
            self.assertIn(company_list.VERDICT_LABELS[key], self.page)

    def test_groups_are_sorted_and_letters_match(self) -> None:
        sections = re.findall(
            r'<h2 class="company-letter" id="company-[a-z#]+">(.+?)</h2>\s*<ul class="company-list">(.*?)</ul>',
            self.page,
            re.S,
        )
        self.assertGreater(len(sections), 10)
        letters = [letter for letter, _ in sections]
        keyed = [(letter != "#", letter) for letter in letters]
        self.assertEqual(keyed, sorted(keyed), "字母组要按 A–Z 排，认不出的放最后")
        table = company_list.load_pinyin()
        for letter, body in sections:
            for name in re.findall(r'<span class="company-name">([^<]+)</span>', body):
                self.assertEqual(company_list.sort_letter(name, table)[0], letter, name)

    def test_filter_chips_match_cards(self) -> None:
        cards = re.findall(r'<article class="report-row".*?</article>', self.index_text, re.S)
        verdicts = [re.search(r'data-verdict="(\w+)"', block).group(1) for block in cards]
        industries = [re.search(r'data-industry="([a-z]+)"', block).group(1) for block in cards]
        self.assertIn('data-verdict-filter="all"', self.page)
        for key in ("worth", "watch", "avoid"):
            chip = f'data-verdict-filter="{key}"'
            self.assertEqual(chip in self.page, key in verdicts, key)
        for key in dict.fromkeys(industries):
            self.assertIn(f'data-industry-filter="{key}"', self.page, key)

    def test_market_chips_and_dual_listing_membership(self) -> None:
        for key in ("a", "hk", "us"):
            self.assertIn(f'data-market-filter="{key}"', self.page)
        # A+H 公司不能被归到单一市场；A 股和港股筛选都应命中。
        dual = re.search(
            r'<li[^>]*data-markets="a,hk"[^>]*>.*?<span class="company-name">比亚迪</span>',
            self.page,
            re.S,
        )
        self.assertIsNotNone(dual)
        self.assertIn("market: 'm'", self.page)
        self.assertIn("multi: true", self.page)

    def test_filter_script_handles_deep_links(self) -> None:
        self.assertIn('applyHash(location.hash)', self.page)
        self.assertIn("addEventListener('hashchange'", self.page)
        self.assertIn("'q=' + encodeURIComponent", self.page)
        self.assertIn("market: 'm'", self.page)
        self.assertIn("buffett: 'b'", self.page)
        self.assertIn('id="company-search"', self.page)
        self.assertIn('id="company-status"', self.page)
        self.assertIn('id="company-empty"', self.page)

    def test_buffett_buckets_follow_report_scores(self) -> None:
        cards = re.findall(r'<article class="report-row".*?</article>', self.index_text, re.S)
        seen = set()
        for block in cards:
            href = re.search(r'<h3><a href="(reports/[^"]+)"', block).group(1)
            seen.add(company_list.bucket_of(company_list.read_score(ROOT / "site" / href)))
        self.assertIn('data-buffett-filter="all"', self.page)
        for key, label, _, _, _ in company_list.BUCKETS:
            self.assertEqual(f'data-buffett-filter="{key}"' in self.page, key in seen, key)
        self.assertIn('data-buffett="', self.page)

    def test_scores_shown_match_reports(self) -> None:
        blocks = re.findall(
            r'<li [^>]*data-buffett="([a-z]+)"[^>]*><a href="(reports/[^"]+)">(.*?)</a></li>', self.page, re.S
        )
        self.assertGreater(len(blocks), 90)
        scored = 0
        for bucket, href, body in blocks:
            score = company_list.read_score(ROOT / "site" / href)
            shown = re.search(r'<span class="company-score"[^>]*>(\d+)</span>', body)
            self.assertEqual(
                shown.group(1) if shown else None, str(score) if score is not None else None, href
            )
            self.assertEqual(bucket, company_list.bucket_of(score), href)
            if score is not None:
                scored += 1
        self.assertGreater(scored, 30, "至少要有几十家能从报告里读出五维总分")

    def test_bucket_boundaries(self) -> None:
        cases = {None: "none", 0: "low", 54: "low", 55: "fair", 69: "fair", 70: "good", 79: "good", 80: "top", 100: "top"}
        for score, key in cases.items():
            self.assertEqual(company_list.bucket_of(score), key, score)

    def test_hidden_guard_covers_company_list(self) -> None:
        css = (ROOT / "site" / "styles.css").read_text(encoding="utf-8")
        self.assertIn(".company-list li[hidden]", css)
        self.assertIn(".company-group[hidden]", css)

    def test_page_has_navigation_back_to_archive(self) -> None:
        self.assertIn('<a class="home-link" href="./">', self.page)
        self.assertIn('href="styles.css', self.page)


class SyncTests(unittest.TestCase):
    def test_committed_page_matches_generator(self) -> None:
        index_text = INDEX.read_text(encoding="utf-8")
        self.assertEqual(
            PAGE.read_text(encoding="utf-8"),
            company_list.render(index_text, REPORTS),
            "site/companies.html 与档案不一致，跑 python3 scripts/company_list.py",
        )

    def test_archive_links_to_company_list(self) -> None:
        self.assertIn('href="companies.html"', INDEX.read_text(encoding="utf-8"))

    def test_refresh_is_idempotent(self) -> None:
        self.assertFalse(company_list.refresh(INDEX, PAGE))


class EnrichIndexTests(unittest.TestCase):
    """首页卡片 data-buffett 属性回填：读报告分数、幂等、改分后覆盖旧值。"""

    @staticmethod
    def _article(href: str) -> str:
        return (
            '<article class="report-row" data-verdict="watch" data-moat="narrow">'
            f'<div class="row-main"><h3><a href="{href}">示例公司（000001.SZ）深度研究</a></h3>'
            "</div></article>"
        )

    def test_writes_bucket_score_and_preserves_attrs(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            reports = Path(tmp)
            (reports / "demo-000001-20260101.html").write_text("巴菲特标准：符合（有瑕疵）（五维 72/100）", encoding="utf-8")
            text = self._article("reports/demo-000001-20260101.html")
            updated, changed = company_list.enrich_index_text(text, reports)
            self.assertEqual(changed, 1)
            self.assertIn('data-moat="narrow"', updated)
            self.assertIn('data-buffett="good"', updated)
            self.assertIn('data-buffett-score="72"', updated)

            again, changed_again = company_list.enrich_index_text(updated, reports)
            self.assertEqual(changed_again, 0)
            self.assertEqual(again, updated)

    def test_missing_score_is_none_without_score_attr(self) -> None:
        text = self._article("reports/missing-000002-20260101.html")
        updated, changed = company_list.enrich_index_text(text, None)
        self.assertEqual(changed, 1)
        self.assertIn('data-buffett="none"', updated)
        self.assertNotIn("data-buffett-score", updated)

    def test_rescore_replaces_stale_attrs_without_duplicates(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            reports = Path(tmp)
            report = reports / "demo-000001-20260101.html"
            report.write_text("巴菲特标准：符合（有瑕疵）（五维 72/100）", encoding="utf-8")
            text = self._article("reports/demo-000001-20260101.html")
            once, _ = company_list.enrich_index_text(text, reports)

            report.write_text("五维 40/100", encoding="utf-8")
            twice, changed = company_list.enrich_index_text(once, reports)
            self.assertGreaterEqual(changed, 1)
            self.assertIn('data-buffett="low"', twice)
            self.assertIn('data-buffett-score="40"', twice)
            self.assertNotIn('data-buffett-score="72"', twice)
            self.assertEqual(twice.count("data-buffett-score="), 1)
            self.assertEqual(twice.count('data-buffett="'), 1)


if __name__ == "__main__":
    unittest.main()
