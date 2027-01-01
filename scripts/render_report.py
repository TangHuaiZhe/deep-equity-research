#!/usr/bin/env python3
"""Build an offline HTML report from validated Markdown and its structured fact pack."""

from __future__ import annotations

import argparse
import re
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from tempfile import NamedTemporaryFile

from research_core import (
    AMOUNT_SCALES, FINANCIAL_CALCULATIONS, RESEARCH_SCOPE, REQUIRED_TREND_METRICS,
    format_result, governance_screen, load_json, validate_report,
)
from valuation import (
    SCENARIOS,
    VERDICTS,
    PriceAssessment,
    amount_scale,
    assess_price,
    reverse_terminal_cash_flow,
    sensitivity_grid,
)

ASSETS = Path(__file__).resolve().parents[1] / "assets"
# 单篇报告常以单文件形式线下传阅，返回清单使用线上档案的绝对地址，保证离线打开时按钮仍可点。
ARCHIVE_URL = "https://tanghuaizhe.github.io/deep-equity-research/"
METRICS = dict(zip(REQUIRED_TREND_METRICS, (
    "营收", "毛利率", "净利率", "净资产收益率", "资产负债率", "扣非或当地可比利润",
    "经营活动现金流", "投资活动现金流", "筹资活动现金流",
)))
METRICS["net_profit_parent"] = "归母净利润"
METRICS["revenue_yoy"] = "营收同比"
METRICS["adjusted_net_profit_yoy"] = "扣非或当地可比利润同比"
CURRENCIES = {"CNY": "人民币", "HKD": "港元", "USD": "美元", "EUR": "欧元", "GBP": "英镑", "JPY": "日元"}
SECURITY_LABELS = {"ordinary": "普通股", "common": "普通股", "A_share": "A 股", "ADR": "美国存托凭证（ADR）"}
UNIT_LABELS = {"unit": "", "thousand": "千", "million": "百万", "billion": "十亿",
               "wan": "万", "yi": "亿", "100million": "亿"}
GOVERNANCE = {
    "exclude": "投资结论：不考虑",
    "not_triggered": "增减持筛选：未触发不考虑规则",
    "undetermined": "增减持筛选无法判断",
}


def _number(value: float) -> str:
    if value == 0:
        return "0"
    text = f"{value:,.2f}".rstrip("0").rstrip(".")
    return text if text not in {"0", "-0"} else f"{value:.5g}"


def _percent(value: float) -> str:
    return f"{_number(value * 100)}%"


def _unit_label(unit: str) -> str:
    currency, _, scale = unit.partition("_")
    label = CURRENCIES.get(currency)
    if not label or (scale or "unit") not in UNIT_LABELS:
        return unit
    return f"{UNIT_LABELS[scale or 'unit']}{label}"


AMOUNT_SCALE = 100_000_000.0


def _billions(value: float) -> str:
    return _number(value / AMOUNT_SCALE)


def _billion_label(currency: str) -> str:
    label = _unit_label(currency)
    return "亿元" if label == "人民币" else f"亿{label}"


def _fiscal_label(period: str) -> str:
    return f"{period[2:]} 财年" if period.startswith("FY") else period

def _cell(label: str, value: str) -> str:
    return f"<tr><th scope=\"row\">{escape(label)}</th><td>{escape(value)}</td></tr>"


def _bar_chart(title: str, unit: str, rows: list[tuple[str, float]], caption: str,
               decimals: int | None = None) -> str:
    def fmt(value: float) -> str:
        return f"{value:.{decimals}f}" if decimals is not None else _number(value)

    low = min(0.0, *(value for _, value in rows))
    high = max(0.0, *(value for _, value in rows))
    span = high - low or 1
    baseline = -low / span * 100
    bars = []
    for label, value in rows:
        end = (value - low) / span * 100
        left, width = min(baseline, end), abs(end - baseline)
        reference = {"当前总市值": "price", "最高观察市值": "ceiling"}.get(label, "scenario")
        bars.append(
            f'<li><span>{escape(label)}</span>'
            f'<span class="track" aria-hidden="true" style="--zero:{baseline:.6f}%">'
            f'<span class="bar" data-reference="{reference}" '
            f'style="--left:{left:.6f}%;--width:{width:.6f}%"></span></span>'
            f'<span class="chart-value">{escape(fmt(value))}</span></li>'
        )
    return (
        f'<figure class="data-chart"><figcaption><strong>{escape(title)}</strong>'
        f'<span class="chart-unit">{escape(unit)}</span></figcaption>'
        '<ul class="bars">' + "".join(bars) + '</ul>'
        f'<div class="chart-scale" aria-hidden="true"><span>'
        f'<small>{fmt(low)}</small><small>{fmt(high)}</small></span></div>'
        f'<p class="chart-source">{escape(caption)}</p></figure>'
    )


def _governance(pack: dict) -> str:
    outcome, records = governance_screen(pack)
    coverage = pack["insider_coverage"]
    heading = f'<p class="verdict"><strong>{GOVERNANCE[outcome]}</strong></p>'
    if records:
        evidence = "".join(
            f"<li>{escape(item['person'])}，{escape(item['executed_at'])}，"
            f"{item['shares']:,} 股。 {escape(' '.join('[S:' + ref + ']' for ref in item['source_ids']))}</li>"
            for item in records
        )
        return heading + f"<ul>{evidence}</ul>"
    detail = coverage.get("limitation") if outcome == "undetermined" else coverage.get("no_records_statement")
    return heading + (f"<p>{escape(detail)}</p>" if detail else "")


CASH_UNITS = {"CNY": "元", "HKD": "港元", "USD": "美元"}


