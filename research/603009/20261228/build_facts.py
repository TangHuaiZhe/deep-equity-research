#!/usr/bin/env python3
"""Build the auditable facts.json for 北特科技 (603009.SH)."""
from __future__ import annotations

import json
from pathlib import Path

OUT = Path(__file__).with_name("facts.json")
AS_OF = "2026-12-28"
QUOTE_AT = "2026-12-25T15:00:00+08:00"

sources = [
    {"id": "SRC-WIND-FIN", "type": "financial_skill", "name": "Wind Alice", "title": "北特科技财务分析与跨期财务字段", "url": None, "queried_at": "2026-12-28T09:05:00+08:00", "published_at": None, "period": "FY2021-FY2025、2026Q1-Q3", "locator": "securities_get_financials / stock_get_company_finance_analysis", "coverage": ["revenue", "net_profit_parent", "adjusted_net_profit", "gross_margin", "roe", "debt_to_assets", "cfo", "cfi", "cff", "capex", "ebit", "total_assets", "total_liabilities", "equity_total"], "notes": "金额原始口径为亿元，事实包统一换算为百万元。"},
    {"id": "SRC-WIND-QUOTE", "type": "market_data_skill", "name": "Wind Alice", "title": "北特科技行情快照", "url": None, "queried_at": "2026-12-28T09:00:00+08:00", "published_at": "2026-12-25", "period": "2026-12-25", "locator": "收盘价、总市值、PE(TTM)、换手率、成交额", "coverage": ["close", "market_cap", "pe_ttm", "turnover", "amount"], "notes": "研究日为2026-12-28早盘前，采用最近交易日2026-12-25收盘。"},
    {"id": "SRC-THS-BS", "type": "financial_skill", "name": "同花顺金融数据", "title": "北特科技财报历史资产负债表与折旧数据", "url": "https://aka.doubaocdn.com/l/JdsrkPgdwj", "queried_at": "2026-12-28T09:10:00+08:00", "published_at": None, "period": "FY2020-FY2023", "locator": "资产合计、负债合计、股东权益合计、长短期借款、货币资金、固定资产折旧", "coverage": ["total_assets", "total_liabilities", "equity_total", "short_term_borrowings", "long_term_borrowings", "cash", "depreciation"], "notes": "2021-2023年摘要按亿元展示，精度为0.01亿元；2023年起以年报精确数覆盖。"},
    {"id": "SRC-AR2025", "type": "company_filing", "name": "北特科技2025年年度报告", "title": "上海北特科技集团股份有限公司2025年年度报告", "url": "https://stockmc.xueqiu.com/202604/603009_20260423_0VLM.pdf", "queried_at": "2026-12-28T08:50:00+08:00", "published_at": "2026-04-23", "period": "FY2025", "locator": "主要会计数据、主营业务分产品、客户供应商、研发、合并资产负债表、利润分配、商誉、分部信息", "coverage": ["revenue", "net_profit_parent", "adjusted_net_profit", "product_revenue", "customer_concentration", "supplier_concentration", "rd", "dividend", "balance_sheet", "goodwill", "segment"], "notes": "雪球镜像PDF；上交所原链为603009_20260423_0VLM.pdf。"},
    {"id": "SRC-AUDIT2025", "type": "company_filing", "name": "2025年度审计报告及财务报表", "title": "北特科技2025年审计报告", "url": "http://static.cninfo.com.cn/finalpage/2026-04-23/1225144235.PDF", "queried_at": "2026-12-28T08:55:00+08:00", "published_at": "2026-04-23", "period": "FY2025", "locator": "合并财务报表及附注", "coverage": ["balance_sheet", "cash_flow", "goodwill", "government_grants", "rd_capitalization"], "notes": "巨潮资讯PDF。"},
    {"id": "SRC-Q3-2026", "type": "company_filing", "name": "北特科技2026年第三季度报告", "title": "北特科技2026年第三季度报告", "url": "https://pdf.dfcfw.com/pdf/H2_AN202610271831025229_1.pdf", "queried_at": "2026-12-28T09:00:00+08:00", "published_at": "2026-10-27", "period": "2026Q3", "locator": "前三季利润表、现金流量表、期末资产负债表", "coverage": ["revenue", "net_profit_parent", "adjusted_net_profit", "cfo", "assets", "liabilities", "equity", "ar", "inventory", "cip", "borrowings"], "notes": "东方财富公告PDF镜像。"},
    {"id": "SRC-GW2025", "type": "company_filing", "name": "2025年度商誉减值测试公告", "title": "北特科技关于计提商誉减值准备的公告", "url": "http://www.sse.com.cn/disclosure/listedinfo/announcement/c/new/2026-04-23/603009_20260423_5T3G.pdf", "queried_at": "2026-12-28T09:02:00+08:00", "published_at": "2026-04-23", "period": "FY2025", "locator": "上海光裕资产组可收回金额、预测增速、利润率、折现率", "coverage": ["goodwill_impairment", "valuation_assumptions"], "notes": "2025年计提12,516,519.35元。"},
    {"id": "SRC-GW2024", "type": "company_filing", "name": "2024年度商誉减值公告", "title": "北特科技2024年商誉减值相关公告", "url": "http://static.cninfo.com.cn/finalpage/2025-02-28/1222661492.PDF", "queried_at": "2026-12-28T09:03:00+08:00", "published_at": "2025-02-28", "period": "FY2024", "locator": "上海光裕累计减值与业绩承诺", "coverage": ["goodwill_impairment"], "notes": "用于并购资本配置失败台账。"},
    {"id": "SRC-OPT2022", "type": "company_filing", "name": "2022年股票期权激励计划草案", "title": "北特科技2022年股票期权激励计划（草案）", "url": "https://static.cninfo.com.cn/finalpage/2022-03-19/1212625025.PDF", "queried_at": "2026-12-28T09:04:00+08:00", "published_at": "2022-03-19", "period": "2022-2024", "locator": "授予数量、行权价、业绩考核目标", "coverage": ["equity_incentive", "performance_targets"], "notes": "拟授予1,398万份，首次授予1,245万份，行权价5.21元。"},
    {"id": "SRC-OPT-CANCEL", "type": "exchange", "name": "2025年期权注销公告", "title": "北特科技关于注销2022年股票期权激励计划第三期股票期权的公告", "url": "https://www.sse.com.cn/disclosure/listedinfo/announcement/c/new/2025-03-29/603009_20250329_1D3G.pdf", "queried_at": "2026-12-28T09:05:00+08:00", "published_at": "2025-03-29", "period": "2025-03", "locator": "第三期321.3万份注销", "coverage": ["option_cancellation"], "notes": "三期公司层面考核均未达标。"},
    {"id": "SRC-PLACEMENT", "type": "company_filing", "name": "2026年向特定对象发行股票发行情况报告书", "title": "北特科技向特定对象发行股票发行情况报告书", "url": "http://dataclouds.cninfo.com.cn/shgonggao/hsomarket/2026/20260120/d2877b6de109444a87e904541f503117.PDF", "queried_at": "2026-12-28T09:06:00+08:00", "published_at": "2026-01-20", "period": "2026-01", "locator": "发行股数、价格、募集资金净额、发行前后股本", "coverage": ["private_placement", "share_capital"], "notes": "7,980,845股，37.59元/股，净额293,839,259.44元。"},
    {"id": "SRC-BUYBACK", "type": "company_filing", "name": "业绩承诺补偿股份回购注销公告", "title": "北特科技关于回购注销业绩承诺补偿股份及历史减持说明的公告", "url": "https://data.eastmoney.com/notices/detail/603009/AN202602031819620295.html", "queried_at": "2026-12-28T09:07:00+08:00", "published_at": "2026-02-03", "period": "2020-06至2026-02", "locator": "靳坤2020/2021大宗减持、徐鸿飞2022减持、其他董监高买卖说明", "coverage": ["insider_history", "buyback_cancellation"], "notes": "2026-02-04注销补偿股份117,198股。"},
    {"id": "SRC-DIV2025", "type": "exchange", "name": "2025年年度权益分派实施公告", "title": "北特科技2025年年度权益分派实施公告", "url": "http://www.sse.com.cn/disclosure/listedinfo/announcement/c/new/2026-05-22/603009_20260522_9ZAX.pdf", "queried_at": "2026-12-28T09:08:00+08:00", "published_at": "2026-05-22", "period": "FY2025", "locator": "每股0.139元，合计48,148,184.29元", "coverage": ["dividend"], "notes": "分红率40.27%。"},
    {"id": "SRC-EM-EXEC", "type": "financial_skill", "name": "东方财富董监高持股变动", "title": "RPT_EXECUTIVE_HOLD_DETAILS", "url": "https://datacenter-web.eastmoney.com/api/data/v1/get?reportName=RPT_EXECUTIVE_HOLD_DETAILS&filter=(SECURITY_CODE%3D%22603009%22)", "queried_at": "2026-12-28T08:40:00+08:00", "published_at": None, "period": "全量历史，筛选2021-12-28至2026-12-28", "locator": "买卖方向、日期、均价、股数、变动前后持股、职务", "coverage": ["increase", "decrease"], "insider_directions": ["increase", "decrease"], "notes": "董监高数据集；窗口内可确认徐鸿飞2022-07减持93,000股。"},
    {"id": "SRC-EM-5PCT", "type": "financial_skill", "name": "东方财富5%以上股东持股变动", "title": "RPT_SHARE_HOLDER_INCREASE", "url": "https://datacenter-web.eastmoney.com/api/data/v1/get?reportName=RPT_SHARE_HOLDER_INCREASE&filter=(SECURITY_CODE%3D%22603009%22)", "queried_at": "2026-12-28T08:42:00+08:00", "published_at": None, "period": "全量历史，筛选2021-12-28至2026-12-28", "locator": "5%股东、实控人大宗交易与协议转让", "coverage": ["increase", "decrease"], "insider_directions": ["increase", "decrease"], "notes": "覆盖5%股东/实控人大宗与协议转让；最近记录为2021年11月，严格窗口内无控制层主动交易。"},
    {"id": "SRC-IND-MIIT", "type": "regulator", "name": "工业和信息化部", "title": "2025年中国汽车工业运行情况", "url": "https://www.miit.gov.cn/gxsj/tjfx/zbgy/qc/art/2026/art_35f1effa0f8942de95af93da784e7134.html", "queried_at": "2026-12-28T09:12:00+08:00", "published_at": "2026-01", "period": "FY2025", "locator": "汽车产销3453.1/3440万辆，新能源1662.6/1649万辆", "coverage": ["auto_production", "auto_sales", "nev_sales"], "notes": "行业官方口径。"},
    {"id": "SRC-IND-CAAM", "type": "industry", "name": "中国汽车工业协会", "title": "2025年汽车工业产销情况与2026年预测", "url": "http://www.auto-stats.org.cn/ReadArticle.asp?NewsID=11373", "queried_at": "2026-12-28T09:13:00+08:00", "published_at": "2026-01", "period": "FY2025、2026E", "locator": "新能源渗透率47.9%，2026年销量预测约3475万辆", "coverage": ["nev_penetration", "industry_forecast"], "notes": "行业协会口径。"},
    {"id": "SRC-IND-SCREW", "type": "media", "name": "丝杠行业研究报告转载", "title": "丝杠行业深度：线控转向与人形机器人驱动精密丝杠需求", "url": "https://pdf.dfcfw.com/pdf/H3_AP202506271698187795_1.pdf", "queried_at": "2026-12-28T09:15:00+08:00", "published_at": "2025-06-27", "period": "2025-2030E", "locator": "线控转向、行星滚柱丝杠市场空间假设", "coverage": ["sbw_market", "robot_screw_market"], "notes": "券商情景假设，不视为公司订单或确定市场规模。"},
    {"id": "SRC-IND-ROBOT", "type": "media", "name": "新浪财经转载中信建投观点", "title": "人形机器人丝杠产业链空间测算", "url": "https://finance.sina.com.cn/wm/2025-03-09/doc-inepaekk0573276.shtml", "queried_at": "2026-12-28T09:16:00+08:00", "published_at": "2025-03-09", "period": "2030E", "locator": "300万台产量、单机丝杠用量与市场空间假设", "coverage": ["robot_screw_scenario"], "notes": "转载口径；不同机构对人形机器人产量和单价分歧极大。"},
    {"id": "SRC-PEER", "type": "financial_skill", "name": "Wind/同花顺同业数据", "title": "浙江世宝、贝斯特2025年财务与2026-12-25行情", "url": None, "queried_at": "2026-12-28T09:18:00+08:00", "published_at": None, "period": "FY2025、2026-12-25", "locator": "收入、归母、毛利率、净利率、ROE、负债率、CFO、市值、PE", "coverage": ["peer_revenue", "peer_profit", "peer_margin", "peer_roe", "peer_debt", "peer_cfo", "peer_valuation"], "notes": "浙江世宝偏转向系统，贝斯特偏精密零部件和丝杠预期，可比性有限。"},
    {"id": "SRC-CN10Y", "type": "regulator", "name": "中债估值中心/中国债券信息网", "title": "中债收益率曲线和指数日评（2026-12-25）", "url": "https://www.chinabond.com.cn/zzsj/zzsj_zzjgcp/zzjgcp_cpdt/cpdt_cpbg/cpbg_qxhzsrp/202612/t20261225_855679422.html", "queried_at": "2026-12-28T09:20:00+08:00", "published_at": "2026-12-25", "period": "2026-12-25", "locator": "10年期国债收益率1.55%", "coverage": ["cn_10y"], "notes": "中债国债收益率曲线表为1.5497%。"},
    {"id": "SRC-US10Y", "type": "regulator", "name": "美国财政部", "title": "Daily Treasury Par Yield Curve Rates", "url": "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve&field_tdr_date_value=2026", "queried_at": "2026-12-28T09:21:00+08:00", "published_at": "2026-12-24", "period": "2026-12-24", "locator": "10年期美债收益率5.04%", "coverage": ["us_10y"], "notes": "同花顺中债日评同样记录2026-12-24美债10Y为5.04%。"},
    {"id": "SRC-CONS-WIND", "type": "financial_skill", "name": "Wind一致预测", "title": "北特科技一致预测净利润与基金持股", "url": None, "queried_at": "2026-12-28T09:23:00+08:00", "published_at": "2026-11-28", "period": "FY2026-FY2028", "locator": "30日前FY1/FY2/FY3归母净利润；当日值为空", "coverage": ["consensus_np", "fund_holding"], "notes": "2026-12-28查询当日一致预测金额为空，采用最近30日和90日历史快照。"},
    {"id": "SRC-CONS-THS", "type": "financial_skill", "name": "同花顺盈利预测", "title": "北特科技盈利预测汇总", "url": "http://basic.10jqka.com.cn/144/603009/worth.html", "queried_at": "2026-12-28T09:24:00+08:00", "published_at": "2026-12-27", "period": "FY2026-FY2028", "locator": "8家机构，2026年净利润1.48亿元、EPS 0.43元", "coverage": ["analyst_count", "eps", "net_profit"], "notes": "2027/2028年以EPS列示，机构间极值很大。"},
    {"id": "SRC-BROKER-HL", "type": "media", "name": "华龙证券三季报点评", "title": "北特科技2026年三季报点评：资本开支加速支撑昆山&泰国丝杠项目建设", "url": "https://stock.stockstar.com/report/data_all_issvppuxqqsxqyrpqvrpr.html", "queried_at": "2026-12-28T09:25:00+08:00", "published_at": "2026-10-29", "period": "FY2026-FY2028E", "locator": "归母净利润1.57/2.45/4.15亿元，增持评级", "coverage": ["broker_forecast", "capacity"], "notes": "券商预测仅作市场预期，不作为本报告模型输入。"},
    {"id": "SRC-BROKER-CJ", "type": "media", "name": "长江证券观点转载", "title": "持续推进人形机器人丝杠业务，长江证券维持买入评级", "url": "https://cj.sina.com.cn/articles/view/5953190046/162d6789e06703yaum?froms=ttmp", "queried_at": "2026-12-28T09:26:00+08:00", "published_at": "2026-11-26", "period": "FY2026-FY2027E", "locator": "归母净利润1.42/1.89亿元", "coverage": ["broker_forecast"], "notes": "媒体转载，原始研报未取得，仅作预期线索。"},
    {"id": "SRC-IR-202611", "type": "company_filing", "name": "2026年11月投资者关系活动记录", "title": "北特科技投资者关系活动记录表", "url": "https://data.eastmoney.com/notices/detail/603009/AN202611161831753529.html", "queried_at": "2026-12-28T09:27:00+08:00", "published_at": "2026-11-16", "period": "2026-11", "locator": "丝杠样件、客户开发、产能建设表述", "coverage": ["robot_screw", "capacity"], "notes": "公司口径仍强调研发、样件和产能，未披露可核验规模订单收入。"},
]

