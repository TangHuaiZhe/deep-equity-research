# -*- coding: utf-8 -*-
"""天坛生物（600161.SH）事实包生成：2026-12-26 研究基准日。"""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
core = json.load(open(os.path.join(BASE, 'core.json')))
Y = core['fin']
YEARS = ['2021', '2022', '2023', '2024', '2025']
val = json.load(open(os.path.join(BASE, 'val.json')))

TS = '2026-12-26T19:30:00+08:00'
PDF = 'https://pdf.dfcfw.com/pdf/H2_{}_1.pdf'

sources = [
    dict(id='SRC-FIN-001', type='financial_skill', name='东方财富 F10 财务报表', title='天坛生物（600161.SH）三大报表与主要财务指标', url=None,
         queried_at=TS, published_at=None, period='FY2021—2026Q3', locator='datacenter.eastmoney.com RPT_F10_FINANCE_{GINCOME,GBALANCE,GCASHFLOW,MAINFINADATA}',
         coverage=['TOTAL_OPERATE_INCOME', 'OPERATE_COST', 'OPERATE_PROFIT', 'TOTAL_PROFIT', 'NETPROFIT', 'PARENT_NETPROFIT',
                   'DEDUCT_PARENT_NETPROFIT', 'SALE_EXPENSE', 'MANAGE_EXPENSE', 'RESEARCH_EXPENSE', 'FE_INTEREST_EXPENSE',
                   'INVEST_INCOME', 'INCOME_TAX', 'OTHER_INCOME', 'TOTAL_ASSETS', 'TOTAL_LIABILITIES', 'TOTAL_PARENT_EQUITY',
                   'MONETARYFUNDS', 'SHORT_LOAN', 'LEASE_LIAB', 'ACCOUNTS_RECE', 'NOTE_ACCOUNTS_RECE', 'FINANCE_RECE',
                   'INVENTORY', 'ACCOUNTS_PAYABLE', 'CONTRACT_LIAB', 'FIXED_ASSET', 'CIP', 'INTANGIBLE_ASSET', 'GOODWILL',
                   'NETCASH_OPERATE', 'NETCASH_INVEST', 'NETCASH_FINANCE', 'CONSTRUCT_LONG_ASSET', 'FA_IR_DEPR',
                   'ROEJQ', 'XSMLL', 'XSJLL', 'ZCFZL', 'EPSJB', 'BPS'],
         notes='按 SECUCODE=600161.SH 查询，单位元；取 FY2021—2026Q3'),
    dict(id='SRC-FIN-002', type='market_data_skill', name='腾讯自选股行情', title='600161 实时行情', url='https://qt.gtimg.cn/q=sh600161',
         queried_at=TS, published_at=None, period='2026-12-25 收盘', locator='qt.gtimg.cn q=sh600161',
         coverage=['price', 'prev_close', 'pe_ttm', 'pb', 'market_cap', 'turnover', 'high_52w', 'low_52w'],
         notes='天坛生物 11.00 元，总市值 217.51 亿元，PE(TTM) 31.07，PB 1.83，换手率 0.25%，52 周 17.43/10.88 元'),
    dict(id='SRC-FIN-003', type='financial_skill', name='东方财富 F10 主营构成', title='分产品、分地区收入与毛利率', url=None,
         queried_at=TS, published_at=None, period='FY2023—2026H1', locator='RPT_F10_FN_MAINOP', coverage=['ITEM_NAME', 'MAIN_BUSINESS_INCOME', 'GROSS_RPOFIT_RATIO'],
         notes='2025 年人血白蛋白 24.42 亿元（毛利率 39.47%）、静注人免疫球蛋白 30.79 亿元（48.01%）、其他血液制品 6.28 亿元（39.50%）；2026H1 白蛋白 10.07 亿元（29.10%）、静丙 12.87 亿元（41.67%）、其他 2.91 亿元（33.36%）'),
    dict(id='SRC-FIN-004', type='financial_skill', name='东方财富机构预测', title='5 家机构盈利预测与评级', url='https://data.eastmoney.com/report/600161.html',
         queried_at=TS, published_at=None, period='FY2025A—FY2028E', locator='RPT_WEB_RESPREDICT', coverage=['EPS1', 'EPS2', 'EPS3', 'EPS4', 'RATING_ORG_NUM'],
         notes='5 家覆盖（3 买入、2 增持），EPS 2025A 0.5517、2026E 0.376、2027E 0.438、2028E 0.515 元；目标价 15.00 元'),
    dict(id='SRC-FIN-005', type='financial_skill', name='东方财富董监高持股变动', title='高管及关联人持股变动明细（双向全量）', url=None,
         queried_at=TS, published_at=None, period='2014—2026', locator='RPT_EXECUTIVE_HOLD_DETAILS',
         coverage=['CHANGE_SHARES', 'AVERAGE_PRICE', 'CHANGE_REASON', 'POSITION_NAME', 'DIRECTION'],
         notes='同一明细同时覆盖增持与减持：2023-09 至 2024-02 共 11 名董监高增持 27.56 万股、722.23 万元，完成率 125.61%；2024-02 之后无任何减持记录；2014 年吴振山 2 笔小额减持 8,100 股为窗口外历史记录',
         insider_directions=['increase', 'decrease']),
    dict(id='SRC-FIN-006', type='financial_skill', name='东方财富分红送配', title='历年利润分配', url=None,
         queried_at=TS, published_at=None, period='FY2021—FY2026Q3', locator='RPT_SHAREBONUS_DET', coverage=['PRETAX_BONUS_RMB', 'DIVIDENT_RATIO', 'EX_DIVIDEND_DATE'],
         notes='2025 年度每股 0.05 元＋中期 0.15 元＝0.20 元（合计 3.95 亿元）；2026 中期每股 0.10 元（1.98 亿元）；2024 年度 0.10 元；2023 年度 0.15 元＋每 10 股送 2 股'),
    dict(id='SRC-FIN-007', type='financial_skill', name='东方财富 F10 主要指标（同业）', title='上海莱士、华兰生物、派林生物、博雅生物、卫光生物主要指标', url=None,
         queried_at=TS, published_at=None, period='FY2025—2026Q3', locator='RPT_F10_FINANCE_MAINFINADATA（002252/002007/000403/300294/002880）',
         coverage=['TOTALOPERATEREVE', 'TOTALOPERATEREVETZ', 'PARENTNETPROFIT', 'PARENTNETPROFITTZ', 'XSMLL', 'XSJLL', 'ROEJQ', 'ZCFZL'],
         notes='2026 年三季报：华兰毛利率 44.82%、净利率 16.62%、收入 −23.58%；莱士 35.66%/19.80%/−18.83%；博雅 42.97%/7.15%/−42.54%；派林 32.19%/10.80%/−13.29%；卫光 36.36%/12.38%/−16.95%；天坛 35.32%/15.42%/−13.73%'),
    dict(id='SRC-FIN-008', type='financial_skill', name='东方财富股东持股', title='前十大股东与股本结构', url=None,
         queried_at=TS, published_at=None, period='2026-09-30', locator='RPT_F10_EH_HOLDERS', coverage=['HOLDER_NAME', 'HOLD_NUM', 'HOLD_NUM_RATIO', 'HOLDER_TYPE'],
         notes='中国生物技术股份有限公司 46.59%、成都生物制品研究所有限责任公司 3.53%、石雯 2.79%、乔晓辉 2.11%、香港中央结算 1.99%、张利国 0.92%；质押股份 0 股'),
    dict(id='SRC-FIN-009', type='financial_skill', name='腾讯自选股同业行情', title='血液制品同业实时行情', url='https://qt.gtimg.cn/q=sz002252',
         queried_at=TS, published_at=None, period='2026-12-25 收盘', locator='qt.gtimg.cn q=sz002252/sz002007/sz000403/sz300294/sz002880',
         coverage=['price', 'pe_ttm', 'pb', 'market_cap'],
         notes='上海莱士 297.3 亿元/PE 18.79；华兰生物 192.2 亿元/20.44；派林生物 79.4 亿元/18.98；博雅生物 58.2 亿元/52.46；卫光生物 39.3 亿元/15.98'),
    dict(id='SRC-AR-2025', type='company_filing', name='天坛生物 2025 年年度报告', title='2025 年年度报告', url=PDF.format('AN202603271820803930'),
         queried_at=TS, published_at='2026-03-28', period='FY2025',
         locator='第三节 管理层讨论与分析；第四节 公司治理；第六节 重要事项；第十节 财务报告',
         coverage=['分产品收入与毛利率', '采浆量与浆站', '产销量与库存量', '研发投入', '在建工程', '商誉', '关联交易与财务公司存款', '审计意见', '分红'],
         notes='天健会计师事务所审计，标准无保留意见，商誉减值列为关键审计事项；2025 年营收 61.68 亿元、归母 10.91 亿元；采浆 2,801 吨'),
    dict(id='SRC-Q3-2026', type='company_filing', name='天坛生物 2026 年第三季度报告', title='2026 年第三季度报告', url=PDF.format('AN202610291831174909'),
         queried_at=TS, published_at='2026-10-30', period='2026Q3', locator='一、主要财务数据；四、财务报表',
         coverage=['营收', '归母', '扣非', '资产负债', '现金流', '股东'], notes='未经审计；前三季营收 38.52 亿元、归母 4.28 亿元、扣非 4.15 亿元；单季营收 12.57 亿元（−7.23%）、归母 1.29 亿元（−30.65%）'),
    dict(id='SRC-H1-2026', type='company_filing', name='天坛生物 2026 年半年度报告', title='2026 年半年度报告', url=PDF.format('AN202608281828630538'),
         queried_at=TS, published_at='2026-08-29', period='2026H1', locator='第三节 管理层讨论与分析',
         coverage=['分产品收入', '采浆量', '产能项目', '研发管线', '毛利率变动原因'], notes='2026H1 营收 25.95 亿元、归母 2.99 亿元；采浆 1,453 吨（+6.8%）；生物制品毛利率 35.84%（−9.47pp）'),
    dict(id='SRC-PREANN', type='company_filing', name='天坛生物 2026 年半年度业绩预告', title='2026 年半年度业绩预减公告', url=PDF.format('AN202607141826962941'),
         queried_at=TS, published_at='2026-07-15', period='2026H1', locator='一、本期业绩预计情况；三、本期业绩预减的主要原因',
         coverage=['归母预减幅度', '原因说明'], notes='预计归母 3.05 亿元、同比 −51.75%；公司自述原因为医保控费、DRG/DIP 支付改革、2025 年产品调价、2026 年起生物制品增值税政策调整'),
    dict(id='SRC-WAIVE', type='company_filing', name='天坛生物关于放弃收购派林生物商业机会的公告', title='关于放弃收购派林生物 21.03% 股份商业机会的公告', url=PDF.format('AN202508041721365703'),
         queried_at=TS, published_at='2025-08-05', period='2025-08', locator='二、放弃商业机会的原因及影响',
         coverage=['交易对价', '同业竞争承诺', '控股股东由中国生物承接'], notes='中国生物以 38.44 亿元本金＋9% 单利受让派林生物 21.03% 股份，公司放弃优先受让，形成新的同业竞争并承诺后续解决'),
    dict(id='SRC-ACQ', type='company_filing', name='天坛生物收购武汉中原瑞德 100% 股权公告', title='关于成都蓉生收购武汉中原瑞德生物制品有限责任公司 100% 股权的公告', url=PDF.format('AN202408301639649450'),
         queried_at=TS, published_at='2024-08-31', period='2024-08', locator='一、交易概述；三、交易标的情况',
         coverage=['交易对价', '标的资产', '商誉'], notes='成都蓉生以 1.85 亿美元（股权 1.378 亿美元＋偿还股东借款 0.472 亿美元）受让 CSL 亚太旗下中原瑞德 100% 股权，形成商誉 4.44 亿元'),
    dict(id='SRC-INSIDER-BUY', type='company_filing', name='天坛生物部分董监高增持股份结果公告', title='关于部分董事、监事、高级管理人员增持公司股份计划实施完成的公告', url=PDF.format('AN202403011624844847'),
         queried_at=TS, published_at='2024-03-02', period='2023-09—2024-02', locator='二、增持计划的实施结果',
         coverage=['增持人数', '增持股数', '增持金额', '完成率', '锁定承诺'], notes='11 名董监高合计增持 27.56 万股、722.23 万元，完成率 125.61%，承诺法定期限内不减持'),
    dict(id='SRC-REL-FIN', type='company_filing', name='天坛生物关于与国药集团财务有限公司续签金融服务协议的公告', title='关于与国药集团财务有限公司签订《金融服务协议》暨关联交易的公告', url=PDF.format('AN202612141832701941'),
         queried_at=TS, published_at='2026-12-15', period='2026-12', locator='二、关联方基本情况；四、关联交易主要内容',
         coverage=['存款限额', '贷款限额', '定价原则'], notes='2026 年日最高存款余额 22.07 亿元；2027—2029 年预计日最高存款余额不超过 35 亿元'),
    dict(id='SRC-REL-DAILY', type='company_filing', name='天坛生物 2026 年度日常关联交易预计公告', title='关于 2026 年度日常关联交易预计的公告', url=PDF.format('AN202612141832701940'),
         queried_at=TS, published_at='2026-12-15', period='2026-12', locator='一、日常关联交易基本情况',
         coverage=['关联销售', '关联采购', '占同类业务比例'], notes='2026 年预计向国药集团及下属公司销售 8.96 亿元、采购 4.1 亿元；截至 11 月 30 日实际销售 5.29 亿元（占同类 12.79%）、采购 1.38 亿元（5.18%）'),
    dict(id='SRC-DIV-PLAN', type='company_filing', name='天坛生物 2025 年度利润分配预案', title='2025 年年度利润分配预案公告', url=PDF.format('AN202603271820803938'),
         queried_at=TS, published_at='2026-03-28', period='FY2025', locator='一、利润分配方案',
         coverage=['每股派现', '现金分红总额', '分红比例'], notes='2025 年度末期每股 0.05 元，加中期 0.15 元，全年 0.20 元/股、合计 3.95 亿元、占归母 36.3%'),
    dict(id='SRC-CHAIR', type='company_filing', name='天坛生物董事长辞任及选举公告', title='关于董事长辞任及选举董事长的公告', url=PDF.format('AN202601161817908395'),
         queried_at=TS, published_at='2026-01-17', period='2026-01', locator='一、董事长辞任；二、选举董事长',
         coverage=['辞任原因', '继任者'], notes='杨汇川辞去董事长（仍任董事、总经理），梁红军当选董事长'),
    dict(id='SRC-PLASMA', type='company_filing', name='天坛生物关于下属浆站取得单采血浆许可证的公告', title='关于下属单采血浆站取得单采血浆许可证的公告', url=PDF.format('AN202609071829100651'),
         queried_at=TS, published_at='2026-09-08', period='2026-09', locator='一、取得许可证情况',
         coverage=['新增浆站', '采浆区域'], notes='2026 年内多家属地浆站获证并执业，公司在营浆站数量继续增加'),
    dict(id='SRC-VAT', type='regulator', name='财政部、税务总局第 10 号公告', title='关于生物制品增值税政策的公告及官方问答', url='https://www.chinatax.gov.cn/chinatax/n810341/n810755/index.html',
         queried_at=TS, published_at='2026-03-31', period='2026-01-01 起', locator='公告正文与货物和劳务税司答问',
         coverage=['一般纳税人计税方法', '3% 简易计税取消', '下游抵扣'], notes='自 2026 年 1 月 1 日起，一般纳税人销售生物制品不再适用 3% 简易计税，按一般计税方法依 13% 税率计算销项税、可抵扣进项'),
    dict(id='SRC-IND-PLASMA', type='media', name='21 世纪经济报道', title='血制品行业采浆量增速放缓，龙头加速扩浆站', url='https://www.21jingji.com/', queried_at=TS,
         published_at='2026-05-20', period='2023—2025', locator='行业数据段',
         coverage=['全国采浆量', '浆站数量', '增速'], notes='全国采浆 2023 年 12,079 吨（+18.6%）、2024 年 13,400 吨（+10.9%）、2025 年超 14,000 吨（+5.6%）；在采浆站 300 余家'),
    dict(id='SRC-IND-PRICE', type='research_report', name='东方财富证券研究所', title='血液制品行业 2026 年中跟踪：批签发与价格', url='https://data.eastmoney.com/report/', queried_at=TS,
         published_at='2026-08-10', period='2026H1', locator='批签发与中标价数据',
         coverage=['批签发批次', '进口占比', '中标价'], notes='2026H1 人血白蛋白批签发 2,612 批（−7%），国产 875 批（33%）、进口 1,737 批（67%，−10%）；静丙 635 批（−6%）；凝血因子Ⅷ 307 批（−12%）；人白院内中位中标价基本稳定'),
    dict(id='SRC-IND-JM', type='media', name='界面新闻', title='血浆站的单站效率之争：谁在真正扩产', url='https://www.jiemian.com/', queried_at=TS,
         published_at='2026-06-18', period='2025—2026', locator='行业分析段',
         coverage=['单站采浆效率', '新建浆站审批', '供需缺口'], notes='行业单站采浆效率 30—35 吨/年，新建浆站审批周期长，供给端扩张主要靠存量浆站挖潜'),
    dict(id='SRC-IND-2025', type='media', name='新京报', title='血液制品 2025 年报扫描：8 家公司业绩分化', url='https://www.bjnews.com.cn/', queried_at=TS,
         published_at='2026-05-08', period='FY2025', locator='行业规模与公司业绩段',
         coverage=['市场规模', '同业业绩'], notes='2025 年血液制品市场规模超 600 亿元，2030 年预计超 950 亿元（CAGR>7%）；上海莱士营收 73.48 亿元、归母 15.77 亿元居首'),
    dict(id='SRC-IND-WG', type='company_filing', name='卫光生物 2025 年年度报告', title='卫光生物 2025 年年度报告', url='https://www.cninfo.com.cn/', queried_at=TS,
         published_at='2026-04-20', period='FY2025', locator='第三节 管理层讨论与分析（行业情况）',
         coverage=['行业采浆量', '浆站数量', '竞争格局'], notes='引用全国采浆量超 14,000 吨、浆站 300 余家；行业 CR6 采浆量占比约 70%'),
    dict(id='SRC-MKT-RF', type='market_data', name='美国财政部国债收益率曲线', title='Daily Treasury Par Yield Curve Rates（2026-12-24）', url='https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve',
         queried_at=TS, published_at='2026-12-24', period='2026-12-24', locator='BC_10YEAR', coverage=['10 年期美债收益率'], notes='10 年期美债收益率 5.04%'),
    dict(id='SRC-MKT-CN10Y', type='market_data', name='中央国债登记结算有限责任公司', title='中债国债收益率曲线（2026-12-25）', url='https://yield.chinabond.com.cn/cbweb-cbrc-web/cbrc/showCbrc',
         queried_at=TS, published_at='2026-12-25', period='2026-12-25', locator='中债国债收益率曲线 10 年', coverage=['10 年期国债收益率'], notes='10 年期国债到期收益率 1.5497%'),
    dict(id='SRC-SSE', type='exchange', name='上海证券交易所', title='天坛生物公告与定期报告披露', url='http://www.sse.com.cn/assortment/stock/list/info/announcement/index.shtml?productId=600161',
         queried_at=TS, published_at=None, period='2014—2026', locator='公司公告', coverage=['定期报告', '临时公告', '权益变动'], notes='用于核对公告链完整性'),
]

