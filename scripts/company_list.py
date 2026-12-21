#!/usr/bin/env python3
"""从档案卡片生成 site/companies.html：一页列全所有公司，点名字直接进该公司的报告。

用法：
    python3 scripts/company_list.py                 # 生成 / 更新 site/companies.html
    python3 scripts/company_list.py --check         # 只比对，与档案不一致时退出码 1
    python3 scripts/company_list.py --index x.html --output y.html

页面只做一件事：把 site/index.html 里每张卡片的「公司名（代码）」抽出来，按公司名拼音
排序、按首字母分组，链回 reports/ 下的报告。档案页负责看结论与依据，这一页负责找人。
拼音表读 site/pinyin.js（由 scripts/gen_pinyin_table.py 生成），不额外依赖 pypinyin。
archive_card.py 插卡、dedupe_reports.py 去重后都会调用 refresh()，平时不用单独跑。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INDEX = ROOT / "site" / "index.html"
DEFAULT_OUTPUT = ROOT / "site" / "companies.html"
PINYIN = ROOT / "site" / "pinyin.js"

CARD = re.compile(r'<article class="report-row".*?</article>', re.S)
LINK = re.compile(r'<h3><a href="(reports/[^"]+)"[^>]*>(.*?)</a></h3>', re.S)
NAME = re.compile(r"^\s*([^（(]+?)\s*[（(]([^）)]+)[）)]")
VERDICT = re.compile(r'<span class="verdict verdict--(\w+)">([^<]+)</span>')
TAG = re.compile(r"<[^>]+>")
VERDICT_LABELS = {"worth": "值得研究", "watch": "观察中", "avoid": "不考虑"}

HEAD = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="深度研究档案里的全部公司，按名称拼音排序，点名字进入该公司的研究报告。">
  <title>全部公司｜Deep Equity Research（深度股票研究）</title>
  <link rel="stylesheet" href="styles.css?v=20261221c">
<meta name="color-scheme" content="light dark"><meta name="theme-color" content="#f4f1e9" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#101412" media="(prefers-color-scheme: dark)"><link rel="stylesheet" href="index-dark.css?v=20261221c"></head>
<body>
  <header class="site-header">
    <a class="brand" href="./">Deep Equity Research · 深度股票研究</a>
    <nav class="header-links" aria-label="站点导航">
      <a class="home-link" href="./"><span aria-hidden="true">←</span> 研究报告清单</a>
      <a class="repo-link" href="https://github.com/TangHuaiZhe/deep-equity-research">GitHub 源码</a>
    </nav>
  </header>

  <main class="home-shell company-shell">
    <h1 class="company-title">全部公司</h1>
    <p class="company-intro">档案里共 %d 家公司，按名称拼音排序。点名字进入该公司的深度研究；要看结论、护城河与估值依据，回<a href="./">研究报告清单</a>。</p>
    <p class="company-legend"><span class="verdict-dot verdict-dot--worth" aria-hidden="true"></span>值得研究<span class="verdict-dot verdict-dot--watch" aria-hidden="true"></span>观察中<span class="verdict-dot verdict-dot--avoid" aria-hidden="true"></span>不考虑</p>
"""

TAIL = """  </main>
</body>
</html>
"""


def load_pinyin(path: Path = PINYIN) -> dict[str, str]:
    """从 site/pinyin.js 取「汉字 → 主读音」，排序用，多音字只取第一条。"""
    if not path.is_file():
        return {}
    js = path.read_text(encoding="utf-8")
    match = re.search(r"var grouped = (\{.*?\});", js, re.S)
    if not match:
        return {}
    table: dict[str, str] = {}
    for syllable, chars in json.loads(match.group(1)).items():
        for ch in chars:
            table.setdefault(ch, syllable)
    return table


