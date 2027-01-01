#!/usr/bin/env python3
"""发布门禁：全站估值图表、结论正文与折现明细一致性审计。

只依赖 Python 标准库，适用于 GitHub Actions 部署前检查。
阻断项（退出码 1）：
- 基准权益价值/最高观察市值/概率加权权益价值非正；
- 最高观察市值 != 基准权益价值 × (1 - 安全边际要求)；
- 三情景概率可解析时，概率加权权益价值 != Σ(概率 × 情景权益价值)；
- 结论速览中的基准/加权/最高观察市值与图表不一致；
- 悲观权益价值为负但正文声称“按 0 计/股权价值归零”，或缺少净负债解释；
- 逐期折现明细首期现金流与末期现金流疑似单位错位，或权益桥接合计不一致。
警告项（默认不阻断）：
- 页面图表有概率加权权益价值，但正文未列出可解析的三情景概率，无法复核加权值；
- 历史报告出现证据不足的增减持绝对否定结论（新报告同类问题为 ERROR），
  或增减持结论完全没有来源锚点。
"""

from __future__ import annotations

import argparse
import html
import itertools
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path


SCENARIOS = ("悲观", "基准", "乐观")
KEY_BY_LABEL = {"悲观": "bear", "基准": "base", "乐观": "bull"}
CHART_LABEL_BY_LABEL = {"悲观": "悲观权益价值", "基准": "基准权益价值", "乐观": "乐观权益价值"}
SCENARIO_COLORS = {"bear": "悲观", "base": "基准", "bull": "乐观"}

# ---- 内部人增减持绝对否定结论门禁 -----------------------------------------
# 2026-12-28 起的新报告：穷尽式「零减持/持股未变」结论若缺明确窗口、
# 多源核验或逐笔台账，直接 ERROR；历史报告降级为 WARN，避免阻断旧站。
INSIDER_ENFORCE_DATE = "20261228"

INSIDER_CLAIM_RE = re.compile(
    r"零减持|无减持|没有减持|未减持|未见减持|不存在减持|并无减持|"
    r"零增持|无增持|没有增持|未增持|未见增持|"
    r"零买卖|无买卖|没有买卖|未发生(?:减持|增持|买卖|交易)|零交易|无交易|"
    r"持股(?:数)?(?:完全)?未变|持股不变|持股没有变化"
)
# 方法论/免责语境：这些句子是在说「不能直接下结论」，不是在下结论。
INSIDER_META_RE = re.compile(
    r"不能(?:据此|只|仅|直接)?|不据此|无法|难以|并不(?:能|足以|代表|等于)|"
    r"不等于|不代表|不足以|不把[^。；]{0,10}(?:当成|作为|得出|视为)|"
    r"避免|防止|禁止|不得|严禁|"
    r"可能(?:漏|遗漏)|只(?:查|看|依赖|用)|仅(?:查|看|依赖|用)|"
    r"未取得逐笔|未用[^。；]{0,16}(?:核验|核对|回查)|未回查|"
    r"需(?:要)?(?:同时|单独|逐笔|双向|交叉|核对|检索)|"
    r"必须(?:同时|单独|逐笔|双向|交叉|核对|检索)|"
    r"接口(?:只|仅|不)|覆盖(?:范围|缺口|限制|口径)|非全量|不构成"
)
INSIDER_EXHAUSTIVE_RE = re.compile(
    r"全量|双向|逐笔|历年|全年|报告期|区间|截至|以来|至今|"
    r"近\s*[一二三四五六七八九十\d]+\s*年"
)
INSIDER_SUBJECT_RE = re.compile(
    r"实际控制人|实控人|控股股东|大股东|重要股东|股东|董监高|高管|内部人|"
    r"董事|监事|总裁|创始人|合伙人|三人|两人|数人|多名"
)
_INSIDER_DATE_PART = (
    r"20\d{2}\s*(?:"
    r"年(?:\s*\d{1,2}\s*月)?(?:\s*\d{1,2}\s*日)?"
    r"|[-/.]\d{1,2}(?:[-/.]\d{1,2})?"
    r")?"
)
INSIDER_RANGE_RE = re.compile(
    _INSIDER_DATE_PART + r"\s*(?:至|到|~|～|—|–|-{1,2})\s*" + _INSIDER_DATE_PART
)
INSIDER_FULL_PERIOD_RE = re.compile(
    r"20\d{2}\s*年\s*(?:全年|年度)|"
    r"20\d{2}\s*[-年/.]\s*0?1\s*[-月/.]\s*0?1\s*日?[^。；]{0,16}"
    r"(?:至|到|~|～|—|–)\s*20\d{2}\s*[-年/.]\s*12\s*[-月/.]\s*31\s*日?"
)
INSIDER_RECENT_N_RE = re.compile(r"(?:最近|近)\s*[一二三四五六七八九十\d]+\s*年")
INSIDER_PERIOD_HOLDINGS_RE = re.compile(
    r"期初[^。；]{0,40}?[\d,]+(?:\.\d+)?\s*万?股[\s\S]{0,120}?"
    r"期末[^。；]{0,40}?[\d,]+(?:\.\d+)?\s*万?股"
)


@dataclass
class Issue:
    severity: str
    code: str
    message: str


def parse_number(raw: str) -> float:
    text = html.unescape(raw).strip()
    text = text.replace(",", "").replace("−", "-").replace("–", "-").replace("—", "-")
    text = text.replace("+", "").replace("%", "").strip()
    return float(text)


def text_content(fragment: str) -> str:
    fragment = re.sub(r"<(script|style)\b.*?</\1>", " ", fragment, flags=re.S | re.I)
    fragment = re.sub(r"<[^>]+>", " ", fragment)
    return re.sub(r"\s+", " ", html.unescape(fragment)).strip()


def extract_chart(doc: str) -> dict[str, float] | None:
    figure = re.search(
        r'<figure[^>]*class="data-chart"[^>]*>.*?<strong>公司市值与内在价值</strong>.*?</figure>',
        doc,
        re.S,
    )
    if not figure:
        return None
    values: dict[str, float] = {}
    for label, raw in re.findall(
        r'<li><span>([^<]+)</span>.*?<span class="chart-value">([^<]+)</span></li>',
        figure.group(0),
        re.S,
    ):
        try:
            values[html.unescape(label).strip()] = parse_number(raw)
        except ValueError:
            continue
    return values


