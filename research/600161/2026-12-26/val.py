# -*- coding: utf-8 -*-
"""天坛生物（600161.SH）FCFF 三情景估值。基准日 2026-12-26，预测期 FY2027–FY2031。"""
import json, os
B = os.path.dirname(os.path.abspath(__file__))
SHARES = 1.9774e9
MCAP = 217.51e8
NETCASH = 18.22e8      # 2026Q3 货币资金 19.01 − 有息负债 0.79
REV26 = 52.0e8         # 2026E：前三季 38.52 亿，Q4 按 13.5 亿估（2025Q4 为 17.03 亿）
MI = 0.272             # 少数股东损益占比（2024 26.7%／2025 26.8%／2026Q1-3 27.9%）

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
    eq_total = ev + NETCASH
    return {'flows': flows, 'tv': tv, 'pv_tv': pv_tv, 'ev': ev, 'equity_total': eq_total,
            'minority': -eq_total * MI, 'equity': eq_total * (1 - MI),
            'wacc': wacc, 'tg': tg, 'terminal_share': pv_tv / ev, 'pv_flows': pv_flows}

G = {'bear': [0.00, 0.01, 0.01, 0.01, 0.01], 'base': [0.05, 0.06, 0.06, 0.05, 0.04],
     'bull': [0.09, 0.10, 0.09, 0.08, 0.07]}
EB = {'bear': [0.170, 0.165, 0.165, 0.165, 0.165], 'base': [0.195, 0.200, 0.205, 0.210, 0.210],
      'bull': [0.210, 0.225, 0.240, 0.250, 0.250]}
CP = {'bear': [0.080, 0.078, 0.076, 0.075, 0.075], 'base': [0.095, 0.090, 0.080, 0.075, 0.070],
      'bull': [0.095, 0.090, 0.085, 0.080, 0.075]}
NW = {'bear': [0.30, 0.30, 0.30, 0.30, 0.30], 'base': [0.28, 0.28, 0.28, 0.25, 0.25],
      'bull': [0.25, 0.25, 0.25, 0.25, 0.25]}
DA = {'bear': [0.072, 0.075, 0.075, 0.075, 0.075], 'base': [0.070, 0.072, 0.072, 0.072, 0.072],
      'bull': [0.068, 0.070, 0.070, 0.070, 0.070]}
W = {'bear': 0.105, 'base': 0.095, 'bull': 0.090}
TG = {'bear': 0.02, 'base': 0.03, 'bull': 0.03}
res = {k: build(REV26, G[k], EB[k], CP[k], NW[k], DA[k], 0.20, W[k], TG[k]) for k in G}
probs = {'bear': 0.35, 'base': 0.45, 'bull': 0.20}
w = sum(res[k]['equity'] * p for k, p in probs.items())
for k, v in res.items():
    print(k, 'EV %.1f 总权益 %.1f 归母 %.1f亿 终值占比 %.0f%% 首年营收 %.1f亿 EBIT率 %.1f%%' % (
        v['ev'] / 1e8, v['equity_total'] / 1e8, v['equity'] / 1e8, v['terminal_share'] * 100,
        v['flows'][0][1] / 1e8, v['flows'][0][2] / v['flows'][0][1] * 100))
    print('    FCFF', ['%.2f' % (f[4] / 1e8) for f in v['flows']], '末年归母 %.2f亿' % (v['flows'][-1][2] * 0.8 * (1 - MI) / 1e8))
print('加权归母权益 %.1f亿  当前 %.1f亿  空间 %+.1f%%  每股 %.2f 元' % (w / 1e8, MCAP / 1e8, (w / MCAP - 1) * 100, w / SHARES))
print('25%% 安全边际上限 %.1f亿 对应每股 %.2f 元' % (res['base']['equity'] / 1.25 / 1e8, res['base']['equity'] / 1.25 / SHARES))
print('现价/基准 %.2f 倍  现价/加权 %.2f 倍' % (MCAP / res['base']['equity'], MCAP / w))

def solve_ebit_shift(target, wacc=0.095):
    lo, hi = -0.05, 0.25
    for _ in range(80):
        mid = (lo + hi) / 2
        r = build(REV26, G['base'], [m + mid for m in EB['base']], CP['base'], NW['base'], DA['base'], 0.20, wacc, 0.03)
        if r['equity'] < target: lo = mid
        else: hi = mid
    return (lo + hi) / 2
shift = solve_ebit_shift(MCAP)
print('反向 DCF：需 EBIT 率整体 +%.1fpp（2027 年 %.1f%%，2031 年 %.1f%%）' % (shift * 100, (EB['base'][0] + shift) * 100, (EB['base'][-1] + shift) * 100))