def _readable_time(value: str | None) -> str:
    """把 2026-12-10T20:30:00+08:00 这类时点改成便于阅读的中文写法。"""
    if not value:
        return "未取得"
    text = str(value).strip()
    try:
        import datetime as _dt

        parsed = _dt.datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return text
    out = f"{parsed.year}年{parsed.month}月{parsed.day}日"
    if parsed.hour or parsed.minute:
        out += f" {parsed.hour:02d}:{parsed.minute:02d}"
    offset = parsed.utcoffset()
    if offset is not None:
        minutes = int(offset.total_seconds() // 60)
        sign = "+" if minutes >= 0 else "-"
        hours, mins = divmod(abs(minutes), 60)
        out += f"（UTC{sign}{hours}" + (f":{mins:02d}" if mins else "") + "）"
    return out


def _quote_fields(pack: dict, assessment: PriceAssessment) -> list[tuple[str, str]]:
    """按市场列出当前股价；A/H 两地上市时逐项给出。"""
    quote = pack.get("quote") or {}
    markets = quote.get("markets") or []
    if markets:
        parts = []
        for item in markets:
            price = item.get("price")
            if price is None:
                continue
            unit = CASH_UNITS.get(str(item.get("currency") or "").upper(), "")
            label = str(item.get("label") or "").strip()
            parts.append(f"{label} {_number(price)} {unit}".strip())
        if parts:
            fields = [("当前股价（收盘）", " · ".join(parts))]
            caps = _market_caps(pack)
            if caps and assessment.market_cap:
                unit = _billion_label(assessment.currency or "")
                listed = " · ".join(
                    f'{row["label"].split()[0]} 口径 {_billions(row["cap"])} {unit}' for row in caps
                )
                fields.append(("全股本市值（各市场价 × 总股本）", listed))
            return fields
    price = quote.get("price")
    if price is None:
        return []
    unit = CASH_UNITS.get(str(quote.get("currency") or assessment.currency or "").upper(), "")
    return [("当前股价（收盘）", f"{_number(price)} {unit}".strip())]


def _market_caps(pack: dict) -> list[dict]:
    """各地上市股份按本地报价乘总股本折算为报告币种的全股本市值。"""
    quote = pack.get("quote") or {}
    total = quote.get("total_shares")
    markets = quote.get("markets") or []
    if not isinstance(total, (int, float)) or total <= 0 or len(markets) < 2:
        return []
    rows = []
    for item in markets:
        price = item.get("price")
        if not isinstance(price, (int, float)) or price <= 0:
            continue
        fx = item.get("fx_to_report")
        if not isinstance(fx, (int, float)) or fx <= 0:
            fx = 1.0
        rows.append({
            "label": str(item.get("label") or "").strip(),
            "price": price,
            "unit": CASH_UNITS.get(str(item.get("currency") or "").upper(), ""),
            "cap": total * price * fx,
            "shares": item.get("shares"),
        })
    return rows


def _combined_market_cap(pack: dict, caps: list[dict]) -> float | None:
    total = (pack.get("quote") or {}).get("total_shares")
    shares = [item["shares"] for item in caps]
    if (len(shares) < 2 or any(type(value) is not int or value <= 0 for value in shares)
            or sum(shares) != total):
        return None
    return sum(item["cap"] * item["shares"] / total for item in caps)


PERIOD_PATTERN = re.compile(r"^(FY|Q1|H1|9M|Q3)(\d{4})$")
REVERSED_PERIOD = re.compile(r"^(\d{4})(FY|Q1|H1|9M|Q3)$")
YTD_PERIOD = re.compile(r"^(\d{4})(?:Q1-Q3|YTD|前三季|三季报)$")
DATED_PERIOD = re.compile(r"^(\d{4})-(\d{2})-\d{2}$")
MONTH_TO_KIND = {"03": "Q1", "06": "H1", "09": "9M", "12": "FY"}


def _normalize_period(value) -> str:
    """事实包里的期间写法很杂（Q32026、2026Q3、2026Q1-Q3、2026-09-30），统一成 Q32026 供解析。"""
    text = str(value or "").strip()
    match = REVERSED_PERIOD.match(text)
    if match:
        return f"{match.group(2)}{match.group(1)}"
    match = YTD_PERIOD.match(text)
    if match:
        return f"9M{match.group(1)}"
    match = DATED_PERIOD.match(text)
    if match:
        kind = MONTH_TO_KIND.get(match.group(2))
        if kind:
            return f"{kind}{match.group(1)}"
    return text
PERIOD_LABELS = {"FY": "年报", "9M": "前三季", "H1": "中报", "Q1": "一季报", "Q3": "三季报"}
SCALE_FACTORS = {"unit": 1.0, "thousand": 1e3, "million": 1e6, "billion": 1e9,
                 "wan": 1e4, "yi": 1e8, "100million": 1e8}


def _fact_scale(pack: dict) -> float:
    unit = str(pack["research"].get("unit") or "")
    return SCALE_FACTORS.get(unit.partition("_")[2] or "unit", 1.0)


def _scale_of(fact: dict, default: float) -> float:
    """同一事实包里不同事实可能用 yi/million 等不同单位，按事实自身单位取换算系数。"""
    unit = str(fact.get("unit") or "")
    if not unit:
        return default
    suffix = unit.partition("_")[2] if "_" in unit else unit
    factor = SCALE_FACTORS.get(suffix)
    return factor if factor is not None else default


def _metrics_index(pack: dict) -> dict[str, list[dict]]:
    index: dict[str, list[dict]] = {}
    for fact in pack.get("facts") or []:
        metric = fact.get("metric")
        ident = str(fact.get("id") or "")
        if "PEER" in ident.upper():
            continue  # 可比公司事实不能污染目标公司的顶部指标
        if metric and fact.get("value") is not None:
            fact = dict(fact)
            fact["period"] = _normalize_period(fact.get("period"))
            index.setdefault(metric, []).append(fact)
    for items in index.values():
        items.sort(key=lambda item: (item.get("data_date") or "", item.get("period") or ""))
    return index


def _latest_fact(index: dict[str, list[dict]], metric: str, *, fiscal_only: bool = False) -> dict | None:
    items = index.get(metric) or []
    if fiscal_only:
        items = [item for item in items if str(item.get("period") or "").startswith("FY")]
    return items[-1] if items else None


def _fact_period(fact: dict) -> str:
    match = PERIOD_PATTERN.match(str(fact.get("period") or ""))
    if not match:
        return str(fact.get("period") or "")
    return f"{match.group(2)} {PERIOD_LABELS[match.group(1)]}"


def _profit_items(index: dict[str, list[dict]]) -> list[dict]:
    """归母净利润的累计口径事实，按期间从早到晚排好；单季推算值不参与滚动。"""
    # 同一期间可能同时登记累计值与「单季」推算值；TTM 只能用累计口径，否则会把单季当累计相减。
    items = [
        item for item in (index.get("net_profit_parent") or [])
        if not (
            ("单季" in str(item.get("label") or "") and "累计" not in str(item.get("label") or ""))
            or "-SQ-" in str(item.get("id") or "")
        )
    ]
    # 事实包里的条目不一定按期间排序，须按期间本身取最新一期。
    order = {"Q1": 1, "H1": 2, "Q3": 3, "9M": 3, "FY": 5}

    def _period_order(item: dict) -> tuple[int, int]:
        match = PERIOD_PATTERN.match(str(item.get("period") or ""))
        if not match:
            return (0, 0)
        return (int(match.group(2)), order.get(match.group(1), 0))

    items.sort(key=_period_order)
    return items


def _ttm_profit(index: dict[str, list[dict]], default: float = 1.0) -> tuple[float | None, str]:
    """按最近一期财报滚动近十二个月归母净利润：FY + 本期累计 − 上年同期累计。"""
    empty = (None, "")
    items = _profit_items(index)
    latest = items[-1] if items else None
    if not latest:
        return empty
    match = PERIOD_PATTERN.match(str(latest.get("period") or ""))
    if not match:
        return empty
    kind, year = match.group(1), match.group(2)
    if kind == "FY":
        return (latest["value"] * _scale_of(latest, default),
                f"{_fact_period(latest)}{_evidence_tags([latest['id']])}")
    by_period = {item.get("period"): item for item in items}
    fiscal = by_period.get(f"FY{int(year) - 1}")
    prior = by_period.get(f"{kind}{int(year) - 1}")
    if not fiscal or not prior:
        latest_fy = max((item for item in items
                         if str(item.get("period") or "").startswith("FY")),
                        key=lambda item: item["period"], default=None)
        if latest_fy:
            return latest_fy["value"] * _scale_of(latest_fy, default), (
                f"{_fact_period(latest_fy)}年度归母净利{_evidence_tags([latest_fy['id']])}"
            )
        return empty
    value = (fiscal["value"] * _scale_of(fiscal, default)
             + latest["value"] * _scale_of(latest, default)
             - prior["value"] * _scale_of(prior, default))
    basis = (
        f"FY{int(year) - 1}{_evidence_tags([fiscal['id']])} + "
        f"{_fact_period(latest)}{_evidence_tags([latest['id']])} − "
        f"{_fact_period(prior)}{_evidence_tags([prior['id']])}"
    )
    return value, basis


def _evidence_tags(ids: list[str]) -> str:
    """顶部指标用上标单字母标注证据，避免长编号挤占指标区。"""
    return "".join(
        f'<sup class="ev-mark"><a class="ev" href="#ev-F-{ident}" '
        f'title="查看证据：F:{ident}">F</a></sup>'
        for ident in ids
    )


def _cross_check_multiple(index: dict, metric: str, computed: float, label: str) -> None:
    """复算倍数须与事实包登记的同一倍数吻合：偏差过大通常意味着金额单位或滚动期间错位。"""
    fact = _latest_fact(index, metric)
    if not fact or fact.get("value") in (None, 0):
        return
    reported = float(fact["value"])
    if reported > 0 and abs(computed / reported - 1) > 0.3:
        raise ValueError(
            f"{label} 复算为 {computed:.2f} 倍，与事实包登记的 {reported:.2f} 倍相差超过 30%："
            "请核对金额单位是否为币种基本单位，以及滚动期间是否缺少上年同期"
        )


def _roe_basis(fact: dict) -> str:
    """口径以披露字段或实际计算公式为准。"""
    formula = (fact.get("calculation") or {}).get("formula")
    if fact.get("status") == "calculated":
        if formula == FINANCIAL_CALCULATIONS["roe"][2]:
            return "期初期末平均归母权益"
        return "按底稿计算"
    if fact.get("source_field") == "ROEJQ" or "加权平均" in str(fact.get("label")):
        return "加权平均"
    return "披露口径"


def _kpi_strip(pack: dict, assessment: PriceAssessment) -> str:
    """报告顶部一眼指标：估值、回报、毛利与杠杆，各带期间与证据。"""
    index = _metrics_index(pack)
    scale = _fact_scale(pack)
    cap = assessment.market_cap
    currency = assessment.currency or pack["research"]["currency"]
    amount = _billion_label(currency)
    cards: list[tuple[str, str, str]] = []

    ttm, basis = _ttm_profit(index, scale)
    if cap and ttm and ttm > 0:
        pe = cap / ttm
        _cross_check_multiple(index, "pe_ttm", pe, "PE（TTM）")
        cards.append(("PE（TTM）", f"{pe:,.1f} 倍", "总市值 ÷ 最近四个季度归母净利润"))

    # 净利规模与倍数并列：年报口径说明存量盈利能力，TTM 口径对应 PE 的分母。
    fiscal = next((item for item in reversed(_profit_items(index))
                   if str(item.get("period") or "").startswith("FY")), None)
    if fiscal:
        fiscal_value = fiscal["value"] * _scale_of(fiscal, scale)
        cards.append((
            "归母净利润（年报）",
            f"{_billions(fiscal_value)} {amount}",
            f"最近一次年度报告（{_fact_period(fiscal)}）{_evidence_tags([fiscal['id']])}",
        ))
    rolling = bool(ttm) and " + " in basis and " − " in basis
    if rolling:
        cards.append((
            "归母净利润（TTM）",
            f"{_billions(ttm)} {amount}",
            f"最近四个季度合计：{basis}",
        ))
    elif ttm and not fiscal:
        cards.append(("归母净利润（TTM）", f"{_billions(ttm)} {amount}", basis))

    equity = _latest_fact(index, "equity_parent")
    equity_note = "归母净资产"
    equity_basis = None
    if equity:
        equity_basis = equity.get("data_date") or _fact_period(equity)
    else:
        assets = _latest_fact(index, "total_assets")
        debts = _latest_fact(index, "total_liabilities")
        if assets and debts and str(assets.get("period")) == str(debts.get("period")):
            equity = {
                "id": assets["id"],
                "value": assets["value"] - debts["value"],
                "unit": assets.get("unit") or debts.get("unit"),
                "data_date": assets.get("data_date"),
                "period": assets.get("period"),
            }
            equity_note = "全部股东权益（总资产−总负债，含少数股东）"
            equity_basis = _fact_period(assets)
    if cap and equity:
        equity_value = equity["value"] * _scale_of(equity, scale)
        pb = cap / equity_value
        _cross_check_multiple(index, "pb", pb, "PB")
        cards.append((
            "PB",
            f"{pb:,.1f} 倍",
            f"{equity_basis} {equity_note}"
            f" {_billions(equity_value)} {amount}"
            f"{_evidence_tags([equity['id']])}",
        ))

    roe = _latest_fact(index, "roe", fiscal_only=True)
    if roe:
        cards.append((
            "ROE",
            _percent(roe["value"]),
            f"{_fact_period(roe)} · {_roe_basis(roe)}{_evidence_tags([roe['id']])}",
        ))

    margin = _latest_fact(index, "gross_margin", fiscal_only=True)
    if margin:
        note = f"{_fact_period(margin)}{_evidence_tags([margin['id']])}"
        interim = _latest_fact(index, "gross_margin")
        if interim and interim is not margin:
            note += (f"；{_fact_period(interim)} {_percent(interim['value'])}"
                     f"{_evidence_tags([interim['id']])}")
        cards.append(("毛利率", _percent(margin["value"]), note))

    leverage = _latest_fact(index, "debt_to_assets")
    if leverage:
        cards.append((
            "资产负债率",
            _percent(leverage["value"]),
            f"{leverage.get('data_date') or _fact_period(leverage)} 合并口径"
            f"{_evidence_tags([leverage['id']])}",
        ))

    if not cards:
        return ""
    cells = "".join(
        f'<div class="kpi"><dt>{escape(label)}</dt>'
        f'<dd class="kpi-value">{escape(value)}</dd>'
        f'<dd class="kpi-note">{note}</dd></div>'
        for label, value, note in cards
    )
    return f'<dl class="kpi-strip" aria-label="关键指标">{cells}</dl>'


def _scope(pack: dict, assessment: PriceAssessment) -> str:
    research = pack["research"]
    share_class = research.get("security_class") or "股份类别未核验"
    market_cap = ("未取得" if assessment.market_cap is None
                  else f"{_billions(assessment.market_cap)} {_billion_label(assessment.currency or '')}")
    fields = (
        ("研究日期", _readable_time(research.get("as_of_time") or research["as_of_date"])),
        ("证券", f'{research["ticker"]} · {research["exchange"]} · {SECURITY_LABELS.get(share_class, share_class)}'),
        ("最新财报期间", research.get("financials_through") or "未取得"),
        ("财务报告币种", _unit_label(research["currency"])),
    )
    price_fields = _quote_fields(pack, assessment)
    fields += (
        ("行情时点", _readable_time(assessment.quote_at)),
        ("当前总市值（主比较口径）" if _market_caps(pack)
         else "当前总市值（按报价合计）", market_cap),
    )
    terms = "".join(f"<div><dt>{label}</dt><dd>{escape(value)}</dd></div>" for label, value in fields)
    if price_fields:
        wide = "".join(
            f'<div class="scope-price"><dt>{label}</dt><dd>{escape(value)}</dd></div>'
            for label, value in price_fields
        )
        terms = terms + wide
    return f'{_kpi_strip(pack, assessment)}<dl class="report-scope" aria-label="研究口径">{terms}</dl>'


def _discount_details(key: str, assessment: PriceAssessment, valuation: dict, currency: str) -> str:
    scenario = valuation["scenarios"][key]
    result = assessment.scenarios[key]
    scale = amount_scale(valuation, valuation.get("currency") or assessment.currency or "CNY")
    rows = "".join(
        f'<tr><th scope="row">{years:.10g}</th><td>{_billions(cash_flow)}</td><td>{_billions(present)}</td></tr>'
        for years, cash_flow, present in result.periods
    )
    terminal = scenario["terminal"]
    if terminal["type"] == "perpetuity":
        info = (f'永续增速 {_percent(terminal["growth_rate"])}，'
                f'首期现金流 {_billions(terminal["next_cash_flow"] * scale)} {currency}')
    else:
        info = "现值来自各预测期现金流，清算或复原现金流已列入预测期"
    bridge = [
        _cell("终值", _billions(result.terminal_value)),
        _cell("终值现值", _billions(result.terminal_present_value)),
        _cell("现金流合计现值", _billions(result.operating_present_value)),
    ]
    if result.operating_present_value > 0:
        bridge.append(_cell("终值现值占比", _percent(result.terminal_present_value / result.operating_present_value)))
    for item in scenario["equity_adjustments"]:
        bridge.append(_cell(item["name"] + "（" + item["basis"] + "）", _billions(item["amount"] * scale)))
    bridge.append(_cell("普通股权益价值", _billions(result.equity_value)))
    change = assessment.change(key)
    if change is not None:
        bridge.append(_cell("权益价值较总市值", _percent(change)))
    return (
        f'<details><summary>{SCENARIOS[key]}情景逐期折现和权益桥接</summary><p>{info}。</p>'
        '<div class="table-scroll" tabindex="0"><table><thead><tr><th scope="col">折现年数</th>'
        f'<th scope="col">自由现金流（{currency}）</th><th scope="col">现金流现值（{currency}）</th>'
        f'</tr></thead><tbody>{rows}</tbody></table></div>'
        f'<div class="table-scroll" tabindex="0"><table><tbody>{"".join(bridge)}</tbody></table></div></details>'
    )

def _market_table(pack: dict, assessment: PriceAssessment) -> str:
    """多地上市时并列三种市值口径，避免用合计市值判断两地各自的贵贱。"""
    caps = _market_caps(pack)
    benchmark = assessment.values.get(assessment.benchmark) if assessment.benchmark else None
    if not caps or not benchmark:
        return ""
    unit = _billion_label(assessment.currency or "")
    ceiling = assessment.ceiling

    def row(label: str, price: str, cap: float) -> str:
        change = cap / benchmark - 1
        cells = [f'<td>{price}</td>', f'<td>{_billions(cap)}</td>', f'<td>{_percent(change)}</td>']
        cells.append(f'<td>{_percent(cap / ceiling - 1)}</td>' if ceiling else "<td>不适用</td>")
        return f'<tr><th scope="row">{escape(label)}</th>{"".join(cells)}</tr>'

    rows = []
    combined = _combined_market_cap(pack, caps)
    if combined is not None:
        rows.append(
            '<tr><th scope="row">按报价合计</th>'
            f'<td>—</td><td>{_billions(combined)}</td><td>—</td><td>—</td></tr>'
        )
    for item in caps:
        rows.append(row(item["label"], f'{_number(item["price"])} {item["unit"]}'.strip(), item["cap"]))
    table = ('<div class="table-scroll" tabindex="0"><table><thead><tr><th scope="col">市值口径</th>'
             f'<th scope="col">每股价格</th><th scope="col">全股本市值（{unit}）</th>'
             '<th scope="col">市值较基准权益价值</th><th scope="col">市值较最高观察市值</th>'
             f'</tr></thead><tbody>{"".join(rows)}</tbody></table></div>')
    note = ('<p>三种口径对应不同问题：按报价合计是今天买下全部股份的即时成本，'
            'A、H 两行是同一份现金流在两个市场的定价。判断贵贱用你实际能买的那一边；'
            '混合口径只用于并购或整体收购。两列均为市值除以对应价值减一，正数表示市值高于该价值。</p>')
    return note + table


def _operating_tables(pack: dict) -> str:
    from operating_model import LABELS, compile_model

    if "operating_model" not in pack:
        return ""
    _, report = compile_model(pack)
    v, model = pack["valuation"], pack["operating_model"]
    unit = escape(_unit_label(v["unit"]))
    profit = "经营利润" if v["method"] == "fcff" else "归母净利润"
    amounts = {"revenue": "收入", "margin": "利润率", "profit": profit,
               "after_tax": "税后经营利润", "da": "折旧摊销", "capex": "资本开支",
               "working_capital_change": "营运资本增加", "net_borrowing": "净借款",
               "retention": "必要留存", "cash_flow": "全年自由现金流"}

    def table(headers, rows):
        head = "".join(f"<th>{escape(h)}</th>" for h in headers)
        body = "".join("<tr>" + "".join(f"<td>{escape(value)}</td>" for value in row)
                       + "</tr>" for row in rows)
        return (f'<div class="table-scroll" tabindex="0"><table><thead><tr>{head}</tr></thead>'
                f'<tbody>{body}</tbody></table></div>')

    lines = [f'<p><strong>商业判断对基准估值的影响</strong>（金额单位为{unit}）。'
             '每项单独替换假设，影响不可直接相加。</p>']
    impacts = []
    for case in report["impacts"]:
        watch = case["watch"]
        fmt = _percent if watch == "margin" else _number
        direction = "低于" if case["breach"] == "below" else "高于"
        inputs = "、".join(f"{LABELS[key]}改为" + " / ".join(map(_percent, values))
                          for key, values in case["changes"].items())
        refs = " ".join(f"[F:{ref}]" for ref in case["fact_ids"])
        impacts.append([case["id"] + " " + case["claim"] + " " + refs,
                        inputs + "。" + case["basis"],
                        " / ".join(map(_number, case["cash_deltas"])),
                        _number(case["equity_delta"]), _number(case["stressed_value"]),
                        f'{case["period_end"]} {amounts[watch]}{direction}{fmt(case["threshold"])}。'
                        f'{case["review_on"]} 核对，{case["action"]}'])
    lines.append(table(["判断", "替代假设及依据", "逐期现金流变化", "权益价值变化",
                        "变化后权益价值", "证伪与复核"], impacts))
    lines.append(f'<details><summary>经营预测与现金流推导（{unit}）</summary>'
                 f'<p>基期收入与利润 {_evidence_tags([model["revenue_id"], model["profit_id"]])}。'
                 f'{escape(model["timing_basis"])}。{escape(model["bridge_basis"])}</p>')
    for key, title in SCENARIOS.items():
        scenario = v["scenarios"][key]
        inputs = [k for k in LABELS if k in scenario["forecast"][0]["drivers"]]
        outputs = ["revenue", "margin", "profit"]
        if model.get("regulated"):
            outputs.append("retention")
        else:
            if v["method"] == "fcff":
                outputs.append("after_tax")
            outputs += ["da", "capex", "working_capital_change"]
            if v["method"] == "fcfe":
                outputs.append("net_borrowing")
        outputs.append("cash_flow")
        rows = []
        for row, period in zip(report["paths"][key], scenario["forecast"]):
            rows.append([row["period_end"]] + [_percent(period["drivers"][k]) for k in inputs]
                        + [(_percent if k == "margin" else _number)(row[k]) for k in outputs]
                        + [_percent(period.get("remaining", 1))])
        lines.append(f'<p><strong>{title}</strong>　{escape(scenario["basis"])}</p>')
        if "roll_forward" in scenario:
            roll = scenario["roll_forward"]
            lines.append(f'<p>未披露过渡财年 {escape(roll["period_end"])}，'
                         f'收入增长 {_percent(roll["revenue_growth"])}，'
                         f'利润率变化 {_number(roll["margin_change"] * 100)} 个百分点。'
                         f'{escape(roll["basis"])}，不重复折现过去现金流。</p>')
        lines.append(table(["财年末"] + [LABELS[k] for k in inputs] +
                           [amounts[k] for k in outputs] + ["剩余计入比例"], rows))
        terminal = scenario["terminal"]
        if terminal["type"] == "perpetuity":
            lines.append(f'<p>稳态增量资本回报 {_percent(terminal["incremental_return"])}，'
                         f'再投资率 {_percent(terminal["growth_rate"] / terminal["incremental_return"])}。'
                         f'{escape(terminal["basis"])}</p>')
    return "".join(lines) + "</details>"


def _valuation(assessment: PriceAssessment, pack: dict) -> str:
    if not assessment.values:
        rows = "".join(
            f'<li>{escape(w["claim"])}。{escape(w["period_end"])} {escape(w["metric"])}'
            f'{"低于" if w["breach"] == "below" else "高于"}{_number(w["threshold"])} '
            f'{escape(_unit_label(pack["research"]["currency"]))}，'
            f'{escape(w["review_on"])} 核验，{escape(w["action"])}</li>'
            for w in pack.get("watchlist", []))
        return "<p>自由现金流估值缺失，暂不输出数值。</p>" + (f"<ul>{rows}</ul>" if rows else "")
    currency = _billion_label(assessment.currency or "")
    valuation = pack["valuation"]
    method = {"fcff": "企业自由现金流折现", "fcfe": "股权自由现金流折现"}[valuation["method"]]
    rows = "".join(
        f'<tr><th scope="row">{label}</th>'
        f'<td>{_percent(valuation["scenarios"][key]["discount_rate"])}</td>'
        f'<td>{_billions(assessment.values[key])}</td></tr>'
        for key, label in SCENARIOS.items()
    )
    basis = escape(valuation["margin_basis"])
    details = "".join(_discount_details(key, assessment, valuation, currency) for key in SCENARIOS)
    market_table = _market_table(pack, assessment)
    return (
        f'<p>{method}。估值基准日 {assessment.valuation_date}。</p>'
        '<div class="table-scroll" tabindex="0"><table><thead><tr>'
        f'<th scope="col">情景</th><th scope="col">折现率</th>'
        f'<th scope="col">权益价值（{currency}）</th></tr></thead><tbody>{rows}</tbody></table></div>'
        f'<p>安全边际采用{SCENARIOS[assessment.benchmark]}情景，要求折价 '
        f'{_percent(assessment.discount)}。{basis}</p>{market_table}{_operating_tables(pack)}{details}'
    )


def _sensitivity_table(pack: dict) -> str:
    try:
        grid = sensitivity_grid(pack)
    except (ValueError, KeyError, TypeError) as error:
        return f"<p>敏感性表无法由估值模型生成：{escape(str(error))}</p>"

    unit = _billion_label(grid["currency"])
    growth_headers = [
        "不适用" if growth is None else _percent(growth)
        for growth in grid["growths"]
    ]
    head = "".join(f"<th scope=\"col\">{escape(label)}</th>" for label in growth_headers)
    body_rows = []
    for rate, values in zip(grid["rates"], grid["values"]):
        cells = "".join(f"<td>{_billions(value)}</td>" for value in values)
        body_rows.append(
            f"<tr><th scope=\"row\">折现率 {_percent(rate)}</th>{cells}</tr>"
        )
    return (
        '<div class="table-scroll" tabindex="0"><table><thead><tr>'
        f'<th scope="col">折现率＼永续增速</th>{head}</tr></thead>'
        f'<tbody>{"".join(body_rows)}</tbody></table></div>'
        f'<p class="chart-source">单位：{unit}；由 valuation 同一组现金流、终值参数和权益调整重算。</p>'
    )


def _reverse_dcf(pack: dict, assessment: PriceAssessment) -> str:
    try:
        result = reverse_terminal_cash_flow(pack, assessment)
    except (ValueError, KeyError, TypeError) as error:
        return f"<p>反向 DCF 暂无法由估值模型生成：{escape(str(error))}</p>"

    unit = _billion_label(result["currency"])
    target = _billions(result["target_equity"])
    cash = result["required_next_cash_flow"]
    if cash <= 0:
        return (
            f"<p>反向 DCF：目标权益价值 {target} {unit} 可由显性期现金流现值和权益调整覆盖，"
            "不需要正的永续终值现金流。</p>"
        )
    return (
        f"<p>反向 DCF：在折现率 {_percent(result['rate'])}、"
        f"永续增速 {_percent(result['growth'])} 下，目标权益价值 {target} {unit} "
        f"对应终值后首期自由现金流约 <strong>{_billions(cash)}</strong> {unit}。"
        "该值由当前市值、显性期现金流和权益调整反推。</p>"
    )


def _price(pack: dict, assessment: PriceAssessment) -> str:
    verdict = VERDICTS[assessment.verdict]
    outcome, _ = governance_screen(pack)
    content = f'<p class="verdict"><strong>价格判断：{verdict}</strong></p><p>{escape(assessment.reason)}</p>'
    if outcome in {"exclude", "undetermined"}:
        content += f'<p><strong>{GOVERNANCE[outcome]}</strong></p>'
    market_cap, currency = assessment.market_cap, assessment.currency
    rows = []
    if market_cap is not None:
        rows.append(("当前总市值", market_cap))
    rows.extend((f"{SCENARIOS[key]}权益价值", value) for key, value in assessment.values.items())
    if assessment.expected_value is not None:
        rows.append(("概率加权权益价值", assessment.expected_value))
    if assessment.ceiling is not None:
        rows.append(("最高观察市值", assessment.ceiling))
    if rows:
        caption = []
        if _market_caps(pack):
            caption.append("图中市值采用主研究证券的报价乘总股本")
        if market_cap is not None:
            refs = " ".join("[S:" + ref + "]" for ref in pack["quote"]["source_ids"])
            caption.append(f"行情时点 {_readable_time(assessment.quote_at)} {refs}")
        if assessment.valuation_date:
            caption.append(f"自由现金流折现估值基准日 {assessment.valuation_date}，模型见估值与安全边际章节")
        scaled = [(label, value / AMOUNT_SCALE) for label, value in rows]
        content += _bar_chart("公司市值与内在价值", _billion_label(currency or ""), scaled,
                              "。".join(caption) + "。")
    comparison = []
    for label, value in (("基准情景较总市值", assessment.change("base")),
                         ("悲观情景较总市值", assessment.change("bear")),
                         ("实际安全边际", assessment.margin),
                         ("概率加权价值较总市值" if "operating_model" in pack else "概率加权期望回报", assessment.expected_return)):
        if value is not None:
            comparison.append(_cell(label, _percent(value)))
    if comparison:
        content += '<div class="table-scroll" tabindex="0"><table><tbody>' + "".join(comparison) + "</tbody></table></div>"
    caps = _market_caps(pack)
    benchmark_value = assessment.values.get(assessment.benchmark) if assessment.benchmark else None
    if caps and benchmark_value and assessment.ceiling:
        unit = _billion_label(assessment.currency or "")
        pieces = []
        for item in caps:
            change = item["cap"] / benchmark_value - 1
            word = "高" if change >= 0 else "低"
            gap = item["cap"] / assessment.ceiling - 1
            pieces.append(
                f'{item["label"].split()[0]} 口径 {_billions(item["cap"])} {unit}，'
                f'较基准价值{word} {_percent(abs(change))}，'
                f'{"高于" if gap >= 0 else "低于"}最高观察市值 {_percent(abs(gap))}'
            )
        content += f'<p>分市场看：{"；".join(pieces)}。</p>'
    if assessment.benchmark is not None and assessment.ceiling is None:
        content += "<p>安全边际价值基准非正，折价比例与最高观察市值不适用。</p>"
    return content


def _money_to_unit(fact: dict, target: str) -> float | None:
    unit = fact["unit"]
    currency, _, scale = unit.partition("_")
    other_currency, _, other_scale = target.partition("_")
    if currency != other_currency:
        return None
    if unit == target:
        return fact["value"]
    if (scale or "unit") not in AMOUNT_SCALES or (other_scale or "unit") not in AMOUNT_SCALES:
        return None
    return fact["value"] * (AMOUNT_SCALES[scale or "unit"] / AMOUNT_SCALES[other_scale or "unit"])


def _financials(pack: dict) -> str:
    selected = {(item["metric"], item["period"]): item for item in pack["facts"]
                if item["category"] == "financial" and item["period_type"] == "FY"
                and item["metric"] in METRICS}
    years = sorted({period for metric, period in selected if metric == "revenue"})[-5:]
    if not years:
        years = sorted({period for _, period in selected})[-5:]
    if not years:
        return "<p>未取得可用于完整财年趋势的数据。</p>"
    rows, charts = [], []
    display_metrics = list(REQUIRED_TREND_METRICS)
    display_metrics.insert(1, "revenue_yoy")
    display_metrics.insert(display_metrics.index("adjusted_net_profit") + 1, "adjusted_net_profit_yoy")
    if any(key[0] == "net_profit_parent" for key in selected):
        display_metrics.insert(display_metrics.index("adjusted_net_profit"), "net_profit_parent")
    preferred_profit = ("adjusted_net_profit" if any(
        key[0] == "adjusted_net_profit" and value.get("value") is not None and key[1] in years
        for key, value in selected.items()) else "net_profit_parent")
    for metric in display_metrics:
        facts = [selected.get((metric, year)) for year in years]
        applicable = [fact for fact in facts if fact and fact.get("value") is not None]
        unit = applicable[0]["unit"] if applicable else ""
        consistent = all(_money_to_unit(fact, unit) is not None for fact in applicable)
        cells, series = [], []
        for year, fact in zip(years, facts):
            if not fact:
                text = "未取得"
            elif fact["value"] is None:
                status = "不适用" if fact["status"] == "not_applicable" else "未取得"
                text = f"{status} [F:{fact['id']}]"
            else:
                number = _money_to_unit(fact, unit) if consistent else fact["value"]
                series.append((_fiscal_label(year), number))
                text = _percent(number) if fact["unit"] == "ratio" else _number(number)
                if not consistent:
                    text += f" {_unit_label(fact['unit'])}"
                text += f" [F:{fact['id']}]"
            cells.append(f"<td>{escape(text)}</td>")
        label = METRICS[metric]
        if metric == "adjusted_net_profit":
            reported_labels = {fact["label"] for fact in applicable}
            if len(reported_labels) == 1:
                label = reported_labels.pop()
        header = f"{label}（{_unit_label(unit)}）" if consistent and unit and unit != "ratio" else label
        rows.append(f'<tr><th scope="row">{escape(header)}</th>' + "".join(cells) + "</tr>")
        if series and consistent and metric in {"revenue", "roe", preferred_profit, "cfo", "cfi", "cff"}:
            refs = " ".join(f"[F:{fact['id']}]" for fact in applicable)
            if unit == "ratio":
                chart_unit = "%"
                chart_rows = [(name, value * 100) for name, value in series]
                bases = {_roe_basis(fact) for fact in applicable}
                note = (f"完整财年，{next(iter(bases))}。" if len(bases) == 1
                        else "各年净资产收益率口径不同，详见逐年证据。")
                charts.append(_bar_chart(f"{label}趋势", chart_unit, chart_rows,
                                         f"{note}{refs}", decimals=2))
                continue
            else:
                chart_unit = _unit_label(unit)
                chart_rows = series
                note = "完整财年。"
            charts.append(_bar_chart(f"{label}趋势", chart_unit, chart_rows, f"{note}{refs}"))
    table_head = "".join(f'<th scope="col">{escape(_fiscal_label(year))}</th>' for year in years)
    table = (f'<div class="table-scroll" tabindex="0"><table><thead><tr><th scope="col">指标</th>'
             f'{table_head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>')
    return "".join(charts) + table



EVIDENCE_TAG = re.compile(r"\[(F|P|REL|INS|S):([A-Za-z0-9_.:-]+)\]")
RELATION_LABELS = {
    "customer": "客户", "supplier": "供应商", "upstream": "上游", "downstream": "下游",
    "channel": "渠道", "integrator": "集成商", "partner": "合作方",
}
ROLE_LABELS = {
    "actual_controller": "实际控制人", "controlling_shareholder": "控股股东",
    "acting_in_concert": "一致行动人", "director": "董事", "independent_director": "独立董事",
    "supervisor": "监事", "executive": "高管", "related_party": "关联方",
}
ACTION_LABELS = {"increase": "增持", "decrease": "减持"}
SOURCE_TYPE_LABELS = {
    "financial_skill": "金融数据工具", "market_data_skill": "行情工具", "company_filing": "公司公告",
    "exchange": "交易所", "regulator": "监管机构", "research": "研究机构", "media": "媒体", "other": "其他",
}


def _fact_value(fact: dict) -> str:
    value = fact.get("value")
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return "无有效数值"
    if fact.get("unit") == "ratio":
        return _percent(value)
    unit = _unit_label(str(fact.get("unit") or ""))
    return f"{_number(value)}{(' ' + unit) if unit and unit != fact.get('unit') else ''}".strip()


def _source_links(refs) -> str:
    return "、".join(
        f'<a class="evidence-src" href="#ev-S-{escape(ref)}">{escape(ref)}</a>' for ref in refs
    )


def _evidence_known(pack: dict) -> set[tuple[str, str]]:
    known = set()
    for kind, key in (("F", "facts"), ("P", "products"), ("REL", "relationships"),
                      ("INS", "insider_transactions"), ("S", "sources")):
        for item in pack.get(key) or []:
            if isinstance(item, dict) and isinstance(item.get("id"), str):
                known.add((kind, item["id"]))
    return known


def _linkify_evidence(html: str, known: set[tuple[str, str]]) -> str:
    def replace(match: re.Match) -> str:
        kind, ident = match.group(1), match.group(2)
        if (kind, ident) not in known:
            return match.group(0)
        return f'<a class="ev" href="#ev-{kind}-{ident}" title="查看证据：{kind}:{ident}">{kind}:{_short_ident(kind, ident)}</a>'
    return EVIDENCE_TAG.sub(replace, html)


def _short_ident(kind: str, ident: str) -> str:
    """去掉与类型前缀重复的编号前缀，如 F:F-FY2025-CFO → F:FY2025-CFO。"""
    prefix = kind + "-"
    return ident[len(prefix):] if ident.startswith(prefix) else ident


EVIDENCE_LETTER = {"F": "F", "P": "P", "REL": "R", "INS": "I", "S": "S"}


def _linkify_cells(html: str, known: set[tuple[str, str]]) -> str:
    """表格单元格内的证据改用上标单字母，避免长编号挤压数字。"""

    def mark(match: re.Match) -> str:
        kind, ident = match.group(1), match.group(2)
        if (kind, ident) not in known:
            return match.group(0)
        letter = EVIDENCE_LETTER.get(kind, kind[0])
        return (f'<sup class="ev-mark"><a class="ev" href="#ev-{kind}-{ident}" '
                f'title="查看证据：{kind}:{ident}">{letter}</a></sup>')

    anchor = re.compile(r'<a class="ev" href="#ev-([A-Z]+)-([^"]+)" title="[^"]*">[^<]*</a>')

    def mark_anchor(match: re.Match) -> str:
        kind, ident = match.group(1), match.group(2)
        letter = EVIDENCE_LETTER.get(kind, kind[0])
        return (f'<sup class="ev-mark"><a class="ev" href="#ev-{kind}-{ident}" '
                f'title="查看证据：{kind}:{ident}">{letter}</a></sup>')

    def cell(match: re.Match) -> str:
        inner = anchor.sub(mark_anchor, match.group(2))
        return match.group(1) + EVIDENCE_TAG.sub(mark, inner) + match.group(3)

    return re.sub(r"(<td[^>]*>)(.*?)(</td>)", cell, html, flags=re.S)


def _evidence_index(pack: dict) -> str:
    groups: list[tuple[str, list[str]]] = []

    facts = sorted(pack.get("facts") or [], key=lambda f: (str(f.get("data_date") or ""), str(f.get("id"))))
    rows = []
    for fact in facts:
        detail = f'{escape(str(fact.get("label") or ""))}（{escape(str(fact.get("period") or ""))}）{escape(_fact_value(fact))}'
        refs = [ref for ref in fact.get("source_ids") or [] if isinstance(ref, str)]
        if refs:
            detail += f' · 来源 {_source_links(refs)}'
        rows.append(f'<li id="ev-F-{escape(fact["id"])}"><span class="evidence-id">F:{escape(fact["id"])}</span>'
                    f'<span>{detail}</span></li>')
    groups.append(("事实记录（F）", rows))

    rows = []
    for product in pack.get("products") or []:
        detail = f'{escape(str(product.get("name") or ""))}｜{escape(str(product.get("use") or ""))}'
        if product.get("charging_model"):
            detail += f'｜收费：{escape(str(product["charging_model"]))}'
        refs = [ref for ref in product.get("source_ids") or [] if isinstance(ref, str)]
        if refs:
            detail += f' · 来源 {_source_links(refs)}'
        rows.append(f'<li id="ev-P-{escape(product["id"])}"><span class="evidence-id">P:{escape(product["id"])}</span>'
                    f'<span>{detail}</span></li>')
    groups.append(("产品与服务（P）", rows))

    rows = []
    for relation in pack.get("relationships") or []:
        label = RELATION_LABELS.get(str(relation.get("relation")), str(relation.get("relation") or ""))
        detail = (f'{escape(label)}：{escape(str(relation.get("subject") or ""))}'
                  f' ↔ {escape(str(relation.get("counterparty") or ""))}')
        if relation.get("evidence_period"):
            detail += f'（{escape(str(relation["evidence_period"]))}）'
        refs = [ref for ref in relation.get("source_ids") or [] if isinstance(ref, str)]
        if refs:
            detail += f' · 来源 {_source_links(refs)}'
        rows.append(f'<li id="ev-REL-{escape(relation["id"])}"><span class="evidence-id">REL:{escape(relation["id"])}</span>'
                    f'<span>{detail}</span></li>')
    groups.append(("客户与上下游关系（REL）", rows))

    rows = []
    for transaction in pack.get("insider_transactions") or []:
        parts = [escape(str(transaction.get("person") or ""))]
        role = ROLE_LABELS.get(str(transaction.get("role")))
        if role:
            parts.append(role)
        action = ACTION_LABELS.get(str(transaction.get("action")))
        if action:
            parts.append(action)
        if transaction.get("executed_at"):
            parts.append(escape(str(transaction["executed_at"])))
        if isinstance(transaction.get("shares"), int):
            parts.append(f'{transaction["shares"]:,} 股')
        detail = "，".join(parts)
        refs = [ref for ref in transaction.get("source_ids") or [] if isinstance(ref, str)]
        if refs:
            detail += f' · 来源 {_source_links(refs)}'
        rows.append(f'<li id="ev-INS-{escape(transaction["id"])}"><span class="evidence-id">INS:{escape(transaction["id"])}</span>'
                    f'<span>{detail}</span></li>')
    groups.append(("增减持记录（INS）", rows))

    rows = []
    for source in pack.get("sources") or []:
        kind = SOURCE_TYPE_LABELS.get(str(source.get("type")), str(source.get("type") or ""))
        detail = (f'{escape(str(source.get("name") or ""))}（{escape(kind)}）｜'
                  f'{escape(str(source.get("title") or ""))}')
        if source.get("published_at"):
            detail += f'｜{escape(str(source["published_at"]))}'
        url = source.get("url")
        if isinstance(url, str) and url.startswith(("http://", "https://")):
            detail += f' · <a class="evidence-src" href="{escape(url)}" target="_blank" rel="noreferrer">原始链接</a>'
        rows.append(f'<li id="ev-S-{escape(source["id"])}"><span class="evidence-id">S:{escape(source["id"])}</span>'
                    f'<span>{detail}</span></li>')
    groups.append(("来源（S）", rows))

    total = sum(len(rows) for _, rows in groups)
    body = "".join(
        f'<h4>{escape(title)}</h4><ul class="evidence-list">{"".join(rows)}</ul>'
        for title, rows in groups if rows
    )
    return (
        '<details class="evidence-index" id="evidence-index">'
        f'<summary>证据索引：{total} 条记录（点击展开）</summary>'
        '<p class="evidence-hint">正文中的方括号标签是小号链接，点击后跳到这里的对应记录；'
        '事实、产品与关系记录都标注了来源编号，来源编号可继续点击查看原始出处。</p>'
        f'{body}</details>'
    )


# 我的复盘标记：报告页顶部的「未看／已看／已复盘 + 一句话点评」，数据写回仓库
# site/data/reviews.json（GitHub Contents API，令牌只存读者本机浏览器）。
REVIEW_SCRIPT = '<script src="../assets/review-report.js?v=20261227b" defer></script>'
EVIDENCE_SCRIPT = """<script>
(function () {
  function open(target) {
    var block = target.closest('details');
    if (block) block.open = true;
    target.scrollIntoView({ block: 'center', behavior: 'auto' });
  }
  document.addEventListener('click', function (event) {
    var link = event.target.closest('a[href^="#ev-"]');
    if (!link) return;
    var target = document.getElementById(decodeURIComponent(link.getAttribute('href').slice(1)));
    if (!target) return;
    event.preventDefault();
    open(target);
    history.replaceState(null, '', link.getAttribute('href'));
  });
  function fromHash() {
    if (!window.location.hash || window.location.hash.indexOf('#ev-') !== 0) return;
    var target = document.getElementById(decodeURIComponent(window.location.hash.slice(1)));
    if (target) open(target);
  }
  window.addEventListener('load', fromHash);
  window.addEventListener('hashchange', fromHash);
})();
</script>"""


TOC_SCRIPT = """<script>
(function () {
  var toc = document.querySelector('.toc');
  var links = toc ? Array.prototype.slice.call(toc.querySelectorAll('a[href^="#"]')) : [];
  if (!links.length) return;
  var items = links.map(function (link) {
    var id = decodeURIComponent(link.getAttribute('href').slice(1));
    return { link: link, target: document.getElementById(id) };
  }).filter(function (item) { return item.target; });
  if (!items.length) return;
  var frame = 0;

  function probe() {
    var stacked = window.matchMedia('(max-width: 60rem)').matches;
    return stacked ? toc.getBoundingClientRect().height + 18 : 112;
  }

  function reveal(link) {
    var here = toc.getBoundingClientRect();
    var box = link.getBoundingClientRect();
    if (toc.scrollHeight > toc.clientHeight + 1 && (box.top < here.top || box.bottom > here.bottom)) {
      toc.scrollTop += box.top - here.top - (here.height - box.height) / 2;
    } else if (toc.scrollWidth > toc.clientWidth + 1 && (box.left < here.left || box.right > here.right)) {
      toc.scrollLeft += box.left - here.left - (here.width - box.width) / 2;
    }
  }

  function sync() {
    frame = 0;
    var limit = probe();
    var active = 0;
    for (var i = 0; i < items.length; i += 1) {
      if (items[i].target.getBoundingClientRect().top <= limit) active = i;
      else break;
    }
    if (window.innerHeight + window.pageYOffset >= document.documentElement.scrollHeight - 4) {
      active = items.length - 1;
    }
    items.forEach(function (item, index) {
      if (index === active) item.link.setAttribute('aria-current', 'true');
      else item.link.removeAttribute('aria-current');
    });
    reveal(items[active].link);
  }

  function schedule() {
    if (!frame) frame = window.requestAnimationFrame(sync);
  }

  window.addEventListener('scroll', schedule, { passive: true });
  window.addEventListener('resize', schedule);
  window.addEventListener('load', schedule);
  window.addEventListener('hashchange', schedule);
  sync();
})();
</script>"""


class _DocumentIndex(HTMLParser):
    """Collect internal anchors and final document structure without executing HTML."""

    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.tables = 0
        self.images = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if "id" in attributes:
            self.ids.append(attributes["id"])
        if tag == "a" and (attributes.get("href") or "").startswith("#"):
            self.links.append(attributes["href"][1:])
        if tag == "table":
            self.tables += 1
        if tag == "img":
            self.images.append(attributes.get("src") or "")


HIGHLIGHT_OPEN = "\ue000"
HIGHLIGHT_CLOSE = "\ue001"
HIGHLIGHT_PATTERN = re.compile(r"==(?!\s)([^=\n]+?)(?<![\s=])==")


def _mark_highlights(markdown: str) -> str:
    """把 ==关键句== 换成占位符，渲染完成后再落成 <mark> 标签。

    先占位后还原，是为了让高亮句里的证据标签 [F:…]、括号、百分号都按原样
    参与行内解析，又不让行内解析把标记本身当成分隔符吃掉。
    """
    if markdown.count("==") % 2:
        raise ValueError("高亮标记 == 未闭合：一段关键句须用一对 == 包住")
    marked = HIGHLIGHT_PATTERN.sub(
        lambda match: HIGHLIGHT_OPEN + match.group(1) + HIGHLIGHT_CLOSE, markdown)
    if marked.count(HIGHLIGHT_OPEN) != marked.count(HIGHLIGHT_CLOSE):
        raise ValueError("高亮标记 == 须成对出现，且不能跨段落")
    return marked


def _restore_highlights(html: str) -> str:
    return html.replace(HIGHLIGHT_OPEN, '<mark class="key">').replace(HIGHLIGHT_CLOSE, "</mark>")


def _extract_fold_blocks(markdown: str) -> tuple[str, list[str]]:
    """把 :::details 标题 … ::: 转成占位段落，渲染后再还原为可折叠块。"""
    lines = markdown.splitlines()
    output: list[str] = []
    titles: list[str] = []
    stack: list[int] = []
    for line in lines:
        opened = re.match(r"^ {0,3}:::details[ \t]+(.+?)[ \t]*$", line)
        if opened:
            if stack:
                raise ValueError("折叠块不能嵌套，请拆成并列的 :::details 块")
            title = opened.group(1).strip()
            if not title:
                raise ValueError(":::details 须写明折叠标题")
            index = len(titles)
            titles.append(title)
            stack.append(index)
            output.extend(["", f"REPORTFOLDOPEN{index}", ""])
        elif re.match(r"^ {0,3}:::[ \t]*$", line):
            if not stack:
                raise ValueError("::: 结束标记没有对应的 :::details")
            index = stack.pop()
            output.extend(["", f"REPORTFOLDCLOSE{index}", ""])
        else:
            output.append(line)
    if stack:
        raise ValueError(":::details 折叠块缺少结束标记 :::")
    return "\n".join(output) + ("\n" if markdown.endswith("\n") else ""), titles


def _render_fold_placeholders(html: str, titles: list[str]) -> str:
    for index, title in enumerate(titles):
        opening = f"<p>REPORTFOLDOPEN{index}</p>"
        closing = f"<p>REPORTFOLDCLOSE{index}</p>"
        if html.count(opening) != 1 or html.count(closing) != 1:
            raise ValueError(f"折叠块「{title}」须独占段落，前后留空行")
        html = html.replace(opening, f'<details class="report-fold"><summary>{escape(title)}</summary>')
        html = html.replace(closing, "</details>")
    return html


CN_NUMERALS = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
               "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}


def _chapter_number(title: str) -> int | None:
    """从「四、财务质量…」这类标题取出章号；结论速览与附录不编号。"""
    match = re.match(r"^([一二三四五六七八九十]+)、", title.strip())
    if not match:
        return None
    text = match.group(1)
    if text == "十":
        return 10
    if text.startswith("十"):
        return 10 + CN_NUMERALS.get(text[1:], 0)
    if text.endswith("十"):
        return CN_NUMERALS.get(text[0], 0) * 10
    if "十" in text:
        tens, ones = text.split("十")
        return CN_NUMERALS.get(tens, 0) * 10 + CN_NUMERALS.get(ones, 0)
    return CN_NUMERALS.get(text)


def render_html(markdown: str, pack: dict) -> str:
    if pack["research"].get("delivery_mode", "archive") == "archive":
        raise ValueError("归档报告沿用原网页。更新或新交付请登记完整或受限模式")
    try:
        from markdown_it import MarkdownIt
    except ImportError as error:
        raise ValueError("生成 HTML 需要在当前环境安装 requirements-report.txt") from error

    md = MarkdownIt("commonmark", {"html": False}).enable("table")
    prepared, fold_titles = _extract_fold_blocks(markdown)
    prepared = _mark_highlights(prepared)
    tokens = md.parse(prepared)
    anchors = []
    chapter = None
    subsection = 0
    for index, token in enumerate(tokens[:-1]):
        if token.type != "heading_open":
            continue
        inline = tokens[index + 1]
        if token.tag == "h2":
            anchor = f"section-{len(anchors) + 1}"
            anchors.append((anchor, inline.content))
            token.attrSet("id", anchor)
            chapter = _chapter_number(inline.content)
            subsection = 0
        elif token.tag == "h3" and chapter is not None:
            subsection += 1
            prefix = f"{chapter}.{subsection} "
            inline.content = prefix + inline.content
            if inline.children and inline.children[0].type == "text":
                inline.children[0].content = prefix + inline.children[0].content
            else:
                inline.children.insert(0, inline.children[0].__class__("text", "", 0))
                inline.children[0].content = prefix
    content = md.renderer.render(tokens, md.options, {})
    content = _restore_highlights(content)
    content = _render_fold_placeholders(content, fold_titles)
    source_table_count = sum(token.type == "table_open" for token in tokens)
    source_index = _DocumentIndex()
    source_index.feed(content)
    if source_index.tables != source_table_count:
        raise ValueError("生成网页时丢失源稿表格")
    # Markdown table output is controlled by the library. Give wide tables local scroll.
    content = content.replace("<table>", '<div class="table-scroll" tabindex="0"><table>')
    content = content.replace("</table>", "</table></div>")
    known_evidence = _evidence_known(pack)
    content = _linkify_evidence(content, known_evidence)
    if known_evidence:
        content += _evidence_index(pack)

    assessment = assess_price(pack)
    sections = {
        RESEARCH_SCOPE: lambda: _scope(pack, assessment),
        "{{financial_summary}}": lambda: _financials(pack),
        "{{valuation_summary}}": lambda: _valuation(assessment, pack),
        "{{sensitivity_table}}": lambda: _sensitivity_table(pack),
        "{{reverse_dcf}}": lambda: _reverse_dcf(pack, assessment),
        "{{governance_conclusion}}": lambda: _governance(pack),
        "{{price_conclusion}}": lambda: _price(pack, assessment),
    }
    for marker, section in sections.items():
        if marker in markdown:
            placeholder = f"<p>{marker}</p>"
            if content.count(placeholder) != 1:
                raise ValueError(f"{marker} 须为独立段落，且不能放在代码块或表格中")
            content = content.replace(placeholder, section())
    # 自动章节在标签替换之后插入，需再走一遍：单元格用上标字母，其余用完整编号。
    content = _linkify_cells(content, known_evidence)
    content = _linkify_evidence(content, known_evidence)

    limitations = ""
    if pack["research"]["delivery_mode"] == "limited":
        items = "".join(f"<li>{escape(item)}</li>" for item in pack["research"]["limitations"])
        limitations = f'<aside class="limitations" aria-label="研究范围"><strong>受限交付</strong><ul>{items}</ul></aside>'
    navigation = "".join(f'<li><a href="#{anchor}">{escape(title)}</a></li>' for anchor, title in anchors)
    title = escape(pack["research"]["company_name"] + "深度研究报告")
    style = (ASSETS / "report.css").read_text(encoding="utf-8")
    if fold_titles:
        style += (
            "\n.report-fold { margin: .9rem 0; padding: .55rem .8rem; border-left: 3px solid #b9d8d2; "
            "background: rgba(7, 90, 89, .035); border-radius: 0 .35rem .35rem 0; }"
            "\n.report-fold > summary { color: #064741; cursor: pointer; font-weight: 600; }"
            "\n.report-fold > summary:hover { color: #075a59; }"
            "\n.report-fold[open] > summary { margin-bottom: .5rem; }"
        )
    document = (
        '<!doctype html>\n<html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<title>{title}</title><style>{style}</style></head><body>'
        f'<nav class="report-back" aria-label="返回研究档案"><a href="{ARCHIVE_URL}">← 返回研究报告清单</a></nav>'
        '<div class="report-shell">'
        '<nav class="toc" aria-label="报告目录"><p class="toc-title">目录</p>'
        f'<ul>{navigation}</ul></nav>'
        f'<main>{limitations}{content}</main></div>'
        f'{REVIEW_SCRIPT}{EVIDENCE_SCRIPT}{TOC_SCRIPT}</body></html>\n'
    )
    index = _DocumentIndex()
    index.feed(document)
    unique = set(index.ids)
    if len(unique) != len(index.ids) or not set(index.links).issubset(unique):
        raise ValueError("网页存在重复锚点或失效目录链接")
    if any(not src.startswith("data:image/") for src in index.images):
        raise ValueError("单文件网页中的图片须以数据地址内嵌，确保离线可读")
    return document


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--facts", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    paths = {args.facts.resolve(), args.report.resolve(), args.output.resolve()}
    if len(paths) != 3 or args.output.suffix.lower() != ".html":
        parser.error("输出须为与事实包和底稿不同的 HTML 文件")
    try:
        report = args.report.read_text(encoding="utf-8")
        pack = load_json(args.facts)
        result = validate_report(report, pack)
        if not result.ok:
            print(format_result(result))
            return 1
        document = render_html(report, pack)
        with NamedTemporaryFile(mode="w", dir=args.output.parent, encoding="utf-8", delete=False) as handle:
            staged = Path(handle.name)
            try:
                handle.write(document)
                handle.close()
                staged.replace(args.output)
            finally:
                staged.unlink(missing_ok=True)
    except (OSError, ValueError) as error:
        print(f"生成网页失败：{error}")
        return 1
    print(format_result(result))
    print(f"已生成 HTML 网页：{args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
