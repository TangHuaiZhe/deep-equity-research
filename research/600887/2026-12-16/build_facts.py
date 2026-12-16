# -*- coding: utf-8 -*-
"""构建伊利股份（600887.SH）事实包。所有金额单位 CNY_million（亿元 × 100）。"""
import json, os

AS_OF = "2026-12-16"
FIN_THROUGH = "2026-09-30"
DISCLOSE = {
    "FY2021": "2022-04-29",
    "FY2022": "2023-04-28",
    "FY2023": "2024-04-29",
    "FY2024": "2025-04-30",
    "FY2025": "2026-04-29",
    "2026Q3": "2026-10-30",
    "2026H1": "2026-08-28",
}

sources = [
    dict(id="SRC-FIN-001", type="financial_skill", name="同花顺 iFinD 金融数据",
         title="伊利股份 600887.SH 财务与经营指标查询（年度/季度/分部/资产负债表明细）", url=None,
         queried_at="2026-12-16T10:40:00+08:00", published_at=None,
         period="FY2020-FY2025、2026Q1-Q3、2026H1",
         locator="mcp__ifind__get_security_indicators 多次查询",
         coverage=["revenue", "gross_margin", "net_profit_parent", "adjusted_net_profit", "cfo", "cfi", "cff",
                   "total_assets", "total_liabilities", "equity_parent", "goodwill", "inventory", "capex",
                   "contract_liab", "cash", "trading_financial_assets", "other_current_assets",
                   "noncurrent_due_within_year", "other_noncurrent_assets", "short_term_debt",
                   "long_term_debt", "current_portion_noncurrent_liab", "bonds_payable",
                   "minority_equity", "depreciation_amortization", "fixed_asset_depreciation",
                   "intangible_amortization", "long_term_equity_invest", "other_equity_instruments",
                   "roe", "roe_weighted", "dividend_per_share", "segment_revenue", "segment_gross_margin",
                   "dealer_count", "interest_expense"],
         notes="A 股口径，合并报表，人民币；2026-12-16 查询返回的日频字段以上一交易年末/期末为准。"),
    dict(id="SRC-FIN-002", type="financial_skill", name="同花顺 iFinD 金融数据（同业）",
         title="蒙牛乳业 2319.HK、中国飞鹤 6186.HK、光明乳业 600597.SH、新乳业 002946.SZ 财务指标查询",
         url=None, queried_at="2026-12-16T10:55:00+08:00", published_at=None,
         period="FY2023-FY2025、2026H1", locator="mcp__ifind__get_security_indicators 港股与 A 股同业查询",
         coverage=["revenue", "net_profit_parent", "gross_margin", "net_margin", "roe"],
         notes="港股按人民币报表口径；光明与新乳业为 A 股口径。"),
    dict(id="SRC-MKT-001", type="market_data_skill", name="平安证券 market-query",
         title="伊利股份 600887 实时行情", url=None, queried_at="2026-12-16T11:11:00+08:00",
         published_at=None, period="2026-12-16 盘中", locator="scripts/get_data.py quote 600887",
         coverage=["price", "market_cap", "pe_ttm", "pb"],
         notes="盘中报价 33.74 元，总市值 2,133.54 亿元，PE(TTM) 21.458，PB 3.75。"),
    dict(id="SRC-MKT-002", type="market_data_skill", name="同花顺行情与估值",
         title="伊利股份历史市值、市盈率与股息率", url="https://stockpage.10jqka.com.cn/600887/",
         queried_at="2026-12-16T11:12:00+08:00", published_at=None, period="2020-12-31、2025-12-31、2026-12-15",
         locator="seed_finance_lookup 历史行情与估值",
         coverage=["price", "market_cap", "pe_ttm", "pb", "dividend_yield", "shares_outstanding"],
         notes="2020-12-31 收盘 44.37 元、总市值 2,698.86 亿元、PE 38.13；2025-12-31 收盘 28.60 元、总市值 1,809.05 亿元、PE 15.64；2026-12-15 收盘 34.86 元、股息率 TTM 3.96%。"),
    dict(id="SRC-AR-2025", type="company_filing", name="伊利股份", title="2025 年年度报告",
         url="https://pdf.dfcfw.com/pdf/H2_AN202604291821755659_1.pdf", published_at="2026-04-29",
         period="FY2025", locator="合并财务报表及附注", coverage=["annual_report"],
         notes="含前五名客户/供应商集中度、分产品收入、分红方案、商誉与无形资产明细。"),
    dict(id="SRC-AR-2026Q3", type="company_filing", name="伊利股份", title="2026 年第三季度报告",
         url="https://static.cninfo.com.cn/finalpage/2026-10-30/1225000000.PDF", published_at="2026-10-30",
         period="2026Q1-Q3", locator="合并资产负债表、利润表、现金流量表", coverage=["quarterly_report"],
         notes="2026Q3 末资产负债表关键科目与前三季经营数据。"),
    dict(id="SRC-AUDIT-2025", type="company_filing", name="伊利股份", title="2025 年度审计报告",
         url="https://static.sse.com.cn/disclosure/listedinfo/announcement/c/new/2026-04-30/600887_20260430_X6V1.pdf",
         published_at="2026-04-30", period="FY2025", locator="合并资产负债表", coverage=["audit_report"],
         notes="用于核对商誉、其他流动资产、其他非流动资产等科目。"),
    dict(id="SRC-CONTROL-2026", type="company_filing", name="伊利股份", title="关于回购股份事项前十名股东持股情况的公告",
         url="https://pdf.dfcfw.com/pdf/H2_AN202608261828487283_1.pdf", published_at="2026-08-26",
         period="2026-08-20", locator="前十名股东持股表", coverage=["shareholder_structure"],
         notes="列示呼和浩特投资、潘刚、赵成霞等持股与质押情况。"),
    dict(id="SRC-LEGAL-2026", type="company_filing", name="北京市天元律师事务所",
         title="关于内蒙古伊利实业集团股份有限公司不存在控股股东和实际控制人的法律意见书",
         url="https://static.cninfo.com.cn/finalpage/2026-10-26/1225000001.PDF", published_at="2026-10-26",
         period="2026-10-26", locator="意见书正文", coverage=["control_structure"],
         notes="论证国有法人股东呼和浩特投资持股 8.51%，不符合国有控股认定，公司属无实际控制人的民营企业。"),
    dict(id="SRC-HHHT-2026", type="company_filing", name="伊利股份", title="关于股东股份解除质押的公告",
         url="https://static.cninfo.com.cn/finalpage/2026-12-12/1225719897.PDF", published_at="2026-12-12",
         period="2026-12-09", locator="公告正文", coverage=["pledge"],
         notes="呼和浩特投资解质 4,417 万股后余质押 12,314 万股，占其持股 22.87%、总股本 1.95%。"),
    dict(id="SRC-INS-2026", type="company_filing", name="伊利股份", title="董事、高级管理人员减持股份结果公告（临 2026-012）",
         url="http://static.cninfo.com.cn/finalpage/2026-03-18/1225013713.PDF", published_at="2026-03-18",
         period="2026-01-29 至 2026-03-16", locator="减持结果表", coverage=["insider_trade"],
         notes="潘刚减持 61,990,309 股，价格区间 25.61-27.34 元，金额 1,643,460,524.17 元。"),
    dict(id="SRC-INS-2025", type="company_filing", name="伊利股份", title="关于股东股份质押的公告",
         url="https://static.cninfo.com.cn/finalpage/2025-10-31/1224700000.PDF", published_at="2025-10-31",
         period="2025Q3", locator="公告正文", coverage=["pledge"],
         notes="潘刚质押 199,069,900 股（占其持股 69.42%）；赵成霞质押 61,370,000 股（66.40%）。"),
    dict(id="SRC-BUYBACK-2026", type="company_filing", name="伊利股份", title="关于回购公司股份的回购报告书及进展公告",
         url="https://pdf.dfcfw.com/pdf/H2_AN202609161828000000_1.pdf", published_at="2026-09-17",
         period="2026-09-16 起 6 个月", locator="回购方案与进展", coverage=["buyback"],
         notes="回购金额 10-20 亿元、价格上限 39.53 元/股、全部注销；截至 2026-12-10 回购专户 6,525,000 股。"),
    dict(id="SRC-DIV-2026", type="company_filing", name="伊利股份", title="2026 年半年度权益分派实施公告",
         url="https://static.cninfo.com.cn/finalpage/2026-12-09/1225700000.PDF", published_at="2026-12-09",
         period="2026 中期", locator="分派方案", coverage=["dividend"],
         notes="每股 0.42 元、合计 26.54 亿元，股权登记日 2026-12-15，除息日 2026-12-16。"),
    dict(id="SRC-EQ-2019", type="exchange", name="上海证券交易所", title="2019 年限制性股票激励计划授予结果公告",
         url="https://static.cninfo.com.cn/finalpage/2019-10-01/1206961992.PDF", published_at="2019-10-01",
         period="2019-09-30", locator="授予明细表", coverage=["equity_incentive"],
         notes="授予价 15.46 元/股、15,242.8 万股、478 人；潘刚获授 5,066 万股占 33.2353%。"),
    dict(id="SRC-EQ-2023", type="exchange", name="上海证券交易所", title="2019 年限制性股票激励计划第四个解锁期解锁暨上市公告",
         url="https://www.sse.com.cn/disclosure/listedinfo/announcement/c/new/2023-10-10/600887_20231010_4WS9.pdf",
         published_at="2023-10-10", period="FY2022", locator="考核指标完成情况", coverage=["equity_incentive"],
         notes="2022 年净利增长率目标 38%、实际 48.68%；ROE 23.62%；分红比例 70.21%。"),
    dict(id="SRC-EQ-2024", type="exchange", name="上海证券交易所", title="2019 年限制性股票激励计划第五个解锁期解锁暨上市公告",
         url="https://www.sse.com.cn/disclosure/listedinfo/announcement/c/new/2024-10-11/600887_20241011_UDRW.pdf",
         published_at="2024-10-11", period="FY2023", locator="考核指标完成情况", coverage=["equity_incentive"],
         notes="2023 年净利增长率目标 48%、实际 72.02%；ROE 25.55%（公告口径）；分红 73.25%。"),
    dict(id="SRC-AU-2022", type="company_filing", name="伊利股份", title="关于收购澳优乳业股份交割完成的公告",
         url="https://www.sse.com.cn/disclosure/listedinfo/announcement/c/new/2022-01-29/600887_20220129_3_9OfrXZiY.pdf",
         published_at="2022-01-29", period="2022-01-28", locator="交割公告", coverage=["acquisition"],
         notes="金港控股受让 530,824,763 股并认购 90,000,000 股新股，合计 62.45 亿港元。"),
    dict(id="SRC-AU-2024", type="company_filing", name="伊利股份", title="关于计提资产减值准备的公告（2024 年度）",
         url="https://pdf.dfcfw.com/pdf/H2_AN202504301821000000_1.pdf", published_at="2025-04-30",
         period="FY2024", locator="减值明细", coverage=["goodwill_impairment"],
         notes="2024 年计提澳优商誉减值 30.37 亿元、康益佳 0.39 亿元。"),
    dict(id="SRC-AU-2026H1", type="company_filing", name="伊利股份", title="关于计提资产减值准备的公告（2026 年半年度）",
         url="https://pdf.dfcfw.com/pdf/H2_AN202608261828487283_1.pdf", published_at="2026-08-26",
         period="2026H1", locator="减值明细", coverage=["goodwill_impairment"],
         notes="2026H1 计提资产减值 24.61 亿元，其中商誉 15.47 亿元、存货跌价 9.07 亿元。"),
    dict(id="SRC-YR-2026", type="exchange", name="香港交易所", title="中国优然牧业集团有限公司重续原料奶购销框架协议公告",
         url="https://www.hkexnews.hk/listedco/listconews/sehk/2026/0414/2026041301439_c.pdf", published_at="2026-04-14",
         period="2027-2029", locator="框架协议条款", coverage=["related_party"],
         notes="优然承诺每年不少于 70% 原奶产量售予伊利，伊利承诺采购剩余 30%；定价以同区域前五大牧场均价为基准。"),
    dict(id="SRC-SAM-2026", type="media", name="证券日报网", title="伊利股份互动平台回复：与山姆会员超市合作推出定制产品",
         url="http://www.zqrb.cn/gscy/ggkx/2026-01-22/A1769068961497.html", published_at="2026-01-22",
         period="2026-01-22", locator="互动平台问答", coverage=["customer_relation"],
         notes="提及柏菲兰牛奶、生牛乳绿豆雪糕、每益添山姆定制款乳酸菌饮料。"),
    dict(id="SRC-JD-2026", type="media", name="公司公告转载", title="伊利集团与京东集团签署战略合作协议",
         url="http://m.toutiao.com/group/7715401804627837459/", published_at="2026-12-03",
         period="2026-12-03", locator="签约报道", coverage=["customer_relation"],
         notes="全渠道零售、物流一体化、物资采购、AI 数智化四个方向。"),
    dict(id="SRC-IND-2026", type="industry", name="国家统计局 / 中国奶业协会",
         title="2026 年 1-10 月乳制品产量与前三季牛奶产量", url="https://www.stats.gov.cn/sj/zxfbhjd/202610/t20261019_1965618.html",
         published_at="2026-11-20", period="2026年1-10月", locator="月度产量数据", coverage=["industry_output"],
         notes="乳制品产量 2,576.0 万吨、同比 +6.5%；前三季牛奶产量 2,991 万吨、+2.4%。"),
    dict(id="SRC-IND-PRICE", type="industry", name="农业农村部 / 中国奶业协会",
         title="奶业经济月报（2026 年 11 月）与生鲜乳价格走势", url="http://news.foodmate.net/2026/12/wap_758554.html",
         published_at="2026-12-10", period="2026年11月", locator="生鲜乳收购价与存栏", coverage=["raw_milk_price"],
         notes="11 月生鲜乳合同价 3.12 元/公斤、同比 +3.0%；奶牛存栏 582.9 万头。"),
    dict(id="SRC-IND-POLICY", type="media", name="界面新闻", title="五部门发布乳制品产业提质升级指导意见",
         url="https://www.jiemian.com/article/15445463.html", published_at="2026-12-15",
         period="2026-12", locator="政策要点转述", coverage=["policy"],
         notes="媒体转述 2030 年奶源自给率 ≥70% 等目标，原文未取得。"),
    dict(id="SRC-FC-HT", type="media", name="华泰证券", title="伊利股份：2026Q3 业绩点评（目标价 35.19 元，买入）",
         url="https://pdf.dfcfw.com/pdf/H3_AP202610301831217849_1.pdf", published_at="2026-10-29",
         period="2026E-2028E", locator="盈利预测表", coverage=["broker_forecast"],
         notes="EPS 1.59/2.07/2.15 元；ROIC 2024 7.34%、2025 10.28%。"),
    dict(id="SRC-FC-HC", type="media", name="华创证券", title="伊利股份：2026Q3 业绩点评（目标价 36 元，强推）",
         url="http://m.hibor.net/wap_detail.aspx?id=4e869e3b02f2095a34f0e2698431c270", published_at="2026-10-30",
         period="2026E-2028E", locator="盈利预测表", coverage=["broker_forecast"],
         notes="归母净利 99.6/130.1/140.6 亿元；单季销售费用率 18.14%、管理费用率 3.92%。"),
    dict(id="SRC-FC-HX", type="media", name="华西证券", title="伊利股份：2026Q3 业绩点评（买入）",
         url="http://m.microbell.com/wap_detail.aspx?id=adb5b94ce35a27a0e96c9379707721f0", published_at="2026-11-01",
         period="2026E-2028E", locator="盈利预测表", coverage=["broker_forecast"],
         notes="归母净利 103/135/142 亿元。"),
    dict(id="SRC-FC-CX", type="media", name="财信证券", title="伊利股份：2026 三季报点评（买入）",
         url="https://stockpage.10jqka.com.cn/600887/worth/#forecast", published_at="2026-10-30",
         period="2026E-2028E", locator="盈利预测表", coverage=["broker_forecast"],
         notes="归母净利 100.47/131.57/141.08 亿元。"),
    dict(id="SRC-FC-QY", type="media", name="群益证券（香港）", title="伊利股份：2026Q3 业绩点评（买进）",
         url="https://stockpage.10jqka.com.cn/600887/worth/#forecast", published_at="2026-10-30",
         period="2026E-2028E", locator="盈利预测表", coverage=["broker_forecast"],
         notes="归母净利 100.5/138.9/149.1 亿元。"),
    dict(id="SRC-FC-HL", type="media", name="华龙证券", title="伊利股份：2026Q3 业绩点评（增持）",
         url="https://www.hlzq.com/resource/oss/view/j6bnZYDLNlYLaR02", published_at="2026-11-03",
         period="2026E-2028E", locator="盈利预测表", coverage=["broker_forecast"],
         notes="归母净利 102.09/129.58/137.20 亿元。"),
    dict(id="SRC-FC-CC", type="media", name="长城证券", title="伊利股份：2026Q3 业绩点评（买入）",
         url="https://stockpage.10jqka.com.cn/600887/worth/#forecast", published_at="2026-11-08",
         period="2026E-2028E", locator="盈利预测表", coverage=["broker_forecast"],
         notes="归母净利 103.65/131.18/144.33 亿元。"),
    dict(id="SRC-PLACE-2021", type="exchange", name="上海证券交易所", title="2021 年非公开发行股票发行结果暨股本变动公告",
         url="http://www.sse.com.cn/disclosure/listedinfo/announcement/c/new/2021-12-11/600887_20211211_2_SOOuer6R.pdf",
         published_at="2021-12-11", period="2021-12-09", locator="发行结果", coverage=["placement"],
         notes="发行价 37.89 元/股、317,953,285 股、募资净额 120.41 亿元、22 名投资者。"),
    dict(id="SRC-PLEDGE-2026", type="company_filing", name="伊利股份", title="关于股东股份质押及解除质押的公告（2026 年 12 月）",
         url="https://static.cninfo.com.cn/finalpage/2026-12-12/1225719897.PDF", published_at="2026-12-12",
         period="2026-12-09", locator="公告正文", coverage=["pledge"],
         notes="呼和浩特投资解质 4,417 万股，余质押 12,314 万股。"),
]

