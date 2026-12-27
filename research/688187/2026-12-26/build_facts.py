# -*- coding: utf-8 -*-
"""时代电气（688187.SH）事实包生成：2026-12-26 研究基准日。"""
import json, os
BASE = os.path.dirname(os.path.abspath(__file__))
core = json.load(open(os.path.join(BASE, 'core.json')))
val = json.load(open(os.path.join(BASE, 'val.json')))
F = core['fin']
YEARS = ['2021', '2022', '2023', '2024', '2025']
TS = '2026-12-26T22:30:00+08:00'
PDF = 'https://pdf.dfcfw.com/pdf/H2_{}_1.pdf'

SRC = {}
def src(**kw):
    SRC[kw['id']] = kw

src(id='SRC-FIN-001', type='financial_skill', name='东方财富 F10 财务报表', title='时代电气（688187.SH）三大报表与主要财务指标',
    url=None, queried_at=TS, published_at=None, period='FY2021—2026Q3',
    locator='datacenter.eastmoney.com RPT_F10_FINANCE_{GINCOME,GBALANCE,GCASHFLOW,MAINFINADATA}',
    coverage=['TOTAL_OPERATE_INCOME','OPERATE_COST','OPERATE_PROFIT','TOTAL_PROFIT','NETPROFIT','PARENT_NETPROFIT','DEDUCT_PARENT_NETPROFIT',
              'SALE_EXPENSE','MANAGE_EXPENSE','RESEARCH_EXPENSE','FINANCE_EXPENSE','INCOME_TAX','OTHER_INCOME',
              'TOTAL_ASSETS','TOTAL_LIABILITIES','TOTAL_PARENT_EQUITY','MONETARYFUNDS','TRADE_FINASSET','SHORT_LOAN','NONCURRENT_LIAB_1YEAR',
              'LONG_LOAN','ACCOUNTS_RECE','NOTE_ACCOUNTS_RECE','PREPAYMENT','INVENTORY','ACCOUNTS_PAYABLE','CONTRACT_LIAB',
              'FIXED_ASSET','CIP','INTANGIBLE_ASSET','GOODWILL','NETCASH_OPERATE','NETCASH_INVEST','NETCASH_FINANCE','CONSTRUCT_LONG_ASSET',
              'XSMLL','XSJLL','ROEJQ','ZCFZL','EPSJB','BPS'],
    notes='按 SECUCODE=688187.SH 查询，单位元；取 FY2021—2026Q3。2021 年含 A 股上市前口径')
src(id='SRC-FIN-002', type='market_data_skill', name='腾讯自选股行情', title='688187 A 股实时行情', url='https://qt.gtimg.cn/q=sh688187',
    queried_at=TS, published_at=None, period='2026-12-25 收盘', locator='qt.gtimg.cn q=sh688187',
    coverage=['price','pe_ttm','pb','market_cap','turnover','high_52w','low_52w'],
    notes='51.21 元，总市值 681.45 亿元，PE(TTM) 16.30，PB 1.59，换手 0.79%，52 周 68.13/43.08 元')
src(id='SRC-FIN-003', type='market_data_skill', name='腾讯自选股 H 股与汇率行情', title='03898.HK 与港元兑人民币', url='https://qt.gtimg.cn/q=s_hk03898,fxHKDCNY',
    queried_at=TS, published_at=None, period='2026-12-25 收盘', locator='qt.gtimg.cn q=s_hk03898 / q=fxHKDCNY',
    coverage=['H 股价格','H 股总市值','HKD/CNY'],
    notes='H 股 31.60 港元（+1.28%），H 股口径总市值 420.50 亿港元；HKD/CNY 0.8520（2026-12-25）')
src(id='SRC-FIN-004', type='financial_skill', name='东方财富 F10 主营构成', title='分板块、分地区收入与毛利率', url=None,
    queried_at=TS, published_at=None, period='FY2023—2026H1', locator='RPT_F10_FN_MAINOP',
    coverage=['ITEM_NAME','MAIN_BUSINESS_INCOME','GROSS_RPOFIT_RATIO'],
    notes='2025 年轨道交通板块 158.06 亿元（毛利率 41.35%）、新兴装备 127.81 亿元（23.78%）；境外 19.81 亿元占 6.90%')
src(id='SRC-FIN-005', type='financial_skill', name='东方财富董监高持股变动', title='高管及关联人持股变动明细（双向全量）', url=None,
    queried_at=TS, published_at=None, period='2023-01—2026-12', locator='RPT_EXECUTIVE_HOLD_DETAILS',
    coverage=['CHANGE_SHARES','AVERAGE_PRICE','CHANGE_REASON','POSITION_NAME','DIRECTION'],
    notes='接口返回空结果：报告窗口内董监高无二级市场增减持记录')
src(id='SRC-FIN-006', type='financial_skill', name='东方财富分红送配', title='历年利润分配', url=None,
    queried_at=TS, published_at=None, period='FY2021—2026Q3', locator='RPT_SHAREBONUS_DET', coverage=['PRETAX_BONUS_RMB','EX_DIVIDEND_DATE'],
    notes='2025 年度每股 0.68 元（含中期合计 15.21 亿元）、2026 年前三季每股 0.20 元（含中期合计约 8.78 亿元）')
src(id='SRC-FIN-007', type='financial_skill', name='东方财富 F10 主要指标（同业）', title='中国中车、斯达半导、士兰微、新洁能、汇川技术主要指标', url=None,
    queried_at=TS, published_at=None, period='2026Q3', locator='RPT_F10_FINANCE_MAINFINADATA（601766/603290/600460/605111/300124）',
    coverage=['TOTALOPERATEREVE','TOTALOPERATEREVETZ','PARENTNETPROFIT','PARENTNETPROFITTZ','XSMLL','XSJLL','ROEJQ'],
    notes='2026 前三季：中国中车营收 1,946.85 亿元（+5.9%）、归母 103.14 亿元、毛利率 21.79%；斯达半导 30.84 亿元（+3.2%）、0.95 亿元（−75.1%）、19.70%；士兰微 109.38 亿元（+12.6%）、5.34 亿元、18.20%；新洁能 18.90 亿元（+36.4%）、3.77 亿元、31.31%；汇川技术 379.56 亿元（+19.9%）、43.98 亿元、28.24%')
src(id='SRC-FIN-008', type='financial_skill', name='东方财富股东持股', title='前十大股东与股本结构', url=None,
    queried_at=TS, published_at=None, period='2026-09-30', locator='RPT_F10_EH_HOLDERS', coverage=['HOLDER_NAME','HOLD_NUM','HOLD_NUM_RATIO'],
    notes='中车株洲电力机车研究所有限公司为控股股东，与一致行动人合计持股 50.15%（2026-05-12 H 股注销后被动增加）')
src(id='SRC-FIN-009', type='market_data_skill', name='腾讯自选股同业行情', title='同业实时行情', url='https://qt.gtimg.cn/q=sh601766,sh603290,sh600460,sh605111,sz300124',
    queried_at=TS, published_at=None, period='2026-12-25 收盘', locator='qt.gtimg.cn q=sh601766/sh603290/sh600460/sh605111/sz300124',
    coverage=['price','pe_ttm','pb','market_cap'],
    notes='中国中车 1,931.43 亿元/PE 14.26/PB 1.10；斯达半导 147.30 亿元/124.31/2.13；士兰微 354.61 亿元/60.80/2.87；新洁能 133.32 亿元/30.56/2.87；汇川技术 1,618.61 亿元/31.16/4.29')
src(id='SRC-AR-2025', type='company_filing', name='时代电气 2025 年年度报告', title='2025 年年度报告', url=PDF.format('AN202603271820802998'),
    queried_at=TS, published_at='2026-03-28', period='FY2025',
    locator='第三节 管理层讨论与分析；第四节 公司治理；第十节 财务报告',
    coverage=['行业地位与市占率','分板块收入与毛利率','前五名客户','研发投入与资本化','审计意见与关键审计事项','员工人数','现金分红'],
    notes='毕马威华振审计，标准无保留；关键审计事项为应收账款坏账准备及合同资产减值。2025 年营收 287.03 亿元、归母 40.97 亿元，前五名客户占 55.04%（其中中车集团 37.62%）')