def extract_section(doc: str, title: str) -> str:
    match = re.search(
        r"<h2[^>]*>\s*" + re.escape(title) + r"\s*</h2>(.*?)(?=<h2\b|$)",
        doc,
        re.S,
    )
    return text_content(match.group(1)) if match else ""


def parse_table_rows(table_html: str) -> list[list[str]]:
    rows: list[list[str]] = []
    for row_match in re.finditer(r"<tr[^>]*>(.*?)</tr>", table_html, re.S):
        cells = [
            text_content(cell)
            for cell in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row_match.group(1), re.S)
        ]
        if cells:
            rows.append(cells)
    return rows


def extract_probability_tables(doc: str) -> tuple[dict[str, float] | None, str | None]:
    """从估值概率表读取三情景概率，兼容纵向表和转置表。"""
    candidates: list[dict[str, float]] = []
    for table_html in re.findall(r"<table[^>]*>.*?</table>", doc, re.S):
        rows = parse_table_rows(table_html)
        if len(rows) < 2:
            continue

        # 纵向表：表头含“概率”列，行首为 悲观/基准/乐观。
        for hi, header in enumerate(rows):
            prob_cols = [i for i, cell in enumerate(header) if "概率" in cell]
            if not prob_cols:
                continue
            prob_col = prob_cols[0]
            mapping: dict[str, float] = {}
            for row in rows[hi + 1:]:
                label = next(
                    (item for item in SCENARIOS if any(cell.startswith(item) for cell in row)),
                    None,
                )
                if not label or len(row) <= prob_col:
                    continue
                match = re.fullmatch(r"\s*(\d{1,3}(?:\.\d+)?)\s*%?\s*", row[prob_col])
                if match:
                    mapping[label] = float(match.group(1))
            if len(mapping) == 3:
                candidates.append(mapping)

        # 转置表：某一行首列为“概率”，上方表头列名是 悲观/基准/乐观。
        for ri, row in enumerate(rows):
            if not row or not any(cell.strip().startswith("概率") for cell in row):
                continue
            for hi in range(ri - 1, -1, -1):
                header = rows[hi]
                colmap = {
                    cell.strip(): ci
                    for ci, cell in enumerate(header)
                    if cell.strip() in SCENARIOS
                }
                if len(colmap) != 3:
                    continue
                mapping = {}
                for label, ci in colmap.items():
                    if ci >= len(row):
                        continue
                    match = re.search(r"(\d{1,3}(?:\.\d+)?)\s*%", row[ci])
                    if match:
                        mapping[label] = float(match.group(1))
                if len(mapping) == 3:
                    candidates.append(mapping)
                break

    # 兼容少数旧报告里未被渲染成 <table> 的 Markdown 管道表。
    for block in re.findall(r"<p[^>]*>\s*\|.*?</p>", doc, re.S):
        lines = [line.strip() for line in text_content(block).split("|")]
        # 上面的 text_content 会打散换行；直接从原始块按行解析。
        raw = html.unescape(re.sub(r"<[^>]+>", "", block))
        rows = []
        for line in raw.splitlines():
            parts = [part.strip() for part in line.strip().strip("|").split("|")]
            if parts and any(parts):
                rows.append(parts)
        if len(rows) < 2:
            continue
        header = rows[0]
        prob_cols = [i for i, cell in enumerate(header) if "概率" in cell]
        if not prob_cols:
            continue
        prob_col = prob_cols[0]
        mapping = {}
        for row in rows[1:]:
            if prob_col >= len(row):
                continue
            label = next((cell for cell in row if cell in SCENARIOS), None)
            match = re.fullmatch(r"\s*(\d{1,3}(?:\.\d+)?)\s*%\s*", row[prob_col])
            if label and match:
                mapping[label] = float(match.group(1))
        if len(mapping) == 3:
            candidates.append(mapping)

    if not candidates:
        return None, None
    for mapping in candidates:
        if abs(sum(mapping.values()) - 100.0) <= 0.5:
            return mapping, "table"
    return candidates[0], "table"


def _mapping_from_context(
    triple: tuple[float, float, float], context: str
) -> tuple[int, dict[str, float] | None]:
    """把文本里的三个百分比映射到 悲观/基准/乐观，返回 (可靠度, 映射)。"""
    a, b, c = triple
    if abs(a + b + c - 100.0) > 0.2 or any(v <= 0 for v in triple):
        return 0, None

    # 数字前紧跟情景名：悲观 30%、基准 50%、乐观 20%。
    inline: dict[str, float] = {}
    for match in re.finditer(
        r"(悲观|基准|乐观)[^%0-9]{0,4}(\d{1,3}(?:\.\d+)?)\s*%", context
    ):
        label = match.group(1)
        if label not in inline:
            inline[label] = float(match.group(2))
    if len(inline) == 3 and set(inline.values()) == set(triple):
        return 100, {label: inline[label] for label in SCENARIOS}

    # 明确的标签顺序：悲观/基准/乐观概率 30%/50%/20%，或句中三个情景名首次出现顺序。
    order_match = re.search(
        r"(悲观|基准|乐观)\s*[/／、,，]\s*(悲观|基准|乐观)\s*[/／、,，]\s*(悲观|基准|乐观)",
        context,
    )
    if order_match and len(set(order_match.groups())) == 3:
        return 100, dict(zip(order_match.groups(), triple))

    labels: list[str] = []
    for match in re.finditer(r"悲观|基准|乐观", context):
        label = match.group(0)
        if label not in labels:
            labels.append(label)
    if len(labels) == 3:
        return 90, dict(zip(labels, triple))

    # 默认按“悲观/基准/乐观”顺序。
    return 50, dict(zip(SCENARIOS, triple))


def _triple_matches_weighted(mapping: dict[str, float], chart: dict[str, float]) -> bool:
    if not all(label in chart for label in CHART_LABEL_BY_LABEL.values()):
        return False
    expected = sum(
        mapping[label] / 100.0 * chart[CHART_LABEL_BY_LABEL[label]] for label in SCENARIOS
    )
    weighted = chart.get("概率加权权益价值")
    return weighted is not None and abs(expected - weighted) <= max(0.05, abs(expected) * 0.01)


