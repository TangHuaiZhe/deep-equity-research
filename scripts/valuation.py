"""Recalculate discounted cash flow and compare the whole-company equity value with the market capitalization."""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, datetime
from typing import Any

SCENARIOS = {"bear": "悲观", "base": "基准", "bull": "乐观"}
VERDICTS = {
    "attractive": "具备吸引力",
    "wait": "等待更好价格",
    "unattractive": "缺乏吸引力",
    "undetermined": "暂无法判断",
}


@dataclass(frozen=True)
class DiscountedScenario:
    periods: tuple[tuple[float, float, float], ...]
    terminal_value: float
    terminal_present_value: float
    operating_present_value: float
    equity_value: float


@dataclass(frozen=True)
class PriceAssessment:
    verdict: str
    reason: str
    market_cap: float | None
    price: float | None
    quote_at: str | None
    currency: str | None
    valuation_date: str | None
    scenarios: dict[str, DiscountedScenario]
    benchmark: str | None
    discount: float | None
    probabilities: dict[str, float] | None = None

    @property
    def values(self) -> dict[str, float]:
        return {key: value.equity_value for key, value in self.scenarios.items()}

    @property
    def expected_value(self) -> float | None:
        if not self.probabilities or not self.values:
            return None
        return sum(weight * self.values[key] for key, weight in self.probabilities.items())

    @property
    def expected_return(self) -> float | None:
        expected = self.expected_value
        if expected is None or not self.market_cap:
            return None
        return expected / self.market_cap - 1

    @property
    def ceiling(self) -> float | None:
        if self.benchmark is None or self.discount is None:
            return None
        value = self.values[self.benchmark]
        return value * (1 - self.discount) if value > 0 else None

    @property
    def margin(self) -> float | None:
        if self.ceiling is None or self.market_cap is None:
            return None
        return 1 - self.market_cap / self.values[self.benchmark]

    def change(self, scenario: str) -> float | None:
        if self.market_cap is None or scenario not in self.values:
            return None
        return self.values[scenario] / self.market_cap - 1


DEFAULT_RATE_DELTAS = (-0.025, -0.01, 0.0, 0.015, 0.03)
DEFAULT_GROWTH_DELTAS = (-0.01, -0.005, 0.0, 0.005, 0.01)


def valuation_scale(pack: dict) -> tuple[dict, str, float]:
    valuation = _record(pack.get("valuation"), "valuation")
    currency = _currency(valuation, "估值")
    return valuation, currency, amount_scale(valuation, currency)


def sensitivity_grid(
    pack: dict,
    scenario_key: str = "base",
    rates: list[float] | None = None,
    growths: list[float] | None = None,
) -> dict:
    """用同一组现金流和权益调整重算折现率/永续增速敏感性。

    返回金额已归一为币种基本单位；渲染层再除以 1e8 转成“亿”。
    """
    valuation, currency, scale = valuation_scale(pack)
    scenarios = _record(valuation.get("scenarios"), "valuation.scenarios")
    raw_scenario = _record(scenarios.get(scenario_key), f"valuation.scenarios.{scenario_key}")
    base_rate = _number(raw_scenario.get("discount_rate"), f"{scenario_key}.discount_rate")
    terminal = raw_scenario.get("terminal") if isinstance(raw_scenario.get("terminal"), dict) else {}
    base_growth = terminal.get("growth_rate") if terminal.get("type") == "perpetuity" else None

    rate_values = rates or [base_rate + delta for delta in DEFAULT_RATE_DELTAS]
    growth_values = growths
    if growth_values is None and base_growth is not None:
        growth_values = [base_growth + delta for delta in DEFAULT_GROWTH_DELTAS]
    if growth_values is None:
        growth_values = [None]

    terminal_profit = None
    if "operating_model" in pack and base_growth is not None:
        from operating_model import compile_model
        _, projection = compile_model(pack)
        terminal_profit = projection["paths"][scenario_key][-1]["after_tax"]
    rows: list[list[float]] = []
    for rate in rate_values:
        rate = _number(rate, "sensitivity.discount_rate")
        if rate <= -1:
            raise ValueError("敏感性折现率须高于 −100%")
        row: list[float] = []
        for growth in growth_values:
            variant = dict(raw_scenario)
            variant["discount_rate"] = rate
            if growth is not None:
                growth = _number(growth, "sensitivity.growth_rate")
                if growth >= rate:
                    raise ValueError("敏感性永续增速须低于折现率")
                variant_terminal = dict(terminal)
                variant_terminal["growth_rate"] = growth
                if terminal_profit is not None:
                    roi = terminal["incremental_return"]
                    if growth >= roi:
                        raise ValueError("敏感性永续增速须低于稳态增量资本回报")
                    variant_terminal["next_cash_flow"] = terminal_profit * (1 + growth) * (1 - growth / roi)
                variant["terminal"] = variant_terminal
            result = _scenario_value(
                variant, f"sensitivity.{scenario_key}", valuation.get("method", "fcff"), scale
            )
            row.append(result.equity_value)
        rows.append(row)

    return {
        "currency": currency,
        "unit": valuation.get("unit") or currency,
        "rates": list(rate_values),
        "growths": list(growth_values),
        "values": rows,
    }