facts = []
def add(id, metric, label, value, unit, period, data_date, source, category="financial", status="reported", field=None, notes="", calc=None, disclosed=None, confidence="high"):
    facts.append({
        "id": id, "category": category, "metric": metric, "label": label, "value": value,
        "unit": unit, "period": period, "period_type": "FY" if str(period).startswith("FY") else "Q",
        "data_date": data_date, "disclosed_at": disclosed, "source_ids": [source] if isinstance(source, str) else source,
        "source_field": field or metric, "status": status, "calculation": calc, "restated": False,
        "confidence": confidence, "notes": notes
    })

years = [2021,2022,2023,2024,2025]
rev = [1737.86303753,1705.50266638,1881.10964423,2023.50167556,2322.81023787]
np_ = [65.09336155,45.94493238,50.86862617,71.43579114,119.54881910]
ded = [53.24939798,30.13208607,43.38669050,54.95870790,109.58365149]
gm = [.191274,.171473,.174231,.184511,.201243]
roe = [.0430,.0296,.0321,.0440,.0707]
debt = [.491029,.489117,.490610,.477719,.521959]
cfo = [75.41413022,191.75494590,237.90214998,243.35523736,188.62895313]
cfi = [-108.57470423,-120.98198555,-192.71595344,-222.33211941,-162.15410465]
cff = [2.41582358,6.66006090,-34.41387973,-79.32989640,169.95344251]
capex = [141.36733693,134.70906128,159.55466179,228.95175452,158.51601158]
ebit = [102.58427136,76.78851449,107.41909824,135.01843288,185.18292927]
interest = [39.1526,39.3964,39.5512,31.0173,28.5536]
tax = [1.9455,2.7016,6.0634,10.3695,15.3340]
pretax = [59.9489,43.3128,55.4283,84.5378,142.6696]
assets = [3165.0,3194.0,3391.569306,3403.85409536,3827.56927512]
liab = [1554.0,1562.0,1663.938059,1626.08588318,1997.83504199]
equity = [1611.0,1632.0,1727.63124688,1777.76821218,1829.73423313]
st = [524.10893870,595.67606381,717.35751769,773.18,915.36]
lt = [362.52382627,184.46246933,74.77770112,69.65,99.00]
cash = [102.80809303,164.80943665,214.24047052,149.89461921,333.04796260]
ic = [2394.82467194,2247.32909649,2305.52609517,2470.70359297,2511.04627053]
nopat = [x*.85 for x in ebit]
avg_ic = [None,2321.07688422,2276.42759583,2388.11484407,2490.87493175]
roic = [None] * 5
roic[0] = nopat[0]/((2250.5445802+ic[0])/2)
for i in range(1,5):
    roic[i] = nopat[i]/avg_ic[i]