facts = []

def F(fid, metric, label, value, unit, period, ptype, data_date, disclosed_at, source_ids,
      source_field, status="reported", calculation=None, confidence="high", notes=None, category="financial"):
    facts.append(dict(id=fid, category=category, metric=metric, label=label, value=value, unit=unit,
                      period=period, period_type=ptype, data_date=data_date, disclosed_at=disclosed_at,
                      source_ids=source_ids, source_field=source_field, status=status,
                      calculation=calculation, restated=False, confidence=confidence, notes=notes))

YI = 100.0  # 亿元 -> CNY_million

FY = {
    "FY2021": dict(revenue=1101.44, gm=0.3062, net=87.05, adj=79.44, cfo=155.28, cfi=-77.97, cff=119.45,
                   assets=1019.62, liab=531.71, eq=477.08, gw=3.06, inv=89.17, capex=66.83),
    "FY2022": dict(revenue=1226.98, gm=0.3226, net=94.31, adj=85.86, cfo=134.20, cfi=-195.14, cff=87.81,
                   assets=1309.65, liab=768.22, eq=502.68, gw=49.54, inv=148.36, capex=66.46),
    "FY2023": dict(revenue=1257.58, gm=0.3258, net=104.29, adj=100.26, cfo=182.90, cfi=-160.45, cff=72.58,
                   assets=1516.20, liab=942.99, eq=535.39, gw=51.60, inv=125.12, capex=69.56),
    "FY2024": dict(revenue=1153.93, gm=0.3388, net=84.53, adj=60.11, cfo=217.40, cfi=-327.09, cff=-72.78,
                   assets=1537.18, liab=967.10, eq=531.80, gw=23.37, inv=107.45, capex=39.78),
    "FY2025": dict(revenue=1156.36, gm=0.3458, net=115.65, adj=110.68, cfo=143.44, cfi=-77.96, cff=-134.73,
                   assets=1520.99, liab=935.54, eq=546.56, gw=21.82, inv=108.23, capex=30.37),
}
BAL = {
    "FY2021": dict(cash=317.42, tfa=0.37, oca=34.14, ncdu=22.30, onca=35.18, st=125.96, lt=53.80, cp=6.68, bond=31.88),
    "FY2022": dict(cash=338.53, tfa=0.30, oca=52.86, ncdu=20.95, onca=87.21, st=267.99, lt=92.98, cp=9.83, bond=34.82),
    "FY2023": dict(cash=433.72, tfa=0.11, oca=64.38, ncdu=19.52, onca=197.13, st=397.55, lt=117.05, cp=24.35, bond=35.41),
    "FY2024": dict(cash=254.04, tfa=0.06, oca=171.25, ncdu=89.07, onca=292.59, st=363.55, lt=46.87, cp=92.30, bond=0.0),
    "FY2025": dict(cash=194.95, tfa=0.03, oca=178.42, ncdu=136.95, onca=287.47, st=456.31, lt=4.72, cp=44.15, bond=0.0),
}
MINORITY = {"FY2021": 10.83, "FY2022": 38.75, "FY2023": 37.82, "FY2024": 38.28, "FY2025": 38.89}

