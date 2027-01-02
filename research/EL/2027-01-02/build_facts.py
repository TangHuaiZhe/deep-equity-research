#!/usr/bin/env python3
"""构建 The Estée Lauder Companies（EL）事实包。数字取自 SEC 原始披露、公司业绩稿与已核实来源。"""
import json
from pathlib import Path

BASE = Path(__file__).parent
RAW = BASE / "raw"
AS_OF = "2027-01-02"
M = 1_000_000.0

S = {
 "SRC-10K26": dict(type="company_filing", name="10-K（FY2026）", title="The Estée Lauder Companies Inc. Form 10-K, fiscal year ended June 30, 2026",
   url="https://www.sec.gov/Archives/edgar/data/1001250/000100125026000041/el-20260630.htm",
   queried_at="2027-01-02T08:10:00+08:00", published_at="2026-08-19", period="FY2026",
   locator="Consolidated Statements of Earnings / Balance Sheets / Cash Flows；MD&A；Note 2 Restructuring；Note 9 Goodwill and Other Intangible Assets；Segment and Geographic Data",
   coverage=["revenue","gross_profit","operating_profit","net_profit_parent","eps","cfo","cfi","cff","capex","depreciation_amortization","total_assets","total_liabilities","equity","cash","interest_bearing_debt","goodwill","intangibles","inventory","receivables","segment","geography","restructuring","impairment","employees","rnd","dividends","buyback","tax","interest_expense"],
   notes="三期对比列（FY2026/FY2025/FY2024）；资产负债表两期列（FY2026/FY2025）。调整后口径见 Non-GAAP 对账表：FY2026 调整后营业利润 1,687（报表 780＋重组 823＋证券集体诉讼和解 84），调整后 EPS 2.51。"),
 "SRC-10K25": dict(type="company_filing", name="10-K（FY2025）", title="The Estée Lauder Companies Inc. Form 10-K, fiscal year ended June 30, 2025",
   url="https://www.sec.gov/Archives/edgar/data/1001250/000100125025000099/el-20250630.htm",
   queried_at="2027-01-02T08:16:00+08:00", published_at="2025-08-21", period="FY2025",
   locator="Consolidated Statements of Earnings（FY2025/FY2024/FY2023）；Note 9 Goodwill and Other Intangible Assets；Non-GAAP reconciliation",
   coverage=["revenue","gross_profit","operating_profit","net_profit_parent","eps","cfo","capex","impairment","restructuring","adjusted_operating_profit","adjusted_eps","segment"],
   notes="FY2025 GAAP 营业利润 −785，主因其他无形资产减值 1,273 与商誉减值 13（合计 1,286 非现金）；剔除减值、重组 481 等项目后调整后营业利润 1,146（8.0%）、调整后 EPS 1.51。"),
 "SRC-10K24": dict(type="company_filing", name="10-K（FY2024）", title="The Estée Lauder Companies Inc. Form 10-K, fiscal year ended June 30, 2024",
   url="https://www.sec.gov/Archives/edgar/data/1001250/000100125024000116/el-20240630.htm",
   queried_at="2027-01-02T08:22:00+08:00", published_at="2024-08-20", period="FY2024",
   locator="Consolidated Statements of Earnings（FY2024/FY2023/FY2022）；Balance Sheets；Cash Flows",
   coverage=["revenue","gross_profit","operating_profit","net_profit_parent","eps","cfo","cfi","cff","capex","total_assets","equity","cash","interest_bearing_debt","dividends","buyback","segment"],
   notes="FY2022-FY2024 三列损益与现金流；FY2024 商誉减值 291、其他无形资产减值 180。"),
 "SRC-10K22": dict(type="company_filing", name="10-K（FY2022）", title="The Estée Lauder Companies Inc. Form 10-K, fiscal year ended June 30, 2022",
   url="https://www.sec.gov/Archives/edgar/data/1001250/000100125022000122/el-20220630.htm",
   queried_at="2027-01-02T08:28:00+08:00", published_at="2022-08-24", period="FY2022",
   locator="Consolidated Balance Sheets（FY2022/FY2021）；Statements of Earnings（FY2022）",
   coverage=["revenue","gross_profit","operating_profit","net_profit_parent","eps","cfo","capex","total_assets","equity","cash","interest_bearing_debt"],
   notes="FY2022 为疫情后高点：营收 17,737、GAAP 营业利润 3,170（17.9%）、归母 2,390、EPS 6.55、CFO 3,040、capex 1,040；现金 3,957、债务 5,412、总资产 20,910、权益 5,590、可赎回非控制性权益 842。"),
 "SRC-10Q1Q27": dict(type="company_filing", name="10-Q（FY2027 Q1）", title="The Estée Lauder Companies Inc. Form 10-Q, quarter ended September 30, 2026",
   url="https://www.sec.gov/Archives/edgar/data/1001250/000100125026000060/el-20260930.htm",
   queried_at="2027-01-02T08:34:00+08:00", published_at="2026-11-02", period="FY2027Q1",
   locator="Condensed Consolidated Balance Sheets；Condensed Consolidated Statements of Cash Flows；Cover page（shares outstanding）",
   coverage=["cash","interest_bearing_debt","total_assets","total_liabilities","equity","receivables","inventory","shares_outstanding","cfo","capex","dividends","revenue","gross_profit","operating_profit","net_profit_parent","eps"],
   notes="2026-09-30：现金 3,198、债务 7,251（流动 503＋长期 6,748）、总资产 19,963、总负债 15,925、权益 4,038；流通股 Class A 247,823,116＋Class B 114,507,344＝362,330,460 股（2026-10-26）。Q1 CFO −166、capex 69、股息支付 126。"),
 "SRC-PRQ1FY27": dict(type="company_filing", name="FY2027 Q1 业绩稿（8-K Exhibit 99.1）", title="The Estée Lauder Companies reports fiscal 2027 first quarter results",
   url="https://www.sec.gov/Archives/edgar/data/1001250/000100125026000057/fy2027q1exhibit991.htm",
   queried_at="2027-01-02T08:40:00+08:00", published_at="2026-11-02", period="FY2027Q1",
   locator="Q1 摘要；按产品类别/地区分部表；FY2027 全年展望；Non-GAAP reconciliation",
   coverage=["revenue","organic_sales","gross_profit","gross_margin","operating_profit","adjusted_operating_profit","net_profit_parent","eps","adjusted_eps","segment","geography","guidance","dividend","cfo","capex","restructuring"],
   notes="Q1 营收 3,715（+6.7%，有机 +6%）、毛利率 75.7%（+230bp）、GAAP 营业利润 408（11.0%）、调整后 449（12.1%）、EPS 0.64（调整后 0.72）。FY2027 指引上调：有机营收 +4%-5.5%、报表 +5%-6.5%、调整后营业利润率 12.9%-13.7%、调整后 EPS 3.20-3.45、CFO 14-15 亿美元、capex 约销售 4%；季度股息 0.35 美元。"),
 "SRC-PRQ4FY26": dict(type="company_filing", name="FY2026 Q4 业绩稿（8-K Exhibit 99.1）", title="The Estée Lauder Companies reports fiscal 2026 fourth quarter and full year results",
   url="https://www.sec.gov/Archives/edgar/data/1001250/000100125026000038/elq4fy2026exhibit991.htm",
   queried_at="2027-01-02T08:46:00+08:00", published_at="2026-08-19", period="FY2026",
   locator="全年摘要；分部表；Non-GAAP reconciliation；PRGP 进展",
   coverage=["revenue","organic_sales","gross_margin","operating_profit","adjusted_operating_profit","eps","adjusted_eps","segment","geography","guidance","restructuring"],
   notes="FY2026 营收 15,049（+5%，有机 +3%）、毛利率 75.5%、调整后营业利润率 11.2%、调整后 EPS 2.51；中国内地销售 3,058、亚太营业利润 823。"),
 "SRC-DEF14A26": dict(type="company_filing", name="委托书（2026 年会）", title="The Estée Lauder Companies Inc. DEF 14A（2026 年年会，2026-11-17）",
   url="https://www.sec.gov/Archives/edgar/data/1001250/000110465926112176/tm2623505-1_def14a.htm",
   queried_at="2027-01-02T08:52:00+08:00", published_at="2026-09-30", period="FY2026",
   locator="Beneficial Ownership；Stockholder Agreement；Summary Compensation Table；CEO Pay Ratio；Director Elections；Certain Relationships and Related Transactions",
   coverage=["ownership","governance","compensation","board","related_party","employees","voting_rights"],
   notes="Lauder 家族及关联方合计约 82% 投票权；Class B 每股 10 票、占流通股 31.6%；董事会 14 人（9 位独立、4 位家族非独立、1 位管理层），Chair 为 William P. Lauder，首席独立董事 Zannino；BlackRock 18,586,595 股 Class A、Vanguard 12,416,128 股；CEO 薪酬比 601:1、中位员工 34,255 美元；员工约 53,600 人（2026-04-01），约 75% 在美国以外。"),
 "SRC-8K0908": dict(type="company_filing", name="8-K（2026-09-08）", title="The Estée Lauder Companies Inc. Form 8-K, September 8, 2026",
   url="https://www.sec.gov/Archives/edgar/data/1001250/000100125026000045/el-20260908.htm",
   queried_at="2027-01-02T08:56:00+08:00", published_at="2026-09-08", period="FY2027",
   locator="Item 5.02；董事提名",
   coverage=["board","governance"],
   notes="提名 Jean-Frédéric Dufour（Rolex 首席执行官）与 Matthew E. Rubel 为 Class III 董事候选人。"),
 "SRC-8K1120": dict(type="company_filing", name="8-K（2026-11-20）", title="The Estée Lauder Companies Inc. Form 8-K, November 20, 2026",
   url="https://www.sec.gov/Archives/edgar/data/1001250/000100125026000066/el-20261120.htm",
   queried_at="2027-01-02T08:58:00+08:00", published_at="2026-11-20", period="FY2027",
   locator="Item 5.02；年会投票结果",
   coverage=["board","governance"],
   notes="2026-11-17 年会：董事得票 12.6-13.4 亿赞成；Jane Lauder 反对票 8,008 万为最高。"),
 "SRC-FORM4": dict(type="company_filing", name="Form 4 全量", title="SEC EDGAR Form 4 filings, CIK 0001001250（2021-01-01 至 2026-12-31）",
   url="https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001001250&type=4",
   queried_at="2027-01-02T09:20:00+08:00", published_at=None, period="2021-01-01 至 2026-12-31",
   locator="693 份申报，685 份原始 XML 逐份解析（8 份 EDGAR 索引取不到）",
   coverage=["insider_transactions"],
   insider_directions=["increase","decrease"],
   notes="589 行非衍生品交易：S 225、M 151、F 105、G 47、A 30、P 22、C 9。窗口内主动卖出 225 笔约 36.52 亿美元，公开市场买入 22 笔约 3,390 万美元；控制层（Lauder 家族及信托）只有卖出、无买入。"),
 "SRC-WIND-FA": dict(type="financial_skill", name="Wind 财务数据（securities_get_financials）", title="EL.N FY2023-FY2026 年报与 FY2027Q1 财务表",
   url=None, queried_at="2027-01-02T09:34:00+08:00", published_at=None, period="FY2023-FY2026/FY2027Q1",
   locator="windCode=EL.N，单位百万美元，币种 USD",
   coverage=["TotalOperatReve","TotalOperatReveGrowRate","OperatProfit","PretaxProfit","NetProfit","Ebit","Ebitda","TotalAssets","TotalLiabilities","ParentCompanyShareholderEquity","TotalShareholdersEquity","CashFlowOperActivities","NetCashFlowsInvActivities","CashFlowFinancing","CapitalExpenditure","GrossMargin","SalesNetProfitRate","RoeDilution","DebtToAssets","AssetTurnover","CurrentRatio"],
   notes="Wind 口径 FY2023-FY2026 四列＋FY2027Q1；其营业利润（1,771/1,563/1,141/1,593）为剔除重组与减值的调整口径，与 10-K GAAP（1,509/970/−785/780）不同，事实包两处均以 10-K 为准，Wind 口径仅作对照；Wind 资本性支出 FY2023 3,289 含并购与投资，capex 一律用 10-K 口径。"),
 "SRC-WIND-PR": dict(type="market_data_skill", name="Wind 行情（securities_get_price）", title="EL.N 2026-12-31 收盘价与区间涨跌",
   url=None, queried_at="2027-01-02T09:40:00+08:00", published_at="2026-12-31", period="2026-12-31",
   locator="收盘 100.79 美元；前收 101.13；20 日 −14.38%、120 日 +25.01%、250 日 −4.31%",
   coverage=["price","return"],
   notes="2026 年最后一个交易日；自 2025 年低点反弹后 20 日回撤 14.4%。"),
 "SRC-WIND-EE": dict(type="market_data_skill", name="Wind 一致预期（stock_get_company_earnings_estimate）", title="EL.N 机构一致预期与评级",
   url=None, queried_at="2027-01-02T09:44:00+08:00", published_at="2026-12-31", period="FY2027E-FY2029E",
   locator="23 家机构；一致评级「增持」；目标价 117.89 美元（较 100.79 高 16.97%）；FY2027E 营收 15,848.09、EPS 2.83；FY2028E 16,547.29、EPS 3.78；FY2029E 17,248.98、EPS 4.24",
   coverage=["consensus_rating","target_price","eps_estimate","revenue_estimate","net_profit_estimate"],
   notes="Wind 聚合 23 家；其 FY2027E EPS 2.83 为 GAAP 口径，低于公司调整后指引 3.20-3.45。"),
 "SRC-FRED": dict(type="macro", name="美国 10 年期国债收益率", title="10-Year Treasury Constant Maturity Rate（DGS10）",
   url="https://fred.stlouisfed.org/series/DGS10",
   queried_at="2027-01-02T09:50:00+08:00", published_at="2026-12-30", period="2026-12-30",
   locator="DGS10 = 5.06%（2026-12-29 为 5.07%）",
   coverage=["risk_free_rate"],
   notes="折现率机会成本下限取美国 10 年期，2026-12-31 值尚未发布。"),
 "SRC-IND-MCKINSEY": dict(type="industry", name="全球美妆市场（McKinsey State of Beauty）", title="State of Beauty 2026：全球美妆市场规模与增速",
   url="https://www.mckinsey.com/industries/consumer-packaged-goods/our-insights/state-of-beauty",
   queried_at="2027-01-02T10:02:00+08:00", published_at="2026-11-20", period="2023-2030",
   locator="2023 年全球美妆 4,460 亿美元；2026 版预计年增 5%、2030 年达 5,900 亿美元；2022-2024 年均约 7%（含涨价）",
   coverage=["market_size","growth"],
   notes="目标年份从 2028 推迟到 2030，隐含增速由约 6% 下调至 5%。"),
 "SRC-IND-PRESTIGE": dict(type="industry", name="高端美妆市场（Dataintelo）", title="Prestige Beauty Market Size, Share and Forecast 2025-2034",
   url="https://dataintelo.com/report/prestige-beauty-market",
   queried_at="2027-01-02T10:06:00+08:00", published_at="2026-10-15", period="2025-2034",
   locator="2025 年品牌方净销售 882 亿美元，2034 年 1,310.7 亿，CAGR 4.5%；亚太占 33.0%、年增 4.8%；中东非最快 6.5%",
   coverage=["market_size","growth","regional_mix"],
   notes="高端（prestige）口径与 EL 的价格带最接近，是估算 EL 份额的分母。"),
 "SRC-IND-KEARNEY": dict(type="industry", name="美妆市场展望（Kearney 2027 beauty outlook）", title="2027 Beauty Outlook",
   url="https://media.ffycdn.net/us/kearney/9kcqux491acGfdcCyqk3.pdf?download=1&filename=2027-beauty-outlook-PDF.pdf",
   queried_at="2027-01-02T10:10:00+08:00", published_at="2026-12-10", period="2025-2030",
   locator="2025 年美妆产品 4,290 亿美元、五年 CAGR +6%；北美 970 亿、欧洲 1,110 亿、亚太 1,450 亿、拉美 510 亿、中东非 250 亿",
   coverage=["market_size","growth","regional_mix"],
   notes="与 McKinsey 5% 的口径差 1 个百分点，报告按区间处理而不是取单值。"),
 "SRC-PEER-LOREAL": dict(type="company_filing", name="L'Oréal 2025 年度业绩", title="L'Oréal 2025 Annual Results",
   url="https://www.loreal-finance.com/eng/press-release/2025-annual-results",
   queried_at="2027-01-02T10:16:00+08:00", published_at="2026-02-06", period="FY2025",
   locator="集团销售 440.52 亿欧元（报表 +1.3%、同店 +4.0%）；L'Oréal Luxe 155.95 亿欧元（同店 +2.8%、报表 0.0%）；毛利率 74.3%；研发占销售 3.1%",
   coverage=["revenue","segment","growth","margin","rnd"],
   notes="L'Oréal Luxe 是高端美妆最大的单一事业部，规模约为 EL 全公司的 1.15 倍（按 1.16 美元/欧元折算约 181 亿美元）。"),
 "SRC-IND-HAINAN": dict(type="industry", name="海南离岛免税（封关首年）", title="Hainan duty-free sales in the first year after island-wide customs closure",
   url="https://chinamarketbrief.com/en/insight/hainan-fengguan-one-year-offshore-duty-free-2026/",
   queried_at="2027-01-02T10:22:00+08:00", published_at="2026-12-18", period="2026",
   locator="2026 年海南离岛免税销售 315.9 亿元人民币、同比 +9.9%；件数 +2.4%、件单价 +13.8%",
   coverage=["market_size","growth"],
   notes="封关首年重回增长，但靠件单价而非件数，说明客流尚未恢复。"),
 "SRC-IND-NMPA": dict(type="regulator", name="海南化妆品备案试点（海南省政府）", title="国家药监局同意海南自 2027-01-01 起开展优化离岛免税进口化妆品注册备案试点",
   url="https://www.hainan.gov.cn/hainan/zxxx/202612/75bd9640c85b414a81d3373ac9000149.shtml",
   queried_at="2027-01-02T10:26:00+08:00", published_at="2026-11-30", period="2027-2029",
   locator="两年试点：自贸港内销售的离岛免税进口化妆品可不再提供原产国（地区）已上市销售证明",
   coverage=["regulation","travel_retail"],
   notes="对新品上架速度是实质放松，缩短 EL 等外资品牌把全球新品引入海南的周期。"),
 "SRC-IND-LOREAL-TR": dict(type="industry", name="L'Oréal 谈北亚旅游零售", title="North Asia travel retail remains challenging as L'Oréal reveals year of outperformance",
   url="https://moodiedavittreport.com/north-asia-travel-retail-remains-challenging-as-loreal-reveals-year-of-outperformance-in-improving-global-beauty-market/",
   queried_at="2027-01-02T10:30:00+08:00", published_at="2026-02-10", period="FY2025",
   locator="亚洲旅游零售占 L'Oréal 销售已降到 4% 以下（三年前 >6%）；海南约占旅游零售生态 20%；中国旅游零售 Q4 受 Sunrise app 停用与机场运营商变更扰动",
   coverage=["travel_retail","channel"],
   notes="同业口径印证：旅游零售的系统性收缩不是 EL 独有，但海南仍是价格与库存的泄压口。"),
 "SRC-IND-SHISEIDO": dict(type="industry", name="资生堂中国与旅游零售 Q3", title="Key China and travel retail divisions' performance picks up in Q3 for Shiseido",
   url="https://moodiedavittreport.com/key-china-travel-retail-divisions-performance-picks-up-in-q3-for-shiseido/",
   queried_at="2027-01-02T10:34:00+08:00", published_at="2026-11-12", period="2026Q3",
   locator="资生堂中国与旅游零售 Q3 转正，海南消费者购买持续增长",
   coverage=["travel_retail","growth"],
   notes="第二家同业确认中国/旅游零售在 2026 下半年触底回升。"),
}

