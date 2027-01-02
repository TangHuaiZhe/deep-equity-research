#!/usr/bin/env python3
"""构建 Otis Worldwide（OTIS）事实包。全部数字取自 SEC 原始披露、公司业绩稿与已核实来源。"""
import json
from pathlib import Path

BASE = Path(__file__).parent
AS_OF = "2027-01-02"

S = {
 "SRC-10K25": dict(type="company_filing", name="10-K（FY2025）", title="Otis Worldwide Corporation Form 10-K, fiscal year ended December 31, 2025",
   url="https://www.sec.gov/Archives/edgar/data/1781335/000178133526000011/otis-20251231.htm",
   queried_at="2027-01-02T07:40:00+08:00", published_at="2026-02-05", period="FY2025",
   locator="Consolidated Statements of Operations / Balance Sheets / Cash Flows；MD&A；Segment Reporting；Note 1 Business Overview",
   coverage=["revenue","product_sales","service_sales","gross_profit","operating_profit","net_profit_parent","cfo","cfi","cff","capex","depreciation_amortization","total_assets","total_liabilities","equity","cash","interest_bearing_debt","goodwill","intangibles","inventory","receivables","contract_assets","contract_liabilities","segment","geography","restructuring","pension","employees"],
   notes="三期对比列（FY2025/FY2024/FY2023）；资产负债表两期列（FY2025/FY2024）。Archive 路径 CIK 为 1781335。"),
 "SRC-10K24": dict(type="company_filing", name="10-K（FY2024）", title="Otis Worldwide Corporation Form 10-K, fiscal year ended December 31, 2024",
   url="https://www.sec.gov/Archives/edgar/data/1781335/000178133525000010/otis-20241231.htm",
   queried_at="2027-01-02T07:46:00+08:00", published_at="2025-02-04", period="FY2024",
   locator="Consolidated Statements of Operations（FY2024/FY2023/FY2022 三列）",
   coverage=["revenue","operating_profit","net_profit_parent"],
   notes="用于核对 FY2022-FY2024 损益三列。"),
 "SRC-10K23": dict(type="company_filing", name="10-K（FY2023）", title="Otis Worldwide Corporation Form 10-K, fiscal year ended December 31, 2023",
   url="https://www.sec.gov/Archives/edgar/data/1781335/000178133524000013/otis-20231231.htm",
   queried_at="2027-01-02T07:52:00+08:00", published_at="2024-02-02", period="FY2023",
   locator="Consolidated Statements of Operations（FY2023/FY2022/FY2021）；Consolidated Balance Sheets（FY2023/FY2022）",
   coverage=["revenue","operating_profit","net_profit_parent","total_assets","total_liabilities","equity","cash","interest_bearing_debt","goodwill","intangibles"],
   notes="FY2023 资产负债表明细与 FY2021 损益三列。"),
 "SRC-10K22": dict(type="company_filing", name="10-K（FY2022）", title="Otis Worldwide Corporation Form 10-K, fiscal year ended December 31, 2022",
   url="https://www.sec.gov/Archives/edgar/data/1781335/000178133523000009/otis-20221231.htm",
   queried_at="2027-01-02T08:00:00+08:00", published_at="2023-02-03", period="FY2022",
   locator="Consolidated Statements of Operations / Balance Sheets / Cash Flows（FY2022/FY2021 两列）",
   coverage=["revenue","operating_profit","net_profit_parent","cfo","cfi","cff","capex","cash","interest_bearing_debt","total_assets","total_liabilities","equity","restricted_cash"],
   notes="FY2021 全年损益、资产负债与现金流起点；FY2021 受限现金 19.10 亿美元为 Zardoya Otis 收购要约保证金。"),
 "SRC-10K21": dict(type="company_filing", name="10-K（FY2021）", title="Otis Worldwide Corporation Form 10-K, fiscal year ended December 31, 2021",
   url="https://www.sec.gov/Archives/edgar/data/1781335/000178133522000007/otis-20211231.htm",
   queried_at="2027-01-02T08:06:00+08:00", published_at="2022-02-04", period="FY2021",
   locator="Consolidated Balance Sheets（FY2021/FY2020）；Note 1 Business Overview",
   coverage=["total_assets","total_liabilities","equity","cash","goodwill","intangibles"],
   notes="FY2021 资产负债表明细交叉核对。"),
 "SRC-10Q3Q26": dict(type="company_filing", name="10-Q（2026Q3）", title="Otis Worldwide Corporation Form 10-Q, quarter ended September 30, 2026",
   url="https://www.sec.gov/Archives/edgar/data/1781335/000178133526000127/otis-20260930.htm",
   queried_at="2027-01-02T08:14:00+08:00", published_at="2026-10-29", period="2026Q3/9M2026",
   locator="Condensed Consolidated Balance Sheets；Cover page（shares outstanding）",
   coverage=["cash","interest_bearing_debt","total_assets","total_liabilities","equity","contract_liabilities","receivables","inventory","shares_outstanding"],
   notes="2026-09-30 资产负债：有息债务 82.75 亿美元、归母权益 −54.30 亿美元；流通股 380,710,513 股（2026-10-15）。"),
 "SRC-PR3Q26": dict(type="company_filing", name="2026Q3 业绩稿（8-K Exhibit 99）", title="Otis reports third quarter 2026 results",
   url="https://www.sec.gov/Archives/edgar/data/1781335/000178133526000124/a2026-09x308xkerexhibit99.htm",
   queried_at="2027-01-02T08:20:00+08:00", published_at="2026-10-28", period="2026Q3/9M2026",
   locator="Key Figures；Service / New Equipment 分部表；2026 Outlook；Adjusted Free Cash Flow Reconciliation",
   coverage=["revenue","operating_profit","net_profit_parent","eps","segment","organic_sales","guidance","adjusted_operating_profit","adjusted_eps","adjusted_free_cash_flow","cfo","capex"],
   notes="9M2026：营收 11,339、GAAP 营业利润 1,734、归母 1,182、EPS 3.07；2026 指引营收 151-153 亿美元、调整后营业利润约 24 亿、调整后 EPS 4.01-4.05、调整后自由现金流约 15 亿。"),
 "SRC-DEF14A26": dict(type="company_filing", name="委托书（2026 年会）", title="Otis Worldwide Corporation DEF 14A（2026 年年会，2026-05-14）",
   url="https://www.sec.gov/Archives/edgar/data/1781335/000114036126015389/ny20061782x1_def14a.htm",
   queried_at="2027-01-02T08:30:00+08:00", published_at="2026-04-17", period="FY2025",
   locator="Beneficial Ownership of Securities；Summary Compensation Table；CEO Pay Ratio；Director Nominees；Board Leadership",
   coverage=["ownership","compensation","governance","board"],
   notes="Vanguard 48,584,108 股＝12.6%、BlackRock 27,083,117 股＝7.0%；董监高 20 人合计 520,918 股；CEO 薪酬 16,977,877 美元、薪酬比 286:1、中位员工 59,408 美元；10 名董事候选人、9 名独立，独立首席董事 John H. Walker。"),
 "SRC-OTIS-AR25": dict(type="company_filing", name="2025 年年报致股东信", title="Otis Worldwide Corporation Annual Report 2025（Letter to Shareholders）",
   url="https://www.otis.com/documents/d/otis-2/otis-annual-report",
   queried_at="2027-01-02T08:36:00+08:00", published_at="2026-02-05", period="FY2025",
   locator="Letter to Shareholders：installed base 23 million units；portfolio 约 250 万台；industry new equipment units 735,000；China −13%；aging base 9 million→13 million by 2030；modernization orders +26%",
   coverage=["installed_base","new_equipment_units","portfolio","modernization","china"],
   notes="公司自述全球维保组合约 250 万台、为行业最大；全球在用电梯 2025 年末 2,300 万台。"),
 "SRC-FORM4": dict(type="company_filing", name="Form 4 全量", title="SEC EDGAR Form 4 filings, CIK 0001781335（2021-01-01 至 2026-12-31）",
   url="https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001781335&type=4",
   queried_at="2027-01-02T09:10:00+08:00", published_at=None, period="2021-01-01 至 2026-12-31",
   locator="251 份 Form 4 原始 XML 逐份解析（1 份 404，为 2021 年重复申报）",
   coverage=["insider_transactions"],
   insider_directions=["increase","decrease"],
   notes="587 行非衍生品交易：M 252、F 221、S 61、P 11（全部发生在 2020 年，窗口外）、D 10、A 32。窗口内主动卖出 61 笔、合计 5,148 万美元；窗口内公开市场买入 0 笔。"),
 "SRC-WIND-FA": dict(type="financial_skill", name="Wind 财务分析（stock_get_company_finance_analysis）", title="Otis Worldwide OTIS.N FY2021-FY2025 财务全表",
   url=None, queried_at="2027-01-02T09:30:00+08:00", published_at=None, period="FY2021-FY2025",
   locator="windCode=OTIS.N，reportPeriod=FY2021..FY2025，reportType=CONSOLIDATED，currency=ORIGIN",
   coverage=["TotalOperatReve","TotalOperatReveGrowRate","TotalExpenditure","OperatProfit","PretaxProfit","NetProfit","NetProfitToParent","ResearchExpense","Ebit","Ebitda","CurrentAssets","FixedAssets","TotalAssets","CurrentLiabilities","NoncurrentLiabilities","TotalLiabilities","TotalShareholdersEquity","ParentCompanyShareholderEquity","CashFlowOperActivities","NetCashFlowsInvActivities","CashFlowFinancing","NetCashFlow","ClosingCashBalance","CapitalExpenditure","RoeDeduction","ROA","Roic","GrossMargin","SalesNetProfitRate","EBITMargin","EbitdaMargin","AssetLiabilityRatio","AssetTurnover","EpsDilution","BasicEPS","BPS","Ocfps","Cfps","PeTTM","PeLYR","PbMRQ","PsTTM","NoOfEmployees"],
   notes="Wind 原始单位为亿美元，已×100 折算为百万美元并与 10-K 逐项核对。Wind 的销售毛利率（GrossMargin）只扣产品销售成本（FY2025 71.02%），与 10-K 全成本口径（30.3%）不是同一定义；Wind 的营业利润（OperatProfit）把其他收支净额排除在外（FY2025 2,239 vs 10-K 2,133），事实包两处均以 10-K 口径为准，Wind 口径仅作为对照记录。"),
 "SRC-WIND-PR": dict(type="market_data_skill", name="Wind 行情（securities_get_price）", title="OTIS.N 2026-12-31 收盘价与成交",
   url=None, queried_at="2027-01-02T09:40:00+08:00", published_at="2026-12-31", period="2026-12-31",
   locator="收盘 68.74 美元；前收 69.66；成交量 2,317,000 股；换手 0.609%；20 日 −12.85%、60 日 +4.04%、120 日 −5.27%、250 日 −20.42%",
   coverage=["price","volume","return"],
   notes="2026 年最后一个交易日；一年下跌 20.42%，近 20 日跌 12.85%。"),
 "SRC-WIND-EE": dict(type="market_data_skill", name="Wind 一致预期（stock_get_company_earnings_estimate）", title="OTIS.N 机构一致预期与评级",
   url=None, queried_at="2027-01-02T09:45:00+08:00", published_at="2026-12-31", period="FY2026E-FY2028E",
   locator="10 家机构；一致评级「中性+」；一致目标价 88.67 美元；FY2026E 营收 15,361.9、归母 1,537.5、EPS 4.02；FY2027E 营收 16,068.4、EPS 4.35；FY2028E 营收 16,859.1、EPS 4.79",
   coverage=["consensus_rating","target_price","eps_estimate","revenue_estimate","net_profit_estimate"],
   notes="Wind 聚合口径，样本 10 家；目标价较 68.74 高 28.99%。"),
 "SRC-FRED": dict(type="macro", name="美国 10 年期国债收益率", title="10-Year Treasury Constant Maturity Rate（DGS10）",
   url="https://fred.stlouisfed.org/series/DGS10",
   queried_at="2027-01-02T09:52:00+08:00", published_at="2026-12-30", period="2026-12-30",
   locator="DGS10 = 5.06%",
   coverage=["risk_free_rate"],
   notes="折现率机会成本下限，取美国 10 年期（2026-12-31 尚未发布）。"),
 "SRC-IND-PHEONIX": dict(type="industry", name="全球电梯与扶梯市场（Pheonix Research）", title="Elevators and Escalators Market Size, Share and Forecast 2026-2033",
   url="https://www.pheonixresearch.com/construction-infrastructure/construction-material/market-report/global-elevators-and-escalators-market/",
   queried_at="2027-01-02T10:00:00+08:00", published_at="2026-12-25", period="2025-2033",
   locator="2025 年 1,021.3 亿美元、2033 年 1,541 亿；在用电梯 2,605 万台→3,207 万台（CAGR 2.63%）；新梯 158.1 万台→169.8 万台；维保 438.9 亿（43%）、新梯 387.8 亿（38%）、改造 194.6 亿（19%）；2024 年末中国已有 90 万台电梯使用超过 15 年",
   coverage=["market_size","installed_base","segment_mix","modernization"],
   notes="三层拆分（新梯/维保/改造）口径最清晰，用于衡量行业结构。"),
 "SRC-IND-MORDOR": dict(type="industry", name="电梯与扶梯市场（Mordor Intelligence）", title="Elevator And Escalator Market Size & Growth to 2032",
   url="https://www.mordorintelligence.com/industry-reports/elevator-and-escalator-market",
   queried_at="2027-01-02T10:04:00+08:00", published_at="2026-10-22", period="2026-2032",
   locator="2026 年 1,363 亿美元、2027 年 1,442 亿、2032 年 1,875 亿（CAGR 5.4%）；亚太占 2026 年收入 63.14%；住宅占 43.24%；主要厂商 KONE、TK Elevator、Schindler、三菱电机、Otis",
   coverage=["market_size","growth","regional_mix"],
   notes="口径含服务与安装，金额高于 Pheonix 与 Dataintelo，属不同统计边界；报告在正文说明区间而非取单一值。"),
 "SRC-IND-DATAINTELO": dict(type="industry", name="电梯与扶梯市场（Dataintelo）", title="Elevator and Escalator Market Size, Share and Forecast Report 2025 to 2034",
   url="https://dataintelo.com/report/elevator-escalator-market",
   queried_at="2027-01-02T10:08:00+08:00", published_at="2026-10-09", period="2025-2034",
   locator="2025 年 1,080 亿美元；全球新梯台量下降 6% 至 735,000 台（中国 −13%）；在用电梯 2,300 万台；维保与修理占 50%、改造增速 7.8%；中国规模以上企业 2025 年生产 140.1 万台（−1.8%，国家统计局）；KONE 与 TK Elevator 于 2026-04-29 达成合并协议（约 205 亿欧元收入）",
   coverage=["market_size","new_equipment_units","installed_base","segment_mix","merger"],
   notes="与 Otis 年报披露的 735,000 台、2,300 万台完全一致，可作独立交叉验证。"),
 "SRC-IND-EMERGEN": dict(type="industry", name="电梯与扶梯市场（Emergen Research）", title="Elevator and Escalator Market Size, Share & Trends | Industry Report 2035",
   url="https://www.emergenresearch.com/industry-report/elevator-and-escalator-market",
   queried_at="2027-01-02T10:12:00+08:00", published_at="2026-12-15", period="2025-2035",
   locator="2025 年 864 亿美元、2026 年 905.5 亿；亚太占 46.1%；中国市场监管总局登记电梯 2024 年末 1,153 万台、2025 年末 1,231.59 万台（一年净增约 78 万台）；Otis 称中国占其 2025 年总收入 11%、Q4 服务占中国销售 47%",
   coverage=["market_size","china_installed_base","company_china"],
   notes="中国登记电梯数为官方口径，是判断存量市场规模的硬证据。"),
 "SRC-PEER-SCHN": dict(type="company_filing", name="Schindler 2025 年度业绩", title="Schindler Management Ltd. Annual Results 2025",
   url="https://group.schindler.com/content/dam/website/group/docs/investors/2025/2025-schindler-fy-press-release-en.pdf",
   queried_at="2027-01-02T10:20:00+08:00", published_at="2026-02-11", period="FY2025",
   locator="Key figures：订单 113.13 亿瑞郎、收入 109.47 亿、EBIT 13.84 亿（12.6%）、调整后 EBIT 14.54 亿（13.3%）、净利 10.73 亿、经营现金流 14.90 亿、订单储备 78.06 亿、员工 67,381",
   coverage=["revenue","ebit","margin","order_backlog","cash_flow","employees"],
   notes="同口径直接对手：收入接近 Otis 的 76%，EBIT 利润率低 4 个百分点。"),
 "SRC-PEER-KONE": dict(type="company_filing", name="KONE 2026 三季度报告", title="Interim report of KONE Corporation for January-September 2026",
   url="https://www.kone.com/global/en/newsroom/releases/2026/interim-report-of-kone-corporation-for-januaryseptember-2026-2026-10-28.html",
   queried_at="2027-01-02T10:24:00+08:00", published_at="2026-10-28", period="9M2026",
   locator="2025 年销售 112 亿欧元、员工逾 6 万；2026 指引销售可比增长 4-6%、调整后 EBIT 利润率 12.5%-12.9%；1-9 月订单 71.87 亿欧元（+5.2%）；中国市场预计显著下滑",
   coverage=["revenue","margin_guidance","orders","employees"],
   notes="KONE 与 TK Elevator 合并进行中，合并后年销售约 205 亿欧元。"),
 "SRC-PEER-TKE": dict(type="news_media", name="TK Elevator 2026 年度业绩（Reuters）", title="Germany's TK Elevator posts record annual profit ahead of combination with Kone",
   url="https://live.euronext.com/en/financial-news/germanys-tk-elevator-posts-record-annual-profit-ahead-combination-kone",
   queried_at="2027-01-02T10:28:00+08:00", published_at="2026-10-27", period="FY2026",
   locator="FY2026 销售 93 亿欧元（+4%）、调整后 EBITDA 17.2 亿（18.5%）、服务与改造占收入 67%；与 KONE 合并预计 2027Q2 后完成、协同约 7 亿欧元/年",
   coverage=["revenue","ebitda_margin","service_mix","merger"],
   notes="私有公司，仅有业绩稿与通讯社披露；EBITDA 口径高于 Otis 的营业利润口径，不可直接比较。"),
 "SRC-CCS": dict(type="regulator", name="新加坡竞争与消费者委员会（CCS）决定", title="CCS Clears the Proposed Acquisition of Vertical Topco II S.A. by KONE Oyj",
   url="https://www.ccs.gov.sg/media-and-events/newsroom/announcements-and-media-releases/ccs-clears-the-proposed-acquisition-of-vertical-topco-ii-s-a--by-kone-oyj/",
   queried_at="2027-01-02T10:32:00+08:00", published_at="2026-12-03", period="2026-12",
   locator="2026-12-03 批准 KONE 收购 TK Elevator（Vertical Topco II）；认定六个相关市场（新梯、改造、维保，电梯与扶梯分开）竞争不受实质削弱；KONE/TKE 不是彼此最近的竞争对手，Otis、Schindler、Fujitec、日立、三菱为现存竞争者",
   coverage=["merger","competition"],
   notes="交易企业价值 294 亿欧元、5 亿欧元现金＋最多 2.7 亿股 KONE 新股；尚待其他辖区批准。"),
}

