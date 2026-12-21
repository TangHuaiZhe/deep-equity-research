#!/usr/bin/env python3
"""把档案页的报告卡片汇总成页首的「全部公司」索引区。

用法：
    python3 scripts/company_index.py --index site/index.html
    python3 scripts/company_index.py --index site/index.html --check    # 只比对，不写文件

索引区是生成物，标记在 `<!-- company-index:start -->` 与 `<!-- company-index:end -->` 之间。
每家一行（公司名 + 证券代码），链接到该公司的报告；按 scripts/archive_card.py 的行业分档排序。
`archive_card.py` 插卡、`dedupe_reports.py` 收敛后都会自动重建，平时不用单独跑这个脚本。
"""

from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from archive_card import INDUSTRIES, MOATS, VERDICTS  # noqa: E402

ARTICLE = re.compile(r'<article class="report-row".*?</article>', re.S)
HEAD_LINK = re.compile(r'<h3><a href="([^"]+)">([^<]+)</a>')
DATE = re.compile(r"(\d{4}-\d{2}-\d{2})")
TITLE_SPLIT = re.compile(r"^\s*([^（(]+?)\s*[（(]([^）)]+)[）)]")
UNKNOWN_INDUSTRY = "unknown"
START_MARK = "<!-- company-index:start"
END_MARK = "<!-- company-index:end -->"
BLOCK = re.compile(r"[ \t]*<!-- company-index:start.*?<!-- company-index:end -->\n?", re.S)
# 索引区放在筛选面板之上、报告卡片之前：先给全量公司目录，再给可筛选的详细卡片
ANCHOR = '      <div class="filter-bar" id="report-filter"'


def attr(article: str, name: str) -> str:
    match = re.search(rf'data-{name}="([^"]*)"', article)
    return match.group(1) if match else ""


def parse(article: str) -> dict | None:
    link = HEAD_LINK.search(article)
    if not link:
        return None
    href, title = link.group(1), html.unescape(link.group(2))
    split = TITLE_SPLIT.match(title)
    name = split.group(1).strip() if split else title.strip()
    code = split.group(2).strip() if split else ""
    date = DATE.search(article)
    return {
        "href": href,
        "title": title,
        "name": name,
        "code": code,
        "verdict": attr(article, "verdict") or "unrated",
        "industry": attr(article, "industry") or UNKNOWN_INDUSTRY,
        "moat": attr(article, "moat"),
        "date": date.group(1) if date else "",
    }


def collect(index_text: str) -> list[dict]:
    """按页面顺序取每家公司一条：同一代码只留最上面（研究日最新）的一份。"""
    seen: dict[str, dict] = {}
    companies: list[dict] = []
    for article in ARTICLE.findall(index_text):
        item = parse(article)
        if not item:
            continue
        key = item["code"] or item["name"]
        if key in seen:
            seen[key]["versions"] += 1
            continue
        item["versions"] = 1
        seen[key] = item
        companies.append(item)
    return companies


def sort_key(item: dict) -> tuple:
    """组内按证券代码升序：A 股 6 位、港股 5 位在前，美股等字母代码在后。"""
    code = item["code"].split("/")[0].strip()
    match = re.match(r"(\d+)", code)
    return (0, match.group(1)) if match else (1, code, item["name"])


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def link_html(item: dict) -> str:
    verdict = item["verdict"] if item["verdict"] in VERDICTS else "unrated"
    moat = MOATS.get(item["moat"], "未标注")
    tip = f"{item['name']}（{item['code']}）· {VERDICTS[verdict]} · 护城河{moat}"
    if item["date"]:
        tip += f" · 研究日 {item['date']}"
    if item["versions"] > 1:
        tip += f" · 另有 {item['versions'] - 1} 份历史报告"
    return (
        f'<li><a class="company-link" href="{esc(item["href"])}"'
        f' data-industry="{esc(item["industry"])}"'
        f' data-moat="{esc(item["moat"] or "unknown")}"'
        f' data-verdict="{verdict}" title="{esc(tip)}">'
        '<span class="company-link__dot" aria-hidden="true"></span>'
        f'<span class="company-link__name">{esc(item["name"])}</span>'
        f'<span class="company-link__code">{esc(item["code"])}</span></a></li>'
    )


