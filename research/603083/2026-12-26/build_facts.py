# -*- coding: utf-8 -*-
"""剑桥科技（603083.SH）事实包生成：2026-12-26 研究基准日。"""
import json, os
BASE = os.path.dirname(os.path.abspath(__file__))
core = json.load(open(os.path.join(BASE, 'core.json')))
val = json.load(open(os.path.join(BASE, 'val.json')))
F = core['fin']
YEARS = ['2021', '2022', '2023', '2024', '2025']
TS = '2026-12-26T20:50:00+08:00'
PDF = 'https://pdf.dfcfw.com/pdf/H2_{}_1.pdf'

SRC = {}
def src(**kw):
    SRC[kw['id']] = kw

src(id='SRC-FIN-001', type='financial_skill', name='东方财富 F10 财务报表', title='剑桥科技（603083.SH）三大报表与主要财务指标',
    url=None, queried_at=TS, published_at=None, period='FY2021—2026Q3',
    locator='datacenter.eastmoney.com RPT_F10_FINANCE_{GINCOME,GBALANCE,GCASHFLOW,MAINFINADATA}',
    coverage=['TOTAL_OPERATE_INCOME','OPERATE_COST','OPERATE_PROFIT','TOTAL_PROFIT','NETPROFIT','PARENT_NETPROFIT','DEDUCT_PARENT_NETPROFIT',
              'SALE_EXPENSE','MANAGE_EXPENSE','RESEARCH_EXPENSE','FINANCE_EXPENSE','FE_INTEREST_EXPENSE','INCOME_TAX','OTHER_INCOME',
              'TOTAL_ASSETS','TOTAL_LIABILITIES','TOTAL_PARENT_EQUITY','MONETARYFUNDS','TRADE_FINASSET','SHORT_LOAN','NONCURRENT_LIAB_1YEAR',
              'LONG_LOAN','LEASE_LIAB','ACCOUNTS_RECE','PREPAYMENT','INVENTORY','ACCOUNTS_PAYABLE','CONTRACT_LIAB','FIXED_ASSET','CIP',
              'INTANGIBLE_ASSET','GOODWILL','NETCASH_OPERATE','NETCASH_INVEST','NETCASH_FINANCE','CONSTRUCT_LONG_ASSET',
              'XSMLL','XSJLL','ROEJQ','ZCFZL','EPSJB','BPS'],
    notes='按 SECUCODE=603083.SH 查询，单位元；取 FY2021—2026Q3')
src(id='SRC-FIN-002', type='market_data_skill', name='腾讯自选股行情', title='603083 实时行情', url='https://qt.gtimg.cn/q=sh603083',
    queried_at=TS, published_at=None, period='2026-12-25 收盘', locator='qt.gtimg.cn q=sh603083',
    coverage=['price','prev_close','pe_ttm','pb','market_cap','turnover','high_52w','low_52w'],
    notes='A 股 78.97 元（−7.08%），按 A 股价合计总市值 305.37 亿元，PE(TTM) 39.93，PB 3.12，换手 8.09%，52 周 263.21/78.60 元')
src(id='SRC-FIN-003', type='market_data_skill', name='Wind 万得股票行情', title='剑桥科技 A/H 双市场行情（2026-12-25）', url='https://www.wind.com.cn/',
    queried_at=TS, published_at=None, period='2026-12-24/25 收盘', locator='Wind 行情快照 603083.SH / 6166.HK',
    coverage=['price','market_cap','pe_ttm'],
    notes='A 股 78.97 元、总市值 268.27 亿元；H 股 49.92 港元（12-24），H 股口径总市值 313.60 亿港元；1 港元 = 0.856 人民币')
src(id='SRC-FIN-004', type='financial_skill', name='东方财富 F10 主营构成', title='分产品、分地区收入与毛利率', url=None,
    queried_at=TS, published_at=None, period='FY2024—FY2025', locator='RPT_F10_FN_MAINOP',
    coverage=['ITEM_NAME','MAIN_BUSINESS_INCOME','GROSS_RPOFIT_RATIO'],
    notes='2025 年高速光模块 16.75 亿元（毛利率 34.49%）、电信宽带 19.92 亿元（14.01%）、无线网络与边缘计算 11.54 亿元（19.00%）；境外 45.28 亿元占 93.9%')
src(id='SRC-FIN-005', type='financial_skill', name='东方财富董监高持股变动', title='高管及关联人持股变动明细（双向全量）', url=None,
    queried_at=TS, published_at=None, period='2018—2026', locator='RPT_EXECUTIVE_HOLD_DETAILS',
    coverage=['CHANGE_SHARES','AVERAGE_PRICE','CHANGE_REASON','POSITION_NAME','DIRECTION'],
    notes='同一明细同时覆盖增持与减持：2021-05 与 2021-09 CIG 开曼两次减持；2025-05 至 2026-05 董监高 6 笔减持；2022-01 侯文超 38,000 股增持为窗口内唯一一笔增持',
    insider_directions=['increase','decrease'])
src(id='SRC-FIN-006', type='financial_skill', name='东方财富分红送配', title='历年利润分配', url=None,
    queried_at=TS, published_at=None, period='FY2017—FY2026H1', locator='RPT_SHAREBONUS_DET', coverage=['PRETAX_BONUS_RMB','DIVIDENT_RATIO','EX_DIVIDEND_DATE'],
    notes='2025 年度 10 派 2.80 元（1.03 亿元）、2026 中期 10 派 0.90 元（0.35 亿元）；2017—2019 年度均为 10 转 3 股')
src(id='SRC-FIN-007', type='financial_skill', name='东方财富 F10 主要指标（同业）', title='中际旭创、新易盛、天孚通信、光迅科技、华工科技主要指标', url=None,
    queried_at=TS, published_at=None, period='2026Q3', locator='RPT_F10_FINANCE_MAINFINADATA（300308/300502/300394/002281/000988）',
    coverage=['TOTALOPERATEREVE','TOTALOPERATEREVETZ','PARENTNETPROFIT','PARENTNETPROFITTZ','XSMLL','XSJLL','ROEJQ','ROIC'],
    notes='2026 前三季：中际旭创营收 695.5 亿元（+178.1%）、归母 222.4 亿元、毛利率 46.4%；新易盛 318.5 亿元（+93.0%）、113.7 亿元、47.7%；天孚 47.5 亿元、20.8 亿元、62.6%；光迅 116.8 亿元（+36.9%）、12.8 亿元、25.5%；华工 126.5 亿元（+14.6%）、16.7 亿元、20.6%')
src(id='SRC-FIN-008', type='financial_skill', name='东方财富股东持股', title='前十大股东与股本结构', url=None,
    queried_at=TS, published_at=None, period='2026-09-30', locator='RPT_F10_EH_HOLDERS', coverage=['HOLDER_NAME','HOLD_NUM','HOLD_NUM_RATIO','HOLDER_TYPE'],
    notes='HKSCC NOMINEES 25.16%、Cambridge Industries Company Limited 8.02%、康令科技 1.19%、国泰中证全指通信设备 ETF 1.44%、香港中央结算 1.09%')
src(id='SRC-FIN-009', type='market_data_skill', name='腾讯自选股同业行情', title='光模块同业实时行情', url='https://qt.gtimg.cn/q=sz300308',
    queried_at=TS, published_at=None, period='2026-12-25 收盘', locator='qt.gtimg.cn q=sz300308/sz300502/sz300394/sz002281/sz000988',
    coverage=['price','pe_ttm','pb','market_cap'],
    notes='中际旭创 4,241 亿元/PE 36.9；新易盛 2,181 亿元/16.3；天孚通信 1,365 亿元/48.3；光迅科技 717 亿元/71.6；华工科技 588 亿元/39.8')
