# -*- coding: utf-8 -*-
"""构建豪迈科技（002595.SZ）事实包。所有金额单位 CNY_million（亿元 × 100）。"""
import json, os

AS_OF = "2026-12-17"
FIN_THROUGH = "2026-09-30"
DISCLOSE = {
    "FY2020": "2021-04-16",
    "FY2021": "2022-04-15",
    "FY2022": "2023-04-14",
    "FY2023": "2024-04-12",
    "FY2024": "2025-04-25",
    "FY2025": "2026-03-31",
    "2026Q3": "2026-10-29",
    "2026H1": "2026-08-28",
}

sources = [
    dict(id="SRC-FIN-001", type="financial_skill", name="同花顺 iFinD 金融数据",
         title="豪迈科技 002595.SZ 财务与经营指标查询（年度/季度/分部/资产负债/现金流明细/股东/行情/机构预期）",
         url=None, queried_at="2026-12-17T10:30:00+08:00", published_at=None,
         period="FY2020-FY2025、2026Q1-Q3、2026H1",
         locator="mcp__ifind__get_security_indicators 多次查询",
         coverage=["revenue", "gross_margin", "net_profit_parent", "adjusted_net_profit", "cfo", "cfi", "cff",
                   "total_assets", "total_liabilities", "equity_parent", "goodwill", "inventory", "capex",
                   "cash", "trading_financial_assets", "short_term_debt", "long_term_debt",
                   "current_portion_noncurrent_liab", "bonds_payable", "minority_equity",
                   "fixed_asset_depreciation", "intangible_amortization", "sales_cash_received",
                   "dividend_paid", "total_profit", "income_tax_expense", "interest_expense",
                   "selling_expense", "admin_expense", "rd_expense", "finance_expense",
                   "notes_receivable", "trade_receivables", "receivables_financing",
                   "contract_liab", "accounts_payable", "other_current_assets",
                   "long_term_equity_invest", "investment_property", "deferred_tax_assets",
                   "roe_weighted", "debt_to_assets", "segment_revenue", "segment_gross_margin",
                   "region_revenue", "region_gross_margin", "shareholder_structure",
                   "dividend_per_share", "buyback", "insider_trade", "institution_forecast",
                   "price", "market_cap", "pe_ttm", "pb", "shares_outstanding"],
         notes="A 股口径，合并报表，人民币；行情为 2026-12-16 收盘。"),
    dict(id="SRC-FIN-002", type="financial_skill", name="同花顺 iFinD 金融数据（同业）",
         title="巨轮智能 002031.SZ、应流股份 603308.SH 财务指标查询",
         url=None, queried_at="2026-12-17T10:35:00+08:00", published_at=None,
         period="FY2025、2026Q3", locator="mcp__ifind__get_security_indicators 同业查询",
         coverage=["revenue", "net_profit_parent", "gross_margin", "net_margin", "roe",
                   "debt_to_assets", "segment_revenue"],
         notes="巨轮智能为轮胎模具与硫化机直接对手；应流股份为高端铸件（燃机、风电）对手。"),
    dict(id="SRC-MKT-001", type="financial_skill", name="同花顺 iFinD 行情",
         title="豪迈科技 002595.SZ 2026-12-16 收盘行情与估值",
         url=None, queried_at="2026-12-17T10:32:00+08:00", published_at=None,
         period="2026-12-16 收盘", locator="mcp__ifind__get_security_indicators 日频行情",
         coverage=["price", "market_cap", "pe_ttm", "pb", "shares_outstanding"],
         notes="收盘价 46.77 元，总股本 11.6 亿股（10 转 4.5 后），总市值 542.53 亿元，PE(TTM) 24.47，PB 4.22–4.33（两口径）。"),
    dict(id="SRC-MKT-002", type="financial_skill", name="同花顺 iFinD 历史行情",
         title="豪迈科技 2020–2026 年末收盘价、市值与市盈率",
         url=None, queried_at="2026-12-17T10:36:00+08:00", published_at=None,
         period="2020-12-31 至 2026-12-16", locator="mcp__ifind__get_security_indicators 区间行情",
         coverage=["price", "market_cap", "pe_ttm"],
         notes="2020-12-31 收盘 29.65 元、市值 237.2 亿元；2023-12-31 29.77 元、238.16 亿元；2025-12-31 84.51 元、676.08 亿元；2026-03-11 高点 92.9 元、2026-10-13 低点 38.92 元。"),
    dict(id="SRC-AR-2025", type="company_filing", name="豪迈科技", title="2025 年年度报告摘要",
         url="https://disc.static.szse.cn/download/disc/disk03/finalpage/2026-03-31/f7cd4d49-df50-4486-ae5f-70fbfd74cb3f.PDF",
         published_at="2026-03-31", period="FY2025", locator="经营情况讨论与分析、关联交易、客户与供应商集中度",
         coverage=["annual_report"], notes="含前五名客户/供应商集中度、关联交易金额、员工人数、研发投入、审计意见。"),
    dict(id="SRC-AR-2026H1", type="company_filing", name="豪迈科技", title="2026 年半年度报告摘要",
         url="https://pdf.dfcfw.com/pdf/H2_AN202608281828642474_1.pdf", published_at="2026-08-28",
         period="2026H1", locator="分产品与分地区经营数据、毛利率变动说明", coverage=["interim_report"],
         notes="2026H1 营收 60.16 亿元、归母 11.34 亿元（-5.28%）；模具毛利率 36.49%（-3.72pp）、大型零部件 19.94%（-4.36pp）。"),
    dict(id="SRC-AR-2026Q3", type="company_filing", name="豪迈科技", title="2026 年第三季度报告",
         url="https://xinpi.zqrb.cn/pdf/SZ/002595/2026/1029/d3fe38600b964f4d7f067a789b4ec652.pdf",
         published_at="2026-10-29", period="2026Q1-Q3", locator="合并资产负债表、利润表、现金流量表、股东名册",
         coverage=["quarterly_report"],
         notes="2026 前三季营收 92.70 亿元（+14.78%）、归母 16.12 亿元（-9.84%）；汇兑损失致财务费用同比增加 2.22 亿元；前十名股东持股。"),
    dict(id="SRC-IR-2026", type="company_filing", name="豪迈科技", title="投资者关系活动记录表（2026-11-12）",
         url="https://xinpi.zqrb.cn/pdf/SZ/002595/2026/1112/52316e467ff9ede84fbd3603c90d5262.pdf",
         published_at="2026-11-12", period="2026-11-12", locator="问答记录", coverage=["investor_relations"],
         notes="订单延续、中长期资本开支较高、分红成熟后可再提高；2026 年 1-9 月硫化机收入超 5 亿元；日照项目 22.12 亿元、硫化装备项目 7.11 亿元、潍坊模具项目注册资本 6 亿元。"),
    dict(id="SRC-DIV-2026", type="company_filing", name="同花顺财经（公告转载）", title="豪迈科技 2025 年年度权益分派实施公告",
         url="https://stock.10jqka.com.cn/20260506/c676462857.shtml", published_at="2026-05-06",
         period="FY2025", locator="分派方案", coverage=["dividend"],
         notes="每 10 股派 10.00 元（含税）并转增 4.5 股，2026-05-11 实施；现金分红 8.00 亿元、分红率 33.43%。"),
    dict(id="SRC-ESOP-2022", type="company_filing", name="豪迈科技", title="关于 2022 年员工持股计划完成出售及非交易过户暨终止的公告",
         url="https://disc.static.szse.cn/download/disc/disk03/finalpage/2024-07-03/7b7dce67-37c5-4f23-9598-ace703bd95aa.PDF",
         published_at="2024-07-03", period="2024-07-03", locator="公告正文", coverage=["equity_incentive"],
         notes="2022 年员工持股计划累计 482.00 万股，集中竞价出售 1,007,832 股、非交易过户 3,812,168 股后终止。"),
    dict(id="SRC-ESOP-2023", type="company_filing", name="豪迈科技", title="2023 年员工持股计划（草案）",
         url="https://disc.static.szse.cn/download/disc/disk03/finalpage/2023-08-30/0d14a29b-778a-443d-a3a0-c840948f85c0.PDF",
         published_at="2023-08-30", period="2023", locator="计划草案", coverage=["equity_incentive"],
         notes="回购股份 235.10 万股（均价 32.96 元）中 909,800 股以 20.00 元/股过户，占回购均价 60.64%；不含董监高。"),
    dict(id="SRC-ESOP-2025", type="company_filing", name="豪迈科技", title="2025 年员工持股计划（草案）摘要",
         url="https://disc.static.szse.cn/disc/disk03/finalpage/2025-10-15/a1631e28-62d3-49f5-8ad4-bc6eae9cf2e2.PDF",
         published_at="2025-10-15", period="2025", locator="计划草案", coverage=["equity_incentive"],
         notes="1,441,200 股以 30.00 元/股过户，覆盖 ≤2,100 人，均为骨干员工、无董监高。"),
    dict(id="SRC-ESOP-2026", type="company_filing", name="中国证券报（公告转载）",
         title="豪迈科技：关于 2023 年员工持股计划完成出售及非交易过户暨终止的公告",
         url="https://epaper.cs.com.cn/zgzqb/wap/html/2026-07/09/nw.D110000zgzqb_20260709_3-B017.htm",
         published_at="2026-07-09", period="2026-07-08", locator="公告正文", coverage=["equity_incentive"],
         notes="2023 年员工持股计划 1,319,210 股（10 转 4.5 后）全部处置：集中竞价出售 71,630 股、非交易过户 1,247,580 股。"),
    dict(id="SRC-INS-2023", type="company_filing", name="同花顺财经（公告转载）",
         title="豪迈科技：关于控股股东、实际控制人增持公司股份计划的完成公告",
         url="http://notice.10jqka.com.cn/api/pdf/e49f530869fb1e7.pdf", published_at="2023-12-27",
         period="2023-12-18 至 2023-12-26", locator="公告正文", coverage=["insider_trade"],
         notes="张恭运集中竞价增持 710,000 股，金额 19,765,500 元，增持计划（不低于 1,000 万元）实施完成。"),
    dict(id="SRC-INS-2025", type="company_filing", name="豪迈科技", title="关于公司控股股东、实际控制人增持公司股份的公告（公告编号 2025-040）",
         url="https://disc.static.szse.cn/disc/disk03/finalpage/2025-10-29/be57e6c9-0b31-4348-a471-6020f27ca9f0.PDF",
         published_at="2025-10-29", period="2025-10-27 至 2025-10-28", locator="公告正文", coverage=["insider_trade"],
         notes="张恭运集中竞价增持 331,110 股（0.0414%），增持后持股 242,017,788 股、30.25%，承诺 6 个月内不减持。"),
    dict(id="SRC-IND-CRIA", type="industry", name="中国橡胶工业协会",
         title="橡机模具行业五年目标，正式确定！（2021–2025 年我国轮胎模具 20 家重点企业生产销售情况）",
         url="https://www.cria.org.cn/a/2069612065136414722", published_at="2026-06-23", period="2019–2025",
         locator="轮胎模具行业章节及表 1", coverage=["industry_output"],
         notes="2025 年 20 家重点企业工业产值 80.79 亿元、模具产量 4.35 万套、销售收入 74.94 亿元、出口交货值 25.85 亿元；全球前五大厂商中国占三席（豪迈科技、巨轮智能、天阳模具）。"),
    dict(id="SRC-IND-CRIA-24", type="industry", name="中橡协橡胶机械模具分会",
         title="橡胶机械模具分会 2025 青岛理事扩大会议：2024 年行业经济形势回顾",
         url="https://xjmj.cria.org.cn/a/1909417818670575618", published_at="2025-04-08", period="FY2024",
         locator="行业统计", coverage=["industry_output"],
         notes="2024 年 20 家重点企业销售收入 72.48 亿元（+8.74%）、产量 3.17 万套、出口交货值 24.72 亿元、利润 7.88 亿元。"),
    dict(id="SRC-IND-HIMILE", type="industry", name="豪迈集团 / 豪迈科技官网",
         title="轮胎模具业务介绍：世界轮胎模具研发与制造基地",
         url="https://www.himile.com/?y=3at", published_at="2026-12-05", period="2026",
         locator="业务领域-轮胎模具", coverage=["market_share"],
         notes="国际市场占有率超过 30%；与世界轮胎 75 强中 66 家建立稳定合作。公司官网同口径披露（haomaikeji.com）。"),
    dict(id="SRC-IND-GWEC", type="industry", name="全球风能理事会（GWEC）",
         title="Global Wind Installations Rise Record 40% as Industry Charts Way Out of Energy Crisis",
         url="https://www.gwec.net/news/global-wind-installations-rise-record-40-as-industry-charts-way-out-of-energy-crisis",
         published_at="2026-04-20", period="FY2025", locator="Global Wind Report 2026 新闻稿",
         coverage=["industry_output"], notes="2025 年全球新增风电装机 165 GW，同比 +40%；中国 2025 年新增风电装机 1.2 亿千瓦（国家能源局，+51%，含海风 659 万千瓦）。"),
    dict(id="SRC-IND-NEA", type="regulator", name="国家能源局", title="2025 年可再生能源并网运行情况",
         url="https://www.nea.gov.cn/20260212/742b8c6a078347b0b39de676c05c5d58/c.html", published_at="2026-02-12",
         period="FY2025", locator="风电建设和运行情况", coverage=["industry_output"],
         notes="2025 年全国风电新增装机 1.2 亿千瓦，同比 +51%；截至 2025 年底累计并网 6.4 亿千瓦。"),
    dict(id="SRC-IND-GEV", type="industry", name="GE Vernova",
         title="GE Vernova Third Quarter 2025 Earnings Press Release",
         url="https://www.gevernova.com/sites/default/files/gev_webcast_pressrelease_10222025.pdf",
         published_at="2025-10-22", period="2025Q3", locator="Power segment orders",
         coverage=["industry_output"],
         notes="2025Q3 单季新签燃机设备合同超 12 GW，在手订单由 29 GW 增至 33 GW；2025 前三季燃机新签订单 19.6 GW（+39%）。"),
    dict(id="SRC-IND-CMTBA", type="industry", name="中国机床工具工业协会",
         title="2025 年度机床工具行业经济运行报告",
         url="https://www.cmtba.org.cn/web/197001/10255.html", published_at="2026-03-02", period="FY2025",
         locator="营业收入与利润总额", coverage=["industry_output"],
         notes="2025 年行业营业收入 10,571 亿元（+1.6%），结束连续两年下行；利润总额 421 亿元（+58.6%），平均利润率 4.0%。"),
    dict(id="SRC-IND-BOND", type="regulator", name="中国债券信息网",
         title="中债收益率曲线和指数日评 2026 年 12 月 16 日",
         url="https://www.chinabond.com.cn/xxwsy/sy_zdgz_ath/202612/t20261216_855646827.html",
         published_at="2026-12-16", period="2026-12-15/16", locator="【海外市场】与【利率品种】",
         coverage=["interest_rate"], notes="2026-12-15 美国 10 年期国债收益率 4.84%；2026-12-16 中国 10 年期国债收益率 1.50%。"),
    dict(id="SRC-IND-IPO", type="company_filing", name="豪迈科技",
         title="首次公开发行股票上市公告书（发行价 22.00 元、发行市盈率 24.58 倍）",
         url="https://disc.static.szse.cn/disc/disk03/finalpage/2011-06-27/0ba1c7b2-0dd3-4aa4-b9c1-9d0d6f7c4a71.PDF",
         published_at="2011-06-27", period="2011-06-28", locator="上市公告书", coverage=["ipo"],
         notes="2011-06-28 在深交所上市，发行 5,658.42 万股，发行价 22.00 元，发行市盈率 24.58 倍。"),
    dict(id="SRC-IND-BROKER1", type="media", name="东方财富研报中心（研报转载）",
         title="豪迈科技：老牌轮胎模具冠军企业，数控机床外销老树开新花",
         url="https://pdf.dfcfw.com/pdf/H3_AP202407041637559124_1.pdf?1720118948000.pdf", published_at="2024-07-04",
         period="2021–2023", locator="竞争格局", coverage=["competition"],
         notes="2021 年全球轮胎模具份额 21%（华经产业研究院）；2023 年全球份额超 30%（Wind 投资者调研纪要）；2023 年巨轮智能与韩国世和轮胎模具收入 3.3 / 3.6 亿元。"),
    dict(id="SRC-IND-BROKER2", type="media", name="证券之星（研报转载）",
         title="巡礼山东：豪迈科技深度报告——全球轮胎模具龙头，大型铸件+五轴机床共驱增长",
         url="https://wap.stockstar.com/detail/JC2026101600036168", published_at="2026-10-16",
         period="2014–2025", locator="轮胎模具章节", coverage=["competition"],
         notes="全球市占率由 2014 年 15% 升至 2025 年约 32%；模具产线在用机床自制率近 80%；2025 年模具毛利率 40%。"),
    dict(id="SRC-PEER-JULUN", type="company_filing", name="巨轮智能", title="2025 年年度报告（证券之星公告转载）",
         url="https://wap.stockstar.com/detail/SN2026043000016505", published_at="2026-04-30",
         period="FY2025", locator="轮胎模具行业经营数据", coverage=["annual_report"],
         notes="2025 年 1-12 月 20 家主要会员企业工业总产值 75.32 亿元、销售收入 74.59 亿元、利润总额 7.31 亿元。"),
]