def F(fid, name, metric, value, period, period_type, source_ids, unit="USD_million",
      status="reported", category="financial", data_date=None, disclosed_at=None,
      source_field=None, notes=None, label=None, confidence="high", **extra):
    dd = data_date or _date(period, period_type)
    fact = dict(id=fid, name=name, label=label or name, metric=metric, value=value, unit=unit,
                period=period, period_type=period_type, status=status, category=category,
                confidence=confidence, source_ids=source_ids, data_date=dd,
                disclosed_at=disclosed_at or _disc(period, period_type) or dd)
    if source_field:
        fact["source_field"] = source_field
    if notes:
        fact["notes"] = notes
    fact.update(extra)
    return fact


def _date(period, period_type):
    if period_type == "FY":
        year = period[2:] if period.startswith("FY") else period
        return f"{year}-06-30"
    if period_type in ("Q1", "Q2", "Q3", "Q4"):
        digits = "".join(ch for ch in period if ch.isdigit())
        fy = int(digits[:4])
        ends = {"Q1": f"{fy-1}-09-30", "Q2": f"{fy-1}-12-31", "Q3": f"{fy}-03-31", "Q4": f"{fy}-06-30"}
        return ends[period_type]
    return None


def _disc(period, period_type):
    if period_type == "FY":
        return {"FY2022": "2022-08-24", "FY2023": "2023-08-18", "FY2024": "2024-08-20",
                "FY2025": "2025-08-21", "FY2026": "2026-08-19"}.get(period)
    if period_type == "Q1":
        return "2026-11-02"
    return None


W = ["SRC-WIND-FA"]
K = ["SRC-10K26"]