def extract_text_probabilities(
    text: str, chart: dict[str, float] | None = None
) -> dict[str, float] | None:
    """从正文中的概率赋权句提取三情景概率。

    只接受明确的概率赋值句（“三情景概率 30%/50%/20%”“主观概率 悲观 35%…”等），
    避免把“悲观 -46%、基准 +3%、乐观 +59%”或敏感性测试里的百分比错误当成概率。
    """
    candidates: list[tuple[int, int, int, dict[str, float]]] = []
    order_idx = 0
    for sentence in re.split(r"[。；;]", text):
        sentence = sentence.strip()
        if not sentence or not re.search(r"概率|赋权|主观", sentence):
            continue
        keyword_spans = [
            (m.start(), m.end())
            for m in re.finditer(r"概率|赋权|主观", sentence)
        ]

        def keyword_distance(start: int, end: int) -> int:
            distances = []
            for kw_start, kw_end in keyword_spans:
                if kw_end <= start:
                    distances.append(start - kw_end)
                elif kw_start >= end:
                    distances.append(kw_start - end)
                else:
                    distances.append(0)
            return min(distances) if distances else 999

        def add_candidate(
            triple: tuple[float, float, float], context: str, span: tuple[int, int]
        ) -> None:
            nonlocal order_idx
            score, mapping = _mapping_from_context(triple, context)
            if mapping is not None:
                candidates.append(
                    (keyword_distance(*span), -score, order_idx, mapping)
                )
                order_idx += 1

        # 斜杠分隔的 30%/50%/20% 或 30/50/20。
        for match in re.finditer(
            r"(?<![\d.])(\d{1,3}(?:\.\d+)?)\s*%?\s*[/／]\s*(\d{1,3}(?:\.\d+)?)\s*%?\s*[/／]\s*(\d{1,3}(?:\.\d+)?)\s*%?",
            sentence,
        ):
            triple = tuple(float(x) for x in match.groups())
            context = sentence[max(0, match.start() - 35):match.end() + 10]
            add_candidate(triple, context, (match.start(), match.end()))

        # 三个百分比连续出现：悲观 30%、基准 50%、乐观 20%。
        percents = [
            (m.start(), m.end(), float(m.group(1)))
            for m in re.finditer(r"(?<![\d.])(\d{1,3}(?:\.\d+)?)\s*%", sentence)
        ]
        for i in range(len(percents) - 2):
            for j in range(i + 1, len(percents) - 1):
                if percents[j][0] - percents[i][1] > 80:
                    break
                for k in range(j + 1, len(percents)):
                    a, b, c = percents[i], percents[j], percents[k]
                    if c[0] - b[1] > 80:
                        break
                    triple = (a[2], b[2], c[2])
                    if abs(sum(triple) - 100.0) > 0.2:
                        continue
                    context = sentence[max(0, a[0] - 35):c[1] + 10]
                    add_candidate(triple, context, (a[0], c[1]))

    if candidates:
        ordered = sorted(candidates)
        if chart is not None:
            for _, _, _, mapping in ordered:
                if _triple_matches_weighted(mapping, chart):
                    return mapping
        return ordered[0][3]

    # 两情景概率 + 第三情景由合计 100% 推断；仅在结果能复算图表加权值时采用，
    # 避免把“悲观收益率 -46% / 乐观 +59%”之类的文本误当概率。
    label_values: dict[str, set[float]] = {label: set() for label in SCENARIOS}
    for match in re.finditer(
        r"(悲观|基准|乐观)[^。；]{0,25}?[（(]\s*(\d{1,3}(?:\.\d+)?)\s*%\s*(?:概率|权重)?\s*[）)]",
        text,
    ):
        value = float(match.group(2))
        if 0 < value < 100:
            label_values[match.group(1)].add(value)

    nonempty = {label: sorted(values) for label, values in label_values.items() if values}
    if 2 <= len(nonempty) <= 3:
        labels = list(nonempty)
        options = [nonempty[label] for label in labels]
        for combo in itertools.product(*options):
            if len(set(combo)) != len(combo):
                continue
            if len(labels) == 2:
                missing = next(label for label in SCENARIOS if label not in nonempty)
                remaining = 100.0 - sum(combo)
                if remaining <= 0:
                    continue
                mapping = dict(zip(labels, combo))
                mapping[missing] = remaining
            else:
                if abs(sum(combo) - 100.0) > 0.2:
                    continue
                mapping = dict(zip(labels, combo))
            if chart is None or _triple_matches_weighted(mapping, chart):
                return mapping
    return None


def extract_margin(text: str) -> float | None:
    for pattern in (
        r"安全边际采用(?:悲观|基准|乐观)情景[，,]\s*要求折价\s*([\d.]+)\s*%",
        r"要求折价\s*([\d.]+)\s*%",
    ):
        match = re.search(pattern, text)
        if match:
            return float(match.group(1)) / 100.0
    return None


def _check_conclusion_lines(
    conclusion: str, chart: dict[str, float], issues: list[Issue]
) -> None:
    money_unit = r"亿(?P<unit>美元|港元|人民币|元)?"
    patterns = {
        "基准权益价值": rf"基准(?:情景)?(?:权益价值|权益|价值)\s*(?:约|为|仅)?\s*(?P<value>[\d,]+(?:\.\d+)?)\s*{money_unit}",
        "概率加权权益价值": rf"概率加权(?:权益价值|权益|价值)?\s*(?:约|为|仅)?\s*(?P<value>[\d,]+(?:\.\d+)?)\s*{money_unit}",
        "最高观察市值": rf"(?:最高观察市值|最高观察价值|观察上限|观察市值上限)\s*(?:约|为|仅)?\s*(?P<value>[\d,]+(?:\.\d+)?)\s*{money_unit}",
    }
    for label, pattern in patterns.items():
        if label not in chart:
            continue
        for match in re.finditer(pattern, conclusion):
            try:
                text_value = parse_number(match.group("value"))
            except ValueError:
                continue
            chart_value = chart[label]
            ratio = text_value / chart_value if chart_value else 1
            unit = match.group("unit") or "元"
            is_unit_scale_error = any(
                low <= ratio <= high
                for low, high in ((7.5, 13.3), (75.0, 133.0), (0.075, 0.133), (0.0075, 0.0133))
            )
            # 外币报告的结论段落可能混入不同口径；全站精确一致性仍需单独治理。
            # 本门禁先拦截百万/亿换算造成的 10 倍、100 倍事故，避免误报普通口径差异。
            if unit in {"美元", "港元"} and not is_unit_scale_error:
                continue
            tolerance = max(0.2, abs(chart_value) * 0.02)
            if abs(text_value - chart_value) > tolerance:
                issues.append(
                    Issue(
                        "error",
                        "TEXT_CHART_MISMATCH",
                        f"结论速览中的{label} {text_value:g} 亿{unit}与图表 {chart_value:g} 不一致",
                    )
                )


