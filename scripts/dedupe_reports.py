#!/usr/bin/env python3
"""把档案里同一家公司的多份报告收敛成一份：只保留研究日最新的卡片与网页。

用法：
    python3 scripts/dedupe_reports.py --index site/index.html --reports site/reports --dry-run
    python3 scripts/dedupe_reports.py --index site/index.html --reports site/reports

分组口径是文件名里的 6 位证券代码（reports/<slug>-<code>-<yyyymmdd>.html），
同一代码多份时保留 yyyymmdd 最大的一份，删掉其余卡片，并删除不再被档案引用的旧网页。
只有被本脚本判定为重复的网页才会删除；孤立网页（没有任何卡片）保持不动。
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ARTICLE = re.compile(r'[ \t]*<article class="report-row".*?</article>', re.S)
HREF = re.compile(r'href="(reports/[^"]+)"')
DATED = re.compile(r"-(\d{6})-(\d{8})\.html$")


def group_cards(index_text: str) -> dict[str, list[tuple[str, int, int, str]]]:
    """按证券代码分组卡片，返回 code -> [(日期, 起, 止, href)]。"""
    groups: dict[str, list[tuple[str, int, int, str]]] = {}
    for match in ARTICLE.finditer(index_text):
        href = HREF.search(match.group(0))
        dated = DATED.search(href.group(1)) if href else None
        if not dated:
            continue
        code, date = dated.group(1), dated.group(2)
        groups.setdefault(code, []).append(
            (date, match.start(), match.end(), href.group(1))
        )
    return groups


def plan(
    index_text: str, keep_dates: dict[str, str] | None = None
) -> tuple[list[tuple[str, str, str]], list[str]]:
    """返回 (要删除的卡片 [(code, 保留 href, 删除 href)], 要删除的网页 href)。

    keep_dates 用于指定某家公司要保留的版本（code -> yyyymmdd），
    默认保留研究日最新的一份；新材料弱于旧版时可显式指定旧版。
    """
    keep_dates = keep_dates or {}
    removed_cards: list[tuple[str, str, str]] = []
    removed_files: list[str] = []
    for code, entries in sorted(group_cards(index_text).items()):
        if len(entries) < 2:
            continue
        entries.sort(key=lambda item: (item[0], item[3]))
        prefer = keep_dates.get(code)
        keep = next((item for item in entries if item[0] == prefer), entries[-1])
        for entry in entries:
            if entry is keep:
                continue
            removed_cards.append((code, keep[3], entry[3]))
            removed_files.append(entry[3])
    return removed_cards, removed_files


def apply(index_text: str, drop: set[str]) -> str:
    parts: list[str] = []
    cursor = 0
    for match in ARTICLE.finditer(index_text):
        href = HREF.search(match.group(0))
        if not href or href.group(1) not in drop:
            continue
        parts.append(index_text[cursor : match.start()])
        cursor = match.end()
    parts.append(index_text[cursor:])
    text = "".join(parts)
    # 删掉卡片后收拢衔接处的多余空行，不碰其余排版
    text = re.sub(r"(</article>|</h2>)\n{3,}([ \t]*<article)", r"\1\n\n\2", text)
    return text


def main() -> int:
    parser = argparse.ArgumentParser(description="同一标的的多份报告只保留最新一份")
    parser.add_argument("--index", default="site/index.html", help="档案页路径")
    parser.add_argument("--reports", default="site/reports", help="网页目录")
    parser.add_argument(
        "--keep",
        action="append",
        default=[],
        metavar="CODE=YYYYMMDD",
        help="指定某家公司保留的版本，默认保留最新；可重复，如 --keep 600887=20261216",
    )
    parser.add_argument("--dry-run", action="store_true", help="只打印计划，不改文件")
    args = parser.parse_args()

    keep_dates: dict[str, str] = {}
    for item in args.keep:
        code, _, date = item.partition("=")
        if not re.fullmatch(r"\d{6}", code) or not re.fullmatch(r"\d{8}", date):
            parser.error(f"--keep 须形如 600887=20261216，收到 {item!r}")
        keep_dates[code] = date

    index_path = Path(args.index)
    reports_dir = Path(args.reports)
    index_text = index_path.read_text(encoding="utf-8")
    removed_cards, removed_files = plan(index_text, keep_dates)

    if not removed_cards:
        print("没有重复报告，档案未改动")
        return 0

    print(f"发现 {len(removed_cards)} 张重复卡片：")
    for code, keep, drop in removed_cards:
        print(f"  {code}：保留 {keep}；删除 {drop}")

    if args.dry_run:
        print("dry-run，未改动文件")
        return 0

    # 只有确认网页不再被档案引用时才删，避免误删被别处链接的文件
    updated = apply(index_text, {item[2] for item in removed_cards})
    for href in removed_files:
        if f'href="{href}"' in updated:
            print(f"跳过删除仍被引用的网页：{href}")
            continue
        path = reports_dir / Path(href).name
        if path.exists():
            path.unlink()
            print(f"已删除网页：{path}")
        else:
            print(f"网页本就不存在：{path}")

    index_path.write_text(updated, encoding="utf-8")
    try:
        import company_list

        if company_list.refresh(index_path):
            print("已同步重建 companies.html 公司名单")
    except ImportError:
        pass
    before = index_text.count('<article class="report-row"')
    after = updated.count('<article class="report-row"')
    print(f"档案已更新：卡片 {before} → {after}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