facts = [
 # ---- 趋势：FY2023-FY2026（Wind 覆盖，财务口径校验用）----
 F("F-FY2023-REV", "FY2023 总营业收入", "revenue", 15910, "FY2023", "FY", W, source_field="TotalOperatReve"),
 F("F-FY2024-REV", "FY2024 总营业收入", "revenue", 15608, "FY2024", "FY", W, source_field="TotalOperatReve"),
 F("F-FY2025-REV", "FY2025 总营业收入", "revenue", 14326, "FY2025", "FY", W, source_field="TotalOperatReve"),
 F("F-FY2026-REV", "FY2026 总营业收入", "revenue", 15049, "FY2026", "FY", W, source_field="TotalOperatReve"),
 F("F-FY2023-GM", "FY2023 销售毛利率", "gross_margin", 0.7131, "FY2023", "FY", W, unit="ratio", source_field="GrossMargin"),
 F("F-FY2024-GM", "FY2024 销售毛利率", "gross_margin", 0.7166, "FY2024", "FY", W, unit="ratio", source_field="GrossMargin"),
 F("F-FY2025-GM", "FY2025 销售毛利率", "gross_margin", 0.7397, "FY2025", "FY", W, unit="ratio", source_field="GrossMargin"),
 F("F-FY2026-GM", "FY2026 销售毛利率", "gross_margin", 0.7550, "FY2026", "FY", W, unit="ratio", source_field="GrossMargin"),
 F("F-FY2023-NM", "FY2023 销售净利率", "net_margin", 0.0635, "FY2023", "FY", W, unit="ratio", source_field="SalesNetProfitRate"),
 F("F-FY2024-NM", "FY2024 销售净利率", "net_margin", 0.0262, "FY2024", "FY", W, unit="ratio", source_field="SalesNetProfitRate"),
 F("F-FY2025-NM", "FY2025 销售净利率", "net_margin", -0.0791, "FY2025", "FY", W, unit="ratio", source_field="SalesNetProfitRate"),
 F("F-FY2026-NM", "FY2026 销售净利率", "net_margin", 0.0121, "FY2026", "FY", W, unit="ratio", source_field="SalesNetProfitRate"),
 F("F-FY2023-ROE", "FY2023 摊薄 ROE", "roe", 0.1801, "FY2023", "FY", W, unit="ratio", source_field="RoeDilution"),
 F("F-FY2024-ROE", "FY2024 摊薄 ROE", "roe", 0.0734, "FY2024", "FY", W, unit="ratio", source_field="RoeDilution"),
 F("F-FY2025-ROE", "FY2025 摊薄 ROE", "roe", -0.2931, "FY2025", "FY", W, unit="ratio", source_field="RoeDilution"),
 F("F-FY2026-ROE", "FY2026 摊薄 ROE", "roe", 0.0478, "FY2026", "FY", W, unit="ratio", source_field="RoeDilution"),
 F("F-FY2023-DAR", "FY2023 资产负债率", "debt_to_assets", 0.7259, "FY2023", "FY", W, unit="ratio", source_field="DebtToAssets"),
 F("F-FY2024-DAR", "FY2024 资产负债率", "debt_to_assets", 0.7549, "FY2024", "FY", W, unit="ratio", source_field="DebtToAssets"),
 F("F-FY2025-DAR", "FY2025 资产负债率", "debt_to_assets", 0.8057, "FY2025", "FY", W, unit="ratio", source_field="DebtToAssets"),
 F("F-FY2026-DAR", "FY2026 资产负债率", "debt_to_assets", 0.8074, "FY2026", "FY", W, unit="ratio", source_field="DebtToAssets"),
 F("F-FY2023-CFO", "FY2023 经营活动现金流", "cfo", 1731, "FY2023", "FY", W, source_field="CashFlowOperActivities"),
 F("F-FY2024-CFO", "FY2024 经营活动现金流", "cfo", 2360, "FY2024", "FY", W, source_field="CashFlowOperActivities"),
 F("F-FY2025-CFO", "FY2025 经营活动现金流", "cfo", 1272, "FY2025", "FY", W, source_field="CashFlowOperActivities"),
 F("F-FY2026-CFO", "FY2026 经营活动现金流", "cfo", 1773, "FY2026", "FY", W, source_field="CashFlowOperActivities"),
 F("F-FY2023-CFI", "FY2023 投资活动现金流", "cfi", -3217, "FY2023", "FY", W, source_field="NetCashFlowsInvActivities"),
 F("F-FY2024-CFI", "FY2024 投资活动现金流", "cfi", -960, "FY2024", "FY", W, source_field="NetCashFlowsInvActivities"),
 F("F-FY2025-CFI", "FY2025 投资活动现金流", "cfi", -623, "FY2025", "FY", W, source_field="NetCashFlowsInvActivities"),
 F("F-FY2026-CFI", "FY2026 投资活动现金流", "cfi", -489, "FY2026", "FY", W, source_field="NetCashFlowsInvActivities"),
 F("F-FY2023-CFF", "FY2023 筹资活动现金流", "cff", 1590, "FY2023", "FY", W, source_field="CashFlowFinancing"),
 F("F-FY2024-CFF", "FY2024 筹资活动现金流", "cff", -2035, "FY2024", "FY", W, source_field="CashFlowFinancing"),
 F("F-FY2025-CFF", "FY2025 筹资活动现金流", "cff", -1144, "FY2025", "FY", W, source_field="CashFlowFinancing"),
 F("F-FY2026-CFF", "FY2026 筹资活动现金流", "cff", -712, "FY2026", "FY", W, source_field="CashFlowFinancing"),
 F("F-FY2023-ANP", "FY2023 调整后归母净利润", "adjusted_net_profit", None, "FY2023", "FY", W, status="not_applicable",
   notes="美股不披露「扣非归母净利润」口径，公司只披露调整后摊薄 EPS 与调整后营业利润，该字段不适用。"),
 F("F-FY2024-ANP", "FY2024 调整后归母净利润", "adjusted_net_profit", None, "FY2024", "FY", W, status="not_applicable",
   notes="同上，改用调整后营业利润与调整后 EPS 记录。"),
 F("F-FY2025-ANP", "FY2025 调整后归母净利润", "adjusted_net_profit", None, "FY2025", "FY", W, status="not_applicable",
   notes="同上。"),
 F("F-FY2026-ANP", "FY2026 调整后归母净利润", "adjusted_net_profit", None, "FY2026", "FY", W, status="not_applicable",
   notes="同上。"),

 # ---- FY2026 明细（10-K）----
 F("F-FY2026-GP", "FY2026 毛利", "gross_profit", 11362, "FY2026", "FY", K),
 F("F-FY2026-OP", "FY2026 GAAP 营业利润", "operating_profit", 780, "FY2026", "FY", K,
   notes="含重组及其他费用 823、证券集体诉讼和解 84；营业利润率 5.2%。"),
 F("F-FY2026-ADJOP", "FY2026 调整后营业利润", "adjusted_operating_profit", 1687, "FY2026", "FY", K,
   notes="公司 Non-GAAP：报表 780＋重组 823＋和解 84；利润率 11.2%，FY2025 为 8.0%。"),
 F("F-FY2026-NET", "FY2026 归母净利润", "net_profit_parent", 182, "FY2026", "FY", K),
 F("F-FY2026-EPS", "FY2026 摊薄 EPS", "eps", 0.50, "FY2026", "FY", K, unit="USD_per_share"),
 F("F-FY2026-EPS-ADJ", "FY2026 调整后摊薄 EPS", "adjusted_eps", 2.51, "FY2026", "FY", K, unit="USD_per_share"),
 F("F-FY2026-CAPEX", "FY2026 资本性支出", "capex", 457, "FY2026", "FY", K),
 F("F-FY2026-DEP", "FY2026 折旧与摊销", "depreciation_amortization", 796, "FY2026", "FY", K),
 F("F-FY2026-TA", "FY2026 总资产", "total_assets", 19762, "FY2026", "FY", K),
 F("F-FY2026-TL", "FY2026 总负债", "total_liabilities", 15956, "FY2026", "FY", K),
 F("F-FY2026-EQ", "FY2026 归母权益", "equity_parent", 3806, "FY2026", "FY", K,
   notes="可赎回非控制性权益已降至可忽略，权益合计与归母权益同为 3,806。"),
 F("F-FY2026-EQT", "FY2026 权益合计", "equity_total", 3806, "FY2026", "FY", K),
 F("F-FY2026-CASH", "FY2026 现金及现金等价物", "cash", 3498, "FY2026", "FY", K),
 F("F-FY2026-DEBT", "FY2026 有息债务", "interest_bearing_debt", 7306, "FY2026", "FY", K,
   notes="流动 503＋长期 6,803。"),
 F("F-FY2026-GW", "FY2026 商誉", "goodwill", 2107, "FY2026", "FY", K),
 F("F-FY2026-INTANG", "FY2026 其他无形资产", "intangibles", 3579, "FY2026", "FY", K),
 F("F-FY2026-INV", "FY2026 存货", "inventory", 1999, "FY2026", "FY", K),
 F("F-FY2026-AR", "FY2026 应收账款", "receivables", 1518, "FY2026", "FY", K),
 F("F-FY2026-RESTR", "FY2026 重组及其他费用", "restructuring", 823, "FY2026", "FY", K,
   notes="FY2024 122、FY2025 481。PRGP 累计批准费用 1,748（税前），净减员约 10,000 人。"),
 F("F-FY2026-SETTLE", "FY2026 证券集体诉讼和解费用", "litigation_settlement", 84, "FY2026", "FY", K),
 F("F-FY2026-RND", "FY2026 研发费用", "rnd", 278, "FY2026", "FY", K, notes="FY2025 316、FY2024 360，研发人员约 1,000 人。"),
 F("F-FY2026-PRETAX", "FY2026 税前利润", "pretax_profit", 517, "FY2026", "FY", W, source_field="PretaxProfit"),
 F("F-FY2026-TAX", "FY2026 所得税费用", "income_tax_expense", 335, "FY2026", "FY", K,
   notes="有效税率 64.8%，因低税前利润叠加境外税基与估值备抵，不代表常态。"),
 F("F-FY2026-INT", "FY2026 利息费用", "interest_expense", 334, "FY2026", "FY", K),
 F("F-FY2026-DIV", "FY2026 支付股息", "dividends_paid", 508, "FY2026", "FY", K),
 F("F-FY2026-BUYBACK", "FY2026 回购支出", "buyback", 70, "FY2026", "FY", K,
   notes="FY2025 35、FY2024 35；FY2022 曾回购 2,309。"),
 F("F-FY2026-DPS", "FY2026 每股股息", "dps", 1.40, "FY2026", "FY", K, unit="USD_per_share",
   notes="FY2024 2.64、FY2025 1.71；2025 年 10 月削减至年化 1.40。"),

 # ---- FY2025 / FY2024 / FY2023 关键项 ----
 F("F-FY2025-OP", "FY2025 GAAP 营业利润", "operating_profit", -785, "FY2025", "FY", ["SRC-10K25"],
   notes="含其他无形资产减值 1,273、商誉减值 13、重组 481。"),
 F("F-FY2025-ADJOP", "FY2025 调整后营业利润", "adjusted_operating_profit", 1146, "FY2025", "FY", ["SRC-10K25"]),
 F("F-FY2025-IMP", "FY2025 商誉与其他无形资产减值", "impairment", 1286, "FY2025", "FY", ["SRC-10K25"],
   notes="无形资产 1,273＋商誉 13，全部为非现金。"),
 F("F-FY2025-GP", "FY2025 毛利", "gross_profit", 10597, "FY2025", "FY", ["SRC-10K25"]),
 F("F-FY2025-EPS", "FY2025 摊薄 EPS", "eps", -3.15, "FY2025", "FY", ["SRC-10K25"], unit="USD_per_share"),
 F("F-FY2024-OP", "FY2024 GAAP 营业利润", "operating_profit", 970, "FY2024", "FY", ["SRC-10K24"]),
 F("F-FY2024-IMP", "FY2024 商誉与其他无形资产减值", "impairment", 471, "FY2024", "FY", ["SRC-10K24"],
   notes="商誉 291＋其他无形资产 180。"),
 F("F-FY2024-EPS", "FY2024 摊薄 EPS", "eps", 1.08, "FY2024", "FY", ["SRC-10K24"], unit="USD_per_share"),
 F("F-FY2026-CTX-REV22", "FY2022 营收（参照年）", "revenue_reference", 17737, "FY2022", "FY", ["SRC-10K22"],
   category="context", notes="FY2022 为疫情后最高点，Wind 财务表未覆盖该年趋势字段，仅作参照，不进入五年趋势序列。"),
 F("F-FY2026-CTX-OP22", "FY2022 GAAP 营业利润（参照年）", "operating_profit_reference", 3170, "FY2022", "FY", ["SRC-10K22"], category="context"),
 F("F-FY2026-CTX-EQ22", "FY2022 归母权益（参照年）", "equity_reference", 5590, "FY2022", "FY", ["SRC-10K22"], category="context"),

 # ---- 资本结构逐年（供 ROIC 与桥接复算）----
 F("F-FY2022-EQ", "FY2022 归母权益", "equity_parent", 5590, "FY2022", "FY", ["SRC-10K22"]),
 F("F-FY2022-DEBT", "FY2022 有息债务", "interest_bearing_debt", 5412, "FY2022", "FY", ["SRC-10K22"], notes="流动 268＋长期 5,144。"),
 F("F-FY2022-CASH", "FY2022 现金", "cash", 3957, "FY2022", "FY", ["SRC-10K22"]),
 F("F-FY2023-EQ", "FY2023 归母权益", "equity_parent", 5585, "FY2023", "FY", ["SRC-10K24"]),
 F("F-FY2023-DEBT", "FY2023 有息债务", "interest_bearing_debt", 8114, "FY2023", "FY", ["SRC-10K24"]),
 F("F-FY2023-CASH", "FY2023 现金", "cash", 4029, "FY2023", "FY", ["SRC-10K24"]),
 F("F-FY2024-EQ", "FY2024 归母权益", "equity_parent", 5314, "FY2024", "FY", ["SRC-10K24"]),
 F("F-FY2024-DEBT", "FY2024 有息债务", "interest_bearing_debt", 7771, "FY2024", "FY", ["SRC-10K24"]),
 F("F-FY2024-CASH", "FY2024 现金", "cash", 3395, "FY2024", "FY", ["SRC-10K24"]),
 F("F-FY2025-EQ", "FY2025 归母权益", "equity_parent", 3865, "FY2025", "FY", ["SRC-10K25"]),
 F("F-FY2025-DEBT", "FY2025 有息债务", "interest_bearing_debt", 7317, "FY2025", "FY", ["SRC-10K25"]),
 F("F-FY2025-CASH", "FY2025 现金", "cash", 2921, "FY2025", "FY", ["SRC-10K25"]),
 F("F-FY2023-ADJOP", "FY2023 调整后营业利润", "adjusted_operating_profit", 1771, "FY2023", "FY", ["SRC-WIND-FA"],
   source_field="OperatProfit", notes="Wind 口径为剔除重组与减值的调整营业利润，用于第四、五章对照。"),
 F("F-FY2024-ADJOP", "FY2024 调整后营业利润", "adjusted_operating_profit", 1563, "FY2024", "FY", ["SRC-WIND-FA"],
   source_field="OperatProfit", notes="同上。"),

 # ---- Q1 FY2027 ----
 F("F-Q1-REV", "FY2027Q1 营收", "revenue", 3715, "Q12027", "Q1", ["SRC-PRQ1FY27"],
   notes="同比 +6.7%，有机 +6%。"),
 F("F-Q1-GM", "FY2027Q1 毛利率", "gross_margin", 0.7572, "Q12027", "Q1", ["SRC-WIND-FA"], unit="ratio", source_field="GrossMargin",
   notes="同比 +230bp。"),
 F("F-Q1-OP", "FY2027Q1 GAAP 营业利润", "operating_profit", 408, "Q12027", "Q1", ["SRC-10Q1Q27"]),
 F("F-Q1-ADJOP", "FY2027Q1 调整后营业利润", "adjusted_operating_profit", 449, "Q12027", "Q1", ["SRC-PRQ1FY27"]),
 F("F-Q1-NET", "FY2027Q1 归母净利润", "net_profit_parent", 233, "Q12027", "Q1", ["SRC-WIND-FA"], source_field="NetProfit"),
 F("F-Q1-EPS", "FY2027Q1 摊薄 EPS", "eps", 0.64, "Q12027", "Q1", ["SRC-PRQ1FY27"], unit="USD_per_share"),
 F("F-Q1-EPS-ADJ", "FY2027Q1 调整后摊薄 EPS", "adjusted_eps", 0.72, "Q12027", "Q1", ["SRC-PRQ1FY27"], unit="USD_per_share"),
 F("F-Q1-CASH", "FY2027Q1 现金及现金等价物", "cash", 3198, "Q12027", "Q1", ["SRC-10Q1Q27"]),
 F("F-Q1-DEBT", "FY2027Q1 有息债务", "interest_bearing_debt", 7251, "Q12027", "Q1", ["SRC-10Q1Q27"],
   notes="流动 503＋长期 6,748。"),
 F("F-Q1-AR", "FY2027Q1 应收账款", "receivables", 1914, "Q12027", "Q1", ["SRC-10Q1Q27"]),
 F("F-Q1-INV", "FY2027Q1 存货", "inventory", 2147, "Q12027", "Q1", ["SRC-10Q1Q27"]),
 F("F-Q1-TA", "FY2027Q1 总资产", "total_assets", 19963, "Q12027", "Q1", ["SRC-10Q1Q27"]),
 F("F-Q1-TL", "FY2027Q1 总负债", "total_liabilities", 15925, "Q12027", "Q1", ["SRC-10Q1Q27"]),
 F("F-Q1-EQ", "FY2027Q1 归母权益", "equity_parent", 4038, "Q12027", "Q1", ["SRC-10Q1Q27"]),
 F("F-Q1-CFO", "FY2027Q1 经营活动现金流", "cfo", -166, "Q12027", "Q1", ["SRC-10Q1Q27"]),
 F("F-Q1-CAPEX", "FY2027Q1 资本性支出", "capex", 69, "Q12027", "Q1", ["SRC-10Q1Q27"]),
 F("F-Q1-DIV", "FY2027Q1 支付股息", "dividends_paid", 126, "Q12027", "Q1", ["SRC-10Q1Q27"]),
 F("F-SHARES", "流通股数（Class A＋Class B）", "shares_outstanding", 362330460, "Q12027", "Q1", ["SRC-10Q1Q27"], unit="shares",
   data_date="2026-10-26", notes="Class A 247,823,116＋Class B 114,507,344；Class B 每股 10 票、占流通股 31.6%。"),

 # ---- TTM（滚动四个季度）----
 F("F-TTM-REV", "TTM 营收", "revenue", 15283, "TTM", "TTM", ["SRC-10K26", "SRC-10Q1Q27"], status="calculated",
   data_date="2026-09-30", disclosed_at="2026-11-02",
   calculation=dict(formula="FY2026 营收 − FY2026Q1 营收 + FY2027Q1 营收",
                    input_fact_ids=["F-FY2026-REV", "F-Q1-REV"]),
   notes="15,049 − 3,481（FY2026Q1，取自 10-Q 对比列）+ 3,715。"),
 F("F-TTM-OP", "TTM GAAP 营业利润", "operating_profit", 1019, "TTM", "TTM", ["SRC-10K26", "SRC-10Q1Q27"], status="calculated",
   data_date="2026-09-30", disclosed_at="2026-11-02",
   calculation=dict(formula="FY2026 营业利润 − FY2026Q1 营业利润 + FY2027Q1 营业利润",
                    input_fact_ids=["F-FY2026-OP", "F-Q1-OP"]),
   notes="780 − 169 + 408。"),
 F("F-1QFY26-NET", "1QFY2026 归母净利润", "net_profit_parent", 47, "Q12026", "Q1", ["SRC-10Q1Q27"],
   data_date="2025-09-30", disclosed_at="2026-11-02", notes="上年同期累计，用于 TTM 滚动减法（10-Q 比较列）。"),
 F("F-TTM-NET", "TTM 归母净利润", "net_profit_parent", 368, "TTM", "TTM", ["SRC-10K26", "SRC-10Q1Q27"], status="calculated",
   data_date="2026-09-30", disclosed_at="2026-11-02",
   calculation=dict(formula="FY2026 归母 − FY2026Q1 归母 + FY2027Q1 归母",
                    input_fact_ids=["F-FY2026-NET", "F-Q1-NET"]),
   notes="182 − 46 + 233。"),
 F("F-TTM-EPS", "TTM 摊薄 EPS", "eps", 1.01, "TTM", "TTM", ["SRC-10K26", "SRC-PRQ1FY27"], status="calculated", unit="USD_per_share",
   data_date="2026-09-30", disclosed_at="2026-11-02",
   calculation=dict(formula="0.50 − 0.13 + 0.64", input_fact_ids=["F-FY2026-EPS", "F-Q1-EPS"])),
 F("F-TTM-CFO", "TTM 经营活动现金流", "cfo", 1947, "TTM", "TTM", ["SRC-10K26", "SRC-10Q1Q27"], status="calculated",
   data_date="2026-09-30", disclosed_at="2026-11-02",
   calculation=dict(formula="FY2026 CFO ＋ FY2027Q1 CFO − FY2026Q1 CFO",
                    input_fact_ids=["F-FY2026-CFO", "F-Q1-CFO"]),
   notes="1,773 − 166 + 174。"),
 F("F-TTM-CAPEX", "TTM 资本性支出", "capex", 484, "TTM", "TTM", ["SRC-10K26", "SRC-10Q1Q27"], status="calculated",
   data_date="2026-09-30", disclosed_at="2026-11-02",
   calculation=dict(formula="457 − 42 + 69", input_fact_ids=["F-FY2026-CAPEX", "F-Q1-CAPEX"])),
 F("F-TTM-FCF", "TTM 自由现金流（CFO−capex）", "fcf", 1463, "TTM", "TTM", ["SRC-10K26", "SRC-10Q1Q27"], status="calculated",
   data_date="2026-09-30", disclosed_at="2026-11-02",
   calculation=dict(formula="TTM CFO − TTM capex", input_fact_ids=["F-TTM-CFO", "F-TTM-CAPEX"]),
   notes="资本支出降到销售 3.0%（FY2022 为 5.9%），是 FCF 的主要来源。"),

 # ---- 市场数据与倍数 ----
 F("F-PRICE", "2026-12-31 收盘价", "share_price", 100.79, "2026-12-31", "POINT", ["SRC-WIND-PR"], unit="USD_per_share",
   data_date="2026-12-31", disclosed_at="2026-12-31"),
 F("F-RF", "美国 10 年期国债收益率", "risk_free_rate", 0.0506, "2026-12-30", "POINT", ["SRC-FRED"], unit="ratio",
   data_date="2026-12-30", disclosed_at="2026-12-30", notes="折现率的机会成本下限。"),
 F("F-MCAP", "总市值", "market_cap", 36519, "2026-12-31", "POINT", ["SRC-WIND-PR", "SRC-10Q1Q27"], status="calculated",
   data_date="2026-12-31", calculation=dict(formula="362,330,460 股 × 100.79 美元", input_fact_ids=["F-SHARES", "F-PRICE"])),
 F("F-NETDEBT", "净债务", "net_debt", 4053, "Q12027", "Q1", ["SRC-10Q1Q27"], status="calculated",
   calculation=dict(formula="有息债务 − 现金", input_fact_ids=["F-Q1-DEBT", "F-Q1-CASH"])),
 F("F-EV", "企业价值", "enterprise_value", 40572, "2026-12-31", "POINT", ["SRC-WIND-PR", "SRC-10Q1Q27"], status="calculated",
   data_date="2026-12-31", calculation=dict(formula="市值 ＋ 净债务", input_fact_ids=["F-MCAP", "F-NETDEBT"])),
 F("F-PE-TTM", "TTM 市盈率（GAAP）", "pe_ttm", 99.2, "2026-12-31", "POINT", ["SRC-WIND-PR"], status="calculated", unit="x",
   data_date="2026-12-31", calculation=dict(formula="100.79 ÷ 1.01", input_fact_ids=["F-PRICE", "F-TTM-EPS"])),
 F("F-PE-ADJ27", "FY2027E 调整后市盈率（指引中值）", "pe_forward", 30.3, "2026-12-31", "POINT", ["SRC-PRQ1FY27"], status="calculated", unit="x",
   data_date="2026-12-31", calculation=dict(formula="100.79 ÷ 3.325", input_fact_ids=["F-PRICE"]),
   notes="3.325 为调整后 EPS 指引 3.20-3.45 的中值。"),
 F("F-PB", "市净率", "pb", 9.04, "2026-12-31", "POINT", ["SRC-WIND-PR", "SRC-10Q1Q27"], status="calculated", unit="x",
   data_date="2026-12-31", calculation=dict(formula="市值 ÷ 归母权益", input_fact_ids=["F-MCAP", "F-Q1-EQ"])),
 F("F-FCFYIELD", "TTM 自由现金流收益率", "fcf_yield", 0.0401, "2026-12-31", "POINT", ["SRC-WIND-PR"], status="calculated", unit="ratio",
   data_date="2026-12-31", calculation=dict(formula="TTM FCF ÷ 市值", input_fact_ids=["F-TTM-FCF", "F-MCAP"]),
   notes="若剔除营运资本与一次性税项，常态自由现金流约 12-13 亿美元，对应收益率 3.3%-3.6%。"),
 F("F-DIVYIELD", "股息率", "dividend_yield", 0.0139, "2026-12-31", "POINT", ["SRC-WIND-PR", "SRC-10K26"], status="calculated", unit="ratio",
   data_date="2026-12-31", calculation=dict(formula="年化股息 1.40 ÷ 100.79", input_fact_ids=["F-PRICE", "F-FY2026-DPS"])),
 F("F-ROE-TTM", "TTM ROE", "roe_ttm", 0.094, "TTM", "TTM", ["SRC-10K26", "SRC-10Q1Q27"], status="calculated", unit="ratio",
   data_date="2026-09-30", disclosed_at="2026-11-02",
   calculation=dict(formula="TTM 归母 ÷ 平均归母权益", input_fact_ids=["F-TTM-NET", "F-FY2026-EQ", "F-Q1-EQ"])),

 # ---- 资本回报（自算，正常化 25% 税率）----
 F("F-NOPAT23", "FY2023 正常化 NOPAT", "nopat", 1328, "FY2023", "FY", ["SRC-10K25"], status="calculated",
   calculation=dict(formula="调整后营业利润 1,771 × (1−25%)", input_fact_ids=["F-FY2023-ADJOP"]),
   notes="调整后营业利润取 Wind 口径 1,771（剔除重组与减值的公司 Non-GAAP 口径）。"),
 F("F-NOPAT24", "FY2024 正常化 NOPAT", "nopat", 1172, "FY2024", "FY", ["SRC-10K25"], status="calculated",
   calculation=dict(formula="1,563 × (1−25%)", input_fact_ids=["F-FY2024-ADJOP"])),
 F("F-NOPAT25", "FY2025 正常化 NOPAT", "nopat", 860, "FY2025", "FY", ["SRC-10K25"], status="calculated",
   calculation=dict(formula="1,146 × (1−25%)", input_fact_ids=["F-FY2025-ADJOP"])),
 F("F-NOPAT26", "FY2026 正常化 NOPAT", "nopat", 1265, "FY2026", "FY", ["SRC-10K26"], status="calculated",
   calculation=dict(formula="1,687 × (1−25%)", input_fact_ids=["F-FY2026-ADJOP"])),
 F("F-IC22", "FY2022 投入资本", "invested_capital", 7045, "FY2022", "FY", ["SRC-10K22"], status="calculated",
   calculation=dict(formula="归母权益 ＋ 有息债务 − 现金", input_fact_ids=["F-FY2022-EQ", "F-FY2022-DEBT", "F-FY2022-CASH"]),
   notes="5,590＋5,412−3,957。"),
 F("F-IC23", "FY2023 投入资本", "invested_capital", 9670, "FY2023", "FY", ["SRC-10K24"], status="calculated",
   calculation=dict(formula="5,585＋8,114−4,029", input_fact_ids=["F-FY2023-EQ", "F-FY2023-DEBT", "F-FY2023-CASH"])),
 F("F-IC24", "FY2024 投入资本", "invested_capital", 9690, "FY2024", "FY", ["SRC-10K24"], status="calculated",
   calculation=dict(formula="5,314＋7,771−3,395", input_fact_ids=["F-FY2024-EQ", "F-FY2024-DEBT", "F-FY2024-CASH"])),
 F("F-IC25", "FY2025 投入资本", "invested_capital", 8261, "FY2025", "FY", ["SRC-10K25"], status="calculated",
   calculation=dict(formula="3,865＋7,317−2,921", input_fact_ids=["F-FY2025-EQ", "F-FY2025-DEBT", "F-FY2025-CASH"])),
 F("F-IC26", "FY2026 投入资本", "invested_capital", 7614, "FY2026", "FY", ["SRC-10K26"], status="calculated",
   calculation=dict(formula="3,806＋7,306−3,498", input_fact_ids=["F-FY2026-EQ", "F-FY2026-DEBT", "F-FY2026-CASH"])),
 F("F-ROIC23", "FY2023 ROIC", "roic", 0.159, "FY2023", "FY", ["SRC-10K24"], status="calculated", unit="ratio",
   calculation=dict(formula="NOPAT ÷ 平均投入资本", input_fact_ids=["F-NOPAT23", "F-IC22", "F-IC23"])),
 F("F-ROIC24", "FY2024 ROIC", "roic", 0.121, "FY2024", "FY", ["SRC-10K25"], status="calculated", unit="ratio",
   calculation=dict(formula="NOPAT ÷ 平均投入资本", input_fact_ids=["F-NOPAT24", "F-IC23", "F-IC24"])),
 F("F-ROIC25", "FY2025 ROIC", "roic", 0.096, "FY2025", "FY", ["SRC-10K25"], status="calculated", unit="ratio",
   calculation=dict(formula="NOPAT ÷ 平均投入资本", input_fact_ids=["F-NOPAT25", "F-IC24", "F-IC25"])),
 F("F-ROIC26", "FY2026 ROIC", "roic", 0.159, "FY2026", "FY", ["SRC-10K26"], status="calculated", unit="ratio",
   calculation=dict(formula="NOPAT ÷ 平均投入资本", input_fact_ids=["F-NOPAT26", "F-IC25", "F-IC26"])),

 # ---- 分部与地区 ----
 F("F-FY2026-SKIN", "FY2026 护肤净销售", "segment_revenue", 7338, "FY2026", "FY", K, notes="营业利润 1,416。"),
 F("F-FY2026-MAKEUP", "FY2026 彩妆净销售", "segment_revenue_makeup", 4276, "FY2026", "FY", K, category="segment", notes="营业利润 −70，连续三年为负。"),
 F("F-FY2026-FRAG", "FY2026 香水净销售", "segment_revenue_fragrance", 2779, "FY2026", "FY", K, category="segment", notes="营业利润 204。"),
 F("F-FY2026-HAIR", "FY2026 护发净销售", "segment_revenue_hair", 565, "FY2026", "FY", K, category="segment", notes="营业利润 −4。"),
 F("F-FY2026-AMER", "FY2026 美洲净销售", "segment_revenue_americas", 4463, "FY2026", "FY", K, category="segment", notes="营业利润 211。"),
 F("F-FY2026-EUKEM", "FY2026 欧洲、中东与非洲净销售", "segment_revenue_eukem", 3794, "FY2026", "FY", K, category="segment", notes="营业利润 196。"),
 F("F-FY2026-APAC", "FY2026 亚太净销售", "segment_revenue_apac", 3746, "FY2026", "FY", K, category="segment", notes="营业利润 823，是唯一利润率超过 20% 的地区。"),
 F("F-FY2026-CHINA", "FY2026 中国内地净销售", "segment_revenue_china", 3058, "FY2026", "FY", K, category="segment", notes="营业利润 373；中国内地是单一国家口径，含旅游零售之外的本地销售。"),

 # ---- 治理 / 股权 / 员工 ----
 F("F-VOTING", "Lauder 家族合计投票权", "voting_power", 0.82, "FY2026", "FY", ["SRC-DEF14A26"], unit="ratio", category="governance",
   data_date="2026-08-12", notes="普通股股东协议覆盖约 82% 投票权；Class B 每股 10 票、占流通股 31.6%；股份低于 10% 总股本时 Class B 自动转换，投票权低于 10% 时股东协议终止；NYSE「受控公司」，豁免部分治理要求。"),
 F("F-CEO", "CEO 与薪酬", "ceo_compensation", 20.59, "FY2026", "FY", ["SRC-DEF14A26"], unit="USD_million", category="governance",
   notes="Stéphane de La Faverie 2025-01 起任 CEO；FY2026 薪酬基数 150 万、目标奖金 300 万、目标股权 1,000 万，薪酬比 601:1，中位员工 34,255 美元（反推总薪酬约 2,059 万美元）。"),
 F("F-EMPLOYEES", "员工人数", "employees", 53600, "FY2026", "FY", ["SRC-DEF14A26"], unit="count", category="governance",
   data_date="2026-04-01", notes="约 75% 在美国以外，约 30% 为兼职或临时；PRGP 净减员约 10,000 人，相当于起点约 6.4 万人的 16%。"),
 F("F-PRGP", "PRGP 累计重组及其他费用", "restructuring_program", 1748, "FY2026", "FY", K, category="governance",
   notes="2026-06-30 审批全部结束，累计税前费用 1,748（原区间 1,500-1,700，更早 1,200-1,600）；净减员约 10,000 人（原区间 9,000-10,000 高端）；预计 FY2027 末基本完成。"),
 F("F-RELATED", "关联交易：家族法律费用", "related_party_expense", 1.49, "FY2026", "FY", ["SRC-DEF14A26"], category="governance",
   notes="董事会报销家族成员「考虑潜在公司交易」的法律费用约 149 万美元（截至 2026-06-30 未付）；另有 William P. Lauder 航空分时协议（2026-11-16）、家族办公室租金与服务往来（FY2026 收取 3,270 万美元）。"),
 F("F-BLACKROCK", "BlackRock 持股", "institutional_holding", 18586595, "FY2026", "FY", ["SRC-DEF14A26"], unit="shares", category="governance",
   data_date="2026-07-28", notes="Class A 18,586,595 股（13G/A）；Vanguard 12,416,128 股（2026-07-31）。两者合计不足 Class A 的 12.5%，不改变家族控制。"),

 # ---- 行业与同业 ----
 F("F-IND-BEAUTY", "全球美妆市场规模（McKinsey）", "industry_market_size", 446000, "2023", "FY", ["SRC-IND-MCKINSEY"], category="industry",
   notes="2023 年 4,460 亿美元；2026 版预计年增 5%、2030 年 5,900 亿美元（旧版目标为 2028 年）。"),
 F("F-IND-PRESTIGE", "高端美妆市场规模（Dataintelo）", "industry_market_size", 88200, "2025", "FY", ["SRC-IND-PRESTIGE"], category="industry",
   notes="2025 年品牌方净销售 882 亿美元，2034 年 1,310.7 亿，CAGR 4.5%；亚太占 33.0%、年增 4.8%。"),
 F("F-IND-KEARNEY", "美妆产品市场（Kearney）", "industry_market_size", 429000, "2025", "FY", ["SRC-IND-KEARNEY"], category="industry",
   notes="2025 年 4,290 亿美元、五年 CAGR +6%；亚太 1,450 亿为最大区域。"),
 F("F-IND-SHARE", "EL 在高端美妆的份额", "market_share", 0.17, "FY2026", "FY", ["SRC-IND-PRESTIGE", "SRC-10K26"], status="calculated", unit="ratio",
   category="industry", calculation=dict(formula="EL 营收 15,049 ÷ 高端美妆 88,200", input_fact_ids=["F-FY2026-REV", "F-IND-PRESTIGE"]),
   notes="口径不完全一致（EL 含护发与其他、Dataintelo 为品牌方净销售），仅作量级参照：约六分之一。"),
 F("F-PEER-LUXE", "L'Oréal Luxe FY2025 销售", "peer_segment_revenue", 15595, "FY2025", "FY", ["SRC-PEER-LOREAL"], category="industry",
   unit="EUR_million", notes="同店 +2.8%、报表 0.0%；集团毛利率 74.3%，研发占销售 3.1%。按 1.16 折算约 181 亿美元，高于 EL 全公司营收。"),
 F("F-IND-HAINAN", "海南离岛免税销售（2026）", "industry_market_size", 31590, "2026", "FY", ["SRC-IND-HAINAN"], category="industry",
   unit="CNY_million", notes="315.9 亿元人民币、+9.9%；件数 +2.4%、件单价 +13.8%。"),
 F("F-IND-TR-SHARE", "亚洲旅游零售占 L'Oréal 销售比重", "peer_travel_retail_share", 0.04, "FY2025", "FY", ["SRC-IND-LOREAL-TR"], category="industry",
   unit="ratio", notes="已降到 4% 以下（三年前 >6%）；海南约占旅游零售生态 20%；中国旅游零售 Q4 受 Sunrise app 停用与机场运营商变更扰动。"),
 F("F-IND-NMPA", "海南离岛免税化妆品备案试点期限", "regulation_pilot_years", 2, "FY2027", "FY", ["SRC-IND-NMPA"],
   status="reported", category="industry", unit="year", data_date="2026-11-30", disclosed_at="2026-11-30",
   notes="国家药监局同意海南自 2027-01-01 起开展两年试点：自贸港内销售的离岛免税进口化妆品可不再提供原产国已上市销售证明，对新品上架周期是实质放松。"),
]