def _check_reverse_fcf_text(
    full_text: str, issues: list[Issue], expected_yi: float | None = None
) -> None:
    """拦截同一反向 DCF 数字在百万美元与亿美元之间未换算。"""
    pattern = (
        r"2036\s*年自由现金流[^0-9]{0,40}?"
        r"([\d,]+(?:\.\d+)?)\s*亿(?:美元|港元|人民币|元)?"
    )
    values: list[float] = []
    for raw in re.findall(pattern, full_text):
        try:
            value = parse_number(raw)
        except ValueError:
            continue
        if value > 0:
            values.append(value)
    if len(values) >= 2:
        ratio = max(values) / min(values)
        if 75.0 <= ratio <= 133.0 or 0.0075 <= ratio <= 0.0133:
            issues.append(
                Issue(
                    "error",
                    "FCFF_TEXT_UNIT_MISMATCH",
                    "正文多处 2036 年反向 DCF 自由现金流相差约 100 倍，"
                    f"疑似百万美元与亿美元换算错误：{', '.join(f'{v:g}' for v in values[:6])}",
                )
            )

    if expected_yi and expected_yi > 0:
        for value in values:
            ratio = value / expected_yi
            if 75.0 <= ratio <= 133.0 or 0.0075 <= ratio <= 0.0133:
                issues.append(
                    Issue(
                        "error",
                        "FCFF_EVIDENCE_UNIT_MISMATCH",
                        f"正文反向 DCF 自由现金流 {value:g} 亿与证据换算值 "
                        f"{expected_yi:g} 亿相差约 {ratio:g} 倍，疑似单位未换算",
                    )
                )


def _check_sensitivity_scale(
    doc: str, full_text: str, chart: dict[str, float], issues: list[Issue]
) -> None:
    """只拦截敏感性表相对基准图表约 10 倍/0.1 倍的单位事故。"""
    base_equity = chart.get("基准权益价值")
    if not base_equity or base_equity <= 0:
        return
    rate_match = re.search(r"折现率\s*([\d.]+)\s*%", full_text)
    growth_match = re.search(r"永续增速\s*([\d.]+)\s*%", full_text)
    if not rate_match or not growth_match:
        return
    base_rate = float(rate_match.group(1))
    base_growth = float(growth_match.group(1))

    for table in re.findall(r"<table[^>]*>.*?</table>", doc, flags=re.S | re.I):
        if "折现率" not in table or "永续" not in table:
            continue
        rows = parse_table_rows(table)
        if len(rows) < 2:
            continue
        header = rows[0]
        growth_col = None
        for idx, cell in enumerate(header):
            gm = re.search(r"([\d.]+)\s*%", cell)
            if gm and abs(float(gm.group(1)) - base_growth) < 0.011:
                growth_col = idx
                break
        if growth_col is None:
            continue
        for row in rows[1:]:
            if len(row) <= growth_col:
                continue
            rm = re.search(r"([\d.]+)\s*%", row[0])
            if not rm or abs(float(rm.group(1)) - base_rate) >= 0.011:
                continue
            try:
                value = parse_number(row[growth_col])
            except ValueError:
                continue
            ratio = value / base_equity
            if 7.5 <= ratio <= 13.3 or 0.075 <= ratio <= 0.133:
                issues.append(
                    Issue(
                        "error",
                        "SENSITIVITY_SCALE_MISMATCH",
                        f"敏感性表基准参数交叉值 {value:g} 与基准权益图表 {base_equity:g} "
                        f"相差约 {ratio:g} 倍，疑似单位换算错误",
                    )
                )


EVIDENCE_SCALE_TO_YI = {
    "": 1e-8,
    "万": 1e4 / 1e8,
    "百万": 1e6 / 1e8,
    "亿": 1.0,
    "万亿": 1e12 / 1e8,
}

CHART_EVIDENCE_SUFFIX = {
    "当前总市值": "MCAP",
    "悲观权益价值": "VAL-BEAR",
    "基准权益价值": "VAL-BASE",
    "乐观权益价值": "VAL-BULL",
    "概率加权权益价值": "VAL-WEIGHTED",
    "最高观察市值": "VAL-CEILING",
}


def _evidence_amounts_yi(doc: str, suffix: str) -> list[float]:
    """读取证据索引中的金额并统一换算为“亿”。

    证据块通常以原始披露单位（如 百万美元）保存；这里只做单位归一，
    不把证据 ID 或日期误当成金额。同一证据块有多个金额时取绝对值最大者，
    以避开“每股 31 美元”等派生小数字。
    """
    # 证据 id 形如 ev-F-F-VAL-BASE；不能用宽松后缀匹配，否则会命中
    # F-PEER-XXX-MCAP 等同后缀的同业市值证据。
    pattern = rf'<li id="ev-F-F-{re.escape(suffix)}"[^>]*>(.*?)</li>'
    match = re.search(pattern, doc, flags=re.S | re.I)
    if not match:
        return []
    block = text_content(match.group(1))
    values: list[float] = []
    amount_pattern = (
        r"(-?[\d,]+(?:\.\d+)?)\s*(万亿|百万|亿|万)?\s*"
        r"(?:美元|人民币|港元|欧元|日元|英镑|元)"
    )
    for raw, scale_name in re.findall(amount_pattern, block):
        try:
            value = parse_number(raw)
        except ValueError:
            continue
        scale = EVIDENCE_SCALE_TO_YI.get(scale_name or "")
        if scale is not None:
            values.append(value * scale)
    return values


def _is_known_unit_jump(ratio: float) -> bool:
    return any(
        low <= ratio <= high or 1 / high <= ratio <= 1 / low
        for low, high in ((7.5, 13.3), (75.0, 133.0), (7_500.0, 13_300.0))
    )


