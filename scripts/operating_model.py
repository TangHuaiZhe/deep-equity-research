"""从原始披露推演经营预测。所有金额在模型内使用 valuation.unit。"""
from __future__ import annotations

from copy import deepcopy
from datetime import date
from math import isfinite

from valuation import SCENARIOS, _scenario_value, amount_scale, finite_number

REQUIRED_FROM = "2027-01-02"
VERSION = 1
LABELS = {
    "volume_growth": "销量或客户增长", "price_growth": "单价增长",
    "margin_change": "利润率变化", "tax_rate": "经营税率",
    "da_rate": "折旧摊销率", "capex_rate": "资本开支率",
    "wc_rate": "增量营运资本率", "borrowing_rate": "净借款率",
    "retention_rate": "必要留存率",
}
IDENTITY = ("ticker", "exchange", "security_class", "currency", "accounting_standard")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def text(row, key):
    value = row.get(key)
    require(isinstance(value, str) and value.strip(), f"缺少 {key}")
    return value


def number(row, key):
    value = row.get(key)
    require(finite_number(value), f"{key} 须为有限数值")
    return value


def check_watchlist(pack):
    """没有数值估值时仍保留可验证事项，不编造现金流或价值。"""
    watches = pack.get("watchlist")
    require(isinstance(watches, list) and watches, "缺少受限研究跟踪事项 watchlist")
    for row in watches:
        for key in ("id", "claim", "metric", "action"):
            text(row, key)
        number(row, "threshold")
        require(row["breach"] in {"below", "above"} and
                date.fromisoformat(row["review_on"]) >= date.fromisoformat(row["period_end"])
                > date.fromisoformat(pack["research"]["as_of_date"]), "跟踪日期或证伪方向无效")
    require(len({w["id"] for w in watches}) == len(watches), "跟踪事项编号重复")


def required(pack):
    return ("operating_model" in pack or "watchlist" in pack or
            str(pack["research"].get("as_of_date")) >= REQUIRED_FROM)


def raw_amount(fact, sources, currency, cutoff):
    """只接受能定位到原始来源的数值，禁止以派生结果或未来事实作锚。"""
    require(fact.get("category") == "financial" and fact.get("status") == "reported",
            "模型输入须为原始财务披露")
    end = date.fromisoformat(text(fact, "data_date"))
    disclosed = date.fromisoformat(text(fact, "disclosed_at")[:10])
    require(end <= disclosed <= cutoff, "原始数据期末或披露日期越界")
    require(fact.get("source_ids"), "原始数据缺少来源")
    verified = False
    for ref in fact["source_ids"]:
        source = sources[ref]
        published = source.get("published_at")
        if published:
            require(date.fromisoformat(published[:10]) <= cutoff, "来源晚于截止日")
        if not (source.get("locator") or source.get("url")):
            continue
        if source["type"] == "financial_skill":
            verified |= bool(fact.get("source_field") and
                             fact["source_field"] in source.get("coverage", []))
        elif source["type"] in {"exchange", "regulator", "company_filing"}:
            verified = True
    require(verified, "原始披露须有定位信息或金融工具实际覆盖字段")
    return number(fact, "value") * amount_scale({"unit": text(fact, "unit")}, currency)


def _drivers(method, regulated):
    keys = {"volume_growth", "price_growth", "margin_change"}
    if regulated:
        return keys | {"retention_rate"}
    return keys | {"da_rate", "capex_rate", "wc_rate",
                   "tax_rate" if method == "fcff" else "borrowing_rate"}


def project(anchor, rows, method, regulated):
    revenue, margin = anchor
    results = []
    for row in rows:
        d = row["drivers"]
        require(set(d) == _drivers(method, regulated), "经营驱动字段缺失或与模型不匹配")
        for key in d:
            number(d, key)
        for key in ("volume_growth", "price_growth"):
            require(d[key] > -1, f"{key} 必须高于 −100%")
        for key in ("tax_rate", "retention_rate"):
            require(0 <= d.get(key, 0) <= 1, f"{key} 须在 0 到 1 之间")
        require(min(d.get("da_rate", 0), d.get("capex_rate", 0)) >= 0, "折旧与资本开支不能为负")
        previous = revenue
        revenue *= (1 + d["volume_growth"]) * (1 + d["price_growth"])
        margin += d["margin_change"]
        profit = revenue * margin
        after_tax = profit * (1 - d.get("tax_rate", 0))
        da = revenue * d.get("da_rate", 0)
        capex = revenue * d.get("capex_rate", 0)
        wc = (revenue - previous) * d.get("wc_rate", 0)
        borrowing = revenue * d.get("borrowing_rate", 0)
        retention = after_tax * d.get("retention_rate", 0)
        cash = after_tax + da - capex - wc + borrowing - retention
        require(isfinite(cash), "现金流计算溢出")
        results.append(dict(period_end=row["period_end"], revenue=revenue, margin=margin,
                            profit=profit, after_tax=after_tax, da=da, capex=capex,
                            working_capital_change=wc, net_borrowing=borrowing,
                            retention=retention, cash_flow=cash))
    return results