def reverse_terminal_cash_flow(
    pack: dict,
    assessment: "PriceAssessment | None" = None,
    *,
    target_equity: float | None = None,
    scenario_key: str | None = None,
) -> dict:
    """反推目标权益价值对应的终值后首期 FCFF（永续模型）。"""
    valuation, currency, scale = valuation_scale(pack)
    if assessment is None:
        assessment = assess_price(pack)
    key = scenario_key or assessment.benchmark or "base"
    if key not in assessment.scenarios:
        raise ValueError(f"反向 DCF 缺少情景：{key}")

    raw_scenario = _record(
        _record(valuation.get("scenarios"), "valuation.scenarios").get(key),
        f"valuation.scenarios.{key}",
    )
    terminal = raw_scenario.get("terminal")
    if not isinstance(terminal, dict) or terminal.get("type") != "perpetuity":
        raise ValueError("反向终值现金流仅支持永续增长模型")

    rate = _number(raw_scenario.get("discount_rate"), f"{key}.discount_rate")
    growth = _number(terminal.get("growth_rate"), f"{key}.terminal.growth_rate")
    result = assessment.scenarios[key]
    target = assessment.market_cap if target_equity is None else target_equity
    target = _number(target, "target_equity")

    adjustments_sum = result.equity_value - result.operating_present_value
    explicit_present_value = result.operating_present_value - result.terminal_present_value
    required_terminal_pv = target - explicit_present_value - adjustments_sum
    if result.terminal_value <= 0 or result.terminal_present_value <= 0:
        raise ValueError("原模型终值为非正，无法反推折现因子")
    discount_factor = result.terminal_present_value / result.terminal_value
    required_terminal_value = required_terminal_pv / discount_factor
    required_next_cash_flow = required_terminal_value * (rate - growth)

    return {
        "currency": currency,
        "unit": valuation.get("unit") or currency,
        "scenario": key,
        "target_equity": target,
        "required_next_cash_flow": required_next_cash_flow,
        "rate": rate,
        "growth": growth,
    }


def finite_number(value: Any) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _number(value: Any, label: str) -> float:
    if not finite_number(value):
        raise ValueError(f"{label} 必须是有限数字")
    return float(value)


def _record(value: Any, label: str) -> dict:
    if not isinstance(value, dict):
        raise ValueError(f"{label} 必须是对象")
    return value


def _has_text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


AMOUNT_SCALES = {"unit": 1.0, "thousand": 1e3, "million": 1e6, "billion": 1e9,
                 "wan": 1e4, "yi": 1e8, "100million": 1e8}


def amount_scale(valuation: dict, currency: str) -> float:
    """估值金额须写成币种基本单位（元）；允许用 unit 显式标明 million、yi 等口径并归一。"""
    unit = valuation.get("unit")
    if unit is None:
        return 1.0
    head, _, tail = str(unit).partition("_")
    if head != currency or (tail or "unit") not in AMOUNT_SCALES:
        raise ValueError(
            f"valuation.unit 须为 {currency} 或 {currency}_million、{currency}_yi 等可归一金额单位，"
            f"当前为 {unit}"
        )
    return AMOUNT_SCALES[tail or "unit"]


