#!/usr/bin/env python3
"""给已发布报告补上顶部两张净利润卡：最近一次年报与最近四个季度（TTM）。

新报告由 render_report.py 直接生成这两张卡。历史页面没有源稿事实包，只能取页面
自己已经展示的口径，因此回填时只认两个来源，且都沿用原有的证据链接：

- 年报口径：财务摘要表中「归母净利润（单位）」一行的最近财年列；
- TTM 口径：PE（TTM）注释里的「滚动归母净利」，否则取证据索引中已披露的 TTM 事实。

取不到就跳过并报出来，不猜数、不补算。
"""

from __future__ import annotations

import argparse
import re
from html import escape
from pathlib import Path

BUDGET = {"十亿": 1e9, "亿": 1e8, "百万": 1e6, "万": 1e4, "千": 1e3, "": 1.0}
CURRENCIES = ("人民币", "港元", "美元", "欧元", "英镑", "日元")
NUMBER = re.compile(r"-?[\d,]+(?:\.\d+)?")

KPI_OPEN = '<dl class="kpi-strip" aria-label="关键指标">'
PE_CARD = re.compile(r'<div class="kpi"><dt>PE（TTM）</dt>.*?</div>', re.S)
PE_NOTE = re.compile(
    r'(<dd class="kpi-note">)滚动归母净利 (-?[\d,]+(?:\.\d+)?) (\S+?)（(.+?)）(</dd>)', re.S)
FY_ROW = re.compile(r'<tr><th scope="row">归母净利润（([^）]+)）</th>(.*?)</tr>', re.S)
TTM_FACT = re.compile(
    r'<li id="ev-F-([^"]+)"><span class="evidence-id">F:[^<]+</span><span>(.*?)</span></li>', re.S)


def _card(label: str, value: str, note: str) -> str:
    return (f'<div class="kpi"><dt>{escape(label)}</dt>'
            f'<dd class="kpi-value">{escape(value)}</dd>'
            f'<dd class="kpi-note">{note}</dd></div>')


def _fmt(value: float) -> str:
    text = f"{value:,.2f}".rstrip("0").rstrip(".")
    return text if text not in {"0", "-0"} else "0"


def _amount_yi(value_in_yi: float, currency: str) -> str:
    label = "元" if currency == "人民币" else currency
    return f"{_fmt(value_in_yi)} 亿{label}"


def _amount(base_unit: float, currency: str) -> str:
    """base_unit 为币种基本单位（元），展示成亿元。"""
    return _amount_yi(base_unit / 1e8, currency)


def _scale(unit_label: str) -> tuple[float, str] | None:
    for scale, factor in BUDGET.items():
        for currency in CURRENCIES:
            if unit_label == scale + currency:
                return factor, currency
    return None


def fiscal_card(html: str) -> str | None:
    """财务摘要表最近财年列的归母净利润。"""
    for match in FY_ROW.finditer(html):
        parsed = _scale(match.group(1))
        if not parsed:
            continue
        factor, currency = parsed
        start = html.rfind("<table", 0, match.start())
        head = html[start:html.find("</thead>", start)]
        columns = [name for name in re.findall(r'<th scope="col">([^<]+)</th>', head)
                   if name.strip() != "指标"]
        cells = re.findall(r"<td>(.*?)</td>", match.group(2), re.S)
        if not columns or len(cells) != len(columns):
            continue
        cell = cells[-1]
        number = NUMBER.search(re.sub(r"<[^>]+>", "", cell))
        if not number:
            continue
        mark = re.search(r'<sup class="ev-mark">.*?</sup>', cell, re.S)
        year = columns[-1].strip().replace("财年", "").strip()
        note = f"最近一次年度报告（{year} 年报）{mark.group(0) if mark else ''}"
        return _card("归母净利润（年报）",
                     _amount(float(number.group(0).replace(",", "")) * factor, currency), note)
    return None


