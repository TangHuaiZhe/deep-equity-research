# -*- coding: utf-8 -*-
"""剑桥科技（603083.SH）FCFF 三情景估值。基准日 2026-12-26，预测期 FY2027–FY2031。"""
import json
SHARES = 3.86696e8          # 2026-10 配售后总股本 386,696,373 股
MCAP_A = 78.97 * SHARES     # 按 A 股价合计
MCAP_H = 42.67 * SHARES     # 按 H 股价折算（49.92 港元 × 0.856）
REV26 = 68.0e8              # 2026E：前三季 49.21 亿，Q4 按 18.8 亿
NETDEBT = 29.0e8            # 有息负债 15.94 + 可转债 39.6 − 现金 41.7 + 鼎芯首付款 15.2

def build(rev0, g, ebit, capex_r, nwc_r, da_r, tax, wacc, tg, years=5):
    rev = rev0; prev = rev0; flows = []
    for i in range(years):
        rev = rev * (1 + g[i])
        ebit_y = rev * ebit[i]
        nopat = ebit_y * (1 - tax)
        fcff = nopat + rev * da_r[i] - rev * capex_r[i] - (rev - prev) * nwc_r[i]
        flows.append((i + 1, rev, ebit_y, nopat, fcff))
        prev = rev
    tv = flows[-1][4] * (1 + tg) / (wacc - tg)
    pv_flows = sum(f / (1 + wacc) ** (y - 0.5) for y, _, _, _, f in flows)
    pv_tv = tv / (1 + wacc) ** (years - 0.5)
    ev = pv_flows + pv_tv
    eq = ev - NETDEBT
    return {'flows': flows, 'tv': tv, 'pv_tv': pv_tv, 'ev': ev, 'equity': eq,
            'wacc': wacc, 'tg': tg, 'terminal_share': pv_tv / ev, 'pv_flows': pv_flows}

G  = {'bear': [0.15, 0.05, 0.03, 0.02, 0.02], 'base': [0.35, 0.20, 0.12, 0.08, 0.05],
      'bull': [0.55, 0.30, 0.20, 0.12, 0.08]}
EB = {'bear': [0.110, 0.100, 0.100, 0.100, 0.100], 'base': [0.145, 0.145, 0.140, 0.135, 0.130],
      'bull': [0.170, 0.165, 0.160, 0.155, 0.150]}
CP = {'bear': [0.070, 0.068, 0.065, 0.065, 0.065], 'base': [0.065, 0.060, 0.055, 0.050, 0.048],
      'bull': [0.070, 0.065, 0.060, 0.055, 0.050]}
NW = {'bear': [0.40, 0.38, 0.35, 0.35, 0.35], 'base': [0.35, 0.33, 0.30, 0.28, 0.28],
      'bull': [0.30, 0.30, 0.28, 0.28, 0.28]}
DA = {'bear': [0.035] * 5, 'base': [0.035] * 5, 'bull': [0.032] * 5}
W  = {'bear': 0.12, 'base': 0.11, 'bull': 0.10}
TG = {'bear': 0.02, 'base': 0.03, 'bull': 0.03}
res = {k: build(REV26, G[k], EB[k], CP[k], NW[k], DA[k], 0.15, W[k], TG[k]) for k in G}
probs = {'bear': 0.40, 'base': 0.45, 'bull': 0.15}
w = sum(res[k]['equity'] * p for k, p in probs.items())
for k, v in res.items():
    print(k, 'EV %.1f 权益 %.1f亿 终值占比 %.0f%% 2027营收 %.1f亿 EBIT率 %.1f%%' % (
        v['ev'] / 1e8, v['equity'] / 1e8, v['terminal_share'] * 100,
        v['flows'][0][1] / 1e8, v['flows'][0][2] / v['flows'][0][1] * 100))
    print('   FCFF', ['%.2f' % (f[4] / 1e8) for f in v['flows']], '末年营收 %.0f亿 归母约 %.1f亿' % (
        v['flows'][-1][1] / 1e8, v['flows'][-1][2] * 0.85 / 1e8))
print('加权权益 %.1f亿  A股市值 %.1f亿  空间 %+.1f%%  每股 %.2f 元' % (
    w / 1e8, MCAP_A / 1e8, (w / MCAP_A - 1) * 100, w / SHARES))
print('25%% 安全边际上限 %.1f亿（每股 %.2f）  现价/基准 %.2f 倍' % (
    res['base']['equity'] / 1.25 / 1e8, res['base']['equity'] / 1.25 / SHARES, MCAP_A / res['base']['equity']))
print('H 股口径市值 %.1f亿  空间 %+.1f%%' % (MCAP_H / 1e8, (w / MCAP_H - 1) * 100))

def solve_ebit(target, wacc=0.11):
    lo, hi = -0.10, 0.25
    for _ in range(90):
        mid = (lo + hi) / 2
        r = build(REV26, G['base'], [m + mid for m in EB['base']], CP['base'], NW['base'], DA['base'], 0.15, wacc, 0.03)
        if r['equity'] < target: lo = mid
        else: hi = mid
    return (lo + hi) / 2
sh = solve_ebit(MCAP_A)
print('反向DCF：EBIT 率整体 +%.1fpp（2027 %.1f%%，2031 %.1f%%）' % (sh * 100, (EB['base'][0] + sh) * 100, (EB['base'][-1] + sh) * 100))

def solve_g(target, wacc=0.11):
    lo, hi = 0.0, 0.60
    for _ in range(90):
        mid = (lo + hi) / 2
        r = build(REV26, [x + mid for x in G['base']], EB['base'], CP['base'], NW['base'], DA['base'], 0.15, wacc, 0.03)
        if r['equity'] < target: lo = mid
        else: hi = mid
    return (lo + hi) / 2