# ---- 内部人交易台账 ----
rows = json.loads((RAW / "f4_rows.json").read_text())
FAMILY = ("LAUDER", "LAL ", "LAL FAMILY", "ELF TRUST", "MARITAL TRUST", "ZINTERHOFER", "ARIZIN")
CONTROL = {"LAL Family Partners LLLP", "Ronald S. Lauder", "Leonard A. Lauder", "William P. Lauder",
           "Jane Lauder", "Evelyn H. Lauder", "Aerin Lauder Zinterhofer", "LAL 2015 ELF Trust",
           "Evelyn H. Lauder 2012 Marital Trust Two", "Leonard A. Lauder 2013 Revocable Trust"}
ins = []
seen = set()
for r in rows:
    if r["code"] not in ("S", "P"):
        continue
    owner = (r.get("owner") or "").strip()
    up = owner.upper()
    if any(tag in up for tag in FAMILY) or owner in CONTROL:
        role = "acting_in_concert"
    elif r.get("is_director") == "1" and r.get("is_officer") == "1":
        role = "executive"
    elif r.get("is_director") == "1":
        role = "independent_director"
    elif r.get("is_officer") == "1":
        role = "executive"
    else:
        role = "related_party"
    key = (owner, r["date"], r["code"], round(r["shares"]), round((r["price"] or 0), 2))
    if key in seen:
        continue
    seen.add(key)
    shares = round(r["shares"])
    price = r["price"] or 0
    value = shares * price / 1e6
    action = "decrease" if r["code"] == "S" else "increase"
    ins.append(dict(
        id=f"INS-{r['date'].replace('-','')}-{r['code']}-{len(ins)+1}",
        person=owner,
        role=role,
        action=action,
        status="executed",
        nature="active",
        shares=shares,
        price=round(price, 2),
        value_usd_million=round(value, 3),
        executed_at=r["date"],
        disclosed_at=r["date"],
        source_ids=["SRC-FORM4"],
        post_balance=r.get("post"),
        notes=(f"{owner}（{ {'acting_in_concert':'家族/信托控制层','independent_director':'独立董事','executive':'高管','executive':'董事兼高管（同时任董事）','related_party':'其他申报人（非董监高关联方）'}[role] }）"
               f"以 {r['code']} 码{'公开市场卖出' if r['code']=='S' else '公开市场买入'} {shares:,} 股、成交价 {price:.2f} 美元、约 {value:,.2f} 百万美元"
               + (f"，交易后持股 {r['post']:,.0f} 股" if r.get("post") is not None else "")),
    ))