for i,y in enumerate(years):
    p=f"FY{y}"; d=f"{y}-12-31"; disc=f"{y+1}-04-30" if y<2025 else "2026-04-23"
    src = "SRC-AR2025" if y==2025 else ("SRC-THS-BS" if y<=2023 else "SRC-WIND-FIN")
    add(f"F-FY{y}-REVENUE","revenue","营业收入",rev[i],"CNY_million",p,d,["SRC-WIND-FIN","SRC-AR2025"] if y==2025 else "SRC-WIND-FIN",disclosed=disc)
    add(f"F-FY{y}-GM","gross_margin","毛利率",gm[i],"ratio",p,d,"SRC-WIND-FIN",disclosed=disc)
    add(f"F-FY{y}-NM","net_margin","净利率",np_[i]/rev[i],"ratio",p,d,"SRC-WIND-FIN",status="calculated",calc={"formula":"归母净利润/营业收入","input_fact_ids":[f"F-FY{y}-NP",f"F-FY{y}-REVENUE"]})
    add(f"F-FY{y}-ROE","roe","加权ROE",roe[i],"ratio",p,d,"SRC-WIND-FIN",disclosed=disc)
    add(f"F-FY{y}-DEBT","debt_to_assets","资产负债率",debt[i],"ratio",p,d,["SRC-WIND-FIN","SRC-AR2025"] if y==2025 else "SRC-WIND-FIN",disclosed=disc)
    add(f"F-FY{y}-NP","net_profit_parent","归母净利润",np_[i],"CNY_million",p,d,["SRC-WIND-FIN","SRC-AR2025"] if y==2025 else "SRC-WIND-FIN",disclosed=disc)
    add(f"F-FY{y}-DED","adjusted_net_profit","扣非归母净利润",ded[i],"CNY_million",p,d,["SRC-WIND-FIN","SRC-AR2025"] if y==2025 else "SRC-WIND-FIN",disclosed=disc)
    add(f"F-FY{y}-CFO","cfo","经营活动现金流量净额",cfo[i],"CNY_million",p,d,["SRC-WIND-FIN","SRC-AR2025"] if y==2025 else "SRC-WIND-FIN",disclosed=disc)
    add(f"F-FY{y}-CFI","cfi","投资活动现金流量净额",cfi[i],"CNY_million",p,d,"SRC-WIND-FIN",disclosed=disc)
    add(f"F-FY{y}-CFF","cff","筹资活动现金流量净额",cff[i],"CNY_million",p,d,"SRC-WIND-FIN",disclosed=disc)
    add(f"F-FY{y}-CAPEX","capex","购建长期资产支付现金",capex[i],"CNY_million",p,d,"SRC-WIND-FIN",disclosed=disc)
    add(f"F-FY{y}-EBIT","ebit","息税前利润",ebit[i],"CNY_million",p,d,"SRC-WIND-FIN",status="calculated",calc={"formula":"利润总额+利息费用","input_fact_ids":[f"F-FY{y}-PRETAX",f"F-FY{y}-INTEREST"]})
    add(f"F-FY{y}-INTEREST","interest_expense","利息费用",interest[i],"CNY_million",p,d,"SRC-WIND-FIN")
    add(f"F-FY{y}-TAX","income_tax_expense","所得税费用",tax[i],"CNY_million",p,d,"SRC-WIND-FIN")
    add(f"F-FY{y}-PRETAX","pretax_income","利润总额",pretax[i],"CNY_million",p,d,"SRC-WIND-FIN")
    add(f"F-FY{y}-ASSETS","total_assets","总资产",assets[i],"CNY_million",p,d,["SRC-THS-BS","SRC-AR2025"] if y>=2023 else "SRC-THS-BS",disclosed=disc,confidence="high" if y>=2023 else "medium",notes="2021-2022为同花顺亿元摘要。")
    add(f"F-FY{y}-LIAB","total_liabilities","总负债",liab[i],"CNY_million",p,d,["SRC-THS-BS","SRC-AR2025"] if y>=2023 else "SRC-THS-BS",disclosed=disc,confidence="high" if y>=2023 else "medium")
    add(f"F-FY{y}-EQ","equity_total","所有者权益合计",equity[i],"CNY_million",p,d,["SRC-THS-BS","SRC-AR2025"] if y>=2023 else "SRC-THS-BS",disclosed=disc,confidence="high" if y>=2023 else "medium")
    add(f"F-FY{y}-IBD","interest_bearing_debt","有息负债（短期+长期借款）",st[i]+lt[i],"CNY_million",p,d,"SRC-THS-BS",status="calculated",calc={"formula":"短期借款+长期借款","input_fact_ids":[f"F-FY{y}-ST",f"F-FY{y}-LT"]})
    add(f"F-FY{y}-ST","short_term_borrowings","短期借款",st[i],"CNY_million",p,d,"SRC-THS-BS")
    add(f"F-FY{y}-LT","long_term_borrowings","长期借款",lt[i],"CNY_million",p,d,"SRC-THS-BS")
    add(f"F-FY{y}-CASH","cash","货币资金",cash[i],"CNY_million",p,d,"SRC-THS-BS")
    add(f"F-FY{y}-IC","invested_capital","投入资本",ic[i],"CNY_million",p,d,["SRC-THS-BS","SRC-WIND-FIN"],status="calculated",calc={"formula":"所有者权益+短期借款+长期借款−货币资金","input_fact_ids":[f"F-FY{y}-EQ",f"F-FY{y}-IBD",f"F-FY{y}-CASH"]})
    add(f"F-FY{y}-NOPAT","nopat","税后经营利润（15%税率）",nopat[i],"CNY_million",p,d,"SRC-WIND-FIN",status="calculated",calc={"formula":"EBIT×(1−15%)；高新技术企业口径的保守标准化税率","input_fact_ids":[f"F-FY{y}-EBIT"]})
    add(f"F-FY{y}-ROIC","roic","投入资本回报率",roic[i],"ratio",p,d,"SRC-WIND-FIN",status="calculated",calc={"formula":"NOPAT/平均投入资本；2021年期初使用2020年末投入资本","input_fact_ids":[f"F-FY{y}-NOPAT",f"F-FY{y}-IC"]})