def _scenario_value(scenario: dict, label: str, method: str,
                    scale: float = 1.0) -> DiscountedScenario:
    rate = _number(scenario.get("discount_rate"), f"{label}.discount_rate")
    if rate <= -1:
        raise ValueError(f"{label} 的折现率须高于 −100%")
    flows = scenario.get("cash_flows")
    if not isinstance(flows, list) or not flows:
        raise ValueError(f"{label} 缺少逐期自由现金流")
    previous_time = present_value = 0.0
    last_amount = 0.0
    log_rate = math.log1p(rate)
    periods = []
    for position, entry in enumerate(flows):
        period = f"{label}.cash_flows[{position}]"
        row = _record(entry, period)
        years = _number(row.get("years"), f"{period}.years")
        amount = _number(_number(row.get("amount"), f"{period}.amount") * scale,
                         f"{period}.amount")
        if years <= previous_time:
            raise ValueError(f"{label} 的现金流折现时点须为正数且递增")
        if years > 30:
            raise ValueError(
                f"{period}.years 为 {years:g}，超过 30 年：折现年数须填相对估值基准日的年数"
                "（如 0.5、1.5），不是日历年"
            )
        try:
            discounted = _number(amount * math.exp(-years * log_rate), f"{period} 的现值")
        except OverflowError as error:
            raise ValueError(f"{period} 的折现参数超出可计算范围") from error
        present_value += discounted
        periods.append((years, amount, discounted))
        previous_time = years
        last_amount = amount

    terminal = _record(scenario.get("terminal"), f"{label}.terminal")
    terminal_value = terminal_present_value = 0.0
    if terminal.get("type") == "perpetuity":
        growth = _number(terminal.get("growth_rate"), f"{label}.terminal.growth_rate")
        next_cash = _number(_number(terminal.get("next_cash_flow"), f"{label}.terminal.next_cash_flow") * scale,
                            f"{label}.terminal.next_cash_flow")
        if not -1 < growth < rate:
            raise ValueError(f"{label} 的永续增速须大于 −100% 并低于折现率")
        if last_amount and next_cash and abs(next_cash) / abs(last_amount) < 0.01:
            raise ValueError(
                f"{label}.terminal.next_cash_flow 为 {next_cash:g}，"
                f"只有末期现金流 {last_amount:g} 的 {abs(next_cash) / abs(last_amount):.3g} 倍："
                "请核对单位是否与 cash_flows 一致"
            )
        terminal_value = _number(next_cash / (rate - growth), f"{label} 的终值")
        terminal_present_value = _number(
            terminal_value * math.exp(-previous_time * log_rate), f"{label} 的终值现值"
        )
    elif terminal.get("type") != "finite":
        raise ValueError(f"{label} 的终值须使用永续自由现金流或有限寿命现金流")

    adjustments = scenario.get("equity_adjustments")
    if not isinstance(adjustments, list):
        raise ValueError(f"{label}.equity_adjustments 必须列出权益调整项目")
    operating_value = _number(present_value + terminal_present_value, f"{label} 的现金流合计现值")
    equity_value = operating_value
    for item in adjustments:
        adjustment = _record(item, f"{label}.equity_adjustments")
        if not _has_text(adjustment.get("name")) or not _has_text(adjustment.get("basis")):
            raise ValueError(f"{label} 的权益调整缺少名称或依据")
        if adjustment.get("kind") not in {"non_operating", "debt", "other_claim"}:
            raise ValueError(f"{label} 的权益调整类型无效")
        if method == "fcfe" and adjustment["kind"] == "debt":
            raise ValueError(f"{label} 的股权自由现金流估值不能重复扣债")
        amount = _number(_number(adjustment.get("amount"), f"{label} 的权益调整金额") * scale,
                         f"{label} 的权益调整金额")
        if adjustment["kind"] in {"debt", "other_claim"} and amount > 0:
            raise ValueError(f"{label} 的债务和其他优先索取权使用扣减金额")
        equity_value += amount
    equity_value = _number(equity_value, f"{label} 的普通股权益价值")
    return DiscountedScenario(tuple(periods), terminal_value, terminal_present_value,
                              operating_value, equity_value)


def _security_matches(record: dict, research: dict, label: str) -> None:
    if any(not _has_text(research.get(key)) or record.get(key) != research[key]
           for key in ("ticker", "exchange", "security_class")):
        raise ValueError(f"{label} 的证券代码、交易所和股份类别必须与研究主体一致")


