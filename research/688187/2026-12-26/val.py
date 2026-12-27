# -*- coding: utf-8 -*-
"""时代电气（688187.SH）FCFF 三情景估值。基准日 2026-12-26。单位：亿元。"""
import json

SHARES = 13.3070          # 总股本（亿股）：A 8.689 + H 4.618，已扣回购待注销
A_SHARES, H_SHARES = 8.689, 4.618
PRICE_A = 51.21           # 2026-12-25 收盘，A 股
PRICE_H = 31.60           # 2026-12-25 收盘，H 股（港元）
HKD = 0.8520              # 2026-12-25 港元兑人民币
MCAP_A = PRICE_A * SHARES
MCAP_H = PRICE_H * HKD * SHARES
MCAP_QUOTE = A_SHARES * PRICE_A + H_SHARES * PRICE_H * HKD
CASH, TFA = 31.3265, 1.0051
IBD = 1.2543 + 9.0549 + 0.3178
NETCASH = CASH + TFA - IBD
MINORITY = 35.0891
REV26, EBIT26 = 317.0, 0.164
TAX = 0.15

SCEN = {
    'bear': dict(g=[.02] * 5, ebit=[.150, .145, .142, .140, .140],
                 capex=[.070, .067, .064, .062, .060],
                 da=[.052, .054, .056, .057, .058], nwc=[.18] * 5, wacc=.100, tg=.020, p=.30),
    'base': dict(g=[.065, .06, .055, .05, .05], ebit=[.163, .164, .165, .165, .165],
                 capex=[.078, .072, .068, .064, .060],
                 da=[.052, .054, .056, .057, .058], nwc=[.15] * 5, wacc=.090, tg=.025, p=.50),
    'bull': dict(g=[.12, .11, .10, .08, .07], ebit=[.172, .178, .182, .185, .185],
                 capex=[.075, .068, .060, .055, .052],
                 da=[.052, .054, .056, .057, .058], nwc=[.13] * 5, wacc=.080, tg=.025, p=.20),
}


def build(p, rev0=REV26):
    rev, prev, flows = rev0, rev0, []
    for i in range(5):
        rev *= 1 + p['g'][i]
        ebit = rev * p['ebit'][i]
        nopat = ebit * (1 - TAX)
        da = rev * p['da'][i]
        capex = rev * p['capex'][i]
        dnwc = (rev - prev) * p['nwc'][i]
        fcff = nopat + da - capex - dnwc
        flows.append(dict(y=2027 + i, rev=rev, ebit=ebit, nopat=nopat, da=da,
                          capex=capex, dnwc=dnwc, fcff=fcff))
        prev = rev
    tv = flows[-1]['fcff'] * (1 + p['tg']) / (p['wacc'] - p['tg'])
    pv = sum(f['fcff'] / (1 + p['wacc']) ** (i + .5) for i, f in enumerate(flows))
    pv_tv = tv / (1 + p['wacc']) ** 4.5
    ev = pv + pv_tv
    eq = ev + NETCASH - MINORITY
    return dict(params=p, flows=flows, tv=tv, pv_flows=pv, pv_tv=pv_tv, ev=ev,
                equity=eq, per_share=eq / SHARES, terminal_share=pv_tv / ev)


out = dict(quote=dict(price_a=PRICE_A, price_h=PRICE_H, hkd=HKD, shares=SHARES,
                      mcap_a=round(MCAP_A, 2), mcap_h=round(MCAP_H, 2),
                      mcap_quote=round(MCAP_QUOTE, 2), net_cash=round(NETCASH, 4),
                      minority=MINORITY, rev26=REV26, ebit26=EBIT26), res={}, probs={})
for k in ('bear', 'base', 'bull'):
    r = build(SCEN[k])
    out['res'][k] = r
    out['probs'][k] = SCEN[k]['p']
    print(k, 'EV %.0f 权益 %.0f 每股 %.2f TV %.0f%%' % (r['ev'], r['equity'], r['per_share'], r['terminal_share'] * 100))
    print('  ', ['%.1f' % f['fcff'] for f in r['flows']])

we = sum(out['res'][k]['equity'] * out['probs'][k] for k in out['res'])
out['weighted'] = dict(equity=we, per_share=we / SHARES, ceiling=out['res']['base']['equity'] * 0.75,
                       vs_a=we / MCAP_A - 1, vs_h=we / MCAP_H - 1, vs_quote=we / MCAP_QUOTE - 1)
print('加权 %.0f 每股 %.2f vsA %+.1f%% vsH %+.1f%%' % (we, we / SHARES, (we / MCAP_A - 1) * 100, (we / MCAP_H - 1) * 100))

sens = {}
for wc in [.080, .085, .090, .095, .100]:
    sens[str(wc)] = {}
    for tg in [.020, .025, .030]:
        p = dict(SCEN['base'])
        p['wacc'], p['tg'] = wc, tg
        sens[str(wc)][str(tg)] = round(build(p)['equity'], 1)
out['sensitivity'] = sens

stress = {}
for d in [0, .01, .02, .03]:
    p = dict(SCEN['base'])
    p['ebit'] = [x - d for x in p['ebit']]
    stress['-%dpp' % round(d * 100)] = round(build(p)['equity'], 1)
out['stress'] = stress


def implied(target):
    lo, hi = .05, .40
    for _ in range(80):
        mid = (lo + hi) / 2
        p = dict(SCEN['base'])
        p['ebit'] = [mid] * 5
        if build(p)['equity'] < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


out['reverse'] = dict(need_a=round(implied(MCAP_A), 4), need_h=round(implied(MCAP_H), 4),
                      need_quote=round(implied(MCAP_QUOTE), 4))
json.dump(out, open('val.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('reverse', out['reverse'])
print('stress', stress)
print('sens', sens)