YEARS = [("FY2021", "2021-12-31", "2022-02-04", "SRC-10K22"),
         ("FY2022", "2022-12-31", "2023-02-03", "SRC-10K22"),
         ("FY2023", "2023-12-31", "2024-02-02", "SRC-10K23"),
         ("FY2024", "2024-12-31", "2025-02-04", "SRC-10K24"),
         ("FY2025", "2025-12-31", "2026-02-05", "SRC-10K25")]

I = {
 "FY2021": dict(ps=6428, ss=7870, rev=14298, cp=5293, cs=4812, gp=4193, rd=159, sga=1948, other=22,
                op=2108, pension=11, intexp=136, pretax=1961, tax=541, ni=1420, nci=174, nip=1246,
                eps=2.89, shares=431.4, cfo=1750, cfi=-89, cff=58, capex=156, da=203,
                assets=12279, liab=15263, eq=-3144, cash=1565, debt=7273, gw=1667, itg=419,
                inv=622, ar=3232, ca=550, cl=2674, ppe=774, rou=526, oca=382, ap=1556, accr=1993),
 "FY2022": dict(ps=5864, ss=7821, rev=13685, cp=4949, cs=4816, gp=3920, rd=150, sga=1763, other=26,
                op=2033, pension=2, intexp=143, pretax=1888, tax=519, ni=1369, nci=116, nip=1253,
                eps=2.96, shares=423.0, cfo=1560, cfi=-33, cff=-3652, capex=115, da=191,
                assets=9819, liab=14483, eq=-4799, cash=1189, debt=6768, gw=1567, itg=369,
                inv=617, ar=3357, ca=664, cl=2662, ppe=719, rou=449, oca=311, ap=1717, accr=1794),
 "FY2023": dict(ps=5812, ss=8397, rev=14209, cp=4843, cs=5173, gp=4193, rd=144, sga=1884, other=21,
                op=2186, pension=5, intexp=150, pretax=2031, tax=533, ni=1498, nci=92, nip=1406,
                eps=3.39, shares=414.6, cfo=1627, cfi=-183, cff=-1350, capex=138, da=193,
                assets=10117, liab=14837, eq=-4855, cash=1274, debt=6898, gw=1588, itg=335,
                inv=612, ar=3538, ca=717, cl=2696, ppe=727, rou=416, oca=259, ap=1878, accr=1873),
 "FY2024": dict(ps=5367, ss=8894, rev=14261, cp=4459, cs=5545, gp=4257, rd=152, sga=1861, other=-236,
                op=2008, pension=0, intexp=-31, pretax=2039, tax=305, ni=1734, nci=89, nip=1645,
                eps=4.07, shares=404.4, cfo=1563, cfi=-164, cff=-309, capex=126, da=181,
                assets=11316, liab=16044, eq=-4785, cash=2300, debt=8324, gw=1548, itg=311,
                inv=557, ar=3428, ca=706, cl=2598, ppe=701, rou=422, oca=679, ap=1879, accr=1921),
 "FY2025": dict(ps=4989, ss=9442, rev=14431, cp=4182, cs=5879, gp=4370, rd=152, sga=1979, other=-106,
                op=2133, pension=3, intexp=196, pretax=1934, tax=479, ni=1455, nci=71, nip=1384,
                eps=3.50, shares=394.9, cfo=1596, cfi=-406, cff=-2421, capex=152, da=175,
                assets=10653, liab=15924, eq=-5346, cash=1096, debt=7956, gw=1695, itg=343,
                inv=613, ar=3688, ca=699, cl=2611, ppe=743, rou=554, oca=405, ap=2142, accr=1847),
}

FACTS = []


def F(fid, metric, value, unit, period, ptype, data_date, source_ids, label="", note="",
      status="reported", formula=None, inputs=None, category="financial", confidence=None, **kw):
    if isinstance(source_ids, str):
        source_ids = [source_ids]
    item = dict(id=fid, metric=metric, value=value, unit=unit, period=period, period_type=ptype,
                data_date=data_date, disclosed_at=data_date if ptype == "POINT" else kw.pop("disclosed", data_date),
                source_ids=source_ids, label=label, note=note or None, status=status, category=category)
    if formula:
        item["calculation"] = dict(formula=formula, input_fact_ids=inputs or [])
    if confidence:
        item["confidence"] = confidence
    item.setdefault("confidence", "high" if status == "reported" else "medium")
    item.update(kw)
    FACTS.append({k: v for k, v in item.items() if v is not None})
    return fid