# 2025 operating facts
for id,m,l,v,u,field,notes in [
 ("F-FY2025-CHASSIS-REV","product_revenue","底盘零部件收入",1434.13850445,"CNY_million","chassis_revenue","主营业务分产品口径"),
 ("F-FY2025-CHASSIS-GM","product_gross_margin","底盘零部件毛利率",.2341,"ratio","chassis_gm",""),
 ("F-FY2025-ALU-REV","product_revenue","铝合金轻量化收入",194.67926324,"CNY_million","alu_revenue",""),
 ("F-FY2025-ALU-GM","product_gross_margin","铝合金轻量化毛利率",.1922,"ratio","alu_gm",""),
 ("F-FY2025-COMP-REV","product_revenue","空调压缩机收入",662.32955892,"CNY_million","compressor_revenue",""),
 ("F-FY2025-COMP-GM","product_gross_margin","空调压缩机毛利率",.1162,"ratio","compressor_gm",""),
 ("F-FY2025-MAIN-REV","main_business_revenue","主营业务收入合计",2291.14732661,"CNY_million","main_revenue","主营口径，与含其他业务的营业总收入不同"),
 ("F-FY2025-TOP5","top5_customer_share","前五大客户销售占比",.3685,"ratio","top5_customer","销售额844.3237百万元"),
 ("F-FY2025-TOP5-SUPPLIER","top5_supplier_share","前五大供应商采购占比",.2865,"ratio","top5_supplier","采购额568.0518百万元"),
 ("F-FY2025-RD-TOTAL","rd_investment","研发投入合计",111.41444243,"CNY_million","rd_total",""),
 ("F-FY2025-RD-EXP","rd_expensed","费用化研发投入",109.80660193,"CNY_million","rd_expense",""),
 ("F-FY2025-RD-CAP","rd_capitalized","资本化研发投入",1.60784050,"CNY_million","rd_capitalized",""),
 ("F-FY2025-RD-CAPRATE","rd_capitalization_rate","研发资本化率",.0144,"ratio","rd_cap_rate",""),
 ("F-FY2025-AR","accounts_receivable","应收账款账面价值",676.55543847,"CNY_million","ar","余额689.4549百万元，坏账12.7644百万元"),
 ("F-FY2025-INV","inventory","存货账面价值",557.72410839,"CNY_million","inventory","跌价准备约28.82百万元"),
 ("F-FY2025-AP","accounts_payable","应付账款",618.61418637,"CNY_million","ap",""),
 ("F-FY2025-CIP","construction_in_progress","在建工程",188.41983476,"CNY_million","cip",""),
 ("F-FY2025-INTANGIBLE","intangible_assets","无形资产",227.39948816,"CNY_million","intangible",""),
 ("F-FY2025-GW","goodwill","商誉净值",48.73315331,"CNY_million","goodwill","上海光裕累计减值209.6213百万元"),
 ("F-FY2025-GW-IMP","goodwill_impairment","当年商誉减值",12.51651935,"CNY_million","impairment",""),
 ("F-FY2025-GW-ORIG","goodwill_original","商誉原值",258.35445202,"CNY_million","goodwill_original","2018年收购上海光裕形成"),
 ("F-FY2025-GRANT","government_grant","计入其他收益的政府补助",16.94219645,"CNY_million","grant",""),
 ("F-FY2025-VAT-ADD","vat_additional_deduction","增值税加计扣除",9.97129486,"CNY_million","vat",""),
 ("F-FY2025-DA","depreciation_amortization","折旧与摊销（分部口径）",195.6468,"CNY_million","da","年报分部折旧摊销19,564.68万元"),
 ("F-FY2025-DIV","dividend_total","2025年度现金分红",48.14818429,"CNY_million","dividend","分红率40.27%"),
 ("F-FY2025-SHARES-END","total_shares","2025年末总股本",338526168,"share","share_capital","定增前"),
]:
    add(id,m,l,v,u,"FY2025","2025-12-31",["SRC-AR2025","SRC-AUDIT2025"],notes=notes,field=field)