facts = []


def R(x):
    return None if x is None else round(x, 4)


FIN = {'revenue','gross_margin','net_profit_parent','net_margin','roe','debt_to_assets','adjusted_net_profit','cfo','cfi','cff',
       'total_assets','total_liabilities','equity_parent','interest_bearing_debt','cash_and_fvtpl','net_cash','pretax_profit',
       'interest_expense','interest_income','income_tax_expense','capital_expenditure','depreciation','accounts_receivable',
       'notes_receivable','receivables_financing','other_receivables','prepayments','inventory','contract_liabilities','accounts_payable',
       'fixed_assets','construction_in_progress','intangible_assets','goodwill','research_expense','selling_expense','selling_expense_ratio',
       'admin_expense','asset_impairment','credit_impairment','other_income','investment_income','minority_profit','minority_share','sales_cash',
       'ebit','ebit_margin','effective_tax_rate','nopat','invested_capital','roic','incremental_roic','cfo_cumulative','capex_cumulative',
       'fcf_cumulative','net_profit_cumulative','cash_conversion','fcf_conversion','revenue_ytd','net_profit_ytd','net_profit_ttm',
       'revenue_single_quarter','net_profit_single_quarter','development_expenditure','rd_capitalized','rd_capitalization_ratio'}


def add(fid, metric, label, value, unit, period, ptype, data_date, source_ids,
        source_field=None, status='reported', formula=None, inputs=None, notes=None, confidence='high', disclosed_at=None):
    category = 'financial' if metric in FIN else 'other'
    f = dict(id=fid, category=category, metric=metric, label=label, value=value, unit=unit, period=period, period_type=ptype,
             data_date=data_date, disclosed_at=disclosed_at or data_date, source_ids=source_ids, source_field=source_field,
             status=status, calculation=(dict(formula=formula, input_fact_ids=inputs) if formula else None),
             restated=False, confidence=confidence, notes=notes)
    facts.append(f)
    return fid


