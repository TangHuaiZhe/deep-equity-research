#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TEAM（Atlassian）三情景 FCFF + 反向 DCF + owner earnings。单位：百万美元。"""
import json

SHARES = 251.852974          # 2026-10-30 A 157,719,357 + B 94,133,617
PRICE = 129.16               # 2026-12-29 收盘（美东）
CASH = 1120.504              # 2026-09-30 现金及等价物
DEBT = 990.045               # 长期借款（2029/2034 票据账面）
TAX = 0.21
G = 0.03                     # 永续增速


def run(rev0, growth, ngm, sbc_pct, wacc, capex_pct=0.008, nwc_pct=0.01,
        da_pct=0.022, years=5):
    """rev0 起点收入；growth/ngm/sbc_pct 逐年列表；EBIT 含 SBC、不含无形资产摊销。"""
    rev = rev0
    fcffs, detail = [], []
    for i in range(years):
        rev = rev * (1 + growth[i])
        ebit = rev * (ngm[i] - sbc_pct[i])
        da = rev * da_pct
        capex = rev * capex_pct
        dnwc = (rev - rev / (1 + growth[i])) * nwc_pct
        f = ebit * (1 - TAX) + da - capex - dnwc
        fcffs.append(f)
        detail.append(dict(year=2027 + i, revenue=rev, ebit=ebit, fcff=f))
    tv = fcffs[-1] * (1 + G) / (wacc - G)
    pv = sum(f / (1 + wacc) ** (i + 1) for i, f in enumerate(fcffs))
    pv_tv = tv / (1 + wacc) ** years
    ev = pv + pv_tv
    eq = ev + CASH - DEBT
    return dict(equity=eq, ev=ev, pv_explicit=pv, pv_terminal=pv_tv,
                terminal_share=pv_tv / ev, detail=detail,
                per_share=eq / SHARES)


base = run(6572.308,
           [0.190, 0.167, 0.145, 0.125, 0.110],
           [0.265, 0.272, 0.280, 0.288, 0.295],
           [0.220, 0.200, 0.185, 0.172, 0.160],
           0.100)
bull = run(6572.308,
           [0.230, 0.210, 0.190, 0.165, 0.140],
           [0.275, 0.290, 0.305, 0.315, 0.325],
           [0.215, 0.190, 0.170, 0.155, 0.145],
           0.092)
bear = run(6572.308,
           [0.140, 0.110, 0.085, 0.065, 0.050],
           [0.245, 0.248, 0.250, 0.252, 0.252],
           [0.230, 0.215, 0.205, 0.198, 0.192],
           0.110)

W = {"bear": 0.30, "base": 0.50, "bull": 0.20}
weighted = sum(W[k] * v["equity"] for k, v in
               (("bear", bear), ("base", base), ("bull", bull)))


def reverse(target_equity, growth, ngm, sbc, wacc=0.100):
    lo, hi = -0.05, 0.12
    for _ in range(80):
        mid = (lo + hi) / 2
        v = run(6572.308, [mid] * 5, ngm, sbc, wacc)["equity"]
        if v < target_equity:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# 反向：现价市值对应的五年收入增速（保持基准利润率路径）
rev_g = reverse(PRICE * SHARES, None, base_m := [0.265, 0.272, 0.280, 0.288, 0.295],
                [0.220, 0.200, 0.185, 0.172, 0.160])
# 反向：现价市值对应的 FY2031 稳态 EBIT 利润率（保持基准增速）
def reverse_margin(target):
    lo, hi = 0.02, 0.45
    for _ in range(80):
        mid = (lo + hi) / 2
        v = run(6572.308, [0.190, 0.167, 0.145, 0.125, 0.110], [mid] * 5,
                [0.220, 0.200, 0.185, 0.172, 0.160], 0.100)["equity"]
        if v < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2

mktcap = PRICE * SHARES
owner = {
    "fy2026_fcf": 1353.135 - 34.060,
    "fy2026_sbc": 1606.561,
    "ttm_fcf": (1353.135 - 34.060) + (468.530 - 5.976) - (128.715 - 14.112),
    "ttm_sbc": 1606.561 + 356.487 - 351.127,
}
owner["fy2026_owner"] = owner["fy2026_fcf"] - owner["fy2026_sbc"]
owner["ttm_owner"] = owner["ttm_fcf"] - owner["ttm_sbc"]

out = {
    "market": {"price": PRICE, "shares": SHARES, "market_cap": mktcap,
               "net_cash": CASH - DEBT, "as_of": "2026-12-29"},
    "valuation": {"bear": bear["equity"], "base": base["equity"],
                  "bull": bull["equity"], "weighted": weighted,
                  "weights": W,
                  "per_share": {"bear": bear["per_share"], "base": base["per_share"],
                                "bull": bull["per_share"], "weighted": weighted / SHARES},
                  "terminal_share_base": base["terminal_share"],
                  "wacc": {"bear": 0.110, "base": 0.100, "bull": 0.092}},
    "reverse_dcf": {"revenue_cagr": rev_g, "steady_ebit_margin": reverse_margin(mktcap),
                    "wacc": 0.100},
    "owner_earnings": owner,
    "detail": {"base": base["detail"], "bull": bull["detail"], "bear": bear["detail"]},
    "sensitivity": {},
}
for w in (0.090, 0.095, 0.100, 0.105, 0.110):
    row = {}
    for g in (0.020, 0.025, 0.030, 0.035):
        globals()["G"] = g
        row[f"{g:.3f}"] = run(6572.308, [0.190, 0.167, 0.145, 0.125, 0.110],
                              [0.265, 0.272, 0.280, 0.288, 0.295],
                              [0.220, 0.200, 0.185, 0.172, 0.160], w)["equity"]
    out["sensitivity"][f"{w:.3f}"] = row
globals()["G"] = 0.03

json.dump(out, open("model_out.json", "w"), ensure_ascii=False, indent=1)
for k in ("bear", "base", "bull", "weighted"):
    print(k, round(out["valuation"][k]), "per share", round(out["valuation"]["per_share"][k], 2))
print("mktcap", round(mktcap), "terminal share", round(base["terminal_share"], 3))
print("reverse cagr", round(rev_g * 100, 2), "%  reverse steady margin", round(out["reverse_dcf"]["steady_ebit_margin"] * 100, 2), "%")
print("owner", {k: round(v) for k, v in owner.items()})
print("sens", {k: {kk: round(vv) for kk, vv in r.items()} for k, r in out["sensitivity"].items()})
