# -*- coding: utf-8 -*-
"""豪迈科技（002595.SZ）FCFF 三情景估值模型。金额单位：亿元。"""
import json

BASE_REV = 126.3  # FY2026E 营业收入（2026 前三季 92.70 + 四季度约 33.6）
YEARS = 10


def run(rev0, growth, margins, tax, da, capex, dwc, wacc, g, roic_t, years=YEARS):
    rev, r = [], rev0
    for gr in growth[:years]:
        r *= 1 + gr
        rev.append(r)
    fcff, prev = [], rev0
    for i in range(years):
        m = margins[min(i, len(margins) - 1)]
        ebit = rev[i] * m
        nopat = ebit * (1 - tax)
        drev = rev[i] - prev
        capex_ratio = capex[i] if isinstance(capex, list) else capex
        dwc_ratio = dwc[i] if isinstance(dwc, list) else dwc
        f = nopat + rev[i] * da - rev[i] * capex_ratio - drev * dwc_ratio
        fcff.append(f)
        prev = rev[i]
    pv = sum(f / (1 + wacc) ** (i + 1) for i, f in enumerate(fcff))
    nopat_t = rev[-1] * margins[-1] * (1 - tax)
    next_cf = nopat_t * (1 + g) * (1 - g / roic_t)
    tv = next_cf / (wacc - g)
    pvtv = tv / (1 + wacc) ** years
    ev = pv + pvtv
    return dict(rev=rev, fcff=fcff, pv=pv, next_cf=next_cf, tv=tv, pvtv=pvtv, ev=ev,
                tv_share=pvtv / ev, nopat_t=nopat_t)


# ---- 情景假设 ----
# 基准：轮胎模具全球份额约 30%+，2027-2029 随轮胎资本开支与海外产能爬坡保持高个位数到双位数增长，
# 大型零部件（燃机/风电）与硫化机贡献增量；EBIT 利润率由 2026E 的 19.8% 修复至 22.5%（仍低于
# 2023-2025 年的 24.7%-25.7%）；资本开支高峰 2027-2029 后回落；营运资本占增量收入 40%。
BASE = dict(
    growth=[0.10, 0.09, 0.08, 0.07, 0.06, 0.045, 0.045, 0.045, 0.04, 0.04],
    margins=[0.205, 0.215, 0.220, 0.225, 0.225, 0.225],
    tax=0.135, da=0.035,
    capex=[0.075, 0.070, 0.065, 0.055, 0.050, 0.050, 0.048, 0.046, 0.045, 0.045],
    dwc=0.40, wacc=0.085, g=0.025, roic_t=0.20,
)
# 悲观：全球轮胎资本开支下行叠加贸易壁垒，模具增速掉到低个位数；大型零部件价格竞争；
# 人工成本刚性使 EBIT 利润率停留在 18%；折现率 9.5%；永续 1.5%。
BEAR = dict(
    growth=[0.03, 0.02, 0.015, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01],
    margins=[0.17, 0.17, 0.175, 0.18, 0.18, 0.18],
    tax=0.14, da=0.038,
    capex=[0.065, 0.060, 0.058, 0.055, 0.055, 0.052, 0.050, 0.050, 0.048, 0.048],
    dwc=0.45, wacc=0.095, g=0.015, roic_t=0.14,
)
# 乐观：海外模具与燃机零部件订单持续超预期、硫化机放量，2027-2029 收入双位数增长；
# 规模摊薄与自制设备降本使 EBIT 利润率回到 23.5%；营运资本占增量收入降至 35%。
BULL = dict(
    growth=[0.14, 0.13, 0.12, 0.10, 0.09, 0.07, 0.06, 0.05, 0.05, 0.04],
    margins=[0.215, 0.225, 0.230, 0.235, 0.235, 0.235],
    tax=0.13, da=0.034,
    capex=[0.075, 0.070, 0.065, 0.055, 0.048, 0.045, 0.045, 0.043, 0.042, 0.042],
    dwc=0.35, wacc=0.080, g=0.030, roic_t=0.25,
)

NET_CASH = 8.2      # 2026Q3 货币资金 10.54 − 有息负债 2.30
MINORITY = 0.1      # 2026Q3 少数股东权益 0.096
PROB = dict(bear=0.25, base=0.50, bull=0.25)
MC = 542.53         # 2026-12-16 总市值（亿元）

sc = {"bear": run(BASE_REV, **BEAR), "base": run(BASE_REV, **BASE), "bull": run(BASE_REV, **BULL)}
equity = {k: v["ev"] + NET_CASH - MINORITY for k, v in sc.items()}
weighted = sum(PROB[k] * equity[k] for k in equity)
exp_ret = weighted / MC - 1
ceiling = equity["base"] * (1 - 0.25)  # 25% 安全边际门槛