def _check_evidence_chart_scale(
    doc: str, chart: dict[str, float], issues: list[Issue]
) -> None:
    """图表“亿美元”值必须与证据索引原始金额按单位换算后一致。"""
    for label, suffix in CHART_EVIDENCE_SUFFIX.items():
        chart_value = chart.get(label)
        if chart_value is None or chart_value == 0:
            continue
        evidence_values = _evidence_amounts_yi(doc, suffix)
        if not evidence_values:
            continue
        expected = max(evidence_values, key=abs)
        if expected == 0:
            continue
        ratio = chart_value / expected
        if abs(ratio - 1) <= 0.02:
            continue
        if _is_known_unit_jump(ratio):
            issues.append(
                Issue(
                    "error",
                    "EVIDENCE_UNIT_SCALE_MISMATCH",
                    f"{label}图表为 {chart_value:g} 亿，但证据 {suffix} 换算后为 "
                    f"{expected:g} 亿（相差约 {ratio:g} 倍），疑似原始单位未换算或换算倍数错误",
                )
            )


def _check_negative_bear(doc: str, chart: dict[str, float], issues: list[Issue]) -> None:
    if chart.get("悲观权益价值", 0.0) >= 0:
        return
    full_text = text_content(doc)
    forbidden = re.search(
        r"按\s*0\s*计|悲观[^。；]{0,25}[（(]\s*(?:股权价值归零|股权归零|股东权益归零|权益价值归零)\s*[)）]|悲观[^。；]{0,10}权益[^。；]{0,6}(?:归零|为\s*0)",
        full_text,
    )
    if forbidden:
        issues.append(
            Issue(
                "error",
                "NEG_BEAR_WORDING",
                f"图表悲观权益为负值 {chart['悲观权益价值']:g} 亿元，但正文写有“{forbidden.group(0)}”",
            )
        )
    if not re.search(
        r"净负债|净债务|资不抵债|不足以覆盖|低于净负债|净负债高于|股东权益为负|权益价值为负|权益为负",
        full_text,
    ):
        issues.append(
            Issue(
                "error",
                "NEG_BEAR_EXPLANATION",
                "悲观权益为负值，但正文未说明经营价值低于净负债/股东权益为负",
            )
        )


def _check_details(
    doc: str, chart: dict[str, float], issues: list[Issue]
) -> None:
    details = {
        label: body
        for label, body in re.findall(
            r"<details[^>]*><summary>\s*(悲观|基准|乐观)情景逐期折现和权益桥接\s*</summary>(.*?)</details>",
            doc,
            re.S,
        )
    }
    for label in SCENARIOS:
        if label not in details:
            issues.append(
                Issue("error", "DETAIL_MISSING", f"缺少{label}情景逐期折现和权益桥接明细")
            )
            continue
        body = details[label]
        detail_text = text_content(body)
        tables = re.findall(r"<table[^>]*>.*?</table>", body, re.S)

        next_cash_flow = None
        match = re.search(r"首期现金流\s*([−\-]?[\d,]+(?:\.\d+)?)\s*亿元", detail_text)
        if match:
            next_cash_flow = parse_number(match.group(1))

        if len(tables) < 2:
            issues.append(
                Issue("error", "DETAIL_PARSE", f"{label}情景明细表结构不完整")
            )
            continue

        cash_rows = parse_table_rows(tables[0])
        last_cash_flow = None
        if len(cash_rows) >= 2 and len(cash_rows[-1]) >= 2:
            try:
                last_cash_flow = parse_number(cash_rows[-1][1])
            except ValueError:
                last_cash_flow = None
        if next_cash_flow is not None and last_cash_flow and last_cash_flow > 0:
            ratio = next_cash_flow / last_cash_flow
            if ratio < 0.02 or ratio > 50:
                issues.append(
                    Issue(
                        "error",
                        "DETAIL_TERMINAL_SCALE",
                        f"{label}情景首期现金流 {next_cash_flow:g} 亿元与末期现金流 "
                        f"{last_cash_flow:g} 亿元相差 {ratio:.4g} 倍，疑似单位未换算",
                    )
                )

        bridge_rows = parse_table_rows(tables[1])
        operating_pv = equity_value = None
        adjustments: list[float] = []
        in_bridge = False
        for row in bridge_rows:
            if len(row) < 2:
                continue
            key, raw_value = row[0], row[1]
            if "现金流合计现值" in key:
                try:
                    operating_pv = parse_number(raw_value)
                except ValueError:
                    operating_pv = None
                in_bridge = True
            elif "普通股权益价值" in key:
                try:
                    equity_value = parse_number(raw_value)
                except ValueError:
                    equity_value = None
                in_bridge = False
            elif in_bridge and "%" not in raw_value:
                try:
                    adjustments.append(parse_number(raw_value))
                except ValueError:
                    continue

        if operating_pv is None or equity_value is None:
            issues.append(
                Issue("error", "DETAIL_PARSE", f"{label}情景权益桥接行缺失或无法解析")
            )
            continue
        bridge_sum = operating_pv + sum(adjustments)
        if abs(bridge_sum - equity_value) > max(0.05, abs(equity_value) * 0.005):
            issues.append(
                Issue(
                    "error",
                    "DETAIL_BRIDGE_MISMATCH",
                    f"{label}情景权益桥接合计 {bridge_sum:g} 亿元 != 普通股权益价值 {equity_value:g} 亿元，"
                    "疑似调整项单位未展示",
                )
            )
        chart_value = chart.get(CHART_LABEL_BY_LABEL[label])
        if chart_value is not None:
            if abs(equity_value - chart_value) > max(0.05, abs(chart_value) * 0.01):
                issues.append(
                    Issue(
                        "error",
                        "DETAIL_CHART_MISMATCH",
                        f"{label}情景明细权益 {equity_value:g} 亿元与图表 {chart_value:g} 亿元不一致",
                    )
                )


def _insider_text_blocks(doc: str) -> list[str]:
    """按段落/列表项/表格行切分文本块，窗口与结论应在同一块内可核对。"""
    blocks: list[str] = []
    for match in re.finditer(
        r"<(?:p|li|tr|h[1-6])\b[^>]*>(.*?)</(?:p|li|tr|h[1-6])>",
        doc,
        flags=re.S | re.I,
    ):
        text = text_content(match.group(1))
        if text:
            blocks.append(text)
    return blocks