ins.sort(key=lambda x: (x["executed_at"], x["id"]))

ASSUMPTIONS = [
 dict(id="A-MARGIN", name="GAAP 营业利润率从 5.2% 在 FY2027 跳到 13.3%，其后缓升到 15.6%", scenario="base",
   statement="基准情景以 FY2026 GAAP 营业利润率 5.2%（780/15,049）为起点，FY2027 一次性上行 8.1 个百分点到指引中值 13.3%，其后每年 +0.6/+0.5/+0.4/+0.3/+0.2/+0.2/+0.1 个百分点，2036 年 15.6%",
   basis="FY2027 指引调整后营业利润率 12.9%-13.7%，一次性跳升来自 8.23 亿美元重组与 0.84 亿美元和解费用的消失，不是经营改善的年化速度；2036 年 15.6% 仍低于 FY2022 的 17.9% 与 L'Oréal 集团毛利率 74.3% 对应的同业利润结构，等于只承认 PRGP 把公司带回疫情前下限、不承认重回高点",
   source_ids=["SRC-10K26", "SRC-PRQ1FY27", "SRC-PEER-LOREAL"]),
 dict(id="A-GROWTH", name="收入从 FY2027 的 +5% 降到 2036 年的 +2%，中国与旅游零售只修复不反弹", scenario="base",
   statement="FY2027 量增 2.0%、价增 3.0%（合计约 5.1%），其后量价合计从 4.5% 逐年降到 2.0%；十年收入从 150.5 亿增至约 216 亿美元",
   basis="高端美妆行业金额增速 4.5%-6%，其中涨价贡献 2-3 个百分点、量增只有 1-2 个百分点（McKinsey：2022-2024 年约 7% 里涨价占大头）；EL 的亚太营业利润率 22%（823/3,746）是全球最高，但中国内地 3,058 的收入基数里旅游零售占比不透明，基准不假设海南回到 2021-2023 年的代购规模",
   source_ids=["SRC-IND-MCKINSEY", "SRC-IND-PRESTIGE", "SRC-PRQ4FY26"]),
 dict(id="A-TAX", name="经营税率 25%，不沿用 FY2026 的 64.8% 有效税率", scenario="base",
   statement="估值用 25% 的稳态经营税率，等于把 FY2026 的 64.8% 有效税率视为低税前利润叠加境外税基与估值备抵的一次性结果",
   basis="FY2026 税前利润只有 517、所得税 335，有效税率 64.8%；FY2025 为 −1,040 与 93。正常年份（FY2023 税前 1,397、税 387）有效税率 27.7%，25% 略低于历史但接近美国 21% 联邦税率加州税与境外混合，不构成乐观假设",
   source_ids=["SRC-10K26", "SRC-10K24"]),
 dict(id="A-CAPEX", name="资本开支维持销售 3.5%，折旧摊销 5.3%", scenario="base",
   statement="capex 率 3.5%（FY2026 为 3.0%、公司指引 FY2027 约 4%），D&A 率 5.3%（FY2026 796/15,049）；两者之差意味着资本开支长期低于折旧，营运资本按增量收入的 3% 占用",
   basis="FY2024-FY2026 capex 从 919 降到 602、457，公司把门店与柜台投入压到销售 3%，同时 D&A 稳定在 5.2%-5.8%；这个差额每年释放约 2 亿美元自由现金流，是当前估值的主要支撑之一，也是基准情景里最容易被高估的一环（门店翻新若重启，capex 率回到 5% 会吃掉约 2.3 亿美元）",
   source_ids=["SRC-10K26", "SRC-PRQ1FY27"]),
 dict(id="A-WACC", name="折现率 8.0%，以美国 10 年期国债 5.06% 为机会成本下限", scenario="base",
   statement="基准 WACC 8.0%（股权成本按 5.06% 无风险利率＋约 4.4 个百分点的品牌消费股风险溢价，债务成本按 5% 税后计），悲观 9.2%、乐观 7.2%",
   basis="美国 10 年期国债 2026-12-30 为 5.06%，是可自由配置美元资产的机会成本下限；EL 的 Beta 高于必需消费均值、治理折价与家族控制需要额外补偿，因此不把 WACC 压到 7% 以下作为基准",
   source_ids=["SRC-FRED"]),
 dict(id="A-BUYBACK", name="不假设大规模回购，股本按 3.62 亿股微降", scenario="base",
   statement="估值按当前 362.33 百万股计算每股价值，不假设公司重启 FY2022 式的回购（当年 23.09 亿美元）；股息按年化 1.40 美元、支付率约 40%-45%",
   basis="FY2024-FY2026 回购支出只有 35、35、70 百万美元，同期股息从 947 降到 508；2025 年 10 月股息削减 47% 说明资产负债表优先于股东回报，净债务 40.5 亿美元、资产负债率 79.8% 也不支持大规模加杠杆回购",
   source_ids=["SRC-10K26", "SRC-10Q1Q27"]),
]