for p, d, disc, src in YEARS:
    i = I[p]
    F(f"F-{p}-REV", "revenue", i["rev"], "USD_million", p, "FY", d, [src, "SRC-WIND-FA"], label=f"{p} 净销售额", source_field="TotalOperatReve")
    F(f"F-{p}-PRODREV", "product_revenue", i["ps"], "USD_million", p, "FY", d, src,
      label=f"{p} 新梯（产品销售）收入", category="segment",
      note="10-K 损益按 Product sales 披露，即新梯设备收入。")
    F(f"F-{p}-SERVREV", "service_revenue", i["ss"], "USD_million", p, "FY", d, src,
      label=f"{p} 服务收入", category="segment", note="含维保修理与现代化改造两部分。")
    F(f"F-{p}-COGSP", "cost_of_product_sold", i["cp"], "USD_million", p, "FY", d, src, label=f"{p} 产品销售成本")
    F(f"F-{p}-COGSS", "cost_of_service_sold", i["cs"], "USD_million", p, "FY", d, src, label=f"{p} 服务销售成本")
    F(f"F-{p}-GP", "gross_profit", i["gp"], "USD_million", p, "FY", d, src, label=f"{p} 毛利")
    F(f"F-{p}-RD", "research_development", i["rd"], "USD_million", p, "FY", d, src,
      label=f"{p} 研发费用", note="全部当期费用化，无资本化。")
    F(f"F-{p}-SGA", "sga_expense", i["sga"], "USD_million", p, "FY", d, src, label=f"{p} 销售及管理费用")
    F(f"F-{p}-OTHER", "other_income_expense", i["other"], "USD_million", p, "FY", d, src,
      label=f"{p} 其他收支净额", note="含德国税务诉讼赔偿、养老金非服务成本外的杂项；FY2024-25 为负主要来自 RTX 税务赔偿。")
    F(f"F-{p}-OP", "operating_profit", i["op"], "USD_million", p, "FY", d, [src, "SRC-WIND-FA"], label=f"{p} 营业利润", )
    F(f"F-{p}-PRETAX", "pretax_profit", i["pretax"], "USD_million", p, "FY", d, [src, "SRC-WIND-FA"], label=f"{p} 税前利润")
    F(f"F-{p}-TAX", "income_tax_expense", i["tax"], "USD_million", p, "FY", d, src, label=f"{p} 所得税费用")
    F(f"F-{p}-NI", "net_profit", i["ni"], "USD_million", p, "FY", d, src, label=f"{p} 净利润")
    F(f"F-{p}-NCI", "minority_interest_earnings", i["nci"], "USD_million", p, "FY", d, src, label=f"{p} 少数股东损益")
    F(f"F-{p}-NIP", "net_profit_parent", i["nip"], "USD_million", p, "FY", d, [src, "SRC-WIND-FA"], label=f"{p} 归属母公司净利润", source_field="NetProfit")
    F(f"F-{p}-EPS", "eps_diluted", i["eps"], "USD_per_share", p, "FY", d, src, label=f"{p} 摊薄每股收益")
    F(f"F-{p}-SHARES", "diluted_shares", i["shares"], "million_shares", p, "FY", d, src, label=f"{p} 摊薄加权股数")
    F(f"F-{p}-CFO", "cfo", i["cfo"], "USD_million", p, "FY", d, [src, "SRC-WIND-FA"], label=f"{p} 经营活动现金流", source_field="CashFlowOperActivities")
    F(f"F-{p}-CFI", "cfi", i["cfi"], "USD_million", p, "FY", d, [src, "SRC-WIND-FA"], label=f"{p} 投资活动现金流", source_field="NetCashFlowsInvActivities")
    F(f"F-{p}-CFF", "cff", i["cff"], "USD_million", p, "FY", d, [src, "SRC-WIND-FA"], label=f"{p} 筹资活动现金流", source_field="CashFlowFinancing")
    F(f"F-{p}-CAPEX", "capex", i["capex"], "USD_million", p, "FY", d, [src, "SRC-WIND-FA"], label=f"{p} 资本开支", source_field="CapitalExpenditure")
    F(f"F-{p}-DA", "depreciation_amortization", i["da"], "USD_million", p, "FY", d, src, label=f"{p} 折旧与摊销")
    F(f"F-{p}-ASSETS", "total_assets", i["assets"], "USD_million", p, "FY", d, [src, "SRC-WIND-FA"], label=f"{p} 总资产", source_field="TotalAssets")
    F(f"F-{p}-LIAB", "total_liabilities", i["liab"], "USD_million", p, "FY", d, [src, "SRC-WIND-FA"], label=f"{p} 总负债", source_field="TotalLiabilities")
    F(f"F-{p}-EQ", "equity_total", i["eq"], "USD_million", p, "FY", d, [src, "SRC-WIND-FA"], label=f"{p} 股东权益合计",
      note="归母权益为负（库存股与累计回购），总权益含少数股东权益。")
    F(f"F-{p}-CASH", "cash", i["cash"], "USD_million", p, "FY", d, src, label=f"{p} 现金及现金等价物",
      note="不含受限现金；FY2021 另有受限现金 19.10 亿美元（Zardoya Otis 收购要约保证金）。")
    F(f"F-{p}-DEBT", "interest_bearing_debt", i["debt"], "USD_million", p, "FY", d, src, label=f"{p} 有息债务",
      note="短期借款及一年内到期长债＋长期债务。")
    F(f"F-{p}-GW", "goodwill", i["gw"], "USD_million", p, "FY", d, src, label=f"{p} 商誉")
    F(f"F-{p}-ITG", "intangibles", i["itg"], "USD_million", p, "FY", d, src, label=f"{p} 无形资产净额")
    F(f"F-{p}-INV", "inventory", i["inv"], "USD_million", p, "FY", d, src, label=f"{p} 存货")
    F(f"F-{p}-AR", "accounts_receivable", i["ar"], "USD_million", p, "FY", d, src, label=f"{p} 应收账款净额")
    F(f"F-{p}-CA", "contract_assets", i["ca"], "USD_million", p, "FY", d, src, label=f"{p} 合同资产")
    F(f"F-{p}-CL", "contract_liabilities", i["cl"], "USD_million", p, "FY", d, src, label=f"{p} 合同负债",
      note="客户预付的新梯定金与维保预收款，是负营运资本的主要来源。")
    F(f"F-{p}-AP", "accounts_payable", i["ap"], "USD_million", p, "FY", d, src, label=f"{p} 应付账款")
    F(f"F-{p}-ACCR", "accrued_liabilities", i["accr"], "USD_million", p, "FY", d, src, label=f"{p} 应付及预提负债")
    F(f"F-{p}-PPE", "property_plant_equipment", i["ppe"], "USD_million", p, "FY", d, src, label=f"{p} 固定资产净额")
    F(f"F-{p}-ROU", "operating_lease_assets", i["rou"], "USD_million", p, "FY", d, src, label=f"{p} 经营租赁使用权资产")
    # 比率与计算值
    F(f"F-{p}-GM10K", "gross_margin_10k", round(i["gp"] / i["rev"], 6), "ratio", p, "FY", d, src,
      label=f"{p} 毛利率（10-K 口径）", category="financial", status="calculated",
      formula="gross_profit / revenue", inputs=[f"F-{p}-GP", f"F-{p}-REV"],
      note="毛利＝收入−产品销售成本−服务销售成本；这是 10-K 的原生口径，报告与图表一律使用该值。")
    F(f"F-{p}-NM", "net_margin", round(i["nip"] / i["rev"], 6), "ratio", p, "FY", d, src,
      label=f"{p} 净利率", category="financial", status="calculated",
      formula="net_profit_parent / revenue", inputs=[f"F-{p}-NIP", f"F-{p}-REV"])
    F(f"F-{p}-DTA", "debt_to_assets", round(i["liab"] / i["assets"], 6), "ratio", p, "FY", d, src,
      label=f"{p} 资产负债率", category="financial", status="calculated",
      formula="total_liabilities / total_assets", inputs=[f"F-{p}-LIAB", f"F-{p}-ASSETS"],
      note="负债率高于 100% 源于股东权益为负，不代表偿债能力恶化。")


WIND_EXTRA = {
 "FY2021": dict(gm=0.629808, roe=-0.3437241, eqp=-3625),
 "FY2022": dict(gm=0.6384, roe=-0.2573, eqp=-4870),
 "FY2023": dict(gm=0.6592, roe=-0.2855, eqp=-4924),
 "FY2024": dict(gm=0.6873, roe=-0.3393, eqp=-4848),
 "FY2025": dict(gm=0.710207, roe=-0.25676, eqp=-5392),
}
for p, d, disc, src in YEARS:
    e = WIND_EXTRA[p]
    F(f"F-{p}-GMW", "gross_margin", e["gm"], "ratio", p, "FY", d, ["SRC-WIND-FA"],
      label=f"{p} 销售毛利率（Wind 口径）", source_field="GrossMargin",
      note="Wind 的销售毛利率只扣产品销售成本，与 10-K 全成本口径不是同一定义；报告正文与图表采用 10-K 口径 gross_margin_10k（30.3%），此处仅作对照留档。")
    F(f"F-{p}-ROE", "roe", e["roe"], "ratio", p, "FY", d, ["SRC-WIND-FA", src],
      label=f"{p} ROE（摊薄）", source_field="RoeDeduction",
      note="分母为归属母公司股东权益，因权益为负，ROE 为负值且不具经济解释力；报告以 NOPAT/经营资本的 ROIC 替代评价回报水平。")
    F(f"F-{p}-EQP", "equity_parent", e["eqp"], "USD_million", p, "FY", d, ["SRC-WIND-FA", src],
      label=f"{p} 归属母公司股东权益", source_field="ParentCompanyShareholderEquity",
      note="负值来自库存股与累计回购：2021-2025 年累计回购 41.91 亿美元、分红 26.50 亿美元。")
    F(f"F-{p}-ADJNIP", "adjusted_net_profit", I[p]["nip"], "USD_million", p, "FY", d, ["SRC-WIND-FA", src],
      label=f"{p} 扣非后归母净利润", source_field="NetProfitToParent",
      note="Wind 扣非口径与 10-K 归母净利润一致，说明公司披露的归母利润中没有需要剔除的重大非经常项目；重组与分拆相关费用已在营业利润内，属公司自定的调整项。")

# 同比（ROE 因负权益为负，正文说明不可用）
for idx, (p, d, disc, src) in enumerate(YEARS):
    if idx == 0:
        continue
    prev = YEARS[idx - 1][0]
    F(f"F-{p}-YOY", "revenue_yoy", round(I[p]["rev"] / I[prev]["rev"] - 1, 6), "ratio", p, "FY", d, src,
      label=f"{p} 收入同比", category="financial", status="calculated",
      formula="revenue_t / revenue_t-1 - 1", inputs=[f"F-{p}-REV", f"F-{prev}-REV"])

# 经营资本与 ROIC（自算：NOPAT ÷ 平均经营资本）
OPCAP = {
 "FY2021": (774 + 1667 + 419 + 526) + (3232 + 550 + 622 + 382 - 1556 - 1993 - 2674),
 "FY2022": (719 + 1567 + 369 + 449) + (3357 + 664 + 617 + 311 - 1717 - 1794 - 2662),
 "FY2023": (727 + 1588 + 335 + 416) + (3538 + 717 + 612 + 259 - 1878 - 1873 - 2696),
 "FY2024": (701 + 1548 + 311 + 422) + (3428 + 706 + 557 + 679 - 1879 - 1921 - 2598),
 "FY2025": (743 + 1695 + 343 + 554) + (3688 + 699 + 613 + 405 - 2142 - 1847 - 2611),
}
NOPAT = {}
for p, d, disc, src in YEARS:
    i = I[p]
    etr = i["tax"] / i["pretax"]
    F(f"F-{p}-TAXR", "effective_tax_rate", round(etr, 6), "ratio", p, "FY", d, src,
      label=f"{p} 有效税率", category="financial", status="calculated",
      formula="income_tax_expense / pretax_profit", inputs=[f"F-{p}-TAX", f"F-{p}-PRETAX"],
      note="FY2024 因德国税务诉讼一次性收益降至 15.0%，不代表常态。")
    nopat = round(i["op"] * (1 - etr), 3)
    NOPAT[p] = nopat
    F(f"F-{p}-NOPAT", "nopat", nopat, "USD_million", p, "FY", d, src,
      label=f"{p} NOPAT", category="financial", status="calculated",
      formula="operating_profit * (1 - effective_tax_rate)", inputs=[f"F-{p}-OP", f"F-{p}-TAXR"])
    F(f"F-{p}-OPCAP", "operating_capital", round(OPCAP[p], 3), "USD_million", p, "FY", d, src,
      label=f"{p} 经营资本（不含现金与债务）", category="financial", status="calculated",
      formula="fixed_assets + goodwill + intangibles + right_of_use + net_working_capital",
      inputs=[f"F-{p}-PPE", f"F-{p}-GW", f"F-{p}-ITG", f"F-{p}-ROU", f"F-{p}-AR", f"F-{p}-CA",
              f"F-{p}-INV", f"F-{p}-AP", f"F-{p}-CL"],
      note="净营运资本为负：合同负债（客户预付款）大于应收、合同资产、存货与应付之和。")