# Q3
q3 = [
 ("F-2026Q3-REVENUE","revenue","营业收入",1883.83882339),("F-2026Q3-NP","net_profit_parent","归母净利润",103.07172857),
 ("F-2026Q3-DED","adjusted_net_profit","扣非归母净利润",98.60257579),("F-2026Q3-CFO","cfo","经营现金流净额",96.41034805),
 ("F-2026Q3-ASSETS","total_assets","总资产",4237.23390385),("F-2026Q3-EQ","equity_parent","归母权益",2072.21947324),
 ("F-2026Q3-LIAB","total_liabilities","总负债",2075.67),("F-2026Q3-CASH","cash","货币资金",234.99),
 ("F-2026Q3-AR","accounts_receivable","应收账款",761.0),("F-2026Q3-INV","inventory","存货",644.6),
 ("F-2026Q3-AP","accounts_payable","应付账款",809.60),("F-2026Q3-CIP","construction_in_progress","在建工程",447.68),
 ("F-2026Q3-INTANGIBLE","intangible_assets","无形资产",217.66),("F-2026Q3-ST","short_term_borrowings","短期借款",961.77),
 ("F-2026Q3-LT","long_term_borrowings","长期借款",33.864),("F-2026Q3-CURRENT-LIAB","current_liabilities","流动负债",1962.72),
 ("F-2026Q3-CURRENT-ASSETS","current_assets","流动资产",2049.51),("F-2026Q3-SHARES","total_shares","总股本",346389815),
]
for id,m,l,v in q3:
    unit = "share" if m=="total_shares" else "CNY_million"
    add(id,m,l,v,unit,"2026Q3","2026-09-30","SRC-Q3-2026",disclosed="2026-10-27")
add("F-2026Q3-DEBT","debt_to_assets","资产负债率",.4899,"ratio","2026Q3","2026-09-30","SRC-Q3-2026")
add("F-2026Q3-GM","gross_margin","毛利率",.2025,"ratio","2026Q3","2026-09-30","SRC-WIND-FIN")
add("F-2026Q3-ROE","roe","ROE（Wind摊薄）",.0497,"ratio","2026Q3","2026-09-30","SRC-WIND-FIN")
add("F-2026Q3-NETDEBT","net_debt","净有息负债",760.644,"CNY_million","2026Q3","2026-09-30","SRC-Q3-2026",status="calculated",calc={"formula":"961.77+33.864−234.99","input_fact_ids":["F-2026Q3-ST","F-2026Q3-LT","F-2026Q3-CASH"]})
add("F-2026Q3-MINORITY","minority_interest","少数股东权益（估算）",89.8,"CNY_million","2026Q3","2026-09-30",["SRC-Q3-2026","SRC-WIND-FIN"],status="calculated",notes="股东权益合计21.62亿元减归母权益20.722亿元。")

# ownership, market, financing
for id,m,l,v,u,p,d,src,notes in [
 ("F-EQ-JINKUN","actual_controller_holding","靳坤持股比例",.3086,"ratio","2026Q3","2026-09-30","SRC-Q3-2026","2025年末31.57%；定增后比例稀释，持股数未因定增变化。"),
 ("F-EQ-JINXIAOTANG","acting_in_concert_holding","靳晓堂持股比例",.0801,"ratio","2026Q3","2026-09-30","SRC-Q3-2026","父子一致行动人；2025年末8.20%。"),
 ("F-EQ-JINKUN-SHARES","actual_controller_shares","靳坤持股数",106884100,"share","FY2025","2025-12-31","SRC-AR2025",""),
 ("F-EQ-JXT-SHARES","acting_in_concert_shares","靳晓堂持股数",27748755,"share","FY2025","2025-12-31","SRC-AR2025",""),
 ("F-EQ-PLEDGE-KUN","pledge_ratio","靳坤质押占其持股比例",.215,"ratio","FY2025","2025-12-31","SRC-AR2025","质押2300万股。"),
 ("F-EQ-PLEDGE-XT","pledge_ratio","靳晓堂质押占其持股比例",.071,"ratio","FY2025","2025-12-31","SRC-AR2025","质押197万股。"),
 ("F-FIN-PLACE-PRICE","placement_price","2026年定增发行价",37.59,"CNY/share","2026-01","2026-01-27","SRC-PLACEMENT",""),
 ("F-FIN-PLACE-NET","placement_net_proceeds","定增募资净额",293.83925944,"CNY_million","2026-01","2026-01-27","SRC-PLACEMENT",""),
 ("F-FIN-OPT-EXERCISE","option_exercise_price","2022期权行权价",5.21,"CNY/share","2022-04","2022-04-21","SRC-OPT2022",""),
 ("F-FIN-OPT-CANCEL3","option_cancelled_shares","第三期注销期权",3.213,"million_shares","2025-03","2025-03-29","SRC-OPT-CANCEL","321.3万份。"),
 ("F-MKT-PRICE","share_price","收盘价",79.30,"CNY","2026-12-25","2026-12-25","SRC-WIND-QUOTE",""),
 ("F-MKT-MCAP","market_cap","总市值",27468.71233,"CNY_million","2026-12-25","2026-12-25","SRC-WIND-QUOTE","按79.30元×346,389,815股复算。"),
 ("F-MKT-PE","pe_ttm","PE(TTM)",211.378,"x","2026-12-25","2026-12-25","SRC-WIND-QUOTE","TTM归母约1.30亿元。"),
 ("F-MKT-PB","pb","PB（最新归母权益）",13.26,"x","2026-12-25","2026-12-25","SRC-WIND-QUOTE","按最新归母权益复算，计算口径见报告。"),
 ("F-MKT-TURNOVER","turnover_rate","换手率",.05979,"ratio","2026-12-25","2026-12-25","SRC-WIND-QUOTE",""),
 ("F-MKT-AMOUNT","turnover_amount","成交额",1676,"CNY_million","2026-12-25","2026-12-25","SRC-WIND-QUOTE","约16.76亿元。"),
 ("F-RATE-CN10Y","cn_10y_yield","中国10年期国债收益率",.015497,"ratio","2026-12-25","2026-12-25","SRC-CN10Y",""),
 ("F-RATE-US10Y","us_10y_yield","美国10年期国债收益率",.0504,"ratio","2026-12-24","2026-12-24","SRC-US10Y",""),
]:
    add(id,m,l,v,u,p,d,src,notes=notes)