src(id='SRC-AR-2025', type='company_filing', name='剑桥科技 2025 年年度报告', title='2025 年年度报告', url=PDF.format('AN202603301820861889'),
    queried_at=TS, published_at='2026-03-31', period='FY2025',
    locator='第三节 管理层讨论与分析；第四节 公司治理；第十节 财务报告',
    coverage=['分产品收入与毛利率','产销量与库存量','前五名客户','研发投入与资本化','商誉','审计意见','实际控制人'],
    notes='致同会计师事务所审计，标准无保留意见，营业收入确认列为关键审计事项；2025 年营收 48.23 亿元、归母 2.63 亿元；前五名客户占销售总额 86.10%')
src(id='SRC-Q3-2026', type='company_filing', name='剑桥科技 2026 年第三季度报告', title='2026 年第三季度报告', url=PDF.format('AN202610301831236874'),
    queried_at=TS, published_at='2026-10-31', period='2026Q3', locator='一、主要财务数据；三、其他重要事项',
    coverage=['营收','归母','扣非','资产负债','现金流','光模块收入占比','H 股配售与可转债'],
    notes='未经审计；单季营收 22.16 亿元（+67.26%，环比 +56.21%）、归母 4.33 亿元（+212.81%）；前三季营收 49.21 亿元、归母 7.61 亿元；高速光模块收入占比首次超过 50%')
src(id='SRC-Q3-2025', type='company_filing', name='剑桥科技 2025 年第三季度报告', title='2025 年第三季度报告', url=PDF.format('AN202510261769366965'),
    queried_at=TS, published_at='2025-10-27', period='2025Q3', locator='一、主要财务数据',
    coverage=['营收','归母','扣非'], notes='2025 年前三季营收 33.60 亿元、归母 2.59 亿元，用于 TTM 滚动计算')
src(id='SRC-H1-2026', type='company_filing', name='剑桥科技 2026 年半年度报告', title='2026 年半年度报告', url=PDF.format('AN202608241828364676'),
    queried_at=TS, published_at='2026-08-25', period='2026H1', locator='第三节 管理层讨论与分析',
    coverage=['营收','归母','财务费用','经营现金流','应收账款','存货','在建工程','研发费用'],
    notes='2026H1 营收 27.05 亿元（+32.92%）、归母 3.28 亿元（+171.08%）；财务费用 1.99 亿元（+2,629%）；经营现金流 −11.13 亿元')
src(id='SRC-ACQ', type='company_filing', name='剑桥科技关于购买股权资产的公告', title='关于购买股权资产的公告（受让苏州鼎芯 20% 股权）', url=PDF.format('AN202612031832347795'),
    queried_at=TS, published_at='2026-12-04', period='2026-12', locator='一、交易概述；二、交易标的基本情况',
    coverage=['交易对价','标的估值','业绩对赌','是否并表','资金来源'],
    notes='以 15.2 亿元受让永鼎股份所持苏州鼎芯 20% 股权，对应整体估值 76 亿元，持股升至 20.5525%，不并表；资金来自 2026 年 10 月 H 股配售募集款')
src(id='SRC-ACQ-REPLY', type='company_filing', name='剑桥科技关于上交所问询函的回复公告', title='关于对上海证券交易所《关于购买股权资产事项的问询函》回复的公告', url=PDF.format('AN202612201832923991'),
    queried_at=TS, published_at='2026-12-21', period='2026-12', locator='问题一至问题四及回复',
    coverage=['标的最近一年一期营收与扣非','估值依据','同行业对比','保供安排'],
    notes='上交所四问：交易必要性、标的业务与财务、估值（未评估、一年内估值从 6.5/8.5 亿元升至 76 亿元）、业绩条件与利益安排；标的 2025 年营收 1,070.41 万元、扣非 −6,024.08 万元，2026 年 1—8 月营收 4,880.65 万元、扣非 1,540.78 万元')
src(id='SRC-ACQ-SUPP', type='company_filing', name='剑桥科技关于签署股权转让协议之补充协议的公告', title='关于购买股权资产事项的进展暨签署股权转让协议之补充协议的公告', url=PDF.format('AN202612201832923992'),
    queried_at=TS, published_at='2026-12-21', period='2026-12', locator='二、补充协议主要条款',
    coverage=['固定对价','或有对价','考核期','保供期限'],
    notes='总价 15.2 亿元不变，固定对价降至 10.64 亿元（70%）、或有对价 4.56 亿元（30%）；考核期由 2027 年一年延长至 2027—2028 两年，分两期触发')
src(id='SRC-CUT-2025', type='company_filing', name='剑桥科技控股股东及其一致行动人减持股份结果公告', title='控股股东及其一致行动人减持股份结果公告（2025-09）', url=PDF.format('AN202509051739213504'),
    queried_at=TS, published_at='2025-09-06', period='2025-04—2025-09', locator='二、减持计划的实施结果',
    coverage=['减持数量','减持价格区间','减持比例','当前持股'],
    notes='CIG 开曼减持 4,530,718 股（1.69%），价格区间 46.50—91.72 元/股，持股降至 11.95%')
src(id='SRC-CUT-2026', type='company_filing', name='剑桥科技控股股东及其一致行动人减持股份结果公告', title='控股股东及其一致行动人减持股份结果公告（2026-08）', url=PDF.format('AN202608061827715228'),
    queried_at=TS, published_at='2026-08-07', period='2026-04—2026-08', locator='二、减持计划的实施结果',
    coverage=['减持数量','减持价格区间','减持比例','当前持股'],
    notes='CIG 开曼减持 2,483,000 股（0.70%），价格区间 182.98—262.21 元/股，持股由 9.08% 降至 8.02%')
src(id='SRC-EXEC-CUT', type='company_filing', name='剑桥科技董事和高级管理人员减持股份结果公告', title='董事和高级管理人员减持股份结果公告', url=PDF.format('AN202606011823126560'),
    queried_at=TS, published_at='2026-06-02', period='2026-04—2026-05', locator='二、减持计划的实施结果',
    coverage=['减持人员','减持股数','减持比例'], notes='张杰 27,300 股、赵宏伟 14,100 股、程谷成 9,300 股，合计 50,700 股（0.015%），通过集中竞价完成')
src(id='SRC-H-PLACE', type='company_filing', name='剑桥科技关于根据一般性授权完成配售新 H 股及发行可转换债券的公告', title='关于根据一般性授权完成配售新 H 股及发行可转换债券的公告', url=PDF.format('AN202610141830470253'),
    queried_at=TS, published_at='2026-10-15', period='2026-10', locator='一、完成配售事项；二、完成可转换债券发行；四、所得款项',
    coverage=['配售价格','配售股数','募资净额','可转债本金','募资用途'], notes='2026-10-12 按每股 105.16 港元配售 18,446,000 股新 H 股，募资净额约 19.30 亿港元；同日完成 39.6 亿元人民币可转债发行；约 55% 用于扩充光模块产能、30% 用于上游战略投资')
src(id='SRC-H-IPO', type='company_filing', name='剑桥科技关于 H 股公开发行价格的公告', title='关于境外上市外资股（H 股）公开发行价格的公告', url=PDF.format('AN202510241768202063'),
    queried_at=TS, published_at='2025-10-25', period='2025-10', locator='发行价格与上市安排', coverage=['发行价','上市日'],
    notes='H 股发行价每股 68.88 港元，2025-10-28 在香港联交所主板上市')
src(id='SRC-IND-GS', type='research_report', name='高盛全球光模块行业报告（财联社转述）', title='高盛大幅上调光模块市场预测', url='https://www.cls.cn/detail/2476237',
    queried_at=TS, published_at='2026-09-07', period='2026E—2028E', locator='市场规模与出货量预测',
    coverage=['全球光模块市场规模','800G 及以上出货量','1.6T 出货量'],
    notes='2026—2028 年全球光模块市场 677/1,314/1,485 亿美元；800G 及以上出货 7,822 万/1.44 亿/1.71 亿只；1.6T 3,283 万/7,136 万/5,485 万只')