CONFLICTS = [
 dict(id="C-OP", source_ids=["SRC-WIND-FA", "SRC-10K26"], resolution_status="resolved", topic="营业利润口径",
   detail="Wind 财务表 FY2026 营业利润 1,593、FY2025 1,141，10-K GAAP 为 780 与 −785。差额来自重组费用（823/481）、减值（0/1,286）与和解（84/0）：Wind 用的是公司 Non-GAAP 调整口径。",
   resolution="正文的利润率、ROIC 与估值基期一律用 10-K GAAP（780，5.2%），Wind 口径只在第四章作「调整后经营利润」对照，避免把一次性费用的消失当成经营改善的年化速度"),
 dict(id="C-CAPEX", source_ids=["SRC-WIND-FA", "SRC-10K26"], resolution_status="resolved", topic="资本性支出口径",
   detail="Wind FY2023 资本性支出 3,289 百万美元，10-K 的 capital expenditures 为 1,003；差额是当年对 DECIEM 与 Tom Ford 相关的投资与收购支出被并入。",
   resolution="capex 一律用 10-K 的 1,003/919/602/457，自由现金流与估值驱动都以该口径计算"),
 dict(id="C-TR", source_ids=["SRC-10K26", "SRC-IND-LOREAL-TR", "SRC-IND-HAINAN"], resolution_status="open", topic="中国旅游零售的真实规模",
   detail="公司只披露中国内地净销售 3,058（FY2026），不单列海南与机场免税；同业 L'Oréal 称亚洲旅游零售占其销售已降到 4% 以下、海南约占旅游零售生态 20%，两项口径无法直接换算到 EL。",
   resolution="正文把中国内地的 3,058 与亚太旅游零售分开讨论，不给出旅游零售的美元估计；对估值的影响通过「中国收入零增长」的悲观情景体现，而不是塞进一个未经披露的拆分"),
 dict(id="C-MARGIN", source_ids=["SRC-PRQ1FY27", "SRC-PRQ4FY26"], resolution_status="resolved", topic="FY2027 指引口径",
   detail="FY2027 指引的调整后营业利润率 12.9%-13.7% 剔除重组费用；Q1 FY2027 GAAP 营业利润率 11.0%、调整后 12.1%，已接近指引下限，说明全年要靠 Q2-Q4 的香水 holiday 季与 PRGP 采购节省。",
   resolution="估值基期用 GAAP 5.2%，但 FY2027 起的利润率直接用指引中值 13.3%，两者之间的 8.1 个百分点缺口在情景说明里写明「重组费用消失」而非「经营改善」"),
]

