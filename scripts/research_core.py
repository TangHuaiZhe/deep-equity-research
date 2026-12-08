#!/usr/bin/env python3
"""Shared validation and calculation logic for deep-equity-research artifacts."""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Any, Iterable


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
        if source_id not in source_ids:
            result.errors.append(f"{label} 引用了不存在的来源：{source_id}")


def _source_has_financial_skill(
    source_refs: Iterable[str], source_index: dict[str, dict[str, Any]]
) -> bool:
    return any(
        source_index.get(source_id, {}).get("type") in FINANCIAL_SOURCE_TYPES
        for source_id in source_refs
    )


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
    if _source_has_financial_skill(fact.get("source_ids", []), source_index):
        return True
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
    )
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
            if not source.get("coverage"):
                result.errors.append(f"金融 Skill 来源 {source_id} 缺少 coverage 字段说明")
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
            value = fact.get("value")
            if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
                result.errors.append(f"{label} 的有效数值必须是有限数字")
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
        result.errors.append("完整财年趋势少于 3 年")
    elif len(fiscal_years) > 5:
        result.warnings.append("事实包包含超过 5 个完整财年；报告默认只展示最近 5 年")

    fact_by_metric_period = {
        (fact.get("metric"), fact.get("period")): (fact_id, fact)
        for fact_id, fact in fact_index.items()
        if fact.get("category") == "financial" and fact.get("period_type") == "FY"
    }
    for period in fiscal_years[-5:]:
        for metric in REQUIRED_TREND_METRICS:
            entry = fact_by_metric_period.get((metric, period))
            if not entry:
                result.errors.append(f"{period} 缺少必需趋势字段 {metric} 的事实记录")
                continue
            fact_id, fact = entry
            if fact.get("status") in {"missing", "not_applicable"}:
                result.warnings.append(
                    f"{period} 的 {metric} 标记为 {fact.get('status')}，报告须披露缺口或不适用原因"
                )
            elif not _fact_has_financial_provenance(
                fact_id, fact_index, source_index
            ):
                result.errors.append(
                    f"{period} 的 {metric} 未追溯到 financial_skill 类型来源"
                )

    product_index = _unique_index(pack.get("products"), "products", result)
    for product_id, product in product_index.items():
        label = f"产品 {product_id}"
        for key in ("name", "type", "use", "charging_model", "evidence_period", "status"):
            if not product.get(key):
                result.errors.append(f"{label} 缺少 {key}")
        _validate_source_refs(product, label, set(source_index), result)
        if product.get("status") == "confirmed" and not product.get("source_ids"):
            result.errors.append(f"{label} 被标为 confirmed 但没有来源")
    if not product_index:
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
        if not transaction.get("source_ids"):
            result.errors.append(f"{label} 没有原始公告来源")

    coverage = pack.get("insider_coverage")
    if not isinstance(coverage, dict):
        result.errors.append("insider_coverage 必须是对象")
    else:
        start = parse_iso_date(coverage.get("start_date"), "insider_coverage.start_date", result)
        end = parse_iso_date(coverage.get("end_date"), "insider_coverage.end_date", result)
        if start and end:
            if end < start:
                result.errors.append("insider_coverage.end_date 不能早于 start_date")
            elif (end - start).days < 365 * 3 - 1:
                result.errors.append("高管及实控人增减持检索覆盖不足 3 年")
            if as_of_date and end > as_of_date:
                result.errors.append("insider_coverage.end_date 不能晚于研究基准日")
        _validate_source_refs(coverage, "insider_coverage", set(source_index), result)
        if not coverage.get("source_ids"):
            result.errors.append("insider_coverage 必须记录已检索的原始来源")
        if not insider_index and not coverage.get("no_records_statement"):
            result.errors.append("未发现增减持记录时必须填写 no_records_statement")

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

    return result