def sort_letter(name: str, table: dict[str, str]) -> tuple[str, str]:
    """返回（首字母, 排序键）。英文名按字母，汉字按拼音，认不出的归到 # 组。"""
    name = name.strip()
    if not name:
        return "#", ""
    parts: list[str] = []
    for ch in name:
        if ch.isascii() and ch.isalnum():
            parts.append(ch.lower())
            continue
        syllable = table.get(ch)
        if syllable:
            parts.append(syllable)
    key = "".join(parts)
    first = key[:1] if key[:1].isalpha() else "#"
    return first.upper() if first != "#" else "#", key


def read_cards(index_text: str, table: dict[str, str]) -> list[dict[str, object]]:
    entries: list[dict[str, object]] = []
    seen: set[str] = set()
    for block in CARD.findall(index_text):
        link = LINK.search(block)
        if not link:
            continue
        href, raw_title = link.group(1), TAG.sub("", link.group(2)).strip()
        if href in seen:
            continue
        seen.add(href)
        match = NAME.match(raw_title)
        if match:
            name = match.group(1).strip()
            codes = [code.strip() for code in match.group(2).split("/") if code.strip()]
        else:
            name, codes = raw_title, []
        verdict = VERDICT.search(block)
        letter, key = sort_letter(name, table)
        entries.append(
            {
                "href": href,
                "name": name,
                "code": codes[0] if codes else "",
                "verdict": verdict.group(2) if verdict else "",
                "verdict_key": verdict.group(1) if verdict else "",
                "letter": letter,
                "key": key,
            }
        )
    return entries


def render(index_text: str) -> str:
    table = load_pinyin()
    entries = read_cards(index_text, table)
    entries.sort(key=lambda item: (item["letter"] == "#", item["letter"], item["key"], item["name"]))

    lines = [HEAD % len(entries)]
    letter = None
    for entry in entries:
        if entry["letter"] != letter:
            if letter is not None:
                lines.append("      </ul>")
                lines.append("    </section>")
                lines.append("")
            letter = entry["letter"]
            lines.append(f'    <section class="company-group" aria-labelledby="company-{str(letter).lower()}">')
            lines.append(f'      <h2 class="company-letter" id="company-{str(letter).lower()}">{letter}</h2>')
            lines.append('      <ul class="company-list">')
        code = f'<span class="company-code">{entry["code"]}</span>' if entry["code"] else ""
        dot = ""
        if entry["verdict_key"] in VERDICT_LABELS:
            label = VERDICT_LABELS[entry["verdict_key"]]
            dot = (
                f'<span class="verdict-dot verdict-dot--{entry["verdict_key"]}"'
                f' role="img" aria-label="{label}" title="{label}"></span>'
            )
        lines.append(
            f'        <li><a href="{entry["href"]}">{dot}<span class="company-name">{entry["name"]}</span>{code}</a></li>'
        )
    if letter is not None:
        lines.append("      </ul>")
        lines.append("    </section>")
    lines.append(TAIL.rstrip("\n"))
    return "\n".join(lines) + "\n"


def refresh(index_path: Path = DEFAULT_INDEX, output_path: Path | None = None) -> bool:
    """档案有新卡片时重建名单页；返回是否改动。输出默认落在档案同目录的 companies.html。"""
    if not index_path.is_file():
        return False
    output_path = output_path or index_path.parent / "companies.html"
    text = render(index_path.read_text(encoding="utf-8"))
    if output_path.is_file() and output_path.read_text(encoding="utf-8") == text:
        return False
    output_path.write_text(text, encoding="utf-8")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="从档案卡片生成全部公司名单页")
    parser.add_argument("--index", type=Path, default=DEFAULT_INDEX)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--check", action="store_true", help="只比对，不写文件")
    args = parser.parse_args()

    text = render(args.index.read_text(encoding="utf-8"))
    if args.check:
        current = args.output.read_text(encoding="utf-8") if args.output.is_file() else ""
        if current != text:
            print(f"{args.output} 与档案不一致，跑 python3 scripts/company_list.py 重建")
            return 1
        print(f"{args.output} 与档案一致（{text.count('<li>')} 家公司）")
        return 0
    changed = refresh(args.index, args.output)
    print("已重建 " + str(args.output) if changed else f"{args.output} 无需更新")
    return 0


if __name__ == "__main__":
    sys.exit(main())
