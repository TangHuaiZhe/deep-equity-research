#!/usr/bin/env python3
"""Shared validation and calculation logic for deep-equity-research artifacts."""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from statistics import fmean, median
from typing import Any

from valuation import assess_price, finite_number


SCHEMA_VERSION = "1.0.0"
REQUIRED_TREND_METRICS = (
    "revenue",
    "gross_margin",
    "net_margin",
    "roe",
    "debt_to_assets",
    "adjusted_net_profit",
    "cfo",
    "cfi",
    "cff",
)
FINANCIAL_SOURCE_TYPES = {"financial_skill"}
FILING_SOURCE_TYPES = {"company_filing", "exchange", "regulator"}
TOP_CONCLUSION = "结论速览"
LEGACY_CONCLUSION = "最终结论：当前价格是否具备吸引力"
RESEARCH_SCOPE = "{{research_scope}}"
DELIVERY_MODES = {"complete", "limited", "archive"}
LEGACY_CHAPTERS = (
    "一、公司如何赚钱",
    "二、竞争优势与护城河",
    "三、经济特征与护城河类比",
    "四、财务质量与资本效率",
    "五、管理层与资本配置",
    "六、未来增长与关键变量",
    "七、市场预期、估值与安全边际",
    "八、核心投资命题与反方论证",
    "九、结论与跟踪清单",
)
LEGACY_CONCISE_CHAPTERS = (
    "一、生意与行业",
    "二、护城河与经济特征",
    "三、财务质量与资本效率",
    "四、管理层、治理与资本配置",
    "五、增长与关键变量",
    "六、估值与安全边际",
    "七、巴菲特标准体检",
    "八、核心赌注、反方与跟踪",
)
MENTAL_AUDIT_TITLE = "八、思维模型审查"
CORE_BET_TITLE = "九、核心赌注、反方与跟踪"
LEGACY_CORE_BET_TITLE = "八、核心赌注、反方与跟踪"
AI_IMPACT_REQUIRED_FROM = "2027-01-01"
AI_IMPACT_TITLE = "未来五年 AI 影响"
AI_IMPACT_RE = re.compile(
    r"^\*\*净影响：\*\*[ \t]*(?:利好|利空|双向|中性|证据不足)[。；，、（ \t]+[^\s。；，、）]",
    re.MULTILINE,
)
# 2026-12-26 起 complete 模式的新报告须在「财务质量与资本效率」章含「财务美化与造假风险标注」小节。
ACCOUNTING_FLAGS_TITLE = "财务美化与造假风险标注"
ACCOUNTING_FLAGS_REQUIRED_FROM = "2026-12-26"
ACCOUNTING_FLAG_JUDGEMENTS = ("正常", "关注", "异常", "不适用", "无法判断")
# 每项给出候选词组：某一行的判定列出现五档之一，且该行含任一组词的全部词语，即视为已核对。
ACCOUNTING_FLAG_ITEMS = (
    ("研发费用资本化", (("研发", "资本化"),)),
    ("无形资产与商誉膨胀", (("无形资产",), ("商誉",))),
    ("非经常性损益依赖", (("非经常性损益",), ("政府补助",), ("公允价值变动",))),
    ("应收与营收背离", (("应收",),)),
    ("存货与营收背离", (("存货",),)),
    ("现金流与利润背离", (("净现比",), ("收现比",), ("应计利润",), ("经营现金流",))),
    ("存贷双高", (("存贷双高",), ("大存大贷",), ("货币资金", "有息负债"))),
    ("其他应收款与预付款异常", (("其他应收款",), ("预付款",))),
    ("在建工程与折旧政策", (("在建工程",), ("折旧",))),
    ("审计监管与治理信号", (("审计",), ("监管",), ("问询",), ("处罚",))),
)
ACCOUNTING_FLAG_CONCLUSION_RE = re.compile(
    r"财务美化与造假风险标注\*{0,2}[ \t]*[：:][ \t]*\*{0,2}[ \t]*"
    r"(未见异常|关注|高风险)"
)
# 2026-12-26 起 complete 模式的新报告须含第八章「思维模型审查」，原第八章顺延为第九章。
MENTAL_AUDIT_REQUIRED_FROM = "2026-12-26"
CONCISE_CHAPTERS = (
    "一、生意与行业",
    "二、护城河与经济特征",
    "三、财务质量与资本效率",
    "四、管理层、治理与资本配置",
    "五、增长与关键变量",
    "六、估值与安全边际",
    "七、巴菲特标准体检",
    MENTAL_AUDIT_TITLE,
    CORE_BET_TITLE,
)
REPORT_BLOCKS = {
    "financial_summary": "四、财务质量与资本效率",
    "governance_conclusion": "九、结论与跟踪清单",
    "valuation_summary": "七、市场预期、估值与安全边际",
    "price_conclusion": TOP_CONCLUSION,
}
CONCISE_REPORT_BLOCKS = {
    "financial_summary": "三、财务质量与资本效率",
    "governance_conclusion": "四、管理层、治理与资本配置",
    "valuation_summary": "六、估值与安全边际",
    "price_conclusion": TOP_CONCLUSION,
}
TOP_CONCLUSION_LABELS = ("投资结论", "买入本质上是在赌", "最大预期差", "主要赔率来源", "预计验证窗口", "最早失败信号")
MANUAL_PRICE_RE = re.compile(r"(?:现价|当前股价|股价|当前总市值|总市值|市值|目标价|合理价值|价格)\s*(?:为|是|约|[:：])?\s*[0-9]")
VALID_FACT_STATUS = {"reported", "calculated", "missing", "not_applicable"}
VALID_CONFIDENCE = {"high", "medium", "low", "unresolved"}
VALID_RELATIONS = {
    "customer",
    "supplier",
    "upstream",
    "downstream",
    "channel",
    "integrator",
    "partner",
}
EVIDENCE_TAG_RE = re.compile(r"\[(F|P|REL|INS|S):([A-Za-z0-9_.:-]+)\]")


@dataclass
class ValidationResult:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors

    def merge(self, other: "ValidationResult") -> None:
        self.errors.extend(other.errors)
        self.warnings.extend(other.warnings)


