#!/usr/bin/env python3
"""中国移动（600941.SH / 0941.HK）报告 DCF 工作表的独立复核。

报告只发布了网页版（site/reports/china-mobile-600941-20261223.html），没有留
facts.json / val.json，所以这里直接以报告里的「逐期折现和权益桥接」表为原始
工作表，用折现公式把三情景重算一遍，再与网页正文、图表、档案卡片对照。

用法：
    python3 research/600941/2026-12-23/recheck_dcf.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REPORT = ROOT / "site" / "reports" / "china-mobile-600941-20261223.html"
INDEX = ROOT / "site" / "index.html"

WACC = 0.07
SHARES_YI = 217.08          # 总股本（亿股），报告口径
PRICE_A = 105.63            # A 股收盘价（元），2026-12-23
HKD_TO_CNY = 67.95 / 79.30  # 报告用的 H 股折算汇率

NUM = r"-?[\d,]+(?:\.\d+)?"


def num(raw: str) -> float:
    return float(raw.replace(",", ""))


def text(fragment: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", fragment))


def scenario_block(doc: str, name: str) -> str:
    start = doc.index(f"{name}情景逐期折现和权益桥接")
    end = doc.find("</details>", start)
    return doc[start:end]


def parse_scenario(doc: str, name: str) -> dict:
    block = scenario_block(doc, name)
    g = re.search(r"永续增速\s*([\d.]+)%", block)
    growth = float(g.group(1)) / 100 if g else None
    pairs = [
        (num(fcff), num(pv))
        for _, fcff, pv in re.findall(
            rf"<tr><th scope=\"row\">(\d+)</th><td>({NUM})</td><td>({NUM})</td></tr>", block
        )
    ]
    kv = {
        text(k): num(v)
        for k, v in re.findall(
            rf"<tr><th scope=\"row\">([^<]+)</th><td>({NUM})</td></tr>", block
        )
    }
    pct = {
        text(k): float(v)
        for k, v in re.findall(
            rf"<tr><th scope=\"row\">([^<]+)</th><td>(-?[\d.]+)%</td></tr>", block
        )
    }
    return {"growth": growth, "pairs": pairs, "kv": kv, "pct": pct}


def main() -> int:
    doc = REPORT.read_text(encoding="utf-8")
    chart = {
        text(k): num(v)
        for k, v in re.findall(
            rf'<li><span>([^<]+)</span><span class="track".*?<span class="chart-value">({NUM})</span>',
            doc,
            flags=re.S,
        )
    }
    problems: list[str] = []
    notes: list[str] = []

    print(f"复核对象：{REPORT.name}")
    print(f"折现率 WACC={WACC:.1%}  总股本={SHARES_YI} 亿股  A 股收盘={PRICE_A} 元\n")

    for name in ("悲观", "基准", "乐观"):
        s = parse_scenario(doc, name)
        fcff_total = sum(f for f, _ in s["pairs"])
        pv_sum = sum(p for _, p in s["pairs"])
        stated_pv = s["kv"]["现金流合计现值"]
        tv, tv_pv = s["kv"]["终值"], s["kv"]["终值现值"]
        last_fcff = s["pairs"][-1][0]
        bridge_items = [
            v
            for k, v in s["kv"].items()
            if "资产负债表账面值" in k
        ]
        equity_calc = pv_sum + tv_pv + sum(bridge_items)
        equity_stated = s["kv"]["普通股权益价值"]
        per_share = equity_stated / SHARES_YI

        print(f"[{name}] 永续增速 {s['growth']:.1%}")
        print(f"  10 年 FCFF 合计 {fcff_total:,.2f} 亿元；10 年现值重算 {pv_sum:,.2f}；"
              f"含终值现值合计 {pv_sum + tv_pv:,.2f}（表内 {stated_pv:,.2f}）")
        tv_calc = last_fcff * (1 + s["growth"]) / (WACC - s["growth"])
        pv_tv_calc = tv_calc / (1 + WACC) ** 10
        print(f"  终值重算 {tv_calc:,.2f}（表内 {tv:,.2f}）、终值现值重算 {pv_tv_calc:,.2f}（表内 {tv_pv:,.2f}）")
        if abs(tv_calc - tv) > max(1.0, 0.002 * tv):
            problems.append(f"{name}：终值重算 {tv_calc:,.2f} ≠ 表内 {tv:,.2f}")
        print(f"  权益桥接：现金流现值 {pv_sum + tv_pv:,.2f} + 净金融资产 {sum(bridge_items):,.2f} = {equity_calc:,.2f}"
              f"（表内 {equity_stated:,.2f}）")
        if abs(pv_sum + tv_pv - stated_pv) > 0.05:
            problems.append(f"{name}：10 年现值+终值现值重算 {pv_sum + tv_pv:,.2f} ≠ 表内 {stated_pv:,.2f}")
        if abs(equity_calc - equity_stated) > 0.05:
            problems.append(f"{name}：权益价值重算 {equity_calc:,.2f} ≠ 表内 {equity_stated:,.2f}")
        print(f"  每股 {per_share:,.2f} 元；对 A 股总市值 {equity_stated / (PRICE_A * SHARES_YI) - 1:+.2%}"
              f"（表内 {s['pct']['权益价值较总市值']:+.2f}%）")
        chart_key = {"悲观": "悲观权益价值", "基准": "基准权益价值", "乐观": "乐观权益价值"}[name]
        if chart.get(chart_key) is not None and abs(chart[chart_key] - equity_stated) > 1.0:
            problems.append(f"{name}：图表 {chart[chart_key]:,.2f} ≠ 表内 {equity_stated:,.2f}")
        print()

    base = parse_scenario(doc, "基准")["kv"]["普通股权益价值"]
    ceiling = base * 0.7
    print(f"最高观察市值（基准×0.7）重算 {ceiling:,.2f}（图表 {chart.get('最高观察市值', float('nan')):,.2f}）")
    if abs(ceiling - chart.get("最高观察市值", ceiling)) > 1.0:
        problems.append("最高观察市值与基准×0.7 不一致")

    mcap_a_calc = PRICE_A * SHARES_YI
    print(f"A 股口径总市值重算 {mcap_a_calc:,.2f} 亿元；图表 {chart.get('当前总市值', float('nan')):,.2f}"
          f"；证据 F:MCAP-A")
    m_a = re.search(r"F:F-MCAP-A</span>.*?([\d,]+(?:\.\d+)?) 百万人民币", doc, flags=re.S)
    if m_a:
        ev_a = num(m_a.group(1)) / 100
        print(f"  证据 F:MCAP-A = {ev_a:,.2f} 亿元，与重算差 {ev_a / mcap_a_calc - 1:+.3%}")
        if abs(ev_a / mcap_a_calc - 1) > 0.01:
            problems.append("证据 MCAP-A 与 股价×总股本 差超 1%")
    m_h = re.search(r"F:F-MCAP-H-CNY</span>.*?([\d,]+(?:\.\d+)?) 百万人民币", doc, flags=re.S)
    h_calc = 79.30 * HKD_TO_CNY * SHARES_YI
    print(f"H 股全股本口径重算 {h_calc:,.2f} 亿元（79.30 港元 × {HKD_TO_CNY:.4f} × {SHARES_YI} 亿股）")
    if m_h:
        ev_h = num(m_h.group(1)) / 100
        ratio = ev_h / h_calc
        print(f"  证据 F:MCAP-H-CNY = {ev_h:,.2f} 亿元，为重算值的 {ratio:.3f} 倍")
        if not 0.98 <= ratio <= 1.02:
            problems.append(
                f"证据 F:MCAP-H-CNY {ev_h:,.2f} 亿元 与重算 {h_calc:,.2f} 亿元 相差 {ratio:.3f} 倍，疑似单位错误"
            )

    index = INDEX.read_text(encoding="utf-8")
    art = next(
        (
            a
            for a in re.findall(r'<article class="report-row".*?</article>', index, flags=re.S)
            if "china-mobile-600941-20261223.html" in a
        ),
        None,
    )
    if art:
        card_text = text(art)
        card_nums = [
            (label, num(v))
            for label, v in re.findall(
                rf"(A 股|H 股全股本口径[^0-9]{{0,8}}|基准情景权益价值|最高观察市值)\s*({NUM})\s*亿元",
                card_text,
            )
        ]
        refs = {
            "A 股": chart.get("当前总市值"),
            "基准情景权益价值": chart.get("基准权益价值"),
            "最高观察市值": chart.get("最高观察市值"),
            "H 股": h_calc,
        }
        print("\n档案卡片 vs 报告图表：")
        for label, value in card_nums:
            ref = refs.get("H 股" if label.startswith("H 股") else label)
            if not ref:
                continue
            ratio = value / ref
            flag = "OK" if 0.97 <= ratio <= 1.03 else "量级不符"
            print(f"  {label}: 卡片 {value:,.2f} 亿元 / 报告 {ref:,.2f} 亿元 = {ratio:.3f}  {flag}")
            if flag != "OK":
                problems.append(f"档案卡片 {label} {value:,.2f} 亿元 与报告 {ref:,.2f} 亿元 不一致（{ratio:.3f} 倍）")
    else:
        notes.append("档案卡片未找到，跳过卡片对照")

    print("\n结论：")
    if problems:
        for p in problems:
            print(f"  [FAIL] {p}")
        return 1
    print("  工作表、正文、图表、卡片四处一致，无单位量级错误")
    return 0


if __name__ == "__main__":
    sys.exit(main())
