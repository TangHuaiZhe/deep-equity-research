#!/usr/bin/env python3
"""General Dynamics（GD）三情景 FCFF 估值、敏感性、反向 DCF 与 owner earnings。单位：百万美元。"""
import json

SHARES = 270.2          # 百万股（2026Q3 基本加权）
NET_DEBT = 7016 - 2017  # 有息负债 − 现金（2026-10-04）
REV26 = 56650           # FY2026 指引中点
TAX = 0.18
DA_RATE = 0.0175
CAPEX_RATE = 0.020
NWC_RATE = 0.05         # ΔNWC = 5% × Δ收入

SCEN = {
    "bear": dict(growth=[0.015]*5, margin=[0.099, 0.098, 0.098, 0.097, 0.097],
                 wacc=0.080, g=0.0175, prob=0.30),
    "base": dict(growth=[0.045, 0.042, 0.039, 0.036, 0.033],
                 margin=[0.106, 0.107, 0.108, 0.108, 0.109],
                 wacc=0.075, g=0.0225, prob=0.45),
    "bull": dict(growth=[0.065, 0.060, 0.055, 0.050, 0.045],
                 margin=[0.110, 0.112, 0.113, 0.114, 0.115],
                 wacc=0.070, g=0.025, prob=0.25),
}


def run(p):
    rev, prev, flows = REV26, REV26, []
    for gr, mg in zip(p["growth"], p["margin"]):
        rev = prev * (1 + gr)
        op = rev * mg
        nopat = op * (1 - TAX)
        da, capex = rev * DA_RATE, rev * CAPEX_RATE
        dnwc = (rev - prev) * NWC_RATE
        fcf = nopat + da - capex - dnwc
        flows.append({"years": len(flows) + 1, "amount": round(fcf, 1),
                      "revenue": round(rev, 1), "margin": mg})
        prev = rev
    tv_ncf = flows[-1]["amount"] * (1 + p["g"])
    pv_explicit = sum(f["amount"] / (1 + p["wacc"]) ** f["years"] for f in flows)
    pv_tv = tv_ncf / (p["wacc"] - p["g"]) / (1 + p["wacc"]) ** 5
    ev = pv_explicit + pv_tv
    equity = ev - NET_DEBT
    return {"cash_flows": [{"years": f["years"], "amount": f["amount"]} for f in flows],
            "revenue_path": [f["revenue"] for f in flows],
            "discount_rate": p["wacc"],
            "terminal": {"type": "perpetuity", "growth_rate": p["g"], "next_cash_flow": round(tv_ncf, 1)},
            "equity_adjustments": [
                {"name": "有息负债", "basis": "2026-10-04：短期债务 7.56 亿＋长期债务 62.60 亿美元", "amount": -7016.0, "kind": "debt"},
                {"name": "现金及等价物", "basis": "2026-10-04 资产负债表", "amount": 2017.0, "kind": "non_operating"}],
            "probability": p["prob"],
            "enterprise_value": round(ev, 1),
            "equity_value": round(equity, 1),
            "per_share": round(equity / SHARES, 2),
            "terminal_share": round(pv_tv / ev, 3),
            "note": f"五年显性预测 FY2027–FY2031；终值占企业价值 {pv_tv/ev:.0%}。"}


out = {"as_of_date": "2026-12-30", "ticker": "GD", "exchange": "NYSE",
       "security_class": "common_stock", "method": "fcff", "currency": "USD",
       "unit": "USD_million", "shares": SHARES, "net_debt": NET_DEBT,
       "scenarios": {}}
for k, p in SCEN.items():
    out["scenarios"][k] = run(p)

w = sum(out["scenarios"][k]["equity_value"] * SCEN[k]["prob"] for k in SCEN)
out["weighted_equity"] = round(w, 1)
out["market_cap"] = 102812.0
out["expected_return"] = round(w / out["market_cap"] - 1, 4)
out["margin_of_safety_cap"] = round(w * 0.7, 1)

# 敏感性：WACC × 永续增速（以基准情景现金流）
waccs = [0.070, 0.0725, 0.075, 0.0775, 0.080]
gs = [0.0175, 0.020, 0.0225, 0.025, 0.0275]
rows = []
for wc in waccs:
    vals = []
    for g in gs:
        p = dict(SCEN["base"]); p["wacc"] = wc; p["g"] = g
        vals.append(run(p)["equity_value"])
    rows.append({"wacc": wc, "values": vals})
out["sensitivity"] = {"growth": gs, "rows": rows}

# 反向 DCF：解出让企业价值等于当前 EV 的终值经营利润率
target_equity = 102812.0
target_ev = target_equity + NET_DEBT


def ev_at(margin):
    p = dict(SCEN["base"]); p["margin"] = [margin] * 5
    return run(p)["enterprise_value"]


lo, hi = 0.03, 0.20
for _ in range(80):
    mid = (lo + hi) / 2
    if ev_at(mid) < target_ev:
        lo = mid
    else:
        hi = mid
implied = (lo + hi) / 2
base_ev = out["scenarios"]["base"]["enterprise_value"]
out["reverse_dcf"] = {"implied_terminal_margin": round(implied, 4),
                      "base_terminal_margin": 0.109,
                      "target_equity": target_equity,
                      "target_ev": target_ev}
base_run = run(SCEN["base"])
pv_exp = sum(f["amount"] / (1.075) ** f["years"] for f in base_run["cash_flows"])
out["reverse_terminal"] = {
    "required_ev": round(target_ev, 1),
    "pv_explicit": round(pv_exp, 1),
    "required_pv_tv": round(target_ev - pv_exp, 1),
    "required_tv": round((target_ev - pv_exp) * 1.075 ** 5, 1),
    "required_tv_ncf": round((target_ev - pv_exp) * 1.075 ** 5 * (0.075 - 0.0225), 1),
    "model_tv_ncf": base_run["terminal"]["next_cash_flow"],
}

# owner earnings DCF
oe0 = 4750.0
path = [oe0 * 1.03 ** (i + 1) for i in range(5)]
pv_oe = sum(v / 1.085 ** (i + 1) for i, v in enumerate(path))
tv_oe = path[-1] * 1.0225 / (0.085 - 0.0225)
pv_tv_oe = tv_oe / 1.085 ** 5
oe_eq = pv_oe + pv_tv_oe - NET_DEBT
out["owner_earnings"] = {"oe0": oe0, "path": [round(x, 1) for x in path],
                         "pv_explicit": round(pv_oe, 1), "tv": round(tv_oe, 1),
                         "pv_tv": round(pv_tv_oe, 1), "equity": round(oe_eq, 1),
                         "per_share": round(oe_eq / SHARES, 2),
                         "discount": 0.085, "growth_stage": 0.03, "terminal_growth": 0.0225}

json.dump(out, open("model_out.json", "w"), ensure_ascii=False, indent=1)
for k in ("bear", "base", "bull"):
    s = out["scenarios"][k]
    print(k, s["equity_value"], s["per_share"], f"{s['terminal_share']:.0%}", s["revenue_path"][-1])
print("weighted", out["weighted_equity"], "exp", out["expected_return"], "cap", out["margin_of_safety_cap"])
print("reverse margin", out["reverse_dcf"]["implied_terminal_margin"], out["reverse_terminal"])
print("owner", out["owner_earnings"]["equity"], out["owner_earnings"]["per_share"])
print("sens center", rows[2]["values"][2])
