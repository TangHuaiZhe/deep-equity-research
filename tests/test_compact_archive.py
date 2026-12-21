from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import compact_archive  # noqa: E402

OLD_CARD = """<article class="report-row" data-verdict="watch" data-rule="price-gap" data-industry="consumer" data-moat="narrow">
      <header class="row-head">
        <p class="row-tags">A 股 · 白酒 · 高端化 <span class="verdict verdict--watch">观察中</span></p>
        <h3><a href="reports/demo-600000-20260101.html">示例公司（600000.SH）深度研究</a></h3>
        <p class="row-date">研究日 2026-01-01 · 财报截至 2025-09-30 · 币种人民币</p>
      </header>
      <p class="basis-result"><span class="basis-tag">折价不足</span>→ 观察中：现价高于基准价值 12%，安全边际不足。</p>
      <div class="row-basis" data-rule="price-gap">
        <p>基准权益价值 1,000.0 亿元，总市值 1,120.0 亿元，20% 安全边际上限 800.0 亿元。</p>
      </div>
      <p class="row-facts"><span class="fact-tag">护城河</span>品牌与渠道，档位比较窄。</p>
      <a class="row-link" href="reports/demo-600000-20260101.html">报告全文 →</a>
    </article>"""

INDEX = (
    '<section class="report-list">\n'
    f"{OLD_CARD}\n"
    "</section>\n"
)


class CompactArticleTests(unittest.TestCase):
    def test_old_card_becomes_single_compact_row(self) -> None:
        html = compact_archive.compact_article(OLD_CARD)
        self.assertIn('<div class="row-main">', html)
        self.assertNotIn('class="row-head"', html)
        self.assertIn('<details class="row-detail">', html)
        self.assertIn("<summary>结论依据与关键数据</summary>", html)
        # 结论只出现在行摘要里，标签与结论都在
        self.assertEqual(html.count('class="basis-tag"'), 1)
        self.assertIn('class="row-summary basis-result"><span class="basis-tag">折价不足</span>', html)
        self.assertIn("→ 观察中：现价高于基准价值 12%，安全边际不足。", html)
        # 徽标只留右栏一个，标签行里那个被摘掉
        self.assertEqual(html.count("verdict--watch"), 1)
        self.assertIn('<p class="row-tags">A 股 · 白酒 · 高端化</p>', html)
        self.assertNotIn("观察中</span></p>", html)
        # 元信息来自 row-date 与 data-moat
        self.assertIn("护城河 比较窄 · 研究日 2026-01-01", html)
        # 依据进折叠区，报告链接只留右栏那一个
        head, detail = html.split("<details", 1)
        self.assertNotIn("基准权益价值", head)
        self.assertIn("基准权益价值", detail)
        self.assertEqual(html.count('class="row-link"'), 1)
        self.assertIn("</details>", detail)

    def test_compact_card_is_left_alone(self) -> None:
        once = compact_archive.compact_article(OLD_CARD)
        self.assertEqual(compact_archive.compact_article(once), once)

    def test_unrecognised_card_raises(self) -> None:
        with self.assertRaises(SystemExit):
            compact_archive.compact_article('<article class="report-row"><p>x</p></article>')


class ConvertTests(unittest.TestCase):
    def test_convert_is_idempotent(self) -> None:
        first, changed = compact_archive.convert(INDEX)
        self.assertEqual(changed, 1)
        second, again = compact_archive.convert(first)
        self.assertEqual(again, 0)
        self.assertEqual(second, first)

    def test_published_index_is_all_compact(self) -> None:
        text = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        updated, changed = compact_archive.convert(text)
        self.assertEqual(changed, 0, f"{changed} 张卡片仍是旧整卡结构，跑 scripts/compact_archive.py")
        self.assertEqual(updated, text)


if __name__ == "__main__":
    unittest.main()