def solve_g(target, wacc=0.095):
    lo, hi = 0.0, 0.45
    for _ in range(90):
        mid = (lo + hi) / 2
        r = build(REV26, [x + mid for x in G['base']], EB['base'], CP['base'], NW['base'], DA['base'], 0.20, wacc, 0.03)
        if r['equity'] < target: lo = mid
        else: hi = mid
    return (lo + hi) / 2
gs = solve_g(MCAP)
print('反向 DCF：需五年营收增速整体 +%.1fpp（2027 年 %.1f%%，2031 年 %.1f%%）' % (gs * 100, (G['base'][0] + gs) * 100, (G['base'][-1] + gs) * 100))
gs9 = solve_g(MCAP, 0.090)
print('反向 DCF（WACC 9%%）：需五年增速整体 +%.1fpp（2027 年 %.1f%%）' % (gs9 * 100, (G['base'][0] + gs9) * 100))

sens = []
for wacc in [0.085, 0.090, 0.095, 0.100, 0.105]:
    row = []
    for tg in [0.02, 0.025, 0.03, 0.035, 0.04]:
        r = build(REV26, G['base'], EB['base'], CP['base'], NW['base'], DA['base'], 0.20, wacc, tg)
        row.append(round(r['equity'] / 1e8, 1))
    sens.append({'wacc': wacc, 'values': row})
print('敏感性', sens)
print('区间 %.0f–%.0f亿' % (min(min(s['values']) for s in sens), max(max(s['values']) for s in sens)))

# 压力测试：增速×0.8、EBIT 率各年 −1.5pp、两者叠加
def stress(gs_, ebs_, label):
    g2 = [x * gs_ for x in G['base']]
    e2 = [x - ebs_ for x in EB['base']]
    r = build(REV26, g2, e2, CP['base'], NW['base'], DA['base'], 0.20, 0.095, 0.03)
    print('%s 归母权益 %.1f亿（%.1f%%）' % (label, r['equity'] / 1e8, (r['equity'] / res['base']['equity'] - 1) * 100))
    return r['equity'] / 1e8
s1 = stress(0.8, 0, '增速×0.8：')
s2 = stress(1.0, 0.015, 'EBIT 率 −1.5pp：')
s3 = stress(0.8, 0.015, '两者叠加：')

def oe_dcf(oe0, g1, n1, g2, n2, tg, r):
    pv = 0; oe = oe0
    for y in range(1, n1 + 1):
        oe *= (1 + g1); pv += oe / (1 + r) ** (y - 0.5)
    for y in range(n1 + 1, n1 + n2 + 1):
        oe *= (1 + g2); pv += oe / (1 + r) ** (y - 0.5)
    tv = oe * (1 + tg) / (r - tg)
    return pv + tv / (1 + r) ** (n1 + n2 - 0.5)
# owner earnings：2026E 归母 5.75 亿＋折旧摊销 5.00 − 维持性资本开支 3.80 − 维持性营运资本 0.65
OE0 = 6.30e8
oe_eq = oe_dcf(OE0, 0.05, 5, 0.03, 5, 0.03, 0.095)
oe_lo = oe_dcf(OE0 * 0.85, 0.00, 5, 0.02, 5, 0.02, 0.105)
oe_hi = oe_dcf(OE0 * 1.12, 0.09, 5, 0.04, 5, 0.03, 0.090)
print('owner earnings DCF 归母权益 %.1f亿（每股 %.2f）区间 %.0f–%.0f亿' % (oe_eq / 1e8, oe_eq / SHARES, oe_lo / 1e8, oe_hi / 1e8))

# 倍数不扩张检验：2031 年归母 × 15 倍 PE ＋ 五年累计分红
np31 = res['base']['flows'][-1][2] * 0.8 * (1 - MI)
div5 = 0.36 * sum(f[2] * 0.8 * (1 - MI) for f in res['base']['flows'])
end = np31 * 15
r = 0.08
lo, hi = -0.30, 0.30
for _ in range(100):
    mid = (lo + hi) / 2
    pv = end / (1 + mid) ** 5 + sum(div5 / 5 / (1 + mid) ** y for y in range(1, 6))
    if pv > MCAP: lo = mid
    else: hi = mid
print('倍数不扩张：2031 归母 %.2f亿×15 倍＝%.0f亿，五年分红合计 %.1f亿，持有五年年化 %.1f%%' % (
    np31 / 1e8, end / 1e8, div5 / 1e8, (lo + hi) / 2 * 100))

