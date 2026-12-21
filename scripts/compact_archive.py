#!/usr/bin/env python3
"""把档案里的旧版整卡改写成紧凑行：标题 + 元信息 + 一行结论，完整依据折进 <details>。

用法：
    python3 scripts/compact_archive.py --index site/index.html
    python3 scripts/compact_archive.py --index site/index.html --check   # 只比对，不写文件

旧卡片（`<header class="row-head">` + 展开的结论依据、行情、判断、估值、校验）改成
`archive_card.row_shell` 的同一套骨架，保证历史和今后新插的卡片长得一样。幂等：
已经是紧凑行的卡片原样跳过。新卡片由 `archive_card.py` 直接按新结构生成，不用再跑本脚本。
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import archive_card  # noqa: E402

ARTICLE = re.compile(r'[ \t]*<article class="report-row".*?</article>', re.S)
ATTRS = re.compile(r'<article class="report-row"([^>]*)>')
TAGS = re.compile(r'<p class="row-tags">(.*?)</p>', re.S)
VERDICT = re.compile(r'<span class="verdict verdict--(\w+)">([^<]+)</span>')
TITLE = re.compile(r'<h3><a href="([^"]+)"[^>]*>(.*?)</a></h3>', re.S)
DATE = re.compile(r'<p class="row-date">(.*?)</p>', re.S)
RESULT = re.compile(r'<p class="basis-result">(.*?)</p>', re.S)
BASIS_TAG = re.compile(r'<span class="basis-tag">([^<]+)</span>')


def indent(lines: list[str], spaces: int = 2) -> list[str]:
    pad = " " * spaces
    return [pad + line if line.strip() else line for line in lines]


def compact_article(article: str) -> str:
    if 'class="row-main"' in article:
        return article
    attrs = ATTRS.search(article)
    tags_match = TAGS.search(article)
    verdict_match = VERDICT.search(article)
    title_match = TITLE.search(article)
    date_match = DATE.search(article)
    if not (attrs and tags_match and verdict_match and title_match):
        raise SystemExit(f"卡片结构无法识别：{article[:120]}")
    verdict = verdict_match.group(1)
    if verdict not in archive_card.VERDICTS:
        raise SystemExit(f"卡片结论未知：{verdict}")
    tags = VERDICT.sub("", tags_match.group(1)).strip()
    date_html = date_match.group(1).strip() if date_match else ""

    close = article.index("</header>") + len("</header>")
    end = article.rindex("</article>")
    body = article[close:end]
    link = re.search(r'<a class="row-link".*?</a>', body, re.S)
    if link:
        body = body[: link.start()] + body[link.end():]

    result = RESULT.search(body)
    if not result:
        raise SystemExit(f"卡片缺少一行结论：{title_match.group(2)[:40]}")
    inner = result.group(1).strip()
    body = body[: result.start()] + body[result.end():]

    # 有的旧卡把标签写在结论行里，有的写在依据段，两处都认，但只取一次
    tag = ""
    lead = re.match(r'<span class="basis-tag">([^<]+)</span>', inner)
    if lead:
        tag = lead.group(1)
        inner = inner[lead.end():].strip()
    conclusion = inner
    if not tag:
        tag_match = BASIS_TAG.search(body)
        tag = tag_match.group(1) if tag_match else ""
        if tag_match:
            body = body[: tag_match.start()] + body[tag_match.end():]

    lines = [line for line in body.splitlines()]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    body_lines = indent([line.rstrip() for line in lines])

    moat = re.search(r'data-moat="([^"]*)"', attrs.group(1))
    moat_label = archive_card.MOATS.get(moat.group(1) if moat else "", "未标注")
    meta = f"护城河 {moat_label} · {date_html}".strip(" ·")

    return archive_card.row_shell(
        attrs=attrs.group(1).rstrip(),
        tags=tags,
        href=title_match.group(1),
        title=title_match.group(2).strip(),
        meta=meta,
        tag=tag,
        conclusion=conclusion,
        verdict=verdict,
        body=body_lines,
    )


def convert(index_text: str) -> tuple[str, int]:
    changed = 0

    def repl(match: re.Match) -> str:
        nonlocal changed
        old = match.group(0)
        new = compact_article(old)
        if new != old.strip("\n"):
            changed += 1
        return new

    return ARTICLE.sub(repl, index_text), changed


def main() -> int:
    parser = argparse.ArgumentParser(description="把档案里的整卡改写成紧凑行")
    parser.add_argument("--index", default="site/index.html", help="档案页路径")
    parser.add_argument("--check", action="store_true", help="只比对，不写文件")
    args = parser.parse_args()

    path = Path(args.index)
    text = path.read_text(encoding="utf-8")
    updated, changed = convert(text)
    if args.check:
        if updated != text:
            print(f"{path} 还有 {changed} 张整卡未改写成紧凑行")
            return 1
        print(f"{path} 全部 {text.count('class=\"report-row\"')} 张卡片都已是紧凑行")
        return 0
    if updated == text:
        print("没有需要改写的卡片")
        return 0
    path.write_text(updated, encoding="utf-8")
    print(f"已改写 {changed} 张卡片为紧凑行")
    return 0


if __name__ == "__main__":
    sys.exit(main())