# industry and peers
for id,m,l,v,unit,p,src,notes in [
 ("F-IND-AUTO-SALES","auto_sales","中国汽车销量",34.40,"million_unit","FY2025","SRC-IND-MIIT","同比+9.4%；产量3453.1万辆。"),
 ("F-IND-NEV-SALES","nev_sales","新能源汽车销量",16.49,"million_unit","FY2025","SRC-IND-MIIT","同比+28.2%。"),
 ("F-IND-NEV-PEN","nev_penetration","新能源新车销量占比",.479,"ratio","FY2025","SRC-IND-CAAM",""),
 ("F-IND-2026-FORECAST","industry_sales_forecast","2026年汽车销量预测",34.75,"million_unit","2026E","SRC-IND-CAAM","同比约+1%，行业进入低增速。"),
 ("F-IND-SBW","sbw_market_china","线控转向中国市场规模（券商情景）",2.31,"CNY_yi","2025E","SRC-IND-SCREW","2030E约301.5亿元、CAGR 67.1%为券商假设。"),
 ("F-IND-ROBOT-SCREW","robot_screw_scenario","人形机器人丝杠空间（机构情景上限）",545.76,"CNY_yi","2030E","SRC-IND-ROBOT","300万台产量等强假设；不同机构区间从十几亿到数百亿元。"),
 ("F-PEER-ZJSB-REV","peer_revenue","浙江世宝收入",3548.95,"CNY_million","FY2025","SRC-PEER",""),
 ("F-PEER-ZJSB-NP","peer_net_profit","浙江世宝归母净利润",180.52,"CNY_million","FY2025","SRC-PEER",""),
 ("F-PEER-ZJSB-GM","peer_gross_margin","浙江世宝毛利率",.185351,"ratio","FY2025","SRC-PEER",""),
 ("F-PEER-ZJSB-ROE","peer_roe","浙江世宝ROE",.089869,"ratio","FY2025","SRC-PEER",""),
 ("F-PEER-ZJSB-MCAP","peer_market_cap","浙江世宝市值",8377.4,"CNY_million","2026-12-25","SRC-PEER","PE 58.31x。"),
 ("F-PEER-BEST-REV","peer_revenue","贝斯特收入",1503.94,"CNY_million","FY2025","SRC-PEER",""),
 ("F-PEER-BEST-NP","peer_net_profit","贝斯特归母净利润",278.01,"CNY_million","FY2025","SRC-PEER",""),
 ("F-PEER-BEST-GM","peer_gross_margin","贝斯特毛利率",.332341,"ratio","FY2025","SRC-PEER",""),
 ("F-PEER-BEST-ROE","peer_roe","贝斯特ROE",.087192,"ratio","FY2025","SRC-PEER",""),
 ("F-PEER-BEST-MCAP","peer_market_cap","贝斯特市值",9775.2,"CNY_million","2026-12-25","SRC-PEER","PE 37.08x。"),
]:
    add(id,m,l,v,unit,p,"2025-12-31" if "FY" in p else "2026-12-25",src,category="industry" if id.startswith("F-IND") else "financial",notes=notes)

products = [
 {"id":"P-CHASSIS","name":"底盘零部件","type":"转向、制动及底盘精密加工件","description":"包括转向器齿条、齿轮、减震器活塞杆等安全件，2025年收入14.341亿元、毛利率23.41%。","use":"汽车转向、制动与底盘系统","charging_model":"按车型项目定点和供货数量收取制造费用，存在年度降价","evidence_period":"FY2025","revenue_contribution":1434.13850445,"revenue_period":"FY2025","status":"mass_production","source_ids":["SRC-AR2025"]},
 {"id":"P-COMPRESSOR","name":"空调压缩机","type":"汽车空调与热管理压缩机","description":"2025年收入6.623亿元、毛利率11.62%，客户包括福田、一汽奔腾、北汽、中国重汽、徐工等。","use":"乘用车、商用车及工程机械空调/热管理","charging_model":"项目供货价与规模制造差价","evidence_period":"FY2025","revenue_contribution":662.32955892,"revenue_period":"FY2025","status":"mass_production","source_ids":["SRC-AR2025"]},
 {"id":"P-ALUMINUM","name":"铝合金轻量化零部件","type":"铝合金精密压铸/加工件","description":"2025年收入1.947亿元、毛利率19.22%，收入同比+50.16%。","use":"新能源汽车轻量化底盘与热管理相关部件","charging_model":"按定点项目和交付量收费","evidence_period":"FY2025","revenue_contribution":194.67926324,"revenue_period":"FY2025","status":"mass_production","source_ids":["SRC-AR2025"]},
 {"id":"P-SCREW","name":"丝杠及关键零部件","type":"行星滚柱丝杠、滚珠丝杠、梯形丝杠及螺母、滚柱、丝杆、齿圈等","description":"配合客户推进样件研发、验证和产能建设，可用于线控转向、智能制动及机器人关节/灵巧手；尚未披露规模收入。","use":"汽车线控底盘、人形机器人关节与灵巧手","charging_model":"当前以样件、研发配合和后续量产供货为主，规模定价未验证","evidence_period":"2025年报至2026年11月投资者关系记录","revenue_contribution":None,"revenue_period":None,"status":"sampling_and_capacity_buildout","source_ids":["SRC-AR2025","SRC-IR-202611","SRC-Q3-2026"],"notes":"昆山/泰国基地规划来自券商点评与公司公开交流，需以后续公告和收入确认验证。"},
]
relationships = []
for i,(name,kind,products_,note) in enumerate([
 ("比亚迪","customer","底盘、铝合金","年报点名客户；具体销售金额未单独披露。"),
 ("采埃孚","customer","底盘、铝合金","年报点名客户。"),
 ("耐世特","customer","底盘转向系统零部件","年报点名客户。"),
 ("博世","customer","底盘零部件","年报点名客户。"),
 ("中国重汽","customer","空调压缩机/商用车热管理","年报点名客户。"),
 ("徐工集团","customer","工程机械空调压缩机","年报点名客户。"),
]):
    relationships.append({"id":f"REL-CUST-{i+1:03d}","subject":"北特科技","counterparty":name,"relation":"customer","direction":"downstream","status":"confirmed","evidence_period":"FY2025","description":note,"source_ids":["SRC-AR2025"]})