def _currency(record: dict, label: str) -> str:
    value = record.get("currency")
    if not isinstance(value, str) or len(value) != 3 or not value.isascii() or not value.isalpha() or value != value.upper():
        raise ValueError(f"{label} 需要大写三字母币种代码")
    return value


SHARE_COUNT_UNITS = {
    "shares": 1, "share": 1, "count": 1,
    "thousand_shares": 1_000,
    "10k_shares": 10_000, "wan_shares": 10_000, "万股": 10_000,
    "million_shares": 1_000_000, "百万股": 1_000_000,
    "100m_shares": 100_000_000,
    "billion_shares": 1_000_000_000,
}


def _share_count_facts(pack: dict):
    for fact in pack.get("facts") or []:
        if not isinstance(fact, dict) or fact.get("status") not in {"reported", "calculated"}:
            continue
        label = str(fact.get("label") or "")
        metric = str(fact.get("metric") or "")
        if not ("总股本" in label or metric in {"total_shares", "shares_total", "share_capital"}):
            continue
        if any(word in label for word in ("比例", "占比", "总市值", "流通")):
            continue
        scale = SHARE_COUNT_UNITS.get(str(fact.get("unit") or ""))
        value = fact.get("value")
        if scale is None or isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
            continue
        yield str(fact.get("id") or "总股本"), float(value) * scale


def _check_quote_scale(pack: dict, market_cap: float, price: float) -> None:
    """总市值须等于股价 × 总股本（允许 0.5–1.5 倍误差），拦截元／百万元等量级错误。"""
    candidates = list(_share_count_facts(pack))
    if not candidates:
        return
    ratios = [(fact_id, market_cap / (price * count)) for fact_id, count in candidates]
    if any(0.5 <= ratio <= 1.5 for _, ratio in ratios):
        return
    fact_id, ratio = ratios[0]
    raise ValueError(
        f"quote.market_cap 与 price × 总股本（{fact_id}）量级不符：比值为 {ratio:.4g} 倍，"
        "应为 0.5–1.5 倍；请核对 market_cap 是否以元为单位、总股本数量级是否正确"
    )


