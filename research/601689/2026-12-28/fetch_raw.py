# -*- coding: utf-8 -*-
"""抓取拓普集团（601689.SH / 02512.HK）研究原始数据。"""
import json, os, urllib.parse, urllib.request, gzip

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, 'raw')
os.makedirs(RAW, exist_ok=True)
UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36'}


def get(url, headers=None, enc='utf-8'):
    h = dict(UA)
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=45) as r:
        data = r.read()
        if r.headers.get('Content-Encoding') == 'gzip':
            data = gzip.decompress(data)
    return data.decode(enc, 'ignore')


def save(name, text):
    with open(os.path.join(RAW, name), 'w', encoding='utf-8') as f:
        f.write(text)
    return len(text)


EM = 'https://datacenter.eastmoney.com/securities/api/data/v1/get'


def em(name, report, filt, sort='REPORT_DATE', order='-1', size=100, extra=None):
    q = {'reportName': report, 'columns': 'ALL', 'filter': filt, 'pageNumber': '1',
         'pageSize': str(size), 'sortColumns': sort, 'sortTypes': order,
         'source': 'HSF10', 'client': 'PC'}
    if extra:
        q.update(extra)
    url = EM + '?' + urllib.parse.urlencode(q)
    try:
        txt = get(url, {'Referer': 'https://emweb.securities.eastmoney.com/'})
        save(name + '.json', txt)
        d = json.loads(txt)
        n = len((d.get('result') or {}).get('data') or [])
        print(name, d.get('code'), d.get('message'), 'rows', n)
        return txt
    except Exception as e:
        print(name, 'FAIL', repr(e))
        return ''


SEC = '(SECUCODE="601689.SH")'
for short, rep in [
    ('income', 'RPT_F10_FINANCE_GINCOME'),
    ('balance', 'RPT_F10_FINANCE_GBALANCE'),
    ('cashflow', 'RPT_F10_FINANCE_GCASHFLOW'),
    ('mainfindata', 'RPT_F10_FINANCE_MAINFINADATA'),
]:
    em(short, rep, SEC, size=80)

em('mainop', 'RPT_F10_FN_MAINOP', SEC, size=200)
em('respr', 'RPT_WEB_RESPREDICT', SEC, size=50)
em('exec_hold', 'RPT_EXECUTIVE_HOLD_DETAILS', '(SECURITY_CODE="601689")', sort='CHANGE_DATE', size=200)
em('shareholder_increase', 'RPT_SHARE_HOLDER_INCREASE', '(SECURITY_CODE="601689")', sort='NOTICE_DATE', size=200)
em('holders', 'RPT_F10_EH_HOLDERS', '(SECURITY_CODE="601689")', sort='END_DATE', size=100)
em('controller', 'RPT_F10_EH_ACTUAL_CONTROLLER', SEC, size=20)
em('equity_structure', 'RPT_F10_EH_EQUITY', SEC, size=20)
em('dividend', 'RPT_SHAREBONUS_DET', '(SECURITY_CODE="601689")', sort='REPORT_DATE', size=80)
em('pledge', 'RPT_CUSTOM_STOCK_PLEDGE_STATISTIC', '(SECURITY_CODE="601689")', sort='END_DATE', size=20)

for code, mkt in [('002050', 'SZ'), ('000887', 'SZ'), ('603179', 'SH'), ('603730', 'SH')]:
    em('peer_%s' % code, 'RPT_F10_FINANCE_MAINFINADATA', '(SECUCODE="%s.%s")' % (code, mkt), size=30)
    em('peer_%s_mainop' % code, 'RPT_F10_FN_MAINOP', '(SECUCODE="%s.%s")' % (code, mkt), size=100)

# Tencent quotes, A/H
for q in ['sh601689', 'hk02512']:
    try:
        txt = get('https://qt.gtimg.cn/q=' + q, enc='gbk')
        save('quote_%s.txt' % q, txt)
        print('quote', q, len(txt), txt[:180].replace('\n', ' '))
    except Exception as e:
        print('quote fail', q, repr(e))

# Announcements via Eastmoney, 5 pages
anns = []
for p in range(1, 6):
    url = ('https://np-anotice-stock.eastmoney.com/api/security/ann?sr=-1&page_size=100&page_index=%d'
           '&ann_type=A&client_source=web&stock_list=601689' % p)
    try:
        t = get(url)
        d = json.loads(t)
        lst = (d.get('data') or {}).get('list') or []
        anns += lst
        if len(lst) < 100:
            break
    except Exception as e:
        print('ann page fail', p, repr(e))
        break
save('announcements.json', json.dumps(anns, ensure_ascii=False))
print('announcements', len(anns))
for a in anns[:25]:
    print((a.get('notice_date') or '')[:10], a.get('art_code'), (a.get('title') or '')[:80])