facts = []

def F(fid, metric, label, value, unit, period, ptype, data_date, disclosed_at, source_ids,
      source_field, status="reported", calculation=None, confidence="high", notes=None, category="financial"):
    facts.append(dict(id=fid, category=category, metric=metric, label=label, value=value, unit=unit,
                      period=period, period_type=ptype, data_date=data_date, disclosed_at=disclosed_at,
                      source_ids=source_ids, source_field=source_field, status=status,
                      calculation=calculation, restated=False, confidence=confidence, notes=notes))

YI = 100.0  # 亿元 -> CNY_million

# ---------------------------------------------------------------------------
# 年度财务数据（亿元）
# ---------------------------------------------------------------------------
FY = {
    "FY2021": dict(revenue=60.0833, gm=0.2853, net=10.5318, adj=9.8213, cfo=1.1838, cfi=-1.7013, cff=1.8556,
                   assets=76.4354, liab=11.33, eq=65.0475, gw=0.0, inv=14.5019, capex=2.1005,
                   total_profit=11.9661, tax=1.4531, interest=0.1535, roe_wa=0.1693,
                   dep=2.4942, amort=0.1045, sales_cash=47.4689, div_paid=3.0000,
                   notes_recv=0.9423, ar=17.5443, ar_fin=4.5563, contract_liab=0.5819, ap=2.9894),
    "FY2022": dict(revenue=66.4223, gm=0.2807, net=12.0020, adj=11.7195, cfo=5.5541, cfi=-2.3092, cff=-1.2779,
                   assets=85.9224, liab=12.49, eq=73.3771, gw=0.0, inv=16.2299, capex=3.6867,
                   total_profit=13.5289, tax=1.5307, interest=0.0749, roe_wa=0.1735,
                   dep=2.7736, amort=0.1088, sales_cash=52.2841, div_paid=2.9880,
                   notes_recv=3.6578, ar=21.0234, ar_fin=2.9568, contract_liab=0.6871, ap=3.7043),
    "FY2023": dict(revenue=71.6581, gm=0.3465, net=16.1209, adj=15.6561, cfo=16.0490, cfi=-8.2636, cff=-3.2729,
                   assets=99.1360, liab=12.95, eq=86.1299, gw=0.0, inv=16.7245, capex=3.0228,
                   total_profit=18.4424, tax=2.3260, interest=0.0416, roe_wa=0.2022,
                   dep=2.9619, amort=0.1173, sales_cash=62.3738, div_paid=2.9945,
                   notes_recv=4.5608, ar=21.3801, ar_fin=2.6572, contract_liab=1.1235, ap=3.1868),
    "FY2024": dict(revenue=88.1337, gm=0.3430, net=20.1142, adj=18.8662, cfo=11.3933, cfi=-2.5905, cff=-7.4993,
                   assets=116.7833, liab=17.92, eq=98.7914, gw=0.0, inv=24.7847, capex=3.7216,
                   total_profit=22.9287, tax=2.7914, interest=0.0489, roe_wa=0.2144,
                   dep=3.1711, amort=0.1776, sales_cash=72.0147, div_paid=8.0038,
                   notes_recv=4.3056, ar=26.7373, ar_fin=2.2597, contract_liab=1.9964, ap=5.2489),
    "FY2025": dict(revenue=110.7845, gm=0.3356, net=23.9333, adj=22.6695, cfo=10.3372, cfi=-7.1501, cff=-1.2012,
                   assets=147.6682, liab=27.31, eq=120.2667, gw=0.0, inv=26.9290, capex=9.1250,
                   total_profit=27.3753, tax=3.4268, interest=0.0305, roe_wa=0.2180,
                   dep=3.5423, amort=0.2236, sales_cash=86.3605, div_paid=3.2009,
                   notes_recv=6.7109, ar=34.9843, ar_fin=3.9067, contract_liab=3.3490, ap=8.8105),
}
BAL = {
    "FY2021": dict(cash=4.1054, tfa=0.0, st=2.2506, lt=0.0, cp=0.0607, bond=0.0),
    "FY2022": dict(cash=6.2175, tfa=0.0, st=1.2975, lt=0.0, cp=0.0375, bond=0.0),
    "FY2023": dict(cash=10.8448, tfa=6.0, st=0.0, lt=0.4178, cp=0.0345, bond=0.0),
    "FY2024": dict(cash=12.5069, tfa=2.5, st=0.4476, lt=0.4104, cp=0.0614, bond=0.0),
    "FY2025": dict(cash=14.8262, tfa=4.5, st=2.1017, lt=0.0, cp=0.0594, bond=0.0),
}
MINORITY = {"FY2021": 0.1, "FY2022": 0.1, "FY2023": 0.1, "FY2024": 0.1, "FY2025": 0.1}