src(id='SRC-IND-LC', type='research_report', name='中金公司《AI 寻机系列 08》（引用 LightCounting）', title='光启算力：光模块设备进入快车道', url='https://mkt.ciccwm.com/cc-content/detail/cms_71ee1083b06046cca7ff1b3e4aaa4635',
    queried_at=TS, published_at='2026-04-27', period='2026E—2030E', locator='市场规模测算',
    coverage=['数通光模块市场规模','电信光模块市场规模','复合增速'],
    notes='2026 年全球数通光模块 228 亿美元、2026—2030 年复合增速 20%；电信光模块 53 亿美元、复合增速 7%')
src(id='SRC-IND-JW', type='research_report', name='集微咨询《AI 产业系列报告之光模块（2026）》（与非网转述）', title='光模块 2026 年盘点：行业在狂飙与退潮中重新学会定价', url='https://www.eefocus.com/article/2135114.html',
    queried_at=TS, published_at='2026-12-14', period='2026E', locator='市场规模段',
    coverage=['全球光模块市场规模','800G 与 1.6T 合计规模'], notes='2026 年全球光模块市场 285 亿美元（+60%），其中 800G 与 1.6T 合计约 146 亿美元，占数通市场 64%')
src(id='SRC-IND-36KR', type='media', name='36 氪《光模块的七个转折》', title='光模块的七个转折', url='https://36kr.com/p/4001118301425796',
    queried_at=TS, published_at='2026-09-27', period='2025—2028E', locator='速率结构与硅光渗透率',
    coverage=['800G 出货量','1.6T 出货量','3.2T 出货量','硅光渗透率'], notes='800G 出货 2025 年 2,680 万只升至 2026 年 4,540 万只；1.6T 2026 年 3,280 万只、2027 年 7,140 万只；3.2T 2027 年 2,300 万只；硅光在高速产品中渗透率 2028 年约 60%')
src(id='SRC-IND-TIME', type='media', name='时代周报', title='剑桥科技 15.2 亿元股权投资被问询后调整，标的估值一年涨逾 10 倍不变', url='http://m.toutiao.com/group/7722069332540277302/',
    queried_at=TS, published_at='2026-12-22', period='2026-12', locator='交易调整与估值段',
    coverage=['交易调整','估值变化','标的经营'], notes='12-22 A 股跌 8.06% 至 93.40 元、H 股跌 12.11% 至 52.60 港元；交易总价不变，固定/或有对价比例调整，考核期延长至两年')
src(id='SRC-IND-GTHT', type='research_report', name='国泰海通证券', title='剑桥科技：锁定光芯片产能，收购鼎芯 20% 股权', url='https://finance.eastmoney.com/a/202612233962261594.html',
    queried_at=TS, published_at='2026-12-20', period='2027E—2028E', locator='盈利预测与评级',
    coverage=['目标价','评级','保供量'], notes='维持增持评级，目标价下调至 130.97 元；锁定 2027 年光芯片保供 1 亿标准当量，镭芯光电 2027—2028 年供货量调至 120N 万只、200N 万只')
src(id='SRC-MKT-RF', type='market_data', name='美国财政部国债收益率曲线', title='Daily Treasury Par Yield Curve Rates（2026-12-24）', url='https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve',
    queried_at=TS, published_at='2026-12-24', period='2026-12-24', locator='BC_10YEAR', coverage=['10 年期美债收益率'], notes='10 年期美债收益率 5.04%')
src(id='SRC-MKT-CN10Y', type='market_data', name='中央国债登记结算有限责任公司', title='中债国债收益率曲线（2026-12-25）', url='https://yield.chinabond.com.cn/cbweb-cbrc-web/cbrc/showCbrc',
    queried_at=TS, published_at='2026-12-25', period='2026-12-25', locator='10 年期', coverage=['10 年期国债收益率'], notes='10 年期国债到期收益率 1.5497%')
src(id='SRC-SSE', type='exchange', name='上海证券交易所', title='剑桥科技公告与定期报告披露', url='http://www.sse.com.cn/assortment/stock/list/info/announcement/index.shtml?productId=603083',
    queried_at=TS, published_at=None, period='2017—2026', locator='公司公告', coverage=['定期报告','临时公告','权益变动'], notes='用于核对公告链完整性')

facts = []
def add(fid, metric, label, value, unit, period, ptype, data_date, disclosed, sources, field=None,
        status='reported', calc=None, category='financial', notes='', confidence='high'):
    facts.append(dict(id=fid, category=category, metric=metric, label=label, value=value, unit=unit,
                      period=period, period_type=ptype, data_date=data_date, disclosed_at=disclosed,
                      source_ids=sources, source_field=field, status=status, calculation=calc,
                      restated=False, confidence=confidence, notes=notes))