ROIC = {}
for idx, (p, d, disc, src) in enumerate(YEARS):
    prev = YEARS[idx - 1][0] if idx else None
    avg = (OPCAP[p] if prev is None else (OPCAP[p] + OPCAP[prev]) / 2)
    ROIC[p] = NOPAT[p] / avg
    F(f"F-{p}-ROIC", "roic", round(NOPAT[p] / avg, 6), "ratio", p, "FY", d, src,
      label=f"{p} ROIC（自算：NOPAT÷平均经营资本）", category="financial", status="calculated",
      formula="nopat / average(operating_capital)", inputs=[f"F-{p}-NOPAT", f"F-{p}-OPCAP"],
      note="FY2021 用期末经营资本（缺 FY2020 期初）。分母不含现金与有息债务，避免负权益把投入资本压到零以下。")

# 前三季度与 TTM
F("F-9M26-REV", "revenue", 11339, "USD_million", "9M2026", "9M", "2026-09-30", "SRC-PR3Q26",
  label="2026 前三季净销售额", disclosed="2026-10-28", note="同比 +7%，有机 +4%。")
F("F-9M25-REV", "revenue", 10635, "USD_million", "9M2025", "9M", "2025-09-30", "SRC-PR3Q26",
  label="2025 前三季净销售额", disclosed="2026-10-28")
F("F-9M26-OP", "operating_profit", 1734, "USD_million", "9M2026", "9M", "2026-09-30", "SRC-PR3Q26",
  label="2026 前三季 GAAP 营业利润", disclosed="2026-10-28", note="利润率 15.3%，同比 +80bp，主因上年同期有 UpLift 与分拆相关费用。")
F("F-9M25-OP", "operating_profit", 1544, "USD_million", "9M2025", "9M", "2025-09-30", "SRC-PR3Q26",
  label="2025 前三季 GAAP 营业利润", disclosed="2026-10-28")
F("F-9M26-NIP", "net_profit_parent", 1182, "USD_million", "9M2026", "9M", "2026-09-30", "SRC-PR3Q26",
  label="2026 前三季归母净利润", disclosed="2026-10-28")
F("F-9M25-NIP", "net_profit_parent", 1010, "USD_million", "9M2025", "9M", "2025-09-30", "SRC-PR3Q26",
  label="2025 前三季归母净利润", disclosed="2026-10-28")
F("F-9M26-EPS", "eps_diluted", 3.07, "USD_per_share", "9M2026", "9M", "2026-09-30", "SRC-PR3Q26",
  label="2026 前三季摊薄 EPS", disclosed="2026-10-28")
F("F-9M25-EPS", "eps_diluted", 2.55, "USD_per_share", "9M2025", "9M", "2025-09-30", "SRC-PR3Q26",
  label="2025 前三季摊薄 EPS", disclosed="2026-10-28")
F("F-9M26-CFO", "cfo", 1017, "USD_million", "9M2026", "9M", "2026-09-30", "SRC-PR3Q26",
  label="2026 前三季经营现金流", disclosed="2026-10-28")
F("F-9M25-CFO", "cfo", 779, "USD_million", "9M2025", "9M", "2025-09-30", "SRC-PR3Q26",
  label="2025 前三季经营现金流", disclosed="2026-10-28")
F("F-9M26-CAPEX", "capex", 116, "USD_million", "9M2026", "9M", "2026-09-30", "SRC-PR3Q26",
  label="2026 前三季资本开支", disclosed="2026-10-28")
F("F-9M25-CAPEX", "capex", 107, "USD_million", "9M2025", "9M", "2025-09-30", "SRC-PR3Q26",
  label="2025 前三季资本开支", disclosed="2026-10-28")
F("F-9M26-DA", "depreciation_amortization", 124, "USD_million", "9M2026", "9M", "2026-09-30", "SRC-PR3Q26",
  label="2026 前三季折旧摊销", disclosed="2026-10-28")
F("F-9M25-DA", "depreciation_amortization", 130, "USD_million", "9M2025", "9M", "2025-09-30", "SRC-PR3Q26",
  label="2025 前三季折旧摊销", disclosed="2026-10-28")

F("F-TTM-REV", "revenue", 15135, "USD_million", "TTM2026Q3", "TTM", "2026-09-30", "SRC-PR3Q26",
  label="TTM 净销售额（2026Q3 止）", category="calculated", status="calculated",
  formula="FY2025 revenue + 9M2026 revenue - 9M2025 revenue",
  inputs=["F-FY2025-REV", "F-9M26-REV", "F-9M25-REV"], disclosed="2026-10-28",
  note="14,431 + 11,339 − 10,635 ＝ 15,135。")
F("F-TTM-OP", "operating_profit", 2323, "USD_million", "TTM2026Q3", "TTM", "2026-09-30", "SRC-PR3Q26",
  label="TTM 营业利润", category="calculated", status="calculated",
  formula="FY2025 operating profit + 9M2026 - 9M2025",
  inputs=["F-FY2025-OP", "F-9M26-OP", "F-9M25-OP"], disclosed="2026-10-28", note="2,133 + 1,734 − 1,544 ＝ 2,323，利润率 15.3%。")
F("F-TTM-NIP", "net_profit_parent", 1556, "USD_million", "TTM2026Q3", "TTM", "2026-09-30", "SRC-PR3Q26",
  label="TTM 归母净利润", category="calculated", status="calculated",
  formula="FY2025 net profit parent + 9M2026 - 9M2025",
  inputs=["F-FY2025-NIP", "F-9M26-NIP", "F-9M25-NIP"], disclosed="2026-10-28", note="1,384 + 1,182 − 1,010 ＝ 1,556。")
F("F-TTM-EPS", "eps_diluted", 4.02, "USD_per_share", "TTM2026Q3", "TTM", "2026-09-30", "SRC-PR3Q26",
  label="TTM 摊薄 EPS", category="calculated", status="calculated",
  formula="FY2025 EPS + 9M2026 - 9M2025", inputs=["F-FY2025-EPS", "F-9M26-EPS", "F-9M25-EPS"],
  disclosed="2026-10-28", note="3.50 + 3.07 − 2.55 ＝ 4.02。")
F("F-TTM-CFO", "cfo", 1834, "USD_million", "TTM2026Q3", "TTM", "2026-09-30", "SRC-PR3Q26",
  label="TTM 经营现金流", category="calculated", status="calculated",
  formula="FY2025 CFO + 9M2026 - 9M2025", inputs=["F-FY2025-CFO", "F-9M26-CFO", "F-9M25-CFO"],
  disclosed="2026-10-28", note="1,596 + 1,017 − 779 ＝ 1,834。")
F("F-TTM-CAPEX", "capex", 161, "USD_million", "TTM2026Q3", "TTM", "2026-09-30", "SRC-PR3Q26",
  label="TTM 资本开支", category="calculated", status="calculated",
  formula="FY2025 capex + 9M2026 - 9M2025", inputs=["F-FY2025-CAPEX", "F-9M26-CAPEX", "F-9M25-CAPEX"],
  disclosed="2026-10-28", note="152 + 116 − 107 ＝ 161。")
F("F-TTM-DA", "depreciation_amortization", 169, "USD_million", "TTM2026Q3", "TTM", "2026-09-30", "SRC-PR3Q26",
  label="TTM 折旧摊销", category="calculated", status="calculated",
  formula="FY2025 D&A + 9M2026 - 9M2025", inputs=["F-FY2025-DA", "F-9M26-DA", "F-9M25-DA"],
  disclosed="2026-10-28", note="175 + 124 − 130 ＝ 169。")
F("F-TTM-FCF", "free_cash_flow", 1673, "USD_million", "TTM2026Q3", "TTM", "2026-09-30", "SRC-PR3Q26",
  label="TTM 自由现金流（经营现金流−资本开支）", category="calculated", status="calculated",
  formula="cfo - capex", inputs=["F-TTM-CFO", "F-TTM-CAPEX"], disclosed="2026-10-28",
  note="公司口径调整后自由现金流 2026 全年指引约 15 亿美元。")
F("F-TTM-EBITDA", "ebitda", 2492, "USD_million", "TTM2026Q3", "TTM", "2026-09-30", "SRC-PR3Q26",
  label="TTM EBITDA", category="calculated", status="calculated",
  formula="operating_profit + depreciation_amortization", inputs=["F-TTM-OP", "F-TTM-DA"],
  disclosed="2026-10-28", note="2,323 + 169 ＝ 2,492。")

# 2026-09-30 资产负债
F("F-Q3-26-CASH", "cash", 866, "USD_million", "2026Q3", "POINT", "2026-09-30", "SRC-10Q3Q26",
  label="2026-09-30 现金及现金等价物", disclosed="2026-10-29", note="另有受限现金 0.12 亿美元。")
F("F-Q3-26-STDEBT", "interest_bearing_debt", 1224, "USD_million", "2026Q3", "POINT", "2026-09-30", "SRC-10Q3Q26",
  label="2026-09-30 短期借款及一年内到期长债", disclosed="2026-10-29")
F("F-Q3-26-LTDEBT", "interest_bearing_debt", 7051, "USD_million", "2026Q3", "POINT", "2026-09-30", "SRC-10Q3Q26",
  label="2026-09-30 长期债务", disclosed="2026-10-29")
F("F-Q3-26-DEBT", "interest_bearing_debt", 8275, "USD_million", "2026Q3", "POINT", "2026-09-30", "SRC-10Q3Q26",
  label="2026-09-30 有息债务合计", category="calculated", status="calculated",
  formula="short_term + long_term", inputs=["F-Q3-26-STDEBT", "F-Q3-26-LTDEBT"], disclosed="2026-10-29",
  note="1,224 + 7,051 ＝ 8,275。")
F("F-Q3-26-AR", "accounts_receivable", 4058, "USD_million", "2026Q3", "POINT", "2026-09-30", "SRC-10Q3Q26",
  label="2026-09-30 应收账款净额", disclosed="2026-10-29", note="比 2025 年末 3,688 增 10.0%；与新梯项目回款节奏相关。")
F("F-Q3-26-CA", "contract_assets", 908, "USD_million", "2026Q3", "POINT", "2026-09-30", "SRC-10Q3Q26",
  label="2026-09-30 合同资产", disclosed="2026-10-29", note="完工未开票的新梯项目款，比 2025 年末 699 增 29.9%。")
F("F-Q3-26-INV", "inventory", 689, "USD_million", "2026Q3", "POINT", "2026-09-30", "SRC-10Q3Q26",
  label="2026-09-30 存货", disclosed="2026-10-29", note="比 2025 年末 613 增 12.4%。")
F("F-Q3-26-ASSETS", "total_assets", 11310, "USD_million", "2026Q3", "POINT", "2026-09-30", "SRC-10Q3Q26",
  label="2026-09-30 总资产", disclosed="2026-10-29")
F("F-Q3-26-LIAB", "total_liabilities", 16468, "USD_million", "2026Q3", "POINT", "2026-09-30", "SRC-10Q3Q26",
  label="2026-09-30 总负债", disclosed="2026-10-29")
F("F-Q3-26-EQ", "equity_total", -5264, "USD_million", "2026Q3", "POINT", "2026-09-30", "SRC-10Q3Q26",
  label="2026-09-30 股东权益合计", disclosed="2026-10-29",
  note="归母权益 −54.30 亿美元、非控制性权益 1.66 亿美元；负权益来自库存股 50.05 亿美元与累计回购。")
F("F-Q3-26-CL", "contract_liabilities", 2979, "USD_million", "2026Q3", "POINT", "2026-09-30", "SRC-10Q3Q26",
  label="2026-09-30 合同负债", disclosed="2026-10-29")
F("F-Q3-26-RNCI", "redeemable_noncontrolling_interest", 106, "USD_million", "2026Q3", "POINT", "2026-09-30",
  "SRC-10Q3Q26", label="2026-09-30 可赎回非控制性权益", disclosed="2026-10-29",
  note="可按约定价格赎回的少数股东权益，估值时按对其他索取权扣减。")