def assess_price(pack: dict) -> PriceAssessment:
    """Evaluate the current report contract. Amounts use currency units of the whole company."""
    from operating_model import compile_model, required

    research = _record(pack.get("research"), "research")
    if pack.get("valuation") is not None and required(pack):
        compile_model(pack)
    try:
        cutoff = date.fromisoformat(research["as_of_date"])
    except (TypeError, ValueError, KeyError) as error:
        raise ValueError("估值比较缺少有效的研究基准日") from error

    market_cap = price = quote_at = quote_currency = None
    if pack.get("quote") is not None:
        item = _record(pack["quote"], "quote")
        _security_matches(item, research, "行情")
        quote_currency = _currency(item, "行情")
        market_cap = _number(item.get("market_cap"), "quote.market_cap")
        if item.get("price") is not None:
            price = _number(item.get("price"), "quote.price")
            if price <= 0:
                raise ValueError("行情每股价格须为正数")
            _check_quote_scale(pack, market_cap, price)
        quote_at = item.get("as_of")
        try:
            timestamp = datetime.fromisoformat(quote_at)
        except (TypeError, ValueError) as error:
            raise ValueError("行情需要带时区的交易时点") from error
        if timestamp.utcoffset() is None or timestamp.date() > cutoff or market_cap <= 0:
            raise ValueError("行情须为研究基准日前或当日的正数总市值，并包含时区")
        if research.get("as_of_time"):
            try:
                decision_time = datetime.fromisoformat(research["as_of_time"])
            except (TypeError, ValueError) as error:
                raise ValueError("研究截止时点无效") from error
            if decision_time.utcoffset() is None or decision_time.date() != cutoff or timestamp > decision_time:
                raise ValueError("研究截止时点须注明时区并与基准日一致，不能采用之后的行情")
        if research.get("market_data_as_of") not in {None, quote_at}:
            raise ValueError("行情时点与研究口径中登记的行情时点不一致")
        sources = {item["id"]: item for item in pack.get("sources", [])
                   if isinstance(item, dict) and isinstance(item.get("id"), str)}
        references = item.get("source_ids")
        if not isinstance(references, list) or not references or any(
            not isinstance(ref, str) or ref not in sources for ref in references
        ):
            raise ValueError("行情须引用已登记的来源")
        if not any(sources[ref].get("type") in {"market_data_skill", "exchange", "financial_skill"}
                   for ref in references):
            raise ValueError("行情须来自交易所或专用金融数据工具")

    computed: dict[str, DiscountedScenario] = {}
    weights: dict[str, float] = {}
    valuation_date = valuation_currency = benchmark = discount = None
    if pack.get("valuation") is not None:
        valuation = _record(pack["valuation"], "valuation")
        _security_matches(valuation, research, "估值")
        valuation_currency = _currency(valuation, "估值")
        valuation_date = valuation.get("as_of_date")
        if valuation_date != cutoff.isoformat():
            raise ValueError("估值基准日须与研究基准日一致，先滚动估值再比较现价")
        method = valuation.get("method")
        if method not in {"fcff", "fcfe"}:
            raise ValueError("内在价值仅使用企业自由现金流或股权自由现金流折现")
        scenarios = _record(valuation.get("scenarios"), "valuation.scenarios")
        scale = amount_scale(valuation, valuation_currency or "CNY")
        for key in SCENARIOS:
            computed[key] = _scenario_value(_record(scenarios.get(key), key), key, method, scale)
        raw_weights = [_record(scenarios.get(key), key).get("probability") for key in SCENARIOS]
        if any(value is not None for value in raw_weights):
            if any(value is None for value in raw_weights):
                raise ValueError("三情景概率须同时给出，或全部留空")
            for key, value in zip(SCENARIOS, raw_weights):
                weight = _number(value, f"valuation.scenarios.{key}.probability")
                if not 0 < weight < 1:
                    raise ValueError(f"{key} 的情景概率须介于 0 与 1 之间")
                weights[key] = weight
            if not math.isclose(sum(weights.values()), 1.0, abs_tol=1e-6):
                raise ValueError("三情景概率合计须为 1")
        if not computed["bear"].equity_value <= computed["base"].equity_value <= computed["bull"].equity_value:
            raise ValueError("三情景权益价值未按悲观、基准、乐观排列，请核对模型或情景名称")
        if market_cap:
            for key, scenario in computed.items():
                ratio = abs(scenario.equity_value / market_cap)
                if not 1e-3 <= ratio <= 50:
                    raise ValueError(
                        f"{SCENARIOS[key]}情景权益价值与总市值量级不符（为市值的 {ratio:.4g} 倍）："
                        "现金流与权益调整须与 market_cap 同为币种基本单位，或按 unit 显式标明口径"
                    )
        benchmark = valuation.get("benchmark_scenario")
        if benchmark not in SCENARIOS or not _has_text(valuation.get("margin_basis")):
            raise ValueError("须指定安全边际的情景价值基准及折价依据")
        discount = _number(valuation.get("required_discount"), "valuation.required_discount")
        if not 0 <= discount < 1:
            raise ValueError("所需安全边际折价须介于 0%（含）与 100%（不含）")
        if quote_currency and quote_currency != valuation_currency:
            raise ValueError("行情与估值币种不同，须先按有证据的汇率换算到同一口径")

    assessment = _record(pack.get("price_assessment"), "price_assessment")
    verdict = assessment.get("verdict")
    reason = assessment.get("reason")
    if verdict not in VERDICTS or not isinstance(reason, str) or not reason.strip():
        raise ValueError("最终价格结论须包含四类判断之一和具体依据")
    comparable = market_cap is not None and bool(computed)
    if research.get("delivery_mode") == "complete" and not comparable:
        raise ValueError("完整报告须具备可比较的行情与自由现金流折现估值，请按证据改为受限交付")
    if comparable == (verdict == "undetermined"):
        raise ValueError("报价与估值缺失时判为暂无法判断，两项齐备时须给出价格判断")
    result = PriceAssessment(verdict, reason.strip(), market_cap, price, quote_at,
                             quote_currency or valuation_currency,
                             valuation_date, computed, benchmark, discount,
                             weights or None)
    if verdict == "attractive" and (
        result.ceiling is None
        or (market_cap > result.ceiling and not math.isclose(market_cap, result.ceiling, rel_tol=1e-12))
    ):
        raise ValueError("当前总市值未达到安全边际要求，不能判为具备吸引力")
    return result
