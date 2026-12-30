#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ESTC FCFF 三情景 + owner earnings 交叉核验。金额单位：百万美元。"""
import json, itertools

BASE_REV = 1739.331          # FY2026
FY27_REV = 2004.0            # 指引中值
SHARES = 108.0               # 稀释股数（百万）
CASH_SEC = 1422.6
DEBT = 571.5
MKT_CAP = 8358.7

def path(fy27, growths):
    rev = [fy27]
    for g in growths:
        rev.append(rev[-1] * (1 + g))
    return rev

SCEN = {
    "bear": dict(rev=path(2000.0, [0.10, 0.08, 0.07, 0.06, 0.05]),
                 margins=[0.010, 0.030, 0.045, 0.055, 0.065, 0.070],
                 wacc=0.11, g=0.025, prob=0.30),
    "base": dict(rev=path(FY27_REV, [0.15, 0.135, 0.12, 0.11, 0.10]),
                 margins=[0.025, 0.050, 0.070, 0.090, 0.105, 0.120],
                 wacc=0.10, g=0.030, prob=0.45),
    "bull": dict(rev=path(2008.0, [0.19, 0.17, 0.15, 0.13, 0.12]),
                 margins=[0.040, 0.070, 0.100, 0.125, 0.145, 0.160],
                 wacc=0.09, g=0.035, prob=0.25),
}
DA_PCT, CAPEX_PCT, NWC_PCT, TAX = 0.013, 0.005, 0.015, 0.21

def build(name):
    s = SCEN[name]
    rev, prev = s["rev"], BASE_REV
    flows = []
    for i, (r, m) in enumerate(zip(rev, s["margins"]), start=1):
        ebit = r * m
        nopat = ebit * (1 - TAX)
        da = r * DA_PCT
        capex = r * CAPEX_PCT
        dnwc = (r - prev) * NWC_PCT
        flows.append({"years": i, "amount": round(nopat + da - capex - dnwc, 1)})
        prev = r
    pv = sum(f["amount"] / (1 + s["wacc"]) ** f["years"] for f in flows)
    tv_cf = flows[-1]["amount"] * (1 + s["g"])
    tv = tv_cf / (s["wacc"] - s["g"])
    pv_tv = tv / (1 + s["wacc"]) ** 6
    ev = pv + pv_tv
    equity = ev + CASH_SEC - DEBT
    return {
        "cash_flows": flows, "discount_rate": s["wacc"],
        "terminal": {"type": "perpetuity", "growth_rate": s["g"], "next_cash_flow": round(tv_cf, 1)},
        "terminal_share": round(pv_tv / ev, 4),
        "equity_adjustments": [
            {"name": "现金及有价证券", "kind": "non_operating", "amount": CASH_SEC,
             "basis": "2026-10-31 现金 744.895 ＋ 有价证券 677.706"},
            {"name": "2029 年到期 4.125% 优先票据", "kind": "debt", "amount": -DEBT,
             "basis": "2026-10-31 长期债务账面净额 571.498"},
        ],
        "probability": s["prob"], "equity_value": round(equity, 1),
        "per_share": round(equity / SHARES, 2),
        "note": "", "ev": round(ev, 1), "pv_explicit": round(pv, 1),
    }

scen = {k: build(k) for k in SCEN}
scen["bear"]["note"] = "增速降至 5%、GAAP 营业利润率长期停在 7%（股权激励占比不降），折现率 11%"
scen["base"]["note"] = "按 FY2027 指引起步，增速六年降至 10%，GAAP 营业利润率升至 12%，股权激励占比降到一成"
scen["bull"]["note"] = "AI 检索带来新增量，增速维持 12% 以上，GAAP 营业利润率到 16%，折现率 9%"

weighted = sum(scen[k]["equity_value"] * SCEN[k]["prob"] for k in scen)
print("概率加权权益价值", round(weighted, 1), "对应市值", MKT_CAP, "期望回报", round(weighted / MKT_CAP - 1, 4))
for k in scen:
    print(k, "EV", scen[k]["ev"], "权益", scen[k]["equity_value"], "每股", scen[k]["per_share"],
          "较现价", round(scen[k]["equity_value"] / MKT_CAP - 1, 4), "终值占比", scen[k]["terminal_share"])