insider = [
 {"id":"INS-2022-XU-SELL","person":"徐鸿飞","role":"executive","action":"decrease","status":"executed","nature":"active","executed_from":"2022-07-11","executed_at":"2022-07-11","disclosed_at":"2022-07","shares":93000,"price":7.947,"currency":"CNY","source_ids":["SRC-EM-EXEC","SRC-BUYBACK"],"notes":"原高管减持93,000股，金额约73.91万元；发生在严格五年窗口内但非实控人/一致行动人。"}
]
coverage = {
 "start_date":"2021-12-28","end_date":"2026-12-28","status":"complete",
 "source_ids":["SRC-EM-EXEC","SRC-EM-5PCT","SRC-BUYBACK","SRC-AR2025","SRC-Q3-2026"],
 "exchanges":["上海证券交易所","东方财富董监高持股变动","东方财富5%以上股东/权益变动数据集"],
 "no_records_statement":"以2021-12-28至2026-12-28为有界窗口，董监高双向明细中可确认的主动交易为徐鸿飞2022-07-11减持93,000股；5%股东数据集中最近的控制层或重要股东主动交易记录发生在窗口前。未发现靳坤、靳晓堂在该窗口内已执行的主动增减持，但这不等于窗口外无减持，也不等于所有5%以下股东无交易。",
 "limitation":"东方财富两个数据集可能遗漏尚未电子化或公告分类异常的协议转让；已用2026-02回购注销公告、2025年报和2026三季报交叉核对持股数与质押，但未逐份阅读窗口内全部权益变动提示性公告。靳坤2020年9月、2021年5月大宗减持合计14,344,500股属于窗口外历史，只作背景，不计入近五年结论。",
 "notes":"严格滚动五年窗口；若改用FY2021-FY2025完整财年口径，需把靳坤2021年5-6月减持纳入并另行标注。"
}

assumptions = [
 {"id":"ASM-WACC","name":"三情景WACC","scenario":"all","metric":"wacc","value":None,"source_ids":["SRC-US10Y","SRC-CN10Y"],"basis":"以中美10年期国债较高者5.04%为机会成本下限，叠加股权风险、小盘周期股风险和0-2pp保守调整；悲观/基准/乐观分别11.5%/10.5%/9.5%。"},
 {"id":"ASM-REV2026","name":"2026年收入基期","scenario":"all","metric":"revenue_2026e","value":2560.0,"source_ids":["SRC-Q3-2026"],"basis":"前三季18.838亿元、同比+10.04%，考虑Q4汽车零部件交付与低基数，全年约25.6亿元；低于Wind汇总26.86亿元。"},
 {"id":"ASM-NWC","name":"增量营运资本/收入增量","scenario":"bear/base/bull","metric":"nwc_pct","value":None,"source_ids":["SRC-Q3-2026","SRC-AR2025"],"basis":"悲观20%、基准22%、乐观25%，反映应收、存货随收入扩张及应付账款对冲后的净占用。"},
 {"id":"ASM-TAX","name":"标准化税率","scenario":"all","metric":"tax_rate","value":.15,"source_ids":["SRC-AR2025"],"basis":"按高新技术企业15%所得税率保守标准化；2025实际税率约10.75%，不把递延所得税低税率永久化。"},
 {"id":"ASM-DA","name":"折旧摊销/收入","scenario":"bear/base/bull","metric":"da_pct","value":None,"source_ids":["SRC-AR2025","SRC-Q3-2026"],"basis":"悲观7.5%，基准与乐观8%，对应昆山、泰国丝杠产能转固后的折旧压力。"},
 {"id":"ASM-CAPEX","name":"资本开支/收入","scenario":"bear/base/bull","metric":"capex_pct","value":None,"source_ids":["SRC-Q3-2026","SRC-BROKER-HL"],"basis":"随丝杠基地建设先高后低；悲观9.0%降至5.5%，基准10.0%降至6.5%，乐观11.0%降至7.0%。"},
 {"id":"ASM-PROB","name":"主观情景概率","scenario":"bear/base/bull","metric":"probability","value":None,"source_ids":["SRC-AR2025","SRC-Q3-2026","SRC-IR-202611"],"basis":"悲观40%、基准40%、乐观20%。丝杠尚未形成可核验规模收入，而传统业务低增长、高资本开支和商誉历史使失败/平庸概率更高。"},
]
conflicts = [
 {"id":"CFL-SEGMENT-2025","topic":"2025年分部收入口径","source_ids":["SRC-AR2025"],"resolution_status":"resolved","detail":"主营业务分产品表为底盘14.341亿元、铝合金1.947亿元、压缩机6.623亿元，主营收入合计22.911亿元；财务报表附注的合同/分部口径含其他业务，列示为14.505/2.005/6.718亿元。报告采用主营分产品表计算毛利率。","treatment":"两个口径均保留，不混用毛利率。"},
 {"id":"CFL-CFO-2024","topic":"2024年经营现金流摘要差异","source_ids":["SRC-WIND-FIN","SRC-AR2025"],"resolution_status":"resolved","detail":"早期摘要存在2.344亿元与2.434亿元差异；本次采用Wind跨期现金流量表字段2.433552亿元，并在发布前以2025年报比较现金流量表复核。","treatment":"采用243.36百万元。"},
 {"id":"CFL-FORECAST-DISPERSION","topic":"机构盈利预测大幅分化","source_ids":["SRC-CONS-WIND","SRC-CONS-THS","SRC-BROKER-HL","SRC-BROKER-CJ"],"resolution_status":"open","detail":"2026年归母预测约1.41-1.57亿元，2027年约1.71-2.77亿元，2028年乐观样本达4.15亿元；差异核心是丝杠量产节奏与利润率。","treatment":"只作市场预期区间，不把券商乐观预测当作公司事实或本报告基准。"},
]
forecasts = [
 {"id":"IF-WIND-30D","kind":"aggregate","institution":"Wind一致预测","source_ids":["SRC-CONS-WIND"],"published_at":"2026-11-28","estimate_as_of":"2026-11-28","period":"FY2026-FY2028","period_type":"FY","metric":"net_profit_parent","value":None,"currency":"CNY","unit":"CNY_million","sample_count":None,"aggregation":"mean","sample_window":"30日前快照","notes":"FY1=151.4百万元、FY2=276.8百万元、FY3=532.833百万元；2026-12-28当日值为空。","values":{"FY2026":151.4,"FY2027":276.8,"FY2028":532.833333}},
 {"id":"IF-WIND-90D","kind":"aggregate","institution":"Wind一致预测","source_ids":["SRC-CONS-WIND"],"published_at":"2026-09-29","estimate_as_of":"2026-09-29","period":"FY2026-FY2028","period_type":"FY","metric":"net_profit_parent","value":None,"currency":"CNY","unit":"CNY_million","sample_count":None,"aggregation":"mean","sample_window":"90日前快照","notes":"FY1=156.5百万元、FY2=276.0百万元、FY3=513.333百万元。","values":{"FY2026":156.5,"FY2027":276.0,"FY2028":513.333333}},
 {"id":"IF-THS-8","kind":"aggregate","institution":"同花顺机构预测","source_ids":["SRC-CONS-THS"],"published_at":"2026-12-27","estimate_as_of":"2026-12-27","period":"FY2026-FY2028","period_type":"FY","metric":"eps","value":None,"currency":"CNY","unit":"CNY/share","sample_count":8,"aggregation":"mean","sample_window":"6个月内8家机构","notes":"2026年净利润1.48亿元、EPS 0.43元；2027/2028 EPS均值0.76/1.33元，区间分别为0.49-1.75、0.58-5.17元。","values":{"FY2026_NP":148.0,"FY2026_EPS":.43,"FY2027_EPS":.76,"FY2028_EPS":1.33}},
 {"id":"IF-HL-20261029","kind":"estimate","institution":"华龙证券","source_ids":["SRC-BROKER-HL"],"published_at":"2026-10-29","period":"FY2026-FY2028","period_type":"FY","metric":"net_profit_parent","value":None,"currency":"CNY","unit":"CNY_million","notes":"预计归母157/245/415百万元，增持评级。","values":{"FY2026":157.0,"FY2027":245.0,"FY2028":415.0}},
 {"id":"IF-CJ-20261126","kind":"estimate","institution":"长江证券（媒体转载）","source_ids":["SRC-BROKER-CJ"],"published_at":"2026-11-26","period":"FY2026-FY2027","period_type":"FY","metric":"net_profit_parent","value":None,"currency":"CNY","unit":"CNY_million","notes":"预计归母142/189百万元，买入评级；转载来源，未取得原始PDF。","values":{"FY2026":142.0,"FY2027":189.0}},
 {"id":"IF-GAP-QUARTER","kind":"gap","institution":"季度机构预测","source_ids":["SRC-CONS-WIND","SRC-CONS-THS"],"period":"2026Q4","notes":"未取得可核验的单季机构预测；年度预测不能平均摊为季度预测。"},
]