F("F-Q3-26-NETDEBT", "net_debt", 7409, "USD_million", "2026Q3", "POINT", "2026-09-30", "SRC-10Q3Q26",
  label="2026-09-30 净债务", category="calculated", status="calculated",
  formula="interest_bearing_debt - cash", inputs=["F-Q3-26-DEBT", "F-Q3-26-CASH"], disclosed="2026-10-29",
  note="8,275 − 866 ＝ 7,409。")

# 分部
SEG = {"FY2023": dict(ne=(5812, 381), sv=(8397, 2014)),
       "FY2024": dict(ne=(5367, 329), sv=(8894, 2185)),
       "FY2025": dict(ne=(4989, 240), sv=(9442, 2374))}
for p, pair in SEG.items():
    ne, sv = pair["ne"], pair["sv"]
    d = dict((y[0], y[1]) for y in YEARS)[p]
    F(f"F-{p}-NE-REV", "segment_revenue", ne[0], "USD_million", p, "FY", d, "SRC-10K25",
      label=f"{p} New Equipment 净销售", category="segment")
    F(f"F-{p}-NE-OP", "segment_operating_profit", ne[1], "USD_million", p, "FY", d, "SRC-10K25",
      label=f"{p} New Equipment 分部利润", category="segment",
      note=f"利润率 {ne[1]/ne[0]*100:.1f}%；FY2023-FY2025 利润下降 {100-ne[1]/381*100:.0f}%，利润额 −{381-ne[1]} 百万美元。")
    F(f"F-{p}-SV-REV", "segment_revenue", sv[0], "USD_million", p, "FY", d, "SRC-10K25",
      label=f"{p} Service 净销售", category="segment")
    F(f"F-{p}-SV-OP", "segment_operating_profit", sv[1], "USD_million", p, "FY", d, "SRC-10K25",
      label=f"{p} Service 分部利润", category="segment", note=f"利润率 {sv[1]/sv[0]*100:.1f}%。")
F("F-FY2025-CORP", "corporate_expense", 481, "USD_million", "FY2025", "FY", "2025-12-31", "SRC-10K25",
  label="FY2025 未分摊公司费用", category="segment",
  note="含 UpLift 重组 76、其他重组 54、UpLift 转型费用 69、分拆相关调整 70、诉讼和解 21、待售资产减值 10。")
F("F-FY2025-UPLIFT", "restructuring_cost", 199, "USD_million", "FY2025", "FY", "2025-12-31", "SRC-10K25",
  label="FY2025 UpLift 重组与转型费用合计", category="segment",
  note="重组 76＋转型 69＋其他重组中与 UpLift 相关部分；2025 年底 UpLift 计划基本完成，2026 年起费用消失，是 FY2026 GAAP 利润率回升的主因。")
F("F-9M26-NE-REV", "segment_revenue", 3726, "USD_million", "9M2026", "9M", "2026-09-30", "SRC-PR3Q26",
  label="2026 前三季 New Equipment 净销售", category="segment", disclosed="2026-10-28")
F("F-9M26-NE-OP", "segment_operating_profit", 120, "USD_million", "9M2026", "9M", "2026-09-30", "SRC-PR3Q26",
  label="2026 前三季 New Equipment 分部利润", category="segment", disclosed="2026-10-28",
  note="利润率 3.2%，上年同期 5.2%。")
F("F-9M26-SV-REV", "segment_revenue", 7613, "USD_million", "9M2026", "9M", "2026-09-30", "SRC-PR3Q26",
  label="2026 前三季 Service 净销售", category="segment", disclosed="2026-10-28")
F("F-9M26-SV-OP", "segment_operating_profit", 1788, "USD_million", "9M2026", "9M", "2026-09-30", "SRC-PR3Q26",
  label="2026 前三季 Service 分部利润", category="segment", disclosed="2026-10-28",
  note="利润率 23.5%，Q3 环比改善 100bp 至 24.2%。")

# 分地区
GEO = {"FY2023": (2444, 3174), "FY2024": (1919, 3511), "FY2025": (1650, 4192)}
for p, (cn, us) in GEO.items():
    d = dict((y[0], y[1]) for y in YEARS)[p]
    F(f"F-{p}-CN-REV", "revenue_by_region", cn, "USD_million", p, "FY", d, "SRC-10K25",
      label=f"{p} 中国净销售", category="operating", note=f"{I[p]['rev']-cn-us} 为其他国际市场。")
    F(f"F-{p}-US-REV", "revenue_by_region", us, "USD_million", p, "FY", d, "SRC-10K25",
      label=f"{p} 美国净销售", category="operating")
F("F-FY2025-INTL", "revenue_by_region", 8589, "USD_million", "FY2025", "FY", "2025-12-31", "SRC-10K25",
  label="FY2025 其他国际净销售", category="operating", note="14,431 − 4,192 − 1,650 ＝ 8,589，国际占比 71%。")

# 运营与行业地位
F("F-IB-2025", "installed_base", 23.0, "million_units", "2025", "POINT", "2025-12-31", "SRC-OTIS-AR25",
  label="全球在用电梯（2025 年末）", category="operating",
  note="公司年报口径；Dataintelo 独立引用同一数字。")
F("F-PORTFOLIO-2025", "service_portfolio", 2.5, "million_units", "FY2025", "FY", "2025-12-31", "SRC-OTIS-AR25",
  label="Otis 全球维保组合", category="operating",
  note="约 250 万台，占 2,300 万台在用电梯的 10.9%，其余 89% 由对手与独立维保商服务；连续四年组合规模增长 4%。")
F("F-IND-NE-UNITS", "industry_new_equipment_units", 735000, "units", "2025", "FY", "2025-12-31", "SRC-OTIS-AR25",
  label="全球新梯台量（2025）", category="industry", note="同比 −6%，其中中国 −13%。")
F("F-IND-AGING", "modernization_pipeline", 9.0, "million_units", "2025", "POINT", "2025-12-31", "SRC-OTIS-AR25",
  label="待改造的存量电梯（2025 年末）", category="industry",
  note="预计 2030 年增至约 1,300 万台；2025 年 Otis 改造订单 +26%、改造订单储备 +30%。")
F("F-IND-CN-STOCK", "installed_base", 12.3159, "million_units", "2025", "POINT", "2025-12-31", "SRC-IND-EMERGEN",
  label="中国登记电梯（2025 年末，市场监管总局）", category="industry",
  note="2024 年末 1,153 万台，一年净增约 78 万台；中国占全球在用电梯一半以上。")
F("F-IND-MKT-2026-LOW", "market_size", 90.55, "USD_billion", "2026", "FY", "2026-12-15", "SRC-IND-EMERGEN",
  label="全球电梯与扶梯市场 2026 年规模（低口径）", category="industry")
F("F-IND-MKT-2026-HIGH", "market_size", 136.3, "USD_billion", "2026", "FY", "2026-10-22", "SRC-IND-MORDOR",
  label="全球电梯与扶梯市场 2026 年规模（高口径）", category="industry",
  note="Pheonix 报 2026 年 1,080 亿、Dataintelo 报 2025 年 1,080 亿；统计边界不同，报告只给区间。")
F("F-IND-MKT-GROWTH", "market_growth_rate", 5.4, "percent", "2026-2032", "RANGE", "2026-10-22", "SRC-IND-MORDOR",
  label="行业金额增速（2026-2032）", category="industry", note="Pheonix 5.28%、Emergen 4.8%，区间 4.8%-5.4%。")
F("F-IND-SERVICE-MIX", "service_revenue_share", 0.43, "ratio", "2025", "FY", "2026-12-25", "SRC-IND-PHEONIX",
  label="维保占行业价值比重", category="industry",
  note="2025 年行业 1,021 亿中维保 439 亿（43%）、新梯 388 亿（38%）、改造 195 亿（19%）。")
F("F-IND-MOD-GROWTH", "market_growth_rate", 9.52, "percent", "2026-2033", "RANGE", "2026-12-25", "SRC-IND-PHEONIX",
  label="改造市场增速（2026-2033）", category="industry", note="新梯 3.15%、维保 4.85%，改造是唯一加速的一条线。")
F("F-IND-CN-RETRO", "china_retrofit_units", 14000, "units", "2025", "FY", "2026-10-09", "SRC-IND-DATAINTELO",
  label="2025 年中国老旧小区加装电梯台量", category="industry",
  note="城市更新项目口径；2025 年中国规模以上企业生产电梯 140.1 万台、同比 −1.8%。")

# 同业
F("F-PEER-SCHN-REV", "peer_revenue", 13662, "USD_million", "FY2025", "FY", "2026-02-11", "SRC-PEER-SCHN",
  label="Schindler FY2025 收入（折美元）", category="industry",
  note="原币 109.47 亿瑞郎，按 1.248 瑞郎/美元折算；EBIT 13.84 亿瑞郎＝12.6%。")
F("F-PEER-SCHN-MARGIN", "peer_ebit_margin", 0.126, "ratio", "FY2025", "FY", "2026-02-11", "SRC-PEER-SCHN",
  label="Schindler FY2025 EBIT 利润率", category="industry", note="调整后 13.3%；订单储备 78.06 亿瑞郎、员工 67,381 人。")
F("F-PEER-KONE-REV", "peer_revenue", 12320, "USD_million", "FY2025", "FY", "2026-10-28", "SRC-PEER-KONE",
  label="KONE FY2025 销售（折美元）", category="industry",
  note="原币 112 亿欧元，按 1.10 美元/欧元折算；2026 指引调整后 EBIT 利润率 12.5%-12.9%。")
F("F-PEER-TKE-REV", "peer_revenue", 10230, "USD_million", "FY2026", "FY", "2026-10-27", "SRC-PEER-TKE",
  label="TK Elevator FY2026 销售（折美元）", category="industry",
  note="原币 93 亿欧元；调整后 EBITDA 17.2 亿欧元（18.5%），服务与改造占收入 67%。")
F("F-PEER-MERGER-EV", "merger_enterprise_value", 29400, "EUR_million", "2026", "POINT", "2026-12-03", "SRC-CCS",
  label="KONE 收购 TK Elevator 企业价值", category="industry",
  note="对价 50 亿欧元现金＋最多 2.7 亿股 KONE 新股；协同目标约 7 亿欧元/年；最早 2027Q2 完成。")
F("F-PEER-COMBINED-REV", "combined_revenue", 20500, "EUR_million", "2026", "POINT", "2026-10-09", "SRC-IND-DATAINTELO",
  label="KONE＋TKE 合并后年销售", category="industry",
  note="约 205 亿欧元，约为 Otis 144 亿美元的 1.6 倍；Otis 将由收入第一降为第二。")

# 行情与估值输入
F("F-PRICE", "share_price", 68.74, "USD_per_share", "2026-12-31", "POINT", "2026-12-31", "SRC-WIND-PR",
  label="2026-12-31 收盘价", category="market", note="前收 69.66，−1.32%；250 日 −20.42%、20 日 −12.85%。")
F("F-SHARES", "shares_outstanding", 380.710513, "million_shares", "2026-10-15", "POINT", "2026-10-15", "SRC-10Q3Q26",
  label="流通在外普通股", category="market", note="10-Q 封面披露 380,710,513 股（2026-10-15）。")
F("F-MCAP", "market_cap", 26169, "USD_million", "2026-12-31", "POINT", "2026-12-31", "SRC-WIND-PR",
  label="总市值", category="market", status="calculated", formula="share_price * shares_outstanding",
  inputs=["F-PRICE", "F-SHARES"], note="68.74 × 380.71 百万股 ＝ 26,169 百万美元。")
F("F-PE-TTM", "pe_ttm", 16.8, "x", "2026-12-31", "POINT", "2026-12-31", "SRC-WIND-PR",
  label="PE（GAAP TTM）", category="market", status="calculated", formula="market_cap / net_profit_parent_ttm",
  inputs=["F-MCAP", "F-TTM-NIP"], note="26,169 / 1,556 ＝ 16.8 倍。")
F("F-EV", "enterprise_value", 33578, "USD_million", "2026-12-31", "POINT", "2026-12-31", "SRC-WIND-PR",
  label="企业价值", category="market", status="calculated", formula="market_cap + net_debt",
  inputs=["F-MCAP", "F-Q3-26-NETDEBT"], note="26,169 + 7,409 ＝ 33,578。")