json.dump({'scenarios': res, 'weights': probs, 'weighted': w, 'mcap': MCAP, 'net_cash': NETCASH,
           'rev2026e': REV26, 'minority_share': MI, 'reverse_shift': shift, 'reverse_g': gs,
           'reverse_g_wacc9': gs9, 'sens': sens, 'watch_mcap': res['base']['equity'] / 1.25,
           'stress': {'g08': s1, 'ebit15': s2, 'both': s3},
           'owner_earnings': {'base': oe_eq, 'low': oe_lo, 'high': oe_hi, 'oe0': OE0}},
          open(os.path.join(B, 'val_raw.json'), 'w'), ensure_ascii=False, indent=1)

YI = 1e8
def scen_block(r, prob):
    return dict(probability=prob, discount_rate=r['wacc'], wacc=r['wacc'], g=r['tg'],
                cash_flows=[{'years': y, 'amount': round(f, 2)} for y, _, _, _, f in r['flows']],
                terminal={'type': 'perpetuity', 'growth_rate': r['tg'], 'next_cash_flow': round(r['flows'][-1][4] * (1 + r['tg']), 2)},
                equity_adjustments=[
                    {'name': '加：净现金（货币资金 − 有息负债）',
                     'basis': '2026 年三季报：货币资金 19.01 亿元 − 有息负债 0.79 亿元＝18.22 亿元；其中 17.13 亿元存放于国药集团财务有限公司',
                     'amount': round(NETCASH, 2), 'kind': 'non_operating'},
                    {'name': '减：少数股东权益价值',
                     'basis': '少数股东损益占净利润 26.7%（2024）／26.8%（2025）／27.9%（2026Q1-3），取 27.2% 乘全体股东权益',
                     'amount': round(r['minority'], 2), 'kind': 'other_claim'}],
                equity_value=round(r['equity'], 2), equity_total=round(r['equity_total'], 2), ev=round(r['ev'], 2),
                pv_fcff=round(r['pv_flows'], 2), tv_pv=round(r['pv_tv'], 2), tv_share=round(r['terminal_share'], 4))

valuation = dict(ticker='600161.SH', exchange='SSE', security_class='A 股普通股', as_of_date='2026-12-26', method='fcff',
                 currency='CNY', unit='CNY', benchmark_scenario='base', required_discount=0.25,
                 margin_basis='2026 年毛利率从 54.7% 降至 35.3%，三分之一来自增值税政策永久性变化、其余来自产品降价，正常化利润的误差区间比稳定消费类公司更宽；'
                              '同时公司在建工程 22.9 亿元尚未转固、三家单厂 1,200 吨基地投产节奏决定折旧与产能利用率，估值对长期利润率与折现率高度敏感',
                 market_cap=round(MCAP, 2), net_cash=round(NETCASH, 2), tax_rate=0.20, nwc_pct=0.28, base_revenue_2026e=round(REV26, 2),
                 minority_share=MI,
                 scenarios={k: scen_block(res[k], probs[k]) for k in res},
                 weighted_value=round(w, 2), upside=round(w / MCAP - 1, 4),
                 max_observe_cap=round(res['base']['equity'] / 1.25, 2),
                 sensitivity=[{'wacc': s['wacc'], 'values': [round(v * YI, 2) for v in s['values']]} for s in sens])

price_assessment = dict(
    verdict='unattractive',
    reason=('当前总市值 217.51 亿元，是基准情景归母权益价值 %.0f 亿元的 %.2f 倍、概率加权 %.0f 亿元的 %.2f 倍，'
            '比 25%% 安全边际对应的 %.0f 亿元上限高 %.0f%%。滚动归母 7.00 亿元对应 31.1 倍市盈率、1.83 倍市净率，'
            '而 2026 年前三季归母同比下降 47.7%%、毛利率降至 35.3%%。反向 DCF 要求 EBIT 率整体再高 %.1f 个百分点（2031 年约 %.0f%%），'
            '或五年营收增速整体再高 %.1f 个百分点，才能撑住现价；概率加权结果仍低于现价 %.0f%%。'
            '采浆牌照与 2,801 吨浆源是真实壁垒，但增值税一般计税与集采降价把 2024 年的高毛利永久削掉一层，现价按利润率完全修复定价。')
              % (res['base']['equity'] / 1e8, MCAP / res['base']['equity'], w / 1e8, MCAP / w,
                 res['base']['equity'] / 1.25 / 1e8, (MCAP / (res['base']['equity'] / 1.25) - 1) * 100,
                 shift * 100, (EB['base'][-1] + shift) * 100, gs * 100, (1 - w / MCAP) * 100),
    reasons=[])
out = dict(valuation)
out['price_assessment'] = price_assessment
json.dump(out, open(os.path.join(B, 'val.json'), 'w'), ensure_ascii=False, indent=1)
print('val.json 写出：加权 %.1f 亿、upside %.1f%%、观察上限 %.1f 亿' % (w / 1e8, (w / MCAP - 1) * 100, res['base']['equity'] / 1.25 / 1e8))