def _insider_source_families(doc: str, plain_text: str) -> set[str]:
    """识别增减持三源：巨潮公告、同花顺、东财/交易所接口。"""
    raw_lower = doc.lower()
    families: set[str] = set()
    if "cninfo.com.cn" in raw_lower or "巨潮" in plain_text:
        families.add("cninfo")
    if "10jqka.com.cn" in raw_lower or "同花顺" in plain_text:
        families.add("ths")
    if (
        "eastmoney.com" in raw_lower
        or "rpt_share_holder_increase" in raw_lower
        or "rpt_executive_hold_details" in raw_lower
        or "东方财富" in plain_text
    ):
        families.add("eastmoney")
    if (
        "szse.cn" in raw_lower
        or "sse.com.cn" in raw_lower
        or "深交所" in plain_text
        or "上交所" in plain_text
        or "证券交易所" in plain_text
    ):
        families.add("exchange")
    return families


def _has_insider_ledger(doc: str, plain_text: str) -> bool:
    """逐笔台账：含日期与股数的增减持明细表、证据索引台账，或期初期末持股数。"""
    if re.search(r'id="ev-F-F-INS-LEDGER"', doc, flags=re.I):
        return True
    for table_html in re.findall(r"<table[^>]*>.*?</table>", doc, flags=re.S | re.I):
        table_text = text_content(table_html)
        if (
            ("减持" in table_text or "增持" in table_text)
            and (
                "股数" in table_text
                or "万股" in table_text
                or "持股数量" in table_text
                or "变动股数" in table_text
            )
            and re.search(r"20\d{2}\s*[-年/.]\s*\d{1,2}", table_text)
        ):
            return True
    if INSIDER_PERIOD_HOLDINGS_RE.search(plain_text):
        return True
    return False


def _insider_window_ok(block: str) -> bool:
    if INSIDER_RANGE_RE.search(block):
        return True
    if INSIDER_FULL_PERIOD_RE.search(block):
        return True
    if INSIDER_RECENT_N_RE.search(block):
        return True
    # 只有「2021 年以来/含历年」而无截止日，属于无界窗口，不通过。
    return False


def _report_date_from_name(name: str) -> str:
    match = re.search(r"(20\d{6})", name)
    return match.group(1) if match else ""


def audit_insider_claims(name: str, doc: str) -> list[Issue]:
    """拦截无窗口、无多源、无台账的「零减持/持股未变」绝对否定结论。

    新报告（文件名日期 >= INSIDER_ENFORCE_DATE）的穷尽式断言缺证据时为 ERROR；
    历史报告与无日期文件降级为 WARN。完全没有来源锚点的裸断言始终 WARN。
    """
    plain_text = text_content(doc)
    families = _insider_source_families(doc, plain_text)
    has_ledger = _has_insider_ledger(doc, plain_text)
    enforce = _report_date_from_name(name) >= INSIDER_ENFORCE_DATE

    exhaustive_hits: list[str] = []
    bare_hits: list[str] = []
    for block in _insider_text_blocks(doc):
        for sentence in re.split(r"[。；;]", block):
            sentence = sentence.strip()
            if not sentence or not INSIDER_CLAIM_RE.search(sentence):
                continue
            if INSIDER_META_RE.search(sentence):
                continue
            if not INSIDER_SUBJECT_RE.search(sentence):
                continue
            snippet = sentence[:120]
            if INSIDER_EXHAUSTIVE_RE.search(sentence):
                missing: list[str] = []
                if not _insider_window_ok(sentence):
                    missing.append("明确起止窗口（禁用「以来/历年」无界措辞）")
                if "cninfo" not in families:
                    missing.append("巨潮公告双向检索来源")
                if not (families - {"cninfo"}):
                    missing.append("同花顺/东财/交易所等第二来源")
                if not has_ledger:
                    missing.append("逐笔台账或期初期末持股数")
                if missing:
                    exhaustive_hits.append(f"{'；'.join(missing)}｜原句：{snippet}")
            elif not families:
                bare_hits.append(snippet)

    issues: list[Issue] = []
    for detail in exhaustive_hits[:5]:
        issues.append(
            Issue(
                "error" if enforce else "warning",
                "INSIDER_ABSOLUTE_CLAIM",
                "增减持绝对否定结论证据不足，缺少：" + detail,
            )
        )
    for snippet in bare_hits[:5]:
        issues.append(
            Issue(
                "warning",
                "INSIDER_CLAIM_UNSOURCED",
                f"增减持结论未识别到巨潮/同花顺/东财/交易所来源锚点：{snippet}",
            )
        )
    return issues


