# -*- coding: utf-8 -*-
"""汇总剑桥科技（603083.SH）核心财务与行情到 core.json"""
import json, os, re

B = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(B, 'raw')

def load(name):
    return json.load(open(os.path.join(R, name), encoding='utf-8'))['result']['data']

bal = {r['REPORT_DATE'][:10]: r for r in load('GBALANCE.json')}
inc = {r['REPORT_DATE'][:10]: r for r in load('GINCOME.json')}
cfl = {r['REPORT_DATE'][:10]: r for r in load('GCASHFLOW.json')}
mfd = {r['REPORT_DATE'][:10]: r for r in load('MAINFINADATA.json')}

# 行情
import re as _re
_raw = open(os.path.join(R, 'quote.txt'), 'rb').read()
try:
    _txt = _raw.decode('utf-8')
except UnicodeDecodeError:
    _txt = _raw.decode('gbk', 'ignore')
q = _txt.split('~')
T = next(i for i, t in enumerate(q) if _re.fullmatch(r'\d{14}', t.strip()))
quote = {'name': q[1], 'code': q[2], 'price': float(q[3]), 'as_of': q[T],
         'turnover': float(q[T + 8]), 'pe': float(q[T + 9]), 'mcap_yi': float(q[T + 15]), 'pb': float(q[T + 16]),
         'float_mcap_yi': float(q[T + 14])}

# K 线
k = json.load(open(os.path.join(R, 'kline.json'), encoding='utf-8'))
kdata = k['data']['sh603083']
bars = kdata.get('qfqday') or kdata.get('day')
kline = [{'d': b[0], 'o': float(b[1]), 'c': float(b[2]), 'h': float(b[3]), 'l': float(b[4]), 'v': float(b[5])} for b in bars]
core = {'quote': quote, 'kline': kline, 'kline_meta': {'n': len(kline), 'start': kline[0]['d'], 'end': kline[-1]['d'],
        'max': max(x['c'] for x in kline), 'min': min(x['c'] for x in kline)}}
core['kline_meta']['max_date'] = max(kline, key=lambda x: x['c'])['d']
core['kline_meta']['min_date'] = min(kline, key=lambda x: x['c'])['d']
_last = kline[-250:] if len(kline) >= 250 else kline
quote['high52'] = max(b['h'] for b in _last)
quote['low52'] = min(b['l'] for b in _last)
core['quote'] = quote
core['year_end_close'] = {}
for x in kline:
    if x['d'][5:7] == '12' and x['d'][8:10] == '31':
        core['year_end_close'][x['d'][:4]] = x['c']

YEARS = ['2021-12-31', '2022-12-31', '2023-12-31', '2024-12-31', '2025-12-31']
Q3 = '2026-09-30'

def g(src, k, key, div=1e8):
    v = src.get(key)
    return None if v is None else round(v / div, 4)

fin = {}
for y in YEARS + [Q3]:
    b, i, c, m = bal.get(y, {}), inc.get(y, {}), cfl.get(y, {}), mfd.get(y, {})
    fin[y] = {
        'revenue': g(i, y, 'TOTAL_OPERATE_INCOME'), 'operate_cost': g(i, y, 'OPERATE_COST'),
        'gross_profit': round((i.get('TOTAL_OPERATE_INCOME', 0) - i.get('OPERATE_COST', 0)) / 1e8, 4),
        'operate_profit': g(i, y, 'OPERATE_PROFIT'), 'total_profit': g(i, y, 'TOTAL_PROFIT'),
        'income_tax': g(i, y, 'INCOME_TAX'), 'net_profit': g(i, y, 'NETPROFIT'),
        'np_parent': g(i, y, 'PARENT_NETPROFIT'), 'np_deduct': g(i, y, 'DEDUCT_PARENT_NETPROFIT'),
        'minority_interest': g(i, y, 'MINORITY_INTEREST'),
        'sell_exp': g(i, y, 'SALE_EXPENSE'), 'admin_exp': g(i, y, 'MANAGE_EXPENSE'),
        'rd_exp': g(i, y, 'RESEARCH_EXPENSE'), 'fin_exp': g(i, y, 'FINANCE_EXPENSE'),
        'int_exp': g(i, y, 'FE_INTEREST_EXPENSE'), 'int_inc': g(i, y, 'FE_INTEREST_INCOME'),
        'other_income': g(i, y, 'OTHER_INCOME'), 'invest_income': g(i, y, 'INVEST_INCOME'),
        'fairvalue': g(i, y, 'FAIRVALUE_CHANGE_INCOME'),
        'credit_impair': g(i, y, 'CREDIT_IMPAIRMENT_INCOME'), 'asset_impair': g(i, y, 'ASSET_IMPAIRMENT_INCOME'),
        'nonbus_income': g(i, y, 'NONBUSINESS_INCOME'), 'nonbus_exp': g(i, y, 'NONBUSINESS_EXPENSE'),
        'eps': i.get('BASIC_EPS'),
        'cash': g(b, y, 'MONETARYFUNDS'), 'tfa': round(((b.get('TRADE_FINASSET') or 0) + (b.get('TRADE_FINASSET_NOTFVTPL') or 0)) / 1e8, 4),
        'ar': g(b, y, 'ACCOUNTS_RECE'), 'note_rece': g(b, y, 'NOTE_RECE'), 'fin_rece': g(b, y, 'FINANCE_RECE'),
        'other_rece': g(b, y, 'TOTAL_OTHER_RECE'), 'prepay': g(b, y, 'PREPAYMENT'),
        'inventory': g(b, y, 'INVENTORY'), 'contract_liab': g(b, y, 'CONTRACT_LIAB'),
        'ap': g(b, y, 'ACCOUNTS_PAYABLE'), 'note_pay': g(b, y, 'NOTE_PAYABLE'),
        'short_loan': g(b, y, 'SHORT_LOAN'), 'noncur_1y': g(b, y, 'NONCURRENT_LIAB_1YEAR'),
        'long_loan': g(b, y, 'LONG_LOAN'), 'bond_payable': g(b, y, 'BOND_PAYABLE'),
        'lease_liab': g(b, y, 'LEASE_LIAB'),
        'fixed_asset': g(b, y, 'FIXED_ASSET'), 'cip': g(b, y, 'CIP'),
        'intangible': g(b, y, 'INTANGIBLE_ASSET'), 'goodwill': g(b, y, 'GOODWILL'),
        'total_assets': g(b, y, 'TOTAL_ASSETS'), 'total_liab': g(b, y, 'TOTAL_LIABILITIES'),
        'equity_parent': g(b, y, 'TOTAL_PARENT_EQUITY'), 'equity_minority': g(b, y, 'MINORITY_EQUITY'),
        'equity_total': g(b, y, 'TOTAL_EQUITY'),
        'cfo': g(c, y, 'NETCASH_OPERATE'), 'cfi': g(c, y, 'NETCASH_INVEST'), 'cff': g(c, y, 'NETCASH_FINANCE'),
        'capex': g(c, y, 'CONSTRUCT_LONG_ASSET'), 'sales_cash': g(c, y, 'SALES_SERVICES'),
        'depr': g(c, y, 'FA_IR_DEPR'), 'amort_intang': g(c, y, 'IA_AMORTIZE'),
        'gm': (m.get('XSMLL') or 0) / 100 if m.get('XSMLL') is not None else None,
        'nm': (m.get('XSJLL') or 0) / 100 if m.get('XSJLL') is not None else None,
        'roe': (m.get('ROEJQ') or 0) / 100 if m.get('ROEJQ') is not None else None,
        'debt_ratio': (m.get('ZCFZL') or 0) / 100 if m.get('ZCFZL') is not None else None,
        'rev_yoy': (m.get('TOTALOPERATEREVETZ') or 0) / 100 if m.get('TOTALOPERATEREVETZ') is not None else None,
        'np_yoy': (m.get('PARENTNETPROFITTZ') or 0) / 100 if m.get('PARENTNETPROFITTZ') is not None else None,
        'deduct_yoy': (m.get('KCFJCXSYJLRTZ') or 0) / 100 if m.get('KCFJCXSYJLRTZ') is not None else None,
        'eps_mfd': m.get('EPSJB'), 'bps': m.get('BPS'),
    }

