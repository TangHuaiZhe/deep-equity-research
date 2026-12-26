#!/usr/bin/env python3
"""给没有底稿的旧报告网页补关键句高亮（一次性迁移，幂等）。

仓库 `site/reports/` 里有相当一部分网页来自别的机器，仓库内没有对应的
Markdown 底稿，无法用 render_report.py 重出。这些页要跟上「==关键句==」
的呈现，只能在 HTML 上就地包一层 <mark class="key">：只包「买入本质上
是在赌」那句判断，并注入与报告 CSS 相同的浅色高亮样式，不改任何文字。

有底稿的报告一律走渲染器，不要用本脚本；本脚本会跳过已含 <mark class="key">
的页面。

用法：
    python3 scripts/patch_report_highlight.py --check   # 只统计
    python3 scripts/patch_report_highlight.py           # 写入 site/reports
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "site/reports"

LABEL = re.compile(r"<strong>买入本质上是在赌(?:什么)?：</strong>[ \t]*")
STYLE = (
    "<style>mark.key{background:linear-gradient(180deg,#fffdf5 8%,#ffea9e 8%,#ffea9e 92%,#fffdf5 92%);"
    "color:#142a2c;font-weight:600;padding:0 .12em;-webkit-box-decoration-break:clone;"
    "box-decoration-break:clone;print-color-adjust:exact;-webkit-print-color-adjust:exact}</style>"
)
MIN_TEXT, MAX_TEXT = 10, 160


def _sentence_span(html: str, start: int) -> tuple[int, int] | None:
    """从 start 起找第一个句号结尾的判断句，允许中间夹行内标签。"""
    index, text_len = start, 0
    while index < len(html):
        char = html[index]
        if char == "<":
            close = html.find(">", index)
            if close == -1:
                return None
            index = close + 1
            continue
        if char in "。！？":
            return (start, index + 1) if MIN_TEXT <= text_len <= MAX_TEXT else None
        if char == "\n" or text_len > MAX_TEXT:
            return None
        text_len += 1
        index += 1
    return None


def patch(html: str) -> str | None:
    if '<mark class="key">' in html:
        return None
    label = LABEL.search(html)
    if not label:
        return None
    span = _sentence_span(html, label.end())
    if not span:
        return None
    begin, end = span
    sentence = html[begin:end]
    if "**" in sentence or sentence.lstrip().startswith("|"):
        return None
    html = html[:begin] + f'<mark class="key">{sentence}</mark>' + html[end:]
    if "mark.key{" not in html and "</head>" in html:
        html = html.replace("</head>", STYLE + "</head>", 1)
    return html


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="只统计可补页数")
    args = parser.parse_args()
    changed, skipped = 0, 0
    for path in sorted(REPORTS.glob("*.html")):
        html = path.read_text(encoding="utf-8")
        updated = patch(html)
        if updated is None:
            skipped += 1
            continue
        changed += 1
        if not args.check:
            path.write_text(updated, encoding="utf-8")
    action = "可补" if args.check else "已补"
    print(f"{action} {changed} 页，跳过 {skipped} 页")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