if __name__ == "__main__":
    for k in ("bear", "base", "bull"):
        v = sc[k]
        print(k, "EV %.1f" % v["ev"], "equity %.1f" % equity[k], "TVshare %.2f" % v["tv_share"],
              "ret %.1f%%" % ((equity[k] / MC - 1) * 100),
              "rev27 %.1f rev36 %.1f" % (v["rev"][0], v["rev"][-1]),
              "fcff27 %.1f fcff36 %.1f next %.1f" % (v["fcff"][0], v["fcff"][-1], v["next_cf"]))
    print("weighted %.1f exp ret %.1f%% ceiling %.1f" % (weighted, exp_ret * 100, ceiling))
    # 概率灵敏度 ±10pt
    for dp in (-0.10, 0.10):
        p = dict(PROB); p["bull"] += dp; p["bear"] -= dp
        w = sum(p[k] * equity[k] for k in equity)
        print("prob %+dpt -> %.1f (%.1f%%)" % (dp * 100, w, (w / MC - 1) * 100))
    # 隐含胜率 p*（固定 bear/bull 各 25%，解 E[V]=市值）
    pstar = (MC - PROB["bear"] * equity["bear"] - PROB["bull"] * equity["bull"]) / equity["base"]
    print("implied base prob %.3f" % pstar)
    # WACC 敏感性（基准）
    for wacc in (0.075, 0.080, 0.085, 0.090, 0.095):
        kw = dict(BASE, wacc=wacc)
        r = run(BASE_REV, **kw)
        print("wacc %.3f -> equity %.1f (%.1f%%)" % (wacc, r["ev"] + NET_CASH - MINORITY,
                                                    (r["ev"] + NET_CASH - MINORITY) / MC * 100 - 100))
    # EBIT 利润率 ±1pt（基准）
    for dm in (-0.01, 0.01):
        kw = dict(BASE, margins=[m + dm for m in BASE["margins"]])
        r = run(BASE_REV, **kw)
        print("margin %+dpt -> equity %.1f (%.1f%%)" % (dm * 100, r["ev"] + NET_CASH - MINORITY,
                                                        (r["ev"] + NET_CASH - MINORITY) / MC * 100 - 100))
    # 增速相对低 20%（乘以 0.8）压力测试
    kw = dict(BASE, growth=[g * 0.8 for g in BASE["growth"]])
    r = run(BASE_REV, **kw)
    print("growth x0.8 -> equity %.1f (%.1f%%)" % (r["ev"] + NET_CASH - MINORITY,
                                                   (r["ev"] + NET_CASH - MINORITY) / MC * 100 - 100))
    # 资本开支 +1pt
    kw = dict(BASE, capex=[c + 0.01 for c in BASE["capex"]])
    r = run(BASE_REV, **kw)
    print("capex +1pt -> equity %.1f (%.1f%%)" % (r["ev"] + NET_CASH - MINORITY,
                                                  (r["ev"] + NET_CASH - MINORITY) / MC * 100 - 100))
    # 固定倍数持有期回报（3 年，2027-2029）
    g3 = BASE["growth"][:3]
    rev29 = BASE_REV
    for g in g3:
        rev29 *= 1 + g
    ebit29 = rev29 * BASE["margins"][2]
    np29 = ebit29 * (1 - BASE["tax"])
    np27 = BASE_REV * 1.10 * BASE["margins"][0] * (1 - BASE["tax"])
    np28 = BASE_REV * 1.10 * 1.09 * BASE["margins"][1] * (1 - BASE["tax"])
    divs = 0.33 * (np27 + np28 + np29)
    for pe in (15, 18, 22, 24.5):
        end = np29 * pe
        tot = end + divs
        irr = (tot / MC) ** (1 / 3) - 1
        print("hold3y PE %.1f -> end %.1f divs %.1f total %.1f irr %.1f%%" % (pe, end, divs, tot, irr * 100))

    out = dict(
        base_rev=BASE_REV, net_cash=NET_CASH, minority=MINORITY, probs=PROB,
        scen={k: dict(ev=v["ev"], fcff=v["fcff"], rev=v["rev"], next=v["next_cf"], tv=v["tv"],
                      pvtv=v["pvtv"], pv=v["pv"], tv_share=v["tv_share"]) for k, v in sc.items()},
        equity=equity, weighted=weighted, exp_ret=exp_ret, ceiling=ceiling, implied_base_prob=pstar,
    )
    json.dump(out, open("model_out.json", "w"), indent=1)