def ttm_card(html: str) -> tuple[str | None, str | None]:
    """PE 注释里的滚动归母净利，其次是证据索引中已披露的 TTM 事实。"""
    note = PE_NOTE.search(html)
    if note:
        basis = note.group(4)
        if " + " in basis and " − " in basis:
            currency = "人民币" if note.group(3).startswith("亿元") else note.group(3).lstrip("亿")
            card = _card("归母净利润（TTM）",
                         _amount_yi(float(note.group(2).replace(",", "")), currency),
                         "最近四个季度合计：" + basis)
            return card, "pe"
        return None, None
    for fact_id, body in TTM_FACT.findall(html):
        text = re.sub(r"<[^>]+>", "", body)
        parsed = re.match(r"^(.*)（([^（）]*)）\s*(-?[\d,]+(?:\.\d+)?)\s*(\S*)$", text.split(" · 来源")[0])
        if not parsed:
            continue
        # 只认标明 TTM/滚动、且单一口径就是归母净利润的事实；「营收/净利/自由现金流」
        # 这类合并披露的数值不是净利润，套用会把营业收入当成利润。
        label = parsed.group(1)
        if not ("TTM" in label or "滚动" in label):
            continue
        if "净利润" not in label or "/" in label:
            continue
        if re.search(r"营收|收入|现金流|毛利|EBIT|资产|负债", label):
            continue
        unit = _scale(parsed.group(4))
        if not unit:
            continue
        mark = (f'<sup class="ev-mark"><a class="ev" href="#ev-F-{fact_id}" '
                f'title="查看证据：F:{fact_id}">F</a></sup>')
        period = parsed.group(2)
        label = "" if period in {"TTM", "滚动十二个月"} else f"（{period}）"
        card = _card("归母净利润（TTM）",
                     _amount(float(parsed.group(3).replace(",", "")) * unit[0], unit[1]),
                     f"最近四个季度合计{label}{mark}")
        return card, "fact"
    return None, None


TTM_CARD = re.compile(r'<div class="kpi"><dt>归母净利润（TTM）</dt>.*?</div>', re.S)


def drop_non_rolling_ttm(html: str) -> str:
    """最近一期就是年报时，TTM 与年报是同一个数，只保留一张年报卡。

    PE 注释里没有「上年年报 + 本期累计 − 上年同期累计」的算式，说明页面只是拿年报
    当年 TTM 用；再摆一张同值卡会让人误以为多了一个口径。
    """
    def keep(match: re.Match) -> str:
        note = re.search(r'kpi-note">(.*?)</dd>', match.group(0), re.S)
        text = re.sub(r"<[^>]+>", "", note.group(1) if note else "")
        rolling = " + " in text and " − " in text
        fiscal_only = "年报" in text or "年度归母净利" in text
        return "" if (fiscal_only and not rolling) else match.group(0)
    return TTM_CARD.sub(keep, html)


def patch(html: str) -> tuple[str, list[str]]:
    """幂等：已经存在的卡不再插一次，PE 注释也只改写一次。"""
    if KPI_OPEN not in html:
        return html, []
    html = drop_non_rolling_ttm(html)
    strip = re.search(r'<dl class="kpi-strip".*?</dl>', html, re.S).group(0)
    notes: list[str] = []
    ttm, ttm_source = ttm_card(html)
    cards = []
    if "归母净利润（年报）" not in strip:
        cards.append(fiscal_card(html))
    if "归母净利润（TTM）" not in strip:
        cards.append(ttm)
    cards = [card for card in cards if card]
    if ttm_source == "fact":
        notes.append("TTM 取自页面已披露的滚动事实")
    anchor = PE_CARD.search(html)
    if not cards:
        return html, []
    if anchor:
        new_head = PE_NOTE.sub(lambda m: m.group(1) + "总市值 ÷ 最近四个季度归母净利润" + m.group(5), anchor.group(0))
        block = new_head + "".join(cards)
        return html[:anchor.start()] + block + html[anchor.end():], notes
    # 没有 PE 卡（利润为负等）时，净利润放在指标条最前面。
    start = html.index(KPI_OPEN) + len(KPI_OPEN)
    return html[:start] + "".join(cards) + html[start:], notes


TARGETS = ("site/reports/*.html", "research/*/*/report.html")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--check", action="store_true", help="只比对，不写回")
    args = parser.parse_args()
    stats = {"两份": 0, "仅年报": 0, "仅TTM": 0, "跳过": []}
    for pattern in TARGETS:
        for path in sorted(args.root.glob(pattern)):
            html = path.read_text(encoding="utf-8")
            if KPI_OPEN not in html:
                continue
            new, notes = patch(html)
            if new == html:
                if "归母净利润（年报）" not in html and "归母净利润（TTM）" not in html:
                    stats["跳过"].append(str(path.relative_to(args.root)))
                continue
            if "归母净利润（年报）" in new and "归母净利润（TTM）" in new:
                stats["两份"] += 1
            elif "归母净利润（TTM）" in new:
                stats["仅TTM"] += 1
            else:
                stats["仅年报"] += 1
            if not args.check:
                path.write_text(new, encoding="utf-8")
    print(f"{'待补' if args.check else '已补'}：两份卡 {stats['两份']}，"
          f"仅年报 {stats['仅年报']}，仅 TTM {stats['仅TTM']}，跳过 {len(stats['跳过'])}")
    for item in stats["跳过"][:40]:
        print("  跳过（页面无可用净利润口径）：", item)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