F("F-EV-EBITDA", "ev_ebitda", 13.5, "x", "2026-12-31", "POINT", "2026-12-31", "SRC-WIND-PR",
  label="EV/EBITDA（TTM）", category="market", status="calculated", formula="enterprise_value / ebitda_ttm",
  inputs=["F-EV", "F-TTM-EBITDA"], note="33,578 / 2,492 ＝ 13.5 倍。")
F("F-FCF-YIELD", "fcf_yield", 0.0639, "ratio", "2026-12-31", "POINT", "2026-12-31", "SRC-WIND-PR",
  label="自由现金流收益率", category="market", status="calculated", formula="free_cash_flow_ttm / market_cap",
  inputs=["F-TTM-FCF", "F-MCAP"], note="1,673 / 26,169 ＝ 6.4%。")
F("F-DIV", "dividends_declared_per_share", 1.76, "USD_per_share", "FY2026", "FY", "2026-10-28", "SRC-PR3Q26",
  label="2026 年化每股股息", category="market",
  note="Q3 2026 季度股息 0.44 美元（前三季支付 4.98 亿美元），年化 1.76 美元。")
F("F-DIVYIELD", "dividend_yield", 0.0256, "ratio", "2026-12-31", "POINT", "2026-12-31", "SRC-WIND-PR",
  label="股息率", category="market", status="calculated", formula="dividends_declared_per_share / share_price",
  inputs=["F-DIV", "F-PRICE"], note="1.76 / 68.74 ＝ 2.56%。")
F("F-RF", "risk_free_rate", 5.06, "percent", "2026-12-30", "POINT", "2026-12-30", "SRC-FRED",
  label="美国 10 年期国债收益率", category="market", note="折现率机会成本下限。")

# 一致预期与指引
F("F-EE-TARGET", "target_price", 88.67, "USD_per_share", "2026-12-31", "POINT", "2026-12-31", "SRC-WIND-EE",
  label="一致目标价", category="forecast", note="10 家机构，较收盘价高 28.99%；一致评级「中性+」。")
F("F-EE-REV26", "revenue_estimate", 15361.9, "USD_million", "FY2026E", "FY", "2026-12-31", "SRC-WIND-EE",
  label="FY2026E 一致营收", category="forecast")
F("F-EE-EPS26", "eps_estimate", 4.02, "USD_per_share", "FY2026E", "FY", "2026-12-31", "SRC-WIND-EE",
  label="FY2026E 一致 EPS", category="forecast")
F("F-EE-EPS27", "eps_estimate", 4.35, "USD_per_share", "FY2027E", "FY", "2026-12-31", "SRC-WIND-EE",
  label="FY2027E 一致 EPS", category="forecast")
F("F-EE-EPS28", "eps_estimate", 4.79, "USD_per_share", "FY2028E", "FY", "2026-12-31", "SRC-WIND-EE",
  label="FY2028E 一致 EPS", category="forecast")
F("F-EE-REV27", "revenue_estimate", 16068.4, "USD_million", "FY2027E", "FY", "2026-12-31", "SRC-WIND-EE",
  label="FY2027E 一致营收", category="forecast")
F("F-EE-REV28", "revenue_estimate", 16859.1, "USD_million", "FY2028E", "FY", "2026-12-31", "SRC-WIND-EE",
  label="FY2028E 一致营收", category="forecast")
F("F-GUIDE-REV", "revenue_guidance_low", 15100, "USD_million", "FY2026", "FY", "2026-10-28", "SRC-PR3Q26",
  label="FY2026 收入指引下限", category="guidance",
  note="区间 151-153 亿美元；有机低到中个位数，新梯有机下降低到持平，服务有机中到高个位数。")
F("F-GUIDE-OP", "adjusted_operating_profit_guidance", 2400, "USD_million", "FY2026", "FY", "2026-10-28", "SRC-PR3Q26",
  label="FY2026 调整后营业利润指引", category="guidance",
  note="约 24 亿美元，按不变汇率同比 −0.45 亿至 −0.15 亿，按实际汇率 −0.30 亿至持平。")
F("F-GUIDE-EPS", "adjusted_eps_guidance", 4.03, "USD_per_share", "FY2026", "FY", "2026-10-28", "SRC-PR3Q26",
  label="FY2026 调整后 EPS 指引中值", category="guidance", note="区间 4.01-4.05 美元。")
F("F-GUIDE-FCF", "adjusted_free_cash_flow_guidance", 1500, "USD_million", "FY2026", "FY", "2026-10-28", "SRC-PR3Q26",
  label="FY2026 调整后自由现金流指引", category="guidance",
  note="约 15 亿美元，前值 15.0-15.5 亿；前三季调整后自由现金流 8.34 亿。")

# 股本与回报
F("F-FY2025-BUYBACK", "share_repurchase", 809, "USD_million", "FY2025", "FY", "2025-12-31", "SRC-10K25",
  label="FY2025 回购金额", category="financial", note="五年累计回购 41.91 亿美元：725＋850＋800＋1,007＋809。")
F("F-FY2025-DIVPAID", "dividends_paid", 647, "USD_million", "FY2025", "FY", "2025-12-31", "SRC-10K25",
  label="FY2025 现金分红", category="financial", note="另向少数股东支付 0.69 亿美元。")
F("F-FY2025-PAYOUT", "dividend_payout_ratio", 0.4675, "ratio", "FY2025", "FY", "2025-12-31", "SRC-10K25",
  label="FY2025 分红/归母净利", category="financial", status="calculated", formula="dividends_paid / net_profit_parent",
  inputs=["F-FY2025-DIVPAID", "F-FY2025-NIP"], note="647 / 1,384 ＝ 46.8%；对自由现金流 1,444 是 44.8%。")

# 中国与合资结构
F("F-CN-SHARE", "china_revenue_share", 0.114, "ratio", "FY2025", "FY", "2025-12-31", "SRC-OTIS-AR25",
  label="中国占全球净销售比重", category="operating",
  note="1,650 / 14,431 ＝ 11.4%；公司口径 11%，其中服务已占中国销售 40% 以上（Q4 为 47%）。")
F("F-CN-JV", "joint_venture_stake", 0.5, "ratio", "FY2025", "FY", "2025-12-31", "SRC-10K25",
  label="Otis China 合资持股", category="ownership",
  note="1998 年设立的中外合资企业，Otis 为多数股东，合资方为天津泰康投资有限公司；2025 年 10 月以约 2.15 亿美元买断 Otis Electric 少数股权，Otis Electric 现由 Otis China 100% 持有。")

# 治理与持股
F("F-OWN-VANGUARD", "ownership_ratio", 0.126, "ratio", "2026", "POINT", "2026-03-30", "SRC-DEF14A26",
  label="Vanguard 持股比例", category="ownership", note="48,584,108 股。")
F("F-OWN-BLACKROCK", "ownership_ratio", 0.07, "ratio", "2026", "POINT", "2026-03-30", "SRC-DEF14A26",
  label="BlackRock 持股比例", category="ownership", note="27,083,117 股。")
F("F-OWN-INSIDERS", "ownership_ratio", 0.0014, "ratio", "2026", "POINT", "2026-03-30", "SRC-DEF14A26",
  label="全体董事与高管持股比例", category="ownership",
  note="20 人合计 520,918 股，占 380,710,513 股的 0.14%；CEO Marks 持股 231,072 股（0.06%）。")
F("F-CEO-PAY", "ceo_total_compensation", 16977787, "USD", "FY2025", "FY", "2026-04-17", "SRC-DEF14A26",
  label="CEO 总薪酬（FY2025）", category="governance",
  note="Judy Marks 兼任董事长、CEO 与总裁；CEO 薪酬比 286:1，中位员工薪酬 59,408 美元。")
F("F-BOARD", "board_size", 10, "count", "FY2026", "FY", "2026-04-17", "SRC-DEF14A26",
  label="董事会候选人人数", category="governance", note="10 名候选人、9 名独立；独立首席董事 John H. Walker。")

# 运营规模
F("F-EMP", "employees", 72000, "count", "FY2025", "FY", "2026-10-28", "SRC-PR3Q26",
  label="员工总数", category="operating", note="含 4.5 万名现场人员，业务覆盖 200 多个国家与地区。")
F("F-OPER-ORDERS", "modernization_order_growth", 0.26, "ratio", "FY2025", "FY", "2025-12-31", "SRC-OTIS-AR25",
  label="2025 年改造订单增速", category="operating",
  note="改造订单储备 +30%（不变汇率）；新梯订单持平，剔除中国 +7%。")
F("F-OPER-SERVICE-ORG", "service_organic_growth", 0.05, "ratio", "FY2025", "FY", "2025-12-31", "SRC-OTIS-AR25",
  label="2025 年服务有机增速", category="operating",
  note="维保与修理 +4%、改造 +9%；新梯有机 −7%。")

PACK_REL = [
 dict(id="REL-DEV", subject="Otis Worldwide", counterparty="房地产开发商与总包商（新梯招标）", relation="customer", status="confirmed",
      evidence_period="FY2025", source_ids=["SRC-10K25"],
      notes="新梯客户以开发商与总包为主，采购方式为项目制竞争招标；全球新梯台量 735,000 台（2025，−6%），四到五家全球 OEM 加区域厂商同场报价，价格与交期是主要变量，转换成本几乎为零。"),
 dict(id="REL-OWNER", subject="Otis Worldwide", counterparty="楼宇业主、物业与政府机构（维保与改造）", relation="customer", status="confirmed",
      evidence_period="FY2025", source_ids=["SRC-10K25","SRC-OTIS-AR25"],
      notes="维保合同按年或多年续签，安全责任与备件可得性构成真实转换成本；约 250 万台组合连续四年增长 4%，是现金流年金化的基础。"),
 dict(id="REL-SUP", subject="Otis Worldwide", counterparty="零部件、钢材、电子件与物流供应商", relation="supplier", status="confirmed",
      evidence_period="FY2025", source_ids=["SRC-10K25"],
      notes="2025-2026 年关税与钢价是毛利率的负向变量：新梯分部利润率从 6.6% 降到 3.2%（2026 前三季），公司披露价格与关税逆风是主因。"),
 dict(id="REL-TAIKANG", subject="Otis Worldwide", counterparty="天津泰康投资有限公司（Otis China 合资方）", relation="partner", status="confirmed",
      evidence_period="FY2025", source_ids=["SRC-10K25"],
      notes="1998 年设立的中外合资伙伴，Otis 为多数股东；合资结构使中国利润有少数股东分流（FY2025 少数股东损益 71 百万美元）。"),
 dict(id="REL-XIZI", subject="Otis Worldwide", counterparty="西子电梯集团（原 Otis Electric 少数股东）", relation="partner", status="confirmed",
      evidence_period="FY2025", source_ids=["SRC-10K25"],
      notes="1997 年设立的合资伙伴；2025 年 10 月 Otis 以约 2.15 亿美元买断其持有的 Otis Electric 少数股权，Otis Electric 现由 Otis China 100% 持有。"),
]

