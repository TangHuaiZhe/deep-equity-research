# -*- coding: utf-8 -*-
"""抓取剑桥科技（603083.SH）原始数据。"""
import json, os, urllib.parse, urllib.request, gzip, io

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, 'raw')
os.makedirs(RAW, exist_ok=True)
UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36'}


def get(url, headers=None, enc='utf-8'):
    h = dict(UA)
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=40) as r:
        data = r.read()
        if r.headers.get('Content-Encoding') == 'gzip':
            data = gzip.decompress(data)
    return data.decode(enc, 'ignore')


def save(name, text):
    with open(os.path.join(RAW, name), 'w', encoding='utf-8') as f:
        f.write(text)
    return len(text)


EM = 'https://datacenter.eastmoney.com/securities/api/data/v1/get'
COMMON = dict(source='HSF10', client='PC')


def em(name, report, filt, sort='REPORT_DATE', order='-1', size=60, extra=None):
    q = {'reportName': report, 'columns': 'ALL', 'filter': filt, 'pageNumber': '1',
         'pageSize': str(size), 'sortColumns': sort, 'sortTypes': order,
         'source': 'HSF10', 'client': 'PC'}
    if extra:
        q.update(extra)
    url = EM + '?' + urllib.parse.urlencode(q)
    txt = get(url, {'Referer': 'https://emweb.securities.eastmoney.com/'})
    save(name + '.json', txt)
    d = json.loads(txt)
    n = len((d.get('result') or {}).get('data') or [])
    print(name, d.get('code'), d.get('message'), 'rows', n)
    return txt


SEC = '(SECUCODE="603083.SH")'
for rep in ['RPT_F10_FINANCE_GINCOME', 'RPT_F10_FINANCE_GBALANCE', 'RPT_F10_FINANCE_GCASHFLOW',
            'RPT_F10_FINANCE_MAINFINADATA']:
    em(rep.replace('RPT_F10_FINANCE_', '') + '.json', rep, SEC)

# 主营构成
em('mainop.json', 'RPT_F10_FN_MAINOP', SEC, size=100)
# 机构预测
em('respr.json', 'RPT_WEB_RESPREDICT', SEC, size=30)
# 高管持股与股东
em('exec_hold.json', 'RPT_EXECUTIVE_HOLD_DETAILS', '(SECURITY_CODE="603083")', sort='CHANGE_DATE', size=60)
em('holders.json', 'RPT_F10_EH_HOLDERS', '(SECURITY_CODE="603083")', sort='END_DATE', size=40)
em('div.json', 'RPT_SHAREBONUS_DET', '(SECURITY_CODE="603083")', sort='REPORT_DATE', size=40)
# 同业主要指标
for code, mkt in [('300308', 'SZ'), ('300502', 'SZ'), ('300394', 'SZ'), ('002281', 'SZ'), ('000988', 'SZ')]:
    em('peer_%s.json' % code, 'RPT_F10_FINANCE_MAINFINADATA', '(SECUCODE="%s.%s")' % (code, mkt), size=20)

# 行情与 K 线
try:
    q = get('https://qt.gtimg.cn/q=sh603083', enc='gbk')
    save('quote.txt', q)
    print('quote ok', len(q))
except Exception as e:
    print('quote fail', e)

try:
    url = ('https://proxy.finance.qq.com/ifzqgtimg/appstock/app/newfqkline/get?param=sh603083,day,,,640,qfq')
    t = get(url, {'Referer': 'https://gu.qq.com/sh603083/gp'})
    save('kline.json', t)
    print('kline qfq', len(t))
except Exception as e:
    print('kline qfq fail', e)

try:
    url = 'https://web.ifzq.gtimg.cn/appstock/app/kline/kline?param=sh603083,day,,,640'
    t = get(url, {'Referer': 'https://gu.qq.com/sh603083/gp'})
    save('kline_raw.json', t)
    print('kline raw', len(t))
except Exception as e:
    print('kline raw fail', e)

# 公告列表
anns = []
for p in range(1, 4):
    url = ('https://np-anotice-stock.eastmoney.com/api/security/ann?sr=-1&page_size=100&page_index=%d'
           '&ann_type=A&client_source=web&stock_list=603083' % p)
    t = get(url)
    d = json.loads(t)
    lst = (d.get('data') or {}).get('list') or []
    anns += lst
    if len(lst) < 100:
        break
save('ann.json', json.dumps(anns, ensure_ascii=False))
print('ann', len(anns))
for a in anns[:15]:
    print(a.get('notice_date', '')[:10], a.get('art_code'), a.get('title')[:60])