gs = solve_g(MCAP_A)
print('反向DCF：五年增速整体 +%.1fpp（2027 %.1f%%，2031 %.1f%%）' % (gs * 100, (G['base'][0] + gs) * 100, (G['base'][-1] + gs) * 100))
gs9 = solve_g(MCAP_A, 0.10)
print('反向DCF（WACC 10%%）：增速 +%.1fpp（2027 %.1f%%）' % (gs9 * 100, (G['base'][0] + gs9) * 100))

sens = []
for wacc in [0.10, 0.105, 0.11, 0.115, 0.12]:
    row = [round(build(REV26, G['base'], EB['base'], CP['base'], NW['base'], DA['base'], 0.15, wacc, tg)['equity'] / 1e8, 1)
           for tg in [0.02, 0.025, 0.03, 0.035, 0.04]]
    sens.append({'wacc': wacc, 'values': row})
print('敏感性', sens)
print('区间 %.0f–%.0f亿' % (min(min(s['values']) for s in sens), max(max(s['values']) for s in sens)))

for gs_, ebs_, lab in [(0.8, 0, '增速×0.8'), (1.0, 0.015, 'EBIT−1.5pp'), (0.8, 0.015, '叠加')]:
    r = build(REV26, [x * gs_ for x in G['base']], [x - ebs_ for x in EB['base']], CP['base'], NW['base'], DA['base'], 0.15, 0.11, 0.03)
    print('压力测试 %s：权益 %.1f亿（%.1f%%）' % (lab, r['equity'] / 1e8, (r['equity'] / res['base']['equity'] - 1) * 100))

# 超级乐观：2027-2031 营收 CAGR 45%，2031 EBIT 率 20%，WACC 10%
sup = build(REV26, [0.70, 0.50, 0.40, 0.30, 0.25], [0.19, 0.20, 0.21, 0.21, 0.21], [0.07] * 5, [0.30] * 5, [0.032] * 5, 0.15, 0.10, 0.03)
print('超级乐观（CAGR 42%%，2031 EBIT 21%%）权益 %.1f亿 每股 %.2f' % (sup['equity'] / 1e8, sup['equity'] / SHARES))

def p_star(target, lo_rev, hi_rev, wacc=0.11):
    # 二分求使 p*sup+(1-p)*bear = 市值
    for _ in range(80):
        mid = (lo_rev + hi_rev) / 2
        v = mid * sup['equity'] + (1 - mid) * res['bear']['equity']
        if v < target: lo_rev = mid
        else: hi_rev = mid
    return (lo_rev + hi_rev) / 2
ps = p_star(MCAP_A, 0.0, 1.0)
print('隐含胜率 p*（超级乐观 vs 悲观）= %.1f%%' % (ps * 100))

# owner earnings DCF
def oe_dcf(oe0, g1, n1, g2, n2, tg, r):
    pv = 0; oe = oe0
    for y in range(1, n1 + 1):
        oe *= (1 + g1); pv += oe / (1 + r) ** (y - 0.5)
    for y in range(n1 + 1, n1 + n2 + 1):
        oe *= (1 + g2); pv += oe / (1 + r) ** (y - 0.5)
    return pv + oe * (1 + tg) / (r - tg) / (1 + r) ** (n1 + n2 - 0.5)
# 2026E 归母 10.8 亿 + 折旧摊销 2.4 − 维持性资本开支 4.0 − 维持性营运资本 2.5
OE0 = 6.7e8
oe = oe_dcf(OE0, 0.20, 5, 0.05, 5, 0.03, 0.11) - NETDEBT
oe_lo = oe_dcf(OE0 * 0.8, 0.05, 5, 0.02, 5, 0.02, 0.12) - NETDEBT
oe_hi = oe_dcf(OE0 * 1.2, 0.35, 5, 0.08, 5, 0.03, 0.10) - NETDEBT
print('owner earnings DCF 权益 %.1f亿（每股 %.2f）区间 %.0f–%.0f亿' % (oe / 1e8, oe / SHARES, oe_lo / 1e8, oe_hi / 1e8))

# 倍数不扩张检验：2031 年归母 × 20 倍 + 分红，五年年化
np31 = res['base']['flows'][-1][2] * 0.85
div5 = 0.15 * sum(f[2] * 0.85 for f in res['base']['flows'])
end = np31 * 20 + div5
lo, hi = -0.6, 0.6
for _ in range(120):
    mid = (lo + hi) / 2
    fv = end / (1 + mid) ** 5
    if fv > MCAP_A: lo = mid
    else: hi = mid
print('倍数不扩张（2031 归母 %.1f亿 × 20 倍 + 分红 %.1f亿）持有五年年化 %.1f%%' % (np31 / 1e8, div5 / 1e8, ((lo + hi) / 2) * 100))
json.dump({'res': {k: {kk: vv for kk, vv in v.items() if kk != 'flows'} for k, v in res.items()},
           'flows': {k: v['flows'] for k, v in res.items()}, 'weighted': w, 'probs': probs,
           'mcap_a': MCAP_A, 'mcap_h': MCAP_H, 'shares': SHARES, 'netdebt': NETDEBT,
           'sensitivity': sens, 'super': sup['equity'], 'p_star': ps, 'oe': oe, 'oe_lo': oe_lo, 'oe_hi': oe_hi,
           'rev26': REV26}, open('val.json', 'w'), ensure_ascii=False, indent=1)