def audit_html(name: str, doc: str) -> tuple[bool, list[Issue]]:
    issues: list[Issue] = audit_insider_claims(name, doc)
    chart = extract_chart(doc)
    if not chart or "基准权益价值" not in chart:
        return False, issues

    base_equity = chart.get("基准权益价值")
    ceiling = chart.get("最高观察市值")
    weighted = chart.get("概率加权权益价值")

    if base_equity is None or base_equity <= 0:
        issues.append(
            Issue("error", "VAL_BASE_NONPOSITIVE", f"基准权益价值非正：{base_equity}")
        )
    if ceiling is None or ceiling <= 0:
        issues.append(
            Issue("error", "VAL_CEILING_NONPOSITIVE", f"最高观察市值非正：{ceiling}")
        )
    if weighted is not None and weighted <= 0:
        issues.append(
            Issue("error", "VAL_WEIGHTED_NONPOSITIVE", f"概率加权权益价值非正：{weighted}")
        )

    # 三情景排序。
    for left, right in (("悲观权益价值", "基准权益价值"), ("基准权益价值", "乐观权益价值")):
        if left in chart and right in chart and chart[left] > chart[right] + 0.01:
            issues.append(
                Issue(
                    "error",
                    "VAL_SCENARIO_ORDER",
                    f"{left} {chart[left]:g} 高于 {right} {chart[right]:g}",
                )
            )

    full_text = text_content(doc)
    margin = extract_margin(full_text)
    if margin is None:
        issues.append(
            Issue("error", "VAL_MARGIN_MISSING", "未找到安全边际要求折价比例")
        )
    elif not 0.05 <= margin <= 0.60:
        issues.append(
            Issue("error", "VAL_MARGIN_ABNORMAL", f"安全边际要求折价比例异常：{margin:.0%}")
        )
    elif base_equity is not None and base_equity > 0 and ceiling is not None:
        expected_ceiling = base_equity * (1.0 - margin)
        if abs(expected_ceiling - ceiling) > max(0.05, abs(expected_ceiling) * 0.005):
            issues.append(
                Issue(
                    "error",
                    "VAL_CEILING_FORMULA",
                    f"最高观察市值 {ceiling:g} 亿元 != 基准权益价值 {base_equity:g} × "
                    f"(1 − {margin:.0%}) = {expected_ceiling:.2f} 亿元",
                )
            )

    table_probs, _ = extract_probability_tables(doc)
    text_probs = extract_text_probabilities(full_text, chart)
    if weighted is not None:
        probs = table_probs or text_probs
        if probs is None:
            issues.append(
                Issue(
                    "warning",
                    "VAL_WEIGHTED_UNVERIFIED",
                    f"未找到可解析的三情景概率，无法复核概率加权权益价值 {weighted:g} 亿元",
                )
            )
        else:
            total_prob = sum(probs.values())
            if abs(total_prob - 100.0) > 0.2:
                issues.append(
                    Issue(
                        "error",
                        "VAL_PROBABILITY_SUM",
                        f"三情景概率合计 {total_prob:g}%，不等于 100%",
                    )
                )
            elif all(label in chart for label in CHART_LABEL_BY_LABEL.values()):
                expected_weighted = sum(
                    probs[label] / 100.0 * chart[CHART_LABEL_BY_LABEL[label]]
                    for label in SCENARIOS
                )
                if abs(expected_weighted - weighted) > max(
                    0.05, abs(expected_weighted) * 0.01
                ):
                    issues.append(
                        Issue(
                            "error",
                            "VAL_WEIGHTED_MISMATCH",
                            f"概率加权权益价值 {weighted:g} 亿元 != Σ(概率 × 情景权益) = "
                            f"{expected_weighted:.2f} 亿元（概率 {probs}）",
                        )
                    )

    conclusion = extract_section(doc, "结论速览")
    if conclusion:
        _check_conclusion_lines(conclusion, chart, issues)

    reverse_fcf_values = _evidence_amounts_yi(doc, "VAL-NEED-FCFF")
    expected_reverse_fcf = max(reverse_fcf_values, key=abs) if reverse_fcf_values else None
    _check_reverse_fcf_text(full_text, issues, expected_reverse_fcf)
    _check_evidence_chart_scale(doc, chart, issues)
    _check_sensitivity_scale(doc, full_text, chart, issues)
    _check_negative_bear(doc, chart, issues)
    _check_details(doc, chart, issues)
    return True, issues


def audit_report(path: Path) -> tuple[bool, list[Issue]]:
    return audit_html(path.name, path.read_text(encoding="utf-8"))


# ---- 档案卡片金额量级门禁 -------------------------------------------------
# 2026-12-23 中国移动卡片把「亿元」写成报告值的 1/10（A 股市值 2,294.0 亿 vs
# 报告 22,940 亿），报告本身自洽、图表与证据都对，唯独卡片换算错了一档，
# 单份报告审计完全看不出。这里按标签把卡片金额与所链报告的图表对齐：
# 只拦「恰好差 10/100/1000 倍」的量级跳变，其他差异（A/H 溢价、近似取整）
# 一律放过，避免误报。
CARD_ANCHORS = {
    "当前总市值": ("总市值", "A 股"),
    "基准权益价值": ("基准权益价值", "基准情景权益价值"),
    "最高观察市值": ("最高观察市值",),
}
CARD_UNIT_JUMP_BANDS = ((0.095, 0.105), (9.5, 10.5), (0.0095, 0.0105), (95.0, 105.0))


def _is_card_unit_jump(ratio: float) -> bool:
    return any(low <= ratio <= high for low, high in CARD_UNIT_JUMP_BANDS)


def audit_archive_cards(site_dir: Path) -> list[Issue]:
    """档案卡片（site/index.html）金额与所链报告图表必须同一量级。"""
    index = site_dir / "index.html"
    if not index.exists():
        return []
    doc = index.read_text(encoding="utf-8")
    issues: list[Issue] = []
    for card in re.findall(r'<article class="report-row".*?</article>', doc, flags=re.S):
        href = re.search(r'href="(reports/[^"]+\.html)"', card)
        if not href:
            continue
        report_path = site_dir / href.group(1)
        if not report_path.exists():
            continue
        chart = extract_chart(report_path.read_text(encoding="utf-8")) or {}
        card_text = text_content(card)
        title = re.search(r"<h3>(.*?)</h3>", card, flags=re.S)
        title_text = text_content(title.group(1)) if title else href.group(1)
        for chart_label, anchors in CARD_ANCHORS.items():
            chart_value = chart.get(chart_label)
            if not chart_value:
                continue
            for anchor in anchors:
                for raw in re.findall(
                    re.escape(anchor) + r"[^0-9]{0,12}([\d,]+(?:\.\d+)?)\s*亿元",
                    card_text,
                ):
                    try:
                        value = parse_number(raw)
                    except ValueError:
                        continue
                    ratio = value / chart_value
                    if 0.97 <= ratio <= 1.03 or not _is_card_unit_jump(ratio):
                        continue
                    issues.append(
                        Issue(
                            "error",
                            "CARD_UNIT_SCALE_MISMATCH",
                            f"{title_text}｜卡片“{anchor} {value:g} 亿元”与报告图表"
                            f"“{chart_label} {chart_value:g} 亿元”相差约 {ratio:g} 倍，"
                            "疑似百万→亿换算倍数用错（应除以 100，不是 1000）",
                        )
                    )
    return issues


# ---- 报告↔底稿成对门禁 ---------------------------------------------------
# 2026-12-23 中国移动只有网页版、没有 facts.json，valuation.py 的「市值 = 股价 ×
# 总股本」反算根本没机会跑，十倍单位错只能靠人眼。这里要求每份报告都能追到一份
# facts.json 底稿（research/<代码>/<日期>/facts.json，由同目录 card.json 的 href 认领），
# 只有明确挂「受限交付」声明的仅网页报告可以例外。
PACK_ENFORCE_DATE = "20270102"
LIMITED_DELIVERY_RE = re.compile(
    r'<aside[^>]*class="[^"]*limitations[^"]*"[^>]*>[\s\S]{0,4000}?受限交付'
)