src(id='SRC-Q3-2026', type='company_filing', name='时代电气 2026 年第三季度报告', title='2026 年第三季度报告', url=PDF.format('AN202610301831234408'),
    queried_at=TS, published_at='2026-10-31', period='2026Q3', locator='一、主要财务数据；三、其他重要事项',
    coverage=['营收','归母','扣非','资产负债','现金流','应收票据及应收账款','存货','在建工程'],
    notes='未经审计；前三季营收 208.18 亿元（+10.56%）、归母 28.05 亿元（+3.11%）、经营现金流 −2.10 亿元')
src(id='SRC-Q3-2025', type='company_filing', name='时代电气 2025 年第三季度报告', title='2025 年第三季度报告', url=PDF.format('AN202510301771922772'),
    queried_at=TS, published_at='2025-10-31', period='2025Q3', locator='一、主要财务数据',
    coverage=['营收','归母','经营现金流','应收账款'], notes='2025 年前三季营收 188.30 亿元、归母 27.20 亿元、经营现金流 21.17 亿元')
src(id='SRC-H1-2026', type='company_filing', name='时代电气 2026 年半年度报告', title='2026 年半年度报告', url=PDF.format('AN202608191828154814'),
    queried_at=TS, published_at='2026-08-21', period='2026H1', locator='第三节 管理层讨论与分析',
    coverage=['分板块收入与毛利率','经营现金流','应收','存货','研发'],
    notes='2026H1 营收 130.71 亿元（+7.0%）、归母 17.12 亿元（+2.4%）、毛利率 32.81%；轨交 75.79 亿元（毛利率 41.27%）、新兴装备 54.28 亿元（21.20%）')
src(id='SRC-IR-2026-006', type='company_filing', name='时代电气投资者关系活动记录表（2026-006）', title='投资者关系活动记录表 2026-006（2026-11-30 业绩说明会）', url=PDF.format('AN202612041832376551'),
    queried_at=TS, published_at='2026-12-04', period='2026-11',
    locator='问答环节主要内容',
    coverage=['半导体子公司收入','固定资产投资强度','检修收入与占比','汽车板块收入','SiC 产能与收入','AIDC/HVDC 供货','H 股回购','分红'],
    notes='半导体子公司收入由 2021 年 13.1 亿元增至 2025 年 55.32 亿元；十四五固定资产投资超 124 亿元（2024 超 35 亿、2025 超 40 亿），2026—2027 年回落至十四五平均；前三季检修收入 25.91 亿元（+16.94%）、汽车板块 26.05 亿元（+39.49%）；SiC 收入破亿元')
src(id='SRC-ANN-CHAIR', type='company_filing', name='时代电气关于董事长辞任暨补选董事长的公告', title='关于董事长辞任暨补选董事长、调整董事会专门委员会构成的公告', url=PDF.format('AN202611271832113409'),
    queried_at=TS, published_at='2026-11-28', period='2026-11', locator='一、提前离任的基本情况；二、选举董事长',
    coverage=['董事长变更','原定任期','辞任原因'], notes='李东林因工作调整辞任董事长、执行董事及法定代表人（2026-11-27 生效），尚敬当选第八届董事会董事长；原定任期至 2029-06-25')
src(id='SRC-ANN-SIC', type='company_filing', name='时代电气关于控股子公司对外投资中低压功率器件产业化（株洲）建设项目调整的公告', title='关于控股子公司对外投资中低压功率器件产业化（株洲）建设项目调整的公告', url=PDF.format('AN202612171832833226'),
    queried_at=TS, published_at='2026-12-18', period='2026-12', locator='重要内容提示；一、项目调整情况',
    coverage=['项目投资额','建设周期','实施主体'], notes='投资额由 52.93 亿元调整至 69.77 亿元（+31.8%），建设期 48 个月，实施主体为中车时代半导体（控股子公司）')
src(id='SRC-ANN-DIV', type='company_filing', name='时代电气 2026 年前三季度利润分配方案公告', title='2026 年前三季度利润分配方案公告', url=PDF.format('AN202611271832113410'),
    queried_at=TS, published_at='2026-11-28', period='2026Q3', locator='一、利润分配方案内容',
    coverage=['每股分红','分红总额','分红比例'], notes='每股派 0.20 元（含税）；2026 年现金分红（含中期）合计约 8.78 亿元，占前三季归母 31.31%')
src(id='SRC-ANN-BUYBACK', type='company_filing', name='时代电气因 H 股股份回购需通知债权人公告', title='因 H 股股份回购需通知债权人公告', url=PDF.format('AN202611271832113411'),
    queried_at=TS, published_at='2026-11-28', period='2026-11', locator='一、通知债权人的原由',
    coverage=['H 股回购上限','回购用途'], notes='董事会同意以自有资金回购不超过 4,617.95 万股 H 股（已发行 H 股 10%），完成后择机注销并减少注册资本')
src(id='SRC-ANN-PASSIVE', type='company_filing', name='时代电气关于控股股东及其一致行动人持股比例被动增加的提示性公告', title='关于控股股东及其一致行动人因部分 H 股股份注销持股比例被动增加触及 5% 整数倍的提示性公告', url=PDF.format('AN202605121822215554'),
    queried_at=TS, published_at='2026-05-13', period='2026-05', locator='一、权益变动基本情况',
    coverage=['总股本变化','控股股东持股比例','一致行动人'], notes='H 股注销 1,024.56 万股后总股本由 13.579 亿股降至 13.477 亿股，中车株洲所及一致行动人合计持股由 49.77% 升至 50.15%')
src(id='SRC-ANN-DIV2025', type='company_filing', name='时代电气 2025 年度利润分配方案公告', title='2025 年度利润分配方案公告', url=PDF.format('AN202603271820802991'),
    queried_at=TS, published_at='2026-03-28', period='FY2025', locator='一、利润分配方案',
    coverage=['每股分红','分红总额','分红比例'], notes='每股派 0.68 元（含税），2025 年度现金分红合计 15.21 亿元，占归母净利润 37.12%')
src(id='SRC-IND-NRA', type='government', name='中国国家铁路集团有限公司', title='前 11 个月全国铁路完成固定资产投资 7550 亿元 同比增长 0.2%', url='http://wap.china-railway.com.cn/xwzx/ywsl/202612/t20261221_162090.html',
    queried_at=TS, published_at='2026-12-19', period='2026-01—11', locator='新闻正文',
    coverage=['铁路固定资产投资','同比增速'], notes='2026 年 1—11 月全国铁路固定资产投资 7,550 亿元，同比 +0.2%')
src(id='SRC-IND-EM', type='media', name='东方财富网转《中国经营报》', title='“十五五”开局铁路投资节奏切换 全年预计 8000 亿元投向效益优先', url='https://finance.eastmoney.com/a/202612263965134314.html',
    queried_at=TS, published_at='2026-12-26', period='2026', locator='正文',
    coverage=['2026 年铁路投资预计','2025 年基数'], notes='国铁集团建设管理部人士称 2026 年全年铁路固定资产投资预计维持 8,000 亿元左右，2025 年为 9,015 亿元（+5.98%）')
src(id='SRC-IND-CB', type='media', name='中国经营报', title='340 亿元复兴号招标落地 机辆投资夯实铁路装备景气', url='http://app.cb.com.cn/share/article/309933',
    queried_at=TS, published_at='2026-08-30', period='2026-08', locator='正文',
    coverage=['动车组招标组数','招标金额','中标企业数'], notes='2026-08-26 国铁集团启动 2026 年第二批时速 350 公里复兴号智能动车组采购，合计 198 组，估算金额约 340 亿元；中标企业 4 家')
src(id='SRC-IND-GS', type='research_report', name='国信证券《能源电子月报》', title='景气度持续提升，功率公司库存周转天数下降', url='https://pdf.dfcfw.com/pdf/H3_AP202609011828853650_1.pdf',
    queried_at=TS, published_at='2026-09-01', period='2026H1', locator='主驱 IGBT 与碳化硅段落',
    coverage=['主驱 IGBT 国产化率','厂商格局','SiC 国产份额','800V 渗透率'],
    notes='主驱 IGBT 模块国产率达 87.8%，中车时代、比亚迪半导体、士兰微、斯达半导、芯联集成领先；SiC 模块国产供应商合计约 82.0%，ST 降至 13.5%；2026 年 6 月 800V 渗透率约 36.3%')
