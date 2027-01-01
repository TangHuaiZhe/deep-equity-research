"""贵州茅台 2027-01-01 研究的独立复算。直接执行 python3 reverse.py，无第三方依赖。

原始金额为百万元，报价总市值为元，以下核算统一使用亿元。
仅适用本次完整十年、年末折现、永续增长的企业自由现金流模型。
"""

import json
from math import isclose
from pathlib import Path


def check(actual, expected):
    if not isclose(actual, expected, abs_tol=1e-7, rel_tol=1e-10):
        raise ValueError(f"复算不一致，得到 {actual}，底稿为 {expected}")


def solve(fn, target, lo=-0.05, hi=0.25):
    if not fn(lo) < target < fn(hi):
        raise ValueError("目标超出二分搜索区间")
    for _ in range(60):
        mid = (lo + hi) / 2
        if fn(mid) > target:
            hi = mid
        else:
            lo = mid
    return mid


def main():
    folder = Path(__file__).resolve().parent
    pack = json.loads((folder / "facts.json").read_text(encoding="utf-8"))
    frozen = json.loads((folder / "forecast.json").read_text(encoding="utf-8"))
    model = pack["operating_model"]
    scenarios = pack["valuation"]["scenarios"]
    if pack["valuation"]["unit"] != "CNY_yi" or pack["valuation"]["method"] != "fcff":
        raise ValueError("本程序只复算人民币亿元企业自由现金流")
    v = {
        x["id"]: x["value"] / 100
        for x in pack["facts"]
        if x["unit"] == "CNY_million" and x.get("status") == "reported"
    }
    bridge = sum(
        v[x["fact_id"]] * (1 if x["kind"] == "non_operating" else -1)
        for x in model["bridge"]
    )
    revenue = v[model["revenue_id"]]
    margin = v[model["profit_id"]] / revenue
    quote = pack["quote"]
    cap = quote["price"] * quote["total_shares"] / 1e8
    check(cap, quote["market_cap"] / 1e8)
    discount = pack["valuation"]["required_discount"]

    def value(key="base", growth=None, rate=None, changes=None):
        sc = scenarios[key]
        roll = sc["roll_forward"]
        sales = revenue * (1 + roll["revenue_growth"])
        mar = margin + roll["margin_change"]
        rate = sc["discount_rate"] if rate is None else rate
        total = bridge
        for i, row in enumerate(sc["forecast"]):
            d = dict(row["drivers"])
            for field, series in (changes or {}).items():
                d[field] = series[i]
            g = (
                growth
                if growth is not None
                else (1 + d["volume_growth"]) * (1 + d["price_growth"]) - 1
            )
            wc = sales * g * d["wc_rate"]
            sales *= 1 + g
            mar += d["margin_change"]
            profit = sales * mar * (1 - d["tax_rate"])
            flow = profit + sales * (d["da_rate"] - d["capex_rate"]) - wc
            if changes is None and growth is None:
                check(flow, sc["cash_flows"][i]["amount"])
            total += flow / (1 + rate) ** row["years"]
        t = sc["terminal"]
        steady = t["growth_rate"]
        terminal = (
            profit
            * (1 + steady)
            * (1 - steady / t["incremental_return"])
            / (rate - steady)
        )
        return total + terminal / (1 + rate) ** row["years"]

    print("权益调整", bridge)
    for key in scenarios:
        result = value(key)
        check(result, frozen["equity_values"][key] / 1e8)
        print(key, round(result, 2))
    for case in model["judgments"]:
        result = value(changes=case["changes"])
        frozen_case = next(x for x in frozen["impacts"] if x["id"] == case["id"])
        check(result, frozen_case["stressed_value"])
        print(case["claim"], round(result, 2))
    check(value() * (1 - discount), frozen["ceiling"] / 1e8)
    roll_factor = 1 + scenarios["base"]["roll_forward"]["revenue_growth"]
    print("基准观察上限", value() * (1 - discount))
    for target in (cap, cap / (1 - discount)):
        g = solve(lambda x: value(growth=x), target)
        print(
            "目标权益价值、收入年增、末年收入",
            target,
            g,
            revenue * roll_factor * (1 + g) ** 10,
        )
        for volume in [-0.02, 0, 0.01, 0.02, 0.03]:
            print(f"销量 {volume:+.0%}，净价 {(1 + g) / (1 + volume) - 1:.2%}")
    print("折现率敏感性", [(r, value(rate=r)) for r in (0.07, 0.08, 0.09)])
    print("持平所需折现率", solve(lambda x: -value(rate=x), -cap, 0.025, 0.2))

    def year(suffix):
        return v["F-FY2025-" + suffix]

    core = revenue - sum(year(k) for k in ["COST", "SURCHARGE", "SELL", "ADMIN", "RD"])
    nopat = core * (1 - year("INCOME-TAX") / year("PRETAX-PROFIT"))
    oe = (
        nopat
        + sum(year("DA" + str(i)) for i in range(1, 5))
        - year("CAPEX")
        - revenue * 0.02 * 0.35
    )

    def alternative(g):
        cash = oe * roll_factor
        return (
            bridge
            + sum(cash * ((1 + g) / 1.08) ** n for n in range(1, 11))
            + cash * ((1 + g) / 1.08) ** 10 * 1.02 / 0.06
        )

    print(
        "股东盈余近似、交叉价值、反向增长",
        oe,
        alternative(0.03),
        solve(alternative, cap),
    )


if __name__ == "__main__":
    main()
