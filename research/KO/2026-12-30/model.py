"""KO（The Coca-Cola Company）三情景 FCFF 估值、敏感性、反向 DCF、owner earnings。
金额单位：百万美元。估值基准日 2026-12-30，行情 2026-12-29 收盘。
"""
import json

PRICE = 94.70
CAP = 407390.0
NET_DEBT = 27934.0
NCI = 2161.0
TAX = 0.197
EQ0 = 2200.0
REV0 = 51290.0


def build(g_path, margin_path, wacc, g_term, rev0=REV0, da=0.021, capex=0.043, nwc=0.02,
          eq0=EQ0, eq_g=0.03):
    rev, prev, flows, pv = rev0, rev0, [], 0.0
    eq = eq0
    for i, g in enumerate(g_path):
        rev = rev * (1 + g)
        ebit = rev * margin_path[i]
        eq = eq * (1 + eq_g)
        fcff = ebit * (1 - TAX) + rev * da - rev * capex - (rev - prev) * nwc + eq
        flows.append({"years": i + 1, "amount": round(fcff, 1), "revenue": round(rev, 1),
                      "ebit_margin": round(margin_path[i], 4)})
        pv += fcff / (1 + wacc) ** (i + 1)
        prev = rev
    last = flows[-1]["amount"]
    tv = last * (1 + g_term) / (wacc - g_term)
    pv_tv = tv / (1 + wacc) ** len(flows)
    ev = pv + pv_tv
    equity = ev - NET_DEBT - NCI
    return dict(cash_flows=flows, discount_rate=wacc,
                terminal={"type": "perpetuity", "growth_rate": g_term,
                          "next_cash_flow": round(last * (1 + g_term), 1)},
                pv_explicit=round(pv, 1), tv=round(tv, 1), pv_tv=round(pv_tv, 1),
                terminal_share=round(pv_tv / ev, 4), ev=round(ev, 1),
                equity_value=round(equity, 1), per_share=round(equity / 4314.0, 2),
                upside=round(equity / CAP - 1, 4))


G = [0.045, 0.045, 0.042, 0.040, 0.038]
base = build(G, [0.302, 0.306, 0.310, 0.313, 0.315], 0.070, 0.025)
bear = build([0.010, 0.015, 0.018, 0.020, 0.020], [0.288, 0.285, 0.283, 0.282, 0.282],
             0.075, 0.020, rev0=REV0 * 0.995)
bull = build([0.055, 0.052, 0.050, 0.047, 0.045], [0.312, 0.320, 0.326, 0.330, 0.333],
             0.066, 0.0275)

for s in (base, bear, bull):
    s["equity_adjustments"] = [
        {"name": "有息负债扣除", "kind": "debt", "amount": -NET_DEBT,
         "basis": "2026-10-02 有息负债 41,619 − 现金 13,454 − 短期投资 231"},
        {"name": "少数股东权益扣除", "kind": "other_claim", "amount": -NCI,
         "basis": "2026-10-02 少数股东权益 2,161"},
    ]

P = {"bear": 0.30, "base": 0.45, "bull": 0.25}
for k in ("bear", "base", "bull"):
    {"bear": bear, "base": base, "bull": bull}[k]["probability"] = P[k]

weighted = sum(P[k] * {"bear": bear, "base": base, "bull": bull}[k]["equity_value"] for k in P)
expected_return = weighted / CAP - 1
cap30 = weighted * 0.70

# 敏感性（与 valuation.py 同公式）
rates = [0.065, 0.070, 0.075]
growths = [0.020, 0.025, 0.030]
sens = {}
for r in rates:
    for g in growths:
        sens[f"{r:.3f}_{g:.3f}"] = build(G, [0.302, 0.306, 0.310, 0.313, 0.315], r, g)["equity_value"]

# 反向 DCF：求使 EV=当前市值+净债+少数股东 的终值年份经营利润率
target_ev = CAP + NET_DEBT + NCI
lo, hi = 0.20, 0.60
for _ in range(90):
    mid = (lo + hi) / 2
    m = [(0.302 + mid) / 2, (0.304 + mid) / 2, (0.306 + mid) / 2, (0.309 + mid) / 2, mid]
    if build(G, m, 0.070, 0.025)["ev"] < target_ev:
        lo = mid
    else:
        hi = mid
req = mid
req_model = build(G, [(0.302 + req) / 2, (0.304 + req) / 2, (0.306 + req) / 2, (0.309 + req) / 2, req],
                  0.070, 0.025)

# owner earnings（股权口径）
OE0 = 13400.0
def owner(oe0, g, gt, r, years=5):
    pv, oe = 0.0, oe0
    for i in range(years):
        oe *= (1 + g)
        pv += oe / (1 + r) ** (i + 1)
    tv = oe * (1 + gt) / (r - gt)
    pv_tv = tv / (1 + r) ** years
    return dict(pv_explicit=round(pv, 1), pv_tv=round(pv_tv, 1),
                equity=round(pv + pv_tv, 1), per_share=round((pv + pv_tv) / 4314.0, 2))
oe = dict(oe0=OE0, **owner(OE0, 0.035, 0.025, 0.082))

out = dict(assumptions=dict(price=PRICE, cap=CAP, net_debt=NET_DEBT, nci=NCI, tax=TAX,
                            rev0=REV0, eq_income0=EQ0, shares=4314.0),
           base=base, bear=bear, bull=bull, probabilities=P,
           weighted_equity=round(weighted, 1), expected_return=round(expected_return, 4),
           cap_30pct=round(cap30, 1), cap_30pct_per_share=round(cap30 / 4314.0, 2),
           sensitivity=sens,
           reverse_dcf=dict(target_ev=round(target_ev, 1), required_terminal_margin=round(req, 4),
                            ev_check=req_model["ev"], pv_explicit=req_model["pv_explicit"],
                            pv_tv=req_model["pv_tv"], terminal_share=req_model["terminal_share"],
                            terminal_next_cf=req_model["terminal"]["next_cash_flow"]),
           owner_earnings=oe)
json.dump(out, open("model_out.json", "w"), ensure_ascii=False, indent=1)

print("base", base["equity_value"], base["per_share"], base["terminal_share"], base["upside"])
print("bear", bear["equity_value"], bear["per_share"], bear["upside"])
print("bull", bull["equity_value"], bull["per_share"], bull["upside"])
print("weighted", round(weighted), "exp_ret", round(expected_return, 4), "cap30", round(cap30),
      "cap30/sh", out["cap_30pct_per_share"])
print("reverse margin", round(req, 4), "ev_check", req_model["ev"], "target", round(target_ev))
print("owner", oe)
print({k: round(v / 1000, 1) for k, v in sens.items()})
print("implied return at price: fcf yield", round(13400 / CAP, 4))
