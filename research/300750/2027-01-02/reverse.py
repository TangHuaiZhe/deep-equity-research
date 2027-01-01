"""独立复算宁德时代估值。运行 python3 reverse.py 即可，金额用人民币亿元。"""

import json
from math import isclose
from pathlib import Path


def assert_equal(actual, expected):
    if not isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-6):
        raise ValueError(f"复算结果 {actual} 与底稿 {expected} 不一致")


def solve(increasing_function, target, lower=-0.20, upper=0.30):
    if not increasing_function(lower) < target < increasing_function(upper):
        raise ValueError("目标价值在搜索区间外")
    for _ in range(60):
        mid = (lower + upper) / 2
        if increasing_function(mid) < target:
            lower = mid
        else:
            upper = mid
    return (lower + upper) / 2


def main():
    directory = Path(__file__).resolve().parent
    pack = json.loads((directory / "facts.json").read_text(encoding="utf-8"))
    lock = json.loads((directory / "forecast.json").read_text(encoding="utf-8"))
    model, valuation, quote = (
        pack[k] for k in ("operating_model", "valuation", "quote")
    )
    facts = {f["id"]: f for f in pack["facts"]}

    def original(id):
        record = facts[id]
        if record["unit"] != "CNY_million" or record["status"] != "reported":
            raise ValueError(f"{id} 缺少原始百万人民币金额")
        return record["value"] / 100

    def bridge_item(item):
        sign = 1 if item["kind"] == "non_operating" else -1
        return sign * original(item["fact_id"]) * item.get("fraction", 1)

    bridge = sum(map(bridge_item, model["bridge"]))
    revenue = original(model["revenue_id"])
    margin = original(model["profit_id"]) / revenue
    scenarios = valuation["scenarios"]

    def value(name="base", changes=None, constant_volume=None, discount_rate=None):
        scenario = scenarios[name]
        roll = scenario["roll_forward"]
        sales = revenue * (1 + roll["revenue_growth"])
        op_margin = margin + roll["margin_change"]
        discount = scenario["discount_rate"] if discount_rate is None else discount_rate
        current = bridge
        for index, row in enumerate(scenario["forecast"]):
            d = row["drivers"].copy()
            for name, series in (changes or {}).items():
                d[name] = series[index]
            volume = d["volume_growth"] if constant_volume is None else constant_volume
            previous = sales
            sales *= (1 + volume) * (1 + d["price_growth"])
            op_margin += d["margin_change"]
            after_tax = sales * op_margin * (1 - d["tax_rate"])
            fcf = after_tax + sales * (d["da_rate"] - d["capex_rate"])
            fcf -= (sales - previous) * d["wc_rate"]
            if changes is None and constant_volume is None:
                assert_equal(fcf, scenario["cash_flows"][index]["amount"])
            current += fcf / (1 + discount) ** row["years"]
        steady = scenario["terminal"]
        g = steady["growth_rate"]
        terminal = after_tax * (1 + g) * (1 - g / steady["incremental_return"])
        return current + terminal / (discount - g) / (1 + discount) ** row["years"]

    for key in scenarios:
        result = value(key)
        assert_equal(result, lock["equity_values"][key] / 1e8)
        print(key, round(result, 2))
    for item in model["judgments"]:
        target = next(x for x in lock["impacts"] if x["id"] == item["id"])
        result = value(changes=item["changes"])
        assert_equal(result, target["stressed_value"])
        print(item["claim"], round(result, 2))
    assert_equal(value() * (1 - valuation["required_discount"]), lock["ceiling"] / 1e8)

    def historical(year, field):
        key = f"F-ROIC-{year}-{field}"
        return original(key) if key in facts else 0.0

    def capital(year):
        return sum(
            historical(year, field)
            for field in (
                "TOTAL_EQUITY",
                "SHORT_LOAN",
                "LONG_LOAN",
                "BOND_PAYABLE",
                "NONCURRENT_LIAB_1YEAR",
                "LEASE_LIAB",
            )
        )

    def net_operating_profit(year):
        operating = historical(year, "OPERATE_PROFIT") + historical(
            year, "FINANCE_EXPENSE"
        )
        operating -= sum(
            historical(year, field)
            for field in ("INVEST_INCOME", "FAIRVALUE_CHANGE_INCOME", "OTHER_INCOME")
        )
        effective_tax = historical(year, "INCOME_TAX") / historical(
            year, "TOTAL_PROFIT"
        )
        return operating * (1 - effective_tax)

    for year in range(2021, 2026):
        avg_capital = (capital(year - 1) + capital(year)) / 2
        print(
            f"{year} 保守投入资本回报率 {net_operating_profit(year) / avg_capital:.2%}"
        )
    incremental_return = (net_operating_profit(2025) - net_operating_profit(2020)) / (
        capital(2025) - capital(2020)
    )
    print(f"五年增量投入资本回报 {incremental_return:.2%}")

    print("权益调整", bridge)
    for market in quote["markets"]:
        cap = market["price"] * market["fx_to_report"] * quote["total_shares"] / 1e8

        def at_volume(volume):
            return value(constant_volume=volume)

        print(
            market["label"],
            round(cap, 2),
            "支撑现价及安全边际分别所需销量增速",
            [
                solve(at_volume, cap / (1 - gap))
                for gap in (0, valuation["required_discount"])
            ],
        )
        print(
            "基准现金流隐含的折现率",
            solve(lambda rate: -value(discount_rate=rate), -cap, 0.03, 0.30),
        )

    op = original("F-M25-OP")
    op += original("F-M25-FIN") - sum(
        original(k) for k in ("F-M25-INV", "F-M25-FV", "F-M25-O")
    )
    taxed = op * (1 - original("F-M25-TAX") / original("F-M25-PT"))
    earnings = taxed + original("F-2025-DA") - 350 - 0.05 * revenue * 0.08
    flow = earnings * (1 + scenarios["base"]["roll_forward"]["revenue_growth"])
    discounted = sum(flow * (1.06 / 1.09) ** yr for yr in range(1, 11))
    discounted += flow * (1.06 / 1.09) ** 10 * 1.02 / 0.07 + bridge
    print("2025股东盈余及简化交叉价值", earnings, discounted)


if __name__ == "__main__":
    main()