def year_facts(y):
    f = F[y + '-12-31'] if y + '-12-31' in F else F[y]
    d = y + '-12-31'
    disc = {'2021': '2022-04-23', '2022': '2023-04-25', '2023': '2024-04-20', '2024': '2025-04-19', '2025': '2026-03-31'}[y]
    add(f'F-FY{y}-REVENUE', 'revenue', '营业收入', round(f['revenue']*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'TOTAL_OPERATE_INCOME')
    add(f'F-FY{y}-GM', 'gross_margin', '毛利率', f['gm'], 'ratio', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'XSMLL')
    add(f'F-FY{y}-NM', 'net_margin', '净利率', f['nm'], 'ratio', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'XSJLL')
    add(f'F-FY{y}-ROE', 'roe', '加权净资产收益率', f['roe'], 'ratio', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'ROEJQ')
    add(f'F-FY{y}-DEBT', 'debt_to_assets', '资产负债率', f['debt_ratio'], 'ratio', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'ZCFZL')
    add(f'F-FY{y}-NP', 'net_profit_parent', '归母净利润', round(f['np_parent']*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'PARENT_NETPROFIT')
    add(f'F-FY{y}-DED', 'adjusted_net_profit', '扣非归母净利润', round(f['np_deduct']*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'DEDUCT_PARENT_NETPROFIT')
    add(f'F-FY{y}-CFO', 'cfo', '经营活动现金流量净额', round(f['cfo']*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'NETCASH_OPERATE')
    add(f'F-FY{y}-CFI', 'cfi', '投资活动现金流量净额', round(f['cfi']*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'NETCASH_INVEST')
    add(f'F-FY{y}-CFF', 'cff', '筹资活动现金流量净额', round(f['cff']*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'NETCASH_FINANCE')
    add(f'F-FY{y}-CAPEX', 'capex', '购建长期资产支付现金', round(f['capex']*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'CONSTRUCT_LONG_ASSET')
    add(f'F-FY{y}-IC', 'invested_capital', '投入资本', round(f['ic']*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'TOTAL_PARENT_EQUITY',
        status='calculated', calc=dict(formula='所有者权益合计 + 有息负债 − 货币资金 − 交易性金融资产',
                                       input_fact_ids=[f'F-FY{y}-EQ', f'F-FY{y}-IBD', f'F-FY{y}-CASH']))
    add(f'F-FY{y}-NOPAT', 'nopat', '税后经营利润', round(f['nopat']*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'OPERATE_PROFIT',
        status='calculated', calc=dict(formula='(利润总额 + 利息费用) × (1 − 实际税率)', input_fact_ids=[f'F-FY{y}-EBIT']))
    add(f'F-FY{y}-ROIC', 'roic', '投入资本回报率', f['roic'] if f['roic'] is not None else None, 'ratio', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'OPERATE_PROFIT',
        status='reported' if f['roic'] is not None else 'missing', notes='NOPAT ÷ 平均投入资本' if f['roic'] is None else '')
    add(f'F-FY{y}-EQ', 'equity_total', '所有者权益合计', round((f['equity_total'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'EQUITY_TOTAL' if False else 'TOTAL_EQUITY')
    add(f'F-FY{y}-IBD', 'interest_bearing_debt', '有息负债', round(f['ibd']*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'SHORT_LOAN')
    add(f'F-FY{y}-CASH', 'cash', '货币资金', round((f['cash'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'MONETARYFUNDS')
    add(f'F-FY{y}-EBIT', 'ebit', '息税前利润', round(f['ebit']*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'TOTAL_PROFIT')
    add(f'F-FY{y}-AR', 'accounts_receivable', '应收账款', round((f['ar'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'ACCOUNTS_RECE')
    add(f'F-FY{y}-INV', 'inventory', '存货', round((f['inventory'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'INVENTORY')
    add(f'F-FY{y}-AP', 'accounts_payable', '应付账款', round((f['ap'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'ACCOUNTS_PAYABLE')
    add(f'F-FY{y}-CIP', 'construction_in_progress', '在建工程', round((f['cip'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'CIP')
    add(f'F-FY{y}-GW', 'goodwill', '商誉', round((f['goodwill'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'GOODWILL')
    add(f'F-FY{y}-RND', 'rd_expense', '研发费用', round((f['rd_exp'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'RESEARCH_EXPENSE')
    add(f'F-FY{y}-FIN', 'finance_expense', '财务费用', round((f['fin_exp'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'FINANCE_EXPENSE')
    add(f'F-FY{y}-ASSETS', 'total_assets', '总资产', round((f['total_assets'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'TOTAL_ASSETS')
    add(f'F-FY{y}-EPS', 'eps', '基本每股收益', f['eps'], 'CNY', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'EPSJB')

for y in YEARS:
    year_facts(y)

Q3 = '2026-09-30'
q = F[Q3]
add('F-2025Q3-REVENUE', 'revenue', '营业收入（2025 年前三季）', 3360.00, 'CNY_million', '2025Q3', 'YTD', '2025-09-30', '2025-10-27', ['SRC-Q3-2025'], 'TOTAL_OPERATE_INCOME')
add('F-2025Q3-NP', 'net_profit_parent', '归母净利润（2025 年前三季）', 259.00, 'CNY_million', '2025Q3', 'YTD', '2025-09-30', '2025-10-27', ['SRC-Q3-2025'], 'PARENT_NETPROFIT')
add('F-2026Q3-REVENUE', 'revenue', '营业收入（前三季）', round(q['revenue']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'TOTAL_OPERATE_INCOME')
add('F-2026Q3-NP', 'net_profit_parent', '归母净利润（前三季）', round(q['np_parent']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'PARENT_NETPROFIT')
add('F-2026Q3-DED', 'adjusted_net_profit', '扣非归母净利润（前三季）', round(q['np_deduct']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'DEDUCT_PARENT_NETPROFIT')
add('F-2026Q3-GM', 'gross_margin', '毛利率（前三季）', q['gm'], 'ratio', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'XSMLL')
add('F-2026Q3-ROE', 'roe', '加权 ROE（前三季）', q['roe'], 'ratio', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'ROEJQ')
add('F-2026Q3-DEBT', 'debt_to_assets', '资产负债率', q['debt_ratio'], 'ratio', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'ZCFZL')
add('F-2026Q3-CFO', 'cfo', '经营活动现金流量净额（前三季）', round(q['cfo']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'NETCASH_OPERATE')
add('F-2026Q3-AR', 'accounts_receivable', '应收账款', round(q['ar']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'ACCOUNTS_RECE')
add('F-2026Q3-INV', 'inventory', '存货', round(q['inventory']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'INVENTORY')
add('F-2026Q3-PREPAY', 'prepayment', '预付款项', round(q['prepay']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'PREPAYMENT')
add('F-2026Q3-AP', 'accounts_payable', '应付账款', round(q['ap']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'ACCOUNTS_PAYABLE')
add('F-2026Q3-CASH', 'cash', '货币资金', round(q['cash']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'MONETARYFUNDS')
add('F-2026Q3-IBD', 'interest_bearing_debt', '有息负债', round(q['ibd']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'SHORT_LOAN')
add('F-2026Q3-EQ', 'equity_parent', '归母权益', round(q['equity_parent']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'TOTAL_PARENT_EQUITY')
add('F-2026Q3-CIP', 'construction_in_progress', '在建工程', round(q['cip']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'CIP')
add('F-2026Q3-RND', 'rd_expense', '研发费用（前三季）', round(q['rd_exp']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'RESEARCH_EXPENSE')
add('F-2026Q3-FIN', 'finance_expense', '财务费用（前三季）', round(q['fin_exp']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'FINANCE_EXPENSE')
add('F-2026Q3-REV-SINGLE', 'revenue_single_quarter', '第三季度单季营业收入', 2215.84, 'CNY_million', '2026Q3', 'Q', Q3, '2026-10-31', ['SRC-Q3-2026'], 'TOTAL_OPERATE_INCOME', category='operational')
add('F-2026Q3-NP-SINGLE', 'net_profit_single_quarter', '第三季度单季归母净利润', 432.89, 'CNY_million', '2026Q3', 'Q', Q3, '2026-10-31', ['SRC-Q3-2026'], 'PARENT_NETPROFIT', category='operational')
add('F-2026Q3-SHARES', 'total_shares', '总股本', 386696373, 'share', '2026-12-26', 'point', '2026-10-14', '2026-10-15', ['SRC-H-PLACE'], 'TOTAL_SHARE', category='market')
add('F-2026Q3-A-SHARES', 'a_shares', 'A 股股数', 275588373, 'share', '2026-12-26', 'point', '2026-10-14', '2026-10-15', ['SRC-H-PLACE'], 'A_FREE_SHARE', category='market')
add('F-2026Q3-H-SHARES', 'h_shares', 'H 股股数', 111108000, 'share', '2026-12-26', 'point', '2026-10-14', '2026-10-15', ['SRC-H-PLACE'], 'TOTAL_SHARE', category='market')

# ---------- 产品与服务 ----------
prod = [
 ('P-001','高速光模块','光通信器件（数据中心）',
  '400G/800G/1.6T 数通光模块，2025 年收入 16.75 亿元、同比 +240.85%、毛利率 34.49%（+10.27pp）；2026 年前三季收入占比首次超过 50%，800G 占光模块出货绝大部分',
  '用于 AI 数据中心与云厂商交换机之间的短距互联，客户为北美头部云服务商与网络设备商，产品速率每 2—3 年迭代一次',
  '按客户认证后批量供货，年度框架＋滚动订单定价，FOB 外销为主', 0.3473, ['SRC-AR-2025','SRC-FIN-004','SRC-Q3-2026'],
  '产能受光芯片、DSP 等关键物料约束；2026 年在建工程 15.52 亿元主要为光模块扩产'),
 ('P-002','电信宽带接入终端','网络接入设备（PON/DSL 网关）',
  '2025 年收入 19.92 亿元、同比 −1.98%、毛利率 14.01%（−4.78pp），仍是收入占比最高的单一板块',
  '面向海外电信运营商的家庭网关、ONU/ONT 与 xDSL 终端，需求随运营商资本开支与家庭宽带升级周期波动',
  'ODM/OEM 模式向运营商与品牌商供货，按招标份额与项目制交付', 0.4130, ['SRC-AR-2025','SRC-FIN-004'],
  '产 999.99 万台、销 997.60 万台；毛利率长期低于 20%，是拉低整体毛利的存量业务'),
 ('P-003','无线网络与边缘计算','无线接入与边缘设备',
  '2025 年收入 11.54 亿元、同比 +2.51%、毛利率 19.00%（−4.57pp）',
  '企业级 Wi-Fi、5G 小基站与边缘计算网关，客户为海外运营商与行业集成商',
  '项目制与 ODM 并行，小批量多型号', 0.2394, ['SRC-AR-2025','SRC-FIN-004'],
  '产 251.17 万台、销 255.51 万台；规模最小、战略地位让位于光模块'),
]
products = []
for pid, name, typ, desc, use, model, contrib, srcs, note in prod:
    products.append(dict(id=pid, name=name, type=typ, description=desc, use=use, charging_model=model,
                         evidence_period='FY2025', revenue_contribution=contrib, revenue_period='FY2025',
                         status='active', source_ids=srcs, notes=note))

relationships = [
 dict(id='REL-001', subject='上海剑桥科技股份有限公司', counterparty='五家未具名客户（合计占年度销售 86.10%）',
      relation='customer', direction='downstream', status='confirmed', evidence_period='FY2025',
      description='2025 年前五名客户销售额 41.53 亿元、占年度销售总额 86.10%（2023 年 68.80%、2024 年 74.96%），集中度连续三年上升；公司未披露客户名称，仅说明为海外通信设备商与云服务商',
      source_ids=['SRC-AR-2025']),
 dict(id='REL-002', subject='上海剑桥科技股份有限公司', counterparty='苏州鼎芯光电科技有限公司',
      relation='supplier', direction='upstream', status='confirmed', evidence_period='2026-12',
      description='DFB/EML 激光器芯片供应商（IDM 模式）。2026-12 公司以 15.2 亿元受让永鼎股份所持 20% 股权、持股升至 20.5525% 但不并表，并签署保供协议；标的 2025 年营收仅 1,070.41 万元、扣非 −6,024.08 万元',
      source_ids=['SRC-ACQ','SRC-ACQ-REPLY']),
 dict(id='REL-003', subject='上海剑桥科技股份有限公司', counterparty='南京镭芯光电股份有限公司（镭芯光电）',
      relation='supplier', direction='upstream', status='confirmed', evidence_period='2027E—2028E',
      description='光芯片保供方。2026-12 协议锁定 2027 年 1 亿标准当量光芯片供应，2027—2028 年供货量调整为 120 万只、200 万只（券商口径 120N/200N）',
      source_ids=['SRC-IND-GTHT','SRC-ACQ-REPLY']),
]
insider_transactions = [
 dict(id='INS-2021-CIG-SELL', person='Cambridge Industries Company Limited（CIG 开曼，控股股东）', role='controlling_shareholder',
      action='decrease', status='completed', nature='active', executed_from='2021-05-10', executed_at='2021-09-30',
      disclosed_at='2021-10-08', shares=432000, price=13.85, currency='CNY', source_ids=['SRC-FIN-005','SRC-SSE'],
      notes='东财高管持股明细记录 CIG 2021 年两笔减持：−179,800 股与 −252,200 股，合计 432,000 股，成交均价约 13.85 元；为窗口内最早的控制层减持记录'),
 dict(id='INS-2022-HOU-BUY', person='侯文超', role='supervisor', action='increase', status='completed', nature='active',
      executed_at='2022-01-19', disclosed_at='2022-01-20', shares=38000, price=14.62, currency='CNY',
      source_ids=['SRC-FIN-005','SRC-SSE'], notes='窗口内唯一一笔增持，金额约 55.6 万元，占当时总股本 0.015%；增持后未见后续变动'),
 dict(id='INS-2025-CIG-SELL', person='Cambridge Industries Company Limited（CIG 开曼）', role='controlling_shareholder',
      action='decrease', status='completed', nature='active', executed_from='2025-04-25', executed_at='2025-09-04',
      disclosed_at='2025-09-06', shares=4530718, price=69.11, currency='CNY', source_ids=['SRC-CUT-2025','SRC-FIN-005'],
      notes='减持 4,530,718 股、占总股本 1.69%，价格区间 46.50—91.72 元（均价约 69.11 元），持股由 11.95% 降至 9.08%'),
 dict(id='INS-2026-EXEC-SELL', person='张杰、赵宏伟、程谷成（董事与高级管理人员）', role='director', action='decrease',
      status='completed', nature='active', executed_from='2026-04-25', executed_at='2026-05-29', disclosed_at='2026-06-02',
      shares=50700, price=213.50, currency='CNY', source_ids=['SRC-EXEC-CUT','SRC-FIN-005'],
      notes='张杰 27,300 股、赵宏伟 14,100 股、程谷成 9,300 股，合计 50,700 股（0.015%），集中竞价完成；均价按减持区间中值估算'),
 dict(id='INS-2026-CIG-SELL', person='Cambridge Industries Company Limited（CIG 开曼）', role='controlling_shareholder',
      action='decrease', status='completed', nature='active', executed_from='2026-06-08', executed_at='2026-08-05',
      disclosed_at='2026-08-07', shares=2483000, price=222.60, currency='CNY', source_ids=['SRC-CUT-2026','SRC-FIN-005'],
      notes='减持 2,483,000 股（0.70%），价格区间 182.98—262.21 元（均价约 222.60 元），持股由 9.08% 降至 8.02%；按配售后总股本 386,696,373 股计已降至 7.64%'),
]
insider_coverage = dict(start_date='2021-12-26', end_date='2026-12-26', status='complete',
    source_ids=['SRC-FIN-005','SRC-CUT-2025','SRC-CUT-2026','SRC-EXEC-CUT','SRC-AR-2025','SRC-Q3-2026','SRC-SSE'],
    exchanges=['上海证券交易所','香港联合交易所','东方财富董监高持股变动'],
    no_records_statement='东方财富董监高持股变动明细同时覆盖增持与减持两个方向，2021-12-26 至 2026-12-26 窗口内共 17 条记录：控制层（CIG 开曼）与董监高合计 6 笔主动减持，仅 2022-01 侯文超 1 笔 38,000 股增持；窗口内不存在控制层或董监高的主动增持（除该笔外）。',
    limitation='明细覆盖董监高及持股 5% 以上股东本人，不覆盖 5% 以下外部股东与 H 股配售参与方的二级市场买卖；2026-10 配售与可转债转股会稀释持股比例，但不属于增减持交易。',
    notes='控制层结论依据“控股股东及其一致行动人减持结果公告”原文，与东财明细交叉一致')

assumptions = [
 dict(id='A-001', name='WACC（基准情景）', scenario='base', metric='discount_rate', value=0.11,
      source_ids=['SRC-MKT-RF','SRC-MKT-CN10Y'],
      basis='无风险利率取美国 10 年期国债 5.04%（2026-12-24）与中国 10 年期国债 1.5497%（2026-12-25）的较高者 5.04%，未再加保守调整；股权风险溢价 5.0%、β 1.2（光模块高波动、2026 年 52 周振幅 3.35 倍）→ 股权成本 11.04%；有息负债 15.94 亿元＋可转债 39.6 亿元、市值 305.37 亿元，D/V 15.3%、税后债务成本 3.5% → WACC 11.0%；悲观 12.0%、乐观 10.0%'),
 dict(id='A-002', name='永续增速（基准情景）', scenario='base', metric='terminal_growth', value=0.03,
      source_ids=['SRC-IND-GS','SRC-IND-JW'],
      basis='光模块需求 2026—2028 年高速增长后增速回落，长期与全球数据流量增速（约 25%）和半导体硬件周期均值之间取 3%；悲观 2%、乐观 3%'),
 dict(id='A-003', name='2026 年营业收入', scenario='base', metric='revenue_2026e', value=6800000000.0,
      source_ids=['SRC-Q3-2026','SRC-AR-2025'],
      basis='前三季已实现 49.21 亿元，按 Q4 环比持平 Q3 的 22.16 亿元推算全年 71.4 亿元；考虑 Q4 客户提货节奏与 2026 年 12 月 A/H 股价回落对应的订单预期下修，取 68.0 亿元（同比 +41%）'),
 dict(id='A-004', name='2027—2031 年收入复合增速', scenario='base', metric='revenue_cagr', value=0.20,
      source_ids=['SRC-IND-GS','SRC-IND-LC'],
      basis='行业 2026—2028 年高速增长（高盛口径 2026—2028 年市场 +119%，LightCounting 数通 2026—2030 年 CAGR 20%），公司作为二线厂商份额难提升、价格年降 10—15%，取 2027—2031 年 CAGR 20%；悲观 12%、乐观 28%'),
 dict(id='A-005', name='稳态 EBIT 利润率', scenario='base', metric='ebit_margin', value=0.125,
      source_ids=['SRC-Q3-2026','SRC-FIN-007'],
      basis='2026 年前三季 EBIT 率 16.8%（含汇兑损失 2.53 亿元冲减），剔除汇兑后约 21%；考虑 2027 年后价格年降、关税与运费、股份支付，稳态取 12.5%；同业中际旭创 2026 前三季净利率 34.6%、新易盛 36.0%，公司因缺自有光芯片与规模劣势折价'),
 dict(id='A-006', name='增量营运资本占收入增量比例', scenario='base', metric='nwc_pct', value=0.35,
      source_ids=['SRC-Q3-2026'],
      basis='2026 年前三季应收账款增加约 15.6 亿元、存货增加约 10.9 亿元，合计 26.5 亿元，对同期收入增量 15.6 亿元的比率超过 100%（备货先行）；稳态按收入增量 35% 计提，已属偏乐观'),
 dict(id='A-007', name='资本开支强度', scenario='base', metric='capex_pct', value=0.06,
      source_ids=['SRC-Q3-2026','SRC-H-PLACE'],
      basis='2026 年前三季购建长期资产 11.55 亿元（占收入 23%），在建工程 15.52 亿元；H 股配售与可转债募资约 55% 投向光模块产能。稳态按收入 6% 计提，2027—2028 年扩产期按 9%'),
 dict(id='A-008', name='净债务（估值扣减项）', scenario='base', metric='net_debt', value=2900000000.0,
      source_ids=['SRC-Q3-2026','SRC-H-PLACE','SRC-ACQ'],
      basis='有息负债 15.94 亿元＋可转债 39.6 亿元 − 货币资金 18.50 亿元 − 交易性金融资产 3.91 亿元 ＋ 尚未支付的鼎芯股权款 15.2 亿元 ＝ 29.0 亿元；未计入 2026 年 10 月募资中已承诺但未支付的产能投入'),
 dict(id='A-009', name='情景概率', scenario='base', metric='scenario_probability', value=0.45,
      source_ids=['SRC-IND-GS'],
      basis='基准 45%、悲观 40%、乐观 15%：2026 年 12 月 A 股自 263.21 元高点回落 70%，市场已在定价增速放缓；但订单能见度仅 1—2 个季度，悲观权重不宜过低'),
]

conflicts = [
 dict(id='C-001', topic='2026 年全球光模块市场规模口径差异（228 亿 / 285 亿 / 677 亿美元）', source_ids=['SRC-IND-LC','SRC-IND-JW','SRC-IND-GS'],
      resolution_status='resolved',
      detail='LightCounting 口径 228 亿美元为“数通光模块”；集微咨询 285 亿美元为“全口径光模块”；高盛 677 亿美元含光模块与部分有源器件且为 2026 年最新上调值。三者统计边界不同，不能直接比较增速。',
      treatment='报告同时列出三个口径并标注边界，行业增速判断以 LightCounting 数通 CAGR 20% 与集微 2026 年 +60% 交叉验证，不采用单一绝对数'),
 dict(id='C-002', topic='鼎芯 20% 股权估值一年内从 6.5/8.5 亿元升至 76 亿元', source_ids=['SRC-ACQ','SRC-ACQ-REPLY'],
      resolution_status='resolved',
      detail='2025-12 永鼎及外部投资者增资对应整体估值 6.5 亿元与 8.5 亿元，2026-12 本次交易对价 15.2 亿元对应 76 亿元，交易所问询后公司未提供评估报告，仅以“光芯片稀缺性＋保供价值”解释。',
      treatment='估值判断不采信 76 亿元定价作为价值证据，按 15.2 亿元现金流出计入净债务，并在治理章节把“未评估、协商定价、关联保供”列为治理扣分项'),
 dict(id='C-003', topic='2026 年 12 月 22—25 日 A/H 股价连续大跌与券商目标价 130.97 元的方向冲突', source_ids=['SRC-IND-TIME','SRC-IND-GTHT','SRC-FIN-002'],
      resolution_status='resolved',
      detail='国泰海通 12-20 维持增持、目标价 130.97 元；12-22 A 股跌 8.06% 至 93.40 元，12-25 再跌 7.08% 至 78.97 元，H 股 12-24 报 49.92 港元创上市新低。券商目标价与市场价格方向相反。',
      treatment='按“价格由现金流决定、目标价只是观点”处理：不采用卖方目标价作为估值输入，仅作为“市场分歧极大”的证据引用；估值结论以自建 FCFF 为准，并披露该分歧'),
]

valuation = dict(
 ticker='603083.SH', exchange='SSE', security_class='A 股普通股', as_of_date='2026-12-26',
 method='fcff', currency='CNY', unit='CNY', benchmark_scenario='base', required_discount=0.25,
 margin_basis='公司处于产能与营运资本双扩张期，2027 年基准情景自由现金流仅 0.23 亿元、终值占 EV 79%，估值对长期利润率与折现率极度敏感；同时 A/H 两地定价差异 85%、收购对价未经评估，25% 的安全边际不足以覆盖口径分歧，故按更严口径复核',
 market_cap=30537383120.0, net_cash=-2900000000.0, tax_rate=0.15, nwc_pct=0.35,
 base_revenue_2026e=6800000000.0, minority_share=0.006,
 scenarios={},)

SCEN_NOTE = '2026 年三季报：有息负债 15.94 亿元＋可转债 39.6 亿元 − 货币资金 18.50 亿元 − 交易性金融资产 3.91 亿元 ＋ 鼎芯股权款 15.2 亿元 ＝ 净债务 29.0 亿元'
for s in ('bear','base','bull'):
    r = val['res'][s]
    flows = [dict(years=int(f[0]), amount=round(f[4], 2)) for f in val['flows'][s]]
    if s != 'bull':
        last = flows[-1]['amount']
        nxt = round(last * (1 + r['tg']), 2)
    else:
        nxt = round(r['tv'] * (r['wacc'] - r['tg']), 2)
    valuation['scenarios'][s] = dict(
        probability=val['probs'][s], discount_rate=r['wacc'], wacc=r['wacc'], g=r['tg'],
        cash_flows=flows,
        terminal=dict(type='perpetuity', growth_rate=r['tg'], next_cash_flow=nxt),
        equity_adjustments=[dict(name='减：净债务（含可转债与待付股权款）', basis=SCEN_NOTE, amount=-2900000000.0, kind='debt')],
        equity_value=round(r['equity'], 2), equity_total=round(r['equity'], 2), ev=round(r['ev'], 2),
        pv_fcff=round(r['pv_flows'], 2), tv_pv=round(r['pv_tv'], 2), tv_share=round(r['terminal_share'], 4))

quote = dict(ticker='603083.SH', exchange='SSE', security_class='A 股普通股', currency='CNY', price=78.97,
             market_cap=30537383120.0, as_of='2026-12-25T15:00:00+08:00', source_ids=['SRC-FIN-002'], pe_ttm=39.93, pb=3.12)

price_assessment = dict(verdict='unattractive',
    reason='基准情景权益价值 91.1 亿元（每股 23.56 元），三情景概率加权 70.4 亿元（每股 18.19 元），对 A 股市值 305.37 亿元折价 77.0%；即使按 H 股口径 165.0 亿元仍折价 57.4%，25% 安全边际上限 72.9 亿元（每股 18.85 元）。反向 DCF 要求 2027 年 EBIT 率一次性提升 15.9pp 至 30.4% 才能解释现价，属不可实现区间；叠加控制层连续减持与 76 亿元协商定价收购，估值不具吸引力。')

# ---------- 经营、行业、股权与交易 ----------
def op(fid, metric, label, value, unit, period, dd, disc, srcs, field=None, notes='', ptype='FY'):
    add(fid, metric, label, value, unit, period, ptype, dd, disc, srcs, field, category='operational', notes=notes, confidence='high')

op('F-OP-MODULE-REV','module_revenue','高速光模块收入',1675.20,'CNY_million','FY2025','2025-12-31','2026-03-31',['SRC-FIN-004','SRC-AR-2025'],'MAIN_BUSINESS_INCOME',notes='同比 +240.85%，占营收 34.7%')
op('F-OP-MODULE-GM','module_gross_margin','高速光模块毛利率',0.3449,'ratio','FY2025','2025-12-31','2026-03-31',['SRC-FIN-004'],'GROSS_RPOFIT_RATIO',notes='同比 +10.27pp')
op('F-OP-BB-REV','broadband_revenue','电信宽带接入终端收入',1992.00,'CNY_million','FY2025','2025-12-31','2026-03-31',['SRC-FIN-004'],'MAIN_BUSINESS_INCOME',notes='同比 −1.98%')
op('F-OP-BB-GM','broadband_gross_margin','电信宽带接入终端毛利率',0.1401,'ratio','FY2025','2025-12-31','2026-03-31',['SRC-FIN-004'],'GROSS_RPOFIT_RATIO',notes='同比 −4.78pp')
op('F-OP-WL-REV','wireless_revenue','无线网络与边缘计算收入',1154.00,'CNY_million','FY2025','2025-12-31','2026-03-31',['SRC-FIN-004'],'MAIN_BUSINESS_INCOME',notes='同比 +2.51%')
op('F-OP-WL-GM','wireless_gross_margin','无线网络与边缘计算毛利率',0.1900,'ratio','FY2025','2025-12-31','2026-03-31',['SRC-FIN-004'],'GROSS_RPOFIT_RATIO',notes='同比 −4.57pp')
op('F-OP-OVERSEAS','overseas_revenue','境外收入',4528.00,'CNY_million','FY2025','2025-12-31','2026-03-31',['SRC-AR-2025'],'MAIN_BUSINESS_INCOME',notes='占营收 93.9%、同比 +33.99%；境内 2.94 亿元、毛利率 13.39%')
op('F-OP-OVERSEAS-SHARE','overseas_share','境外收入占比',0.9390,'ratio','FY2025','2025-12-31','2026-03-31',['SRC-AR-2025'])
op('F-OP-TOP5','top5_customer_share','前五名客户销售占比',0.8610,'ratio','FY2025','2025-12-31','2026-03-31',['SRC-AR-2025'],notes='销售额 41.53 亿元；2023 年 68.80%、2024 年 74.96%')
op('F-OP-MODULE-PROD','module_output','光模块产量',899963,'unit','FY2025','2025-12-31','2026-03-31',['SRC-AR-2025'],notes='同比 +197.99%')
op('F-OP-MODULE-SALES','module_sales_volume','光模块销量',911160,'unit','FY2025','2025-12-31','2026-03-31',['SRC-AR-2025'],notes='同比 +156.11%')
op('F-OP-MODULE-INV','module_inventory','光模块库存量',148567,'unit','FY2025','2025-12-31','2026-03-31',['SRC-AR-2025'],notes='同比 −7.01%')
op('F-OP-RD-TOTAL','rd_investment','研发投入合计',456.20,'CNY_million','FY2025','2025-12-31','2026-03-31',['SRC-AR-2025'],notes='占营收 9.46%')
op('F-OP-RD-CAP','rd_capitalized','研发投入资本化金额',101.18,'CNY_million','FY2025','2025-12-31','2026-03-31',['SRC-AR-2025'],notes='资本化率 22.18%，形成开发支出计入无形资产')
op('F-OP-RD-CAPRATE','rd_capitalization_rate','研发资本化率',0.2218,'ratio','FY2025','2025-12-31','2026-03-31',['SRC-AR-2025'])
op('F-OP-CASH','cash','货币资金（2026Q3）',1850.00,'CNY_million','2026Q3','2026-09-30','2026-10-31',['SRC-Q3-2026'],'MONETARYFUNDS')
op('F-OP-TFA','trading_assets','交易性金融资产',391.00,'CNY_million','2026Q3','2026-09-30','2026-10-31',['SRC-Q3-2026'])
add('F-OP-CONTRACT','contract_liability','合同负债',None,'CNY_million','2026Q3','Q3','2026-09-30','2026-10-31',['SRC-Q3-2026'],status='missing',category='operational',notes='三季报摘要未单列合同负债，年报口径 2025-12-31 为 0.41 亿元，规模不重大，不单独引用')
op('F-MKT-A','a_share_price','A 股收盘价',78.97,'CNY','2026-12-25','2026-12-25','2026-12-26',['SRC-FIN-002'],notes='当日 −7.08%')
op('F-MKT-A-MCAP','market_cap_a','A 股口径总市值',30537.38,'CNY_million','2026-12-25','2026-12-25','2026-12-26',['SRC-FIN-002'],notes='78.97 元 × 386,696,373 股')
op('F-MKT-H','h_share_price','H 股收盘价',49.92,'HKD','2026-12-24','2026-12-24','2026-12-25',['SRC-FIN-003'],notes='当日 −0.95%，创上市新低')
op('F-MKT-H-MCAP','market_cap_h','H 股口径总市值',16500.32,'CNY_million','2026-12-25','2026-12-25','2026-12-26',['SRC-FIN-003'],notes='49.92 港元 × 0.856 × 386,696,373 股')
op('F-MKT-AH','ah_premium','A/H 溢价率',0.8506,'ratio','2026-12-25','2026-12-25','2026-12-26',['SRC-FIN-002','SRC-FIN-003'],notes='A 股 78.97 元 vs H 股折人民币 42.72 元')
op('F-MKT-PE','pe_ttm','市盈率（TTM）',39.93,'x','2026-12-25','2026-12-25','2026-12-26',['SRC-FIN-002'],notes='TTM 归母 7.65 亿元（2025 年 2.63 + 2026 前三季 7.61 − 2025 前三季 2.59）')
op('F-MKT-PB','pb','市净率',3.12,'x','2026-12-25','2026-12-25','2026-12-26',['SRC-FIN-002'],notes='归母权益 97.77 亿元')
op('F-MKT-H52','high_52w','52 周最高价',263.21,'CNY','2026-12-25','2026-12-25','2026-12-26',['SRC-FIN-002'])
op('F-MKT-L52','low_52w','52 周最低价',78.60,'CNY','2026-12-25','2026-12-25','2026-12-26',['SRC-FIN-002'],notes='当前价距高点 −70.0%')
op('F-MKT-TURN','turnover','换手率',0.0809,'ratio','2026-12-25','2026-12-25','2026-12-26',['SRC-FIN-002'])

op('F-EQ-CIG','cig_holding','控股股东 CIG 开曼持股比例',0.0764,'ratio','2026-10-14','2026-08-05','2026-08-07',['SRC-CUT-2026','SRC-H-PLACE'],notes='29,542,735 股；按 2026-10 配售后总股本 386,696,373 股计算，配售前为 8.02%')
op('F-EQ-KANGLING','kangling_holding','上海康令科技（赵海波控制）持股比例',0.0114,'ratio','2026-10-14','2026-09-30','2026-10-31',['SRC-FIN-008','SRC-H-PLACE'],notes='4,395,176 股，占总股本 1.14%；与 CIG 合计 8.78%')
op('F-EQ-HKSCC','hkscc_holding','HKSCC Nominees 持股比例',0.2516,'ratio','2026-09-30','2026-09-30','2026-10-31',['SRC-FIN-008'],notes='92,661,909 股，为 H 股集中托管账户')
op('F-EQ-REAL','real_controller','实际控制人间接持股',1.00,'ratio','2026-12-26','2026-12-26','2026-12-26',['SRC-AR-2025'],notes='Gerald G Wong（黄钢，美国国籍）持有 CIG 开曼 100% 股权，通过 CIG 间接控制公司 7.64% 股份')

add('F-DIV-2025','dividend_total','2025 年度现金分红',103.20,'CNY_million','FY2025','FY','2025-12-31','2026-03-31',['SRC-FIN-006','SRC-AR-2025'],category='operational',notes='10 派 2.80 元，分红率 39.2%')
add('F-DIV-2026H','dividend_interim','2026 年中期现金分红',34.80,'CNY_million','2026H1','H1','2026-06-30','2026-08-25',['SRC-FIN-006'],category='operational',notes='10 派 0.90 元，除净日 2026-09-08')

add('F-DEAL-CASH','acquisition_consideration','受让苏州鼎芯 20% 股权对价',1520.00,'CNY_million','2026-12','point','2026-12-03','2026-12-04',['SRC-ACQ'],category='operational',notes='资金来源为 2026-10 H 股配售募资中的 15.2 亿元；交易后持股 20.5525%，不并表')
add('F-DEAL-VAL','target_valuation','标的整体估值',7600.00,'CNY_million','2026-12','point','2026-12-03','2026-12-04',['SRC-ACQ'],category='operational',notes='20% 股权作价 15.2 亿元对应 100% 估值 76 亿元，未做资产评估、协商定价')
add('F-DEAL-PRIOR','prior_valuation','一年前增资对应估值',850.00,'CNY_million','2025-12','point','2025-12-31','2026-12-04',['SRC-ACQ-REPLY'],category='operational',notes='2025-12 永鼎及外部投资者增资估值 6.5 亿元与 8.5 亿元，一年内升至 76 亿元')
add('F-DEAL-REV25','target_revenue_2025','标的 2025 年营业收入',10.70,'CNY_million','FY2025','FY','2025-12-31','2026-12-04',['SRC-ACQ-REPLY'],category='operational',notes='扣非净利润 −6,024.08 万元')
add('F-DEAL-REV26','target_revenue_2026_8m','标的 2026 年 1—8 月营业收入',48.81,'CNY_million','2026-08','YTD','2026-08-31','2026-12-21',['SRC-ACQ-REPLY'],category='operational',notes='同期扣非净利润 1,540.78 万元，刚实现盈亏平衡')
add('F-FIN-HPLACE','h_placement_net','2026-10 H 股配售募资净额',1929.80,'HKD_million','2026-10','point','2026-10-12','2026-10-15',['SRC-H-PLACE'],category='operational',notes='18,446,000 股、每股 105.16 港元，占扩大后 H 股 16.60%、总股本 4.77%')
add('F-FIN-CB','convertible_bond','2026-10 发行可转债本金',3960.00,'CNY_million','2026-10','point','2026-10-14','2026-10-15',['SRC-H-PLACE'],category='operational',notes='H 股可转换债，募资 46.354 亿港元、净额 46.055 亿港元')
add('F-FIN-HIPO','h_ipo_price','H 股 IPO 发行价',68.88,'HKD','2025-10','point','2025-10-28','2025-10-25',['SRC-H-IPO'],category='operational',notes='2025-10-28 在港交所主板上市')

add('F-IND-DC','datacom_market','全球数通光模块市场（2026E）',22800.00,'USD_million','2026E','FY','2026-04-27','2026-04-27',['SRC-IND-LC'],category='industry',notes='LightCounting 口径，2026—2030 年 CAGR 20%')
add('F-IND-TEL','telecom_market','全球电信光模块市场（2026E）',5300.00,'USD_million','2026E','FY','2026-04-27','2026-04-27',['SRC-IND-LC'],category='industry',notes='CAGR 7%')
add('F-IND-GS26','gs_market_2026','全球光模块市场（高盛 2026E）',67700.00,'USD_million','2026E','FY','2026-09-07','2026-09-07',['SRC-IND-GS'],category='industry',notes='高盛 2026/2027/2028 年 677/1,314/1,485 亿美元，较前值上调 33%/81%/115%')
add('F-IND-GS28','gs_market_2028','全球光模块市场（高盛 2028E）',148500.00,'USD_million','2028E','FY','2026-09-07','2026-09-07',['SRC-IND-GS'],category='industry')
add('F-IND-JW26','jw_market_2026','全球光模块市场（集微 2026E）',28500.00,'USD_million','2026E','FY','2026-12-14','2026-12-14',['SRC-IND-JW'],category='industry',notes='同比 +60%，800G 与 1.6T 合计 146 亿美元')
add('F-IND-16T26','shipment_16t_2026','1.6T 光模块出货量（2026E）',32.83,'million_unit','2026E','FY','2026-09-07','2026-09-07',['SRC-IND-GS'],category='industry',notes='2027 年 7,136 万只、2028 年 5,485 万只')
add('F-IND-800G26','shipment_800g_2026','800G 光模块出货量（2026E）',45.39,'million_unit','2026E','FY','2026-09-07','2026-09-07',['SRC-IND-GS'],category='industry',notes='2027 年 4,948 万只、2028 年 4,866 万只')
add('F-IND-SILICON','silicon_photonics_share','硅光在高速产品渗透率（2028E）',0.60,'ratio','2028E','FY','2026-09-27','2026-09-27',['SRC-IND-36KR'],category='industry',notes='2025 年约 6%；1.6T/3.2T 约 80%')

research = dict(company_name='上海剑桥科技股份有限公司', ticker='603083.SH', exchange='SSE', as_of_date='2026-12-26',
    financials_through='2026-09-30', delivery_mode='complete',
    limitations=['公司未披露前五名客户名称，客户集中度只能以合计占比衡量，无法逐一验证合同期限与份额变化',
                 '东方财富机构预测接口（RPT_WEB_RESPREDICT）返回空，公开可核验的卖方预测仅国泰海通 1 家（2026-12-20 目标价 130.97 元），不足以构成一致预期，报告不作一致预期口径',
                 '苏州鼎芯为非上市公司，仅有公司回复函披露的 2025 年与 2026 年 1—8 月财务数据，无审计报告与完整三表',
                 'H 股与 A 股两地上市，估值结论须分别按两地价格表述；本报告以 A 股价格为基准并同时给出 H 股口径'],
    security_class='A 股普通股', listed_at='2017-11-10', market_data_as_of='2026-12-25T15:00:00+08:00',
    currency='CNY', unit='CNY_million', accounting_standard='中国企业会计准则（CAS）')

pack = dict(schema_version='1.0.0', research=research, sources=list(SRC.values()), facts=facts,
            products=products, relationships=relationships, insider_transactions=insider_transactions,
            insider_coverage=insider_coverage, assumptions=assumptions, conflicts=conflicts,
            institution_forecasts=[], quote=quote, valuation=valuation, price_assessment=price_assessment)
json.dump(pack, open(os.path.join(BASE,'facts.json'),'w'), ensure_ascii=False, indent=1)
print('facts', len(facts), 'sources', len(SRC))