def _build(pack):
    research, valuation, model = pack["research"], pack["valuation"], pack["operating_model"]
    require(type(model["version"]) is int and model["version"] == VERSION, "未知经营模型版本")
    currency, method = valuation["currency"], valuation["method"]
    require(method in {"fcff", "fcfe"} and currency == research["currency"],
            "模型须使用同一币种的企业或股权自由现金流")
    regulated = model.get("regulated", False)
    require(type(regulated) is bool and (not regulated or method == "fcfe"), "必要留存法仅用于股权现金流")
    cutoff = date.fromisoformat(research["as_of_date"])
    scale = amount_scale(valuation, currency)
    facts = {f["id"]: f for f in pack["facts"]}
    sources = {s["id"]: s for s in pack["sources"]}

    def amount(ref):
        return raw_amount(facts[ref], sources, currency, cutoff) / scale

    revenue, profit = facts[model["revenue_id"]], facts[model["profit_id"]]
    require(isinstance(model["bridge"], list) and isinstance(model["judgments"], list),
            "权益调整与商业判断须为数组")
    profit_metric = "operating_profit" if method == "fcff" else "net_profit_parent"
    require(revenue["metric"] == "revenue" and profit["metric"] == profit_metric
            and revenue["period_type"] == profit["period_type"] == "FY"
            and revenue["data_date"] == profit["data_date"] and revenue["period"] == profit["period"],
            f"基期须为同财年收入和 {profit_metric}")
    start = date.fromisoformat(revenue["data_date"])
    sales = amount(revenue["id"])
    require(sales > 0, "基期收入须为正")
    anchor = sales, amount(profit["id"]) / sales
    text(model, "timing_basis")
    text(model, "bridge_basis")
    bridge, used = [], set()
    for item in model["bridge"]:
        ref, kind = item["fact_id"], item["kind"]
        require(ref not in used, f"权益桥接重复使用 {ref}")
        used.add(ref)
        metric = facts[ref]["metric"]
        if metric in {"cash", "cash_and_fvtpl", "excess_cash", "non_operating_assets"}:
            require(kind == "non_operating", "现金及非经营资产不得作为负债扣减")
        if metric in {"interest_bearing_debt", "debt", "lease_liabilities"}:
            require(kind == "debt", "有息债务须按债务扣除")
        require(metric not in {"revenue", "operating_profit", "net_profit_parent"},
                "不得把收入或利润作为权益调整")
        value = amount(ref)
        require(value >= 0, "桥接输入填非负原值，方向由类别决定")
        basis = text(item, "basis")
        if "fraction" in item:
            fraction = number(item, "fraction")
            require(kind == "non_operating" and 0 <= fraction <= 1,
                    "权益桥接计入比例仅适用于非经营性资产，范围为零至一")
            value *= fraction
            basis = f"按原披露金额的 {fraction:.4%} 计入。{basis}"
        bridge.append(dict(name=text(item, "name"), kind=kind,
                           basis=f'{basis} [F:{ref}]',
                           amount=value if kind == "non_operating" else -value))

    histories = {}
    scenarios = valuation["scenarios"]
    require(set(scenarios) == set(SCENARIOS), "须有且仅有悲观、基准、乐观三情景")

    def simulate(sc):
        opening = anchor
        if "roll_forward" in sc:
            # 财年已结束但尚未公布年报。只滚动收入和利润率，绝不折现过去现金流。
            roll = sc["roll_forward"]
            text(roll, "basis")
            growth = number(roll, "revenue_growth")
            require(growth > -1, "过渡年度收入增长须高于 −100%")
            opening = sales * (1 + growth), anchor[1] + number(roll, "margin_change")
        path = project(opening, sc["forecast"], method, regulated)
        flows = [{"amount": r["cash_flow"] * f.get("remaining", 1), "years": f["years"]}
                 for f, r in zip(sc["forecast"], path)]
        sc.update(cash_flows=flows, equity_adjustments=deepcopy(bridge))
        terminal = sc["terminal"]
        if terminal["type"] == "perpetuity":
            growth = number(terminal, "growth_rate")
            roi = number(terminal, "incremental_return")
            require(roi > 0 and growth < roi and path[-1]["after_tax"] > 0,
                    "永续期要求正的稳态利润、正增量回报且高于增长率")
            terminal["next_cash_flow"] = path[-1]["after_tax"] * (1 + growth) * (1 - growth / roi)
        else:
            require(terminal == {"type": "finite"}, "有限寿命模型不得附加终值")
        return path, _scenario_value(sc, "经营模型", method, scale).equity_value / scale

    calendar = None
    for key in SCENARIOS:
        sc = scenarios[key]
        text(sc, "basis")
        if sc["terminal"]["type"] == "perpetuity":
            text(sc["terminal"], "basis")
        dates = []
        last = start
        if "roll_forward" in sc:
            last = date.fromisoformat(sc["roll_forward"]["period_end"])
            require(last <= cutoff and 350 <= (last-start).days <= 380,
                    "过渡年度须已结束且紧接最近披露财年")
        require(isinstance(sc["forecast"], list) and sc["forecast"], "缺少逐年经营预测")
        for i, row in enumerate(sc["forecast"]):
            end = date.fromisoformat(text(row, "period_end"))
            require(350 <= (end - last).days <= 380, "须逐个完整财年预测，不得跳年")
            years = number(row, "years")
            remaining = number(row, "remaining") if "remaining" in row else 1
            require(0 < remaining <= 1 and (i == 0 or remaining == 1), "只有首期可折算剩余现金流")
            if i == 0 and (cutoff - last).days > 30:
                require("remaining" in row, "请明确首期未实现现金流的比例及口径")
            if last > cutoff:
                require(years >= (last - cutoff).days / 365.25 - .05, "折现时点不能早于财年开始")
            require(end > cutoff and 0 < years <= (end - cutoff).days / 365.25 + .05,
                    "预测财年须在研究日之后，折现时点不能晚于期末")
            dates.append((end, years, remaining))
            last = end
        require(calendar is None or calendar == dates, "三情景财年及折现口径须一致")
        calendar = dates
        histories[key], value = simulate(sc)
        if key == "base":
            base_value = value

    impacts = []
    for case in model["judgments"]:
        variant = deepcopy(scenarios["base"])
        require(case["id"] not in {x["id"] for x in impacts}, "重复商业判断编号")
        for field in ("id", "claim", "basis", "action"):
            text(case, field)
        refs = case["fact_ids"]
        require(isinstance(refs, list) and refs and all(
            ref in facts and facts[ref]["status"] in {"reported", "calculated"} for ref in refs
        ), "商业判断须关联有效事实")
        require(isinstance(case["changes"], dict) and case["changes"], "缺少商业判断的替代假设")
        for key, series in case["changes"].items():
            require(key in _drivers(method, regulated) and isinstance(series, list)
                    and len(series) == len(calendar), "替代假设须逐年列出同口径经营驱动")
            for row, new in zip(variant["forecast"], series):
                row["drivers"][key] = new
        path, value = simulate(variant)
        delta = [x["amount"] - y["amount"] for x, y in
                 zip(variant["cash_flows"], scenarios["base"]["cash_flows"])]
        require(any(delta) or value != base_value, "替代假设没有改变现金流或价值")
        target = case["period_end"]
        require(target in {r["period_end"] for r in path} and
                date.fromisoformat(case["review_on"]) >= date.fromisoformat(target),
                "验证日须对应预测期且不早于期末")
        require(case["watch"] in {"revenue", "profit", "margin", "cash_flow"} and
                case["breach"] in {"below", "above"}, "未知证伪指标或方向")
        number(case, "threshold")
        impacts.append({**case, "cash_deltas": delta, "equity_delta": value - base_value,
                        "stressed_value": value})
    require(impacts, "数值估值须量化重要商业判断")
    return {"paths": histories, "impacts": impacts}


def compile_model(pack, *, refresh=False):
    """唯一写入点是显式生成命令。正常校验始终拒绝陈旧的算出值。"""
    copy = deepcopy(pack)
    try:
        require("operating_model" in copy, "缺少经营模型 operating_model，无法从原始财务事实复算")
        result = _build(copy)
        if not refresh and copy["valuation"] != pack["valuation"]:
            raise ValueError("现金流、终值或权益桥接与经营模型不符，请重新生成估值")
        return copy, result
    except (KeyError, TypeError, AttributeError, OverflowError, IndexError) as exc:
        raise ValueError(f"经营模型数据缺失或格式错误：{exc}") from exc