PRODUCTS = [
 dict(id="PRD-GEN360", name="Gen360 数字电梯平台", category="新梯·中低层", status="launched", type="产品",
      use="住宅与商业中低层新建项目；井道内电子架构替代机械部件，轿厢内可折平台让维保在轿厢内完成",
      charging_model="按项目投标，设备＋安装一次性收款，绑定后续维保", evidence_period="FY2025", source_ids=["SRC-10K25"],
      notes="与 Otis ONE 联网后支持远程诊断与预测性维保，是公司把新梯变成服务入口的核心平台。"),
 dict(id="PRD-GEN2", name="Gen2 无机房电梯", category="新梯·成熟平台", status="launched", type="产品",
      use="中低层住宅与商用；2000 年推出以来累计销量超过 100 万台", charging_model="按项目投标",
      evidence_period="FY2025", source_ids=["SRC-10K25"],
      notes="公司史上最畅销平台，也是全球存量中占比最高的 Otis 机型之一，决定了维保组合的续约基数。"),
 dict(id="PRD-SKYRISE", name="SkyRise 超高层电梯", category="新梯·超高层", status="launched", type="产品",
      use="超高层住宅、办公与综合体；高速与大行程", charging_model="按项目投标，含长期维保条款",
      evidence_period="FY2025", source_ids=["SRC-10K25"],
      notes="超高层项目的技术门槛最高的产品线，但项目数量少、周期长，对收入弹性贡献有限。"),
 dict(id="PRD-OTISONE", name="Otis ONE 物联网服务平台", category="服务·数字化", status="launched", type="服务",
      use="电梯实时监控、预测性维保、客户透明化信息", charging_model="随维保合同提供，不单独收费",
      evidence_period="FY2025", source_ids=["SRC-10K25"],
      notes="让维保从定期巡检转向状态驱动，是服务分部利润率从 24.0%（FY2023）升到 25.1%（FY2025）的技术基础；也是把第三方设备纳入组合的工具。"),
 dict(id="PRD-ARISE", name="Arise MOD 改造包", category="服务·现代化改造", status="launched", type="服务",
      use="欧洲、中东与非洲 25 年以上老旧电梯的分阶段改造", charging_model="按项目改造合同，可分期",
      evidence_period="FY2025", source_ids=["SRC-10K25","SRC-OTIS-AR25"],
      notes="2025 年改造订单 +26%、储备 +30%；改造是行业增速最快的一条线（2026-2033 年 9.5%）。"),
]

# 内部人
rows = json.load(open(BASE / "raw/f4_rows.json"))
TITLE = {}
for r in rows:
    name = r.get("owner")
    if not name:
        continue
    if r.get("title"):
        TITLE[name] = r["title"]
    elif r.get("dir") == "1":
        TITLE.setdefault(name, "董事")
INS = []
for r in rows:
    code = r.get("code")
    if code != "S":
        continue
    if not (r["date"] >= "2021-01-01"):
        continue
    name = r.get("owner")
    shares = int(round(abs(float(r.get("shares") or 0))))
    price = float(r.get("price") or 0)
    if not shares or not price:
        continue
    title = TITLE.get(name, "高管")
    role = "independent_director" if r.get("dir") == "1" else "executive"
    INS.append(dict(id=f"INS-{r['date'].replace('-','')}-S-{len(INS)+1}", person=name, role=role,
                    action="decrease", status="executed", nature="active", shares=shares, price=round(price, 4),
                    value_usd_million=round(shares * price / 1e6, 3), executed_at=r["date"],
                    disclosed_at=r["date"], source_ids=["SRC-FORM4"],
                    post_balance=(round(float(r["post"]), 0) if r.get("post") is not None else None),
                    notes=f"{name}（{title}）以 S 码公开市场卖出 {shares:,} 股、成交价 {price:.2f} 美元、约 {shares*price/1e6:.2f} 百万美元"
                          + (f"，交易后持股 {float(r['post']):,.0f} 股" if r.get("post") else "")))
INS.sort(key=lambda x: (x["executed_at"], x["id"]))
SALES = sum(x["value_usd_million"] for x in INS)
BY_PERSON = {}
for x in INS:
    BY_PERSON[x["person"]] = BY_PERSON.get(x["person"], 0) + x["value_usd_million"]
TOP = "；".join(f"{k} {v:.1f}" for k, v in sorted(BY_PERSON.items(), key=lambda kv: -kv[1])[:5])
INS_SUM = dict(window="2021-01-01 至 2026-12-31",
  open_market_sales_count=len(INS), open_market_sales_usd_million=round(SALES, 2),
  open_market_purchases_count=0, open_market_purchases_usd_million=0.0,
  conclusion=(f"有界窗口 2021-01-01 至 2026-12-31，SEC Form 4 全量 251 份、587 行非衍生品交易中，"
              f"董监高 S 码公开市场卖出 {len(INS)} 笔、合计 {SALES:.1f} 百万美元；P 码公开市场买入 0 笔，"
              f"该窗口内不存在增持记录。卖出金额最大的五位为 {TOP}（百万美元）。"
              "第二来源是 2026 年委托书受益所有权表：全体董事与高管 20 人合计 520,918 股，仅占流通股 0.14%，"
              "与 Form 4 逐笔记录的期末持股一致；2020 年（分拆当年）曾有 11 笔 P 码买入（董事 Preston 股息再投资 8 笔共 79 股、郑培明 120 股），均在窗口之外。"
              "结论只适用于这一有界窗口；股权激励归属（A）、行权（M）、代扣税（F）、赠与（D）不构成主动交易，未计入。"))

PACK = dict(
  schema_version="1.0.0",
  research=dict(company_name="Otis Worldwide Corporation", company="奥的斯", ticker="OTIS", exchange="NYSE",
    security_class="Common Stock, par value $0.01", as_of_date=AS_OF, as_of_time="2027-01-02T11:20:00+08:00",
    financials_through="2026-09-30", market_data_as_of="2026-12-31T16:00:00-05:00", currency="USD", unit="USD_million",
    accounting_standard="US GAAP", delivery_mode="complete", listed_at="2020-04-03",
    limitations=["财年为日历年，最新完整年报为 FY2025（2026-02-05 申报），FY2026 年报尚未提交，TTM 以 2026 三季报滚动。",
                 "股东权益为负（归母 −54.30 亿美元），PB、ROE 等以权益为分母的倍数不具备解释力，估值只用企业价值口径。",
                 "公司不披露订单金额与订单储备的美元数值，只披露同比增速，无法把订单转化为可核对的收入前瞻。",
                 "KONE 与 TK Elevator 的合并尚待部分辖区批准，合并后实体的财务口径、协同节奏与定价行为存在不确定性。",
                 "中国新梯市场的月度台量与价格无公开权威序列，只能以公司披露的降幅（Q3 2026 收入 −20% 以上）与行业台量增速近似。"],
    financial_history_note="日历年财年，FY2021-FY2025 五年序列同口径、无重述。2020-04-03 自分拆上市，FY2020 为分拆前年度，未纳入五年序列。FY2024 利息为净收入 31 百万美元（含德国税务诉讼利息冲回的 2 亿美元一次性收益），不代表常态。"),
  sources=[dict(id=k, **v) for k, v in S.items()],
  facts=FACTS,
  products=PRODUCTS,
  relationships=PACK_REL,
  insider_transactions=INS,
  insider_summary=INS_SUM,
  insider_coverage=dict(status="complete", start_date="2021-01-01", end_date="2027-01-02",
    source_ids=["SRC-FORM4", "SRC-DEF14A26", "SRC-10K25"], no_records_statement=None,
    limitation="覆盖 SEC Form 4 登记的董监高与 10% 股东交易；未行权期权、员工持股计划申购、场外协议转让与 13F 机构调仓不在该来源范围内。",
    notes=f"SEC EDGAR 申报索引 form=4、申报日在窗口内的全部 251 份文件逐份解析原始 XML（1 份 404 为重复申报）；非衍生品交易 587 行（M 252、F 221、S 61、P 11、D 10、A 32），主动卖出 {len(INS)} 笔逐笔登记；来源同时声明能看见增持与减持两个方向。"),
  assumptions=[
    dict(id="A-MARGIN", name="营业利润率从 15.8%（FY2026 指引隐含）缓升到 16.9%，不再回到 FY2025 调整后 16.7% 以上太多", scenario="base",
      statement="基准情景营业利润率（GAAP，剔除公司调整项前后的稳态口径）按 2026 年 15.8% 起算，2036 年升到 16.9%；年均 +11bp，靠服务占比提升与 UpLift 后的费用结构，不假设新梯利润率修复",
      basis="FY2026 调整后营业利润指引约 24 亿美元对应 15.8%，比上年调整后 16.7% 低 90bp，原因是关税与新梯价格；服务分部利润率 2026 前三季 23.5%（上年 25.0%），说明服务端也在被人工成本挤压。把 2036 年定在 16.9%，等于只承认结构改善、不承认周期修复",
      source_ids=["SRC-PR3Q26", "SRC-10K25"]),
    dict(id="A-GROWTH", name="收入年均增长约 3.6%，服务与改造抵掉中国新梯的下滑", scenario="base",
      statement="2027 年 +4.6%（服务 +6%、改造双位数、新梯持平），其后量价合计从 4.5% 逐年降到 2.8%；十年收入从 152 亿增到 205 亿美元",
      basis="行业金额增速 4.8%-5.4%，但新梯台量增速只有 1.6%、价格占大头；Otis 中国新梯收入仍在 −20% 以上，服务与改造（行业改造增速 9.5%）是唯一确定的增量。基准不假设中国新梯止跌",
      source_ids=["SRC-IND-MORDOR", "SRC-IND-PHEONIX", "SRC-PR3Q26"]),
    dict(id="A-WACC", name="资本成本 8.0%，机会成本下限取美国 10 年期国债 5.06%", scenario="base",
      statement="股权成本＝5.06%（美国 10 年期）＋4.3% 风险溢价×0.95 贝塔＝9.15%；税前债务成本 5.0%、税后 3.8%；按市值 261.7 亿与债务 82.75 亿加权得 WACC 7.9%-8.0%，取 8.0%；敏感性 7.0%-9.0%",
      basis="投资者可自由配置美元资产，机会成本下限须用美国 10 年期而非中国国债；贝塔 0.95 反映服务收入占比 65% 的低周期性，未因合并后的竞争格局额外加成，治理与合并风险改在 30% 折价与悲观情景中体现",
      source_ids=["SRC-FRED", "SRC-WIND-PR"]),
    dict(id="A-CAPEX", name="资本开支维持收入 1.15%、折旧摊销 1.2%，营运资本中性", scenario="base",
      statement="资本开支率 1.15%（2026 前三季 116/11,339＝1.02%），折旧摊销率 1.2%；增量营运资本按 0 计，即合同负债的现金贡献不再扩大也不再回吐",
      basis="轻资产结构：五年资本开支只占收入 1.0%-1.1%，固定资产净额 7.43 亿美元；合同负债 26-30 亿美元是客户预付款，历史上每年贡献现金，基准不再假设其继续扩张，属于保守处理",
      source_ids=["SRC-10K25", "SRC-10Q3Q26"]),
  ],
  conflicts=[
    dict(id="C-GM", source_ids=["SRC-WIND-FA", "SRC-10K25"], resolution_status="resolved", topic="毛利率口径",
         detail="Wind 报 FY2025 毛利率 71.02%，只扣了产品销售成本 41.82 亿美元（(14,431−4,182)/14,431）；10-K 的毛利要同时扣服务销售成本 58.79 亿美元，毛利率 30.3%（(14,431−4,182−5,879)/14,431）。",
         resolution="全篇采用 10-K 口径 30.3%，Wind 的 71.02% 不引用；服务成本主要是现场人工，占服务收入 62%，是理解服务利润率的关键"),
    dict(id="C-OP", source_ids=["SRC-WIND-FA", "SRC-10K25"], resolution_status="resolved", topic="营业利润口径",
         detail="Wind 营业利润 FY2025 为 2,239 百万美元、FY2024 为 2,244，10-K 的 GAAP 营业利润为 2,133 与 2,008。差额恰为其他收支净额（FY2025 −106、FY2024 −236）：Wind 把该项目排除在营业利润之外。",
         resolution="第四章、第七章的利润率与估值锚一律用 10-K 的 GAAP 营业利润（2,133 与 2,008），Wind 口径只作对照，避免高估基线利润率约 0.7-1.6 个百分点"),
    dict(id="C-EQ", source_ids=["SRC-10K25", "SRC-10Q3Q26"], resolution_status="resolved", topic="股东权益为负",
         detail="2026-09-30 归母权益 −54.30 亿美元、总权益 −52.64 亿美元，负债率 145.6%；但同期经营现金流 18.34 亿美元（TTM）、利息覆盖 11.9 倍。负权益来自 2021-2025 年累计 41.91 亿美元回购与 26.5 亿美元分红，不是累计亏损。",
         resolution="不使用 PB、ROE 作为估值或质量指标，改用 EV/EBITDA、FCF 收益率与 NOPAT/经营资本口径的 ROIC；正文在第三章说明"),
  ],
  institution_forecasts=[
    dict(id="IF-AGG-2026", kind="aggregate", institution="Wind 一致预期（10 家机构）", source_ids=["SRC-WIND-EE"],
         locator="stock_get_company_earnings_estimate，OTIS.N", published_at="2026-12-31", estimate_as_of="2026-12-31",
         basis_filing_date="2026-10-28", period="FY2026E", period_type="FY", metric="revenue", value=15361.9,
         currency="USD", unit="USD_million", sample_count=10, aggregation="mean", sample_window="2026-11-01 至 2026-12-31",
         notes="营收一致预期 153.62 亿美元，落在公司指引 151-153 亿的上沿；EPS 4.02 美元落在调整后指引 4.01-4.05 的下沿。"),
    dict(id="IF-AGG-EPS27", kind="aggregate", institution="Wind 一致预期（10 家机构）", source_ids=["SRC-WIND-EE"],
         locator="同上", published_at="2026-12-31", estimate_as_of="2026-12-31", basis_filing_date="2026-10-28",
         period="FY2027E", period_type="FY", metric="eps", value=4.35, currency="USD", unit="USD_per_share",
         sample_count=10, aggregation="mean", sample_window="2026-11-01 至 2026-12-31",
         notes="FY2027E 营收 160.68 亿、EPS 4.35；FY2028E 营收 168.59 亿、EPS 4.79。"),
    dict(id="IF-AGG-TARGET", kind="aggregate", institution="Wind 一致目标价（10 家机构）", source_ids=["SRC-WIND-EE"],
         locator="同上", published_at="2026-12-31", estimate_as_of="2026-12-31", basis_filing_date="2026-10-28",
         period="2026-12-31", period_type="POINT", metric="target_price", value=88.67, currency="USD", unit="USD_per_share",
         sample_count=10, aggregation="mean", sample_window="2026-11-01 至 2026-12-31",
         notes="一致评级「中性+」；目标价较 68.74 美元高 28.99%。"),
    dict(id="IF-GAP-ORDER", kind="gap", institution="公司披露", source_ids=["SRC-OTIS-AR25"], locator="致股东信与业绩稿",
         published_at="2026-10-28", estimate_as_of="2026-10-28", period="FY2026", period_type="FY", metric="order_backlog",
         value=None, currency="USD", unit="USD_million", sample_count=None,
         notes="Otis 只披露订单与储备的同比增速（新梯 +1%、改造 +26%、储备 +30%），不披露美元金额，因此无法把订单转化为可复算的收入前瞻，保留为缺口。"),
  ],
  quote=dict(ticker="OTIS", exchange="NYSE", security_class="Common Stock, par value $0.01", currency="USD",
    price=68.74, market_cap=26169000000.0, as_of="2026-12-31T16:00:00-05:00",
    source_ids=["SRC-WIND-PR", "SRC-10Q3Q26"], share_count_fact_id="F-SHARES",
    notes="380,710,513 股 × 68.74 美元 ＝ 261.69 亿美元；单一表决权类别，无库存股注销记录但库存股账面 50.05 亿美元。"),
)