def _financial_fact_map(pack: dict[str, Any]) -> dict[tuple[str, str], dict[str, Any]]:
    return {
        (fact["metric"], fact["period"]): fact
        for fact in pack.get("facts", [])
        if isinstance(fact, dict)
        and fact.get("category") == "financial"
        and fact.get("period_type") == "FY"
        and fact.get("status") in {"reported", "calculated"}
        and isinstance(fact.get("value"), (int, float))
    }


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
    """Return a copy-like updated pack and a list describing derived metrics."""
    data = json.loads(json.dumps(pack, ensure_ascii=False))
    facts = data.setdefault("facts", [])
    fact_map = _financial_fact_map(data)
    existing = {(fact.get("metric"), fact.get("period")) for fact in facts}
    periods = sorted(
        period for metric, period in fact_map if metric == "revenue"
    )
    changes: list[str] = []

    def add_ratio(
        period: str,
        metric: str,
        label: str,
        numerator_metric: str,
        denominator_metric: str,
        formula: str,
    ) -> None:
        if (metric, period) in existing:
            return
        numerator = fact_map.get((numerator_metric, period))
        denominator = fact_map.get((denominator_metric, period))
        if not numerator or not denominator or denominator["value"] == 0:
            return
        derived = _derived_fact(
            metric,
            label,
            period,
            numerator["value"] / denominator["value"],
            "ratio",
            formula,
            [numerator, denominator],
        )
        facts.append(derived)
        fact_map[(metric, period)] = derived
        existing.add((metric, period))
        changes.append(f"{period}:{metric}")

    for period in periods:
        add_ratio(period, "gross_margin", "毛利率", "gross_profit", "revenue", "gross_profit / revenue")
        add_ratio(period, "net_margin", "净利率", "net_profit_parent", "revenue", "net_profit_parent / revenue")
        add_ratio(period, "debt_to_assets", "资产负债率", "total_liabilities", "total_assets", "total_liabilities / total_assets")

        if ("roe", period) not in existing:
            equity = fact_map.get(("equity_parent", period))
            profit = fact_map.get(("net_profit_parent", period))
            previous_period = None
            match = re.fullmatch(r"FY(\d{4})", period)
            if match:
                previous_period = f"FY{int(match.group(1)) - 1}"
            previous_equity = (
                fact_map.get(("equity_parent", previous_period)) if previous_period else None
            )
            if equity and previous_equity and profit:
                average_equity = (equity["value"] + previous_equity["value"]) / 2
                if average_equity != 0:
                    derived = _derived_fact(
                        "roe",
                        "ROE（净资产收益率）",
                        period,
                        profit["value"] / average_equity,
                        "ratio",
                        "net_profit_parent / ((equity_parent_t + equity_parent_t-1) / 2)",
                        [profit, equity, previous_equity],
                    )
                    facts.append(derived)
                    fact_map[("roe", period)] = derived
                    existing.add(("roe", period))
                    changes.append(f"{period}:roe")

    for metric, label in (
        ("revenue", "营业收入同比增速"),
        ("adjusted_net_profit", "扣非净利润同比增速"),
    ):
        for period in periods:
            match = re.fullmatch(r"FY(\d{4})", period)
            if not match:
                continue
            growth_metric = f"{metric}_yoy"
            if (growth_metric, period) in existing:
                continue
            previous_period = f"FY{int(match.group(1)) - 1}"
            current = fact_map.get((metric, period))
            previous = fact_map.get((metric, previous_period))
            if not current or not previous or previous["value"] == 0:
                continue
            derived = _derived_fact(
                growth_metric,
                label,
                period,
                current["value"] / previous["value"] - 1,
                "ratio",
                f"{metric}_t / {metric}_t-1 - 1",
                [current, previous],
            )
            facts.append(derived)
            fact_map[(growth_metric, period)] = derived
            existing.add((growth_metric, period))
            changes.append(f"{period}:{growth_metric}")

    return data, changes


def validate_report(report_text: str, pack: dict[str, Any]) -> ValidationResult:
    result = ValidationResult()
    pack_result = validate_fact_pack(pack)
    if pack_result.errors:
        result.errors.append("事实包自身未通过校验，不能作为报告证据底稿")
        result.errors.extend(f"事实包：{error}" for error in pack_result.errors)

    expected_chapters = (
        "一、公司如何赚钱",
        "二、竞争优势与护城河",
        "三、经济特征与护城河类比",
        "四、财务质量与资本效率",
        "五、管理层与资本配置",
        "六、未来增长与关键变量",
        "七、市场预期、估值与安全边际",
        "八、核心投资命题与反方论证",
        "九、结论与跟踪清单",
        "来源附录",
    )
    for chapter in expected_chapters:
        if chapter not in report_text:
            result.errors.append(f"报告缺少章节：{chapter}")

    buffett_title = "十、巴菲特十二条准则速览"
    questions_title = "十一、理解检验：五个关键问题"
    legacy_questions_title = "十、理解检验：五个关键问题"
    conclusion_title = "最终结论：当前价格是否具备吸引力"
    chapter_headings = list(
        re.finditer(r"^ {0,3}#{1,2}[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$", report_text, re.MULTILINE)
    )
    chapter_titles = [heading[1] for heading in chapter_headings]
    numbered_items = re.compile(r"^ {0,3}([0-9]{1,9})[.)][ \t]+\S", re.MULTILINE)
    if (
        legacy_questions_title in chapter_titles
        and buffett_title not in chapter_titles
        and questions_title not in chapter_titles
    ):
        questions_title = legacy_questions_title
    elif buffett_title not in chapter_titles:
        result.errors.append(f"报告缺少章节：{buffett_title}")
    else:
        buffett_index = chapter_titles.index(buffett_title)
        neighbors = chapter_titles[max(0, buffett_index - 1) : buffett_index + 2]
        if neighbors != ["九、结论与跟踪清单", buffett_title, questions_title]:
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
    if questions_index is None:
        result.errors.append(f"报告缺少章节：{questions_title}")
    else:
        following = chapter_headings[questions_index + 1 :]
        if not following or following[0][1] != "来源附录":
            result.errors.append("理解检验章必须紧接在来源附录之前")
        questions_end = following[0].start() if following else len(report_text)
        questions_text = report_text[chapter_headings[questions_index].end() : questions_end]
        questions = numbered_items.findall(questions_text)
        if len(questions) != 5:
            result.errors.append(f"理解检验章必须包含 5 个编号题目，实际为 {len(questions)} 个")

    if conclusion_title in chapter_titles:
        conclusion_index = chapter_titles.index(conclusion_title)
        if (
            conclusion_index != len(chapter_titles) - 1
            or "来源附录" not in chapter_titles[:conclusion_index]
        ):
            result.errors.append("价格吸引力结论必须位于来源附录之后并作为报告末节")
        elif not report_text[chapter_headings[conclusion_index].end() :].strip():
            result.errors.append("价格吸引力结论缺少明确判断及依据")
    elif questions_title != legacy_questions_title:
        result.warnings.append(f"报告缺少末节：{conclusion_title}。新版报告须给出判断及依据")

    if "研究日期" not in report_text or "最新财报期间" not in report_text:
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
    if len(fiscal_years) >= 3:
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
    for metric, (label, aliases) in required_labels.items():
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

    products = pack.get("products", [])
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
    elif "未发现" not in report_text and "无记录" not in report_text:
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


def format_result(result: ValidationResult) -> str:
    lines = ["PASS" if result.ok else "FAIL"]
    lines.extend(f"ERROR: {message}" for message in result.errors)
    lines.extend(f"WARN: {message}" for message in result.warnings)
    return "\n".join(lines)