IFS = [
 dict(id="IF-REV27", kind="aggregate", institution="Wind 一致预期（23 家机构）", source_ids=["SRC-WIND-EE"],
   locator="stock_get_company_earnings_estimate，EL.N", published_at="2026-12-31", estimate_as_of="2026-12-31",
   basis_filing_date="2026-11-02", period="FY2027E", period_type="FY", metric="revenue", value=15848.09,
   currency="USD", unit="USD_million", sample_count=23, aggregation="mean", sample_window="2026-11-01 至 2026-12-31",
   notes="营收一致预期 158.48 亿美元（+5.3%），落在公司报表口径指引 5.0%-6.5% 的中段。"),
 dict(id="IF-EPS27", kind="aggregate", institution="Wind 一致预期（23 家机构）", source_ids=["SRC-WIND-EE"],
   locator="同上", published_at="2026-12-31", estimate_as_of="2026-12-31", basis_filing_date="2026-11-02",
   period="FY2027E", period_type="FY", metric="eps", value=2.83, currency="USD", unit="USD_per_share",
   sample_count=23, aggregation="mean", sample_window="2026-11-01 至 2026-12-31",
   notes="2.83 美元为 GAAP 口径，低于公司调整后指引 3.20-3.45；差额约 0.4-0.6 美元对应尚未确认的重组费用尾款与和解类支出。"),
 dict(id="IF-EPS28", kind="aggregate", institution="Wind 一致预期（23 家机构）", source_ids=["SRC-WIND-EE"],
   locator="同上", published_at="2026-12-31", estimate_as_of="2026-12-31", basis_filing_date="2026-11-02",
   period="FY2028E", period_type="FY", metric="eps", value=3.78, currency="USD", unit="USD_per_share",
   sample_count=23, aggregation="mean", sample_window="2026-11-01 至 2026-12-31",
   notes="FY2028E 营收 165.47 亿（+4.4%）、EPS 3.78；FY2029E 营收 172.49 亿、EPS 4.24，隐含市场假设利润率修复持续到 2029 年。"),
 dict(id="IF-TP", kind="aggregate", institution="Wind 一致预期（23 家机构）", source_ids=["SRC-WIND-EE"],
   locator="同上", published_at="2026-12-31", estimate_as_of="2026-12-31", basis_filing_date="2026-11-02",
   period="FY2027E", period_type="FY", metric="target_price", value=117.89, currency="USD", unit="USD_per_share",
   sample_count=23, aggregation="mean", sample_window="2026-11-01 至 2026-12-31",
   notes="一致目标价 117.89 美元，较 100.79 高 16.97%；一致评级「增持」。"),
]

FORECAST = []
BASE_MARGIN = 780 / 15049
BASE_CFG = dict(
  growth=[(0.020, 0.030), (0.020, 0.025), (0.018, 0.022), (0.015, 0.020), (0.013, 0.018),
          (0.012, 0.016), (0.010, 0.015), (0.008, 0.015), (0.008, 0.014), (0.006, 0.014)],
  margin=[0.133 - BASE_MARGIN, 0.006, 0.005, 0.004, 0.003, 0.002, 0.002, 0.001, 0.0, 0.0],
  tax=0.25, da=0.0529, capex=0.035, wc=0.030, wacc=0.080, terminal=(0.025, 0.12), prob=0.50,
  basis="中国与旅游零售只修复不反弹：FY2027 量增 2.0%、价增 3.0%（对应报表 +5%），其后量价合计从 4.5% 降到 2.0%；营业利润率从 FY2026 GAAP 的 5.2% 一次性跳到指引中值 13.3%（重组费用消失），再缓升到 2036 年的 15.6%")
BEAR_CFG = dict(
  growth=[(0.005, 0.015), (0.003, 0.012), (0.003, 0.012), (0.002, 0.010), (0.002, 0.010),
          (0.002, 0.008), (0.002, 0.008), (0.002, 0.006), (0.001, 0.006), (0.001, 0.005)],
  margin=[0.115 - BASE_MARGIN, 0.003, 0.003, 0.002, 0.002, 0.001, 0.0, 0.0, 0.0, 0.0],
  tax=0.27, da=0.053, capex=0.042, wc=0.040, wacc=0.092, terminal=(0.015, 0.09), prob=0.30,
  basis="旅游零售二次去库存叠加中国份额流失：FY2027 只做到报表 +2%（量 0.5%、价 1.5%），利润率只修复到 11.5%（PRGP 节省被涨价投入抵消），其后量价合计降到 1%，2036 年利润率 12.6%；capex 回到销售 4.2%、税率 27%")
BULL_CFG = dict(
  growth=[(0.030, 0.035), (0.025, 0.030), (0.025, 0.025), (0.020, 0.025), (0.020, 0.020),
          (0.015, 0.020), (0.015, 0.015), (0.012, 0.015), (0.010, 0.015), (0.010, 0.010)],
  margin=[0.140 - BASE_MARGIN, 0.005, 0.005, 0.005, 0.005, 0.003, 0.003, 0.002, 0.002, 0.0],
  tax=0.24, da=0.053, capex=0.032, wc=0.020, wacc=0.072, terminal=(0.025, 0.20), prob=0.20,
  basis="海南备案试点与新品周期共振：FY2027 报表 +6.6%（量 3%、价 3.5%），利润率到 14.0%（高于指引上限），其后量价合计维持 5% 再缓降，2036 年利润率 17.5%，接近 FY2022 水平；capex 3.2%、税率 24%")


def forecast_rows(cfg):
    rows = []
    for i, ((vol, price), mc) in enumerate(zip(cfg["growth"], cfg["margin"])):
        end = f"{2027 + i}-06-30"
        years = round(0.49 + i, 2)
        row = dict(period_end=end, years=years,
                   drivers=dict(volume_growth=vol, price_growth=price, margin_change=mc,
                                da_rate=cfg["da"], capex_rate=cfg["capex"], wc_rate=cfg["wc"],
                                tax_rate=cfg["tax"]))
        if i == 0:
            row["remaining"] = 0.49
        rows.append(row)
    return rows


def scenario(cfg):
    return dict(basis=cfg["basis"], discount_rate=cfg["wacc"], probability=cfg["prob"],
                terminal=dict(type="perpetuity", growth_rate=cfg["terminal"][0],
                              incremental_return=cfg["terminal"][1],
                              basis=f"永续增长 {cfg['terminal'][0]*100:.1f}%，稳态增量回报 {cfg['terminal'][1]*100:.0f}%（高于资金成本，符合品牌美妆的轻资产扩张）"),
                forecast=forecast_rows(cfg))


VAL = dict(
  ticker="EL", exchange="NYSE", security_class="Class A Common Stock, par value $0.01",
  currency="USD", unit="USD_million", as_of_date=AS_OF, method="fcff", benchmark_scenario="base",
  required_discount=0.30,
  margin_basis="以基准情景权益价值为锚，要求 30% 折价覆盖四件事：①中国内地与旅游零售能否在 FY2027 后维持正增长（FY2026 中国内地 3,058、亚太利润率 22%，一旦二次去库存，亚太利润会先塌）；②PRGP 的 1,748 百万美元费用花完后，12.9%-13.7% 的利润率里有多少是可持续的采购节省、多少是砍品牌投入换来的；③彩妆连续三年营业亏损（FY2026 −70），M·A·C 与 Too Faced 的品牌资产是否还在；④家族 82% 投票权下，资本配置（股息削减 47%、回购几乎归零）是否会再次牺牲少数股东",
  scenarios={"base": scenario(BASE_CFG), "bear": scenario(BEAR_CFG), "bull": scenario(BULL_CFG)},
)

OM = dict(
  version=1, regulated=False, revenue_id="F-FY2026-REV", profit_id="F-FY2026-OP",
  timing_basis="6 月 30 日财年。基期为 FY2026（2026-06-30，2026-08-19 申报），FY2027 尚在进行中（Q1 已披露 2026-09-30），首期只折现 2027-01-02 至 2027-06-30 的剩余 49%，其后 FY2028-FY2036 逐年预测、按期末折现",
  bridge_basis="企业价值加回 2026-09-30 现金 31.98 亿美元，扣减流动债务 5.03 亿与长期债务 67.48 亿美元；经营租赁负债不单列（租金已计入营业费用），可赎回非控制性权益已降至可忽略，不再单独扣减",
  bridge=[
    dict(fact_id="F-Q1-CASH", name="现金及现金等价物", kind="non_operating", basis="2026-09-30 现金 31.98 亿美元 [F:F-Q1-CASH]"),
    dict(fact_id="F-Q1-DEBT", name="有息债务（流动＋长期）", kind="debt", basis="2026-09-30 有息债务 72.51 亿美元，其中流动 5.03 亿、长期 67.48 亿 [F:F-Q1-DEBT]"),
  ],
  judgments=[
    dict(id="J-CHINA", claim="若中国内地收入在 FY2028 转负，亚太利润率从 22% 掉到 15%", basis="中国内地 3,058 占亚太 3,746 的 82%，亚太营业利润 823 是全公司利润的 105%（其他地区合计仅 407），中国一旦下滑没有别的地区能补",
         action="把 FY2028 起亚太所在的口径利润率下调 1.5 个百分点", fact_ids=["F-FY2026-CHINA", "F-FY2026-APAC"],
         changes={"margin_change": [BASE_CFG["margin"][0]] + [x - 0.0015 for x in BASE_CFG["margin"][1:]]},
         period_end="2028-06-30", review_on="2028-08-31",
         watch="margin", breach="below", threshold=0.125),
    dict(id="J-MAKEUP", claim="彩妆若在 FY2028 仍亏损，说明品牌资产已受损，需要持续投入而非收割", basis="彩妆 FY2025 营业亏损 441、FY2026 亏损 70，收入从 4,205 降到 4,276 靠提价而非量增；M·A·C 与 Too Faced 的渠道重心在百货与旅游零售，正是收缩最快的两个渠道",
         action="把 FY2028 起的资本开支率上调到 4.2%、收入增长下调 0.5 个百分点", fact_ids=["F-FY2026-MAKEUP"],
         changes={"capex_rate": [0.042] * 10, "volume_growth": [min(0.0, x[0] - 0.005) for x in BASE_CFG["growth"]]},
         period_end="2028-06-30",
         review_on="2028-08-31", watch="profit", breach="below", threshold=0.0),
  ],
)