def load_json(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError("事实包根节点必须是 JSON 对象")
    return value


def dump_json(data: dict[str, Any], path: str | Path) -> None:
    with Path(path).open("w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def parse_iso_date(value: Any, field_name: str, result: ValidationResult) -> date | None:
    if not isinstance(value, str) or not value:
        result.errors.append(f"{field_name} 缺失或不是 ISO 日期字符串")
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        result.errors.append(f"{field_name} 不是有效的 YYYY-MM-DD 日期：{value}")
        return None


def parse_iso_datetime(value: Any, field_name: str, result: ValidationResult) -> datetime | None:
    if not isinstance(value, str) or not value:
        result.errors.append(f"{field_name} 缺失或不是 ISO 日期时间字符串")
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        result.errors.append(f"{field_name} 不是有效的 ISO 日期时间：{value}")
        return None


def parse_iso_date_or_datetime(
    value: Any, field_name: str, result: ValidationResult
) -> date | None:
    if not isinstance(value, str) or not value:
        result.errors.append(f"{field_name} 缺失或不是 ISO 日期/日期时间字符串")
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00")).date()
        except ValueError:
            result.errors.append(f"{field_name} 不是有效的 ISO 日期或日期时间：{value}")
            return None


def _unique_index(
    items: Any, kind: str, result: ValidationResult
) -> dict[str, dict[str, Any]]:
    index: dict[str, dict[str, Any]] = {}
    if not isinstance(items, list):
        result.errors.append(f"{kind} 必须是数组")
        return index
    for position, item in enumerate(items):
        if not isinstance(item, dict):
            result.errors.append(f"{kind}[{position}] 必须是对象")
            continue
        item_id = item.get("id")
        if not isinstance(item_id, str) or not item_id:
            result.errors.append(f"{kind}[{position}] 缺少非空 id")
            continue
        if item_id in index:
            result.errors.append(f"{kind} 存在重复 id：{item_id}")
            continue
        index[item_id] = item
    return index


def _validate_source_refs(
    item: dict[str, Any], label: str, source_ids: set[str], result: ValidationResult
) -> None:
    refs = item.get("source_ids")
    if not isinstance(refs, list):
        result.errors.append(f"{label}.source_ids 必须是数组")
        return
    for source_id in refs:
        if not isinstance(source_id, str) or source_id not in source_ids:
            result.errors.append(f"{label} 引用了不存在的来源：{source_id}")


def _years_before(value: date, years: int) -> date:
    try:
        return value.replace(year=value.year - years)
    except ValueError:  # February 29 in a non-leap year.
        return value.replace(year=value.year - years, day=28)


def _schema_date(record, key, label, cutoff, result):
    if record.get(key) is None:
        return None
    value = parse_iso_date_or_datetime(record[key], f"{label}.{key}", result)
    if cutoff and value and value > cutoff:
        result.errors.append(f"{label}.{key} 晚于研究基准日")
    return value


def _validate_forecasts(pack, source_index, cutoff, result, *, archived):
    if "institution_forecasts" not in pack:
        return
    forecasts = _unique_index(pack["institution_forecasts"], "institution_forecasts", result)
    seen = set()
    for record_id, forecast in forecasts.items():
        label = f"机构预测 {record_id}"
        if archived:
            forecast = dict(forecast)
            if "source_ids" not in forecast and isinstance(forecast.get("source_id"), str):
                forecast["source_ids"] = [forecast["source_id"]]
            period = forecast.get("period")
            if "period_type" not in forecast and isinstance(period, str):
                if re.fullmatch(r"FY\d{4}", period):
                    forecast["period_type"] = "FY"
                elif re.fullmatch(r"\d{4}Q[1-4]", period):
                    forecast["period_type"] = "Q"
        _validate_source_refs(forecast, label, set(source_index), result)
        for key in ("published_at", "estimate_as_of", "basis_filing_date"):
            _schema_date(forecast, key, label, cutoff, result)
        default_kind = "aggregate" if forecast.get("aggregation") else "estimate"
        if forecast.get("status") == "missing":
            default_kind = "gap"
        kind = forecast.get("kind", default_kind)
        if kind == "gap":
            if forecast.get("value") is not None or not forecast.get("notes"):
                result.errors.append(f"{label} 的缺口记录须说明原因且不能提供预测值")
            continue
        if kind not in {"estimate", "aggregate"}:
            result.errors.append(f"{label} 的记录类别无效")
            continue
        calculation = forecast.get("calculation")
        fields = ("institution", "period", "period_type", "metric", "currency", "unit", "source_ids")
        if kind != "aggregate" or not isinstance(calculation, dict):
            fields += ("published_at", "locator")
        for key in fields:
            if not forecast.get(key):
                result.errors.append(f"{label} 缺少 {key}")
        if not finite_number(forecast.get("value")):
            result.errors.append(f"{label} 缺少有效预测数值")
        count = forecast.get("sample_count")
        if count is not None or kind == "aggregate":
            if type(count) is not int or count < 1:
                result.errors.append(f"{label} 的有效独立样本数须大于零")
        signature = tuple(str(forecast.get(key)) for key in
                          ("institution", "period", "period_type", "metric", "currency", "unit"))
        if signature in seen:
            result.errors.append(f"{label} 与同口径预测重复，请保留核验采用的版本")
        seen.add(signature)
        if kind != "aggregate":
            continue
        for key in ("aggregation", "estimate_as_of", "sample_window"):
            if not forecast.get(key):
                result.errors.append(f"{label} 的汇总缺少 {key}")
        if not isinstance(calculation, dict):
            continue
        ids = calculation.get("input_forecast_ids", calculation.get("input_ids"))
        if not isinstance(ids, list) or any(not isinstance(item, str) for item in ids):
            result.errors.append(f"{label} 缺少自行汇总的预测记录")
            continue
        eligible = [forecasts.get(item, {}) for item in ids if item != record_id]
        keys = ("period", "period_type", "metric", "currency", "unit")
        institutions = {sample.get("institution_group") or sample["institution"]
                        for sample in eligible if isinstance(sample.get("institution"), str)}
        if (len(ids) != len(eligible) or len(institutions) != len(ids) or count != len(institutions)
                or len(institutions) < 3
                or any(sample.get("kind", "estimate") != "estimate" or sample.get("aggregation")
                       or not finite_number(sample.get("value"))
                       or any(sample.get(key) != forecast.get(key) for key in keys) for sample in eligible)):
            result.errors.append(f"{label} 的自行汇总须引用至少 3 家独立、同口径的有效预测")
            continue
        values = [sample["value"] for sample in eligible]
        aggregate = {"median": median, "mean": fmean}.get(forecast.get("aggregation"))
        if aggregate is None:
            result.errors.append(f"{label} 自行汇总仅支持中位数或均值")
            continue
        checks = {"value": aggregate(values), "minimum": min(values), "maximum": max(values)}
        for key, expected in checks.items():
            if key in forecast and (not finite_number(forecast[key]) or not math.isclose(
                expected, forecast[key], abs_tol=0.00500001
            )):
                result.errors.append(f"{label} 的 {key} 与样本复算不符")


CONTROLLING_ROLES = {"actual_controller", "controlling_shareholder"}
INSIDER_ROLES = CONTROLLING_ROLES | {
    "director", "independent_director", "supervisor", "executive", "acting_in_concert", "related_party",
}
INSIDER_DIRECTIONS = {"increase", "decrease"}


def _has_bidirectional_insider_source(pack: dict, source_index: dict | None = None) -> bool:
    """覆盖来源里须有一条同时声明增持与减持（全量持股变动清单），才允许下「只有减持」结论。"""
    coverage = pack.get("insider_coverage") or {}
    if source_index is None:
        source_index = {
            source.get("id"): source for source in pack.get("sources") or [] if isinstance(source, dict)
        }
    for ref in coverage.get("source_ids") or []:
        if not isinstance(ref, str):
            continue
        source = source_index.get(ref) or {}
        directions = source.get("insider_directions")
        if isinstance(directions, list) and INSIDER_DIRECTIONS.issubset(
            {item for item in directions if isinstance(item, str)}
        ):
            return True
    return False


def _active_window_trades(pack: dict) -> list[dict]:
    coverage = pack.get("insider_coverage") or {}
    start, end = coverage.get("start_date"), coverage.get("end_date")
    if not isinstance(start, str) or not isinstance(end, str):
        return []
    trades = []
    for item in pack.get("insider_transactions") or []:
        if not isinstance(item, dict):
            continue
        if item.get("status") not in {"completed", "executed"} or item.get("nature") != "active":
            continue
        executed_at = item.get("executed_at")
        if not isinstance(executed_at, str):
            continue
        start_at = item.get("executed_from") or executed_at
        if not isinstance(start_at, str):
            start_at = executed_at
        if start <= start_at[:10] and executed_at[:10] <= end:
            trades.append(item)
    return trades


def _exclusion_candidate(trades: list[dict]) -> list[dict]:
    parent = [item for item in trades if item.get("role") in CONTROLLING_ROLES]
    for grouping in (parent, trades):
        if grouping and all(item.get("action") == "decrease" for item in grouping):
            return grouping
    return []


def governance_screen(pack: dict) -> tuple[str, list[dict]]:
    """Evaluate only classified, executed active trades in the validated window."""
    coverage = pack.get("insider_coverage") or {}
    if coverage.get("status") != "complete":
        return "undetermined", []
    trades = _active_window_trades(pack)
    grouping = _exclusion_candidate(trades)
    if grouping:
        if not _has_bidirectional_insider_source(pack):
            return "undetermined", []
        return "exclude", grouping
    return "not_triggered", []

def _fact_has_financial_provenance(
    fact_id: str,
    fact_index: dict[str, dict[str, Any]],
    source_index: dict[str, dict[str, Any]],
    stack: set[str] | None = None,
) -> bool:
    stack = set() if stack is None else set(stack)
    if fact_id in stack:
        return False
    stack.add(fact_id)
    fact = fact_index.get(fact_id, {})
    if fact.get("status") == "reported":
        source_field = fact.get("source_field")
        for source_id in fact.get("source_ids") or []:
            source = source_index.get(source_id, {})
            coverage = source.get("coverage")
            if (source.get("type") in FINANCIAL_SOURCE_TYPES and isinstance(coverage, list)
                    and source_field and source_field in coverage):
                return True
        return False
    if fact.get("status") != "calculated":
        return False
    calculation = fact.get("calculation")
    if not isinstance(calculation, dict):
        return False
    inputs = calculation.get("input_fact_ids")
    if not isinstance(inputs, list) or not inputs:
        return False
    return all(
        input_id in fact_index
        and _fact_has_financial_provenance(input_id, fact_index, source_index, stack)
        for input_id in inputs
    )


REVIEW_AMOUNT_METRICS = {
    "revenue", "net_profit_parent", "adjusted_net_profit", "gross_profit",
    "total_assets", "equity_parent", "equity_total", "total_liabilities",
    "cfo", "cfi", "cff", "capex", "interest_bearing_debt", "cash_and_fvtpl",
    "cash", "fcf_5y", "segment_revenue",
}
REVIEW_MIN_AMOUNTS = {
    "revenue", "net_profit_parent", "adjusted_net_profit", "total_assets",
    "equity_parent", "cfo", "capex", "cash", "cash_and_fvtpl",
}
REVIEW_CUMULATIVE_TYPES = {"Q1", "H1", "Q3", "9M"}
REVIEW_YOY_LIMIT = 5.0


def _review_amount(fact: dict) -> float | None:
    match = re.fullmatch(r"([A-Z]{3})(?:_([a-z0-9]+))?", str(fact.get("unit")))
    if not match or (match[2] or "unit") not in AMOUNT_SCALES:
        return None
    if not finite_number(fact.get("value")):
        return None
    return float(fact["value"]) * AMOUNT_SCALES[match[2] or "unit"]


def _validate_amount_magnitude(pack: dict[str, Any], result: ValidationResult) -> None:
    """金额量级复核：几千元的营收、几万元的净利，或季报远超全年，多半是单位写错。"""
    facts = [fact for fact in pack.get("facts", []) if isinstance(fact, dict)]
    amounts: dict[tuple[str, str], float] = {}
    for fact in facts:
        metric, period = fact.get("metric"), str(fact.get("period"))
        amount = _review_amount(fact)
        if amount is None or metric not in REVIEW_AMOUNT_METRICS:
            continue
        amounts[(metric, period)] = amount
        if metric in REVIEW_MIN_AMOUNTS and 0 < abs(amount) < 100_000:
            result.errors.append(
                f"{fact.get('id')} 的{metric}金额仅 {amount:,.2f} 元，量级异常："
                "请复核事实单位是元、万元、百万元还是亿元"
            )

    for fact in facts:
        metric = fact.get("metric")
        period_type = fact.get("period_type")
        if metric not in REVIEW_AMOUNT_METRICS or period_type not in REVIEW_CUMULATIVE_TYPES:
            continue
        latest_fy = max(
            (value for (name, period), value in amounts.items()
             if name == metric and str(period).startswith("FY")),
            default=None,
        )
        amount = amounts.get((metric, str(fact.get("period"))))
        if not latest_fy or not amount or latest_fy <= 0 or amount <= 0:
            continue
        ratio = amount / latest_fy
        if ratio > REVIEW_YOY_LIMIT:
            result.errors.append(
                f"{fact.get('id')} 的{metric}为 {amount:,.0f} 元，是最近完整财年的 {ratio:.1f} 倍，"
                "量级疑似错位：请复核单位与财报期间是否填错"
            )


def validate_fact_pack(pack: dict[str, Any]) -> ValidationResult:
    result = ValidationResult()
    if pack.get("schema_version") != SCHEMA_VERSION:
        result.errors.append(
            f"schema_version 必须为 {SCHEMA_VERSION}，当前为 {pack.get('schema_version')!r}"
        )

    research = pack.get("research")
    if not isinstance(research, dict):
        result.errors.append("research 必须是对象")
        research = {}
    mode = research.get("delivery_mode", "archive")
    if mode not in DELIVERY_MODES:
        result.errors.append("research.delivery_mode 须为 complete、limited 或 archive")
    if mode == "limited":
        limitations = research.get("limitations")
        if not isinstance(limitations, list) or not limitations or any(
            not isinstance(item, str) or not item.strip() for item in limitations
        ):
            result.errors.append("受限研究须记录至少一项证据缺口及其影响")
    for key in (
        "company_name",
        "ticker",
        "exchange",
        "currency",
        "unit",
        "accounting_standard",
    ):
        if not research.get(key):
            result.errors.append(f"research.{key} 缺失")
    as_of_date = parse_iso_date(research.get("as_of_date"), "research.as_of_date", result)
    financials_through = parse_iso_date(
        research.get("financials_through"), "research.financials_through", result
    ) if mode != "limited" or research.get("financials_through") is not None else None
    listed_at = None
    if research.get("listed_at") is not None:
        listed_at = parse_iso_date(research["listed_at"], "research.listed_at", result)
        if listed_at and as_of_date and listed_at > as_of_date:
            result.errors.append("上市日期不能晚于研究基准日")
    if as_of_date and financials_through and financials_through > as_of_date:
        result.errors.append("financials_through 不能晚于 as_of_date")
    market_data_as_of_value = research.get("market_data_as_of")
    if market_data_as_of_value:
        market_data_date = parse_iso_date_or_datetime(
            market_data_as_of_value, "research.market_data_as_of", result
        )
        if as_of_date and market_data_date and market_data_date > as_of_date:
            result.errors.append("market_data_as_of 不能晚于 as_of_date")

    source_index = _unique_index(pack.get("sources"), "sources", result)
    for source_id, source in source_index.items():
        for key in ("type", "name", "title"):
            if not source.get(key):
                result.errors.append(f"来源 {source_id} 缺少 {key}")
        if source.get("type") == "financial_skill":
            parse_iso_datetime(source.get("queried_at"), f"来源 {source_id}.queried_at", result)
            if not isinstance(source.get("coverage"), list) or not source["coverage"]:
                result.errors.append(f"金融 Skill 来源 {source_id} 缺少 coverage 字段说明")
        directions = source.get("insider_directions")
        if directions is not None and (
            not isinstance(directions, list) or not directions
            or any(not isinstance(item, str) or item not in INSIDER_DIRECTIONS for item in directions)
        ):
            result.errors.append(
                f"来源 {source_id}.insider_directions 须为 increase、decrease 组成的非空数组"
            )
        published_at_value = source.get("published_at")
        if published_at_value:
            published_date = parse_iso_date_or_datetime(
                published_at_value, f"来源 {source_id}.published_at", result
            )
            if as_of_date and published_date and published_date > as_of_date:
                result.errors.append(
                    f"来源 {source_id} 的 published_at 晚于研究基准日，违反时点一致性"
                )

    fact_index = _unique_index(pack.get("facts"), "facts", result)
    for fact_id, fact in fact_index.items():
        label = f"事实 {fact_id}"
        for key in ("category", "metric", "label", "period", "period_type", "unit"):
            if not fact.get(key):
                result.errors.append(f"{label} 缺少 {key}")
        status = fact.get("status")
        if status not in VALID_FACT_STATUS:
            result.errors.append(f"{label}.status 无效：{status!r}")
        confidence = fact.get("confidence")
        if confidence not in VALID_CONFIDENCE:
            result.errors.append(f"{label}.confidence 无效：{confidence!r}")
        _validate_source_refs(fact, label, set(source_index), result)
        if status in {"reported", "calculated"}:
            if not finite_number(fact.get("value")):
                result.errors.append(f"{label} 的有效数值必须是有限数字")
            elif fact.get("unit") == "ratio" and abs(fact.get("value")) > 10:
                result.errors.append(
                    f"{label} 的 unit=ratio 但数值为 {fact.get('value'):g}，超过 1000%；"
                    "倍数（PE、PB 等）请改用 unit='x'，百分比请先除以 100"
                )
        elif fact.get("value") is not None:
            result.errors.append(f"{label} 状态为 {status} 时 value 必须为 null")
        if status == "reported" and not fact.get("source_ids"):
            result.errors.append(f"{label} 是披露值但没有来源")
        data_date_value = fact.get("data_date")
        if fact.get("category") == "financial" and not data_date_value:
            result.errors.append(f"{label} 是财务事实但缺少 data_date")
        elif data_date_value:
            data_date = parse_iso_date_or_datetime(
                data_date_value, f"{label}.data_date", result
            )
            if as_of_date and data_date and data_date > as_of_date:
                result.errors.append(f"{label}.data_date 晚于研究基准日")
        disclosed_at_value = fact.get("disclosed_at")
        if status in {"reported", "calculated"} and not disclosed_at_value:
            result.errors.append(f"{label} 缺少 disclosed_at，无法检查时点一致性")
        elif disclosed_at_value:
            disclosed_date = parse_iso_date_or_datetime(
                disclosed_at_value, f"{label}.disclosed_at", result
            )
            if as_of_date and disclosed_date and disclosed_date > as_of_date:
                result.errors.append(
                    f"{label}.disclosed_at 晚于研究基准日，不能用于该时点研究"
                )
        if status == "calculated":
            calculation = fact.get("calculation")
            if not isinstance(calculation, dict):
                result.errors.append(f"{label} 是计算值但缺少 calculation")
            else:
                if not calculation.get("formula"):
                    result.errors.append(f"{label}.calculation 缺少 formula")
                inputs = calculation.get("input_fact_ids")
                if not isinstance(inputs, list) or not inputs:
                    result.errors.append(f"{label}.calculation 缺少 input_fact_ids")
                else:
                    for input_id in inputs:
                        if input_id not in fact_index:
                            result.errors.append(f"{label} 引用了不存在的计算输入：{input_id}")

    # Revenue defines the reporting-year set. A prior-year balance may be kept
    # solely to calculate average equity and must not create a phantom trend year.
    fiscal_years = sorted(
        {
            fact.get("period")
            for fact in fact_index.values()
            if fact.get("category") == "financial"
            and fact.get("period_type") == "FY"
            and fact.get("metric") == "revenue"
            and isinstance(fact.get("period"), str)
        }
    )
    if len(fiscal_years) < 3:
        recent_listing = listed_at and as_of_date and listed_at > _years_before(as_of_date, 3)
        if mode == "limited":
            result.warnings.append("完整财年趋势少于 3 年，须披露实际覆盖及原因")
        elif recent_listing and research.get("financial_history_note") and fiscal_years:
            result.warnings.append("上市不足 3 年，按可核验的实际完整财年交付")
        else:
            result.errors.append("完整财年趋势少于 3 年")
    elif len(fiscal_years) > 5:
        result.warnings.append("事实包包含超过 5 个完整财年；报告默认只展示最近 5 年")

    annual_records = list(_annual_financial_facts(fact_index.values()))
    counts = Counter((fact["metric"], fact["period"]) for fact in annual_records)
    for (metric, period), count in counts.items():
        if count > 1:
            result.errors.append(f"{period} 的 {metric} 存在多个有效版本，请选定同口径记录")
    fact_by_metric_period = {(fact["metric"], fact["period"]): fact for fact in annual_records}
    for period in fiscal_years[-5:]:
        for metric in REQUIRED_TREND_METRICS:
            entry = fact_by_metric_period.get((metric, period))
            if not entry:
                messages = result.warnings if mode == "limited" else result.errors
                messages.append(f"{period} 缺少必需趋势字段 {metric} 的事实记录")
                continue
            fact = entry
            fact_id = fact["id"]
            if fact.get("status") in {"missing", "not_applicable"}:
                result.warnings.append(
                    f"{period} 的 {metric} 标记为 {fact.get('status')}，报告须披露缺口或不适用原因"
                )
            elif not _fact_has_financial_provenance(fact_id, fact_index, source_index):
                result.errors.append(
                    f"{period} 的 {metric} 未追溯到 financial_skill 实际覆盖的字段"
                )
            elif fact.get("status") == "calculated":
                _validate_derived_financial(fact, fact_index, result)

    product_index = _unique_index(pack.get("products"), "products", result)
    for product_id, product in product_index.items():
        label = f"产品 {product_id}"
        for key in ("name", "type", "use", "charging_model", "evidence_period", "status"):
            if not product.get(key):
                result.errors.append(f"{label} 缺少 {key}")
        _validate_source_refs(product, label, set(source_index), result)
        if product.get("status") == "confirmed" and not product.get("source_ids"):
            result.errors.append(f"{label} 被标为 confirmed 但没有来源")
    if not product_index and mode != "limited":
        result.errors.append("事实包至少需要一项具体产品或服务记录")

    relationship_index = _unique_index(pack.get("relationships"), "relationships", result)
    relation_types: set[str] = set()
    for relation_id, relation in relationship_index.items():
        label = f"关系 {relation_id}"
        relation_type = relation.get("relation")
        if relation_type not in VALID_RELATIONS:
            result.errors.append(f"{label}.relation 无效：{relation_type!r}")
        else:
            relation_types.add(relation_type)
        for key in ("subject", "counterparty", "evidence_period", "status"):
            if not relation.get(key):
                result.errors.append(f"{label} 缺少 {key}")
        _validate_source_refs(relation, label, set(source_index), result)
        if relation.get("status") == "confirmed" and not relation.get("source_ids"):
            result.errors.append(f"{label} 被标为 confirmed 但没有来源")
    if not relation_types.intersection({"customer", "downstream", "channel", "integrator"}):
        result.warnings.append("没有已记录的客户或下游关系；若未披露，须在报告中说明检索范围")
    if not relation_types.intersection({"supplier", "upstream"}):
        result.warnings.append("没有已记录的供应商或上游关系；若未披露，须在报告中说明检索范围")

    insider_index = _unique_index(
        pack.get("insider_transactions"), "insider_transactions", result
    )
    for transaction_id, transaction in insider_index.items():
        label = f"增减持 {transaction_id}"
        for key in ("person", "role", "action", "status"):
            if not transaction.get(key):
                result.errors.append(f"{label} 缺少 {key}")
        _validate_source_refs(transaction, label, set(source_index), result)
        if not any(source_index.get(ref, {}).get("type") in FILING_SOURCE_TYPES
                   for ref in transaction.get("source_ids") or [] if isinstance(ref, str)):
            result.errors.append(f"{label} 没有原始公告来源")
        dates = {key: _schema_date(transaction, key, label, as_of_date, result) for key in
                 ("plan_announced_at", "disclosed_at", "executed_from", "executed_at")}
        trade_date = transaction.get("trade_date")
        if mode == "archive" and isinstance(trade_date, str):
            # Archived reports may record ranges or month precision in a display field.
            for value in re.findall(r"\d{4}-\d{2}(?:-\d{2})?", trade_date):
                _schema_date({"trade_date": value if len(value) == 10 else value + "-01"},
                             "trade_date", label, as_of_date, result)
        elif trade_date is not None:
            _schema_date(transaction, "trade_date", label, as_of_date, result)
        if mode in {"complete", "limited"}:
            if transaction.get("role") not in INSIDER_ROLES:
                result.errors.append(f"{label} 缺少可判定的交易主体身份")
            if transaction.get("nature") not in {"active", "other", "unknown"}:
                result.errors.append(f"{label} 缺少主动交易分类")
            if transaction.get("status") not in {"planned", "executed", "completed", "cancelled"}:
                result.errors.append(f"{label} 的交易执行状态无效")
            if transaction.get("nature") == "active" and transaction.get("status") in {"completed", "executed"}:
                if transaction.get("action") not in {"increase", "decrease"}:
                    result.errors.append(f"{label} 缺少实际主动交易方向")
                if not transaction.get("executed_at") or not transaction.get("disclosed_at"):
                    result.errors.append(f"{label} 须登记实际成交日和披露日")
                if dates["executed_at"] and dates["disclosed_at"] and dates["executed_at"] > dates["disclosed_at"]:
                    result.errors.append(f"{label} 的成交披露日不能早于实际成交")
                if dates["executed_from"] and dates["executed_at"] and dates["executed_from"] > dates["executed_at"]:
                    result.errors.append(f"{label} 的成交起日不能晚于实际成交终日")
                if type(transaction.get("shares")) is not int or transaction["shares"] <= 0:
                    result.errors.append(f"{label} 须登记实际成交股数")

    coverage = pack.get("insider_coverage")
    if not isinstance(coverage, dict):
        result.errors.append("insider_coverage 必须是对象")
    else:
        status = coverage.get("status", "complete" if mode == "archive" else None)
        if status not in {"complete", "limited"}:
            result.errors.append("增减持检索须声明覆盖充分或受限")
        start = _schema_date(coverage, "start_date", "insider_coverage", as_of_date, result)
        end = _schema_date(coverage, "end_date", "insider_coverage", as_of_date, result)
        if start and end:
            if end < start:
                result.errors.append("insider_coverage.end_date 不能早于 start_date")
        _validate_source_refs(coverage, "insider_coverage", set(source_index), result)
        if status == "complete":
            if not start or not end:
                result.errors.append("增减持完整覆盖须记录实际检索起止日")
            elif as_of_date:
                earliest_required = max(_years_before(as_of_date, 3), listed_at or date.min)
                if start > earliest_required:
                    message = "高管及实控人增减持检索覆盖不足 3 年"
                    if earliest_required == listed_at:
                        message = "增减持检索未覆盖上市以来的记录"
                    result.errors.append(message)
                if end < as_of_date:
                    result.errors.append("增减持检索未覆盖至研究基准日")
            if not any(source_index.get(ref, {}).get("type") in FILING_SOURCE_TYPES
                       for ref in coverage.get("source_ids") or [] if isinstance(ref, str)):
                result.errors.append("insider_coverage 必须记录已检索的原始来源")
            if mode in {"complete", "limited"} and _exclusion_candidate(_active_window_trades(pack)) \
                    and not _has_bidirectional_insider_source(pack, source_index):
                result.errors.append(
                    "已核实主动交易仅见减持，但覆盖来源未声明双向覆盖（insider_directions "
                    "同时包含 increase 与 decrease），不能据此触发治理否决；请补充双向全量增减持来源"
                )
            if not insider_index and not coverage.get("no_records_statement"):
                result.errors.append("未发现增减持记录时必须填写 no_records_statement")
            if mode != "archive" and any(item.get("nature") == "unknown" for item in insider_index.values()):
                result.errors.append("有交易性质尚未查明时须声明增减持覆盖受限")
            if mode != "archive" and start and any(
                item.get("nature") == "active" and isinstance(item.get("executed_from"), str)
                and isinstance(item.get("executed_at"), str)
                and item["executed_from"][:10] < start.isoformat() <= item["executed_at"][:10]
                for item in insider_index.values()
            ):
                result.errors.append("主动成交区间跨越观察期起点，请取得窗口内成交明细或声明覆盖受限")
        elif status == "limited" and not coverage.get("limitation"):
            result.errors.append("增减持覆盖受限时须说明证据缺口")

    assumption_index = _unique_index(pack.get("assumptions"), "assumptions", result)
    for assumption_id, assumption in assumption_index.items():
        for key in ("name", "scenario", "basis"):
            if not assumption.get(key):
                result.errors.append(f"估值假设 {assumption_id} 缺少 {key}")
        _validate_source_refs(assumption, f"估值假设 {assumption_id}", set(source_index), result)

    conflicts = pack.get("conflicts")
    if not isinstance(conflicts, list):
        result.errors.append("conflicts 必须是数组")
    else:
        for position, conflict in enumerate(conflicts):
            if not isinstance(conflict, dict):
                result.errors.append(f"conflicts[{position}] 必须是对象")
                continue
            for key in ("topic", "source_ids", "resolution_status"):
                if key not in conflict:
                    result.errors.append(f"conflicts[{position}] 缺少 {key}")
            _validate_source_refs(
                conflict, f"conflicts[{position}]", set(source_index), result
            )
            if conflict.get("resolution_status") == "unresolved":
                result.warnings.append(
                    f"未解决的数据冲突：{conflict.get('topic', position)}；受影响结论必须暂停"
                )

    _validate_amount_magnitude(pack, result)
    _validate_forecasts(pack, source_index, as_of_date, result, archived=mode == "archive")
    valuation = pack.get("valuation")
    if mode in {"complete", "limited"} and valuation is not None:
        if not isinstance(valuation, dict) or not valuation.get("unit"):
            result.errors.append(
                "valuation.unit 缺失：估值模型必须显式标注币种和量级"
                "（如 CNY_million、USD_million、CNY、USD），不得依赖隐式默认单位"
            )
        else:
            valuation_currency = str(valuation.get("currency") or "")
            unit = str(valuation["unit"])
            head, _, tail = unit.partition("_")
            if (
                head != valuation_currency
                or (tail or "unit") not in AMOUNT_SCALES
            ):
                result.errors.append(
                    f"valuation.unit {unit} 无法按 valuation.currency "
                    f"{valuation_currency} 归一；应为 {valuation_currency} 或 "
                    f"{valuation_currency}_million、{valuation_currency}_yi 等"
                )

    if mode in {"complete", "limited"}:
        try:
            assess_price(pack)
            if mode == "limited" and valuation is None and as_of_date:
                from operating_model import required
                if required(pack):
                    from operating_model import check_watchlist
                    check_watchlist(pack)
        except (ValueError, TypeError, KeyError, AttributeError) as error:
            result.errors.append(f"价格结论：{error}")
    return result


def _annual_financial_facts(facts):
    for fact in facts:
        if (isinstance(fact, dict) and fact.get("category") == "financial"
                and fact.get("period_type") == "FY"
                and isinstance(fact.get("metric"), str) and isinstance(fact.get("period"), str)):
            yield fact


AMOUNT_SCALES = {"unit": 1, "thousand": 1_000, "million": 1_000_000,
                 "billion": 1_000_000_000, "wan": 10_000, "yi": 100_000_000,
                 "100million": 100_000_000}
FINANCIAL_CALCULATIONS = {
    "gross_margin": ("毛利率", ("gross_profit", "revenue"), "gross_profit / revenue"),
    "net_margin": ("净利率", ("net_profit_parent", "revenue"), "net_profit_parent / revenue"),
    "debt_to_assets": ("资产负债率", ("total_liabilities", "total_assets"), "total_liabilities / total_assets"),
    "roe": ("ROE（净资产收益率）", ("net_profit_parent", "equity_parent", "equity_parent"),
            "net_profit_parent / ((equity_parent_t + equity_parent_t-1) / 2)"),
    "revenue_yoy": ("营业收入同比增速", ("revenue", "revenue"), "revenue_t / revenue_t-1 - 1"),
    "adjusted_net_profit_yoy": ("扣非净利润同比增速", ("adjusted_net_profit", "adjusted_net_profit"),
                               "adjusted_net_profit_t / adjusted_net_profit_t-1 - 1"),
}


def _compatible_amounts(inputs: list[dict]) -> list[float]:
    currencies, values = set(), []
    for fact in inputs:
        match = re.fullmatch(r"([A-Z]{3})(?:_([a-z0-9]+))?", str(fact.get("unit")))
        if not match or (match[2] or "unit") not in AMOUNT_SCALES:
            raise ValueError(f"{fact['id']} 的金额单位无法归一")
        if not finite_number(fact.get("value")):
            raise ValueError(f"{fact['id']} 缺少可计算金额")
        currencies.add(match[1])
        amount = fact["value"] * AMOUNT_SCALES[match[2] or "unit"]
        if not finite_number(amount):
            raise ValueError(f"{fact['id']} 的标准化金额超出范围")
        values.append(float(amount))
    if len(currencies) != 1:
        raise ValueError("计算输入的币种不一致")
    for key in ("scope", "accounting_standard", "comparison_basis"):
        if len({str(fact[key]) for fact in inputs if fact.get(key)}) > 1:
            raise ValueError(f"计算输入的 {key} 不一致")
    return values


def _calculate_financial(metric: str, inputs: list[dict]) -> float | None:
    numerator, denominator, *previous = _compatible_amounts(inputs)
    if metric == "roe":
        denominator = denominator / 2 + previous[0] / 2
    if denominator == 0:
        return None
    result = numerator / denominator
    return result - 1 if metric.endswith("_yoy") else result


def _validate_derived_financial(fact: dict, index: dict[str, dict], result: ValidationResult) -> None:
    metric = fact.get("metric")
    spec = FINANCIAL_CALCULATIONS.get(metric)
    calculation = fact.get("calculation")
    if spec is None or not isinstance(calculation, dict):
        return
    ids = calculation.get("input_fact_ids")
    if not isinstance(ids, list) or any(not isinstance(value, str) or value not in index for value in ids):
        return
    inputs = [index[value] for value in ids]
    if tuple(item.get("metric") for item in inputs) != spec[1]:
        return  # Alternate derivations retain evidence checks and are reviewed against their stated formula.
    try:
        expected = _calculate_financial(metric, inputs)
    except ValueError as error:
        result.errors.append(f"{fact['id']} 无法复算：{error}")
        return
    if expected is None or not finite_number(fact.get("value")) or not math.isclose(
        expected, fact["value"], rel_tol=1e-6, abs_tol=5e-5
    ):
        result.errors.append(f"{fact['id']} 与统一口径复算的结果不一致")


def _derived_fact(
    metric: str,
    label: str,
    period: str,
    value: float,
    unit: str,
    formula: str,
    inputs: list[dict[str, Any]],
) -> dict[str, Any]:
    source_ids = sorted(
        {
            source_id
            for fact in inputs
            for source_id in fact.get("source_ids", [])
        }
    )
    return {
        "id": f"F-{period}-{metric.upper()}",
        "category": "financial",
        "metric": metric,
        "label": label,
        "value": round(value, 10),
        "unit": unit,
        "period": period,
        "period_type": "FY",
        "data_date": inputs[0].get("data_date"),
        "disclosed_at": max(
            (fact.get("disclosed_at") or "" for fact in inputs), default=""
        )
        or None,
        "source_ids": source_ids,
        "source_field": None,
        "status": "calculated",
        "calculation": {
            "formula": formula,
            "input_fact_ids": [fact["id"] for fact in inputs],
        },
        "restated": any(bool(fact.get("restated")) for fact in inputs),
        "confidence": min(
            (fact.get("confidence", "low") for fact in inputs),
            key=lambda value: {"high": 3, "medium": 2, "low": 1, "unresolved": 0}.get(value, 0),
        ),
        "notes": "由事实包中的金融数据字段确定性计算",
    }


def derive_financial_metrics(pack: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    """Return a derived copy. Ambiguous facts must be resolved before calculation."""
    data = json.loads(json.dumps(pack, ensure_ascii=False))
    facts = data.setdefault("facts", [])
    fact_map = {}
    for fact in _annual_financial_facts(facts):
        key = fact["metric"], fact["period"]
        if key in fact_map:
            raise ValueError(f"{key[1]} 的 {key[0]} 存在多个版本，请选定同口径记录")
        fact_map[key] = fact

    periods = sorted(period for metric, period in fact_map if metric == "revenue")
    changes = []
    for period in periods:
        match = re.fullmatch(r"FY(\d{4})", period)
        prior = f"FY{int(match[1]) - 1}" if match else None
        for metric, (label, series, formula) in FINANCIAL_CALCULATIONS.items():
            if (metric, period) in fact_map:
                continue
            keys = [(name, period) for name in series]
            if metric == "roe" or metric.endswith("_yoy"):
                keys[-1] = series[-1], prior
            if not all(key in fact_map for key in keys):
                continue
            inputs = [fact_map[key] for key in keys]
            if not all(fact.get("status") in {"reported", "calculated"} for fact in inputs):
                continue
            ratio = _calculate_financial(metric, inputs)
            if ratio is None:
                continue
            derived = _derived_fact(metric, label, period, ratio, "ratio", formula, inputs)
            facts.append(derived)
            fact_map[(metric, period)] = derived
            changes.append(f"{period}:{metric}")
    return data, changes


def validate_report(report_text: str, pack: dict[str, Any]) -> ValidationResult:
    result = ValidationResult()
    pack_result = validate_fact_pack(pack)
    if pack_result.errors:
        result.errors.append("事实包自身未通过校验，不能作为报告证据底稿")
        result.errors.extend(f"事实包：{error}" for error in pack_result.errors)
        return result
    result.warnings.extend(pack_result.warnings)
    mode = pack["research"].get("delivery_mode", "archive")

    buffett_title = "十、巴菲特十二条准则速览"
    questions_title = "十一、理解检验：五个关键问题"
    legacy_questions_title = "十、理解检验：五个关键问题"
    chapter_headings = list(
        re.finditer(r"^ {0,3}#{1,2}[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$", report_text, re.MULTILINE)
    )
    chapter_titles = [heading[1] for heading in chapter_headings]
    concise = any(
        title in CONCISE_CHAPTERS or title in LEGACY_CONCISE_CHAPTERS for title in chapter_titles
    )
    as_of_date = str(pack["research"].get("as_of_date") or "")
    needs_audit = mode == "complete" and as_of_date >= MENTAL_AUDIT_REQUIRED_FROM
    new_structure = concise and (MENTAL_AUDIT_TITLE in chapter_titles or needs_audit)
    concise_sequence = CONCISE_CHAPTERS if new_structure else LEGACY_CONCISE_CHAPTERS
    expected_chapters = (
        (*concise_sequence, "来源附录")
        if concise
        else (*LEGACY_CHAPTERS, "来源附录")
    )
    required = ("来源附录",) if mode == "limited" else expected_chapters
    if needs_audit and MENTAL_AUDIT_TITLE not in required:
        required = (*required, MENTAL_AUDIT_TITLE)
    for chapter in required:
        if chapter not in chapter_titles:
            result.errors.append(f"报告缺少章节：{chapter}")
    if mode == "complete":
        if as_of_date >= AI_IMPACT_REQUIRED_FROM:
            _validate_ai_impact(report_text, chapter_headings, chapter_titles, result)
        _validate_industry_background(
            report_text, chapter_headings, chapter_titles, result,
            chapter="一、生意与行业" if concise else "一、公司如何赚钱",
        )
    numbered_items = re.compile(r"^ {0,3}([0-9]{1,9})[.)][ \t]+\S", re.MULTILINE)
    if mode != "archive":
        official_order = (
            (TOP_CONCLUSION, *expected_chapters)
            if concise
            else (TOP_CONCLUSION, *expected_chapters[:-1], buffett_title, questions_title, "来源附录")
        )
        present = [title for title in chapter_titles if title in official_order]
        if present != [title for title in official_order if title in present]:
            result.errors.append("报告章节必须按规范顺序编排且不能重复")
        _validate_report_blocks(
            report_text, pack, chapter_headings, result,
            blocks=CONCISE_REPORT_BLOCKS if concise else REPORT_BLOCKS,
        )
        _validate_insider_claims(report_text, pack, result)
        _validate_highlights(report_text, result)
    if concise:
        if mode != "archive":
            _validate_concise_structure(report_text, chapter_headings, chapter_titles, result)
            _validate_buffett_check(report_text, chapter_headings, chapter_titles, result)
            if MENTAL_AUDIT_TITLE in chapter_titles:
                _validate_mental_audit_chapter(report_text, chapter_headings, chapter_titles, result)
            if mode == "complete" and as_of_date >= ACCOUNTING_FLAGS_REQUIRED_FROM:
                _validate_accounting_flags(report_text, chapter_headings, chapter_titles, result)
            _validate_conciseness(report_text, chapter_headings, chapter_titles, result)
    elif (
        mode == "archive"
        and legacy_questions_title in chapter_titles
        and buffett_title not in chapter_titles
        and questions_title not in chapter_titles
    ):
        questions_title = legacy_questions_title
    elif buffett_title not in chapter_titles:
        if mode != "limited":
            result.errors.append(f"报告缺少章节：{buffett_title}")
    else:
        buffett_index = chapter_titles.index(buffett_title)
        neighbors = chapter_titles[max(0, buffett_index - 1) : buffett_index + 2]
        if mode != "limited" and neighbors != ["九、结论与跟踪清单", buffett_title, questions_title]:
            result.errors.append("巴菲特准则章必须位于结论与理解检验之间")
        next_index = buffett_index + 1
        buffett_end = (
            chapter_headings[next_index].start() if next_index < len(chapter_headings) else len(report_text)
        )
        buffett_text = report_text[chapter_headings[buffett_index].end() : buffett_end]
        if [int(number) for number in numbered_items.findall(buffett_text)] != list(range(1, 13)):
            result.errors.append("巴菲特准则章必须按 1–12 连续编号逐题作答")

    questions_index = next(
        (index for index, heading in enumerate(chapter_headings) if heading[1] == questions_title),
        None,
    )
    if not concise:
        if questions_index is None:
            if mode != "limited":
                result.errors.append(f"报告缺少章节：{questions_title}")
        else:
            following = chapter_headings[questions_index + 1 :]
            if not following or following[0][1] not in {"来源附录", LEGACY_CONCLUSION}:
                result.errors.append("理解检验章必须紧接在来源附录之前，结论已放在开篇")
            questions_end = following[0].start() if following else len(report_text)
            questions_text = report_text[chapter_headings[questions_index].end() : questions_end]
            questions = numbered_items.findall(questions_text)
            if len(questions) != 5:
                result.errors.append(f"理解检验章必须包含 5 个编号题目，实际为 {len(questions)} 个")

    if mode != "archive":
        _validate_top_conclusion(report_text, chapter_headings, chapter_titles, result)
        _validate_moat_tier(report_text, pack, result)
        if chapter_titles and chapter_titles[-1] != "来源附录":
            result.errors.append("来源附录必须是报告末节，结论与正文不得排在其后")
    elif LEGACY_CONCLUSION in chapter_titles:
        legacy_index = chapter_titles.index(LEGACY_CONCLUSION)
        trailing = chapter_titles[legacy_index + 1:]
        if trailing != ["来源附录"]:
            result.errors.append("价格吸引力结论必须紧接在来源附录之前，来源附录作为报告末节")
        elif not report_text[chapter_headings[legacy_index].end():
                             chapter_headings[legacy_index + 1].start()].strip():
            result.errors.append("价格吸引力结论缺少明确判断及依据")
    elif questions_title != legacy_questions_title:
        result.warnings.append(f"报告缺少末节：{LEGACY_CONCLUSION}。新版报告须给出判断及依据")

    if mode == "archive" and ("研究日期" not in report_text or "最新财报期间" not in report_text):
        result.errors.append("报告前置说明缺少研究日期或最新财报期间")

    known_ids = {
        "F": {item.get("id") for item in pack.get("facts", []) if isinstance(item, dict)},
        "P": {item.get("id") for item in pack.get("products", []) if isinstance(item, dict)},
        "REL": {
            item.get("id") for item in pack.get("relationships", []) if isinstance(item, dict)
        },
        "INS": {
            item.get("id")
            for item in pack.get("insider_transactions", [])
            if isinstance(item, dict)
        },
        "S": {item.get("id") for item in pack.get("sources", []) if isinstance(item, dict)},
    }
    cited_ids: dict[str, set[str]] = {kind: set() for kind in known_ids}
    for kind, evidence_id in EVIDENCE_TAG_RE.findall(report_text):
        cited_ids[kind].add(evidence_id)
        if evidence_id not in known_ids[kind]:
            result.errors.append(f"报告引用了事实包中不存在的证据标签：[{kind}:{evidence_id}]")

    fiscal_years = sorted(
        {
            fact.get("period")
            for fact in pack.get("facts", [])
            if isinstance(fact, dict)
            and fact.get("category") == "financial"
            and fact.get("period_type") == "FY"
            and fact.get("metric") == "revenue"
        }
    )[-5:]
    if mode == "archive" and len(fiscal_years) >= 3:
        for period in fiscal_years:
            if period not in report_text and period.removeprefix("FY") not in report_text:
                result.errors.append(f"报告未展示事实包中的完整财年：{period}")

    required_labels = {
        "revenue": ("营收", ("营收", "营业收入")),
        "gross_margin": ("毛利率", ("毛利率",)),
        "net_margin": ("净利率", ("净利率",)),
        "roe": ("ROE（净资产收益率）", ("ROE", "净资产收益率")),
        "debt_to_assets": ("资产负债率", ("资产负债率",)),
        "adjusted_net_profit": ("扣非净利润", ("扣非净利润", "扣除非经常性损益后净利润")),
        "cfo": ("经营活动现金流", ("经营活动现金流", "经营现金流量净额")),
        "cfi": ("投资活动现金流", ("投资活动现金流", "投资现金流量净额")),
        "cff": ("筹资活动现金流", ("筹资活动现金流", "筹资现金流量净额")),
    }
    for metric, (label, aliases) in (required_labels.items() if mode == "archive" else []):
        metric_fact_ids = {
            fact.get("id")
            for fact in pack.get("facts", [])
            if isinstance(fact, dict)
            and fact.get("category") == "financial"
            and fact.get("period_type") == "FY"
            and fact.get("metric") == metric
        }
        if not any(alias in report_text for alias in aliases):
            result.errors.append(f"报告财务趋势缺少指标名称：{label}")
        uncited = metric_fact_ids - cited_ids["F"]
        if uncited:
            result.errors.append(
                f"报告未用 [F:事实ID] 引用 {label} 的全部年度事实：{', '.join(sorted(uncited))}"
            )

    uncited_products = known_ids["P"] - cited_ids["P"]
    if uncited_products:
        result.errors.append(
            "报告未引用全部产品或服务记录：" + ", ".join(sorted(uncited_products))
        )
    relationships = pack.get("relationships", [])
    uncited_relationships = known_ids["REL"] - cited_ids["REL"]
    if relationships and uncited_relationships:
        result.errors.append(
            "报告未引用全部客户或上下游关系："
            + ", ".join(sorted(uncited_relationships))
        )
    transactions = pack.get("insider_transactions", [])
    if transactions:
        uncited_transactions = known_ids["INS"] - cited_ids["INS"]
        if uncited_transactions:
            result.errors.append(
                "报告未引用全部增减持记录：" + ", ".join(sorted(uncited_transactions))
            )
    elif mode == "archive" and "未发现" not in report_text and "无记录" not in report_text:
        result.errors.append("事实包无增减持记录，报告必须说明检索后未发现记录及限制")

    unresolved_conflicts = [
        item
        for item in pack.get("conflicts", [])
        if isinstance(item, dict) and item.get("resolution_status") == "unresolved"
    ]
    if unresolved_conflicts and "暂停" not in report_text:
        result.errors.append("事实包存在未解决冲突，报告没有明确暂停受影响结论")

    if re.search(r"\b(?:TBD|TODO)\b|待补充|待填写", report_text, re.IGNORECASE):
        result.errors.append("报告包含未完成占位符")

    if not cited_ids["S"]:
        result.warnings.append("报告未使用 [S:来源ID] 标签；来源附录的机器校验能力有限")

    return result


ZERO_INCREASE_CLAIM_RE = re.compile(
    r"(?:零增持|从未增持|未曾增持|无增持|并无增持|"
    r"(?:没有|未)(?:过|曾|有)?(?:一次|一笔|任何|任一笔)?(?:主动)?增持|"
    r"未(?:发现|见|取得)(?:任何|一笔)?(?:主动)?增持|"
    r"0\s*笔(?:已执行的?)?(?:主动)?增持|增持\s*0(?:\.0+)?\s*股|"
    r"仅(?:有|为)?(?:主动)?减持|只有(?:主动)?减持|全部(?:为|是)(?:主动)?减持|清一色减持)"
)
ZERO_DECREASE_CLAIM_RE = re.compile(
    r"(?:零减持|从未减持|未曾减持|无减持|并无减持|"
    r"(?:没有|未)(?:过|曾|有)?(?:一次|一笔|任何|任一笔)?(?:主动)?减持|"
    r"未(?:发现|见|取得)(?:任何|一笔)?(?:主动)?减持|"
    r"0\s*笔(?:已执行的?)?(?:主动)?减持|减持\s*0(?:\.0+)?\s*股|"
    r"仅(?:有|为)?(?:主动)?增持|只有(?:主动)?增持|全部(?:为|是)(?:主动)?增持|清一色增持)"
)
_CLAIM_QUOTES = "「“\"'『"
_CLAIM_NEGATION_RE = re.compile(r"(?:并非|不是|而非|而不是|未触发|不构成|不存在|不能写|不得写|不能说|并未|没有写)$")


_CLAIM_SUFFIX_HEDGES = ("公开检索", "非完整", "不保证", "无法确认", "未经核实", "未经审计", "未完整")


def _claim_is_hedged(text: str, start: int, end: int) -> bool:
    if start > 0 and text[start - 1] in _CLAIM_QUOTES:
        return True
    line_start = text.rfind("\n", 0, start) + 1
    if text[line_start:start].lstrip().startswith("#"):
        return True
    prefix = text[max(0, start - 12):start]
    if _CLAIM_NEGATION_RE.search(prefix):
        return True
    suffix = text[end:end + 20]
    return any(word in suffix for word in _CLAIM_SUFFIX_HEDGES)


def _sentence_around(text: str, start: int, end: int) -> str:
    left = max(text.rfind(char, 0, start) for char in "。；;\n") + 1
    rights = [index for char in "。；;\n" if (index := text.find(char, end)) != -1]
    right = min(rights) if rights else len(text)
    return text[left:right]


def _person_aliases(name: str) -> set[str]:
    aliases = {name}
    short = re.sub(r"^(?:深圳|北京|上海|广州|杭州|成都|宁波|苏州|江苏|浙江|广东|中国)", "", name)
    short = re.sub(
        r"(?:发展有限公司|股份有限公司|有限责任公司|有限公司|合伙企业（有限合伙）|合伙企业\(有限合伙\))$",
        "", short,
    )
    if len(short) >= 2:
        aliases.add(short)
    return aliases


def _claim_is_scoped_to_subject(sentence: str, pack: dict, kind: str, trades: list[dict]) -> bool:
    """句子只谈某个具名主体或「董监高／控股股东」时，反向交易来自其他主体不算矛盾。"""
    names = [
        str(item.get("person")) for item in pack.get("insider_transactions") or []
        if isinstance(item, dict) and isinstance(item.get("person"), str) and item.get("person")
    ]
    mentioned = {
        name for name in dict.fromkeys(names)
        if any(alias in sentence for alias in _person_aliases(name))
    }
    roles_by_person = {
        str(item.get("person")): item.get("role")
        for item in pack.get("insider_transactions") or [] if isinstance(item, dict)
    }
    controlling_mentioned = {
        name for name in mentioned if roles_by_person.get(name) in CONTROLLING_ROLES
    }
    if controlling_mentioned:
        return not any(
            item.get("action") == kind and item.get("person") in controlling_mentioned
            for item in trades
        )
    if mentioned:
        return not any(
            item.get("action") == kind and item.get("person") in mentioned for item in trades
        )
    if any(word in sentence for word in ("控股股东", "实际控制人", "实控人")):
        if any(item.get("action") == kind and item.get("role") in CONTROLLING_ROLES for item in trades):
            return False
        return True
    if any(word in sentence for word in ("董监高", "董事", "监事", "高级管理人员", "高管")):
        insider_roles = {"director", "independent_director", "supervisor", "executive"}
        if any(item.get("action") == kind and item.get("role") in insider_roles for item in trades):
            return False
        return True
    roles = {item.get("role") for item in trades if item.get("action") == kind}
    return bool(roles) and roles <= {"related_party", "acting_in_concert"}


def _validate_insider_claims(report: str, pack: dict, result: ValidationResult) -> None:
    """「零增持／只有减持」类绝对表述须与底稿一致，且由双向全量来源支撑。"""
    coverage = pack.get("insider_coverage") or {}
    bidirectional = coverage.get("status") == "complete" and _has_bidirectional_insider_source(pack)
    trades = _active_window_trades(pack)
    for kind, pattern in (("increase", ZERO_INCREASE_CLAIM_RE), ("decrease", ZERO_DECREASE_CLAIM_RE)):
        claims = [
            match.group(0) for match in pattern.finditer(report)
            if not _claim_is_hedged(report, match.start(), match.end())
            and not _claim_is_scoped_to_subject(
                _sentence_around(report, match.start(), match.end()), pack, kind, trades
            )
        ]
        if not claims:
            continue
        opposite = [item for item in trades if item.get("action") == kind]
        direction = "增持" if kind == "increase" else "减持"
        if opposite:
            sample = opposite[0].get("id") or opposite[0].get("person") or ""
            result.errors.append(
                f"报告出现「{claims[0]}」类绝对表述，但事实包登记了 {len(opposite)} 笔已执行主动{direction}"
                f"（如 {sample}），与底稿矛盾"
            )
        elif not bidirectional:
            result.errors.append(
                f"报告出现「{claims[0]}」类绝对表述，但 insider_coverage 未提供声明双向覆盖"
                "（insider_directions 同时包含 increase 与 decrease）的完整来源，不能下零增持/只有减持结论"
            )


HIGHLIGHT_TAG = re.compile(r"==([^=\n]+?)==")


def _validate_highlights(report: str, result: ValidationResult) -> None:
    """关键句高亮：数量、长度、位置与必标点位。

    只对带「买入本质上是在赌」五字段块的报告生效；该块缺失由结构校验负责，
    这里不重复报错，也避免结构性样本被高亮规则误伤。
    """
    if "买入本质上是在赌" not in report:
        return
    if report.count("==") % 2:
        result.errors.append("关键句高亮 == 未闭合，须用一对 == 包住一句判断")
        return
    marks = [match for match in HIGHLIGHT_TAG.finditer(report)]
    if not 2 <= len(marks) <= 20:
        result.errors.append(
            f"关键句高亮 {len(marks)} 处，至少 2 处（赌注与核心赌注），上限 20 处：少了重点不突出，多了等于没标")
    for match in marks:
        text = match.group(1).strip()
        if len(text) < 10:
            result.errors.append(f"高亮句过短：「{text}」，至少 10 字，避免把词当句标")
        elif len(text) > 160:
            result.errors.append(f"高亮句过长（{len(text)} 字），请截到一句判断，不超过 160 字")
        if any(mark in text for mark in ("**", "|", "#")):
            result.errors.append(f"高亮句不能含粗体、表格或标题符号：「{text[:20]}…」")
        line_start = report.rfind("\n", 0, match.start()) + 1
        line = report[line_start:report.find("\n", match.start())]
        if re.match(r"^ {0,3}#{1,6}[ \t]", line):
            result.errors.append("标题行不能高亮，高亮只用于正文判断句")
        if line.lstrip().startswith("|"):
            result.errors.append("表格单元格不能高亮，高亮只用于正文判断句")
    bet_lines = [line for line in report.splitlines() if "买入本质上是在赌" in line]
    if not any("==" in line for line in bet_lines):
        result.errors.append("结论速览「买入本质上是在赌」首句须用 == 高亮")
    core_bet = []
    for line in report.splitlines():
        stripped = re.sub(r"^[>\-\s]+", "", line)
        if re.match(r"^(核心赌注一句话|\*\*核心赌注)[：:]", stripped):
            core_bet.append(line)
    if core_bet and not any("==" in line for line in core_bet):
        result.errors.append("核心赌注那句话须用 == 高亮")


def _validate_report_blocks(report, pack, headings, result, blocks=None):
    titles = [heading[1] for heading in headings]
    blocks = blocks or REPORT_BLOCKS
    first_chapter = next((heading.start() for heading in headings
                          if heading[1] in {TOP_CONCLUSION, "来源附录"}
                          or re.match(r"[一二三四五六七八九十]+、", heading[1])), len(report))
    introductory = report[:first_chapter]
    if report.count(RESEARCH_SCOPE) != 1 or not re.search(
        rf"^{re.escape(RESEARCH_SCOPE)}[ \t]*$", introductory, re.MULTILINE
    ):
        result.errors.append("报告开头须使用独立的 {{research_scope}} 生成研究口径")
    if re.search(r"(?:研究日期|最新财报期间|行情时点|行情截至|当前价格|现价|当前总市值|总市值)[ \t*]*[：:]",
                 introductory):
        result.errors.append("开头的行情和研究时点由 {{research_scope}} 生成，避免手动填写重复值")
    for block, chapter in blocks.items():
        marker = "{{" + block + "}}"
        required = chapter in titles or block == "price_conclusion"
        required = required or (block == "financial_summary" and any(_annual_financial_facts(pack["facts"])))
        required = required or (block == "valuation_summary" and pack.get("valuation") is not None)
        required = required or (block == "governance_conclusion" and governance_screen(pack)[0] == "exclude")
        candidates = list(re.finditer(rf"^\s*{re.escape(marker)}[ \t]*$", report, re.MULTILINE))
        if len(candidates) != int(required) or report.count(marker) != int(required):
            result.errors.append(f"{chapter} 的 {marker} 与实际交付内容不匹配")
            continue
        if not required:
            continue
        if chapter not in titles:
            result.errors.append(f"报告缺少生成内容所属章节：{chapter}")
            continue
        index = titles.index(chapter)
        end = headings[index + 1].start() if index + 1 < len(headings) else len(report)
        body = report[headings[index].end():end].strip()
        if not headings[index].end() <= candidates[0].end() <= end:
            result.errors.append(f"{marker} 须位于{chapter}")
        if block == "price_conclusion" and not body.startswith(marker):
            result.errors.append(f"开篇结论须以 {marker} 生成的价格判断开头")
        if block == "governance_conclusion" and not body.startswith(marker):
            result.errors.append("增减持判断须位于结论章首行")


FOLD_BLOCK_RE = re.compile(
    r"^ {0,3}:::details[ \t]+[^\n]+\n.*?^ {0,3}:::[ \t]*$",
    re.MULTILINE | re.DOTALL,
)


def _strip_fold_blocks(text: str) -> str:
    return FOLD_BLOCK_RE.sub("", text)


def _visible_chars(text: str) -> int:
    """预算按可见正文估算：不计证据标签、Markdown 标记、分隔线与空白。"""
    clean = re.sub(r"\[(?:F|P|REL|INS|S):[^\]]+\]", "", text)
    clean = re.sub(r"(?m)^\s*\|?\s*:?-{3,}.*$", "", clean)
    clean = re.sub(r"[\s#*_`>|:\-]+", "", clean)
    return len(clean)


def _validate_concise_structure(report: str, headings, titles, result: ValidationResult) -> None:
    """简洁版：第七章保留巴菲特十二条，第八章保留理解检验，均可用折叠块收起。"""
    if "七、巴菲特标准体检" in titles:
        index = titles.index("七、巴菲特标准体检")
        start = headings[index].end()
        end = headings[index + 1].start() if index + 1 < len(headings) else len(report)
        body = report[start:end]
        subsections = list(re.finditer(r"^ {0,3}#{3,6}[ \t]+(.+?)[ \t]*$", body, re.MULTILINE))
        buffett = next(
            (
                body[heading.end():(subsections[position + 1].start() if position + 1 < len(subsections) else len(body))]
                for position, heading in enumerate(subsections)
                if re.search(r"巴菲特十二条", heading[1])
            ),
            None,
        )
        if buffett is None:
            result.errors.append("第七章须含小节「### 巴菲特十二条准则速览」")
        else:
            numbered = [int(number) for number in re.findall(r"^ {0,3}(\d{1,2})[.)][ \t]+\S", buffett, re.MULTILINE)]
            table_rows = [int(number) for number in re.findall(r"^\|\s*\*{0,2}(\d{1,2})\*{0,2}\s*\|", buffett, re.MULTILINE)]
            if numbered != list(range(1, 13)) and table_rows != list(range(1, 13)):
                result.errors.append("巴菲特十二条须以 1–12 连续编号或编号表格逐题作答")

    core_title = next(
        (title for title in (CORE_BET_TITLE, LEGACY_CORE_BET_TITLE) if title in titles), None
    )
    if core_title is not None:
        index = titles.index(core_title)
        start = headings[index].end()
        end = headings[index + 1].start() if index + 1 < len(headings) else len(report)
        body = report[start:end]
        subsections = list(re.finditer(r"^ {0,3}#{3,6}[ \t]+(.+?)[ \t]*$", body, re.MULTILINE))
        questions = next(
            (
                body[heading.end():(subsections[position + 1].start() if position + 1 < len(subsections) else len(body))]
                for position, heading in enumerate(subsections)
                if re.search(r"理解检验", heading[1])
            ),
            None,
        )
        if questions is None:
            result.errors.append(f"{core_title}须含小节「### 理解检验：五个关键问题」")
        else:
            numbered = re.findall(r"^ {0,3}([0-9]{1,2})[.)][ \t]+\S", questions, re.MULTILINE)
            if len(numbered) != 5:
                result.errors.append(f"理解检验须包含 5 个编号题目，实际为 {len(numbered)} 个")

    fold_depth = 0
    for line in report.splitlines():
        if re.match(r"^ {0,3}:::details[ \t]+\S", line):
            if fold_depth:
                result.errors.append("折叠块不能嵌套，请拆成并列的 :::details 块")
            fold_depth += 1
        elif re.match(r"^ {0,3}:::[ \t]*$", line):
            fold_depth -= 1
            if fold_depth < 0:
                result.errors.append("::: 结束标记没有对应的 :::details")
                fold_depth = 0
    if fold_depth:
        result.errors.append(":::details 折叠块缺少结束标记 :::")


MENTAL_AUDIT_SECTIONS = ("基本面审查", "行业审查", "未来审查")
MENTAL_AUDIT_CONCLUSION_RE = re.compile(
    r"^\*\*思维模型审查结论：\*\*[ \t]*(不改变投资结论|需下调投资结论|需上调投资结论)", re.MULTILINE
)
AUDIT_RELEVANCE_RE = re.compile(r"\b(?:Material|Secondary)\b")
AUDIT_MODEL_ID_RE = re.compile(r"(?<![\d.])\d{3}(?![\d.])")


def _subsections(body: str) -> list[tuple[str, str]]:
    matches = list(re.finditer(r"^ {0,3}#{3,6}[ \t]+(.+?)[ \t]*$", body, re.MULTILINE))
    return [
        (match[1], body[match.end(): (matches[idx + 1].start() if idx + 1 < len(matches) else len(body))])
        for idx, match in enumerate(matches)
    ]


def _validate_ai_impact(report: str, headings, titles, result: ValidationResult) -> None:
    chapter = "五、增长与关键变量"
    if chapter not in titles:
        result.errors.append(f"完整报告须在「{chapter}」分析「{AI_IMPACT_TITLE}」")
        return
    index = titles.index(chapter)
    end = headings[index + 1].start() if index + 1 < len(headings) else len(report)
    sections = _subsections(report[headings[index].end():end])
    impact = [body for title, body in sections if title == AI_IMPACT_TITLE]
    if len(impact) != 1:
        result.errors.append(f"第五章须有且仅有一个「### {AI_IMPACT_TITLE}」小节")
    elif not AI_IMPACT_RE.search(impact[0]):
        result.errors.append(f"「{AI_IMPACT_TITLE}」须写 **净影响：** 利好／利空／双向／中性／证据不足之一，并说明原因")


def _validate_mental_audit_chapter(report: str, headings, titles, result: ValidationResult) -> None:
    """第八章思维模型审查：结论前置固定行，三节覆盖基本面/行业/未来，模型带相关性与证伪条件。"""
    if MENTAL_AUDIT_TITLE not in titles:
        return
    index = titles.index(MENTAL_AUDIT_TITLE)
    start = headings[index].end()
    end = headings[index + 1].start() if index + 1 < len(headings) else len(report)
    body = report[start:end]
    match = MENTAL_AUDIT_CONCLUSION_RE.search(body)
    if match is None:
        result.errors.append(
            "第八章须在章首写固定行「**思维模型审查结论：** 不改变投资结论／需下调投资结论／需上调投资结论」"
        )
    elif match[1] != "不改变投资结论" and "已同步" not in body:
        result.errors.append("思维模型审查结论为需调整时，须写明已同步更新结论速览与第六章")
    subsections = _subsections(body)
    for name in MENTAL_AUDIT_SECTIONS:
        section = next((content for title, content in subsections if name in title), None)
        if section is None:
            result.errors.append(f"第八章须含小节「### {name}」")
            continue
        if _visible_chars(_strip_fold_blocks(section)) < 120:
            result.errors.append(f"第八章「{name}」内容过少，须给出至少 2 个模型的机制与证据")
        if len(AUDIT_RELEVANCE_RE.findall(section)) < 2:
            result.errors.append(f"第八章「{name}」须至少给出 2 个模型的相关性判断（Material／Secondary）")
        if len(AUDIT_MODEL_ID_RE.findall(section)) < 2:
            result.errors.append(f"第八章「{name}」须至少点名 2 个模型编号（如 095）")
        if "证伪条件" not in section:
            result.errors.append(f"第八章「{name}」须给出至少 1 条可观察的证伪条件")
        if not EVIDENCE_TAG_RE.search(section):
            result.errors.append(f"第八章「{name}」须引用前文证据编号（[F:…] 或 [S:…]）")
    unknown = next((content for title, content in subsections if "关键未知" in title), None)
    if unknown is None:
        result.errors.append("第八章须含小节「### 关键未知与偏差自检」")
    elif "偏差" not in unknown:
        result.errors.append("第八章「关键未知与偏差自检」须写出分析者自身最可能犯的偏差")
    plain = _strip_fold_blocks(body)
    if len(AUDIT_RELEVANCE_RE.findall(plain)) < 6:
        result.errors.append("第八章思维模型审查须至少给出 6 个模型的相关性判断（Material／Secondary）")
    if len(re.findall("证伪", plain)) < 3:
        result.errors.append("第八章思维模型审查须至少给出 3 条证伪条件")
    if len(EVIDENCE_TAG_RE.findall(plain)) < 3:
        result.errors.append("第八章思维模型审查须至少引用 3 个前文证据编号")


BUFFETT_LABELS = ("符合（有瑕疵）", "符合", "好公司等价格", "能力圈外", "不符合", "数据不足")


def _validate_accounting_flags(report: str, headings, titles, result: ValidationResult) -> None:
    """财务质量章须单列「财务美化与造假风险标注」：固定结论行、十项数值+判定、触发项要量化。"""
    chapter = "三、财务质量与资本效率"
    if chapter not in titles:
        return
    index = titles.index(chapter)
    start = headings[index].end()
    end = headings[index + 1].start() if index + 1 < len(headings) else len(report)
    body = report[start:end]
    heading = re.search(
        rf"^ {{0,3}}#{{3,6}}[ \t]+(?:[\d.]+[ \t]*)?{ACCOUNTING_FLAGS_TITLE}[ \t]*$",
        body,
        re.MULTILINE,
    )
    if heading is None:
        result.errors.append(f"「{chapter}」须含小节「### {ACCOUNTING_FLAGS_TITLE}」")
        return
    rest = body[heading.end():]
    next_heading = re.search(r"^ {0,3}#{1,6}[ \t]+", rest, re.MULTILINE)
    section = rest[:next_heading.start()] if next_heading else rest
    conclusion = ACCOUNTING_FLAG_CONCLUSION_RE.search(section)
    if conclusion is None:
        result.errors.append(
            "财务美化与造假风险标注须写固定结论行「**财务美化与造假风险标注：** 未见异常／关注（N 项）／高风险（N 项异常）」"
        )
    else:
        level = conclusion[1]
        if level in {"关注", "高风险"} and not re.search(r"剔除|调整后", section):
            result.errors.append(
                f"财务美化与造假风险标注结论为「{level}」，须写明金额、占比及剔除后的净利润、ROE 或经营现金流"
            )
        if level == "高风险":
            data_lines = [line for line in section.splitlines() if ACCOUNTING_FLAGS_TITLE not in line]
            has_abnormal = any(
                re.search(r"(?:\|[ \t]*\**异常\**[ \t]*\||(?:判定|结果)[ \t]*[：:]?[ \t]*\**异常\**|判为「异常」)", line)
                for line in data_lines
            )
            watch_rows = sum(
                1
                for line in data_lines
                if re.search(r"(?:\|[ \t]*\**关注\**[ \t]*\||(?:判定|结果)[ \t]*[：:]?[ \t]*\**关注\**|判为「关注」)", line)
            )
            if not has_abnormal and watch_rows < 2:
                result.errors.append("财务美化与造假风险标注结论为高风险，但核对表没有任何一项判为「异常」且不足 2 项「关注」")
    lines = [line for line in section.splitlines() if ACCOUNTING_FLAGS_TITLE not in line]
    missing = []
    for name, alternatives in ACCOUNTING_FLAG_ITEMS:
        found = any(
            any(judgement in line for judgement in ACCOUNTING_FLAG_JUDGEMENTS)
            and any(all(word in line for word in words) for words in alternatives)
            for line in lines
        )
        if not found:
            missing.append(name)
    if missing:
        result.errors.append(
            "财务美化与造假风险标注缺少数值加五档判定的必查项："
            + "、".join(missing)
            + "（每项须给出 正常／关注／异常／不适用／无法判断 之一）"
        )
    if not EVIDENCE_TAG_RE.search(section):
        result.errors.append("财务美化与造假风险标注须引用 [F:…] 或 [S:…] 证据编号")


def _validate_buffett_check(report: str, headings, titles, result: ValidationResult) -> None:
    """巴菲特体检：开篇给标签与总分，第七章正文保留四关、五维分数与流程证据。"""
    if TOP_CONCLUSION not in titles:
        return
    top_idx = titles.index(TOP_CONCLUSION)
    top_end = headings[top_idx + 1].start() if top_idx + 1 < len(headings) else len(report)
    top_body = report[headings[top_idx].end():top_end]
    line_match = re.search(r"(?m)^.*巴菲特标准.*$", top_body)
    if not line_match:
        result.errors.append("结论速览须写「**巴菲特标准：** 标签（五维 xx/100）」，并注明不替代投资结论")
        return
    line = line_match.group(0)
    label_match = re.search(
        r"巴菲特标准[ \t*]*[：:][ \t*]*(" + "|".join(re.escape(item) for item in BUFFETT_LABELS) + ")",
        line,
    )
    if not label_match:
        result.errors.append("结论速览的巴菲特标准须使用固定五选一标签：符合 / 好公司等价格 / 能力圈外 / 不符合 / 数据不足")
    score_match = re.search(r"五维[^\d]{0,12}(\d{1,3})\s*/\s*100", line)
    if not score_match:
        result.errors.append("结论速览的巴菲特标准须写五维总分（xx/100）")
    top_label = label_match.group(1) if label_match else ""
    top_score = int(score_match.group(1)) if score_match else None
    if top_label in {"符合", "符合（有瑕疵）"} and re.search(r"投资结论[ \t*]*[：:][ \t*]*不考虑", top_body):
        result.errors.append("巴菲特标准为「符合」时，不能同时给出「投资结论：不考虑」")

    chapter = "七、巴菲特标准体检"
    if chapter not in titles:
        return
    index = titles.index(chapter)
    start = headings[index].end()
    end = headings[index + 1].start() if index + 1 < len(headings) else len(report)
    body = report[start:end]
    section = _strip_fold_blocks(body)
    if not section.strip():
        result.errors.append("第七章「巴菲特标准体检」正文为空")
        return
    for gate in ("能力圈", "生意质量", "管理层", "价格"):
        if gate not in section:
            result.errors.append(f"巴菲特标准体检缺少闸门：{gate}")
    if re.search(r"能力圈[^\n|]*\|[^\n|]*(?:通过|不通过)", section):
        result.errors.append("能力圈只评可理解性，不得写「能力圈通过／不通过」；是否在能力圈内由读者自判")
    if not re.search(r"(?:自行判断|由你判断|自判)", section):
        result.errors.append("巴菲特标准体检须注明：是否在你的能力圈内由你判断")
    dims = {
        "可理解性": ("10", r"(?:可理解性|能力圈)\s*(\d{1,2})\s*/\s*10"),
        "生意质量": ("25", r"生意质量\s*(\d{1,2})\s*/\s*25"),
        "资本回报": ("20", r"资本回报\s*(\d{1,2})\s*/\s*20"),
        "管理层": ("20", r"管理层\s*(\d{1,2})\s*/\s*20"),
        "价格": ("25", r"价格\s*(\d{1,2})\s*/\s*25"),
    }
    parsed = {}
    for name, (denom, pattern) in dims.items():
        match = re.search(pattern, section)
        if not match:
            result.errors.append(f"巴菲特标准体检缺少五维分项：{name} x/{denom}")
            continue
        parsed[name] = int(match.group(1))
        if parsed[name] > int(denom):
            result.errors.append(f"巴菲特标准体检的 {name} 分项超过满分 {denom}")
    total_match = re.search(r"五维评分[ \t*]*[：:][ \t*]*\*{0,2}(\d{1,3})\s*/\s*100", section)
    if not total_match:
        result.errors.append("巴菲特标准体检缺少「五维评分：xx/100」")
    else:
        total = int(total_match.group(1))
        if parsed and sum(parsed.values()) != total:
            result.errors.append(f"巴菲特标准体检五维总分 {total} 与分项合计 {sum(parsed.values())} 不一致")
        if top_score is not None and total != top_score:
            result.errors.append(f"结论速览巴菲特总分 {top_score} 与第七章五维评分 {total} 不一致")
        if top_label in {"符合", "符合（有瑕疵）"} and re.search(r"(?:否决|不通过)", section):
            result.errors.append("巴菲特标准为「符合」但四关表出现否决或不通过")
    lowered = section.lower()
    if "owner earnings" not in lowered:
        result.errors.append("巴菲特标准体检须写明 owner earnings 口径与数值")
    if "反向" not in section:
        result.errors.append("巴菲特标准体检须给出反向 DCF／反向估值结果")
    if "安全边际" not in section:
        result.errors.append("巴菲特标准体检须给出安全边际与价格条件")
    if top_label == "不符合" and not re.search(r"(?:否决|不通过)", section):
        result.errors.append("巴菲特标准为不符合，但四关表没有对应的否决或不通过记录")


def _validate_conciseness(report: str, headings, titles, result: ValidationResult) -> None:
    """简洁版预算：正文 8000–13000 字（硬上限 13500）；折叠明细与来源附录不计入。"""
    appendix = next((i for i, title in enumerate(titles) if title == "来源附录"), None)
    main_end = headings[appendix].start() if appendix is not None else len(report)
    main_text = _strip_fold_blocks(report[:main_end])
    total = _visible_chars(main_text)
    if total > 13500:
        result.errors.append(f"正文超出简洁预算：约 {total} 字，上限 13500 字（折叠明细与来源附录不计）")
    elif total > 12000:
        result.warnings.append(f"正文接近简洁预算上限：约 {total} 字，建议压到 12000 字以内")
    elif total < 5500:
        result.warnings.append(f"正文仅约 {total} 字，确认关键证据没有因压缩被删掉")

    def chapter_chars(title: str) -> int:
        if title not in titles:
            return 0
        idx = titles.index(title)
        start = headings[idx].end()
        end = headings[idx + 1].start() if idx + 1 < len(headings) else len(report)
        return _visible_chars(_strip_fold_blocks(report[start:end]))

    limits = [(TOP_CONCLUSION, 1000, 1050), ("一、生意与行业", 2000, 2200)]
    seen_titles = {title for title, _, _ in limits}
    for title in CONCISE_CHAPTERS[1:] + LEGACY_CONCISE_CHAPTERS[1:]:
        if title not in seen_titles:
            limits.append((title, 1500, 1750))
            seen_titles.add(title)
    for title, soft, hard in limits:
        count = chapter_chars(title)
        if count > hard:
            result.errors.append(f"「{title}」约 {count} 字，超过简洁预算硬上限 {hard} 字（建议 ≤ {soft} 字）")
        elif count > soft:
            result.warnings.append(f"「{title}」约 {count} 字，超过建议预算 {soft} 字")


def _validate_industry_background(report, headings, titles, result, chapter="一、公司如何赚钱"):
    if chapter not in titles:
        return
    index = titles.index(chapter)
    start = headings[index].start()
    end = headings[index + 1].start() if index + 1 < len(headings) else len(report)
    body = report[start:end]
    match = re.search(
        r"^ {0,3}#{3,6}[ \t]+(?:[\d.]+\s*)?(?:所在)?行业背景与发展情况[ \t]*$",
        body,
        re.MULTILINE,
    )
    if not match:
        result.errors.append("第一章缺少小节：行业背景与发展情况（### 行业背景与发展情况）")
        return
    rest = body[match.end():]
    next_heading = re.search(r"^ {0,3}#{1,6}[ \t]+", rest, re.MULTILINE)
    section = rest[:next_heading.start()] if next_heading else rest
    compact = re.sub(r"\s+", "", section)
    if len(compact) < 200:
        result.errors.append("行业背景与发展情况内容不足 200 字，须覆盖行业阶段、规模、供给价格、格局与政策")
    elif not re.search(r"\d", section):
        result.errors.append("行业背景与发展情况须给出可验证的规模、增速或份额数字，不能只写定性描述")


def _validate_top_conclusion(report, headings, titles, result):
    if TOP_CONCLUSION not in titles:
        result.errors.append(f"报告缺少开篇结论：{TOP_CONCLUSION}")
        return
    index = titles.index(TOP_CONCLUSION)
    if any(re.match(r"[一二三四五六七八九十]+、", title) or title == "来源附录" for title in titles[:index]):
        result.errors.append(f"{TOP_CONCLUSION}必须写在所有正文章节之前，结论置顶")
    end = headings[index + 1].start() if index + 1 < len(headings) else len(report)
    body = report[headings[index].end() : end]
    if not body.strip():
        result.errors.append(f"{TOP_CONCLUSION}缺少价格判断与投资结论")
        return
    for label in TOP_CONCLUSION_LABELS:
        if label not in body:
            result.errors.append(f"{TOP_CONCLUSION}须给出「{label}」，结论与核心赌注置顶")
    if not re.search(r"概念归属[ \t*]*[：:]", body):
        result.errors.append(f"{TOP_CONCLUSION}须在价格判断之后写出「**概念归属：**」行：归属的先进方向概念、概念含金量（实质受益／期权型／标签型）与相关收入占比或订单证据")
    elif not re.search(r"实质受益|期权型|标签型", body):
        result.errors.append("概念归属须标明概念含金量：实质受益／期权型／标签型")
    if MANUAL_PRICE_RE.search(body):
        result.errors.append("开篇的价格与市值由 {{price_conclusion}} 生成，正文不手写数字")


def _validate_moat_tier(report_text: str, pack: dict[str, Any], result: ValidationResult) -> None:
    """护城河定档：档位必须写出，升到中等以上必须有 ROIC 与资本成本证据。"""
    match = re.search(
        r"护城河档位[ \t*]*[：:][ \t]*\*{0,2}(没有|比较窄|中等|宽阔)", report_text
    )
    if not match:
        result.errors.append("报告未按四档写明护城河档位（没有/比较窄/中等/宽阔）")
        return
    tier = match.group(1)
    facts = [fact for fact in pack.get("facts", []) if isinstance(fact, dict)]
    cited = set(EVIDENCE_TAG_RE.findall(report_text))
    cited_fact_ids = {evidence_id for kind, evidence_id in cited if kind == "F"}
    roic_ids = {
        fact.get("id")
        for fact in facts
        if fact.get("metric") == "roic" and fact.get("value") is not None
    }
    if len(roic_ids) < 3:
        result.errors.append("事实包缺少至少三个年度的 ROIC 事实，无法支撑护城河定档")
    capital_cost = any(
        isinstance(item, dict)
        and re.search(r"资本成本|WACC|折现率", str(item.get("name", "")))
        for item in pack.get("assumptions", [])
    )
    if not capital_cost:
        result.warnings.append("事实包没有资本成本或折现率假设，ROIC 无法与资本成本比较")
    if tier in {"中等", "宽阔"}:
        if len(roic_ids & cited_fact_ids) < 3:
            result.errors.append(
                f"护城河评「{tier}」须在正文引用至少三个年度的 ROIC 事实，并给出对资本成本的差"
            )
        if "资本成本" not in report_text:
            result.errors.append(f"护城河评「{tier}」须写明 ROIC 与资本成本的差（百分点）")
        if "定价权" not in report_text or not re.search(r"提价\s*10\s*%", report_text):
            result.errors.append(
                f"护城河评「{tier}」须给出定价权检验：逐年提价与份额证据，以及提价 10% 情景的判断"
            )
        if "相近替代" not in report_text:
            result.errors.append(
                f"护城河评「{tier}」须逐条回答巴菲特三条件，其中必答客户是否认为有相近替代"
            )
        has_incremental = any(
            fact.get("metric") == "incremental_roic" and fact.get("value") is not None
            for fact in facts
        )
        if not has_incremental and "增量资本" not in report_text:
            result.errors.append(
                f"护城河评「{tier}」须给出五年增量投入资本回报（ΔNOPAT ÷ Δ投入资本）并说明与资本成本的关系"
            )
    if not re.search(r"升档|降档|升降档|升「|降「", report_text):
        result.warnings.append("护城河未写升降档条件，档位无法被证伪")


def format_result(result: ValidationResult) -> str:
    lines = ["PASS" if result.ok else "FAIL"]
    lines.extend(f"ERROR: {message}" for message in result.errors)
    lines.extend(f"WARN: {message}" for message in result.warnings)
    return "\n".join(lines)