src(id='SRC-IND-GAS', type='research_report', name='盖世汽车研究院（转网易）', title='2026 年上半年国内新能源乘用车 IGBT 功率模块装机量排名', url='https://www.163.com/dy/article/L9S0UET90511RIVP.html',
    queried_at=TS, published_at='2026-10-22', period='2026H1', locator='装机量榜单',
    coverage=['装机量份额','厂商排名'], notes='2026H1：比亚迪半导体 27.20%、中车时代 17.80%、士兰微 11.00%、英飞凌 7.20%、臻驱 7.10%、斯达 6.30%；外资合计跌破 12%')
src(id='SRC-IND-36KR', type='media', name='36 氪', title='交期拉长到 52 周，IGBT 又缺了', url='https://36kr.com/p/4094912602407433',
    queried_at=TS, published_at='2026-12-02', period='2026-12', locator='正文',
    coverage=['IGBT 交期','涨价','需求来源'], notes='英飞凌 IGBT 交期 14—52 周、安森美 15—52 周，IGBT 交期与价格全面上行；AI 数据中心供电架构升级是新增需求主因')
src(id='SRC-IND-DG', type='research_report', name='大公国际《功率半导体行业研究》', title='2026 年功率半导体行业信用观察', url='https://www.dagongcredit.com/dggj/content_file/creditResearch/industry/2026/12/9d4e3c32cbf74d36bb739b90e79b4337.pdf',
    queried_at=TS, published_at='2026-12-09', period='2026—2027', locator='行业需求分析',
    coverage=['需求增速','紧平衡环节','算力与储能'], notes='2027 年功率半导体总需求增速放缓，但车规 IGBT 与储能中高压 IGBT 处于紧平衡，新增产能释放慢、认证周期长')
src(id='SRC-MKT-RF', type='market_data', name='美国财政部国债收益率曲线', title='Daily Treasury Par Yield Curve Rates（2026-12-24）', url='https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve',
    queried_at=TS, published_at='2026-12-24', period='2026-12-24', locator='BC_10YEAR', coverage=['10 年期美债收益率'], notes='10 年期美债收益率 5.04%（中债日评引述）')
src(id='SRC-MKT-CN10Y', type='market_data', name='中央国债登记结算有限责任公司', title='中债国债收益率曲线（2026-12-25）', url='https://www.chinabond.com.cn/zzsj/zzsj_zzjgcp/zzjgcp_cpdt/cpdt_cpbg/cpbg_qxhzsrp/202612/t20261225_855679422.html',
    queried_at=TS, published_at='2026-12-25', period='2026-12-25', locator='10 年期', coverage=['10 年期国债收益率'], notes='10 年期国债到期收益率 1.55%')
src(id='SRC-SSE', type='exchange', name='上海证券交易所', title='时代电气公告与定期报告披露', url='https://www.sse.com.cn/assortment/stock/list/info/announcement/index.shtml?productId=688187',
    queried_at=TS, published_at=None, period='2025—2026', locator='公司公告', coverage=['定期报告','临时公告'], notes='用于核对公告链完整性（含 H 股公告）')

facts = []
def add(fid, metric, label, value, unit, period, ptype, data_date, disclosed, sources, field=None,
        status='reported', calc=None, category='financial', notes='', confidence='high'):
    facts.append(dict(id=fid, category=category, metric=metric, label=label, value=value, unit=unit,
                      period=period, period_type=ptype, data_date=data_date, disclosed_at=disclosed,
                      source_ids=sources, source_field=field, status=status, calculation=calc,
                      restated=False, confidence=confidence, notes=notes))

DISC = {'2021': '2022-03-30', '2022': '2023-03-31', '2023': '2024-03-29', '2024': '2025-03-29', '2025': '2026-03-28'}