# 反向 DCF：在 base 的 WACC/g 与显性期现金流下，解出让权益价值等于当前市值的终值现金流
def equity_for(tv_cf, wacc=0.10, g=0.03, flows=None):
    flows = flows or scen["base"]["cash_flows"]
    pv = sum(f["amount"] / (1 + wacc) ** f["years"] for f in flows)
    tv = tv_cf / (wacc - g)
    return pv + tv / (1 + wacc) ** 6 + CASH_SEC - DEBT

target_cf = None
lo, hi = 100.0, 3000.0
for _ in range(200):
    mid = (lo + hi) / 2
    if equity_for(mid) < MKT_CAP:
        lo = mid
    else:
        hi = mid
target_cf = round((lo + hi) / 2, 1)
revs = SCEN["base"]["rev"]
rev32 = revs[-1]
implied_margin = (target_cf - rev32 * (DA_PCT - CAPEX_PCT) - (revs[-1] - revs[-2]) * NWC_PCT) / (1 - TAX) / rev32
print("反向DCF 终值首期FCFF", target_cf, "隐含 FY2032 GAAP 营业利润率", round(implied_margin, 4))

# owner earnings DCF：OE = FCFF - SBC，SBC 占比从 17% 降到 9%
sbc_pct = [0.160, 0.150, 0.135, 0.120, 0.105, 0.090]
oe_flows = []
for f, r, p in zip(scen["base"]["cash_flows"], revs, sbc_pct):
    oe_flows.append({"years": f["years"], "amount": round(f["amount"] - r * p, 1)})
pv_oe = sum(f["amount"] / (1.082) ** f["years"] for f in oe_flows)
tv_oe = oe_flows[-1]["amount"] * 1.04 / (0.082 - 0.04)
pv_tv_oe = tv_oe / (1.082) ** 6
eq_oe = pv_oe + pv_tv_oe + CASH_SEC - DEBT
print("OE 路径", [f["amount"] for f in oe_flows])
print("owner earnings DCF 权益", round(eq_oe, 1), "每股", round(eq_oe / SHARES, 2))

val = {
    "as_of_date": "2026-12-30", "ticker": "ESTC", "exchange": "NYSE",
    "security_class": "ordinary_shares", "method": "fcff", "currency": "USD",
    "unit": "USD_million", "benchmark_scenario": "base", "required_discount": 0.30,
    "margin_basis": "以基准情景权益价值为锚，要求 30% 折价；当前总市值高于基准情景价值，安全边际为负。",
    "scenarios": scen,
}
assessment = {
    "verdict": "unattractive",
    "reason": ("生意在改善——Q2 FY2027 首次实现 GAAP 经营盈利、cRPO 增长 19%——但价格把改善之后的十年也算了进去：现价对应约 4.5 倍 TTM 收入、"
               "接近 90 倍 owner earnings，而自由现金流几乎等于股权激励，股东真正拿到的现金接近零。估值基准情景的权益价值低于当前总市值，"
               "安全边际为负；只有 AI 检索带来持续 12% 以上增长、并把 GAAP 营业利润率推到 16% 的乐观情景，才勉强对得起今天的价格。"),
}

pack = json.load(open("facts_base.json"))
pack["valuation"] = val
pack["price_assessment"] = assessment
json.dump(pack, open("facts.json", "w"), ensure_ascii=False, indent=1)
json.dump({"weighted_equity": weighted, "reverse_cf": target_cf, "implied_margin": implied_margin,
           "oe_equity": eq_oe, "oe_flows": oe_flows, "scenarios": scen}, open("model_out.json", "w"),
          ensure_ascii=False, indent=1)

# 折现率敏感性（仅作正文披露，不写入 valuation）
for w in (0.085, 0.09, 0.095, 0.10, 0.105, 0.11):
    pv = sum(f["amount"] / (1 + w) ** f["years"] for f in scen["base"]["cash_flows"])
    tv = scen["base"]["terminal"]["next_cash_flow"] / (w - 0.03)
    eq = pv + tv / (1 + w) ** 6 + CASH_SEC - DEBT
    print("WACC", w, "权益", round(eq, 1), "每股", round(eq / SHARES, 2))