def build_section(companies: list[dict]) -> str:
    present = {item["verdict"] for item in companies}
    legend = "".join(
        f'<li><span class="company-index__dot company-index__dot--{key}"></span>{label}</li>'
        for key, label in VERDICTS.items()
        if key in present
    )
    order = list(INDUSTRIES) + [UNKNOWN_INDUSTRY]
    groups: list[str] = []
    for key in order:
        members = sorted((item for item in companies if item["industry"] == key), key=sort_key)
        if not members:
            continue
        label = INDUSTRIES.get(key, "其他")
        lines = [
            '        <div class="company-group">',
            f'          <h3 class="company-group__title">{esc(label)}'
            f'<span class="company-group__count">{len(members)}</span></h3>',
            '          <ul class="company-group__list">',
        ]
        lines.extend(f"            {link_html(item)}" for item in members)
        lines.extend(["          </ul>", "        </div>"])
        groups.append("\n".join(lines))

    return "\n".join(
        [
            f"    {START_MARK}：由 scripts/company_index.py 生成，勿手改 -->",
            '    <section class="company-index" aria-labelledby="company-index-title">',
            '      <header class="company-index__head">',
            '        <h2 id="company-index-title">全部公司'
            f'<span class="company-index__total" id="company-index-total">{len(companies)}</span></h2>',
            '        <p class="company-index__note">按行业归档，点公司名直接进入该公司的深度报告；'
            '圆点是投资结论，下方筛选条同样作用于这里。</p>',
            f'        <ul class="company-index__legend">{legend}</ul>',
            "      </header>",
            '      <div class="company-index__groups">',
            *groups,
            "      </div>",
            '      <p class="company-index__empty" hidden>没有匹配的公司：换个关键词，'
            "或把行业、护城河、结论里的一项切回「全部」。</p>",
            "    </section>",
            f"    {END_MARK}",
            "",
        ]
    )


def render(index_text: str) -> tuple[str, int]:
    """返回 (重建后的页面文本, 公司家数)。幂等：重复调用结果不变。"""
    companies = collect(index_text)
    section = build_section(companies)
    stripped = BLOCK.sub("", index_text, count=1)
    if ANCHOR not in stripped:
        raise SystemExit("index.html 缺少筛选面板锚点，结构可能已变化")
    updated = stripped.replace(ANCHOR, section + ANCHOR, 1)
    return updated, len(companies)


def refresh(path: Path, text: str | None = None) -> tuple[str, int]:
    """插卡、去重之后就地重建索引；页面结构对不上时原样返回，家数记 -1。"""
    current = path.read_text(encoding="utf-8") if text is None else text
    if ANCHOR not in current:
        return current, -1
    updated, count = render(current)
    if updated != current:
        path.write_text(updated, encoding="utf-8")
    return updated, count


def main() -> int:
    parser = argparse.ArgumentParser(description="重建档案页的「全部公司」索引区")
    parser.add_argument("--index", default="site/index.html", help="档案页路径")
    parser.add_argument("--check", action="store_true", help="只比对索引是否最新，不写文件")
    args = parser.parse_args()

    path = Path(args.index)
    text = path.read_text(encoding="utf-8")
    updated, count = render(text)
    if args.check:
        if updated != text:
            print(f"{path} 的公司索引不是最新，跑 python3 scripts/company_index.py 重建")
            return 1
        print(f"{path} 的公司索引已是最新（{count} 家公司）")
        return 0
    if updated == text:
        print(f"公司索引已是最新（{count} 家公司），未改动文件")
        return 0
    path.write_text(updated, encoding="utf-8")
    print(f"已重建公司索引：{count} 家公司")
    return 0


if __name__ == "__main__":
    sys.exit(main())