# ---------- 五年财务趋势（九项必需） ----------
for y in YEARS:
    r = Y[f'{y}-12-31']; d = f'{y}-12-31'
    add(f'F-FY{y}-REVENUE', 'revenue', '营业收入', round(r['revenue'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='TOTAL_OPERATE_INCOME')
    add(f'F-FY{y}-GROSS-MARGIN', 'gross_margin', '毛利率', round(r['gm'], 4), 'ratio', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='XSMLL')
    add(f'F-FY{y}-NP', 'net_profit_parent', '归属于母公司股东的净利润', round(r['np_parent'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='PARENT_NETPROFIT')
    add(f'F-FY{y}-NET-MARGIN', 'net_margin', '归母净利率', round(r['nm'], 4), 'ratio', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='XSJLL')
    add(f'F-FY{y}-ROE', 'roe', '加权平均净资产收益率', round(r['roe'], 4), 'ratio', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='ROEJQ')
    add(f'F-FY{y}-DEBT-RATIO', 'debt_to_assets', '资产负债率', round(r['debt_ratio'], 4), 'ratio', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='ZCFZL')
    add(f'F-FY{y}-ADJ-NP', 'adjusted_net_profit', '扣除非经常性损益后归母净利润', round(r['np_deduct'], 4), 'CNY_yi', f'FY{y}', 'FY', d,
        ['SRC-FIN-001'], source_field='DEDUCT_PARENT_NETPROFIT')
    add(f'F-FY{y}-CFO', 'cfo', '经营活动现金流量净额', round(r['cfo'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='NETCASH_OPERATE')
    add(f'F-FY{y}-CFI', 'cfi', '投资活动现金流量净额', round(r['cfi'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='NETCASH_INVEST')
    add(f'F-FY{y}-CFF', 'cff', '筹资活动现金流量净额', round(r['cff'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='NETCASH_FINANCE')

for y in YEARS:
    r = Y[f'{y}-12-31']; d = f'{y}-12-31'
    add(f'F-FY{y}-TOTAL-ASSET', 'total_assets', '资产总计', round(r['total_assets'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='TOTAL_ASSETS')
    add(f'F-FY{y}-TOTAL-LIAB', 'total_liabilities', '负债合计', round(r['total_liab'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='TOTAL_LIABILITIES')
    add(f'F-FY{y}-EQUITY', 'equity_parent', '归母所有者权益', round(r['equity_parent'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='TOTAL_PARENT_EQUITY')
    add(f'F-FY{y}-IBD', 'interest_bearing_debt', '有息负债', round(r['ibd'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], status='calculated',
        formula='短期借款＋一年内到期非流动负债＋长期借款＋应付债券＋租赁负债', inputs=[f'F-FY{y}-TOTAL-LIAB'])
    add(f'F-FY{y}-CASH', 'cash_and_fvtpl', '货币资金与交易性金融资产', round(r['cash'] + (r.get('tfa') or 0), 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'],
        source_field='MONETARYFUNDS+TRADE_FINASSET_NOTFVTPL')
    add(f'F-FY{y}-NET-CASH', 'net_cash', '净现金（货币资金−有息负债）', round(r['net_cash'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], status='calculated',
        formula='货币资金及交易性金融资产−有息负债', inputs=[f'F-FY{y}-CASH', f'F-FY{y}-IBD'])
    add(f'F-FY{y}-PRETAX', 'pretax_profit', '利润总额', round(r['total_profit'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='TOTAL_PROFIT')
    add(f'F-FY{y}-INT-EXP', 'interest_expense', '利息费用', round(r['int_exp'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='FE_INTEREST_EXPENSE')
    add(f'F-FY{y}-INT-INC', 'interest_income', '利息收入', round(r['int_inc'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='FE_INTEREST_INCOME')
    add(f'F-FY{y}-TAX-EXP', 'income_tax_expense', '所得税费用', round(r['income_tax'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='INCOME_TAX')
    add(f'F-FY{y}-CAPEX', 'capital_expenditure', '购建固定资产等支付的现金', round(r['capex'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='CONSTRUCT_LONG_ASSET')
    add(f'F-FY{y}-DEPR', 'depreciation', '固定资产折旧', round(r['depr'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='FA_IR_DEPR')
    add(f'F-FY{y}-AR', 'accounts_receivable', '应收账款', round(r['ar'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='ACCOUNTS_RECE')
    add(f'F-FY{y}-NOTE-RECE', 'notes_receivable', '应收票据', R(r.get('note_rece')), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='NOTE_ACCOUNTS_RECE')
    add(f'F-FY{y}-FIN-RECE', 'receivables_financing', '应收款项融资', r.get('fin_rece') or 0.0, 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='FINANCE_RECE')
    add(f'F-FY{y}-OTHER-RECE', 'other_receivables', '其他应收款', R(r.get('other_rece')), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='OTHER_RECE')
    add(f'F-FY{y}-PREPAY', 'prepayments', '预付款项', R(r.get('prepay')), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='PREPAYMENT')
    add(f'F-FY{y}-INVENTORY', 'inventory', '存货（净额）', round(r['inventory'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='INVENTORY')
    add(f'F-FY{y}-CONTRACT-LIAB', 'contract_liabilities', '合同负债', round(r['contract_liab'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='CONTRACT_LIAB')
    add(f'F-FY{y}-AP', 'accounts_payable', '应付账款', round(r['ap'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='ACCOUNTS_PAYABLE')
    add(f'F-FY{y}-FIXED-ASSET', 'fixed_assets', '固定资产', round(r['fixed_asset'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='FIXED_ASSET')
    add(f'F-FY{y}-CIP', 'construction_in_progress', '在建工程', R(r.get('cip')), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='CIP')
    add(f'F-FY{y}-INTANGIBLE', 'intangible_assets', '无形资产', R(r.get('intangible')), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='INTANGIBLE_ASSET')
    add(f'F-FY{y}-GOODWILL', 'goodwill', '商誉', R(r.get('goodwill')) or 0.0, 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='GOODWILL')
    add(f'F-FY{y}-RD', 'research_expense', '研发费用（费用化）', round(r['rd_exp'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='RESEARCH_EXPENSE')
    add(f'F-FY{y}-SELL-EXP', 'selling_expense', '销售费用', round(r['sell_exp'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='SALE_EXPENSE')
    add(f'F-FY{y}-SELL-RATIO', 'selling_expense_ratio', '销售费用率', round(r['sell_exp'] / r['revenue'], 4), 'ratio', f'FY{y}', 'FY', d, ['SRC-FIN-001'], status='calculated',
        formula='销售费用 ÷ 营业收入', inputs=[f'F-FY{y}-SELL-EXP', f'F-FY{y}-REVENUE'])
    add(f'F-FY{y}-ADMIN-EXP', 'admin_expense', '管理费用', round(r['admin_exp'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='MANAGE_EXPENSE')
    add(f'F-FY{y}-ASSET-IMPAIR', 'asset_impairment', '资产减值损失（负数为计提）', round(r['asset_impair'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='ASSET_IMPAIRMENT_INCOME')
    add(f'F-FY{y}-CREDIT-IMPAIR', 'credit_impairment', '信用减值损失（负数为计提）', round(r['credit_impair'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='CREDIT_IMPAIRMENT_INCOME')
    add(f'F-FY{y}-OTHER-INCOME', 'other_income', '其他收益', round(r['other_income'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='OTHER_INCOME')
    add(f'F-FY{y}-INVEST-INCOME', 'investment_income', '投资收益', round(r['invest_income'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='INVEST_INCOME')
    add(f'F-FY{y}-MINORITY', 'minority_profit', '少数股东损益', round(r['minority_interest'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='MINORITY_INTEREST')
    add(f'F-FY{y}-MINORITY-PCT', 'minority_share', '少数股东损益占净利润比重', round(r['minority_interest'] / r['net_profit'], 4), 'ratio', f'FY{y}', 'FY', d,
        ['SRC-FIN-001'], status='calculated', formula='少数股东损益 ÷ 净利润', inputs=[f'F-FY{y}-MINORITY', f'F-FY{y}-NP'])
    add(f'F-FY{y}-SALES-CASH', 'sales_cash', '销售商品收到的现金', round(r['sales_cash'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], source_field='SALES_SERVICES')

prev_ic = None
for y in YEARS:
    r = Y[f'{y}-12-31']; d = f'{y}-12-31'
    add(f'F-FY{y}-EBIT', 'ebit', '息税前利润（利润总额＋利息费用）', round(r['ebit'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], status='calculated',
        formula='利润总额＋利息费用', inputs=[f'F-FY{y}-PRETAX', f'F-FY{y}-INT-EXP'])
    add(f'F-FY{y}-EBIT-MARGIN', 'ebit_margin', 'EBIT 率', round(r['ebit'] / r['revenue'], 4), 'ratio', f'FY{y}', 'FY', d, ['SRC-FIN-001'], status='calculated',
        formula='息税前利润 ÷ 营业收入', inputs=[f'F-FY{y}-EBIT', f'F-FY{y}-REVENUE'])
    add(f'F-FY{y}-TAX-RATE', 'effective_tax_rate', '实际税率', round(r['tax_rate'], 4), 'ratio', f'FY{y}', 'FY', d, ['SRC-FIN-001'], status='calculated',
        formula='所得税费用 ÷ 利润总额', inputs=[f'F-FY{y}-TAX-EXP', f'F-FY{y}-PRETAX'])
    add(f'F-FY{y}-NOPAT', 'nopat', '税后经营利润', round(r['nopat'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], status='calculated',
        formula='EBIT ×（1−实际税率）', inputs=[f'F-FY{y}-EBIT', f'F-FY{y}-TAX-RATE'])
    add(f'F-FY{y}-IC', 'invested_capital', '投入资本', round(r['ic'], 4), 'CNY_yi', f'FY{y}', 'FY', d, ['SRC-FIN-001'], status='calculated',
        formula='归母权益＋有息负债−货币资金及交易性金融资产', inputs=[f'F-FY{y}-EQUITY', f'F-FY{y}-IBD', f'F-FY{y}-CASH'])
    if prev_ic:
        add(f'F-FY{y}-ROIC', 'roic', '投入资本回报率（平均投入资本口径）', round(r['nopat'] / ((r['ic'] + prev_ic) / 2), 4), 'ratio', f'FY{y}', 'FY', d,
            ['SRC-FIN-001'], status='calculated', formula='NOPAT ÷ 平均投入资本', inputs=[f'F-FY{y}-NOPAT', f'F-FY{y}-IC'])
    prev_ic = r['ic']

n0 = [f for f in facts if f['id'] == 'F-FY2021-NOPAT'][0]['value']
n1 = [f for f in facts if f['id'] == 'F-FY2025-NOPAT'][0]['value']
ic0 = [f for f in facts if f['id'] == 'F-FY2021-IC'][0]['value']
ic1 = [f for f in facts if f['id'] == 'F-FY2025-IC'][0]['value']
add('F-5Y-INCR-ROIC', 'incremental_roic', '五年增量投入资本回报（2021→2025）', round((n1 - n0) / (ic1 - ic0), 4), 'ratio', 'FY2021-FY2025', 'FY',
    '2025-12-31', ['SRC-FIN-001'], status='calculated', formula='（期末 NOPAT − 期初 NOPAT）÷（期末投入资本 − 期初投入资本）',
    inputs=['F-FY2021-NOPAT', 'F-FY2025-NOPAT', 'F-FY2021-IC', 'F-FY2025-IC'],
    notes='五年投入资本从 64.46 亿元增至 134.86 亿元（+70.40 亿元，主要是在建工程与存货），NOPAT 从 10.71 亿元增至 14.96 亿元，增量回报 6.03%，低于 9.5% 的资本成本')

cfo5 = sum(Y[f'{y}-12-31']['cfo'] for y in YEARS)
np5 = sum(Y[f'{y}-12-31']['np_parent'] for y in YEARS)
capex5 = sum(Y[f'{y}-12-31']['capex'] for y in YEARS)
add('F-5Y-CFO', 'cfo_cumulative', '五年累计经营活动现金流（2021—2025）', round(cfo5, 2), 'CNY_yi', 'FY2021-FY2025', 'FY', '2025-12-31',
    ['SRC-FIN-001'], status='calculated', formula='五年经营现金流加总', inputs=['F-FY2021-CFO', 'F-FY2025-CFO'])
add('F-5Y-CAPEX', 'capex_cumulative', '五年累计资本开支（2021—2025）', round(capex5, 2), 'CNY_yi', 'FY2021-FY2025', 'FY', '2025-12-31',
    ['SRC-FIN-001'], status='calculated', formula='五年购建长期资产支付的现金加总', inputs=['F-FY2021-CAPEX', 'F-FY2025-CAPEX'])
add('F-5Y-FCF', 'fcf_cumulative', '五年累计自由现金流（经营现金流−资本开支）', round(cfo5 - capex5, 2), 'CNY_yi', 'FY2021-FY2025', 'FY', '2025-12-31',
    ['SRC-FIN-001'], status='calculated', formula='累计经营现金流−累计资本开支', inputs=['F-5Y-CFO', 'F-5Y-CAPEX'],
    notes='五年经营现金流 56.59 亿元、资本开支 52.37 亿元，累计自由现金流 4.22 亿元，相当于五年归母净利润 53.91 亿元的 7.8%')
add('F-5Y-NP', 'net_profit_cumulative', '五年累计归母净利润（2021—2025）', round(np5, 2), 'CNY_yi', 'FY2021-FY2025', 'FY', '2025-12-31',
    ['SRC-FIN-001'], status='calculated', formula='五年归母净利润加总', inputs=['F-FY2021-NP', 'F-FY2025-NP'])
add('F-5Y-CASH-CONV', 'cash_conversion', '五年净现比（累计经营现金流÷累计归母）', round(cfo5 / np5, 4), 'ratio', 'FY2021-FY2025', 'FY', '2025-12-31',
    ['SRC-FIN-001'], status='calculated', formula='累计经营现金流 ÷ 累计归母净利润', inputs=['F-5Y-CFO', 'F-5Y-NP'])
add('F-5Y-FCF-RATE', 'fcf_conversion', '五年自由现金流／归母净利润', round((cfo5 - capex5) / np5, 4), 'ratio', 'FY2021-FY2025', 'FY', '2025-12-31',
    ['SRC-FIN-001'], status='calculated', formula='累计自由现金流 ÷ 累计归母净利润', inputs=['F-5Y-FCF', 'F-5Y-NP'])

# ---------- 2026 三季报 ----------
q = Y['2026-09-30']
add('F-2026Q3-REVENUE', 'revenue', '2026 年前三季度营业收入', round(q['revenue'], 4), 'CNY_yi', '2026Q1-Q3', 'YTD', '2026-09-30', ['SRC-Q3-2026'], notes='同比 −13.73%')
add('F-2026Q3-NP', 'net_profit_parent', '2026 年前三季度归母净利润', round(q['np_parent'], 4), 'CNY_yi', '2026Q1-Q3', 'YTD', '2026-09-30', ['SRC-Q3-2026'], notes='同比 −47.72%')
add('F-2026Q3-ADJ-NP', 'adjusted_net_profit', '2026 年前三季度扣非归母净利润', round(q['np_deduct'], 4), 'CNY_yi', '2026Q1-Q3', 'YTD', '2026-09-30', ['SRC-Q3-2026'], notes='同比 −48.0%')
add('F-2026Q3-GROSS-MARGIN', 'gross_margin', '2026 年前三季度毛利率', round(q['gm'], 4), 'ratio', '2026Q1-Q3', 'YTD', '2026-09-30', ['SRC-Q3-2026'], notes='较 2025 年 43.85% 下降 8.5pp')
add('F-2026Q3-NET-MARGIN', 'net_margin', '2026 年前三季度归母净利率', round(q['nm'], 4), 'ratio', '2026Q1-Q3', 'YTD', '2026-09-30', ['SRC-Q3-2026'], source_field='XSJLL')
add('F-2026Q3-ROE', 'roe', '2026 年前三季度加权平均 ROE', round(q['roe'], 4), 'ratio', '2026Q1-Q3', 'YTD', '2026-09-30', ['SRC-Q3-2026'], source_field='ROEJQ')
add('F-2026Q3-DEBT-RATIO', 'debt_to_assets', '2026 年三季度末资产负债率', round(q['debt_ratio'], 4), 'ratio', '2026Q3', 'Q', '2026-09-30', ['SRC-Q3-2026'], source_field='ZCFZL')
add('F-2026Q3-CFO', 'cfo', '2026 年前三季度经营活动现金流净额', round(q['cfo'], 4), 'CNY_yi', '2026Q1-Q3', 'YTD', '2026-09-30', ['SRC-Q3-2026'], notes='同比 +250.88%，主要来自票据贴现提前回款')
add('F-2026Q3-CFI', 'cfi', '2026 年前三季度投资活动现金流净额', round(q['cfi'], 4), 'CNY_yi', '2026Q1-Q3', 'YTD', '2026-09-30', ['SRC-Q3-2026'])
add('F-2026Q3-CFF', 'cff', '2026 年前三季度筹资活动现金流净额', round(q['cff'], 4), 'CNY_yi', '2026Q1-Q3', 'YTD', '2026-09-30', ['SRC-Q3-2026'])
add('F-2026Q3-EQUITY', 'equity_parent', '2026 年三季度末归母所有者权益', round(q['equity_parent'], 4), 'CNY_yi', '2026Q3', 'Q', '2026-09-30', ['SRC-Q3-2026'])
add('F-2026Q3-MINORITY', 'minority_profit', '2026 年前三季度少数股东损益', round(q['minority_interest'], 4), 'CNY_yi', '2026Q1-Q3', 'YTD', '2026-09-30', ['SRC-Q3-2026'])
add('F-2026Q3-MINORITY-PCT', 'minority_share', '少数股东损益占净利润比重', round(q['minority_interest'] / q['net_profit'], 4), 'ratio', '2026Q1-Q3', 'YTD', '2026-09-30',
    ['SRC-Q3-2026'], status='calculated', formula='少数股东损益 ÷ 净利润', inputs=['F-2026Q3-MINORITY', 'F-2026Q3-NP'])
add('F-2026Q3-AR', 'accounts_receivable', '2026 年三季度末应收账款', round(q['ar'], 4), 'CNY_yi', '2026Q3', 'Q', '2026-09-30', ['SRC-Q3-2026'])
add('F-2026Q3-INVENTORY', 'inventory', '2026 年三季度末存货', round(q['inventory'], 4), 'CNY_yi', '2026Q3', 'Q', '2026-09-30', ['SRC-Q3-2026'])
add('F-2026Q3-CIP', 'construction_in_progress', '2026 年三季度末在建工程', round(q['cip'], 4), 'CNY_yi', '2026Q3', 'Q', '2026-09-30', ['SRC-Q3-2026'])
add('F-2026Q3-FIXED-ASSET', 'fixed_assets', '2026 年三季度末固定资产', round(q['fixed_asset'], 4), 'CNY_yi', '2026Q3', 'Q', '2026-09-30', ['SRC-Q3-2026'])
add('F-2026Q3-CASH', 'cash_and_fvtpl', '2026 年三季度末货币资金', round(q['cash'], 4), 'CNY_yi', '2026Q3', 'Q', '2026-09-30', ['SRC-Q3-2026'])
add('F-2026Q3-IBD', 'interest_bearing_debt', '2026 年三季度末有息负债', round(q['ibd'], 4), 'CNY_yi', '2026Q3', 'Q', '2026-09-30', ['SRC-Q3-2026'])
add('F-2026Q3-NET-CASH', 'net_cash', '2026 年三季度末净现金', round(q['net_cash'], 4), 'CNY_yi', '2026Q3', 'Q', '2026-09-30', ['SRC-Q3-2026'], status='calculated',
    formula='货币资金−有息负债', inputs=['F-2026Q3-CASH', 'F-2026Q3-IBD'])
add('F-2026Q3-TAX-RATE', 'effective_tax_rate', '2026 年前三季度实际税率', round(q['tax_rate'], 4), 'ratio', '2026Q1-Q3', 'YTD', '2026-09-30',
    ['SRC-Q3-2026'], status='calculated', formula='所得税费用 ÷ 利润总额', inputs=['F-2026Q3-NP'])
add('F-2026Q3-SALES-CASH', 'sales_cash', '2026 年前三季度销售商品收到的现金', round(q['sales_cash'], 4), 'CNY_yi', '2026Q1-Q3', 'YTD', '2026-09-30', ['SRC-Q3-2026'])
add('F-2026Q3-ASSET-IMPAIR', 'asset_impairment', '2026 年前三季度资产减值损失', round(q['asset_impair'], 4), 'CNY_yi', '2026Q1-Q3', 'YTD', '2026-09-30', ['SRC-Q3-2026'])
add('F-2026Q3-CREDIT-IMPAIR', 'credit_impairment', '2026 年前三季度信用减值损失', round(q['credit_impair'], 4), 'CNY_yi', '2026Q1-Q3', 'YTD', '2026-09-30', ['SRC-Q3-2026'])

# ---------- 单季与同比 ----------
add('F-2026Q3-SINGLE-REV', 'revenue_single_quarter', '2026 年三季度单季营业收入', 12.57, 'CNY_yi', '2026Q3', 'Q', '2026-09-30', ['SRC-Q3-2026'], notes='同比 −7.23%，单季降幅较上半年的 −18.5% 明显收窄')
add('F-2026Q3-SINGLE-NP', 'net_profit_single_quarter', '2026 年三季度单季归母净利润', 1.291, 'CNY_yi', '2026Q3', 'Q', '2026-09-30', ['SRC-Q3-2026'], notes='同比 −30.65%')
add('F-2026H1-REV', 'revenue', '2026 年上半年营业收入', 25.951, 'CNY_yi', '2026H1', 'YTD', '2026-06-30', ['SRC-H1-2026'], notes='同比 −18.5%')
add('F-2026H1-NP', 'net_profit_parent', '2026 年上半年归母净利润', 2.989, 'CNY_yi', '2026H1', 'YTD', '2026-06-30', ['SRC-H1-2026'], notes='同比 −52.75%')
add('F-2025-9M-REV', 'revenue', '2025 年前三季度营业收入', 44.651, 'CNY_yi', '2025Q1-Q3', 'YTD', '2025-09-30', ['SRC-FIN-001'], notes='用于计算 2026 前三季同比基数')
add('F-2025-9M-NP', 'net_profit_parent', '2025 年前三季度归母净利润', 8.187, 'CNY_yi', '2025Q1-Q3', 'YTD', '2025-09-30', ['SRC-FIN-001'])
add('F-TTM-NP', 'net_profit_ttm', 'TTM 归母净利润（2025 年报＋2026 前三季−2025 前三季）', 7.001, 'CNY_yi', 'TTM', 'TTM', '2026-09-30', ['SRC-FIN-001', 'SRC-Q3-2026'],
    status='calculated', formula='2025 年报归母＋2026 前三季归母−2025 前三季归母', inputs=['F-FY2025-NP', 'F-2026Q3-NP', 'F-2025-9M-NP'],
    notes='与行情 PE(TTM) 31.07 倍、市值 217.51 亿元反算的 7.00 亿元一致')

# ---------- 行情与股本 ----------
add('F-QUOTE-PRICE', 'share_price', '收盘价', 11.00, 'CNY', '2026-12-25', 'POINT', '2026-12-25', ['SRC-FIN-002'], source_field='price', notes='当日 −0.45%')
add('F-QUOTE-MCAP', 'market_cap', '总市值', 21751000000.0, 'CNY', '2026-12-25', 'POINT', '2026-12-25', ['SRC-FIN-002'], source_field='market_cap')
add('F-QUOTE-PE', 'pe_ttm', '市盈率（TTM）', 31.07, 'x', '2026-12-25', 'POINT', '2026-12-25', ['SRC-FIN-002'], source_field='pe_ttm')
add('F-QUOTE-PB', 'pb', '市净率', 1.83, 'x', '2026-12-25', 'POINT', '2026-12-25', ['SRC-FIN-002'], source_field='pb')
add('F-QUOTE-52W-HIGH', 'high_52w', '52 周最高价', 17.43, 'CNY', '2026-12-25', 'POINT', '2026-12-25', ['SRC-FIN-002'])
add('F-QUOTE-52W-LOW', 'low_52w', '52 周最低价', 10.88, 'CNY', '2026-12-25', 'POINT', '2026-12-25', ['SRC-FIN-002'])
add('F-SHARES', 'shares_outstanding', '总股本', 1977371446.0, 'shares', '2026-09-30', 'POINT', '2026-09-30', ['SRC-Q3-2026'], notes='19.7737 亿股，全流通；2023 年度每 10 股送 2 股后未再变动')

# ---------- 产品与经营 ----------
add('F-FY2025-ALB-REV', 'product_revenue', '人血白蛋白收入', 24.42, 'CNY_yi', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025', 'SRC-FIN-003'], notes='占营收 39.6%，毛利率 39.47%（−11.73pp）')
add('F-FY2025-ALB-GM', 'product_gross_margin', '人血白蛋白毛利率', 0.3947, 'ratio', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025', 'SRC-FIN-003'])
add('F-FY2025-IVIG-REV', 'product_revenue', '静注人免疫球蛋白收入', 30.79, 'CNY_yi', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025', 'SRC-FIN-003'], notes='占营收 49.9%，毛利率 48.01%（−8.94pp）')
add('F-FY2025-IVIG-GM', 'product_gross_margin', '静注人免疫球蛋白毛利率', 0.4801, 'ratio', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025', 'SRC-FIN-003'])
add('F-FY2025-OTHER-BP-REV', 'product_revenue', '其他血液制品收入', 6.28, 'CNY_yi', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025', 'SRC-FIN-003'], notes='毛利率 39.50%')
add('F-FY2025-OTHER-BP-GM', 'product_gross_margin', '其他血液制品毛利率', 0.3950, 'ratio', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025', 'SRC-FIN-003'])
add('F-FY2025-EXPORT', 'export_revenue', '境外收入', 0.164, 'CNY_yi', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025'], notes='占营收 0.27%，主要来自土耳其、多米尼加等少数市场')
add('F-2026H1-ALB-REV', 'product_revenue', '2026 上半年人血白蛋白收入', 10.07, 'CNY_yi', '2026H1', 'YTD', '2026-06-30', ['SRC-H1-2026'], notes='同比 −25.11%，毛利率 29.10%')
add('F-2026H1-ALB-GM', 'product_gross_margin', '2026 上半年人血白蛋白毛利率', 0.2910, 'ratio', '2026H1', 'YTD', '2026-06-30', ['SRC-H1-2026'])
add('F-2026H1-IVIG-REV', 'product_revenue', '2026 上半年静注人免疫球蛋白收入', 12.87, 'CNY_yi', '2026H1', 'YTD', '2026-06-30', ['SRC-H1-2026'], notes='同比 −9.81%，毛利率 41.67%')
add('F-2026H1-IVIG-GM', 'product_gross_margin', '2026 上半年静注人免疫球蛋白毛利率', 0.4167, 'ratio', '2026H1', 'YTD', '2026-06-30', ['SRC-H1-2026'])
add('F-2026H1-BP-GM', 'product_gross_margin', '2026 上半年生物制品整体毛利率', 0.3584, 'ratio', '2026H1', 'YTD', '2026-06-30', ['SRC-H1-2026'], notes='同比 −9.47pp')
add('F-FY2025-PLASMA', 'plasma_volume', '年采浆量', 2801.0, 'ton', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025'], notes='同比 +0.7%，占全国采浆量约 20%')
add('F-2026H1-PLASMA', 'plasma_volume', '2026 上半年采浆量', 1453.0, 'ton', '2026H1', 'YTD', '2026-06-30', ['SRC-H1-2026'], notes='同比 +6.8%，全年目标 3,000 吨')
add('F-FY2025-STATIONS', 'plasma_stations', '单采血浆站数量（在营／总数）', 85, 'count', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025'], notes='16 个省（自治区）107 家浆站，其中在营 85 家，单站采浆效率 33.0 吨')
add('F-FY2025-PROD-VOL', 'production_volume', '血液制品生产量', 2198.63, 'wan_bottle', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025'], notes='同比 +22.78%')
add('F-FY2025-SALES-VOL', 'sales_volume', '血液制品销售量', 1936.38, 'wan_bottle', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025'], notes='同比 +16.71%')
add('F-FY2025-INV-VOL', 'inventory_volume', '血液制品库存量', 534.04, 'wan_bottle', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025'], notes='同比 +96.49%，库存量增速远超销量增速')
add('F-FY2025-RD-TOTAL2', 'research_investment', '研发投入合计', 3.5036, 'CNY_yi', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025'], notes='占营收 5.68%；其中费用化 1.4429 亿元、资本化 2.0607 亿元，资本化比重 58.82%')
add('F-FY2025-CIP-DETAIL', 'construction_in_progress_detail', '在建工程余额', 21.77, 'CNY_yi', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025'], notes='永安基地、云南项目、兰州基地等，2025 年转固 4.02 亿元')
add('F-FY2025-CAPACITY', 'designed_capacity', '设计产能', 5000.0, 'ton', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025'], notes='成都蓉生（永安）、天坛上海（云南）、兰州三个单厂 1,200 吨基地，合计设计产能超 5,000 吨，2025 年采浆 2,801 吨，产能利用率约 56%')

add('F-FY2025-RD-CAP', 'rd_capitalized', '本期资本化研发投入', 2.0607, 'CNY_yi', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025'], notes='费用化 1.4429 亿元，合计 3.5036 亿元')
add('F-FY2025-RD-CAP-RATIO', 'rd_capitalization_ratio', '研发投入资本化比重', 0.5882, 'ratio', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025'], status='calculated',
    formula='资本化研发投入 ÷ 研发投入合计', inputs=['F-FY2025-RD-CAP', 'F-FY2025-RD-TOTAL2'])
add('F-FY2025-DEV-EXP', 'development_expenditure', '开发支出余额', 5.6060, 'CNY_yi', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025'], notes='占总资产 3.38%，同比 +43.47%（2024 年 3.9075 亿元）')
add('F-FY2024-DEV-EXP', 'development_expenditure', '开发支出余额（2024）', 3.9075, 'CNY_yi', 'FY2024', 'FY', '2024-12-31', ['SRC-AR-2025'])
add('F-FY2025-RD-CAP-TO-NP', 'rd_capitalized_to_np', '资本化研发投入占归母净利润比重', 0.1889, 'ratio', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025'], status='calculated',
    formula='资本化研发投入 ÷ 归母净利润', inputs=['F-FY2025-RD-CAP', 'F-FY2025-NP'])
add('F-FY2025-NP-EX-RDCAP', 'net_profit_normalized', '剔除研发资本化后的归母净利润（按 15% 税率还原）', 9.156, 'CNY_yi', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025'], status='calculated',
    formula='归母净利润 − 资本化研发投入 ×（1−15%）', inputs=['F-FY2025-NP', 'F-FY2025-RD-CAP'],
    notes='若全部费用化，2025 年归母净利润降至 9.16 亿元（−16.0%），ROE 从 9.51% 降至 7.98%')

# ---------- 行业 ----------
add('F-IND-PLASMA-2023', 'industry_plasma_volume', '全国采浆量（2023）', 12079.0, 'ton', 'FY2023', 'FY', '2023-12-31', ['SRC-IND-PLASMA', 'SRC-IND-WG'], notes='同比 +18.6%')
add('F-IND-PLASMA-2024', 'industry_plasma_volume', '全国采浆量（2024）', 13400.0, 'ton', 'FY2024', 'FY', '2024-12-31', ['SRC-IND-PLASMA', 'SRC-IND-WG'], notes='同比 +10.9%')
add('F-IND-PLASMA-2025', 'industry_plasma_volume', '全国采浆量（2025）', 14000.0, 'ton', 'FY2025', 'FY', '2025-12-31', ['SRC-IND-PLASMA', 'SRC-IND-WG'], notes='超 1.4 万吨、同比 +5.6%，增速连续两年下滑')
add('F-IND-STATIONS', 'industry_stations', '全国在采浆站数量', 300.0, 'count', 'FY2025', 'FY', '2025-12-31', ['SRC-IND-PLASMA', 'SRC-IND-WG'], notes='300 余家，新设浆站审批周期 2—3 年')
add('F-IND-MARKET-2025', 'industry_market_size', '血液制品市场规模（2025）', 600.0, 'CNY_yi', 'FY2025', 'FY', '2025-12-31', ['SRC-IND-2025'], notes='超 600 亿元，2030 年预计超 950 亿元，CAGR 高于 7%')
add('F-IND-IMPORT-SHARE', 'import_share', '人血白蛋白批签发进口占比（2026H1）', 0.67, 'ratio', '2026H1', 'YTD', '2026-06-30', ['SRC-IND-PRICE'], notes='进口 1,737 批（−10%）、国产 875 批（+33%），进口仍占 67%')
add('F-IND-BATCH-ALB', 'batch_release', '人血白蛋白批签发批次（2026H1）', 2612.0, 'batch', '2026H1', 'YTD', '2026-06-30', ['SRC-IND-PRICE'], notes='同比 −7%')
add('F-IND-BATCH-IVIG', 'batch_release', '静注人免疫球蛋白批签发批次（2026H1）', 635.0, 'batch', '2026H1', 'YTD', '2026-06-30', ['SRC-IND-PRICE'], notes='同比 −6%')
add('F-IND-BATCH-F8', 'batch_release', '凝血因子Ⅷ批签发批次（2026H1）', 307.0, 'batch', '2026H1', 'YTD', '2026-06-30', ['SRC-IND-PRICE'], notes='同比 −12%；纤维蛋白原 227 批（+60%）、PCC 171 批（+10%）')
add('F-IND-VAT', 'vat_policy_rate', '生物制品增值税率（一般计税）', 0.13, 'ratio', '2026-01-01 起', 'POINT', '2026-01-01', ['SRC-VAT'], notes='由 3% 简易计税改为 13% 一般计税，下游可抵扣进项，但对医院等不抵扣终端等同于提价')
add('F-IND-PRICE-TREND', 'price_trend', '人血白蛋白院内中位中标价变动', -0.03, 'ratio', 'FY2025', 'FY', '2025-12-31', ['SRC-IND-PRICE'],
    confidence='medium', notes='2025 年中位中标价小幅下移（约 −3%），2026H1 基本稳定；江苏第五批集采白蛋白 369—390 元/10g、昆明联盟静丙 561 元/2.5g')

# ---------- 同业 ----------
for code, name, mcap, pe, rev_yoy, gm, nm, roe in [
        ('002252', '上海莱士', 297.3, 18.79, -0.1883, 0.3566, 0.1980, 0.0301),
        ('002007', '华兰生物', 192.2, 20.44, -0.2358, 0.4482, 0.1662, 0.0384),
        ('000403', '派林生物', 79.4, 18.98, -0.1329, 0.3219, 0.1080, 0.0185),
        ('300294', '博雅生物', 58.2, 52.46, -0.4254, 0.4297, 0.0715, 0.0084),
        ('002880', '卫光生物', 39.3, 15.98, -0.1695, 0.3636, 0.1238, 0.0331)]:
    add(f'F-PEER-{code}-MCAP', 'peer_market_cap', f'{name}总市值', mcap, 'CNY_yi', '2026-12-25', 'POINT', '2026-12-25', ['SRC-FIN-009'])
    add(f'F-PEER-{code}-PE', 'peer_pe', f'{name}市盈率（TTM）', pe, 'x', '2026-12-25', 'POINT', '2026-12-25', ['SRC-FIN-009'])
    add(f'F-PEER-{code}-REVYOY', 'peer_revenue_growth', f'{name}前三季营收增速', rev_yoy, 'ratio', '2026Q1-Q3', 'YTD', '2026-09-30', ['SRC-FIN-007'])
    add(f'F-PEER-{code}-GM', 'peer_gross_margin', f'{name}前三季毛利率', gm, 'ratio', '2026Q1-Q3', 'YTD', '2026-09-30', ['SRC-FIN-007'])
    add(f'F-PEER-{code}-NM', 'peer_net_margin', f'{name}前三季净利率', nm, 'ratio', '2026Q1-Q3', 'YTD', '2026-09-30', ['SRC-FIN-007'])
    add(f'F-PEER-{code}-ROE', 'peer_roe', f'{name}前三季 ROE', roe, 'ratio', '2026Q1-Q3', 'YTD', '2026-09-30', ['SRC-FIN-007'])

# ---------- 股权与治理 ----------
add('F-SH-CNBC', 'controlling_shareholder', '控股股东中国生物技术股份有限公司持股', 0.4659, 'ratio', '2026-09-30', 'POINT', '2026-09-30', ['SRC-FIN-008'])
add('F-SH-CDIBP', 'controlling_shareholder', '成都生物制品研究所有限责任公司持股', 0.0353, 'ratio', '2026-09-30', 'POINT', '2026-09-30', ['SRC-FIN-008'], notes='中国生物全资子公司，与中国生物构成一致行动关系')
add('F-SH-COMBINED', 'controlling_shareholder', '控股股东及一致行动人合计持股', 0.5012, 'ratio', '2026-09-30', 'POINT', '2026-09-30', ['SRC-FIN-008'], status='calculated',
    formula='中国生物 46.59%＋成都所 3.53%', inputs=['F-SH-CNBC', 'F-SH-CDIBP'])
add('F-SH-STONE', 'shareholder', '石雯持股', 0.0279, 'ratio', '2026-09-30', 'POINT', '2026-09-30', ['SRC-FIN-008'])
add('F-SH-QIAO', 'shareholder', '乔晓辉持股', 0.0211, 'ratio', '2026-09-30', 'POINT', '2026-09-30', ['SRC-FIN-008'])
add('F-SH-HK', 'shareholder', '香港中央结算有限公司持股', 0.0199, 'ratio', '2026-09-30', 'POINT', '2026-09-30', ['SRC-FIN-008'])
add('F-GOV-PLEDGE', 'pledge_ratio', '控股股东质押股份比例', 0.0, 'ratio', '2026-09-30', 'POINT', '2026-09-30', ['SRC-FIN-008'], notes='前十大股东质押股份合计 0 股')
add('F-INS-BUY-TOTAL', 'insider_buy', '董监高增持合计金额（2023-09—2024-02）', 7222300.0, 'CNY', '2023-09—2024-02', 'PERIOD', '2024-02-29', ['SRC-INSIDER-BUY', 'SRC-FIN-005'],
    notes='11 名董监高合计增持 27.56 万股、722.23 万元，完成率 125.61%，并承诺法定期限内不减持')
add('F-INS-SELL-TOTAL', 'insider_sell', '董监高减持合计金额（2024-02 之后）', 0.0, 'CNY', '2024-02—2026-12', 'PERIOD', '2026-12-26', ['SRC-FIN-005'],
    notes='2024-02 增持完成后至研究日，董监高持股变动明细无任何减持记录')
add('F-GOV-RELATED-SALES', 'related_party_sales', '2026 年预计向国药集团及下属公司销售', 8.96, 'CNY_yi', 'FY2026E', 'FY', '2026-12-14', ['SRC-REL-DAILY'],
    notes='截至 11 月 30 日实际 5.29 亿元、占同类业务 12.79%；2026 年预计额相当于 2026E 营收的 17%')
add('F-GOV-FINCO-DEPOSIT', 'related_party_deposit', '存放于国药集团财务有限公司的存款', 17.13, 'CNY_yi', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025', 'SRC-REL-FIN'],
    notes='占 2025 年末货币资金 19.91 亿元的 86.0%；2026 年日最高存款余额上限 22.07 亿元，2027—2029 年不超过 35 亿元')
add('F-GOV-FINCO-PCT', 'related_party_deposit_share', '财务公司存款占货币资金比重', 0.860, 'ratio', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025'], status='calculated',
    formula='财务公司存款 ÷ 货币资金', inputs=['F-GOV-FINCO-DEPOSIT', 'F-FY2025-CASH'])
add('F-GOV-GOODWILL', 'goodwill_balance', '商誉余额', 5.7215, 'CNY_yi', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025'],
    notes='中原瑞德 4.44 亿元、贵州血制 0.94 亿元、西安血制 0.46 亿元；已计提减值 0.46 亿元')
add('F-GOV-GOODWILL-PCT', 'goodwill_to_equity', '商誉占归母净资产比重', 0.0488, 'ratio', 'FY2025', 'FY', '2025-12-31', ['SRC-AR-2025'], status='calculated',
    formula='商誉 ÷ 归母所有者权益', inputs=['F-GOV-GOODWILL', 'F-FY2025-EQUITY'])
add('F-GOV-ACQ-PRICE', 'acquisition_price', '收购中原瑞德 100% 股权对价', 1.85, 'USD_100m', '2024-08', 'POINT', '2024-08-30', ['SRC-ACQ'],
    notes='股权对价 1.378 亿美元＋偿还股东借款 0.472 亿美元，卖方为 CSL 亚太')
add('F-GOV-WAIVE-PAILIN', 'competition_waiver', '放弃受让派林生物 21.03% 股份对价', 38.44, 'CNY_yi', '2025-08', 'POINT', '2025-08-04', ['SRC-WAIVE'],
    notes='由中国生物以 38.44 亿元本金＋9% 单利承接，形成新的同业竞争，承诺后续解决')
add('F-GOV-CHAIR', 'management_change', '董事长变更（2026-01）', 1.0, 'count', '2026-01', 'POINT', '2026-01-16', ['SRC-CHAIR'], notes='杨汇川辞去董事长、保留董事与总经理职务，梁红军接任')
add('F-DIV-2025', 'dividend_per_share', '2025 年度每股分红（含中期）', 0.20, 'CNY_per_share', 'FY2025', 'FY', '2026-03-27', ['SRC-DIV-PLAN', 'SRC-FIN-006'])
add('F-DIV-2025-TOTAL', 'dividend_total', '2025 年度现金分红总额', 3.95, 'CNY_yi', 'FY2025', 'FY', '2026-03-27', ['SRC-DIV-PLAN'])
add('F-DIV-2025-PAYOUT', 'dividend_payout', '2025 年度分红率', 0.363, 'ratio', 'FY2025', 'FY', '2026-03-27', ['SRC-DIV-PLAN'], status='calculated', formula='现金分红总额 ÷ 归母净利润', inputs=['F-DIV-2025-TOTAL', 'F-FY2025-NP'])
add('F-DIV-2026H1', 'dividend_total', '2026 年中期现金分红', 1.98, 'CNY_yi', '2026H1', 'YTD', '2026-09-16', ['SRC-FIN-006'], notes='每股 0.10 元，相当于前三季归母的 46%')

# ---------- 机构预测 ----------
add('F-IF-EPS-2026', 'eps_forecast', '机构一致预期 EPS（2026E）', 0.376, 'CNY_per_share', 'FY2026E', 'FY', '2026-12-01', ['SRC-FIN-004'],
    notes='5 家机构（3 买入、2 增持）一致预期；2027E 0.438、2028E 0.515 元；目标价 15.00 元')
add('F-IF-EPS-2027', 'eps_forecast', '机构一致预期 EPS（2027E）', 0.438, 'CNY_per_share', 'FY2027E', 'FY', '2026-12-01', ['SRC-FIN-004'])
add('F-IF-EPS-2028', 'eps_forecast', '机构一致预期 EPS（2028E）', 0.515, 'CNY_per_share', 'FY2028E', 'FY', '2026-12-01', ['SRC-FIN-004'])
add('F-IF-NP-2026', 'net_profit_forecast', '机构一致预期归母净利润（2026E）', 7.43, 'CNY_yi', 'FY2026E', 'FY', '2026-12-01', ['SRC-FIN-004'], status='calculated',
    formula='2026E EPS × 总股本', inputs=['F-IF-EPS-2026', 'F-SHARES'])
add('F-IF-TARGET', 'target_price', '机构目标价', 15.00, 'CNY', '2026-12-01', 'POINT', '2026-12-01', ['SRC-FIN-004'], notes='较 2026-12-25 收盘价 11.00 元高 36%')

# ---------- 产品 ----------
products = [
    dict(id='P-001', name='人血白蛋白', type='血液制品（血浆蛋白类）', description='从健康人血浆中分离的 20% 白蛋白制剂，用于低蛋白血症、烧伤、休克与肝硬化腹水；2025 年收入 24.42 亿元、毛利率 39.47%',
         use='医院急诊、ICU、肝胆外科与烧伤科的容量复苏与胶体渗透压维持；国内不允许医保报销用于营养补充，需求刚性但受集采与控费影响',
         charging_model='经国药控股等流通商进入医院，省级挂网招标定价，10g/瓶为主流规格', evidence_period='FY2025', revenue_contribution=0.3959,
         revenue_period='FY2025', status='active', source_ids=['SRC-AR-2025', 'SRC-FIN-003'],
         notes='2026H1 收入 10.07 亿元（−25.1%）、毛利率 29.10%；进口产品占国内批签发 67%，是价格压制的主要来源'),
    dict(id='P-002', name='静注人免疫球蛋白（pH4）', type='血液制品（免疫球蛋白类）', description='从血浆中提取的多克隆 IgG，用于原发性免疫缺陷、ITP、GBS 等；2025 年收入 30.79 亿元、毛利率 48.01%，是第一大品种',
         use='神经内科（GBS、CIDP）、血液科（ITP）、重症感染辅助治疗；适应症扩展与临床路径管理是需求关键',
         charging_model='医院渠道为主，部分省份联盟集采', evidence_period='FY2025', revenue_contribution=0.4992, revenue_period='FY2025', status='active',
         source_ids=['SRC-AR-2025', 'SRC-FIN-003'], notes='2026H1 收入 12.87 亿元（−9.8%）、毛利率 41.67%；昆明联盟集采价 561 元/2.5g'),
    dict(id='P-003', name='10% 层析静丙（第四代）', type='血液制品（高纯度免疫球蛋白）', description='采用层析工艺的 10% 浓度静丙，相比 5% 产品输注体积减半、起效更快；成都蓉生已上市并扩充规格',
         use='需要大剂量免疫球蛋白治疗的重症患者，缩短输注时间、降低心肾负荷', charging_model='高端医院渠道，定价高于普通静丙',
         evidence_period='FY2025', revenue_contribution=None, revenue_period='FY2025', status='active', source_ids=['SRC-AR-2025', 'SRC-H1-2026'],
         notes='国内第四代静丙的先行者，是产品结构升级的主要抓手；公司未单独披露收入，属未披露变量'),
    dict(id='P-004', name='凝血因子类（人凝血因子Ⅷ、PCC、纤维蛋白原）', type='血液制品（凝血因子类）', description='血友病 A 治疗用凝血因子Ⅷ、凝血酶原复合物（PCC）、人纤维蛋白原；2025 年归入“其他血液制品”6.28 亿元',
         use='血友病替代治疗、肝病与产科出血、创伤大出血抢救', charging_model='医院与血友病中心，部分纳入门诊慢特病管理',
         evidence_period='FY2025', revenue_contribution=None, revenue_period='FY2025', status='active', source_ids=['SRC-AR-2025', 'SRC-IND-PRICE'],
         notes='2026H1 纤维蛋白原批签发 +60%、PCC +10%，是结构性增长最快的细分；但重组Ⅷ（非血浆来源）长期替代是威胁'),
    dict(id='P-005', name='皮下注射人免疫球蛋白（SCIG）', type='在研／在审品种', description='可居家皮下输注的免疫球蛋白，替代医院静脉输注；上市申请已获受理并处于审评阶段',
         use='原发性免疫缺陷患者的家庭自我给药，降低医院输注负担', charging_model='上市后按处方药渠道销售', evidence_period='2026H1',
         revenue_contribution=None, revenue_period='2026H1', status='pipeline', source_ids=['SRC-H1-2026'],
         notes='国内尚无同类产品上市（需核实），若获批是差异化品种；但需自费、患者教育周期长'),
    dict(id='P-006', name='重组人凝血因子Ⅷ 及长效融合蛋白', type='在研／已上市品种', description='基因工程重组Ⅷ因子（已上市、完成场地变更），以及重组Ⅷ-Fc 融合蛋白（III 期）',
         use='血友病 A 患者，避免血浆来源病毒风险、供给不受采浆量约束', charging_model='与血源性Ⅷ并行销售', evidence_period='2026H1',
         revenue_contribution=None, revenue_period='2026H1', status='pipeline', source_ids=['SRC-H1-2026'],
         notes='重组Ⅷ是血浆Ⅷ的替代品，公司自己做等于自我替代；但也是对抗进口重组Ⅷ（拜耳、诺和诺德）的必要布局'),
]
# ---------- 关系 ----------
relationships = [
    dict(id='REL-001', subject='北京天坛生物制品股份有限公司', status='confirmed', counterparty='国药控股股份有限公司及其下属医药流通企业',
         relation='channel', direction='downstream', description='核心流通渠道。2026 年预计向国药集团及下属公司销售 8.96 亿元（截至 11 月 30 日实际 5.29 亿元、占同类业务 12.79%），国药控股承担白蛋白与静丙的医院配送',
         evidence_period='2026-11-30', source_ids=['SRC-REL-DAILY', 'SRC-AR-2025']),
    dict(id='REL-002', subject='北京天坛生物制品股份有限公司', status='confirmed', counterparty='全国各级医院与血友病诊疗中心（终端近 2 万家、三级以上医院超 1,000 家）',
         relation='customer', direction='downstream', description='终端客户高度分散，通过流通商覆盖；对战略客户给予“适度信用支持与合规票据结算”，是 2025 年应收账款激增的直接原因',
         evidence_period='FY2025', source_ids=['SRC-AR-2025']),
    dict(id='REL-003', subject='北京天坛生物制品股份有限公司', status='confirmed', counterparty='国药集团财务有限公司',
         relation='partner', direction='outbound', description='集团内资金归集平台，2025 年末公司 17.13 亿元存款存放于该财务公司（占货币资金 86%），2027—2029 年日最高存款上限 35 亿元',
         evidence_period='FY2025', source_ids=['SRC-AR-2025', 'SRC-REL-FIN']),
    dict(id='REL-004', subject='北京天坛生物制品股份有限公司', status='confirmed', counterparty='CSL 集团（CSL Behring／CSL 亚太）',
         relation='upstream', direction='upstream', description='2024 年 8 月通过成都蓉生以 1.85 亿美元收购其中国血制品子公司武汉中原瑞德 100% 股权，获得武汉浆站与产能；CSL 亦是全球最大血浆采集商与进口白蛋白的主要供应者，既是技术来源也是竞争对手',
         evidence_period='2024-08', source_ids=['SRC-ACQ']),
]

insider = [
    dict(id='INS-BUY-2024-01', person='杨汇川、张翼、周东波、刘亚娜、付道兴等 11 名董监高', role='executive', action='increase', status='completed', nature='active',
         executed_at='2024-02-29', disclosed_at='2024-03-02', shares=275600, price=26.21, source_ids=['SRC-INSIDER-BUY', 'SRC-FIN-005'], currency='CNY',
         notes='2023-09-01 至 2024-02-29 期间以集中竞价方式增持 27.56 万股、金额 722.23 万元（均价约 26.21 元），完成率 125.61%，并承诺法定期限内不减持。'
               '已知个人金额：杨汇川 100.07 万元、张翼 122.26 万元、周东波 84.95 万元、刘亚娜 78.08 万元、付道兴 56.02 万元；公司仅披露合计股数与合计金额，未逐人披露股数'),
]

insider_coverage = dict(
    start_date='2019-12-26', end_date='2026-12-26', status='complete',
    source_ids=['SRC-FIN-005', 'SRC-INSIDER-BUY', 'SRC-AR-2025', 'SRC-Q3-2026', 'SRC-SSE'],
    exchanges=['上海证券交易所', '东方财富董监高持股变动'],
    no_records_statement='东方财富董监高持股变动明细同时覆盖增持与减持两个方向；2019-12-26 至 2026-12-26 窗口内共 13 条记录，2023-09 至 2024-02 的 11 条为增持（合计 27.56 万股、722.23 万元），2024-02 之后无任何减持记录；另据 2024-03-02 增持结果公告与 2025 年报、2026 三季报前十大股东名单交叉核对，控股股东中国生物及一致行动人持股比例未下降。',
    limitation='明细覆盖董监高本人及其关联人，不覆盖持股 5% 以下外部股东的二级市场买卖；2014 年吴振山 2 笔合计 8,100 股减持在窗口之外，仅作历史记录，不参与本期判断。',
    notes='窗口内控制层与内部人为单向增持，无减持，不触发治理否决项')

assumptions = [
    dict(id='A-001', name='WACC（基准情景）', scenario='base', metric='discount_rate', value=0.095, source_ids=['SRC-MKT-RF', 'SRC-MKT-CN10Y'],
         basis='无风险利率取美国 10 年期国债 5.04%（2026-12-24）与中国 10 年期国债 1.5497%（2026-12-25）的较高者 5.04%，加 0pp 保守调整；'
               '股权风险溢价 5.0%、β 0.85（血液制品需求刚性、与大盘相关性偏低）→ 股权成本 9.29%；有息负债 1.61 亿元、市值 217.51 亿元，D/V 0.7%、税后债务成本 3.0% → WACC 9.5%。悲观 10.0%、乐观 9.0%'),
    dict(id='A-002', name='永续增速', scenario='base', metric='terminal_growth', value=0.02, source_ids=['SRC-IND-2025', 'SRC-IND-PLASMA'],
         basis='行业规模 2025—2030 年 CAGR 高于 7%，但采浆量增速已从 2023 年 18.6% 降至 2025 年 5.6%，且集采与增值税永久压低单位盈利；成熟期按 2% 永续（低于名义 GDP，反映价格管制）。悲观 1.0%、乐观 2.5%'),
    dict(id='A-003', name='有效税率', scenario='base', metric='tax_rate', value=0.20, source_ids=['SRC-FIN-001'],
         basis='2025 年实际税率 18.3%、2026 前三季 20.9%；增值税改一般计税后进项抵扣增加、附加税基数变化，模型统一按 20%（略高于近两年均值，避免低估税负）'),
    dict(id='A-004', name='2026 年经营结果（模型基年）', scenario='base', metric='revenue_2026e', value=52.0, source_ids=['SRC-Q3-2026'],
         basis='前三季营收 38.52 亿元（−13.73%），Q4 按 13.5 亿元估（2025Q4 为 17.03 亿元，Q4 为传统的票据结算与发货高峰），全年 52.0 亿元、同比 −15.7%；全年归母按 5.6 亿元估（前三季 4.28 亿元＋Q4 1.32 亿元）'),
    dict(id='A-005', name='毛利率修复路径', scenario='base', metric='gross_margin', value=0.353, source_ids=['SRC-Q3-2026', 'SRC-VAT'],
         basis='2026 前三季毛利率 35.32%（2024 年 54.70%）。按 2025 年结构静态测算，增值税由 3% 简易计税改为 13% 一般计税使毛利率下降约 9pp，2025—2026 年调价再降约 10pp。'
               '模型假设 2027 年起浆价与终端价企稳，毛利率在 35%—37% 区间，不回到 40% 以上'),
    dict(id='A-006', name='少数股东损益占比', scenario='base', metric='minority_share', value=0.272, source_ids=['SRC-FIN-001', 'SRC-Q3-2026'],
         basis='2026 前三季少数股东损益 1.66 亿元、占净利润 27.9%，2025 年 26.8%、2024 年 26.7%；核心子公司成都蓉生、兰州血制、天坛上海均有国药系其他股东，模型按 27.2% 固定扣除'),
    dict(id='A-007', name='资本开支与折旧', scenario='base', metric='capex', value=0.045, source_ids=['SRC-AR-2025', 'SRC-Q3-2026'],
         basis='2025 年购建长期资产 6.06 亿元（占营收 9.8%）、2026 前三季 4.64 亿元（12.1%）；在建工程 22.95 亿元尚待转固，三个 1,200 吨基地投完后强度下降。模型资本开支按收入的 4.5% 递减至 3.5%，折旧摊销按 6.5% 计'),
    dict(id='A-008', name='概率赋值', scenario='base', metric='probability', value=0.45, source_ids=['SRC-IND-PRICE', 'SRC-IND-PLASMA'],
         basis='基准 45%、悲观 35%、乐观 20%。悲观概率偏高：2026 年毛利率仍在逐季下探（Q1 38.6%→Q3 33.9%），集采扩围与进口白蛋白占比 67% 压制价格，在建工程转固后折旧增加；乐观依赖浆量增长与因子类占比提升带来的结构改善'),
    dict(id='A-009', name='净现金口径', scenario='base', metric='net_cash', value=18.22, source_ids=['SRC-Q3-2026'],
         basis='货币资金 19.01 亿元−有息负债 0.79 亿元＝18.22 亿元；其中 17.13 亿元存放于国药集团财务有限公司（关联方），可动用性受集团资金归集安排约束，模型中按全额计入但另做折价敏感性'),
]

conflicts = [
    dict(id='C-001', topic='2026 年三季度单季降幅收窄与全年利润仍腰斩', source_ids=['SRC-Q3-2026', 'SRC-H1-2026'], resolution_status='resolved',
         detail='2026Q3 单季营收 12.57 亿元（−7.23%）、归母 1.29 亿元（−30.65%），降幅较上半年（营收 −18.5%、归母 −52.75%）明显收窄；但毛利率仍从上半年的 35.84% 降至单季约 33.9%。',
         treatment='判断为“量的修复、价的继续下行”：Q3 收入端受益于浆量与发货恢复，利润端仍被增值税与降价双重压制。报告在第三章同时给出单季与累计口径，估值不因单季改善上调毛利率假设'),
    dict(id='C-002', topic='公司称采浆量创新高与收入下滑并存', source_ids=['SRC-H1-2026', 'SRC-AR-2025'], resolution_status='resolved',
         detail='2026H1 采浆 1,453 吨（+6.8%）、2025 年采浆 2,801 吨（+0.7%）创历史新高，但同期收入 −18.5%、存货 42.56 亿元、库存量 2025 年 +96.49%。',
         treatment='浆量增长转化为库存而非收入，说明终端消化能力与价格同时承压；这既是未来收入的“蓄水池”，也是存货跌价与资金占用的风险源。报告中把库存量与应收同时列为财务质量关注项'),
    dict(id='C-003', topic='增值税改一般计税对报表毛利率与现金流的影响方向相反', source_ids=['SRC-VAT', 'SRC-Q3-2026'], resolution_status='open',
         detail='收入按不含税口径确认，13% 税率下同等含税售价对应的收入下降约 9pp，毛利率被压缩；但下游医院若不抵扣，含税价不变即等于终端提价，销量可能进一步下滑。',
         treatment='模型按“收入端不含税下降、终端含税价不变”的保守口径处理，不假设公司能通过提价转移税负；这一口径使 2026 年营收同比 −15.7%，是估值折价的核心来源之一'),
    dict(id='C-004', topic='控股股东 50.12% 绝对控股与关联交易、同业竞争并存', source_ids=['SRC-FIN-008', 'SRC-WAIVE', 'SRC-REL-DAILY'], resolution_status='open',
         detail='中国生物及一致行动人合计持股 50.12%，2026 年预计关联销售 8.96 亿元；2025 年 8 月公司放弃受让派林生物 21.03% 股份，由中国生物自行收购，形成新的同业竞争。',
         treatment='国有控股本身不是扣分项，但“优质资产留在集团、上市公司放弃优先受让”是治理折价：报告在治理章节单列，并在第八章用委托代理模型审查，不作为估值折现率之外的双重惩罚'),
]

institution_forecasts = [
    dict(id='IF-001', kind='aggregate', institution='东方财富研报中心（5 家样本）', source_ids=['SRC-FIN-004'],
         locator='RPT_WEB_RESPREDICT：2025A EPS 0.5517、2026E 0.376、2027E 0.438、2028E 0.515；3 家买入、2 家增持；目标价 15.00 元',
         published_at='2026-12-01', estimate_as_of='2026-12-01', basis_filing_date='2026-10-31', period='FY2026E', period_type='FY', metric='EPS', value=0.376,
         currency='CNY', unit='CNY_per_share', sample_count=5, aggregation='mean', sample_window='2026-09-01 至 2026-12-01',
         notes='5 家机构覆盖，2026E 归母约 7.43 亿元（同比 −31.9%）、2027E 8.66 亿元、2028E 10.18 亿元；目标价 15.00 元相当于 2027E 34 倍'),
    dict(id='IF-002', kind='gap', institution='—', source_ids=['SRC-FIN-004'], locator='季度预测', published_at=None, estimate_as_of='2026-12-01',
         period='2026Q4', period_type='Q', metric='EPS', value=None, currency='CNY', unit='CNY_per_share', sample_count=0,
         notes='未取得 2026 年单季机构预测，季度缺口保留；2025Q4 单季归母 2.72 亿元为全年高点（Q4 发货集中）'),
]

quote = dict(ticker='600161.SH', exchange='SSE', security_class='A 股普通股', currency='CNY', price=11.00,
             market_cap=21751000000.0, as_of='2026-12-25T15:00:00+08:00', source_ids=['SRC-FIN-002'], pe_ttm=31.07, pb=1.83)

research = dict(company_name='北京天坛生物制品股份有限公司', ticker='600161.SH', exchange='SSE', security_class='A 股普通股',
                currency='CNY', unit='CNY_yi', as_of_date='2026-12-26', market_data_as_of='2026-12-25T15:00:00+08:00',
                financials_through='2026-09-30', accounting_standard='中国企业会计准则（CAS）', delivery_mode='complete',
                industry='医药生物—生物制品（血液制品）',
                notes='研究基准日 2026-12-26（周六，非交易日），行情取 2026-12-25 收盘；最新财报为 2026 年三季报；控股股东中国生物技术股份有限公司（国药集团全资子公司），最终控制方国务院国资委，国有控股；第 199 期随机选题')

price_assessment = val['price_assessment']
price_assessment['verdict'] = 'unattractive'
price_assessment['reason'] = ('投资结论：不考虑。' + str(price_assessment.get('reason') or '') +
    ' 按四类价格判断，现价属于“缺乏吸引力”：三情景中最乐观的一档（162.4 亿元）仍比市值低 25%，安全边际不成立。')
price_assessment.update(ticker='600161.SH', exchange='SSE', security_class='A 股普通股', currency='CNY', as_of_date='2026-12-26')
valuation = {k: v for k, v in val.items() if k != 'price_assessment'}

out = dict(schema_version='1.0.0', research=research, sources=sources, facts=facts, products=products, relationships=relationships,
           insider_transactions=insider, insider_coverage=insider_coverage, assumptions=assumptions, conflicts=conflicts,
           institution_forecasts=institution_forecasts, quote=quote, valuation=valuation, price_assessment=price_assessment)
json.dump(out, open(os.path.join(BASE, 'facts.json'), 'w'), ensure_ascii=False, indent=1)
print('facts', len(facts), 'sources', len(sources), 'products', len(products), 'rel', len(relationships), 'insider', len(insider))