def interest_debt(y):
    f = fin[y]
    return round(sum((f[x] or 0) for x in ['short_loan', 'noncur_1y', 'long_loan', 'bond_payable', 'lease_liab']), 4)

for y in fin:
    f = fin[y]
    f['ibd'] = interest_debt(y)
    f['net_cash'] = round(((f['cash'] or 0) + (f['tfa'] or 0)) - f['ibd'], 4)
    f['ic'] = round(((f['equity_total'] or 0) + f['ibd'] - ((f['cash'] or 0) + (f['tfa'] or 0))), 4)
    f['ebit'] = round(((f['total_profit'] or 0) + (f['int_exp'] or 0)), 4)
    f['tax_rate'] = round((f['income_tax'] or 0) / f['total_profit'], 4) if f['total_profit'] else None
    f['nopat'] = round(f['ebit'] * (1 - (f['tax_rate'] or 0.15)), 4)

for i, y in enumerate(YEARS):
    if i == 0:
        fin[y]['roic'] = None
        continue
    prev, cur = fin[YEARS[i - 1]], fin[y]
    avg_ic = (prev['ic'] + cur['ic']) / 2
    fin[y]['roic'] = round(cur['nopat'] / avg_ic, 4) if avg_ic else None

# 增量 ROIC（2025 vs 2021）
p, c = fin[YEARS[0]], fin[YEARS[-1]]
core['incr_roic'] = round((c['nopat'] - p['nopat']) / (c['ic'] - p['ic']), 4) if c['ic'] != p['ic'] else None

core['fin'] = fin
core['years'] = YEARS
core['q3'] = Q3

# 主营构成
mo = load('mainop.json')
rows = []
for r in mo:
    if r.get('REPORT_DATE', '')[:4] in ('2025', '2026') and r.get('MAINOP_TYPE') == '2':
        rows.append(r)
core['mainop_raw'] = len(mo)

# 预告/预测
_rs=json.load(open(os.path.join(R, 'respr.json'), encoding='utf-8')).get('result') or {}
core['forecast'] = (_rs.get('data') or [None])[0]

json.dump(core, open(os.path.join(B, 'core.json'), 'w'), ensure_ascii=False, indent=1)
print('quote', quote)
print('kline', core['kline_meta'])
print('year_end', core['year_end_close'])
for y in YEARS + [Q3]:
    f = fin[y]
    print(y, 'rev %.2f np %.2f ded %.2f GM %.3f NM %.3f ROE %.3f 负债 %.3f CFO %.2f CFI %.2f CFF %.2f capex %.2f IC %.2f NOPAT %.2f ROIC %s' % (
        f['revenue'], f['np_parent'], f['np_deduct'], f['gm'], f['nm'], f['roe'], f['debt_ratio'], f['cfo'], f['cfi'], f['cff'], f['capex'], f['ic'], f['nopat'], f.get('roic')))
print('incr_roic', core['incr_roic'])