for y, d in FY.items():
    dd = "2026-04-29" if y != "FY2025" else "2026-04-29"
    dd = DISCLOSE[y]
    ym = y.replace("FY", "")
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
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "goodwill")
    F(f"F-{y}-INVENTORY", "inventory", "存货", round(d["inv"] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "inventory")
    F(f"F-{y}-CAPEX", "capex", "购建固定资产、无形资产和其他长期资产支付的现金", round(d["capex"] * YI, 1),
      "CNY_million", y, "FY", f"{ym}-12-31", dd, ["SRC-FIN-001"], "capex")
    # 资产负债表明细（净现金链条）
    b = BAL[y]
    labels = [("CASH", "cash", "货币资金", b["cash"]), ("TFA", "trading_financial_assets", "交易性金融资产", b["tfa"]),
              ("OCA", "other_current_assets", "其他流动资产", b["oca"]),
              ("NCDU", "noncurrent_due_within_year", "一年内到期的非流动资产", b["ncdu"]),
              ("ONCA", "other_noncurrent_assets", "其他非流动资产", b["onca"]),
              ("STDEBT", "short_term_debt", "短期借款", b["st"]),
              ("LTDEBT", "long_term_debt", "长期借款", b["lt"]),
              ("CPDEBT", "current_portion_noncurrent_liab", "一年内到期的非流动负债", b["cp"]),
              ("BOND", "bonds_payable", "应付债券", b["bond"])]
    for key, field, label, val in labels:
        F(f"F-{y}-{key}", field, label, round(val * YI, 1), "CNY_million", y, "FY", f"{ym}-12-31", dd,
          ["SRC-FIN-001"], field)
    F(f"F-{y}-MINORITY", "minority_equity", "少数股东权益", round(MINORITY[y] * YI, 1), "CNY_million", y, "FY",
      f"{ym}-12-31", dd, ["SRC-FIN-001"], "minority_equity")

F("F-FY2020-EQUITY-PARENT", "equity_parent", "归属于母公司股东权益（2020 年末，用于计算 2021 年平均 ROE）",
  round(303.84 * YI, 1), "CNY_million", "FY2020", "FY", "2020-12-31", "2021-04-29", ["SRC-FIN-001"],
  "equity_parent", notes="仅作平均权益计算基数，不构成趋势年度。")

# 年报加权 ROE 与扣非 ROE
for y, wa, adja in (("FY2023", 0.2020, 0.1936), ("FY2024", 0.1581, 0.1124), ("FY2025", 0.2087, 0.1997)):
    ym = y.replace("FY", "")
    F(f"F-{y}-ROE-WA", "roe_weighted", "加权平均净资产收益率（年报口径）", wa, "ratio", y, "FY",
      f"{ym}-12-31", DISCLOSE[y], ["SRC-AR-2025"], "roe_weighted",
      notes=f"年报披露加权平均 ROE；扣非后为 {adja:.2%}。")

# 2026 前三季 / 单季 / 半年
F("F-2026Q3-REVENUE", "revenue", "营业收入（前三季）", 93582.0, "CNY_million", "2026Q3", "YTD", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-FIN-001"], "revenue", notes="同比 +3.59%。")
F("F-2026Q3-NET-PROFIT", "net_profit_parent", "归母净利润（前三季）", 8804.0, "CNY_million", "2026Q3", "YTD",
  "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], "net_profit_parent", notes="同比 -15.56%。")
F("F-2026Q3-ADJ-NET-PROFIT", "adjusted_net_profit", "扣非归母净利润（前三季）", 8532.0, "CNY_million", "2026Q3",
  "YTD", "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], "adjusted_net_profit", notes="同比 -15.55%。")
F("F-2026Q3-CFO", "cfo", "经营活动现金流量净额（前三季）", 15441.0, "CNY_million", "2026Q3", "YTD", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-FIN-001"], "cfo", notes="上年同期 94.00 亿元。")
F("F-2026Q3-GROSS-MARGIN", "gross_margin", "销售毛利率（前三季）", 0.3581, "ratio", "2026Q3", "YTD",
  "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], "gross_margin")
F("F-2026Q3-SINGLE-REVENUE", "revenue", "营业收入（单季）", 29251.0, "CNY_million", "2026Q3", "Q", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-FIN-001"], "revenue", notes="单季同比 +2.40%。")
F("F-2026Q3-SINGLE-NET", "net_profit_parent", "归母净利润（单季）", 3045.0, "CNY_million", "2026Q3", "Q",
  "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], "net_profit_parent", notes="单季同比 -5.60%。")
F("F-2026Q3-SINGLE-ADJ", "adjusted_net_profit", "扣非归母净利润（单季）", 2936.0, "CNY_million", "2026Q3", "Q",
  "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], "adjusted_net_profit", notes="单季同比 -4.86%。")
F("F-2026Q3-SINGLE-GM", "gross_margin", "销售毛利率（单季）", 0.3444, "ratio", "2026Q3", "Q", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-FIN-001"], "gross_margin")
F("F-2026H1-REVENUE", "revenue", "营业收入（上半年）", 64331.0, "CNY_million", "2026H1", "H1", "2026-06-30",
  DISCLOSE["2026H1"], ["SRC-AR-2026Q3"], "revenue", notes="同比 +4.13%。")
F("F-2026H1-NET", "net_profit_parent", "归母净利润（上半年）", 5759.0, "CNY_million", "2026H1", "H1",
  "2026-06-30", DISCLOSE["2026H1"], ["SRC-AR-2026Q3"], "net_profit_parent", notes="同比 -20.02%。")
F("F-2026H1-IMPAIR", "asset_impairment", "资产减值损失（上半年）", 2461.0, "CNY_million", "2026H1", "H1",
  "2026-06-30", "2026-08-26", ["SRC-AU-2026H1"], "goodwill_impairment",
  notes="商誉 15.47 亿、存货跌价 9.07 亿、固定资产 0.018 亿；另信用减值 0.049 亿。全部为非现金项目。")

# 2026Q3 末资产负债表
Q3 = dict(assets=1570.52, liab=965.10, eq=568.40, minority=37.02, gw=6.33, inv=86.76, contract=51.08,
          cash=172.82, tfa=0.51, oca=185.68, ncdu=52.13, onca=469.995, st=598.77, lt=6.08, cp=1.81, bond=0.0)
for key, field, label, val in (
    ("TOTAL-ASSETS", "total_assets", "总资产", Q3["assets"]), ("TOTAL-LIAB", "total_liabilities", "总负债", Q3["liab"]),
    ("EQUITY-PARENT", "equity_parent", "归属于母公司股东权益", Q3["eq"]),
    ("MINORITY", "minority_equity", "少数股东权益", Q3["minority"]), ("GOODWILL", "goodwill", "商誉", Q3["gw"]),
    ("INVENTORY", "inventory", "存货", Q3["inv"]), ("CONTRACT-LIAB", "contract_liab", "合同负债", Q3["contract"]),
    ("CASH", "cash", "货币资金", Q3["cash"]), ("TFA", "trading_financial_assets", "交易性金融资产", Q3["tfa"]),
    ("OCA", "other_current_assets", "其他流动资产", Q3["oca"]),
    ("NCDU", "noncurrent_due_within_year", "一年内到期的非流动资产", Q3["ncdu"]),
    ("ONCA", "other_noncurrent_assets", "其他非流动资产", Q3["onca"]),
    ("STDEBT", "short_term_debt", "短期借款", Q3["st"]), ("LTDEBT", "long_term_debt", "长期借款", Q3["lt"]),
    ("CPDEBT", "current_portion_noncurrent_liab", "一年内到期的非流动负债", Q3["cp"]),
    ("BOND", "bonds_payable", "应付债券", Q3["bond"])):
    F(f"F-2026Q3-{key}", field, label, round(val * YI, 1), "CNY_million", "2026Q3", "Q", "2026-09-30",
      DISCLOSE["2026Q3"], ["SRC-FIN-001"], field)

# 净现金（计算值）
def net_cash_fact(prefix, period, ptype, data_date, disc, bal, minority):
    cash_like = bal["cash"] + bal["tfa"] + bal["oca"] + bal["ncdu"] + bal["onca"]
    debt = bal["st"] + bal["lt"] + bal["cp"] + bal["bond"]
    F(prefix + "-NET-CASH", "net_cash", "净现金（类现金减有息负债）", round((cash_like - debt) * YI, 1),
      "CNY_million", period, ptype, data_date, disc, ["SRC-FIN-001"], None, status="calculated",
      calculation=dict(formula="货币资金+交易性金融资产+其他流动资产+一年内到期的非流动资产+其他非流动资产-短期借款-长期借款-一年内到期的非流动负债-应付债券",
                       input_fact_ids=[f"F-{period}-CASH", f"F-{period}-TFA", f"F-{period}-OCA", f"F-{period}-NCDU",
                                       f"F-{period}-ONCA", f"F-{period}-STDEBT", f"F-{period}-LTDEBT",
                                       f"F-{period}-CPDEBT", f"F-{period}-BOND"]),
      notes=f"类现金 {cash_like:.1f} 亿元、有息负债 {debt:.1f} 亿元；其他流动资产与其他非流动资产的具体构成未逐项披露。")
    F(prefix + "-INTEREST-DEBT", "interest_bearing_debt", "有息负债合计", round(debt * YI, 1), "CNY_million",
      period, ptype, data_date, disc, ["SRC-FIN-001"], None, status="calculated",
      calculation=dict(formula="短期借款+长期借款+一年内到期的非流动负债+应付债券",
                       input_fact_ids=[f"F-{period}-STDEBT", f"F-{period}-LTDEBT", f"F-{period}-CPDEBT", f"F-{period}-BOND"]))
for y in FY:
    net_cash_fact(f"F-{y}", y, "FY", f"{y.replace('FY','')}-12-31", DISCLOSE[y], BAL[y], MINORITY[y])
net_cash_fact("F-2026Q3", "2026Q3", "Q", "2026-09-30", DISCLOSE["2026Q3"], Q3, Q3["minority"])

# ROIC（计算值）
ROIC_IC = {}
for y, d in FY.items():
    b = BAL[y]
    cash_like = b["cash"] + b["tfa"] + b["oca"] + b["ncdu"] + b["onca"]
    debt = b["st"] + b["lt"] + b["cp"] + b["bond"]
    ic = d["eq"] + MINORITY[y] + debt - cash_like
    ROIC_IC[y] = ic
    F(f"F-{y}-ROIC", "roic", "投入资本回报率（扣非净利/投入资本）", round(d["adj"] / ic, 4), "ratio", y, "FY",
      f"{y.replace('FY','')}-12-31", DISCLOSE[y], ["SRC-FIN-001"], None, status="calculated",
      calculation=dict(formula="扣非归母净利 ÷（归母权益+少数股东权益+有息负债−类现金）",
                       input_fact_ids=[f"F-{y}-ADJ-NET-PROFIT", f"F-{y}-EQUITY-PARENT", f"F-{y}-MINORITY",
                                       f"F-{y}-INTEREST-DEBT", f"F-{y}-NET-CASH"]),
      notes=f"投入资本 {ic:.2f} 亿元，其中已扣除类现金；若按含现金的总额口径，2025 年为 10.28%（华泰证券）。")
avg_roic = sum(facts[-1]["value"] for _ in [0])  # placeholder
vals = [f["value"] for f in facts if f["metric"] == "roic"]
F("F-ROIC-5Y-AVG", "roic_5y_avg", "五年平均 ROIC（2021-2025，净额口径）", round(sum(vals) / len(vals), 4), "ratio",
  "FY2021-FY2025", "FY", "2025-12-31", DISCLOSE["FY2025"], ["SRC-FIN-001"], None, status="calculated",
  calculation=dict(formula="2021-2025 五个年度 ROIC 的算术平均",
                   input_fact_ids=[f"F-FY{y}-ROIC" for y in ("2021", "2022", "2023", "2024", "2025")]),
  notes="净额口径把约 800 亿元类现金从投入资本中扣除，因此显著高于含现金口径；两种口径均远高于 6.8% 的 WACC。")

# 分产品
SEG = [("LIQUID", "液体乳", 70422.0, 0.3143, -0.061), ("POWDER", "奶粉及奶制品", 32769.0, 0.4158, 0.104),
       ("ICE", "冷饮", 9822.0, 0.3789, 0.126), ("OTHER", "其他产品", 1532.0, 0.0178, None)]
for key, label, rev, gm, gr in SEG:
    F(f"F-FY2025-SEG-{key}-REV", "segment_revenue_" + key.lower(), f"{label}收入", rev, "CNY_million", "FY2025", "FY",
      "2025-12-31", DISCLOSE["FY2025"], ["SRC-FIN-001"], "segment_revenue", notes=None if gr is None else f"同比 {gr:+.1%}")
    F(f"F-FY2025-SEG-{key}-GM", "segment_gross_margin_" + key.lower(), f"{label}毛利率", gm, "ratio", "FY2025", "FY",
      "2025-12-31", DISCLOSE["FY2025"], ["SRC-FIN-001"], "segment_gross_margin")
F("F-2026Q3-SEG-LIQUID-REV", "segment_revenue", "液体乳收入（前三季）", 55721.0, "CNY_million", "2026Q3", "YTD",
  "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], "segment_revenue", notes="同比 +1.42%")
F("F-2026Q3-SEG-POWDER-REV", "segment_revenue", "奶粉及奶制品收入（前三季）", 24823.0, "CNY_million", "2026Q3", "YTD",
  "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], "segment_revenue", notes="同比 +2.32%")
F("F-2026Q3-SEG-ICE-REV", "segment_revenue", "冷饮收入（前三季）", 10118.0, "CNY_million", "2026Q3", "YTD",
  "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], "segment_revenue", notes="同比 +7.32%")
F("F-2026Q3-SEG-OTHER-REV", "segment_revenue", "其他产品收入（前三季）", 2015.0, "CNY_million", "2026Q3", "YTD",
  "2026-09-30", DISCLOSE["2026Q3"], ["SRC-FIN-001"], "segment_revenue", notes="同比 +106.39%")
F("F-2026Q3-DEALERS", "dealer_count", "经销商数量（期末）", 17248, "count", "2026Q3", "Q", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-FIN-001"], "dealer_count", notes="同比净减 531 家；华南 5,062、华北 4,783、华中 3,475、华东 2,693。")

# 客户与供应商集中度
F("F-FY2025-TOP5-CUST", "top5_customer_sales", "前五名客户销售额合计", 9427.0, "CNY_million", "FY2025", "FY",
  "2025-12-31", DISCLOSE["FY2025"], ["SRC-AR-2025"], "customer_concentration",
  notes="占营业收入 8.15%，其中关联方销售额 0；公司未披露客户名称。")

# 分红、回购、增发
F("F-FY2025-DIV", "dividend_total", "现金分红总额（含税）", 8729.0, "CNY_million", "FY2025", "FY", "2025-12-31",
  DISCLOSE["FY2025"], ["SRC-AR-2025"], "dividend_per_share", notes="每股 1.38 元（年度 0.90 + 中期 0.48），分红率 75.48%；加回购合计 89.78 亿元、77.63%。")
F("F-2026-INTERIM-DIV", "dividend_total", "2026 年中期现金分红总额", 2654.0, "CNY_million", "2026H1", "H1",
  "2026-06-30", "2026-12-09", ["SRC-DIV-2026"], "dividend_per_share", notes="每股 0.42 元；回购专户 6,525,000 股不参与分配。")
F("F-2026-BUYBACK", "buyback_plan", "2026 年回购方案金额上限", 2000.0, "CNY_million", "2026", "FY", "2026-09-16",
  "2026-09-17", ["SRC-BUYBACK-2026"], "buyback", notes="10-20 亿元、价格上限 39.53 元/股、全部注销；截至 2026-12-10 已回购 6,525,000 股。")
F("F-FY2021-PLACEMENT", "placement_proceeds", "2021 年非公开发行募集资金净额", 12041.0, "CNY_million", "FY2021", "FY",
  "2021-12-09", "2021-12-11", ["SRC-PLACE-2021"], "placement", notes="37.89 元/股、317,953,285 股、22 名投资者。")

# 澳优并购与商誉链
F("F-AU-COST", "acquisition_cost", "收购澳优合并成本", 8735.0, "CNY_million", "2022", "FY", "2022-01-28",
  "2022-01-29", ["SRC-AU-2022"], "acquisition", notes="取得 59.17% 股权，合并成本 87.35 亿元。")
F("F-AU-GOODWILL", "goodwill_acquired", "收购澳优确认商誉", 4351.0, "CNY_million", "2022", "FY", "2022-01-28",
  "2022-01-29", ["SRC-AU-2022"], "acquisition", notes="可辨认净资产公允价值份额 43.84 亿元，商誉 43.51 亿元。")
F("F-AU-GOODWILL-PEAK", "goodwill_peak", "商誉峰值（2023 年末）", 5160.0, "CNY_million", "FY2023", "FY", "2023-12-31",
  DISCLOSE["FY2023"], ["SRC-FIN-001"], "goodwill")
F("F-AU-IMPAIR-2024", "goodwill_impairment", "2024 年计提商誉减值", 3037.0, "CNY_million", "FY2024", "FY", "2024-12-31",
  "2025-04-30", ["SRC-AU-2024"], "goodwill_impairment", notes="澳优 30.37 亿元，另康益佳 0.39 亿元。")
F("F-AU-IMPAIR-2026H1", "goodwill_impairment", "2026 年上半年计提商誉减值", 1547.0, "CNY_million", "2026H1", "H1",
  "2026-06-30", "2026-08-26", ["SRC-AU-2026H1"], "goodwill_impairment")
F("F-AU-IMPAIR-CUM", "goodwill_impairment_cum", "累计商誉减值", 4584.0, "CNY_million", "2022-2026H1", "FY", "2026-06-30",
  "2026-08-26", ["SRC-AU-2024", "SRC-AU-2026H1"], None, status="calculated",
  calculation=dict(formula="2024 年 30.37 + 2026H1 15.47（另 2025 年未计提）",
                   input_fact_ids=["F-AU-IMPAIR-2024", "F-AU-IMPAIR-2026H1"]),
  notes="累计减值 45.84 亿元，占商誉峰值 51.60 亿元的 88.8%；商誉余额 6.33 亿元。")

# 行业
F("F-IND-2026-10M-OUTPUT", "industry_output", "全国乳制品产量（1-10 月）", 2576.0, "10000_ton", "2026年1-10月", "YTD",
  "2026-10-31", "2026-11-20", ["SRC-IND-2026"], "industry_output", notes="同比 +6.5%；10 月单月 266.3 万吨、+9.6%。")
F("F-IND-2026Q3-MILK", "raw_milk_output", "全国牛奶产量（前三季）", 2991.0, "10000_ton", "2026Q3", "YTD",
  "2026-09-30", "2026-10-19", ["SRC-IND-2026"], "industry_output", notes="同比 +2.4%。")
F("F-IND-COW-STOCK", "cow_stock", "奶牛存栏（11 月末）", 582.9, "10000_head", "2026年11月", "POINT", "2026-11-30",
  "2026-12-10", ["SRC-IND-PRICE"], "raw_milk_price", notes="较 2024 年 2 月高点 648.5 万头累计去化 65.6 万头（-10.1%）。")
F("F-IND-RAW-MILK-PRICE", "raw_milk_price", "生鲜乳合同收购价（11 月）", 3.12, "CNY_per_kg", "2026年11月", "POINT",
  "2026-11-30", "2026-12-10", ["SRC-IND-PRICE"], "raw_milk_price", notes="同比 +3.0%；12 月第 1 周 3.14 元/公斤、+4.0%。")

# 股权结构
F("F-2026Q3-SHARE-HK", "shareholding", "香港中央结算持股比例", 0.0987, "ratio", "2026Q3", "Q", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-AR-2026Q3"], "shareholder_structure", notes="6.2444 亿股。")
F("F-2026Q3-SHARE-HHHT", "shareholding", "呼和浩特投资有限责任公司持股比例", 0.0851, "ratio", "2026Q3", "Q",
  "2026-09-30", "2026-10-26", ["SRC-LEGAL-2026"], "shareholder_structure", notes="5.3854 亿股，国有法人股东。")
F("F-2026Q3-SHARE-PAN", "shareholding", "潘刚持股比例", 0.0355, "ratio", "2026Q3", "Q", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-AR-2026Q3"], "shareholder_structure", notes="2.2476 亿股，董事长兼总裁。")
F("F-FY2025-TOP10-SHARE", "shareholding", "前十名股东合计持股比例", 0.3331, "ratio", "2026Q3", "Q", "2026-09-30",
  DISCLOSE["2026Q3"], ["SRC-AR-2026Q3"], "shareholder_structure")

# 行情
F("F-MKT-CAP", "market_cap", "总市值", 213354.0, "CNY_million", "2026-12-16", "POINT", "2026-12-16",
  "2026-12-16", ["SRC-MKT-001"], "market_cap", category="market")
F("F-MKT-PRICE", "price", "收盘价（盘中）", 33.73, "CNY_per_share", "2026-12-16", "POINT", "2026-12-16",
  "2026-12-16", ["SRC-MKT-001"], "price", category="market", notes="XD 除息日，昨收 34.44 元。")
F("F-MKT-PE", "pe_ttm", "市盈率 TTM", 21.458, "multiple", "2026-12-16", "POINT", "2026-12-16", "2026-12-16",
  ["SRC-MKT-001"], "pe_ttm", category="market")
F("F-MKT-PB", "pb", "市净率", 3.75, "multiple", "2026-12-16", "POINT", "2026-12-16", "2026-12-16",
  ["SRC-MKT-001"], "pb", category="market", notes="同花顺 12-15 收盘口径 3.8794。")
F("F-MKT-PE-2020", "pe_ttm", "市盈率（2020 年末）", 38.13, "multiple", "FY2020", "POINT", "2020-12-31",
  "2021-01-04", ["SRC-MKT-002"], "pe_ttm", category="market", notes="2020-12-31 收盘 44.37 元、总市值 2,698.86 亿元。")
F("F-MKT-PE-2025", "pe_ttm", "市盈率（2025 年末）", 15.64, "multiple", "FY2025", "POINT", "2025-12-31",
  "2026-01-05", ["SRC-MKT-002"], "pe_ttm", category="market", notes="2025-12-31 收盘 28.60 元、总市值 1,809.05 亿元。")
F("F-MKT-DIV-YIELD", "dividend_yield", "股息率 TTM", 0.0396, "ratio", "2026-12-15", "POINT", "2026-12-15",
  "2026-12-16", ["SRC-MKT-002"], "dividend_yield", category="market")

# 同业
PEERS = {
    "MN": dict(name="蒙牛乳业", rev=82245.0, net=1545.0, gm=0.3989, nm=0.0197, roe=0.0377),
    "GM": dict(name="光明乳业", rev=23895.0, net=-149.0, gm=0.1726, nm=-0.0112, roe=-0.0160),
    "XR": dict(name="新乳业", rev=11233.0, net=731.0, gm=0.2918, nm=0.0672, roe=0.2104),
    "FEI": dict(name="中国飞鹤", rev=18113.0, net=1939.0, gm=0.6501, nm=0.1071, roe=0.0770),
}
for k, v in PEERS.items():
    F(f"F-PEER-{k}-REV", "peer_revenue_" + k, f"{v['name']}营业收入", v["rev"], "CNY_million", "FY2025", "FY",
      "2025-12-31", "2026-04-30", ["SRC-FIN-002"], "revenue")
    F(f"F-PEER-{k}-NET", "peer_net_profit_" + k, f"{v['name']}归母净利润", v["net"], "CNY_million", "FY2025", "FY",
      "2025-12-31", "2026-04-30", ["SRC-FIN-002"], "net_profit_parent")
    F(f"F-PEER-{k}-GM", "peer_gross_margin_" + k, f"{v['name']}毛利率", v["gm"], "ratio", "FY2025", "FY", "2025-12-31",
      "2026-04-30", ["SRC-FIN-002"], "gross_margin")
    F(f"F-PEER-{k}-NM", "peer_net_margin_" + k, f"{v['name']}净利率", v["nm"], "ratio", "FY2025", "FY", "2025-12-31",
      "2026-04-30", ["SRC-FIN-002"], "net_margin")
    F(f"F-PEER-{k}-ROE", "peer_roe_" + k, f"{v['name']}ROE", v["roe"], "ratio", "FY2025", "FY", "2025-12-31",
      "2026-04-30", ["SRC-FIN-002"], "roe")

products = [
    dict(id="P-LIQUID", name="液体乳（金典、安慕希、优酸乳、纯牛奶）", type="product",
         use="常温与低温白奶、酸奶、乳酸菌饮料，家庭日常饮用与礼赠", charging_model="按箱/提经销，出厂价结算，终端价随渠道浮动",
         revenue_contribution=70422.0, evidence_period="FY2025", status="confirmed", source_ids=["SRC-FIN-001"],
         notes="2025 年收入 704.22 亿元、占 60.9%、毛利率 31.43%；2026 前三季 557.21 亿元、+1.42%。"),
    dict(id="P-POWDER", name="奶粉及奶制品（金领冠、佳贝艾特、成人粉、奶酪）", type="product",
         use="婴幼儿配方粉、成人营养粉、奶酪与黄油", charging_model="按罐/盒经销与直营，婴配粉通过母婴店与电商",
         revenue_contribution=32769.0, evidence_period="FY2025", status="confirmed", source_ids=["SRC-FIN-001"],
         notes="2025 年收入 327.69 亿元、毛利率 41.58%；婴配粉零售份额 18.3%、成人粉 25.0%。"),
    dict(id="P-ICE", name="冷饮（巧乐兹、甄稀、须尽欢）", type="product",
         use="冰淇淋与雪糕，季节性消费", charging_model="按箱经销，冷链配送到终端冰柜",
         revenue_contribution=9822.0, evidence_period="FY2025", status="confirmed", source_ids=["SRC-FIN-001"],
         notes="2025 年收入 98.22 亿元、+12.6%、毛利率 37.89%；连续 31 年国内冷饮第一。"),
    dict(id="P-CHANNEL", name="B2B 定制与餐饮渠道产品", type="service",
         use="为山姆、京东等渠道与餐饮客户定制的大包装与专供规格", charging_model="按订单供货，渠道定制规格与专属价格",
         revenue_contribution=None, evidence_period="2026", status="confirmed", source_ids=["SRC-SAM-2026"],
         notes="公司未披露定制业务收入；2026 前三季直营渠道 47.21 亿元、+49.73%。"),
]

relationships = [
    dict(id="REL-SUP-001", subject="内蒙古伊利实业集团股份有限公司", counterparty="中国优然牧业集团有限公司（09858.HK）",
         relation="supplier", product="生鲜乳（原料奶）", amount=None, amount_unit=None, period="2027-2029",
         status="confirmed", source_ids=["SRC-YR-2026"], confirmed=True, evidence_period="2026-04-13",
         notes="伊利持股 36.07%（2026-06 末）；优然承诺每年不少于 70% 原奶产量售予伊利，伊利承诺采购剩余 30%；定价以同区域前五大牧场（不含优然）向伊利供货均价为基准。媒体称三年累计购销超 700 亿元，公告未披露金额上限。"),
    dict(id="REL-SUP-002", subject="内蒙古伊利实业集团股份有限公司", counterparty="前五名供应商（名称未披露）",
         relation="supplier", product="原奶、包材、大包粉、饲料等", amount=None, amount_unit=None, period="FY2025",
         status="confirmed", source_ids=["SRC-AR-2025"], confirmed=True, evidence_period="FY2025",
         notes="年报披露前五名供应商合计采购额占比，未披露名称与金额；包材（利乐、奥瑞金等）与饲料供应商名称未披露，检索范围为年报、半年报、关联交易公告。"),
    dict(id="REL-DOWN-001", subject="内蒙古伊利实业集团股份有限公司", counterparty="山姆会员商店（沃尔玛中国）",
         relation="channel", product="柏菲兰牛奶、生牛乳绿豆雪糕、每益添定制乳酸菌饮料、安慕希有机酸奶",
         amount=None, amount_unit=None, period="2026", status="confirmed", source_ids=["SRC-SAM-2026"],
         confirmed=True, evidence_period="2026-01-22",
         notes="公司在互动平台确认与山姆合作推出多款定制产品；具体销售额未披露。"),
    dict(id="REL-DOWN-002", subject="内蒙古伊利实业集团股份有限公司", counterparty="京东集团",
         relation="channel", product="全渠道零售、物流一体化、物资采购、AI 数智化", amount=None, amount_unit=None,
         period="2026-12-03", status="confirmed", source_ids=["SRC-JD-2026"], confirmed=True,
         evidence_period="2026-12-03",
         notes="2026-12-03 签署战略合作协议；2014 年入驻京东超市、2017 年接入京东到家、2021 年签框架协议。协议金额未披露。"),
    dict(id="REL-DOWN-003", subject="内蒙古伊利实业集团股份有限公司", counterparty="前五名客户（名称未披露）",
         relation="customer", product="液体乳、奶粉、冷饮", amount=9427.0, amount_unit="CNY_million", period="FY2025",
         status="confirmed", source_ids=["SRC-AR-2025"], confirmed=True, evidence_period="FY2025",
         notes="前五名客户合计 94.27 亿元、占营业收入 8.15%，关联方销售额为 0；公司未披露客户名称。"),
]

insider_transactions = [
    dict(id="INS-2026-001", person="潘刚", role="director", action="decrease", status="completed", nature="active",
         plan_announced_at="2026-01-28", executed_from="2026-01-29", executed_at="2026-03-16",
         disclosed_at="2026-03-18", shares=61990309, price=26.51, amount=1643460524.17,
         holding_before="4.53%", holding_after="3.55%", method="集中竞价",
         source_ids=["SRC-INS-2026"],
         notes="董事长兼总裁；减持均价由金额除以股数计算约 26.51 元，公告给出价格区间 25.61-27.34 元。公司披露用途为偿还股权激励认购与二级市场购股形成的股票质押融资借款。"),
]
insider_coverage = dict(status="complete", start_date="2021-01-01", end_date="2026-12-16",
                        source_ids=["SRC-INS-2026", "SRC-AR-2025", "SRC-INS-2025"],
                        no_records_statement="2021-01-01 至 2026-12-16 期间，未发现控股股东、实际控制人或其一致行动人的增持记录（公司无控股股东、无实际控制人）；董事、监事、高级管理人员的主动二级市场交易均为减持，未发现任何董监高主动增持。",
                        limitation="原副总裁刘春海 2023 年退休后减持 631.75 万股、2026-04-07 时任非董事的张丽卖出 2,600 股，因成交日期或身份口径未逐笔取得原始公告，未登记为独立记录；两者均为减持，不改变「已核验主动交易全部为减持」的方向判断。赵成霞、潘刚的股份质押与呼和浩特投资的解质属担保行为，不计入增减持。")

assumptions = [
    dict(id="A-REV-2027", name="2027 年收入增速", value="+4.0%", scenario="base",
         basis="2026 前三季收入 +3.59%、液体乳转正 +1.42%，奶粉 +2.32%；原奶价格自 2026-04 回升，量增空间有限，收入增长主要来自结构升级与渠道定制。悲观 -1.0%，乐观 +6.0%。",
         risk="若原奶继续上涨压缩促销空间、或常温奶销量再度下滑，收入可能零增长。", source_ids=["SRC-FIN-001", "SRC-IND-PRICE"]),
    dict(id="A-MARGIN", name="核心经营利润率路径", value="10.1%→10.5%", scenario="base",
         basis="2025 年扣除投资收益后的核心经营利润率约 10.0%；毛利率由产品结构改善每年提升 0.2-0.3 个百分点，销售费用率维持 18% 左右。悲观 8.0-8.8%，乐观 10.6-11.5%。",
         risk="原奶涨价周期若持续两年以上，毛利率改善会被成本吞掉；行业促销加剧则费用率上行。", source_ids=["SRC-FIN-001", "SRC-FC-HC"]),
    dict(id="A-WACC", name="加权平均资本成本", value="6.8%", scenario="all",
         basis="无风险利率取 10 年期国债 1.76%，股权风险溢价 7.0%，β 0.9，股权成本 8.06%；税前债务成本 2.8%、税率 18%，有息负债占市值 22.1%，得 WACC 6.8%。悲观 7.3%，乐观 6.4%。",
         risk="若按 5.8% 折现，基准权益价值升至 3,138 亿元；折现率是结论最敏感的单一参数。", source_ids=["SRC-MKT-002"]),
    dict(id="A-TERM", name="永续增长率与终值再投资", value="2.0%，再投资率 g/ROIC=10%", scenario="base",
         basis="乳制品总量已进入低个位数增长，长期名义增速取 2.0%；终值再投资按 g/ROIC（ROIC 20%）扣减，避免增长不付代价。悲观 1.0%、乐观 2.5%。",
         risk="若长期通缩或人口下降导致人均消费下滑，永续增速应为负。", source_ids=["SRC-IND-2026"]),
    dict(id="A-NETCASH", name="净现金计入权益桥接的金额", value="240 亿元", scenario="base",
         basis="2026Q3 类现金 881.1 亿元减有息负债 606.7 亿元为 274.5 亿元；其他流动资产 185.7 亿元与其他非流动资产 470.0 亿元构成未逐项披露，按 20% 折让约 34 亿元后取 240 亿元。悲观 180 亿元、乐观 260 亿元。",
         risk="若其他流动资产中含大额待抵扣税款或预付款而非存款，可计入的部分更低。", source_ids=["SRC-FIN-001", "SRC-AUDIT-2025"]),
    dict(id="A-CAPEX", name="资本开支强度", value="3.4% 收入", scenario="base",
         basis="2025 年购建长期资产 30.37 亿元（占收入 2.6%）、折旧摊销 45.95 亿元，产能已过扩张高峰；预测期按 3.4% 计，略高于 2025 年以反映更新需求。",
         risk="若重启产能扩张或收购上游牧场，自由现金流会低于预测。", source_ids=["SRC-FIN-001"]),
    dict(id="A-PROB", name="三情景概率", value="25%/50%/25%", scenario="all",
         basis="研究者主观赋值：行业总量转正（2026 年 1-10 月乳制品产量 +6.5%）但公司利润率受原奶成本压制，基准概率最高；悲观情景对应原奶持续上涨叠加份额流失，乐观对应结构升级与费用率下降同时兑现。",
         risk="概率为主观判断，无第三方一致概率可比。", source_ids=["SRC-IND-2026"]),
]

conflicts = [
    dict(id="C-001", topic="2023 年 ROE 口径", description="2019 年激励第五个解锁期公告称 2023 年 ROE 25.55%，2023 年年报加权平均 ROE 为 20.20%，差异 5.35 个百分点。",
         resolution="第四章财务表采用年报加权口径 20.20%；激励考核达成情况按公告口径 25.55% 引用并注明。", resolution_status="resolved",
         source_ids=["SRC-EQ-2024", "SRC-AR-2025"], items=["SRC-EQ-2024", "SRC-AR-2025"]),
    dict(id="C-002", topic="2026Q3 核心经营利润率", description="华创证券口径 10.4%（核心经营利润 30.2 亿元、+7.0%），华龙证券口径 12.08%（+0.60pp），差 1.7 个百分点，两家对「核心」的定义不同。",
         resolution="正文不采用任一「核心经营利润率」，改用毛利率、费用率与净利率原表数据；机构口径仅作并列引用。", resolution_status="resolved",
         source_ids=["SRC-FC-HC", "SRC-FC-HL"], items=["SRC-FC-HC", "SRC-FC-HL"]),
    dict(id="C-003", topic="优然牧业三年购销规模 700 亿元", description="媒体称新框架协议三年累计购销规模预计超 700 亿元；港交所公告只给出 70%/30% 的采购承诺与定价机制，未披露金额上限。",
         resolution="正文引用 70%/30% 承诺与定价机制，700 亿元标注为媒体口径，不作为采购金额事实。", resolution_status="resolved",
         source_ids=["SRC-YR-2026"], items=["SRC-YR-2026"]),
    dict(id="C-004", topic="五部门乳制品提质升级指导意见目标值", description="仅取得媒体转述（2030 年奶源自给率 ≥70% 等），未取得文件原文。",
         resolution="正文只写政策方向与已确认的发布事实，具体目标值标注「媒体转述」，不作为量化假设。", resolution_status="resolved",
         source_ids=["SRC-IND-POLICY"], items=["SRC-IND-POLICY"]),
]

FC = [("SRC-FC-HT", "华泰证券", "2026-10-29", [100.6, 130.9, 136.0], "目标价 35.19 元、买入；EPS 1.59/2.07/2.15 元按总股本 63.25 亿股折算。"),
      ("SRC-FC-HC", "华创证券", "2026-10-30", [99.6, 130.1, 140.6], "目标价 36 元、强推。"),
      ("SRC-FC-HX", "华西证券", "2026-11-01", [103.0, 135.0, 142.0], "买入。"),
      ("SRC-FC-CX", "财信证券", "2026-10-30", [100.47, 131.57, 141.08], "买入。"),
      ("SRC-FC-QY", "群益证券（香港）", "2026-10-30", [100.5, 138.9, 149.1], "买进。"),
      ("SRC-FC-HL", "华龙证券", "2026-11-03", [102.09, 129.58, 137.2], "增持。"),
      ("SRC-FC-CC", "长城证券", "2026-11-08", [103.65, 131.18, 144.33], "买入。")]
forecasts = []
for i, (sid, inst, date, vals_, note) in enumerate(FC, 1):
    for j, per in enumerate(("2026E", "2027E", "2028E")):
        forecasts.append(dict(id=f"FC-{i:02d}-{per}", kind="estimate", institution=inst, source_ids=[sid],
                              locator="盈利预测表", published_at=date, estimate_as_of="2026-12-16",
                              basis_filing_date="2026-09-30", period=per, period_type="FY",
                              metric="net_profit_parent", value=vals_[j], currency="CNY", unit="CNY_100million",
                              notes=note + " 归母净利润口径。"))
for per in ("2026E", "2027E", "2028E"):
    ids = [f["id"] for f in forecasts if f["period"] == per]
    vals_ = sorted(f["value"] for f in forecasts if f["period"] == per)
    med = vals_[len(vals_) // 2]
    forecasts.append(dict(id=f"FC-AGG-{per}", kind="aggregate", institution="7 家券商研报", sample_count=7,
                          aggregation="median", source_ids=["SRC-FC-HT", "SRC-FC-HC", "SRC-FC-HX", "SRC-FC-CX",
                                                           "SRC-FC-QY", "SRC-FC-HL", "SRC-FC-CC"],
                          estimate_as_of="2026-12-16", sample_window="2026-10-29 至 2026-11-08",
                          basis_filing_date="2026-09-30", period=per, period_type="FY",
                          metric="net_profit_parent", value=med, minimum=vals_[0], maximum=vals_[-1],
                          currency="CNY", unit="CNY_100million",
                          calculation=dict(formula="7 家机构同口径归母净利预测的中位数", input_forecast_ids=ids),
                          notes="自行汇总；样本为 2026Q3 报告后发布的 7 家机构，均为归母净利润口径。"))

model = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "model_out.json")))
YN = 1e8  # 亿元 -> 元

def scenario(key, wacc, g, next_cf, net_cash, prob):
    cf = [dict(years=i + 1, amount=round(v * YN, 2)) for i, v in enumerate(model["scen"][key]["fcff"])]
    return dict(cash_flows=cf, discount_rate=wacc,
                terminal=dict(type="perpetuity", growth_rate=g, next_cash_flow=round(next_cf * YN, 2)),
                equity_adjustments=[
                    dict(name="净现金（类现金减有息负债，已折让）",
                         basis=f"2026Q3 类现金 881.1 亿元减有息负债 606.7 亿元为 274.5 亿元；其他流动资产与其他非流动资产构成未逐项披露，折让后取 {net_cash:.0f} 亿元。",
                         amount=round(net_cash * YN, 2), kind="non_operating"),
                    dict(name="联营与权益投资（账面值）",
                         basis="2026Q3 长期股权投资 53.91 亿元 + 其他权益工具投资 24.51 亿元；主要为优然牧业 36.07% 股权等，按账面值计入，未按市值重估。",
                         amount=7840000000.0, kind="non_operating"),
                    dict(name="少数股东权益", basis="2026Q3 少数股东权益 37.02 亿元", amount=-3702000000.0,
                         kind="other_claim"),
                ], probability=prob)

valuation = dict(as_of_date=AS_OF, method="fcff", currency="CNY", ticker="600887.SH", exchange="SSE", security_class="A_share", benchmark_scenario="base",
                 required_discount=0.25,
                 margin_basis="基准情景权益价值 2,561.2 亿元，要求 25% 折价，覆盖原奶价格上行、2027 年利润率不及预期、董事长大额减持与质押、澳优剩余商誉与无形资产敞口、无实际控制人下的资本配置偏离等风险；对应最高观察市值 1,920.9 亿元（30.37 元/股）。",
                 scenarios=dict(bear=scenario("bear", 0.073, 0.010, model["scen"]["bear"]["next"], 180, 0.25),
                                base=scenario("base", 0.068, 0.020, model["scen"]["base"]["next"], 240, 0.50),
                                bull=scenario("bull", 0.064, 0.025, model["scen"]["bull"]["next"], 260, 0.25)))

price_assessment = dict(
    verdict="wait",
    reason="当前总市值 2,133.5 亿元，较基准情景权益价值 2,561.2 亿元折价 16.7%，但按 25% 安全边际要求，最高观察市值 1,920.9 亿元（30.37 元/股），现价仍高约 11.1%。主要反方风险：2026 前三季归母净利 -15.6%、原奶合同价自 2026-04 连续回升、董事长潘刚减持 6,199 万股且仍高比例质押，叠加公司无控股股东与实际控制人；基准价值对折现率高度敏感（WACC 7.3% 时仅剩 10.3% 空间）。")

pack = dict(schema_version="1.0.0",
            research=dict(company="内蒙古伊利实业集团股份有限公司", company_name="内蒙古伊利实业集团股份有限公司",
                          ticker="600887.SH", exchange="SSE", security_class="A_share", as_of_date=AS_OF,
                          as_of_time="2026-12-16T11:20:00+08:00", financials_through=FIN_THROUGH,
                          market_data_as_of="2026-12-16T11:12:00+08:00", currency="CNY", unit="CNY_million",
                          accounting_standard="CAS", delivery_mode="complete", limitations=[], listed_at="1996-03-12"),
            sources=sources, facts=facts, products=products, relationships=relationships,
            insider_transactions=insider_transactions, insider_coverage=insider_coverage,
            assumptions=assumptions, conflicts=conflicts, institution_forecasts=forecasts,
            quote=dict(ticker="600887.SH", exchange="SSE", security_class="A_share", price=33.73, currency="CNY",
                       market_cap=213354000000.0, as_of="2026-12-16T11:12:00+08:00", source_ids=["SRC-MKT-001"],
                       notes="2026-12-16 盘中（XD 除息日）；总股本 6,325,360,667 股，其中有限售股 3,143.09 万股；PE(TTM) 21.458、PB 3.75。"),
            valuation=valuation, price_assessment=price_assessment)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "facts.json")
json.dump(pack, open(out, "w"), ensure_ascii=False, indent=1)
print("facts:", len(facts), "sources:", len(sources), "forecasts:", len(forecasts))
print("5y avg ROIC:", round(sum(vals) / len(vals), 4))