def scenario(basis, prob, disc, margins, vol, price_g, capex, da, wc, tax, tg, troi):
    ends = ["2027-12-31", "2028-12-31", "2029-12-31", "2030-12-31", "2031-12-31",
            "2032-12-31", "2033-12-31", "2034-12-31", "2035-12-31", "2036-12-31"]
    rows = []
    for idx, end in enumerate(ends):
        row = dict(period_end=end, years=float(idx + 1),
                   drivers=dict(volume_growth=(vol[0] if idx == 0 else vol[1]),
                                price_growth=(price_g[0] if idx == 0 else price_g[1]),
                                margin_change=margins[idx],
                                da_rate=da, capex_rate=capex, wc_rate=wc, tax_rate=tax))
        rows.append(row)
    return dict(basis=basis, discount_rate=disc, probability=prob,
                roll_forward=dict(period_end="2026-12-31", revenue_growth=0.0533, margin_change=0.010,
                                  basis="FY2026 已结束（2026-12-31）但年报尚未申报，按 2026-10-28 业绩稿指引滚动：营收 151-153 亿美元取中值 152 亿（+5.33%），调整后营业利润约 24 亿美元对应 15.8%，较 FY2025 GAAP 的 14.78% 高 1.0 个百分点，差额正是 UpLift 重组与转型费用（FY2025 合计 199 百万美元）的消失"),
                terminal=dict(type="perpetuity", growth_rate=tg, incremental_return=troi,
                              basis=f"永续增长 {tg*100:.1f}%，稳态增量回报 {troi*100:.0f}%（{'高于' if troi > disc else '低于'}资金成本）"),
                forecast=rows)


PACK["operating_model"] = dict(
  version=1, regulated=False,
  revenue_id="F-FY2025-REV", profit_id="F-FY2025-OP",
  timing_basis="日历年财年。基期为 FY2025（2025-12-31），FY2026 已结束但年报未申报，按业绩稿指引滚动为过渡年度（收入增长 5.3%、利润率 +1.0pp）；此后 FY2027-FY2036 逐年预测，首个预测财年剩余 99.45%，现金流按年末折现",
  bridge_basis="企业价值加回 2026-09-30 现金 8.66 亿美元，扣减短期借款及一年内到期长债 12.24 亿、长期债务 70.51 亿与可赎回非控制性权益 1.06 亿美元；经营租赁负债不单列扣减（租金已计入营业成本），递延所得税净负债不单独调整，已通过 24% 的实际税率体现",
  bridge=[dict(fact_id="F-Q3-26-CASH", name="现金及现金等价物", kind="non_operating", basis="2026-09-30 现金 8.66 亿美元，另有受限现金 0.12 亿不计入"),
          dict(fact_id="F-Q3-26-STDEBT", name="短期借款及一年内到期长债", kind="debt", basis="2026-09-30 余额 12.24 亿美元"),
          dict(fact_id="F-Q3-26-LTDEBT", name="长期债务", kind="debt", basis="2026-09-30 余额 70.51 亿美元，加权票息低于当期市场利率"),
          dict(fact_id="F-Q3-26-RNCI", name="可赎回非控制性权益", kind="other_claim", basis="可按约定价格赎回的少数股东权益 1.06 亿美元")],
  judgments=[
    dict(id="J1", claim="若中国新梯收入再降两年、服务与改造无法补足，收入增速停在 2% 而营业利润率回落到 14.8%，基准权益价值掉两成",
         basis="2026 前三季新梯收入 37.26 亿美元、分部利润只有 1.20 亿（3.2%），Q3 中国新梯收入 −20% 以上；中国登记电梯 1,231.59 万台、年净增 78 万台，但新增需求已转向存量改造，新梯台量 2025 年全球 −6%、中国 −13%",
         fact_ids=["F-9M26-NE-REV", "F-9M26-NE-OP", "F-IND-CN-STOCK", "F-IND-NE-UNITS"],
         changes=dict(margin_change=[-0.004, -0.003, -0.002, -0.002, -0.002, -0.002, -0.002, -0.002, -0.002, -0.002]),
         period_end="2029-12-31", watch="margin", breach="below", threshold=0.148, review_on="2030-02-15",
         action="按中国新梯实际降幅重算收入路径，并核对服务有机增速是否跌破 4%"),
    dict(id="J2", claim="若 KONE 合并 TKE 后用 7 亿欧元协同打价格战、维保续约率下滑，服务利润率从 23.5% 掉到 21%，基准价值少一成半",
         basis="KONE 以 294 亿欧元企业价值收购 TKE，合并后年销售约 205 亿欧元、为 Otis 的 1.6 倍，协同目标 7 亿欧元/年；新加坡竞争主管机构认定客户可自由切换、独立维保商进入门槛低，说明服务价格可被压",
         fact_ids=["F-PEER-MERGER-EV", "F-PEER-COMBINED-REV", "F-9M26-SV-OP"],
         changes=dict(margin_change=[-0.003, -0.002, -0.002, -0.001, -0.001, -0.001, -0.001, -0.001, -0.001, -0.001]),
         period_end="2029-12-31", watch="profit", breach="below", threshold=2550, review_on="2030-02-15",
         action="按服务分部利润率与续约率调整，核对 Otis 组合规模是否停止增长"),
    dict(id="J3", claim="若关税与钢价把新梯分部利润率压到 0 附近，同时改造需求不及预期，营业利润率只能停在 15.3%",
         basis="新梯分部利润率从 FY2023 的 6.6% 降到 FY2025 的 4.8%、2026 前三季 3.2%，公司把价格与关税逆风列为主因；改造订单 +26% 是唯一缓冲，但改造单价与工期都在被独立服务商争夺",
         fact_ids=["F-FY2023-NE-OP", "F-9M26-NE-OP", "F-IND-MOD-GROWTH"],
         changes=dict(margin_change=[-0.002, -0.001, 0, 0, 0, 0, 0, 0, 0, 0]),
         period_end="2031-12-31", watch="margin", breach="below", threshold=0.156, review_on="2032-02-15",
         action="核对新梯分部利润率与关税成本，若连续两年低于 2% 则把新梯当零利润业务处理"),
  ])

PACK["price_assessment"] = dict(verdict="unattractive",
  reason="基准情景权益价值 264.31 亿美元、每股 69.4 美元，只比 68.74 美元的现价高 1.0%；三情景概率加权后是 67.8 美元，其实就是打了个平手。要求 30% 安全边际，上限只能给到 48.6 美元。反向看，市场用现价隐含的悲观情景概率约 27%，而我按中国新梯下滑与 KONE 合并后的竞价压力给到 30%，两者差距不足以构成定价错误。价格上找不到折价，治理上又有六年 61 笔卖出、零买入的内部人行为，两头都不支持买入")

PACK["valuation"] = dict(
  ticker="OTIS", exchange="NYSE", security_class="Common Stock, par value $0.01", currency="USD", unit="USD_million",
  as_of_date=AS_OF, method="fcff", benchmark_scenario="base", required_discount=0.30,
  margin_basis="以基准情景权益价值为锚，要求 30% 折价覆盖四项未定：①中国新梯收入何时止跌（2023-2025 已从 24.44 亿降到 16.50 亿美元）；②KONE 与 TK Elevator 合并后（年销售约 205 亿欧元）对服务价格的挤压；③服务分部利润率能否守住 23% 以上（2026 前三季已从 25.0% 降到 23.5%）；④六年 61 笔卖出、零买入的内部人行为所反映的治理折价",
  scenarios={
    "bear": scenario("中国新梯继续下滑、KONE 合并后压价、关税不退：收入量增 0.6%、价增 1.2%，营业利润率从 15.8% 缓降到 14.8%，资本开支维持收入 1.15%",
                     0.30, 0.087, [-0.002, -0.002, -0.002, -0.002, -0.002, 0, 0, 0, 0, 0], (0.006, 0.008), (0.012, 0.014), 0.0118, 0.012, 0.02, 0.25, 0.02, 0.10),
    "base": scenario("服务与改造抵掉中国新梯的下滑：2027 年量增 1.5%、价增 3.0%，其后量价合计从 4.5% 降到 2.8%；营业利润率从 15.8% 缓升到 16.9%",
                     0.50, 0.080, [0.0025, 0.0025, 0.002, 0.002, 0.001, 0.001, 0, 0, 0, 0], (0.015, 0.010), (0.030, 0.018), 0.0115, 0.012, 0.0, 0.24, 0.025, 0.15),
    "bull": scenario("中国新梯止跌、改造与服务提价超预期：量增 2.0%、价增 3.2%，营业利润率推到 17.5%，接近 2025 年调整后水平之上",
                     0.20, 0.073, [0.004, 0.004, 0.003, 0.003, 0.002, 0.002, 0.001, 0.001, 0, 0], (0.020, 0.014), (0.032, 0.020), 0.0105, 0.012, -0.01, 0.235, 0.03, 0.20),
  })

DISC_MAP = {"2021-12-31": "2022-02-04", "2022-12-31": "2023-02-03", "2023-12-31": "2024-02-02",
            "2024-12-31": "2025-02-04", "2025-12-31": "2026-02-05", "2025-09-30": "2025-10-29"}
for f in FACTS:
    if f.get("disclosed_at") == f.get("data_date") and f["data_date"] in DISC_MAP:
        f["disclosed_at"] = DISC_MAP[f["data_date"]]

json.dump(PACK, open(BASE / "facts.json", "w"), ensure_ascii=False, indent=1)
print("facts:", len(FACTS), "insiders:", len(INS), "sources:", len(S))
print("sales", INS_SUM["open_market_sales_count"], INS_SUM["open_market_sales_usd_million"])