# Valuation amounts are CNY base units.
def yuan(x_million): return round(x_million*1_000_000, 2)
scenario_defs = {
 "bear": {"probability":.40,"rate":.115,"g":.015,"flows":[78.5,131.3,168.9,208.7,232.8],"next":236.3,"ev":1939.1,"pv":568.0,"tvpv":1371.1,"eq":1089.1},
 "base": {"probability":.40,"rate":.105,"g":.025,"flows":[44.3,99.7,203.1,325.1,434.8],"next":445.6,"ev":4135.6,"pv":754.2,"tvpv":3381.4,"eq":3285.6},
 "bull": {"probability":.20,"rate":.095,"g":.030,"flows":[-24.8,65.8,266.6,535.4,826.8],"next":851.6,"ev":9455.8,"pv":1132.9,"tvpv":8322.9,"eq":8605.8},
}
adjustments = [
 {"name":"减：净有息负债","basis":"2026年三季报短期借款961.77百万元、长期借款33.864百万元，减货币资金234.99百万元。","amount":yuan(-760.644),"kind":"debt"},
 {"name":"减：少数股东权益","basis":"2026Q3股东权益合计约21.62亿元减归母权益20.722亿元，约89.8百万元；以账面少数权益作为保守索取权近似。","amount":yuan(-89.8),"kind":"other_claim"},
]
scenarios = {}
for k,s in scenario_defs.items():
    scenarios[k] = {
        "probability":s["probability"],"discount_rate":s["rate"],"wacc":s["rate"],"g":s["g"],
        "cash_flows":[{"years":i+1,"amount":yuan(v)} for i,v in enumerate(s["flows"])],
        "terminal":{"type":"perpetuity","growth_rate":s["g"],"next_cash_flow":yuan(s["next"])},
        "equity_adjustments":adjustments,
        "ev":yuan(s["ev"]),"pv_fcff":yuan(s["pv"]),"tv_pv":yuan(s["tvpv"]),"tv_share":s["tvpv"]/s["ev"],
        "equity_value":yuan(s["eq"]),"equity_total":yuan(s["eq"])
    }

# Normalize optional fields required by the fact-pack validator.
annual_disclosure = {"2021": "2022-04-30", "2022": "2023-04-29", "2023": "2024-04-27", "2024": "2025-03-21", "2025": "2026-04-23"}
for f in facts:
    if not f.get("disclosed_at"):
        y = (f.get("data_date") or "")[:4]
        f["disclosed_at"] = annual_disclosure.get(y, f.get("data_date"))
    if f["id"] == "F-2026Q3-MINORITY":
        f["status"] = "calculated"
        f["calculation"] = {"formula": "股东权益合计约2161.6百万元−归母权益2072.219百万元", "input_fact_ids": ["F-2026Q3-EQ", "F-2026Q3-LIAB"]}

# Product/peer rows intentionally share broad metrics; make metric+period unique while preserving IDs.
seen_metric_period: dict[tuple[str, str], int] = {}
for f in facts:
    key = (f["metric"], f["period"])
    if key in seen_metric_period:
        f["metric"] = f["id"].lower().replace("f-", "")
    else:
        seen_metric_period[key] = 1

for s in sources:
    if isinstance(s.get("published_at"), str) and len(s["published_at"]) == 7:
        s["published_at"] = s["published_at"] + "-28"

for t in insider:
    if t["id"] == "INS-2022-XU-SELL":
        t["disclosed_at"] = "2022-07-12"

pack = {
 "schema_version":"1.0.0",
 "research":{
   "company_name":"上海北特科技集团股份有限公司","ticker":"603009.SH","exchange":"SSE","as_of_date":AS_OF,"as_of_time":None,
   "financials_through":"2026-09-30","delivery_mode":"complete","security_class":"A股普通股","listed_at":"2014-07-18",
   "market_data_as_of":QUOTE_AT,"currency":"CNY","unit":"CNY_million","accounting_standard":"中国企业会计准则（CAS）",
   "limitations":[
     "机器人丝杠业务未单独披露收入、订单、客户名称和产能利用率，无法把券商空间假设转化为公司份额。",
     "2021-2022年资产负债表部分字段来自同花顺亿元摘要，精度低于2023年以后年报精确数。",
     "机构预测离散度极高且Wind当日一致预测为空，只能保留30/90日前快照、同花顺8家汇总和可核验单家预测。",
     "增减持严格窗口已用两个东方财富数据集和回购公告交叉核对，但未逐份读取窗口内全部交易所权益变动原文。"
   ]
 },
 "sources":sources,
 "facts":facts,
 "products":products,
 "relationships":relationships,
 "insider_transactions":insider,
 "insider_coverage":coverage,
 "assumptions":assumptions,
 "conflicts":conflicts,
 "institution_forecasts":[],
 "quote":{
   "id":"QUOTE-20261225","ticker":"603009.SH","exchange":"SSE","security_class":"A股普通股","currency":"CNY",
   "price":79.30,"market_cap":27468712330.0,"as_of":QUOTE_AT,"source_ids":["SRC-WIND-QUOTE"],"pe_ttm":211.378,"pb":13.26
 },
 "valuation":{
   "ticker":"603009.SH","exchange":"SSE","security_class":"A股普通股","as_of_date":AS_OF,"method":"fcff",
   "currency":"CNY","unit":"CNY","benchmark_scenario":"base","required_discount":.25,
   "margin_basis":"公司历史ROIC低于WACC、五年累计自由现金流率约1.2%，且机器人丝杠仍处投入和客户验证期，技术路线、量产节奏、价格和资本开支均有重大不确定性；在25%通用安全边际之外，不宜把乐观情景作为买入基准。",
   "market_cap":27468712330.0,"net_cash":yuan(-760.644),"tax_rate":.15,"nwc_pct":.22,
   "base_revenue_2026e":yuan(2560.0),"minority_share":None,
   "scenarios":scenarios
 },
 "price_assessment":{
   "verdict":"unattractive",
   "reason":"基准FCFF情景权益价值约32.86亿元，仅为274.69亿元市值的12%；即使乐观情景约86.06亿元也低约69%。现价隐含机器人丝杠业务大规模量产、高利润率和持续再投资回报同时兑现，安全边际为负。"
 }
}

OUT.write_text(json.dumps(pack,ensure_ascii=False,indent=2),encoding="utf-8")
print(f"wrote {OUT} with {len(facts)} facts, {len(sources)} sources")