PA = dict(
  verdict="unattractive",
  reason="基准情景的权益价值低于当前总市值，价格已经把利润率修复到 FY2027 指引上限之后的事都提前计入；三情景概率加权后仍低于现价，要求 30% 安全边际时最高观察市值只有现价的六成。反向看，市场并未给中国二次去库存与彩妆品牌资产减值留出空间，而这两件事在 FY2025 已经发生过一次。家族掌握约 82% 投票权、六年控制层只有卖出没有买入、股息被削减 47%，治理与资本配置都不支持用「便宜」来换风险。价格上没有折价，治理上缺少制衡，结论是缺乏吸引力。",
)

PACK = {
 "schema_version": "1.0.0",
 "research": dict(
   company_name="The Estée Lauder Companies Inc.",
   company="雅诗兰黛",
   ticker="EL",
   exchange="NYSE",
   security_class="Class A Common Stock, par value $0.01",
   as_of_date=AS_OF,
   as_of_time="2027-01-02T11:40:00+08:00",
   financials_through="2026-09-30",
   market_data_as_of="2026-12-31T16:00:00-05:00",
   currency="USD",
   unit="USD_million",
   accounting_standard="US GAAP",
   delivery_mode="complete",
   listed_at="1995-11-17",
   limitations=[
     "财年截至 6 月 30 日，最新完整年报为 FY2026（2026-08-19 申报），FY2027 只有 Q1（2026-09-30）数据，TTM 按季度滚动。",
     "Family control 结构下 Class B 每股 10 票、家族掌握约 82% 投票权，少数股东对董事会与战略没有实质否决权；本报告只做定价判断，不把治理改善作为基准假设。",
     "中国旅游零售（含海南与机场免税）的真实规模从未单独披露，公司只在电话会与 10-K 中给方向性描述，收入拆分到「中国内地」与「亚太旅游零售」存在口径缺口。",
     "PRGP 的重组费用已审批完毕（累计 1,748 百万美元），但节省金额未以美元绝对值披露，利润率修复的可持续性只能用毛利率与费用率变动间接验证。",
     "Wind 财务表的营业利润为剔除重组与减值的调整口径，与 10-K GAAP 相差 1,000 百万美元量级；正文一律用 10-K 口径，Wind 仅作趋势对照。",
   ],
   financial_history_note="6 月 30 日财年。FY2023-FY2026 四年趋势取自 Wind 财务表并与 10-K 逐项核对；FY2022 为疫情后高点（营收 17,737、GAAP 营业利润率 17.9%），Wind 趋势字段未覆盖该年，仅作参照年陈列，不进入趋势序列。FY2025 GAAP 亏损 1,133 百万美元源于 1,286 百万美元非现金减值，不是经营现金流的转折。",
 ),
 "sources": [dict(id=k, **v) for k, v in S.items()],
 "facts": facts,
 "products": [
   dict(id="PRD-SKIN", name="护肤（Estée Lauder、La Mer、Clinique、The Ordinary、Dr.Jart+）", category="护肤",
        status="launched", type="产品线", use="面霜、精华、眼霜与洁面；价格带从 The Ordinary 的 10 美元级到 La Mer 的 500 美元级，覆盖大众高端到超高端",
        charging_model="百货专柜、丝芙兰、旅游零售、品牌官网与亚马逊；按件零售，赠品与小样是主要促销工具",
        evidence_period="FY2026", source_ids=["SRC-10K26", "SRC-PRQ4FY26"],
        notes="FY2026 净销售 7,338（占 48.8%）、营业利润 1,416，是唯一利润率超过 19% 的品类；La Mer 与 Estée Lauder 在中国与旅游零售的敞口最大。"),
   dict(id="PRD-MAKEUP", name="彩妆（M·A·C、TOM FORD Beauty、Bobbi Brown、Too Faced）", category="彩妆",
        status="launched", type="产品线", use="粉底、唇部、眼妆；M·A·C 以专业彩妆师渠道起家，TOM FORD 走超高端",
        charging_model="专柜、丝芙兰、亚马逊与 TikTok Shop；新品节奏快、单件价格低、复购频次高",
        evidence_period="FY2026", source_ids=["SRC-10K26"],
        notes="FY2026 净销售 4,276（28.4%）、营业利润 −70，连续三年为负（FY2025 −441）；Too Faced 是 FY2024-FY2025 减值的集中对象。"),
   dict(id="PRD-FRAG", name="香水（Jo Malone London、TOM FORD、Le Labo、Frédéric Malle、Aerin）", category="香水",
        status="launched", type="产品线", use="高端沙龙香与设计师香；单价高、礼赠属性强，对旅游零售与节假日依赖度高",
        charging_model="品牌独立门店、百货、旅游零售与官网；限量版与联名是提价工具",
        evidence_period="FY2026", source_ids=["SRC-10K26"],
        notes="FY2026 净销售 2,779（18.5%）、营业利润 204；FY2025 曾因旅游零售去库存亏损 378。"),
   dict(id="PRD-HAIR", name="护发（Aveda、Bumble and bumble）", category="护发",
        status="launched", type="产品线", use="沙龙专业线与零售线；规模小，主要是渠道协同",
        charging_model="沙龙、专业分销与 DTC", evidence_period="FY2026", source_ids=["SRC-10K26"],
        notes="FY2026 净销售 565（3.8%）、营业利润 −4，长期在盈亏平衡附近。"),
   dict(id="PRD-CHANNEL", name="渠道组合：百货、丝芙兰、旅游零售、亚马逊、TikTok Shop", category="渠道",
        status="launched", type="分销体系", use="百货专柜提供体验与会员，丝芙兰与亚马逊提供流量，旅游零售提供价差与礼盒，TikTok Shop 提供内容转化",
        charging_model="批发（百货与丝芙兰）、自营（官网与门店）、平台佣金（亚马逊、TikTok Shop）",
        evidence_period="FY2026", source_ids=["SRC-PRQ1FY27", "SRC-IND-LOREAL-TR"],
        notes="Q1 FY2027 亚马逊覆盖 13 个品牌、17 个市场，TikTok Shop 覆盖 15 个品牌、11 个市场；旅游零售的去库存与机场运营商变更是近三年最大的渠道扰动。"),
 ],
 "relationships": [
   dict(id="REL-AMAZON", subject="Estée Lauder", counterparty="Amazon（高端美妆旗舰与内容电商）", relation="channel",
        status="confirmed", evidence_period="FY2027Q1", source_ids=["SRC-PRQ1FY27"],
        notes="Q1 FY2027 在亚马逊上覆盖 13 个品牌、17 个市场，是公司主动扩大的增量渠道；平台佣金与广告费压缩毛利，但换来客流与新客获取。"),
   dict(id="REL-TIKTOK", subject="Estée Lauder", counterparty="TikTok Shop", relation="channel",
        status="confirmed", evidence_period="FY2027Q1", source_ids=["SRC-PRQ1FY27"],
        notes="15 个品牌、11 个市场；内容电商的转化效率高，但价格透明度也高，对品牌定价体系是压力。"),
   dict(id="REL-TR", subject="Estée Lauder", counterparty="旅游零售运营商（海南离岛免税、机场免税）", relation="channel",
        status="confirmed", evidence_period="FY2026", source_ids=["SRC-10K26", "SRC-IND-LOREAL-TR", "SRC-IND-HAINAN"],
        notes="旅游零售是过去五年最大的库存与价格泄压口；北京、上海机场运营商变更（含线上业务）在 FY2026 直接扰动中国销售。海南 2026 年免税销售 315.9 亿元、+9.9%，同业 L'Oréal 称亚洲旅游零售占其销售已降到 4% 以下。"),
   dict(id="REL-SEPHORA", subject="Estée Lauder", counterparty="丝芙兰等美妆零售商", relation="downstream",
        status="confirmed", evidence_period="FY2026", source_ids=["SRC-10K26"],
        notes="批发模式下零售商掌握货架与促销节奏，公司的赠品与返利支出是维持排面的必要成本。"),
   dict(id="REL-PEER", subject="Estée Lauder", counterparty="L'Oréal Luxe、Shiseido、Coty、Puig 等高端美妆同业", relation="partner",
        status="confirmed", evidence_period="FY2025", source_ids=["SRC-PEER-LOREAL", "SRC-IND-SHISEIDO"],
        notes="L'Oréal Luxe FY2025 销售 155.95 亿欧元、同店 +2.8%，规模大于 EL 全公司；Shiseido 中国与旅游零售在 2026Q3 转正，说明份额争夺正在同一批渠道里发生。"),
 ],
 "insider_transactions": ins,
 "insider_coverage": dict(
   status="complete",
   start_date="2021-01-01",
   end_date="2027-01-02",
   source_ids=["SRC-FORM4", "SRC-DEF14A26", "SRC-10K26"],
   no_records_statement=None,
   limitation="覆盖 SEC Form 4 登记的董监高与 10% 股东交易；未行权期权、员工持股计划申购、赠与（G 码 47 笔）、期权行使（M 码 151 笔）与 13F 机构调仓不在主动买卖口径内。",
   notes="窗口内 Form 4 共 693 份，685 份原始 XML 逐份解析（8 份 EDGAR 索引取不到），非衍生品交易 589 行。主动卖出 225 笔约 36.52 亿美元，公开市场买入 22 笔约 3,390 万美元；控制层（Lauder 家族及信托）只有卖出、没有买入。来源同时声明能看见增持与减持两个方向。",
 ),
 "assumptions": ASSUMPTIONS,
 "conflicts": CONFLICTS,
 "institution_forecasts": IFS,
 "quote": dict(
   ticker="EL", exchange="NYSE", security_class="Class A Common Stock, par value $0.01", currency="USD",
   price=100.79, market_cap=36519000000.0, as_of="2026-12-31T16:00:00-05:00",
   source_ids=["SRC-WIND-PR", "SRC-10Q1Q27"], share_count_fact_id="F-SHARES",
   notes="362,330,460 股（Class A 247,823,116＋Class B 114,507,344）× 100.79 美元 ＝ 365.19 亿美元。Class B 每股 10 票，市值按全部流通股计算，但经济权益与投票权严重分离。",
 ),
 "valuation": VAL,
 "price_assessment": PA,
 "operating_model": OM,
}

Path(BASE / "facts.json").write_text(json.dumps(PACK, ensure_ascii=False, indent=1), encoding="utf-8")
print("facts:", len(facts), "insider rows:", len(ins))
