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


class RenderTests(unittest.TestCase):
    def setUp(self) -> None:
        self.index_text = INDEX.read_text(encoding="utf-8")
        self.page = company_list.render(self.index_text)

    def test_one_entry_per_card(self) -> None:
        cards = re.findall(r'<article class="report-row"', self.index_text)
        self.assertEqual(self.page.count('<li data-verdict="'), len(cards))
        self.assertIn(f"共 {len(cards)} 家公司", self.page)

    def test_every_link_points_to_a_report(self) -> None:
        hrefs = re.findall(r'<li data-verdict="[^"]+" data-industry="[a-z]+"><a href="(reports/[^"]+)"', self.page)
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
            match = company_list.NAME.match(raw)
            name = match.group(1).strip()
            code = match.group(2).split("/")[0].strip()
            expected = (
                f'<li data-verdict="{verdict}" data-industry="{industry}"><a href="{href}">'
                f'<span class="verdict-dot verdict-dot--{verdict}"'
                f' role="img" aria-label="{company_list.VERDICT_LABELS[verdict]}"'
                f' title="{company_list.VERDICT_LABELS[verdict]}"></span><span class="company-name">{name}</span>'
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

    def test_filter_script_handles_deep_links(self) -> None:
        self.assertIn('applyHash(location.hash)', self.page)
        self.assertIn("addEventListener('hashchange'", self.page)
        self.assertIn("'q=' + encodeURIComponent", self.page)
        self.assertIn('id="company-search"', self.page)
        self.assertIn('id="company-status"', self.page)
        self.assertIn('id="company-empty"', self.page)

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
            company_list.render(index_text),
            "site/companies.html 与档案不一致，跑 python3 scripts/company_list.py",
        )

    def test_archive_links_to_company_list(self) -> None:
        self.assertIn('href="companies.html"', INDEX.read_text(encoding="utf-8"))

    def test_refresh_is_idempotent(self) -> None:
        self.assertFalse(company_list.refresh(INDEX, PAGE))


if __name__ == "__main__":
    unittest.main()