def year_facts(y):
    key = y + '-12-31'
    f = F[key]
    d = disc = DISC[y]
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
    add(f'F-FY{y}-EQ', 'equity_total', '所有者权益合计', round((f['equity_total'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'TOTAL_EQUITY')
    add(f'F-FY{y}-EQP', 'equity_parent', '归母权益', round((f['equity_parent'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'TOTAL_PARENT_EQUITY')
    add(f'F-FY{y}-IBD', 'interest_bearing_debt', '有息负债', round(f['ibd']*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'SHORT_LOAN')
    add(f'F-FY{y}-CASH', 'cash', '货币资金', round((f['cash'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'MONETARYFUNDS')
    add(f'F-FY{y}-TFA', 'trading_assets', '交易性金融资产', round((f['tfa'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'TRADE_FINASSET')
    add(f'F-FY{y}-IC', 'invested_capital', '投入资本', round(f['ic']*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'TOTAL_PARENT_EQUITY',
        status='calculated', calc=dict(formula='所有者权益合计 + 有息负债 − 货币资金 − 交易性金融资产', input_fact_ids=[f'F-FY{y}-EQ', f'F-FY{y}-IBD', f'F-FY{y}-CASH', f'F-FY{y}-TFA']))
    add(f'F-FY{y}-EBIT', 'ebit', '息税前利润', round(f['ebit']*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'TOTAL_PROFIT')
    add(f'F-FY{y}-NOPAT', 'nopat', '税后经营利润', round(f['nopat']*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'OPERATE_PROFIT',
        status='calculated', calc=dict(formula='(利润总额 + 利息费用) × (1 − 实际税率)', input_fact_ids=[f'F-FY{y}-EBIT']))
    add(f'F-FY{y}-ROIC', 'roic', '投入资本回报率', f['roic'], 'ratio', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'OPERATE_PROFIT',
        status='reported' if f['roic'] is not None else 'missing',
        notes='' if f['roic'] is not None else '缺少可比期初投入资本，不计算 ROIC')
    add(f'F-FY{y}-AR', 'accounts_receivable', '应收账款', round((f['ar'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'ACCOUNTS_RECE')
    add(f'F-FY{y}-INV', 'inventory', '存货', round((f['inventory'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'INVENTORY')
    add(f'F-FY{y}-AP', 'accounts_payable', '应付账款', round((f['ap'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'ACCOUNTS_PAYABLE')
    add(f'F-FY{y}-CIP', 'construction_in_progress', '在建工程', round((f['cip'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'CIP')
    add(f'F-FY{y}-FA', 'fixed_assets', '固定资产', round((f['fixed_asset'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'FIXED_ASSET')
    add(f'F-FY{y}-GW', 'goodwill', '商誉', round((f['goodwill'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'GOODWILL')
    add(f'F-FY{y}-INTG', 'intangible_assets', '无形资产', round((f['intangible'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'INTANGIBLE_ASSET')
    add(f'F-FY{y}-RND', 'rd_expense', '研发费用', round((f['rd_exp'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'RESEARCH_EXPENSE')
    add(f'F-FY{y}-OINC', 'other_income', '其他收益（含政府补助）', round((f['other_income'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'OTHER_INCOME')
    add(f'F-FY{y}-MIN', 'minority_interest', '少数股东损益', round((f['minority_interest'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'MINORITY_INTEREST')
    add(f'F-FY{y}-ASSETS', 'total_assets', '总资产', round((f['total_assets'] or 0)*100, 2), 'CNY_million', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'TOTAL_ASSETS')
    add(f'F-FY{y}-EPS', 'eps', '基本每股收益', f['eps'], 'CNY', f'FY{y}', 'FY', d, disc, ['SRC-FIN-001'], 'EPSJB')

for y in YEARS:
    year_facts(y)

Q3 = '2026-09-30'
q = F[Q3]
add('F-2025Q3-REVENUE', 'revenue', '营业收入（2025 年前三季）', 18830.00, 'CNY_million', '2025Q3', 'YTD', '2025-09-30', '2025-10-31', ['SRC-Q3-2025'], 'TOTAL_OPERATE_INCOME')
add('F-2025Q3-NP', 'net_profit_parent', '归母净利润（2025 年前三季）', 2720.00, 'CNY_million', '2025Q3', 'YTD', '2025-09-30', '2025-10-31', ['SRC-Q3-2025'], 'PARENT_NETPROFIT')
add('F-2025Q3-CFO', 'cfo', '经营活动现金流量净额（2025 年前三季）', 2117.00, 'CNY_million', '2025Q3', 'YTD', '2025-09-30', '2025-10-31', ['SRC-Q3-2025'], 'NETCASH_OPERATE')
add('F-2026Q3-REVENUE', 'revenue', '营业收入（前三季）', round(q['revenue']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'TOTAL_OPERATE_INCOME', notes='同比 +10.56%')
add('F-2026Q3-NP', 'net_profit_parent', '归母净利润（前三季）', round(q['np_parent']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'PARENT_NETPROFIT', notes='同比 +3.11%')
add('F-2026Q3-DED', 'adjusted_net_profit', '扣非归母净利润（前三季）', round(q['np_deduct']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'DEDUCT_PARENT_NETPROFIT')
add('F-2026Q3-GM', 'gross_margin', '毛利率（前三季）', q['gm'], 'ratio', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'XSMLL')
add('F-2026Q3-NM', 'net_margin', '净利率（前三季）', q['nm'], 'ratio', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'XSJLL')
add('F-2026Q3-ROE', 'roe', '加权 ROE（前三季）', q['roe'], 'ratio', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'ROEJQ')
add('F-2026Q3-DEBT', 'debt_to_assets', '资产负债率', q['debt_ratio'], 'ratio', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'ZCFZL')
add('F-2026Q3-CFO', 'cfo', '经营活动现金流量净额（前三季）', round(q['cfo']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'NETCASH_OPERATE', notes='同比由 +21.17 亿元转为 −2.10 亿元')
add('F-2026Q3-CFI', 'cfi', '投资活动现金流量净额（前三季）', round(q['cfi']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'NETCASH_INVEST')
add('F-2026Q3-CFF', 'cff', '筹资活动现金流量净额（前三季）', round(q['cff']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'NETCASH_FINANCE')
add('F-2026Q3-CAPEX', 'capex', '购建长期资产支付现金（前三季）', round(q['capex']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'CONSTRUCT_LONG_ASSET')
add('F-2026Q3-AR', 'accounts_receivable', '应收账款', round(q['ar']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'ACCOUNTS_RECE', notes='2025-09-30 为 143.1 亿元，同比 +15.4%')
add('F-2026Q3-NAR', 'notes_and_accounts_receivable', '应收票据及应收账款', 19929.28, 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'NOTE_ACCOUNTS_RECE', notes='2025-09-30 为 171.3 亿元，同比 +16.3%；2025 年末 175.5 亿元')
add('F-2026Q3-INV', 'inventory', '存货', round(q['inventory']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'INVENTORY', notes='同比 +10.5%，与收入 +10.6% 基本同步')
add('F-2026Q3-AP', 'accounts_payable', '应付账款', round(q['ap']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'ACCOUNTS_PAYABLE')
add('F-2026Q3-PREPAY', 'prepayment', '预付款项', 6.88, 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'PREPAYMENT', notes='6.88 亿元，占总资产 1.0%，无异常')
add('F-2026Q3-CASH', 'cash', '货币资金', round(q['cash']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'MONETARYFUNDS', notes='2025 年末 67.14 亿元，前三季减少 35.8 亿元')
add('F-2026Q3-TFA', 'trading_assets', '交易性金融资产', round((q['tfa'] or 0)*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'TRADE_FINASSET')
add('F-2026Q3-IBD', 'interest_bearing_debt', '有息负债', round(q['ibd']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'SHORT_LOAN')
add('F-2026Q3-EQP', 'equity_parent', '归母权益', round(q['equity_parent']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'TOTAL_PARENT_EQUITY')
add('F-2026Q3-MINEQ', 'minority_equity', '少数股东权益', 35.09, 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'MINORITY_EQUITY', notes='占所有者权益 7.6%，主要来自中车时代半导体等子公司少数股东')
add('F-2026Q3-CIP', 'construction_in_progress', '在建工程', round(q['cip']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'CIP', notes='2025 年末 34.63 亿元，前三季转固约 15 亿元')
add('F-2026Q3-FA', 'fixed_assets', '固定资产', round(q['fixed_asset']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'FIXED_ASSET')
add('F-2026Q3-RND', 'rd_expense', '研发费用（前三季）', round(q['rd_exp']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'RESEARCH_EXPENSE')
add('F-2026Q3-IC', 'invested_capital', '投入资本（2026Q3）', round(q['ic']*100, 2), 'CNY_million', '2026Q3', 'YTD', Q3, '2026-10-31', ['SRC-Q3-2026'], 'TOTAL_PARENT_EQUITY',
    status='calculated', calc=dict(formula='所有者权益合计 + 有息负债 − 货币资金 − 交易性金融资产', input_fact_ids=['F-2026Q3-EQP', 'F-2026Q3-MINEQ', 'F-2026Q3-IBD', 'F-2026Q3-CASH', 'F-2026Q3-TFA']))
add('F-2026Q3-REV-SINGLE', 'revenue_single_quarter', '第三季度单季营业收入', round((q['revenue'] - 130.71)*100, 2), 'CNY_million', '2026Q3', 'Q', Q3, '2026-10-31', ['SRC-Q3-2026'], 'TOTAL_OPERATE_INCOME', category='operational', notes='单季 77.48 亿元，同比 +17.1%（2025Q3 单季 66.16 亿元）')
add('F-2026Q3-NP-SINGLE', 'net_profit_single_quarter', '第三季度单季归母净利润', round((q['np_parent'] - 17.12)*100, 2), 'CNY_million', '2026Q3', 'Q', Q3, '2026-10-31', ['SRC-Q3-2026'], 'PARENT_NETPROFIT', category='operational', notes='单季 10.93 亿元，同比 +4.3%（2025Q3 单季 10.48 亿元）')
add('F-2026Q3-SHARES', 'total_shares', '总股本', 1330700000, 'share', '2026-12-26', 'point', '2026-12-25', '2026-12-25', ['SRC-FIN-002'], 'TOTAL_SHARE', category='market', notes='A 股 8.689 亿股 + H 股 4.618 亿股；2026-05-12 注销 H 股后为 13.477 亿股，此后继续回购注销')
add('F-2026H1-REV', 'revenue', '营业收入（2026H1）', 13071.00, 'CNY_million', '2026H1', 'H1', '2026-06-30', '2026-08-21', ['SRC-H1-2026'], 'TOTAL_OPERATE_INCOME', notes='同比 +7.0%')
add('F-2026H1-NP', 'net_profit_parent', '归母净利润（2026H1）', 1712.00, 'CNY_million', '2026H1', 'H1', '2026-06-30', '2026-08-21', ['SRC-H1-2026'], 'PARENT_NETPROFIT', notes='同比 +2.4%')
add('F-2026H1-GM', 'gross_margin', '毛利率（2026H1）', 0.3281, 'ratio', '2026H1', 'H1', '2026-06-30', '2026-08-21', ['SRC-H1-2026'], 'XSMLL')

# ---------- 产品与服务 ----------
prod = [
 ('P-001','轨道交通装备（牵引变流、网络控制、供电、信号、轨道工程机械）','轨交牵引与电气系统',
  '2025 年收入 158.06 亿元（+8.0%）、毛利率 41.35%（+3.55pp），占营收 55.07%；2026H1 收入 75.79 亿元、毛利率 41.27%',
  '高铁、机车、城轨车辆的牵引变流系统、网络控制、供电与信号系统，客户为国铁集团、中国中车各主机厂与各地地铁公司',
  '随整车厂配套交付、按项目结算；检修与维保按次收费', 0.5507, ['SRC-AR-2025','SRC-FIN-004','SRC-H1-2026'],
  '城轨牵引系统国内市占率 60.92%，连续 14 年第一（RT 轨道交通 2025）；牵引变流系统在复兴号、和谐号核心车型广泛应用'),
 ('P-002','功率半导体（IGBT／SiC／晶闸管／IGCT）','IDM 功率器件',
  '半导体子公司收入由 2021 年 13.1 亿元增至 2025 年 55.32 亿元（CAGR 约 43%），2025 年约占公司营收 19%；2026 年前三季 SiC 收入破亿元',
  '轨道交通与电网大功率模块、新能源车用功率模块、光伏/储能/风电变流器、HVDC 与 AIDC 电源',
  'IDM 自产自销，车规模块按装机量供货，电网/轨交按项目招标', 0.193, ['SRC-IR-2026-006','SRC-AR-2025'],
  '2025 年新能源乘用车功率模块装机 260.76 万套、市占率 13.8%，仅次于比亚迪；2026H1 主驱 IGBT 模块份额 17.8%，行业第二'),
 ('P-003','新能源汽车电驱系统','电驱与电控',
  '2026 年前三季汽车板块收入 26.05 亿元（+39.49%）；2025 年电控装机 68.91 万套排名第 6、定子 57.15 万套排名第 9（NE 时代）',
  '新能源乘用车与商用车电驱总成、电控、定子；客户含一汽解放等整车厂',
  '按整车厂定点项目批量供货，年降压力大', 0.09, ['SRC-IR-2026-006','SRC-AR-2025'],
  '央企唯一电驱系统企业，具备“器件—部件—系统”链条，但处于价格战最激烈的环节'),
]
products = []
for pid, name, typ, desc, use, model, contrib, srcs, note in prod:
    products.append(dict(id=pid, name=name, type=typ, description=desc, use=use, charging_model=model,
                         evidence_period='FY2025', revenue_contribution=contrib, revenue_period='FY2025',
                         status='active', source_ids=srcs, notes=note))

relationships = [
 dict(id='REL-001', subject='株洲中车时代电气股份有限公司', counterparty='中国中车集团有限公司及其下属企业（合并口径，含中车株洲所、主机厂）',
      relation='customer', direction='downstream', status='confirmed', evidence_period='FY2025',
      description='2025 年前五名客户合计 157.99 亿元、占营收 55.04%，其中中车集团（关联方）107.99 亿元、占 37.62%，为第一大客户；中车集团同时是间接控股股东',
      source_ids=['SRC-AR-2025']),
 dict(id='REL-002', subject='株洲中车时代电气股份有限公司', counterparty='中国国家铁路集团有限公司及各铁路局',
      relation='customer', direction='downstream', status='confirmed', evidence_period='FY2025—2026',
      description='动车组、机车牵引系统与检修服务的主要终端用户；2026 年国铁集团两批复兴号招标合计超 300 组、金额约 340 亿元，公司作为中车核心配套商间接受益',
      source_ids=['SRC-AR-2025','SRC-IND-CB']),
 dict(id='REL-003', subject='株洲中车时代电气股份有限公司', counterparty='比亚迪、一汽解放等整车厂与光伏/储能设备商',
      relation='customer', direction='downstream', status='confirmed', evidence_period='2026H1',
      description='功率模块与电驱系统的外部客户；2026H1 主驱 IGBT 模块装机份额 17.8%，仅次于比亚迪半导体（27.2%）',
      source_ids=['SRC-IND-GAS','SRC-IR-2026-006']),
 dict(id='REL-004', subject='株洲中车时代电气股份有限公司', counterparty='英飞凌、斯达半导、士兰微、芯联集成、比亚迪半导体',
      relation='partner', direction='horizontal', status='confirmed', evidence_period='2026H1',
      description='功率半导体直接竞争：英飞凌仍是高压 IGBT 与 SiC 的技术标杆，斯达半导与士兰微在车规模块上正面竞争，比亚迪半导体自供闭环，芯联集成以代工+模块切入',
      source_ids=['SRC-IND-GAS','SRC-IND-GS']),
 dict(id='REL-005', subject='株洲中车时代电气股份有限公司', counterparty='中车株洲电力机车研究所有限公司（控股股东，与一致行动人合计 50.15%）',
      relation='upstream', direction='upstream', status='confirmed', evidence_period='2026-05',
      description='最终控制方为中国中车集团有限公司，实际控制人为国务院国资委；控股股东同时是关联客户与技术来源，关联交易占比高',
      source_ids=['SRC-ANN-PASSIVE','SRC-AR-2025']),
]
insider_transactions = []
insider_coverage = dict(start_date='2023-01-01', end_date='2026-12-26', status='complete',
    source_ids=['SRC-FIN-005','SRC-SSE','SRC-AR-2025'],
    exchanges=['上海证券交易所','香港交易所','东方财富董监高持股变动'],
    no_records_statement='东方财富董监高持股变动明细（同时覆盖增持与减持）在 2023-01-01 至 2026-12-26 窗口内无任何记录；公司 A/H 股公告中亦无董监高增减持计划或结果公告。',
    limitation='控股股东为央企集团，董监高多为集团委派、持股基数极低，窗口内“无交易”更多反映体制约束而非治理优势；控股股东持股比例变化来自 H 股回购注销导致的被动增加（49.77%→50.15%），不属于主动增持。',
    notes='H 股回购注销导致控股股东被动增持，已单独在治理章节说明，不计入主动增持')

assumptions = [
 dict(id='A-001', name='WACC（基准情景）', scenario='base', metric='discount_rate', value=0.090,
      source_ids=['SRC-MKT-RF','SRC-MKT-CN10Y'],
      basis='机会成本下限取美国 10 年期国债 5.04%（2026-12-24），股权风险溢价 4.0%、β 1.0 → 股权成本 9.0%；有息负债仅 10.6 亿元、占总资本 2%，税后债务成本约 2.1%，WACC 取 9.0%。悲观 10.0%、乐观 8.0%'),
 dict(id='A-002', name='永续增速（基准情景）', scenario='base', metric='terminal_growth', value=0.025,
      source_ids=['SRC-IND-NRA','SRC-IND-DG'],
      basis='铁路投资进入平台期（2026 年约 8,000 亿元、同比零增长），功率半导体需求增速放缓但国产替代延续，取 2.5%；悲观 2.0%、乐观 2.5%'),
 dict(id='A-003', name='2026 年营业收入', scenario='base', metric='revenue_2026e', value=31700000000.0,
      source_ids=['SRC-Q3-2026','SRC-AR-2025'],
      basis='前三季 208.18 亿元；2025 年 Q4 收入 98.73 亿元，按同比 +10% 估算约 108.6 亿元，全年约 317 亿元（同比 +10.4%）'),
 dict(id='A-004', name='2027—2031 年收入增速（基准）', scenario='base', metric='revenue_cagr', value=0.058,
      source_ids=['SRC-IND-NRA','SRC-IND-CB','SRC-IND-36KR'],
      basis='2027 年 +6.5%（动车组交付高位、检修增长、功率半导体紧平衡），随后 6.0%/5.5%/5.0%/5.0%，五年 CAGR 约 5.8%；悲观 2%、乐观 12% 起逐年回落'),
 dict(id='A-005', name='稳态 EBIT 利润率（基准）', scenario='base', metric='ebit_margin', value=0.164,
      source_ids=['SRC-FIN-001','SRC-IR-2026-006'],
      basis='2025 年 EBIT 率 17.8%、2026 年前三季 16.5%；基准假设 2027—2031 年维持 16.3%—16.5%，不再扩张：轨交毛利率见顶、半导体价格战与电驱亏损压制。悲观 14.0%、乐观 18.5%'),
 dict(id='A-006', name='增量营运资本占收入增量比例', scenario='base', metric='nwc_pct', value=0.15,
      source_ids=['SRC-Q3-2026'],
      basis='应收票据及应收账款 199.3 亿元、应付票据及应付账款 138.5 亿元，净占用 60.8 亿元；按收入增量 15% 计提，悲观 18%'),
 dict(id='A-007', name='资本开支强度', scenario='base', metric='capex_pct', value=0.066,
      source_ids=['SRC-IR-2026-006','SRC-ANN-SIC'],
      basis='2025 年 capex 40.10 亿元（占收入 14.0%）、2026 年前三季 19.16 亿元；株洲项目中低压功率器件投资由 52.93 亿元上调至 69.77 亿元，建设期 48 个月。基准假设 2027 年 7.8% 逐步降至 2031 年 6.0%，悲观不降、乐观降至 5.2%'),
 dict(id='A-008', name='净现金（估值加项）', scenario='base', metric='net_cash', value=2170460000.0,
      source_ids=['SRC-Q3-2026'],
      basis='货币资金 31.33 亿元 + 交易性金融资产 1.01 亿元 − 有息负债 10.64 亿元 = 净现金 21.70 亿元'),
 dict(id='A-009', name='少数股东权益（估值扣减）', scenario='base', metric='minority_interest', value=3509000000.0,
      source_ids=['SRC-Q3-2026'],
      basis='2026-09-30 少数股东权益 35.09 亿元，主要为中车时代半导体等子公司少数股权；FCFF 为公司整体口径，需扣减少数股东权益'),
 dict(id='A-010', name='情景概率', scenario='base', metric='scenario_probability', value=0.50,
      source_ids=['SRC-IND-36KR','SRC-IR-2026-006'],
      basis='基准 50%、悲观 30%、乐观 20%：铁路投资进入平台期、半导体紧平衡但价格战未止、电驱仍在亏损，基准情形最可能；资本开支见顶后的现金流释放存在超预期可能，给乐观 20%'),
]

conflicts = [
 dict(id='C-001', topic='A 股与 H 股同股同权但价格相差近一倍', source_ids=['SRC-FIN-002','SRC-FIN-003'],
      resolution_status='resolved',
      detail='A 股 51.21 元、H 股 31.60 港元（折 26.92 元），A 股对 H 股溢价 90.2%；按报价合计总市值 569.3 亿元，A 股价口径 681.45 亿元，H 股价口径 358.3 亿元。',
      treatment='报告同时给出三个市值口径：估值结论以 A 股价口径为主（A 股投资者实际支付的价格），并在第六章与结论速览分别写出 H 股口径的折价幅度；档案卡按最有利市场（H 股）定标签，并在依据里写明 A 股只到“观察中”。'),
 dict(id='C-002', topic='2026 年利润增速（+3.1%）显著低于收入增速（+10.6%）', source_ids=['SRC-Q3-2026','SRC-H1-2026'],
      resolution_status='resolved',
      detail='毛利率由 2025 年 33.43% 降至 2026 年前三季 32.28%，新兴装备毛利率仅 21.20%（2025H1 为 24.42%）；功率半导体与电驱处于扩产与价格竞争期。',
      treatment='估值不假设毛利率回到 2025 年高点，稳态 EBIT 率取 16.4%，低于 2025 年的 17.8%'),
 dict(id='C-003', topic='经营现金流由 +21.17 亿元转为 −2.10 亿元，与 28.05 亿元净利润背离', source_ids=['SRC-Q3-2026','SRC-Q3-2025'],
      resolution_status='resolved',
      detail='应收票据及应收账款同比增加 28.0 亿元（171.3→199.3 亿元），存货增加 10.0 亿元，货币资金由 60.8 亿元降至 31.3 亿元；2025 年全年 CFO/净利为 0.97，季节性回款集中在 Q4。',
      treatment='记为财务质量“关注”1 项（应收与现金流属同一机制，合并计一次），估值时不额外扣减，但在第九章把“Q4 回款是否恢复”列为跟踪指标'),
]

valuation = dict(
 ticker='688187.SH', exchange='SSE', security_class='A 股普通股（A+H 两地上市）', as_of_date='2026-12-26',
 method='fcff', currency='CNY', unit='CNY', benchmark_scenario='base', required_discount=0.25,
 margin_basis='资本开支刚见顶（2025 年 40.1 亿元、占收入 14%），自由现金流尚未转正，估值高度依赖“capex 回落到 6%”这一假设；终值占 EV 76%，对折现率与稳态利润率敏感；A/H 价差 90%，两地结论不同，故按 25% 安全边际复核',
 market_cap=68145000000.0, net_cash=2170460000.0, tax_rate=0.15, nwc_pct=0.15,
 base_revenue_2026e=31700000000.0, minority_share=3509000000.0,
 scenarios={})

SCEN_NOTE = '2026-09-30：货币资金 31.33 亿元 + 交易性金融资产 1.01 亿元 − 有息负债 10.64 亿元 = 净现金 21.70 亿元（估值加项）'
for s in ('bear', 'base', 'bull'):
    r = val['res'][s]
    flows = [dict(years=i + 0.5, amount=round(f['fcff'] * 1e8, 2)) for i, f in enumerate(r['flows'])]
    nxt = round(r['flows'][-1]['fcff'] * (1 + r['params']['tg']) * 1e8, 2)
    valuation['scenarios'][s] = dict(
        probability=val['probs'][s], discount_rate=r['params']['wacc'], wacc=r['params']['wacc'], g=r['params']['tg'],
        cash_flows=flows,
        terminal=dict(type='perpetuity', growth_rate=r['params']['tg'], next_cash_flow=nxt),
        equity_adjustments=[dict(name='加：净现金（货币资金＋交易性金融资产−有息负债）', basis=SCEN_NOTE, amount=2170460000.0, kind='non_operating'),
                            dict(name='减：少数股东权益', basis='2026-09-30 少数股东权益 35.09 亿元，FCFF 为公司整体口径', amount=-3509000000.0, kind='other_claim')],
        equity_value=round(r['equity'] * 1e8, 2), equity_total=round(r['equity'] * 1e8, 2), ev=round(r['ev'] * 1e8, 2),
        pv_fcff=round(r['pv_flows'] * 1e8, 2), tv_pv=round(r['pv_tv'] * 1e8, 2), tv_share=round(r['terminal_share'], 4))

quote = dict(ticker='688187.SH', exchange='SSE', security_class='A 股普通股（A+H 两地上市）', currency='CNY', price=51.21,
             market_cap=68145000000.0, as_of='2026-12-25T15:00:00+08:00', source_ids=['SRC-FIN-002'], pe_ttm=16.30, pb=1.59)

price_assessment = dict(verdict='wait',
    reason='基准情景权益价值 750 亿元（A 股每股 56.37 元），三情景概率加权 763 亿元（每股 57.34 元）。A 股总市值 681.45 亿元，比加权价值低 10.7%，但 25% 安全边际要求的上限只有 562.6 亿元（基准权益价值 750.1 亿元 × 0.75，A 股 42.28 元），现价仍高出 21.1%，属“低于价值、未到门槛”，A 股只能观察。H 股 31.60 港元（折 26.92 元），H 股价口径总市值 358.3 亿元，比加权价值低 53%，低于 562.6 亿元上限 36.3%，同一资产的 H 股明显便宜；A/H 溢价 90.2%，按两地报价合计总市值 569.3 亿元，高于门槛 1.2%（仅供整体收购视角）。反向 DCF：A 股现价隐含稳态 EBIT 率 15.1%（基准 16.4%）、H 股仅需 8.8%。结论按市场分开：A 股“观察中”（价格低于价值但未到 25% 门槛），H 股“值得研究”。')

# ---------- 经营、行业、股权与交易 ----------
def op(fid, metric, label, value, unit, period, *rest, field=None, notes=''):
    if len(str(rest[0])) >= 8:
        ptype = 'FY'
        if len(rest) == 3:
            dd, disc, srcs = rest
        else:
            dd, disc, srcs, field = rest
    else:
        ptype = rest[0]
        if len(rest) == 5:
            _, dd, disc, srcs, field = rest
        else:
            _, dd, disc, srcs = rest
    add(fid, metric, label, value, unit, period, ptype, dd, disc, srcs, field, category='operational', notes=notes)

op('F-OP-RAIL-REV','rail_revenue','轨道交通板块收入',15805.50,'CNY_million','FY2025','2025-12-31','2026-03-28',['SRC-FIN-004','SRC-AR-2025'],'MAIN_BUSINESS_INCOME',notes='同比 +8.0%，占营收 55.07%')
op('F-OP-RAIL-GM','rail_gross_margin','轨道交通板块毛利率',0.4135,'ratio','FY2025','2025-12-31','2026-03-28',['SRC-FIN-004'],'GROSS_RPOFIT_RATIO',notes='同比 +3.55pp；2026H1 为 41.27%')
op('F-OP-NEW-REV','emerging_revenue','新兴装备板块收入',12780.50,'CNY_million','FY2025','2025-12-31','2026-03-28',['SRC-FIN-004','SRC-AR-2025'],'MAIN_BUSINESS_INCOME',notes='同比 +26.3%，占营收 44.53%')
op('F-OP-NEW-GM','emerging_gross_margin','新兴装备板块毛利率',0.2378,'ratio','FY2025','2025-12-31','2026-03-28',['SRC-FIN-004'],'GROSS_RPOFIT_RATIO',notes='同比 −1.24pp；2026H1 降至 21.20%（2025H1 为 24.42%）')
op('F-OP-RAIL-H1','rail_revenue_h1','轨道交通板块收入（2026H1）',7579.10,'CNY_million','2026H1','2026-06-30','2026-08-21',['SRC-FIN-004'],'MAIN_BUSINESS_INCOME',notes='毛利率 41.27%')
op('F-OP-RAIL-GM23','rail_gross_margin_2023','轨道交通板块毛利率（2023）',0.3788,'ratio','FY2023','2023-12-31','2024-03-29',['SRC-AR-2025','SRC-FIN-004'],'GROSS_RPOFIT_RATIO',notes='2023 年轨交收入 129.09 亿元')
op('F-OP-RAIL-GM24','rail_gross_margin_2024','轨道交通板块毛利率（2024）',0.3780,'ratio','FY2024','2024-12-31','2025-03-29',['SRC-AR-2025','SRC-FIN-004'],'GROSS_RPOFIT_RATIO',notes='2024 年轨交收入 146.36 亿元')
op('F-OP-NEW-GM23','emerging_gross_margin_2023','新兴装备板块毛利率（2023）',0.2819,'ratio','FY2023','2023-12-31','2024-03-29',['SRC-AR-2025','SRC-FIN-004'],'GROSS_RPOFIT_RATIO',notes='2023 年新兴装备收入 87.32 亿元')
op('F-OP-NEW-GM24','emerging_gross_margin_2024','新兴装备板块毛利率（2024）',0.2502,'ratio','FY2024','2024-12-31','2025-03-29',['SRC-AR-2025','SRC-FIN-004'],'GROSS_RPOFIT_RATIO',notes='2024 年新兴装备收入 101.15 亿元')
op('F-OP-NEW-H1','emerging_revenue_h1','新兴装备板块收入（2026H1）',5428.00,'CNY_million','2026H1','2026-06-30','2026-08-21',['SRC-FIN-004'],'MAIN_BUSINESS_INCOME',notes='毛利率 21.20%，同比 −3.22pp')
op('F-OP-OVERSEAS','overseas_revenue','境外收入',1980.70,'CNY_million','FY2025','2025-12-31','2026-03-28',['SRC-FIN-004'],'MAIN_BUSINESS_INCOME',notes='占营收 6.90%（2024 年 5.54%），毛利率 23.56%')
op('F-OP-SEMI','semiconductor_revenue','半导体子公司收入',5532.00,'CNY_million','FY2025','2025-12-31','2026-12-04',['SRC-IR-2026-006'],notes='2021 年 13.1 亿元，四年 CAGR 约 43%；约占公司营收 19%')
op('F-OP-MAINT','maintenance_revenue','检修收入（2026 前三季）',2591.00,'CNY_million','2026Q3','YTD','2026-09-30','2026-12-04',['SRC-IR-2026-006'],notes='同比 +16.94%，占轨交板块收入 22.6%')
op('F-OP-AUTO','auto_revenue','汽车板块收入（2026 前三季）',2605.00,'CNY_million','2026Q3','YTD','2026-09-30','2026-12-04',['SRC-IR-2026-006'],notes='同比 +39.49%（2025 同期 18.68 亿元）')
op('F-OP-SIC','sic_revenue','SiC 产品收入（2026 前三季）',100.00,'CNY_million','2026Q3','YTD','2026-09-30','2026-12-04',['SRC-IR-2026-006'],notes='“已破亿元”；株洲 8 英寸 SiC 产线预计 2027 年中期达第一阶段设计产能')
op('F-OP-METRO','metro_share','城轨牵引系统国内市占率',0.6092,'ratio','FY2025','2025-12-31','2026-03-28',['SRC-AR-2025'],notes='连续 14 年国内第一（RT 轨道交通）')
op('F-OP-PVMOD','pv_module_share','新能源乘用车功率模块市占率',0.138,'ratio','FY2025','2025-12-31','2026-03-28',['SRC-AR-2025'],notes='装机 260.76 万套，行业第二（NE 时代）')
op('F-OP-IGBTH1','igbt_module_share_2026h1','主驱 IGBT 模块装机份额（2026H1）',0.178,'ratio','2026H1','H1','2026-06-30','2026-10-22',['SRC-IND-GAS'],notes='行业第二（比亚迪半导体 27.2%、士兰微 11.0%、英飞凌 7.2%）')
op('F-OP-TOP5','top5_customer_share','前五名客户销售占比',0.5504,'ratio','FY2025','2025-12-31','2026-03-28',['SRC-AR-2025'],notes='合计 157.99 亿元；其中中车集团 107.99 亿元、占 37.62%，为关联方')
op('F-OP-RD','rd_investment','研发投入',3176.53,'CNY_million','FY2025','2025-12-31','2026-03-28',['SRC-AR-2025'],notes='占营收 11.07%；资本化 1.65 亿元、资本化率 5.20%')
op('F-OP-RD-STAFF','rd_staff','研发人员数量',4560,'person','FY2025','2025-12-31','2026-03-28',['SRC-AR-2025'],notes='占员工总数 42.43%，其中 51.58% 具研究生及以上学历')
op('F-OP-STAFF','employees','在职员工总数',10746,'person','FY2025','2025-12-31','2026-03-28',['SRC-AR-2025'])
op('F-OP-ARPROV','ar_provision_ratio','应收账款坏账准备计提比例',0.0848,'ratio','FY2025','2025-12-31','2026-03-28',['SRC-AR-2025'],notes='应收账款余额 133.93 亿元、坏账准备 11.35 亿元；合同资产 24.12 亿元、减值准备 2.17 亿元（关键审计事项）')
op('F-OP-CAPEX14','capex_14th_plan','十四五固定资产投资总额',12400.00,'CNY_million','2021—2025','FY','2025-12-31','2026-12-04',['SRC-IR-2026-006'],notes='2024 年超 35 亿元、2025 年超 40 亿元；2026—2027 年回落至十四五平均水平')
op('F-OP-SICCAPEX','sic_project_investment','株洲中低压功率器件产业化项目投资额',6977.02,'CNY_million','2026-12','point','2026-12-18','2026-12-18',['SRC-ANN-SIC'],notes='由 52.93 亿元上调至 69.77 亿元（+31.8%），建设期 48 个月，实施主体为中车时代半导体')
op('F-OP-DIV25','dividend_2025','2025 年度现金分红',1520.71,'CNY_million','FY2025','FY','2025-12-31','2026-03-28',['SRC-ANN-DIV2025','SRC-AR-2025'],notes='每股 0.68 元（含中期），占归母净利润 37.12%')
op('F-OP-DIV26','dividend_2026_ytd','2026 年前三季现金分红',878.00,'CNY_million','2026Q3','YTD','2026-09-30','2026-11-28',['SRC-ANN-DIV','SRC-IR-2026-006'],notes='每股 0.20 元（含中期），占前三季归母 31.31%')
op('F-OP-BUYBACK','h_share_buyback_cap','H 股回购上限',46.18,'million_share','2026-11','point','2026-11-27','2026-11-28',['SRC-ANN-BUYBACK'],notes='不超过 4,617.95 万股 H 股（已发行 H 股 10%），回购后择机注销并减少注册资本')

op('F-MKT-PRICE-A','share_price_a','A 股收盘价',51.21,'CNY','2026-12-25','2026-12-25','2026-12-26',['SRC-FIN-002'],notes='52 周区间 68.13/43.08 元；换手 0.79%')
op('F-MKT-PRICE-H','share_price_h','H 股收盘价',31.60,'HKD','2026-12-25','2026-12-25','2026-12-26',['SRC-FIN-003'],notes='折人民币 26.92 元（HKD/CNY 0.8520），A 股较 H 股溢价 90.2%')
op('F-MKT-MCAP-A','market_cap_a','总市值（A 股价口径）',68145.00,'CNY_million','2026-12-25','2026-12-25','2026-12-26',['SRC-FIN-002'],notes='51.21 元 × 13.307 亿股')
op('F-MKT-MCAP-H','market_cap_h','总市值（H 股价口径）',35830.00,'CNY_million','2026-12-25','2026-12-25','2026-12-26',['SRC-FIN-003'],notes='31.60 港元 × 0.8520 × 13.307 亿股')
op('F-MKT-MCAP-Q','market_cap_quote','总市值（按两地报价合计）',56930.00,'CNY_million','2026-12-25','2026-12-25','2026-12-26',['SRC-FIN-002','SRC-FIN-003'],notes='8.689 亿股 × 51.21 元 + 4.618 亿股 × 31.60 港元 × 0.8520')
op('F-MKT-PE','pe_ttm','市盈率（TTM，A 股）',16.30,'x','2026-12-25','2026-12-25','2026-12-26',['SRC-FIN-002'],notes='TTM 归母 28.05 + 40.97 − 27.20 = 41.82 亿元；681.45 ÷ 41.82 = 16.3 倍')
op('F-MKT-PB','pb','市净率（A 股）',1.59,'x','2026-12-25','2026-12-25','2026-12-26',['SRC-FIN-002'],notes='归母权益 428.90 亿元、每股净资产 32.23 元')
op('F-MKT-H52','high_52w','52 周最高价',68.13,'CNY','2026-06-30','2026-06-30','2026-07-01',['SRC-FIN-002'],notes='2026-06-30 收 67.52 元为区间最高收盘，当前价距高点 −24.1%')
op('F-MKT-L52','low_52w','52 周最低价',43.08,'CNY','2025-12-31','2025-12-31','2026-01-02',['SRC-FIN-002'])

op('F-EQ-CTRL','controlling_shareholder','控股股东及一致行动人持股比例',0.5015,'ratio','2026-05-12','point','2026-05-12','2026-05-13',['SRC-ANN-PASSIVE','SRC-FIN-008'],notes='中车株洲电力机车研究所有限公司及一致行动人（中车株洲电力机车、中国中车香港资本）；H 股注销后由 49.77% 被动升至 50.15%')
op('F-EQ-SOE','state_owned_flag','国有控股标记（1=是）',1.0,'flag','2026-05-12','point','2026-05-12','2026-05-13',['SRC-ANN-PASSIVE','SRC-AR-2025'],notes='最终控制方为中国中车集团有限公司，实际控制人为国务院国资委，属国有控股')
op('F-EQ-A','a_shares','A 股股数',868.91,'million_share','2026-12-25','point','2026-12-25','2026-12-26',['SRC-AR-2025','SRC-FIN-002'],notes='868,907,512 股')
op('F-EQ-H','h_shares','H 股股数',461.79,'million_share','2026-12-25','point','2026-12-25','2026-12-26',['SRC-FIN-002','SRC-ANN-BUYBACK'],notes='约 4.618 亿股，2026 年持续回购注销中')

add('F-IND-RAIL26','rail_investment_2026','2026 年 1—11 月全国铁路固定资产投资',755000.00,'CNY_million','2026-01—11','YTD','2026-11-30','2026-12-19',['SRC-IND-NRA'],category='industry',notes='同比 +0.2%，保持高位运行')
add('F-IND-RAIL25','rail_investment_2025','2025 年全国铁路固定资产投资',901500.00,'CNY_million','2025','FY','2025-12-31','2026-12-26',['SRC-IND-EM','SRC-AR-2025'],category='industry',notes='同比 +5.98%，创历史新高；2026 年全年预计约 8,000 亿元')
add('F-IND-EMU26','emu_bid_2026','2026 年第二批复兴号动车组招标',198,'unit','2026-08','point','2026-08-26','2026-08-30',['SRC-IND-CB'],category='industry',notes='合计 198 组（标准列），估算金额约 340 亿元；中标企业 4 家')
add('F-IND-RAILKM','rail_mileage','全国铁路营业里程',165000,'km','2025','FY','2025-12-31','2026-03-28',['SRC-AR-2025'],category='industry',notes='其中高铁 5.04 万公里；城轨运营里程 13,071.58 公里、58 个城市 382 条线路')
add('F-IND-IGBT-CN','igbt_localization','主驱 IGBT 模块国产化率',0.878,'ratio','2026H1','H1','2026-06-30','2026-09-01',['SRC-IND-GS'],category='industry',notes='国产供应商合计 87.8%，外资仅剩英飞凌、意法、博格华纳')
add('F-IND-SHARE-BYD','igbt_share_byd','比亚迪半导体主驱 IGBT 份额',0.272,'ratio','2026H1','H1','2026-06-30','2026-10-22',['SRC-IND-GAS'],category='industry',notes='行业第一，垂直自供闭环')
add('F-IND-SHARE-SD','igbt_share_silan','士兰微主驱 IGBT 份额',0.110,'ratio','2026H1','H1','2026-06-30','2026-10-22',['SRC-IND-GAS'],category='industry',notes='行业第三')
add('F-IND-SHARE-ST','igbt_share_starpower','斯达半导主驱 IGBT 份额',0.063,'ratio','2026H1','H1','2026-06-30','2026-10-22',['SRC-IND-GAS'],category='industry',notes='行业第六，Fabless+自封')
add('F-IND-SIC-CN','sic_localization','SiC 模块国产供应商合计份额',0.820,'ratio','2026H1','H1','2026-06-30','2026-09-01',['SRC-IND-GS'],category='industry',notes='ST 由 2022 年 89.8% 降至 2026H1 13.5%，芯联集成 17.6% 居首')
add('F-IND-800V','penetration_800v','800V 车型渗透率',0.363,'ratio','2026-06','point','2026-06-30','2026-09-01',['SRC-IND-GS'],category='industry',notes='2026 年 6 月约 36.3%，带动 SiC 需求')
add('F-IND-IGBT-LEAD','igbt_lead_time','IGBT 交期（英飞凌）',52,'week','2026-11','point','2026-11-30','2026-12-02',['SRC-IND-36KR'],category='industry',notes='14—52 周，安森美 15—52 周；IGBT 交期与价格全面上行')
add('F-IND-PEER-GM','peer_gross_margin','斯达半导 2026 前三季毛利率',0.1970,'ratio','2026Q3','YTD','2026-09-30','2026-10-31',['SRC-FIN-007'],category='industry',notes='士兰微 18.20%、新洁能 31.31%、时代电气 32.28%')
add('F-IND-PEER-NP','peer_net_profit','斯达半导 2026 前三季归母',95.00,'CNY_million','2026Q3','YTD','2026-09-30','2026-10-31',['SRC-FIN-007'],category='industry',notes='同比 −75.1%，功率模块价格战最直接的证据')

add('F-VAL-WEIGHT','valuation_weighted_equity','三情景概率加权权益价值',76300.00,'CNY_million','2026-12-26','point','2026-12-25','2026-12-26',['SRC-FIN-002'],status='calculated',category='valuation',calc=dict(formula='悲观 30% × 462 + 基准 50% × 750 + 乐观 20% × 1247', input_fact_ids=['F-VAL-BEAR','F-VAL-BASE','F-VAL-BULL']))
add('F-VAL-BEAR','valuation_bear_equity','悲观情景权益价值',46200.00,'CNY_million','2026-12-26','point','2026-12-25','2026-12-26',['SRC-FIN-001'],status='calculated',category='valuation',calc=dict(formula='FCFF 折现，WACC 10.0%、永续 2.0%', input_fact_ids=['F-FY2025-REVENUE','F-FY2025-CFO']))
add('F-VAL-BASE','valuation_base_equity','基准情景权益价值',75000.00,'CNY_million','2026-12-26','point','2026-12-25','2026-12-26',['SRC-FIN-001'],status='calculated',category='valuation',calc=dict(formula='FCFF 折现，WACC 9.0%、永续 2.5%', input_fact_ids=['F-FY2025-REVENUE','F-FY2025-CFO']))
add('F-VAL-BULL','valuation_bull_equity','乐观情景权益价值',124700.00,'CNY_million','2026-12-26','point','2026-12-25','2026-12-26',['SRC-FIN-001'],status='calculated',category='valuation',calc=dict(formula='FCFF 折现，WACC 8.0%、永续 2.5%', input_fact_ids=['F-FY2025-REVENUE','F-FY2025-CFO']))

research = dict(company_name='株洲中车时代电气股份有限公司', ticker='688187.SH', exchange='SSE', as_of_date='2026-12-26',
    financials_through='2026-09-30', delivery_mode='complete',
    limitations=['A+H 两地上市，A 股与 H 股同股同权但价差 90%，估值结论按两个市场价格分别表述；报告以 A 股价口径为主口径，H 股口径并列给出',
                 '公司未按产品披露功率半导体、电驱等细分收入，半导体 55.32 亿元来自业绩说明会口径，与年报“新兴装备”板块不可直接对齐',
                 '前五名客户按同一控制人合并列示，中车集团 37.62% 为关联交易，客车厂与路局层面的终端需求无法从公开披露拆分',
                 '国铁集团 2026 年招标明细（动车组、机车、检修）未完整公开，订单能见度依赖年度招标公告，报告未量化在手订单',
                 '机构盈利预测接口无覆盖记录，报告不设一致预期口径'],
    security_class='A 股普通股（A+H 两地上市）', listed_at='2021-09-07', market_data_as_of='2026-12-25T15:00:00+08:00',
    currency='CNY', unit='CNY_million', accounting_standard='中国企业会计准则（CAS）')

pack = dict(schema_version='1.0.0', research=research, sources=list(SRC.values()), facts=facts,
            products=products, relationships=relationships, insider_transactions=insider_transactions,
            insider_coverage=insider_coverage, assumptions=assumptions, conflicts=conflicts,
            institution_forecasts=[], quote=quote, valuation=valuation, price_assessment=price_assessment)
json.dump(pack, open(os.path.join(BASE, 'facts.json'), 'w'), ensure_ascii=False, indent=1)
print('facts', len(facts), 'sources', len(SRC))