def _pack_index(site_dir: Path) -> dict[str, bool]:
    """href → 是否有 facts.json 底稿；只认 research 目录里 card.json 自报的 href。"""
    research = site_dir.parent / "research"
    index: dict[str, bool] = {}
    if not research.is_dir():
        return index
    for card in research.glob("*/*/card.json"):
        try:
            data = json.loads(card.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        href = str(data.get("href") or "")
        if href:
            index[href] = (card.parent / "facts.json").is_file()
    return index


def audit_research_pairing(site_dir: Path) -> list[tuple[str, Issue]]:
    reports_dir = site_dir / "reports"
    packs = _pack_index(site_dir)
    issues: list[tuple[str, Issue]] = []
    orphans: list[str] = []
    for path in sorted(reports_dir.glob("*.html")):
        href = f"reports/{path.name}"
        if packs.get(href):
            continue
        doc = path.read_text(encoding="utf-8")
        if LIMITED_DELIVERY_RE.search(doc):
            continue
        match = re.search(r"-(\d{8})\.html$", path.name)
        date = match.group(1) if match else "00000000"
        if date >= PACK_ENFORCE_DATE:
            issues.append(
                (
                    path.name,
                    Issue(
                        "error",
                        "REPORT_WITHOUT_FACT_PACK",
                        f"报告日期 {date} 已过底稿强制线 {PACK_ENFORCE_DATE}，"
                        "但没有 research/<代码>/<日期>/facts.json，"
                        "市值×股价×股本、逐期折现这些反算跑不起来；"
                        "补底稿与冻结预测后再发布",
                    ),
                )
            )
        else:
            orphans.append(path.name)
    if orphans:
        sample = "、".join(orphans[:5]) + ("等" if len(orphans) > 5 else "")
        issues.append(
            (
                "research/",
                Issue(
                    "warning",
                    "PAGE_ONLY_REPORT_COVERAGE",
                    f"{len(orphans)} 份已发布报告没有 facts.json 底稿（仅网页）：{sample}；"
                    f"{PACK_ENFORCE_DATE} 起新报告缺底稿将直接阻断发布",
                ),
            )
        )
    return issues


def audit_forecasts(site_dir: Path) -> list[tuple[str, Issue]]:
    """逐份核对新版预测、底稿与实际发布文件，不把历史无底稿当成校验通过。"""
    from forecast import digest, snapshot
    from operating_model import REQUIRED_FROM
    from render_report import render_html
    from research_core import load_json, validate_report

    folders = {}
    for card in (site_dir.parent / "research").glob("*/*/card.json"):
        try:
            href = load_json(card).get("href")
            if isinstance(href, str):
                folders.setdefault(href, []).append(card.parent)
        except (OSError, ValueError):
            continue
    issues = []
    for page in (site_dir / "reports").glob("*.html"):
        dirs = folders.get("reports/" + page.name, [])
        match = re.search(r"-(20[0-9]{6})\.html$", page.name)
        stamp = match[1] if match else ""
        if stamp < REQUIRED_FROM.replace("-", "") and not any(
            (d / "forecast.json").is_file() for d in dirs
        ):
            continue
        try:
            if len(dirs) != 1:
                raise ValueError("新研究必须唯一关联 card.json、facts.json、report.md 和 forecast.json")
            folder = dirs[0]
            pack = load_json(folder / "facts.json")
            if pack["research"]["as_of_date"].replace("-", "") != stamp:
                raise ValueError("文件名日期与研究基准日不符")
            lock = load_json(folder / "forecast.json")
            if digest(lock) != digest(snapshot(pack)):
                raise ValueError("冻结预测与底稿重算结果不符")
            draft = (folder / "report.md").read_text(encoding="utf-8")
            result = validate_report(draft, pack)
            if result.errors:
                raise ValueError("；".join(result.errors[:3]))
            if render_html(draft, pack) != page.read_text(encoding="utf-8"):
                raise ValueError("网页与研究底稿重新生成的结果不符")
        except (ValueError, KeyError, TypeError, AttributeError, OSError) as exc:
            issues.append((page.name, Issue("error", "FORECAST_MISMATCH", str(exc))))
    return issues


def audit_site(site_dir: Path, strict: bool = False) -> dict:
    reports_dir = site_dir / "reports"
    if not reports_dir.is_dir():
        raise FileNotFoundError(f"报告目录不存在：{reports_dir}")
    results = []
    skipped = []
    scanned = 0
    valuation_checked = 0
    for path in sorted(reports_dir.glob("*.html")):
        scanned += 1
        valuation_ok, issues = audit_report(path)
        if valuation_ok:
            valuation_checked += 1
        else:
            skipped.append(path.name)
        if issues:
            results.append((path.name, issues))

    card_issues = audit_archive_cards(site_dir)
    if card_issues:
        results.append(("index.html", card_issues))

    for name, issue in audit_research_pairing(site_dir) + audit_forecasts(site_dir):
        for entry_name, entry_issues in results:
            if entry_name == name:
                entry_issues.append(issue)
                break
        else:
            results.append((name, [issue]))

    errors = [
        (name, issue)
        for name, issues in results
        for issue in issues
        if issue.severity == "error"
    ]
    warnings = [
        (name, issue)
        for name, issues in results
        for issue in issues
        if issue.severity == "warning"
    ]
    failed = bool(errors) or (strict and bool(warnings))
    return {
        "checked": valuation_checked,
        "scanned": scanned,
        "skipped": skipped,
        "errors": errors,
        "warnings": warnings,
        "failed": failed,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="全站估值数据发布门禁")
    parser.add_argument("site_dir", nargs="?", default="site", help="站点目录（默认 site）")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="把警告也视为失败（例如未披露三情景概率）",
    )
    args = parser.parse_args(argv)
    summary = audit_site(Path(args.site_dir), strict=args.strict)
    for name, issue in summary["errors"]:
        print(f"ERROR {name} [{issue.code}] {issue.message}")
    for name, issue in summary["warnings"]:
        print(f"WARN  {name} [{issue.code}] {issue.message}")
    skipped = summary["skipped"]
    skip_note = (
        f"，{len(skipped)} 份无估值图表/旧版报告仅做增减持断言扫描" if skipped else ""
    )
    status = "未通过" if summary["failed"] else "通过"
    print(
        f"发布门禁{status}：估值检查 {summary['checked']} 份，"
        f"增减持断言扫描 {summary['scanned']} 份，"
        f"错误 {len(summary['errors'])} 条，警告 {len(summary['warnings'])} 条{skip_note}。"
    )
    return 1 if summary["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())