for y, d in FY.items():
    ym = y.replace("FY", "")
    dd = DISCLOSE[y]
    F(f"F-{y}-REVENUE", "revenue", "营业收入", round(d["revenue"] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "revenue")
    F(f"F-{y}-GROSS-MARGIN", "gross_margin", "销售毛利率", d["gm"], "ratio", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "gross_margin")
    F(f"F-{y}-NET-PROFIT", "net_profit_parent", "归属于母公司股东的净利润", round(d["net"] * YI, 1),
      "CNY_million", y, "FY", f"{ym}-12-31", dd, ["SRC-FIN-001"], "net_profit_parent")
    F(f"F-{y}-ADJ-NET-PROFIT", "adjusted_net_profit", "扣除非经常性损益后归母净利润", round(d["adj"] * YI, 1),
      "CNY_million", y, "FY", f"{ym}-12-31", dd, ["SRC-FIN-001"], "adjusted_net_profit")
    F(f"F-{y}-CFO", "cfo", "经营活动现金流量净额", round(d["cfo"] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "cfo")
    F(f"F-{y}-CFI", "cfi", "投资活动现金流量净额", round(d["cfi"] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "cfi")
    F(f"F-{y}-CFF", "cff", "筹资活动现金流量净额", round(d["cff"] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "cff")
    F(f"F-{y}-TOTAL-ASSETS", "total_assets", "总资产", round(d["assets"] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "total_assets")
    F(f"F-{y}-TOTAL-LIAB", "total_liabilities", "总负债", round(d["liab"] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "total_liabilities")
    F(f"F-{y}-EQUITY-PARENT", "equity_parent", "归属于母公司股东权益", round(d["eq"] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "equity_parent")
    F(f"F-{y}-GOODWILL", "goodwill", "商誉", round(d["gw"] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "goodwill", notes="上市以来无重大并购，商誉始终为 0。")
    F(f"F-{y}-INVENTORY", "inventory", "存货", round(d["inv"] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "inventory")
    F(f"F-{y}-CAPEX", "capex", "购建固定资产、无形资产和其他长期资产支付的现金", round(d["capex"] * YI, 1),
      "CNY_million", y, "FY", f"{ym}-12-31", dd, ["SRC-FIN-001"], "capex")
    F(f"F-{y}-TOTAL-PROFIT", "total_profit", "利润总额", round(d["total_profit"] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "total_profit")
    F(f"F-{y}-INCOME-TAX", "income_tax_expense", "所得税费用", round(d["tax"] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "income_tax_expense")
    F(f"F-{y}-INTEREST-EXPENSE", "interest_expense", "利息费用", round(d["interest"] * YI, 2), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "interest_expense")
    F(f"F-{y}-ROE-WA", "roe_weighted", "加权平均净资产收益率（年报口径）", d["roe_wa"], "ratio", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "roe_weighted", notes="iFinD 返回的加权平均 ROE 口径。")
    F(f"F-{y}-DEP", "fixed_asset_depreciation", "固定资产折旧", round(d["dep"] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "fixed_asset_depreciation")
    F(f"F-{y}-AMORT", "intangible_amortization", "无形资产摊销", round(d["amort"] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "intangible_amortization")
    F(f"F-{y}-SALES-CASH", "sales_cash_received", "销售商品、提供劳务收到的现金", round(d["sales_cash"] * YI, 1),
      "CNY_million", y, "FY", f"{ym}-12-31", dd, ["SRC-FIN-001"], "sales_cash_received",
      notes=f"收现比 {d['sales_cash'] / d['revenue']:.1%}。")
    F(f"F-{y}-DIV-PAID", "dividend_paid", "分配股利、利润或偿付利息支付的现金", round(d["div_paid"] * YI, 1),
      "CNY_million", y, "FY", f"{ym}-12-31", dd, ["SRC-FIN-001"], "dividend_paid")
    F(f"F-{y}-NOTES-RECV", "notes_receivable", "应收票据", round(d["notes_recv"] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "notes_receivable")
    F(f"F-{y}-TRADE-RECV", "trade_receivables", "应收账款", round(d["ar"] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "trade_receivables")
    F(f"F-{y}-AR-FINANCING", "receivables_financing", "应收款项融资", round(d["ar_fin"] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "receivables_financing")
    F(f"F-{y}-CONTRACT-LIAB", "contract_liab", "合同负债", round(d["contract_liab"] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "contract_liab")
    F(f"F-{y}-ACCOUNTS-PAYABLE", "accounts_payable", "应付账款", round(d["ap"] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "accounts_payable")
    b = BAL[y]
    for key, field, label, val in (
            ("CASH", "cash", "货币资金", b["cash"]), ("TFA", "trading_financial_assets", "交易性金融资产", b["tfa"]),
            ("STDEBT", "short_term_debt", "短期借款", b["st"]), ("LTDEBT", "long_term_debt", "长期借款", b["lt"]),
            ("CPDEBT", "current_portion_noncurrent_liab", "一年内到期的非流动负债", b["cp"]),
            ("BOND", "bonds_payable", "应付债券", b["bond"])):
        F(f"F-{y}-{key}", field, label, round(val * YI, 1), "CNY_million", y, "FY", f"{ym}-12-31", dd,
          ["SRC-FIN-001"], field)
    F(f"F-{y}-MINORITY", "minority_equity", "少数股东权益", round(MINORITY[y] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "minority_equity")

# ---- FY2020 基数（用于派生 2021 年同比/平均 ROE 与五年增量回报） ----
B0 = dict(revenue=52.9448, net=10.0721, adj=9.5749, total_profit=11.7043, tax=1.6349, interest=0.1780,
          eq=57.6985, cash=2.9346, tfa=0.0, st=3.7014, lt=0.0226, cp=0.0453, bond=0.0,
          notes_recv=0.8065, ar=15.5381, ar_fin=7.2064, inv=9.4333, contract_liab=0.5610, ap=2.8385)
for fid, metric, label, val, field in (
        ("F-FY2020-REVENUE", "revenue", "营业收入（2020 年，同比基数）", B0["revenue"], "revenue"),
        ("F-FY2020-NET-PROFIT", "net_profit_parent", "归母净利润（2020 年）", B0["net"], "net_profit_parent"),
        ("F-FY2020-ADJ-NET-PROFIT", "adjusted_net_profit", "扣非归母净利润（2020 年，同比基数）", B0["adj"], "adjusted_net_profit"),
        ("F-FY2020-TOTAL-PROFIT", "total_profit", "利润总额（2020 年）", B0["total_profit"], "total_profit"),
        ("F-FY2020-INCOME-TAX", "income_tax_expense", "所得税费用（2020 年）", B0["tax"], "income_tax_expense"),
        ("F-FY2020-INTEREST-EXPENSE", "interest_expense", "利息费用（2020 年）", B0["interest"], "interest_expense"),
        ("F-FY2020-EQUITY-PARENT", "equity_parent", "归属于母公司股东权益（2020 年末）", B0["eq"], "equity_parent"),
        ("F-FY2020-CASH", "cash", "货币资金（2020 年末）", B0["cash"], "cash"),
        ("F-FY2020-TFA", "trading_financial_assets", "交易性金融资产（2020 年末）", B0["tfa"], "trading_financial_assets"),
        ("F-FY2020-STDEBT", "short_term_debt", "短期借款（2020 年末）", B0["st"], "short_term_debt"),
        ("F-FY2020-LTDEBT", "long_term_debt", "长期借款（2020 年末）", B0["lt"], "long_term_debt"),
        ("F-FY2020-CPDEBT", "current_portion_noncurrent_liab", "一年内到期的非流动负债（2020 年末）", B0["cp"], "current_portion_noncurrent_liab"),
        ("F-FY2020-BOND", "bonds_payable", "应付债券（2020 年末）", B0["bond"], "bonds_payable"),
        ("F-FY2020-MINORITY", "minority_equity", "少数股东权益（2020 年末）", 0.1, "minority_equity"),
        ("F-FY2020-NOTES-RECV", "notes_receivable", "应收票据（2020 年末）", B0["notes_recv"], "notes_receivable"),
        ("F-FY2020-TRADE-RECV", "trade_receivables", "应收账款（2020 年末）", B0["ar"], "trade_receivables"),
        ("F-FY2020-AR-FINANCING", "receivables_financing", "应收款项融资（2020 年末）", B0["ar_fin"], "receivables_financing"),
        ("F-FY2020-INVENTORY", "inventory", "存货（2020 年末）", B0["inv"], "inventory"),
        ("F-FY2020-CONTRACT-LIAB", "contract_liab", "合同负债（2020 年末）", B0["contract_liab"], "contract_liab"),
        ("F-FY2020-ACCOUNTS-PAYABLE", "accounts_payable", "应付账款（2020 年末）", B0["ap"], "accounts_payable")):
    F(fid, metric, label, round(val * YI, 1), "CNY_million", "FY2020", "FY", "2020-12-31", DISCLOSE["FY2020"],
      ["SRC-FIN-001"], field, notes="仅作同比与平均投入资本计算基数；2020 年营收不计入五年趋势展示。")

# ---------------------------------------------------------------------------
# 2026 前三季 / 单季 / 半年
# ---------------------------------------------------------------------------
Q3 = dict(assets=157.8228, liab=29.261, eq=128.4654, minority=0.096, inv=29.3921, contract_liab=4.3932,
          cash=10.5416, tfa=0.0, st=2.1698, lt=0.0, cp=0.1279, bond=0.0,
          notes_recv=4.4974, ar=43.6007, ar_fin=1.9999, ap=8.8877,
          total_profit=17.8693, tax=1.7382, interest=0.0325,
          oca=5.72, ltei=0.75, inv_prop=0.79, dta=0.99, dtl=1.47)
F("F-2026Q3-REVENUE", "revenue", "营业收入（前三季）", 9269.98, "CNY_million", "2026Q3", "YTD", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-FIN-001"], "revenue", notes="同比 +14.78%。")
F("F-2026Q3-NET-PROFIT", "net_profit_parent", "归母净利润（前三季）", 1612.47, "CNY_million", "2026Q3", "YTD",
  "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], "net_profit_parent", notes="同比 -9.84%。")
F("F-2026Q3-ADJ-NET-PROFIT", "adjusted_net_profit", "扣非归母净利润（前三季）", 1553.0, "CNY_million", "2026Q3", "YTD",
  "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], "adjusted_net_profit", notes="同比 -9.85%。")
F("F-2026Q3-CFO", "cfo", "经营活动现金流量净额（前三季）", 514.33, "CNY_million", "2026Q3", "YTD", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-FIN-001"], "cfo", notes="上年同期 54.39 亿元。")
F("F-2026Q3-CFI", "cfi", "投资活动现金流量净额（前三季）", -242.58, "CNY_million", "2026Q3", "YTD", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-FIN-001"], "cfi")
F("F-2026Q3-CFF", "cff", "筹资活动现金流量净额（前三季）", -615.93, "CNY_million", "2026Q3", "YTD", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-FIN-001"], "cff")
F("F-2026Q3-CAPEX", "capex", "购建长期资产支付的现金（前三季）", 849.0, "CNY_million", "2026Q3", "YTD", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-FIN-001"], "capex")
F("F-2026Q3-GROSS-MARGIN", "gross_margin", "销售毛利率（前三季）", 0.304425, "ratio", "2026Q3", "YTD",
  "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], "gross_margin", notes="上年同期 33.99%、2025 全年 33.56%。")
F("F-2026Q3-SINGLE-REVENUE", "revenue_single_q", "营业收入（单季）", 3253.72, "CNY_million", "2026Q3", "Q", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-FIN-001"], "revenue", notes="单季同比 +15.74%。")
F("F-2026Q3-SINGLE-NET", "net_profit_parent_single_q", "归母净利润（单季）", 478.83, "CNY_million", "2026Q3", "Q", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-FIN-001"], "net_profit_parent", notes="单季同比 -19.05%。")
F("F-2026Q3-SINGLE-ADJ", "adjusted_net_profit_single_q", "扣非归母净利润（单季）", 458.41, "CNY_million", "2026Q3", "Q",
  "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], "adjusted_net_profit")
F("F-2026Q3-SINGLE-GM", "gross_margin_single_q", "销售毛利率（单季）", round((9269.98 * 0.304425 - 6016.26 * 0.32386) / 3253.72, 4),
  "ratio", "2026Q3", "Q", "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], None, status="calculated",
  calculation=dict(formula="（前三季收入×前三季毛利率 − 上半年收入×上半年毛利率）÷ 单季收入",
                   input_fact_ids=["F-2026Q3-REVENUE", "F-2026Q3-GROSS-MARGIN", "F-2026H1-REVENUE",
                                   "F-2026H1-GROSS-MARGIN"]),
  notes="推算值，四舍五入误差约 ±0.1pp。")
F("F-2026H1-REVENUE", "revenue", "营业收入（上半年）", 6016.26, "CNY_million", "2026H1", "H1", "2026-06-30",
  DISCLOSE["2026H1"], ["SRC-FIN-001"], "revenue")
F("F-2026H1-NET", "net_profit_parent", "归母净利润（上半年）", 1133.63, "CNY_million", "2026H1", "H1", "2026-06-30",
  DISCLOSE["2026H1"], ["SRC-FIN-001"], "net_profit_parent", notes="同比 -5.28%。")
F("F-2026H1-ADJ", "adjusted_net_profit", "扣非归母净利润（上半年）", 1094.59, "CNY_million", "2026H1", "H1",
  "2026-06-30", DISCLOSE["2026H1"], ["SRC-FIN-001"], "adjusted_net_profit")
F("F-2026H1-GROSS-MARGIN", "gross_margin", "销售毛利率（上半年）", 0.32386, "ratio", "2026H1", "H1", "2026-06-30",
  DISCLOSE["2026H1"], ["SRC-FIN-001"], "gross_margin", notes="同比下滑约 2.1pp。")
F("F-2026Q3-TOTAL-PROFIT", "total_profit", "利润总额（前三季）", 1786.93, "CNY_million", "2026Q3", "YTD",
  "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], "total_profit")
F("F-2026Q3-INCOME-TAX", "income_tax_expense", "所得税费用（前三季）", 173.82, "CNY_million", "2026Q3", "YTD",
  "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], "income_tax_expense")
F("F-2026Q3-INTEREST-EXPENSE", "interest_expense", "利息费用（前三季）", 3.25, "CNY_million", "2026Q3", "YTD",
  "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], "interest_expense")

# 2026 前三季费用（来自三季报利润表）
for fid, field, label, val in (
        ("F-2026Q3-SELLING", "selling_expense", "销售费用（前三季）", 75.67),
        ("F-2026Q3-ADMIN", "admin_expense", "管理费用（前三季）", 246.46),
        ("F-2026Q3-RD", "rd_expense", "研发费用（前三季）", 515.79),
        ("F-2026Q3-FINANCE", "finance_expense", "财务费用（前三季）", 149.81)):
    F(fid, field, label, val, "CNY_million", "2026Q3", "YTD", "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], field)
F("F-2026Q3-FX-SWING", "finance_expense_swing", "财务费用同比变动（前三季）", 221.96, "CNY_million", "2026Q3", "YTD",
  "2026-09-30", DISCLOSE["2026Q3"], ["SRC-AR-2026Q3"], "quarterly_report", status="reported",
  notes="2026 前三季财务费用 1.4981 亿元，上年同期 -0.7048 亿元，同比增加 2.2196 亿元；季报披露主因汇率变动导致汇兑损失增多。")
F("F-2025Q3-REVENUE", "revenue", "营业收入（2025 前三季）", 8076.37, "CNY_million", "2025Q3", "YTD", "2025-09-30",
  "2025-10-28", ["SRC-FIN-001"], "revenue")
F("F-2025Q3-NET", "net_profit_parent", "归母净利润（2025 前三季）", 1788.38, "CNY_million", "2025Q3", "YTD",
  "2025-09-30", "2025-10-28", ["SRC-FIN-001"], "net_profit_parent")

# 2026Q3 资产负债表
for key, field, label, val in (
        ("TOTAL-ASSETS", "total_assets", "总资产", Q3["assets"]), ("TOTAL-LIAB", "total_liabilities", "总负债", Q3["liab"]),
        ("EQUITY-PARENT", "equity_parent", "归属于母公司股东权益", Q3["eq"]),
        ("MINORITY", "minority_equity", "少数股东权益", Q3["minority"]),
        ("INVENTORY", "inventory", "存货", Q3["inv"]), ("CONTRACT-LIAB", "contract_liab", "合同负债", Q3["contract_liab"]),
        ("CASH", "cash", "货币资金", Q3["cash"]), ("TFA", "trading_financial_assets", "交易性金融资产", Q3["tfa"]),
        ("STDEBT", "short_term_debt", "短期借款", Q3["st"]), ("LTDEBT", "long_term_debt", "长期借款", Q3["lt"]),
        ("CPDEBT", "current_portion_noncurrent_liab", "一年内到期的非流动负债", Q3["cp"]),
        ("BOND", "bonds_payable", "应付债券", Q3["bond"]),
        ("NOTES-RECV", "notes_receivable", "应收票据", Q3["notes_recv"]),
        ("TRADE-RECV", "trade_receivables", "应收账款", Q3["ar"]),
        ("AR-FINANCING", "receivables_financing", "应收款项融资", Q3["ar_fin"]),
        ("ACCOUNTS-PAYABLE", "accounts_payable", "应付账款", Q3["ap"]),
        ("GOODWILL", "goodwill", "商誉", 0.0)):
    F(f"F-2026Q3-{key}", field, label, round(val * YI, 1), "CNY_million", "2026Q3", "Q", "2026-09-30",
      DISCLOSE["2026Q3"], ["SRC-FIN-001"], field)
for key, field, label, val in (
        ("OCA", "other_current_assets", "其他流动资产", Q3["oca"]),
        ("LTEI", "long_term_equity_invest", "长期股权投资", Q3["ltei"]),
        ("INV-PROP", "investment_property", "投资性房地产", Q3["inv_prop"]),
        ("DTA", "deferred_tax_assets", "递延所得税资产", Q3["dta"]),
        ("DTL", "deferred_tax_liabilities", "递延所得税负债", Q3["dtl"])):
    F(f"F-2026Q3-{key}", field, label, round(val * YI, 1), "CNY_million", "2026Q3", "Q", "2026-09-30",
      DISCLOSE["2026Q3"], ["SRC-FIN-001"], field, confidence="medium",
      notes="取自 2026 年三季报合并资产负债表；其他流动资产构成未逐项披露。")

# 资产负债率（报告值）
for y, v in (("FY2021", 0.1482), ("FY2022", 0.1453), ("FY2023", 0.1306), ("FY2024", 0.1534), ("FY2025", 0.1849)):
    F(f"F-{y}-DEBT-RATIO", "debt_to_assets", "资产负债率", v, "ratio", y, "FY", f"{y.replace('FY', '')}-12-31",
      DISCLOSE[y], ["SRC-FIN-001"], "debt_to_assets")
F("F-2026Q3-DEBT-RATIO", "debt_to_assets", "资产负债率", 0.1854, "ratio", "2026Q3", "Q", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-FIN-001"], "debt_to_assets")

# ---------------------------------------------------------------------------
# 净现金 / 有息负债 / 投入资本 / NOPAT / ROIC（计算值）
# ---------------------------------------------------------------------------
def debt_sum(b):
    return b["st"] + b["lt"] + b["cp"] + b["bond"]

def net_cash_block(prefix, period, ptype, data_date, disc, b, cash_extra=None):
    debt = debt_sum(b)
    nc = b["cash"] + b["tfa"] - debt
    F(prefix + "-INTEREST-DEBT", "interest_bearing_debt", "有息负债合计", round(debt * YI, 1), "CNY_million",
      period, ptype, data_date, disc, ["SRC-FIN-001"], None, status="calculated",
      calculation=dict(formula="短期借款+长期借款+一年内到期的非流动负债+应付债券",
                       input_fact_ids=[f"{prefix}-STDEBT", f"{prefix}-LTDEBT", f"{prefix}-CPDEBT", f"{prefix}-BOND"]))
    F(prefix + "-NET-CASH", "net_cash", "净现金（货币资金+交易性金融资产−有息负债）", round(nc * YI, 1),
      "CNY_million", period, ptype, data_date, disc, ["SRC-FIN-001"], None, status="calculated",
      calculation=dict(formula="货币资金+交易性金融资产−短期借款−长期借款−一年内到期的非流动负债−应付债券",
                       input_fact_ids=[f"{prefix}-CASH", f"{prefix}-TFA", f"{prefix}-STDEBT", f"{prefix}-LTDEBT",
                                       f"{prefix}-CPDEBT", f"{prefix}-BOND"]),
      notes="不把其他流动资产、长期股权投资、投资性房地产计入净现金，避免把未经逐项披露的资产当作现金。")
    return nc, debt

NC = {}
NC["FY2020"] = net_cash_block("F-FY2020", "FY2020", "FY", "2020-12-31", DISCLOSE["FY2020"],
                              dict(st=3.7014, lt=0.0226, cp=0.0453, bond=0.0, cash=2.9346, tfa=0.0))
for y in FY:
    nc, debt = net_cash_block(f"F-{y}", y, "FY", f"{y.replace('FY', '')}-12-31", DISCLOSE[y], BAL[y])
    NC[y] = (nc, debt)
nc_q3, debt_q3 = net_cash_block("F-2026Q3", "2026Q3", "Q", "2026-09-30", DISCLOSE["2026Q3"], Q3)
NC["2026Q3"] = (nc_q3, debt_q3)

IC = {}
IC["FY2020"] = B0["eq"] + 0.1 + (B0["st"] + B0["lt"] + B0["cp"] + B0["bond"]) - B0["cash"] - B0["tfa"]
NOPAT = {}

def nopat_block(prefix, period, ptype, data_date, disc, tp, tax, interest):
    F(prefix + "-EBIT", "ebit", "息税前利润（EBIT）", round((tp + interest) * YI, 1), "CNY_million", period, ptype,
      data_date, disc, ["SRC-FIN-001"], None, status="calculated",
      calculation=dict(formula="利润总额+利息费用", input_fact_ids=[f"{prefix}-TOTAL-PROFIT", f"{prefix}-INTEREST-EXPENSE"]))
    eff = tax / tp
    np_ = (tp + interest) * (1 - eff)
    F(prefix + "-EFFECTIVE-TAX", "effective_tax_rate", "实际所得税率", round(eff, 4), "ratio", period, ptype,
      data_date, disc, ["SRC-FIN-001"], None, status="calculated",
      calculation=dict(formula="所得税费用 ÷ 利润总额",
                       input_fact_ids=[f"{prefix}-INCOME-TAX", f"{prefix}-TOTAL-PROFIT"]))
    F(prefix + "-NOPAT", "nopat", "税后经营利润（NOPAT）", round(np_ * YI, 1), "CNY_million", period, ptype,
      data_date, disc, ["SRC-FIN-001"], None, status="calculated",
      calculation=dict(formula="EBIT ×（1−实际所得税率）",
                       input_fact_ids=[f"{prefix}-EBIT", f"{prefix}-EFFECTIVE-TAX"]),
      notes="实际税率=所得税费用÷利润总额；NOPAT=EBIT×(1−实际税率)。")
    return np_

NOPAT["FY2020"] = nopat_block("F-FY2020", "FY2020", "FY", "2020-12-31", DISCLOSE["FY2020"],
                              B0["total_profit"], B0["tax"], B0["interest"])
for y, d in FY.items():
    NOPAT[y] = nopat_block(f"F-{y}", y, "FY", f"{y.replace('FY', '')}-12-31", DISCLOSE[y],
                           d["total_profit"], d["tax"], d["interest"])
    IC[y] = d["eq"] + MINORITY[y] + debt_sum(BAL[y]) - BAL[y]["cash"] - BAL[y]["tfa"]
IC["2026Q3"] = Q3["eq"] + Q3["minority"] + debt_sum(Q3) - Q3["cash"] - Q3["tfa"]

for y in FY:
    F(f"F-{y}-INVESTED-CAPITAL", "invested_capital", "投入资本（期末）", round(IC[y] * YI, 1), "CNY_million", y, "FY",
      f"{y.replace('FY', '')}-12-31", DISCLOSE[y], ["SRC-FIN-001"], None, status="calculated",
      calculation=dict(formula="归母权益+少数股东权益+有息负债−货币资金−交易性金融资产",
                       input_fact_ids=[f"F-{y}-EQUITY-PARENT", f"F-{y}-MINORITY", f"F-{y}-INTEREST-DEBT",
                                       f"F-{y}-CASH", f"F-{y}-TFA"]),
      notes=f"投入资本 {IC[y]:.2f} 亿元。")
F("F-FY2020-INVESTED-CAPITAL", "invested_capital", "投入资本（2020 年末）", round(IC["FY2020"] * YI, 1), "CNY_million",
  "FY2020", "FY", "2020-12-31", DISCLOSE["FY2020"], ["SRC-FIN-001"], None, status="calculated",
  calculation=dict(formula="归母权益+少数股东权益+有息负债−货币资金−交易性金融资产",
                   input_fact_ids=["F-FY2020-EQUITY-PARENT", "F-FY2020-MINORITY", "F-FY2020-INTEREST-DEBT",
                                   "F-FY2020-CASH", "F-FY2020-TFA"]))
F("F-2026Q3-INVESTED-CAPITAL", "invested_capital", "投入资本（2026Q3 末）", round(IC["2026Q3"] * YI, 1), "CNY_million",
  "2026Q3", "Q", "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], None, status="calculated",
  calculation=dict(formula="归母权益+少数股东权益+有息负债−货币资金−交易性金融资产",
                   input_fact_ids=["F-2026Q3-EQUITY-PARENT", "F-2026Q3-MINORITY", "F-2026Q3-INTEREST-DEBT",
                                   "F-2026Q3-CASH", "F-2026Q3-TFA"]))

roic_vals = {}
for y in FY:
    prev = f"FY{int(y[2:]) - 1}"
    avg_ic = (IC[y] + IC[prev]) / 2
    r = NOPAT[y] / avg_ic
    roic_vals[y] = r
    F(f"F-{y}-ROIC", "roic", "投入资本回报率（NOPAT ÷ 平均投入资本）", round(r, 4), "ratio", y, "FY",
      f"{y.replace('FY', '')}-12-31", DISCLOSE[y], ["SRC-FIN-001"], None, status="calculated",
      calculation=dict(formula="NOPAT ÷（（期初投入资本+期末投入资本）÷2）",
                       input_fact_ids=[f"F-{y}-NOPAT", f"F-{y}-INVESTED-CAPITAL", f"F-{prev}-INVESTED-CAPITAL"]),
      notes=f"平均投入资本 {avg_ic:.2f} 亿元（净额口径，已扣货币资金与交易性金融资产）。")
avg_roic = sum(roic_vals.values()) / len(roic_vals)
F("F-ROIC-5Y-AVG", "roic_5y_avg", "五年平均 ROIC（2021–2025）", round(avg_roic, 4), "ratio", "FY2021-FY2025", "FY",
  "2025-12-31", DISCLOSE["FY2025"], ["SRC-FIN-001"], None, status="calculated",
  calculation=dict(formula="2021–2025 五个年度 ROIC 的算术平均",
                   input_fact_ids=[f"F-FY{y}-ROIC" for y in ("2021", "2022", "2023", "2024", "2025")]),
  notes="净额口径（扣除货币资金与交易性金融资产）的平均水平。")
dnopat = NOPAT["FY2025"] - NOPAT["FY2020"]
dic = IC["FY2025"] - IC["FY2020"]
incr_roic = dnopat / dic
F("F-ROIC-INCR-5Y", "incremental_roic", "五年增量投入资本回报（ΔNOPAT ÷ Δ投入资本）", round(incr_roic, 4), "ratio",
  "FY2020-FY2025", "FY", "2025-12-31", DISCLOSE["FY2025"], ["SRC-FIN-001"], None, status="calculated",
  calculation=dict(formula="（2025 年 NOPAT − 2020 年 NOPAT）÷（2025 年末投入资本 − 2020 年末投入资本）",
                   input_fact_ids=["F-FY2025-NOPAT", "F-FY2020-NOPAT", "F-FY2025-INVESTED-CAPITAL",
                                   "F-FY2020-INVESTED-CAPITAL"]),
  notes=f"ΔNOPAT {dnopat:.2f} 亿元 ÷ Δ投入资本 {dic:.2f} 亿元（约 45 亿元）。")
F("F-CAPEX-5Y-AVG", "capex_5y_avg", "五年平均资本开支", round(sum(FY[y]["capex"] for y in FY) / 5 * YI, 1),
  "CNY_million", "FY2021-FY2025", "FY", "2025-12-31", DISCLOSE["FY2025"], ["SRC-FIN-001"], None, status="calculated",
  calculation=dict(formula="2021–2025 购建长期资产现金的算术平均",
                   input_fact_ids=[f"F-FY{y}-CAPEX" for y in ("2021", "2022", "2023", "2024", "2025")]),
  notes="五年均值约 4.33 亿元，高于 2025 年折旧摊销 3.77 亿元；2025 年起 capex 跳升至 9.13 亿元。")

# ---------------------------------------------------------------------------
# 营运资本、现金流质量、一美元检验（计算值）
# ---------------------------------------------------------------------------
WC = {}
WC["FY2020"] = B0["notes_recv"] + B0["ar"] + B0["ar_fin"] + B0["inv"] - B0["ap"] - B0["contract_liab"]
for y, d in FY.items():
    WC[y] = d["notes_recv"] + d["ar"] + d["ar_fin"] + d["inv"] - d["ap"] - d["contract_liab"]
WC["2026Q3"] = Q3["notes_recv"] + Q3["ar"] + Q3["ar_fin"] + Q3["inv"] - Q3["ap"] - Q3["contract_liab"]
for y in list(FY) + ["FY2020"]:
    prefix = f"F-{y}"
    ids = [f"{prefix}-NOTES-RECV", f"{prefix}-TRADE-RECV", f"{prefix}-AR-FINANCING", f"{prefix}-INVENTORY",
           f"{prefix}-ACCOUNTS-PAYABLE", f"{prefix}-CONTRACT-LIAB"]
    F(prefix + "-WORKING-CAPITAL", "working_capital", "经营性营运资本", round(WC[y] * YI, 1), "CNY_million", y, "FY",
      f"{y.replace('FY', '')}-12-31", DISCLOSE[y], ["SRC-FIN-001"], None, status="calculated",
      calculation=dict(formula="应收票据+应收账款+应收款项融资+存货−应付账款−合同负债", input_fact_ids=ids),
      notes="不扣预付款项（未计入）。")
F("F-2026Q3-WORKING-CAPITAL", "working_capital", "经营性营运资本（2026Q3 末）", round(WC["2026Q3"] * YI, 1),
  "CNY_million", "2026Q3", "Q", "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], None, status="calculated",
  calculation=dict(formula="应收票据+应收账款+应收款项融资+存货−应付账款−合同负债",
                   input_fact_ids=["F-2026Q3-NOTES-RECV", "F-2026Q3-TRADE-RECV", "F-2026Q3-AR-FINANCING",
                                   "F-2026Q3-INVENTORY", "F-2026Q3-ACCOUNTS-PAYABLE", "F-2026Q3-CONTRACT-LIAB"]))
dwc_5y = WC["FY2025"] - WC["FY2020"]
drev_5y = FY["FY2025"]["revenue"] - B0["revenue"]
F("F-WC-5Y-INCREMENT", "working_capital_increase", "五年营运资本增加（2020→2025）", round(dwc_5y * YI, 1),
  "CNY_million", "FY2020-FY2025", "FY", "2025-12-31", DISCLOSE["FY2025"], ["SRC-FIN-001"], None, status="calculated",
  calculation=dict(formula="2025 年末营运资本 − 2020 年末营运资本",
                   input_fact_ids=["F-FY2025-WORKING-CAPITAL", "F-FY2020-WORKING-CAPITAL"]),
  notes=f"占同期营业收入增量 {drev_5y:.2f} 亿元的 {dwc_5y / drev_5y:.1%}。")
F("F-WC-5Y-RATIO", "working_capital_intensity", "营运资本增量 ÷ 收入增量（2020→2025）", round(dwc_5y / drev_5y, 4),
  "ratio", "FY2020-FY2025", "FY", "2025-12-31", DISCLOSE["FY2025"], ["SRC-FIN-001"], None, status="calculated",
  calculation=dict(formula="五年营运资本增加 ÷ 五年营业收入增加",
                   input_fact_ids=["F-WC-5Y-INCREMENT", "F-FY2025-REVENUE", "F-FY2020-REVENUE"]))
F("F-WC-2025-INCREMENT", "working_capital_increase", "2025 年营运资本增加", round((WC["FY2025"] - WC["FY2024"]) * YI, 1),
  "CNY_million", "FY2025", "FY", "2025-12-31", DISCLOSE["FY2025"], ["SRC-FIN-001"], None, status="calculated",
  calculation=dict(formula="2025 年末营运资本 − 2024 年末营运资本",
                   input_fact_ids=["F-FY2025-WORKING-CAPITAL", "F-FY2024-WORKING-CAPITAL"]))

# 净现比（CFO ÷ 归母净利）与自由现金流
for y in list(FY) + ["2026Q3"]:
    if y == "2026Q3":
        F("F-2026Q3-CFO-NP", "cfo_to_net_profit", "净现比（前三季 CFO ÷ 归母净利）", round(514.33 / 1612.47, 3), "ratio",
          "2026Q3", "YTD", "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], None, status="calculated",
          calculation=dict(formula="经营活动现金流净额 ÷ 归母净利润",
                           input_fact_ids=["F-2026Q3-CFO", "F-2026Q3-NET-PROFIT"]))
        F("F-2026Q3-FCF", "free_cash_flow", "自由现金流（前三季 CFO − 资本开支）", round(514.33 - 849.0, 1),
          "CNY_million", "2026Q3", "YTD", "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], None, status="calculated",
          calculation=dict(formula="经营活动现金流净额 − 购建长期资产支付的现金",
                           input_fact_ids=["F-2026Q3-CFO", "F-2026Q3-CAPEX"]))
    else:
        d = FY[y]
        F(f"F-{y}-CFO-NP", "cfo_to_net_profit", "净现比（CFO ÷ 归母净利）", round(d["cfo"] / d["net"], 3), "ratio", y, "FY",
          f"{y.replace('FY', '')}-12-31", DISCLOSE[y], ["SRC-FIN-001"], None, status="calculated",
          calculation=dict(formula="经营活动现金流净额 ÷ 归母净利润",
                           input_fact_ids=[f"F-{y}-CFO", f"F-{y}-NET-PROFIT"]))
        F(f"F-{y}-FCF", "free_cash_flow", "自由现金流（CFO − 资本开支）", round((d["cfo"] - d["capex"]) * YI, 1),
          "CNY_million", y, "FY", f"{y.replace('FY', '')}-12-31", DISCLOSE[y], ["SRC-FIN-001"], None, status="calculated",
          calculation=dict(formula="经营活动现金流净额 − 购建长期资产支付的现金",
                           input_fact_ids=[f"F-{y}-CFO", f"F-{y}-CAPEX"]))
fcf5 = sum(FY[y]["cfo"] - FY[y]["capex"] for y in FY)
F("F-FCF-5Y-SUM", "free_cash_flow_5y", "五年累计自由现金流（2021–2025）", round(fcf5 * YI, 1), "CNY_million",
  "FY2021-FY2025", "FY", "2025-12-31", DISCLOSE["FY2025"], ["SRC-FIN-001"], None, status="calculated",
  calculation=dict(formula="2021–2025 各年自由现金流之和",
                   input_fact_ids=[f"F-FY{y}-FCF" for y in ("2021", "2022", "2023", "2024", "2025")]),
  notes=f"占五年累计归母净利 82.70 亿元的 {fcf5 / 82.7022:.1%}。")
F("F-FCF-5Y-RATIO", "free_cash_flow_yield_5y", "五年累计自由现金流 ÷ 累计归母净利", round(fcf5 / 82.7022, 4),
  "ratio", "FY2021-FY2025", "FY", "2025-12-31", DISCLOSE["FY2025"], ["SRC-FIN-001"], None, status="calculated",
  calculation=dict(formula="五年累计自由现金流 ÷ 五年累计归母净利润", input_fact_ids=["F-FCF-5Y-SUM"]))

# 一美元检验：2020-12-31 → 2026-12-16 与 2020-12-31 → 2025-12-31
div5 = 6.07 + 3.03 + 4.95 + 6.23 + 8.00
F("F-DIV-5Y-SUM", "dividend_5y_sum", "五年累计现金分红（2021–2025）", round(div5 * YI, 1), "CNY_million",
  "FY2021-FY2025", "FY", "2025-12-31", "2026-05-06", ["SRC-FIN-001", "SRC-DIV-2026"], None, status="calculated",
  calculation=dict(formula="2021–2025 年度现金分红（含中期）合计 6.07+3.03+4.95+6.23+8.00 亿元",
                   input_fact_ids=["F-FY2025-DIV-TOTAL"]),
  notes="2025 年度为 10 派 10 元（含税）合计 8.00 亿元、分红率 33.43%。")
retained = 82.7022 - div5
F("F-RETAINED-5Y", "retained_earnings_5y", "五年累计留存收益（归母净利 − 现金分红）", round(retained * YI, 1),
  "CNY_million", "FY2021-FY2025", "FY", "2025-12-31", "2026-05-06", ["SRC-FIN-001", "SRC-DIV-2026"], None,
  status="calculated", calculation=dict(formula="五年累计归母净利 82.70 亿元 − 五年累计现金分红 28.28 亿元",
                                        input_fact_ids=["F-DIV-5Y-SUM", "F-FCF-5Y-SUM"]),
  notes="留存 54.42 亿元。")
F("F-ONE-DOLLAR-2026", "one_dollar_test", "一美元检验（2020-12-31 → 2026-12-16）", 5.61, "multiple", "2020-2026",
  "POINT", "2026-12-16", "2026-12-16", ["SRC-MKT-002", "SRC-FIN-001"], None, status="calculated",
  calculation=dict(formula="（2026-12-16 总市值 − 2020-12-31 总市值）÷ 五年累计留存收益",
                   input_fact_ids=["F-MKT-CAP", "F-MKT-CAP-2020", "F-RETAINED-5Y"]),
  notes="（542.53−237.20）÷ 54.42 = 5.61 倍；期间 PE 由 23.4 倍到 24.5 倍，估值基本持平。")
F("F-ONE-DOLLAR-2025", "one_dollar_test", "一美元检验（2020-12-31 → 2025-12-31）", 8.06, "multiple", "2020-2025",
  "POINT", "2025-12-31", "2026-01-05", ["SRC-MKT-002", "SRC-FIN-001"], None, status="calculated",
  calculation=dict(formula="（2025-12-31 总市值 − 2020-12-31 总市值）÷ 五年累计留存收益",
                   input_fact_ids=["F-MKT-CAP-2025", "F-MKT-CAP-2020", "F-RETAINED-5Y"]),
  notes="（676.08−237.20）÷ 54.42 = 8.06 倍；2026 年内股价回落使该倍数降到 5.61 倍。")

# ---------------------------------------------------------------------------
# 股东盈余（owner earnings）——2021–2025 与五年均值
# ---------------------------------------------------------------------------
oe = {}
for y in FY:
    d = FY[y]
    prev = f"FY{int(y[2:]) - 1}"
    dwc = WC[y] - WC[prev]
    oe[y] = d["net"] + d["dep"] + d["amort"] - (d["dep"] + d["amort"]) - dwc
    F(f"F-{y}-OWNER-EARNINGS", "owner_earnings", "股东盈余（净利润+折旧摊销−维持性资本开支−营运资本增加）",
      round(oe[y] * YI, 1), "CNY_million", y, "FY", f"{y.replace('FY', '')}-12-31", DISCLOSE[y], ["SRC-FIN-001"], None,
      status="calculated",
      calculation=dict(formula="归母净利+折旧+摊销−维持性资本开支（以折旧摊销近似）−当年营运资本增加",
                       input_fact_ids=[f"F-{y}-NET-PROFIT", f"F-{y}-DEP", f"F-{y}-AMORT",
                                       f"F-{y}-WORKING-CAPITAL", f"F-{prev}-WORKING-CAPITAL"]),
      notes=f"当年营运资本增加 {dwc:.2f} 亿元；维持性资本开支以折旧摊销近似。")
oe_avg = sum(oe.values()) / 5
F("F-OWNER-EARNINGS-5Y-AVG", "owner_earnings_5y_avg", "五年平均股东盈余（2021–2025）", round(oe_avg * YI, 1),
  "CNY_million", "FY2021-FY2025", "FY", "2025-12-31", DISCLOSE["FY2025"], ["SRC-FIN-001"], None, status="calculated",
  calculation=dict(formula="2021–2025 五个年度股东盈余的算术平均",
                   input_fact_ids=[f"F-FY{y}-OWNER-EARNINGS" for y in ("2021", "2022", "2023", "2024", "2025")]),
  notes="五年均值显著低于 2025 年单年值，原因是 2022 与 2024 年营运资本大幅占用现金。")

# ---------------------------------------------------------------------------
# 分红、回购、员工持股
# ---------------------------------------------------------------------------
F("F-FY2025-DIV-TOTAL", "dividend_total", "2025 年度现金分红总额（含税）", 800.0, "CNY_million", "FY2025", "FY",
  "2025-12-31", "2026-05-06", ["SRC-DIV-2026"], "dividend",
  notes="每 10 股派 10.00 元（每股 1.00 元），分红率 33.43%；同时每 10 股转增 4.5 股。")
F("F-FY2025-DPS", "dividend_per_share", "每股股利（2025 年度，含税）", 1.00, "CNY_per_share", "FY2025", "FY",
  "2025-12-31", "2026-05-06", ["SRC-DIV-2026"], "dividend",
  notes="按 46.77 元收盘价计，静态股息率约 2.1%；2026 年半年报未派现（中期无分红）。")
F("F-DIV-2024", "dividend_total", "2024 年度现金分红总额（含税）", 623.0, "CNY_million", "FY2024", "FY",
  "2024-12-31", "2025-04-25", ["SRC-FIN-001"], "dividend_per_share",
  notes="中期 0.38 元/股（3.03 亿元）+ 年度 0.40 元/股（3.19 亿元），分红率 31.0%。")
F("F-DIV-2021", "dividend_total", "2021 年度现金分红总额（含税）", 607.0, "CNY_million", "FY2021", "FY",
  "2021-12-31", "2022-04-15", ["SRC-FIN-001"], "dividend_per_share",
  notes="中期 0.38 元 + 年度 0.38 元，分红率 57.6%。")
F("F-BUYBACK-2022", "buyback", "2022 年回购股份", 482.0, "10000_share", "2022", "FY", "2022-12-31", "2022-12-31",
  ["SRC-FIN-001"], "buyback", notes="4,820,000 股、均价约 20.70 元、约 9,979 万元，全部用于 2022 年员工持股计划。")
F("F-BUYBACK-2023", "buyback", "2023 年回购股份", 235.1, "10000_share", "2023", "FY", "2023-12-31", "2023-12-31",
  ["SRC-FIN-001"], "buyback", notes="2,351,000 股、均价约 32.96 元、约 7,748.4 万元，用于 2023 与 2025 年员工持股计划。")

# ---------------------------------------------------------------------------
# 分产品 / 分地区
# ---------------------------------------------------------------------------
SEG = [
    ("MOLD", "轮胎模具", "segment_revenue_mold", "segment_gross_margin_mold",
     {"FY2021": (33.575, 0.3607), "FY2022": (32.740, 0.3805), "FY2023": (37.901, 0.4306),
      "FY2024": (46.515, 0.3959), "FY2025": (55.092, 0.3998)}),
    ("LARGE", "大型零部件", "segment_revenue_large", "segment_gross_margin_large",
     {"FY2021": (24.411, 0.1743), "FY2022": (30.408, 0.1684), "FY2023": (27.697, 0.2341),
      "FY2024": (33.322, 0.2567), "FY2025": (39.643, 0.2158)}),
    ("CNC", "数控机床", "segment_revenue_cnc", "segment_gross_margin_cnc",
     {"FY2022": (1.457, 0.3160), "FY2023": (3.085, 0.2464), "FY2024": (3.988, 0.2732),
      "FY2025": (9.675, 0.2640)}),
]
for key, label, rmetric, gmetric, series in SEG:
    for y, (rev, gm) in series.items():
        F(f"F-{y}-SEG-{key}-REV", rmetric, f"{label}收入", round(rev * YI, 1), "CNY_million", y, "FY",
          f"{y.replace('FY', '')}-12-31", DISCLOSE[y], ["SRC-FIN-001"], "segment_revenue")
        F(f"F-{y}-SEG-{key}-GM", gmetric, f"{label}毛利率", gm, "ratio", y, "FY",
          f"{y.replace('FY', '')}-12-31", DISCLOSE[y], ["SRC-FIN-001"], "segment_gross_margin")
F("F-FY2025-SEG-OTHER-REV", "segment_revenue_other", "其他业务收入", 637.5, "CNY_million", "FY2025", "FY",
  "2025-12-31", DISCLOSE["FY2025"], ["SRC-FIN-001"], "segment_revenue")
F("F-2026H1-SEG-MOLD-REV", "segment_revenue", "轮胎模具收入（上半年）", 3144.6, "CNY_million", "2026H1", "H1",
  "2026-06-30", DISCLOSE["2026H1"], ["SRC-FIN-001"], "segment_revenue", notes="同比 +19.66%。")
F("F-2026H1-SEG-MOLD-GM", "segment_gross_margin", "轮胎模具毛利率（上半年）", 0.3649, "ratio", "2026H1", "H1",
  "2026-06-30", DISCLOSE["2026H1"], ["SRC-FIN-001"], "segment_gross_margin", notes="同比 −3.72pp。")
F("F-2026H1-SEG-LARGE-REV", "segment_revenue", "大型零部件收入（上半年）", 2013.8, "CNY_million", "2026H1", "H1",
  "2026-06-30", DISCLOSE["2026H1"], ["SRC-FIN-001"], "segment_revenue", notes="同比 +3.42%。")
F("F-2026H1-SEG-LARGE-GM", "segment_gross_margin", "大型零部件毛利率（上半年）", 0.1994, "ratio", "2026H1", "H1",
  "2026-06-30", DISCLOSE["2026H1"], ["SRC-FIN-001"], "segment_gross_margin", notes="同比 −4.36pp。")
F("F-2026H1-SEG-CNC-REV", "segment_revenue", "数控机床收入（上半年）", 382.6, "CNY_million", "2026H1", "H1",
  "2026-06-30", DISCLOSE["2026H1"], ["SRC-FIN-001"], "segment_revenue", notes="同比 −24.46%。")
F("F-FY2025-REG-DOM", "region_revenue_dom", "境内收入（2025 年）", 6417.0, "CNY_million", "FY2025", "FY", "2025-12-31",
  DISCLOSE["FY2025"], ["SRC-FIN-001"], "region_revenue", notes="占营业收入 57.93%。")
F("F-FY2025-REG-EXP", "region_revenue_exp", "境外收入（2025 年）", 4661.0, "CNY_million", "FY2025", "FY", "2025-12-31",
  DISCLOSE["FY2025"], ["SRC-FIN-001"], "region_revenue", notes="占营业收入 42.07%。")
F("F-2026H1-REG-DOM-GM", "region_gross_margin_dom", "境内业务毛利率（上半年）", 0.2693, "ratio", "2026H1", "H1",
  "2026-06-30", DISCLOSE["2026H1"], ["SRC-FIN-001"], "region_gross_margin", notes="境内收入 31.18 亿元。")
F("F-2026H1-REG-EXP-GM", "region_gross_margin_exp", "境外业务毛利率（上半年）", 0.3649, "ratio", "2026H1", "H1",
  "2026-06-30", DISCLOSE["2026H1"], ["SRC-FIN-001"], "region_gross_margin",
  notes="境外收入 27.68 亿元、同比 +24.56%，毛利率高于境内约 9.6pp。")

# ---------------------------------------------------------------------------
# 客户 / 供应商 / 关联交易 / 研发 / 员工
# ---------------------------------------------------------------------------
F("F-FY2025-TOP5-CUST", "top5_customer_sales", "前五名客户销售额合计", 3800.0, "CNY_million", "FY2025", "FY",
  "2025-12-31", DISCLOSE["FY2025"], ["SRC-AR-2025"], "annual_report",
  notes="占营业收入 34.29%；客户一 13.82 亿元（12.48%），客户二 8.53 亿元（7.70%）为关联方山东豪迈机械制造有限公司。")
F("F-FY2025-TOP5-SUP", "top5_supplier_purchases", "前五名供应商采购额合计", 1976.0, "CNY_million", "FY2025", "FY",
  "2025-12-31", DISCLOSE["FY2025"], ["SRC-AR-2025"], "annual_report",
  notes="占年度采购总额 26.13%；供应商一 9.53 亿元（12.60%）为关联方山东豪迈机械制造有限公司。")
F("F-FY2025-RPT-PURCHASE", "related_party_purchase", "向山东豪迈机械制造有限公司采购额", 953.0, "CNY_million",
  "FY2025", "FY", "2025-12-31", DISCLOSE["FY2025"], ["SRC-AR-2025"], "annual_report",
  notes="占年度采购总额 12.60%；其中焊接件及加工费 7.79 亿元（占同类交易 80.32%）、机械产品 0.88 亿元。")
F("F-FY2025-RPT-SALES", "related_party_sales", "向山东豪迈机械制造有限公司销售额", 853.0, "CNY_million", "FY2025",
  "FY", "2025-12-31", DISCLOSE["FY2025"], ["SRC-AR-2025"], "annual_report",
  notes="占营业收入 7.70%；含原材料/铸件等 8.24 亿元、机械产品 0.18 亿元、水电 0.06 亿元、加工费 0.05 亿元；年度内多次超出授权额度后补充审议。")
F("F-FY2025-RD", "rd_expense", "研发投入（2025 年）", 658.0, "CNY_million", "FY2025", "FY", "2025-12-31",
  DISCLOSE["FY2025"], ["SRC-AR-2025"], "annual_report", notes="占营业收入 5.94%。")
F("F-FY2025-EMPLOYEES", "employee_count", "员工总数（2025 年末）", 18383, "count", "FY2025", "FY", "2025-12-31",
  DISCLOSE["FY2025"], ["SRC-AR-2025"], "annual_report", notes="2023 年末为 13,553 人，两年增加 35.6%。")
F("F-FY2023-EMPLOYEES", "employee_count", "员工总数（2023 年末）", 13553, "count", "FY2023", "FY", "2023-12-31",
  DISCLOSE["FY2023"], ["SRC-FIN-001"], "annual_report")
F("F-FY2025-RD-STAFF", "rd_headcount", "研发人员数量（2025 年末）", 1925, "count", "FY2025", "FY", "2025-12-31",
  DISCLOSE["FY2025"], ["SRC-AR-2025"], "annual_report", notes="占员工总数 10.47%。")
F("F-FY2025-SELF-USE-EQUIP", "self_use_equipment", "自产自用设备金额（2025 年）", 459.0, "CNY_million", "FY2025", "FY",
  "2025-12-31", DISCLOSE["FY2025"], ["SRC-AR-2025"], "annual_report", notes="同比增长约 140%，模具产线在用机床自制率近 80%（券商口径）。")
F("F-FY2025-CAST-EXPANSION", "capacity_expansion", "铸造扩产项目（6.5 万吨）", 6.5, "10000_ton", "FY2025", "FY",
  "2025-12-31", DISCLOSE["FY2025"], ["SRC-AR-2025"], "annual_report", notes="2025 年下半年调试运行；2025 年铸造产能 30 余万吨。")
F("F-2026-CAPEX-RIZHAO", "capex_plan_rizhao", "日照高端装备关键零部件项目投资额", 2212.0, "CNY_million", "2026", "FY",
  "2026-11-12", "2026-11-12", ["SRC-IR-2026"], "investor_relations", notes="面向风电等能源装备零部件；2026 年在建/规划。")
F("F-2026-CAPEX-VULC", "capex_plan_vulc", "高端轮胎绿色硫化装备及关键部件产业化项目投资额", 711.0, "CNY_million", "2026",
  "FY", "2026-11-12", "2026-11-12", ["SRC-IR-2026"], "investor_relations")
F("F-2026-SHARE-CAPITAL-WF", "capex_plan_wf", "潍坊奎文高性能子午线轮胎模具项目注册资本", 600.0, "CNY_million", "2026",
  "FY", "2026-11-12", "2026-11-12", ["SRC-IR-2026"], "investor_relations", notes="山东豪迈模具有限公司，注册资本 6 亿元。")
F("F-2026Q3-VULC-REV", "segment_revenue", "硫化机业务收入（2026 年 1-9 月）", 500.0, "CNY_million", "2026Q3", "YTD",
  "2026-09-30", "2026-11-12", ["SRC-IR-2026"], "investor_relations", notes="公司口径「超过 5 亿元」，为收入下限。")
F("F-FY2025-SUB-CNC-REV", "subsidiary_revenue", "子公司山东豪迈数控机床营业收入（2025 年）", 1804.0, "CNY_million",
  "FY2025", "FY", "2025-12-31", DISCLOSE["FY2025"], ["SRC-AR-2025"], "annual_report", notes="净利润 3.45 亿元。")

# ---------------------------------------------------------------------------
# 股东结构 / 质押 / 发行
# ---------------------------------------------------------------------------
F("F-2026Q3-SHARES", "shares_outstanding", "总股本", 1160000000, "count", "2026Q3", "Q", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-FIN-001"], "shares_outstanding", notes="10 转 4.5 后总股本 11.6 亿股。")
F("F-2026Q3-SHARE-ZHANG", "shareholding", "张恭运持股比例", 0.3025, "ratio", "2026Q3", "Q", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-AR-2026Q3"], "shareholder_structure",
  notes="350,925,793 股（转增后），控股股东、实际控制人、董事长；无质押。")
F("F-2026Q3-SHARE-LIU", "shareholding", "柳胜军持股比例", 0.1348, "ratio", "2026Q3", "Q", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-AR-2026Q3"], "shareholder_structure", notes="156,375,280 股。")
F("F-2026Q3-SHARE-LIUXIA", "shareholding", "刘霞持股比例", 0.0672, "ratio", "2026Q3", "Q", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-AR-2026Q3"], "shareholder_structure", notes="78,006,375 股。")
F("F-2026Q3-SHARE-XU", "shareholding", "徐华兵持股比例", 0.0306, "ratio", "2026Q3", "Q", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-AR-2026Q3"], "shareholder_structure",
  notes="35,477,818 股（转增后）；持股 3% 以上自然人股东，未查实为董监高或一致行动人。")
F("F-2026Q3-SHARE-TOP10", "shareholding", "前十名股东合计持股比例", 0.6283, "ratio", "2026Q3", "Q", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-AR-2026Q3"], "shareholder_structure",
  notes="含大成高鑫股票基金 2.27%、社保 114 组合 1.94%、香港中央结算 1.90%、基本养老 15012 组合 1.13%。")
F("F-FY2025-PLEDGE", "pledge_ratio", "控股股东质押股份占其持股比例", 0.0, "ratio", "FY2025", "FY", "2025-12-31",
  DISCLOSE["FY2025"], ["SRC-AR-2025"], "annual_report", notes="2025 年报披露张恭运、柳胜军、刘霞质押均为 0。")
F("F-IPO-PRICE", "ipo_price", "IPO 发行价", 22.00, "CNY_per_share", "2011", "POINT", "2011-06-28", "2011-06-27",
  ["SRC-IND-IPO"], "ipo", notes="发行 5,658.42 万股，发行市盈率 24.58 倍，2011-06-28 上市。")

# ---------------------------------------------------------------------------
# 行情
# ---------------------------------------------------------------------------
F("F-MKT-CAP", "market_cap", "总市值", 54253.2, "CNY_million", "2026-12-16", "POINT", "2026-12-16",
  "2026-12-16", ["SRC-MKT-001"], "market_cap", category="market", notes="46.77 元 × 11.6 亿股。")
F("F-MKT-PRICE", "price", "收盘价", 46.77, "CNY_per_share", "2026-12-16", "POINT", "2026-12-16",
  "2026-12-16", ["SRC-MKT-001"], "price", category="market", notes="2026-12-16 收盘；年初至 12-16 复权后跌幅约 40%（2025 年末收盘 84.51 元，2026-05 除权 10 转 4.5）。")
F("F-MKT-PE", "pe_ttm", "市盈率 TTM", 24.47, "multiple", "2026-12-16", "POINT", "2026-12-16", "2026-12-16",
  ["SRC-MKT-001"], "pe_ttm", category="market", notes="iFinD 24.4668；按 2026 前三季滚动归母约 22.17 亿元复算为 24.5 倍。")
F("F-MKT-PB", "pb", "市净率", 4.22, "multiple", "2026-12-16", "POINT", "2026-12-16", "2026-12-16",
  ["SRC-MKT-001"], "pb", category="market", notes="542.53 ÷ 2026Q3 归母权益 128.47 = 4.22；iFinD 另返回 4.3286。")
F("F-MKT-CAP-2020", "market_cap", "总市值（2020-12-31）", 23720.0, "CNY_million", "FY2020", "POINT", "2020-12-31",
  "2021-01-04", ["SRC-MKT-002"], "market_cap", category="market", notes="收盘 29.65 元、PE 23.4 倍。")
F("F-MKT-CAP-2025", "market_cap", "总市值（2025-12-31）", 67608.0, "CNY_million", "FY2025", "POINT", "2025-12-31",
  "2026-01-05", ["SRC-MKT-002"], "market_cap", category="market", notes="收盘 84.51 元（转增前）。")
F("F-MKT-HIGH-2026", "price", "2026 年内最高价", 92.90, "CNY_per_share", "2026-03-11", "POINT", "2026-03-11",
  "2026-03-12", ["SRC-MKT-002"], "price", category="market", notes="对应总市值约 743 亿元；2026-10-13 低点 38.92 元，2026 年内 52 周低点 37.15 元。")
F("F-MKT-DIV-YIELD", "dividend_yield", "静态股息率（2025 年度每股 1.00 元）", 0.0214, "ratio", "2026-12-16", "POINT",
  "2026-12-16", "2026-12-16", ["SRC-MKT-001", "SRC-DIV-2026"], None, status="calculated",
  calculation=dict(formula="2025 年度每股股利 1.00 元 ÷ 2026-12-16 收盘价 46.77 元",
                   input_fact_ids=["F-FY2025-DPS", "F-MKT-PRICE"]), category="market")

# 利率（估值折现率基准）
F("F-IND-US10Y", "interest_rate", "美国 10 年期国债收益率", 0.0484, "ratio", "2026-12-15", "POINT", "2026-12-15",
  "2026-12-16", ["SRC-IND-BOND"], "interest_rate", category="market",
  notes="中国债券信息网转引：2026-12-15 美国 10 年期国债收益率 4.84%。")
F("F-IND-CN10Y", "interest_rate", "中国 10 年期国债收益率", 0.0150, "ratio", "2026-12-16", "POINT", "2026-12-16",
  "2026-12-16", ["SRC-IND-BOND"], "interest_rate", category="market", notes="2026-12-16 中债收益率曲线 10 年期 1.50%。")

# ---------------------------------------------------------------------------
# 行业总量
# ---------------------------------------------------------------------------
F("F-IND-MOLD-OUTPUT", "industry_output", "轮胎模具重点企业工业产值（2025 年）", 8079.0, "CNY_million",
  "FY2025", "FY", "2025-12-31", "2026-06-23", ["SRC-IND-CRIA"], "industry_output",
  notes="中国橡胶工业协会 20 家重点企业：模具产量 4.35 万套（历史新高）、销售收入 74.94 亿元（2024 年 72.48 亿元）、出口交货值 25.85 亿元；2019 年产值 53.74 亿元。")
F("F-IND-MOLD-2024", "industry_output", "轮胎模具重点企业销售收入（2024 年）", 7248.0, "CNY_million", "FY2024", "FY",
  "2024-12-31", "2025-04-08", ["SRC-IND-CRIA-24"], "industry_output",
  notes="同比 +8.74%；利润总额 7.88 亿元；出口交货值 24.72 亿元（+8.96%）。")
F("F-IND-MOLD-SHARE", "market_share", "豪迈轮胎模具国际市占率", 0.30, "ratio", "2025", "POINT", "2025-12-31",
  "2026-12-05", ["SRC-IND-HIMILE"], "market_share",
  notes="官网口径「超过 30%」；券商测算 2014 年约 15%、2025 年约 32%。", category="industry")
F("F-IND-MOLD-TOP5", "competition", "全球轮胎模具前五大厂商中国席位数", 3, "count", "2025", "POINT", "2025-12-31",
  "2026-06-23", ["SRC-IND-CRIA"], "industry_output",
  notes="中橡协：全球前五大厂商中国占三席（豪迈科技、巨轮智能、天阳模具）。", category="industry")
F("F-IND-WIND-GLOBAL", "industry_output", "全球新增风电装机（2025 年）", 165.0, "GW", "FY2025", "FY",
  "2025-12-31", "2026-04-20", ["SRC-IND-GWEC"], "industry_output",
  notes="GWEC：165 GW、同比 +40%，亚洲 131 GW；BNEF 口径 169.2 GW（+37.9%）；国家能源局：中国新增 1.2 亿千瓦（+51%）。", category="industry")
F("F-IND-WIND-CN", "industry_output", "中国风电新增装机（2025 年）", 120.0, "GW", "FY2025", "FY", "2025-12-31",
  "2026-02-12", ["SRC-IND-NEA"], "industry_output",
  notes="国家能源局：1.2 亿千瓦，同比 +51%；累计并网 6.4 亿千瓦。", category="industry")
F("F-IND-GAS-Q3", "industry_output", "全球燃机设备新签合同（GEV，2025Q3）", 12.0, "GW", "2025Q3", "Q",
  "2025-09-30", "2025-10-22", ["SRC-IND-GEV"], "industry_output",
  notes="GE Vernova 2025Q3 新签超 12 GW，在手订单 33 GW；2025 前三季燃机新签订单 19.6 GW（+39%）。", category="industry")
F("F-IND-CNC-2025", "industry_output", "中国机床工具行业营业收入（2025 年）", 10571.0, "CNY_100million", "FY2025",
  "FY", "2025-12-31", "2026-03-02", ["SRC-IND-CMTBA"], "industry_output",
  notes="中国机床工具工业协会：10,571 亿元、同比 +1.6%，利润总额 421 亿元（+58.6%），平均利润率 4.0%。", category="industry")

# ---------------------------------------------------------------------------
# 同业
# ---------------------------------------------------------------------------
PEERS = {
    "JL": dict(name="巨轮智能", rev=788.0, net=-232.0, gm=0.1037, roe=None, debt=None,
               note="轮胎模具收入 2.97 亿元（占 37.7%）、毛利率 10.37%；2025 年营收 -19.78%、归母 -2.32 亿元。"),
    "YL": dict(name="应流股份", rev=2919.0, net=349.0, gm=0.3580, roe=0.072, debt=0.584,
               note="2026 前三季营收 29.43 亿元（+26.3%）、归母 3.71 亿元（+26.3%）、毛利率 34.17%。"),
}
for k, v in PEERS.items():
    F(f"F-PEER-{k}-REV", "peer_revenue_" + k, f"{v['name']}营业收入", v["rev"], "CNY_million", "FY2025", "FY",
      "2025-12-31", "2026-04-30", ["SRC-FIN-002"], "revenue", notes=v["note"])
    F(f"F-PEER-{k}-NET", "peer_net_profit_" + k, f"{v['name']}归母净利润", v["net"], "CNY_million", "FY2025", "FY",
      "2025-12-31", "2026-04-30", ["SRC-FIN-002"], "net_profit_parent")
    F(f"F-PEER-{k}-GM", "peer_gross_margin_" + k, f"{v['name']}毛利率", v["gm"], "ratio", "FY2025", "FY", "2025-12-31",
      "2026-04-30", ["SRC-FIN-002"], "gross_margin")
    if v["roe"] is not None:
        F(f"F-PEER-{k}-ROE", "peer_roe_" + k, f"{v['name']}ROE", v["roe"], "ratio", "FY2025", "FY", "2025-12-31",
          "2026-04-30", ["SRC-FIN-002"], "roe")
    if v["debt"] is not None:
        F(f"F-PEER-{k}-DEBT", "peer_debt_to_assets_" + k, f"{v['name']}资产负债率", v["debt"], "ratio", "FY2025", "FY",
          "2025-12-31", "2026-04-30", ["SRC-FIN-002"], "debt_to_assets")
F("F-PEER-JL-MOLD-REV", "peer_segment_revenue", "巨轮智能轮胎模具收入（2025 年）", 297.0, "CNY_million", "FY2025", "FY",
  "2025-12-31", "2026-04-30", ["SRC-PEER-JULUN"], "segment_revenue",
  notes="豪迈模具收入 55.09 亿元，约为巨轮模具收入的 18.5 倍；2023 年巨轮智能与韩国世和模具收入 3.3 / 3.6 亿元。")

# ---------------------------------------------------------------------------
# 机构一致预期（仅 iFinD 汇总）
# ---------------------------------------------------------------------------
F("F-CONSENSUS-2026E", "institution_forecast", "机构一致预期归母净利（2026E）", 2504.0, "CNY_million", "FY2026", "FY",
  "2026-12-17", "2026-12-17", ["SRC-FIN-001"], "institution_forecast",
  notes="iFinD 一致预期：近 30 天 12 家机构均值 25.04 亿元；2026 前三季归母仅 16.12 亿元，一致预期尚未下修，反映样本窗口问题。")
F("F-CONSENSUS-2027E", "institution_forecast", "机构一致预期归母净利（2027E）", 2890.0, "CNY_million", "FY2027", "FY",
  "2026-12-17", "2026-12-17", ["SRC-FIN-001"], "institution_forecast", notes="iFinD 一致预期均值 28.90 亿元。")
F("F-CONSENSUS-2028E", "institution_forecast", "机构一致预期归母净利（2028E）", 3267.0, "CNY_million", "FY2028", "FY",
  "2026-12-17", "2026-12-17", ["SRC-FIN-001"], "institution_forecast", notes="iFinD 一致预期均值 32.67 亿元。")

# ---------------------------------------------------------------------------
# 产品 / 关系 / 内部人交易 / 预期 / 假设 / 冲突
# ---------------------------------------------------------------------------
products = [
    dict(id="P-MOLD", name="子午线轮胎模具（全钢、半钢、工程胎、巨胎模具及再制造）", type="product",
         use="轮胎硫化成型用模具，属定制化耗材：花纹迭代与磨损驱动更换，新建/扩建轮胎产能配套",
         charging_model="按副/套定制报价与订单结算，售后与再制造单独收费",
         revenue_contribution=55092.0, evidence_period="FY2025", status="confirmed", source_ids=["SRC-FIN-001", "SRC-AR-2025"],
         notes="2025 年收入 55.09 亿元（+18.44%）、占 49.7%、毛利率 39.98%；2026H1 收入 31.45 亿元（+19.66%）、毛利率 36.49%（-3.72pp）。"),
    dict(id="P-LARGE", name="大型零部件（风电铸件、燃气轮机与压缩机铸件及机加工）", type="product",
         use="风电轮毂/底座、燃机与压缩机机体等大型铸件及精加工，客户为风电整机、燃机与压缩机厂商",
         charging_model="按吨/件订单定价，铸件+机加工一体化交付",
         revenue_contribution=39643.0, evidence_period="FY2025", status="confirmed", source_ids=["SRC-FIN-001"],
         notes="2025 年收入 39.64 亿元（+18.97%）、占 35.8%、毛利率 21.58%；2026H1 收入 20.14 亿元（+3.42%）、毛利率 19.94%（-4.36pp）。"),
    dict(id="P-CNC", name="数控机床与外销设备（含子公司山东豪迈数控机床）", type="product",
         use="五轴加工中心、专机等，部分自用于模具产线，其余外销",
         charging_model="整机销售，按台定价，交钥匙项目含调试",
         revenue_contribution=9675.0, evidence_period="FY2025", status="confirmed", source_ids=["SRC-FIN-001"],
         notes="2025 年收入 9.68 亿元（+142.59%）、毛利率 26.40%；2026H1 收入 3.83 亿元（-24.46%）；子公司 2025 年营收 18.04 亿元、净利 3.45 亿元（含内部销售）。"),
    dict(id="P-VULC", name="轮胎硫化机与硫化装备（含 2026 年新增绿色硫化装备项目）", type="product",
         use="轮胎硫化环节关键装备，向轮胎厂销售",
         charging_model="按台/线销售，配套升级改造服务",
         revenue_contribution=None, evidence_period="2026Q3", status="confirmed", source_ids=["SRC-IR-2026"],
         notes="2026 年 1-9 月硫化机收入超 5 亿元（公司口径）；规划「高端轮胎绿色硫化装备及关键部件产业化项目」7.11 亿元。"),
]

relationships = [
    dict(id="REL-SUP-001", subject="山东豪迈机械科技股份有限公司", counterparty="山东豪迈机械制造有限公司（同受张恭运控制）",
         relation="supplier", product="焊接件、铸件及加工服务、机械产品", amount=953.0, amount_unit="CNY_million",
         period="FY2025", status="confirmed", source_ids=["SRC-AR-2025"], confirmed=True, evidence_period="FY2025",
         notes="关联方（实控人控制的其他企业）；供应商一，占年度采购总额 12.60%，其中焊接件及加工费 7.79 亿元占同类交易 80.32%；年度内多次超出授权额度后补充审议。"),
    dict(id="REL-SUP-002", subject="山东豪迈机械科技股份有限公司", counterparty="前五名供应商（除供应商一外名称未披露）",
         relation="supplier", product="生铁、废钢、钢材等原材料及外协加工", amount=1976.0, amount_unit="CNY_million",
         period="FY2025", status="confirmed", source_ids=["SRC-AR-2025"], confirmed=True, evidence_period="FY2025",
         notes="前五名供应商合计采购 19.76 亿元、占年度采购总额 26.13%；其余供应商名称未披露（检索范围：年报、半年报与临时公告）。"),
    dict(id="REL-CUST-001", subject="山东豪迈机械科技股份有限公司", counterparty="前五名客户（含关联方客户二，客户名称未逐一披露）",
         relation="customer", product="轮胎模具、大型零部件、数控机床", amount=3800.0, amount_unit="CNY_million",
         period="FY2025", status="confirmed", source_ids=["SRC-AR-2025"], confirmed=True, evidence_period="FY2025",
         notes="前五名客户合计 38.00 亿元、占营业收入 34.29%；客户一 13.82 亿元（12.48%），客户二 8.53 亿元（7.70%）为关联方山东豪迈机械制造。"),
    dict(id="REL-CUST-002", subject="山东豪迈机械科技股份有限公司", counterparty="山东豪迈机械制造有限公司（同受张恭运控制）",
         relation="customer", product="原材料、铸件、机械产品、水电及加工服务", amount=853.0, amount_unit="CNY_million",
         period="FY2025", status="confirmed", source_ids=["SRC-AR-2025"], confirmed=True, evidence_period="FY2025",
         notes="关联销售占营业收入 7.70%，客户二即为其；双向关联交易并存。"),
    dict(id="REL-CUST-003", subject="山东豪迈机械科技股份有限公司", counterparty="全球轮胎 75 强中的 66 家（官网口径）",
         relation="customer", product="子午线轮胎模具及再制造服务", amount=None, amount_unit=None, period="2026",
         status="confirmed", source_ids=["SRC-IND-HIMILE"], confirmed=True, evidence_period="2026-12-05",
         notes="官网称与全球前 75 名轮胎厂商中 66 家建立稳定合作，国际市场占有率超过 30%；具体客户名单与单客户收入未披露。"),
]

insider_transactions = [
    dict(id="INS-2023-001", person="张恭运", role="actual_controller", action="increase", status="completed",
         nature="active", plan_announced_at="2023-12-16", executed_from="2023-12-18", executed_at="2023-12-26",
         disclosed_at="2023-12-27", shares=710000, price=27.84, amount=19765500.0,
         holding_before="约 30.16%", holding_after="约 30.25%", method="集中竞价",
         source_ids=["SRC-INS-2023", "SRC-FIN-001"],
         notes="控股股东、实际控制人、董事长；增持计划（≥1,000 万元）提前完成，实际增持 1,976.55 万元；均价由金额÷股数折算。"),
    dict(id="INS-2025-001", person="张恭运", role="actual_controller", action="increase", status="completed",
         nature="active", plan_announced_at=None, executed_from="2025-10-27", executed_at="2025-10-28",
         disclosed_at="2025-10-29", shares=331110, price=65.69, amount=21750500.0,
         holding_before="30.21%", holding_after="30.25%", method="集中竞价",
         source_ids=["SRC-INS-2025", "SRC-FIN-001"],
         notes="公告口径「以自有资金」增持 331,110 股（0.0414%），增持后持 242,017,788 股（转增前）；均价按 2,175.05 万元÷股数折算，承诺 6 个月内不减持。"),
    dict(id="INS-2024-001", person="豪迈科技－2022 年员工持股计划", role="related_party", action="decrease",
         status="completed", nature="active", executed_from="2024-07-03", executed_at="2024-07-03",
         disclosed_at="2024-07-03", shares=1007832, price=None, amount=None,
         holding_before="4,820,000 股", holding_after="0 股", method="集中竞价（另 3,812,168 股非交易过户至份额持有人）",
         source_ids=["SRC-ESOP-2022"],
         notes="员工持股计划为回购股份过户形成，不含董监高；集中竞价出售 1,007,832 股、非交易过户 3,812,168 股后终止。"),
    dict(id="INS-2026-001", person="豪迈科技－2023 年员工持股计划", role="related_party", action="decrease",
         status="completed", nature="active", executed_from="2026-07-08", executed_at="2026-07-08",
         disclosed_at="2026-07-09", shares=71630, price=None, amount=None,
         holding_before="1,319,210 股（10 转 4.5 后）", holding_after="0 股", method="集中竞价（另 1,247,580 股非交易过户至份额持有人）",
         source_ids=["SRC-ESOP-2026"],
         notes="2023 年员工持股计划（不含董监高，过户价 20.00 元/股）出售 71,630 股并过户 1,247,580 股至份额持有人后终止。"),
]

insider_coverage = dict(
    status="complete", start_date="2021-12-17", end_date="2026-12-17",
    source_ids=["SRC-INS-2023", "SRC-INS-2025", "SRC-ESOP-2022", "SRC-ESOP-2026", "SRC-AR-2025", "SRC-AR-2026Q3"],
    no_records_statement=(
        "2021-12-17 至 2026-12-17 的已核验记录：控股股东、实际控制人、董事长张恭运为两笔增持（2023-12 710,000 股、"
        "2025-10 331,110 股），无减持；未发现董事、监事、高级管理人员的主动增减持；两笔主动减持均来自员工持股计划"
        "（2022 年计划、2023 年计划，均不含董监高）。"),
    limitation=(
        "① 张恭运 2021 年 10-11 月两笔增持（合计 500,000 股、约 1,249.7 万元，iFinD 记录）发生在五年观察窗口起点之前，"
        "未逐笔取得原始公告，未登记；② 徐华兵（持股 3.06%，未查实为董监高或一致行动人）2023 年、2025 年减持"
        "（2025 年约 654 万股）未逐笔取得原始公告，身份亦不属于须登记的董监高/实控人/一致行动人，未登记；"
        "③ 员工持股计划非交易过户至个人后的处置不在观察范围；④ 股权激励份额为回购过户、非二级市场买入，"
        "集中于 2026-07-08 公告处置，成交明细未披露。"))

assumptions = [
    dict(id="A-CAPCOST", name="加权平均资本成本（WACC）与折现率", value="基准 8.5%；悲观 9.5%；乐观 8.0%", scenario="base",
         basis="机会成本下限取美国 10 年期国债 4.84%（2026-12-15）与中国 10 年期国债 1.50%（2026-12-16）的较高者 4.84%，"
               "加 0–2pp 保守调整为 4.84%–6.84%；再叠加约 3.7–4.7pp 的股权风险溢价与 β（≈1.0）得到股权成本 8.5%–9.5%。"
               "公司有息负债 2.30 亿元、占市值 0.4%，WACC 近似等于股权成本。",
         risk="若按 7.5% 折现，基准权益价值升至 579.8 亿元；若按 9.5% 折现则降至 404.1 亿元。",
         source_ids=["SRC-IND-BOND"]),
    dict(id="A-REV-BASE", name="2026E 营业收入", value="126.3 亿元", scenario="base",
         basis="2026 前三季 92.70 亿元（+14.78%）+ 四季度约 33.6 亿元（2025Q4 收入 30.02 亿元，+12%）；2026 前三季归母 -9.84%，收入端未见失速。",
         risk="若轮胎客户资本开支延后或汇率继续恶化，2026Q4 收入可能低于 33 亿元。", source_ids=["SRC-FIN-001"]),
    dict(id="A-GROWTH", name="基准情景收入增速路径", value="10%/9%/8%/7%/6% → 4.5%", scenario="base",
         basis="模具全球份额 30%+ 且海外产能（泰国、墨西哥）爬坡；大型零部件受益燃机（GEV 在手 33 GW）与风电装机（2025 全球 +40%）；"
               "硫化机 2026 年起放量。十年平均增速约 6.5%。悲观 1–3%，乐观 4–14%。",
         risk="模具需求与轮胎厂资本开支高度相关，且公司未披露销量与吨价，增速无法三因素验证。",
         source_ids=["SRC-IND-CRIA", "SRC-IND-GWEC", "SRC-IND-GEV"]),
    dict(id="A-MARGIN", name="EBIT 利润率路径", value="20.5% → 22.5%", scenario="base",
         basis="2026 前三季 EBIT 利润率约 19.3%（利润总额 17.87 + 利息 0.03 亿元，营收 92.70 亿元），受毛利率 -3.55pp 与汇兑损失 2.22 亿元拖累；"
               "基准假设毛利率修复至 33% 左右、规模摊薄人工成本，仍低于 2023–2025 年的 24.7%–25.7%。悲观 17%→18%，乐观 21.5%→23.5%。",
         risk="员工 13,553→18,383 人（+35.6%）使人工成本刚性；若汇率反向或客户压价，利润率难以修复。",
         source_ids=["SRC-FIN-001", "SRC-AR-2025"]),
    dict(id="A-REINVEST", name="资本开支与营运资本占收入比", value="capex 7.5%→4.5%；ΔWC = 40% 增量收入", scenario="base",
         basis="2025 年 capex 9.13 亿元（占收入 8.2%）、2026 前三季 8.49 亿元；日照 22.12 亿元、硫化装备 7.11 亿元、潍坊模具项目 6 亿元注册资本等在手项目；"
               "2020–2025 营运资本增量占收入增量约 53%，基准取 40%。悲观 capex 6.5%→4.8%、ΔWC 45%；乐观 capex 7.5%→4.2%、ΔWC 35%。",
         risk="若资本开支高峰延长或营运资本占比维持 50% 以上，自由现金流将长期低于净利。",
         source_ids=["SRC-IR-2026", "SRC-FIN-001"]),
    dict(id="A-TERMINAL", name="永续增长率与终值再投资", value="g 2.5%；终端 ROIC 20%；再投资率 g/ROIC", scenario="base",
         basis="长期名义增速 2.5%，终值按 NOPAT×(1−g/ROIC) 扣除再投资，避免增长不付代价；终端 ROIC 20%（低于 2025 年 25.5%）。"
               "悲观 g 1.5%/ROIC 14%，乐观 g 3.0%/ROIC 25%。",
         risk="永续增速若取 3%，基准权益价值上升约 15%；终值现值占基准权益价值约 63%。",
         source_ids=["SRC-FIN-001"]),
    dict(id="A-NETCASH", name="净现金与权益桥接", value="净现金 8.2 亿元、少数股东权益 −0.1 亿元", scenario="all",
         basis="2026Q3 货币资金 10.54 亿元 − 有息负债 2.30 亿元（短借 2.17 + 一年内到期 0.13）= 8.24 亿元，取 8.2 亿元；"
               "其他流动资产 5.72 亿元、长期股权投资 0.75 亿元、投资性房地产 0.79 亿元构成未逐项披露，保守不计入。",
         risk="若其他流动资产中大部分为可自由支配的存款或理财，权益价值将上调约 5.7 亿元（约 +1.2%）。",
         source_ids=["SRC-FIN-001"]),
    dict(id="A-PROB", name="三情景概率", value="悲观 25% / 基准 50% / 乐观 25%", scenario="all",
         basis="研究者主观赋值：2026 年出现收入增、利润降的剪刀差（毛利率 -3.55pp、汇兑 -2.22 亿元），基准情景假定 2027 年起利润率温和修复；"
               "悲观对应轮胎资本开支下行+人工成本刚性，乐观对应海外放量+燃机/风电订单超预期。",
         risk="概率为主观判断；反推使期望值等于当前总市值的隐含基准概率为 64.7%，高于本报告给定的 50%。",
         source_ids=["SRC-FIN-001"]),
    dict(id="A-OE", name="巴菲特口径 owner earnings 与折现率", value="基数 14.40 亿元（2025 年）/ 10.38 亿元（五年均值）；r 6.84%", scenario="base",
         basis="owner earnings = 归母净利 23.93 + 折旧摊销 3.77 − 维持性资本开支 3.77（以折旧摊销近似）− 营运资本增加 9.53 = 14.40 亿元；"
               "五年均值 10.38 亿元。折现率取美债 10Y 4.84% + 2pp = 6.84%（0pp 为 4.84%）；前段 10 年增速 8%，永续 2.5%；净现金 8.2 亿元。",
         risk="折现率每变动 1pp，每股内在价值变动约 15–20 元；维持性资本开支若高于折旧摊销（五年平均 capex 4.33 亿元），owner earnings 更低。",
         source_ids=["SRC-IND-BOND", "SRC-FIN-001"]),
    dict(id="A-EXITPE", name="三年持有期 PE 退出假设", value="15×/18×/22×/24.5×（2029E 归母约 31.1 亿元）", scenario="all",
         basis="以 2029E 归母净利约 31.1 亿元（基准增速外推）与累计分红 27.7 亿元测算三年 IRR；当前 PE(TTM) 24.5 倍为参照。",
         risk="若三年后利润因价格战低于 25 亿元或 PE 回落至 15 倍，IRR 为负。", source_ids=["SRC-MKT-001"]),
]

conflicts = [
    dict(id="C-001", topic="市净率 PB 口径", description="iFinD 同日返回 PB 4.2232 与 4.3286 两个值；按 2026Q3 归母权益 128.47 亿元复算为 4.22。",
         resolution="报告统一用当日市值 542.53 亿元 ÷ 2026Q3 归母权益 128.47 亿元 = 4.22 倍，并注明 iFinD 原始口径差异。",
         resolution_status="resolved", source_ids=["SRC-MKT-001", "SRC-AR-2026Q3"],
         items=["SRC-MKT-001", "SRC-AR-2026Q3"]),
    dict(id="C-002", topic="ROIC 口径", description="iFinD 返回的投入资本回报率分母不扣货币资金，与本报告 NOPAT ÷（权益+有息负债−货币资金−交易性金融资产）的净额口径不同。",
         resolution="报告中 ROIC 统一用净额口径复算（五年平均约 22.2%），不混用两套数字；iFinD 口径不作引用。",
         resolution_status="resolved", source_ids=["SRC-FIN-001"]),
    dict(id="C-003", topic="2026E 机构一致预期与已披露业绩", description="iFinD 一致预期 2026E 归母 25.04 亿元（近 30 天 12 家），但 2026 前三季归母仅 16.12 亿元（-9.84%），年化约 21.5 亿元。",
         resolution="一致预期仅作参照，不进入估值；报告指出尚未下修，疑似样本窗口滞后。",
         resolution_status="resolved", source_ids=["SRC-FIN-001", "SRC-AR-2026Q3"]),
    dict(id="C-004", topic="全球轮胎模具市场规模", description="券商引用 QYResearch 约 130 亿元（2025），与按公司份额 30%+ 与模具收入 55.09 亿元反推的 164–184 亿元不一致。",
         resolution="不采用全球市场规模；行业规模只用中国橡胶工业协会 20 家重点企业口径（2025 年销售收入 74.94 亿元）。",
         resolution_status="resolved", source_ids=["SRC-IND-CRIA", "SRC-IND-HIMILE", "SRC-IND-BROKER1"]),
    dict(id="C-005", topic="2024 年 ROE 口径", description="iFinD 最近一次返回 2024 年加权 ROE 21.44%，此前返回 21.75%；按平均归母权益复算为 21.75%。",
         resolution="第四章以年报加权 ROE 21.44% 为主，注明平均权益口径为 21.75%。",
         resolution_status="resolved", source_ids=["SRC-FIN-001"]),
]

forecasts = [
    dict(id="FC-GAP-2026", kind="gap", status="missing", institution="未取得（仅 iFinD 汇总）",
         period="FY2026", period_type="FY", metric="net_profit_parent", currency="CNY", unit="CNY_million",
         value=None, source_ids=["SRC-FIN-001"], published_at="2026-12-17", estimate_as_of="2026-12-17",
         basis_filing_date="2026-09-30", locator="iFinD 一致预期汇总",
         notes="仅取得 iFinD 一致预期汇总（2026E 25.04 亿元/12 家、2027E 28.90 亿元、2028E 32.67 亿元），"
               "未取得逐家机构原始研报与独立预测值，无法按规则自行汇总为合格 aggregate。"),
]

model = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "model_out.json")))
YN = 1e8

def scenario(key, wacc, g, next_cf, prob):
    cf = [dict(years=i + 1, amount=round(v * YN, 2)) for i, v in enumerate(model["scen"][key]["fcff"])]
    return dict(cash_flows=cf, discount_rate=wacc,
                terminal=dict(type="perpetuity", growth_rate=g, next_cash_flow=round(next_cf * YN, 2)),
                equity_adjustments=[
                    dict(name="净现金（货币资金+交易性金融资产−有息负债）",
                         basis="2026Q3 货币资金 10.54 亿元 + 交易性金融资产 0 − 有息负债 2.30 亿元 = 8.24 亿元，取 8.2 亿元；"
                               "其他流动资产 5.72 亿元、长期股权投资 0.75 亿元、投资性房地产 0.79 亿元未逐项披露，保守不计入",
                         amount=round(8.2 * YN, 2), kind="non_operating"),
                    dict(name="少数股东权益", basis="2026Q3 少数股东权益 0.10 亿元", amount=round(-0.1 * YN, 2),
                         kind="other_claim"),
                ], probability=prob)

valuation = dict(as_of_date=AS_OF, method="fcff", currency="CNY", ticker="002595.SZ", exchange="SZSE",
                 security_class="A_share", benchmark_scenario="base", required_discount=0.25,
                 margin_basis="基准情景权益价值 477.1 亿元，要求 25% 折价以覆盖 2026 年毛利率下滑与汇兑损失、"
                              "轮胎客户资本开支可能的滞后、员工成本刚性（13,553→18,383 人）、关联交易与营运资本占用偏高（约占收入增量 53%）"
                              "等风险；对应最高观察市值 357.8 亿元（约 30.8 元/股）。",
                 scenarios=dict(bear=scenario("bear", 0.095, 0.015, model["scen"]["bear"]["next"], 0.25),
                                base=scenario("base", 0.085, 0.025, model["scen"]["base"]["next"], 0.50),
                                bull=scenario("bull", 0.080, 0.030, model["scen"]["bull"]["next"], 0.25)))

price_assessment = dict(
    verdict="unattractive",
    reason="当前总市值 542.5 亿元，高于基准情景权益价值 477.1 亿元约 13.7%，距 25% 安全边际要求的最高观察市值 357.8 亿元（约 30.8 元/股）高约 51.6%；"
           "概率加权权益价值 472.6 亿元，期望回报 -12.9%，反推基准情景概率需达到 64.7% 才与现价相符（本报告基准给 50%）。"
           "反向 owner earnings DCF 显示，现价隐含未来 10 年 owner earnings 年复合增速 8.1%（r 6.84%），与 2025 年单年 owner earnings 增速相当，"
           "但 2026 年前三季毛利率 30.44%（同比 -3.55pp）、归母 -9.84%、净现比 0.43（2025 年）尚未修复；"
           "实际控制人张恭运近三年两度增持、无减持，治理筛选未触发，因此结论是价格缺乏吸引力，而不是否决类不考虑。")

pack = dict(
    schema_version="1.0.0",
    research=dict(company="山东豪迈机械科技股份有限公司", company_name="山东豪迈机械科技股份有限公司",
                  ticker="002595.SZ", exchange="SZSE", security_class="A_share", as_of_date=AS_OF,
                  as_of_time="2026-12-17T10:58:00+08:00", financials_through=FIN_THROUGH,
                  market_data_as_of="2026-12-16T15:00:00+08:00", currency="CNY", unit="CNY_million",
                  accounting_standard="CAS", delivery_mode="complete", limitations=[], listed_at="2011-06-28"),
    sources=sources, facts=facts, products=products, relationships=relationships,
    insider_transactions=insider_transactions, insider_coverage=insider_coverage,
    assumptions=assumptions, conflicts=conflicts, institution_forecasts=forecasts,
    quote=dict(ticker="002595.SZ", exchange="SZSE", security_class="A_share", price=46.77, currency="CNY",
               market_cap=54253200000.0, as_of="2026-12-16T15:00:00+08:00", source_ids=["SRC-MKT-001"],
               total_shares=1160000000,
               notes="2026-12-16 收盘；总股本 11.6 亿股（10 转 4.5 后），PE(TTM) 24.47、PB 4.22；52 周低点 37.15 元、2026 年内高点 92.9 元。"),
    valuation=valuation, price_assessment=price_assessment)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "facts.json")
json.dump(pack, open(out, "w"), ensure_ascii=False, indent=1)
print("facts:", len(facts), "sources:", len(sources))
print("5y avg ROIC: %.2f%%  增量ROIC: %.1f%%  5y FCF/净利: %.1f%%  OE 2025: %.2f  OE5y: %.2f" % (
    avg_roic * 100, incr_roic * 100, fcf5 / 82.7022 * 100, oe["FY2025"], oe_avg))