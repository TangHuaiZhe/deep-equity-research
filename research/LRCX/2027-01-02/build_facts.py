# -*- coding: utf-8 -*-
"""Lam Research（LRCX）事实包构建：来源、五年财务、季度与 TTM、产品、关系、内部人、假设、冲突、一致预期、经营模型、估值。"""
import json, sys
from pathlib import Path

BASE = Path("/home/user/Doubao/chats/38450809518376706/research/LRCX/2027-01-02")
AS_OF = "2027-01-02"
PRICE = 172.29
SHARES = 1249145000  # 2026-09-27 发行在外 1,249,145 千股
MCAP = round(PRICE * SHARES, 1)
FUND = 215220.0  # 同花顺总市值（百万美元）

S = [
 dict(id="SRC-10K26", type="company_filing", name="Lam Research FY2026 Form 10-K",
   title="Annual Report on Form 10-K for fiscal year ended June 28, 2026",
   url="https://www.sec.gov/Archives/edgar/data/707549/000070754926000035/lrcx-20260628.htm",
   queried_at="2027-01-02T09:20:00+08:00", published_at="2026-08-11", period="FY2026",
   locator="10-K 全本：业务描述、客户集中度、地区收入、MD&A、附注 5 递延收入、附注商誉与无形资产、审计报告",
   coverage=["营业收入","营业利润","净利润","每股收益","毛利率","现金流量表","资产负债表","客户集中度","地区收入","递延收入"],
   notes="FY2026 财年结束日 2026-06-28；审计机构自 2025 年 9 月起为 KPMG LLP，此前为 Ernst & Young。"),
 dict(id="SRC-10K25", type="company_filing", name="Lam Research FY2025 Form 10-K",
   title="Annual Report on Form 10-K for fiscal year ended June 29, 2025",
   url="https://www.sec.gov/Archives/edgar/data/707549/000070754925000031/lrcx-20250629.htm",
   queried_at="2027-01-02T09:20:00+08:00", published_at="2025-08-12", period="FY2025",
   locator="10-K 全本（含 FY2024 比较数）", coverage=["营业收入","营业利润","净利润","现金流量表","资产负债表"]),
 dict(id="SRC-10K24", type="company_filing", name="Lam Research FY2024 Form 10-K",
   title="Annual Report on Form 10-K for fiscal year ended June 30, 2024",
   url="https://www.sec.gov/Archives/edgar/data/707549/000070754924000040/lrcx-20240630.htm",
   queried_at="2027-01-02T09:20:00+08:00", published_at="2024-08-13", period="FY2024",
   locator="10-K 全本（含 FY2023、FY2022 比较数）", coverage=["营业收入","营业利润","净利润","现金流量表","资产负债表"]),
 dict(id="SRC-10Q1Q27", type="company_filing", name="Lam Research FY2027 Q1 Form 10-Q",
   title="Quarterly Report on Form 10-Q for the quarter ended September 27, 2026",
   url="https://www.sec.gov/Archives/edgar/data/707549/000070754926000062/lrcx-20260927.htm",
   queried_at="2027-01-02T09:35:00+08:00", published_at="2026-11-05", period="2026Q3",
   locator="10-Q 全本：季度损益、资产负债表、现金流量表、股本", coverage=["季度收入","季度净利润","季度每股收益","资产负债表","股本"]),
 dict(id="SRC-PRQ1Q27", type="company_filing", name="Lam Research FY2027 Q1 业绩稿（8-K 附件 99.1）",
   title="Lam Research Corporation Reports Financial Results for the Quarter Ended September 27, 2026",
   url="https://www.sec.gov/Archives/edgar/data/707549/000070754926000060/ex991_q1fy27.htm",
   queried_at="2027-01-02T09:40:00+08:00", published_at="2026-10-28", period="2026Q3",
   locator="季度收入 82.19 亿美元、毛利率 52.3%、营业利润率 40.0%、EPS 2.19 美元；下季指引收入 86 亿±4 亿、EPS 2.33 美元、股数 12.53 亿",
   coverage=["季度收入","季度毛利率","季度营业利润率","每股收益指引","股本指引"]),
 dict(id="SRC-PRQ4Q26", type="company_filing", name="Lam Research FY2026 Q4 业绩稿（8-K 附件 99.1）",
   title="Lam Research Corporation Reports Financial Results for the Quarter Ended June 28, 2026",
   url="https://www.sec.gov/Archives/edgar/data/707549/000070754926000048/ex991_q4fy26.htm",
   queried_at="2027-01-02T09:45:00+08:00", published_at="2026-07-29", period="FY2026",
   locator="FY2026 全年收入 232.33 亿美元、毛利率 50.5%、营业利润率 35.3%、EPS 5.76 美元；Q4 收入 67.22 亿",
   coverage=["年度收入","毛利率","营业利润率","每股收益","季度分布"]),
 dict(id="SRC-DEF14A26", type="company_filing", name="Lam Research 2026 年委托书（DEF 14A）",
   title="Notice of 2026 Annual Meeting of Stockholders and Proxy Statement",
   url="https://www.sec.gov/Archives/edgar/data/707549/000070754926000055/lrcx-20260928.htm",
   queried_at="2027-01-02T10:05:00+08:00", published_at="2026-09-28", period="FY2026",
   locator="CEO 薪酬 40,354,475 美元、员工中位数 80,764 美元、薪酬比 500:1；董事长 Abhijit Y. Talwalkar 与 CEO 分设；10 名董事候选人；2023 年以来新增 5 名独立董事；审计机构 KPMG LLP（2025 年 9 月起）",
   coverage=["高管薪酬","董事会结构","审计机构","主要股东"]),
 dict(id="SRC-FORM4", type="regulator", name="SEC Form 4 内部人交易申报",
   title="Lam Research Corporation 内部人交易申报（2021-01-01 至 2026-12-31）",
   url="https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000707549&type=4",
   queried_at="2027-01-02T11:10:00+08:00", published_at="2026-12-31", period="2021-2026",
   locator="窗口内 306 份申报、723 行非衍生品交易；代码分布 S 242、F 239、A 113、M 100、G 23、J 4、P 2",
   coverage=["内部人交易"],
   notes="申报日按两日规则近似为成交日；13F 机构与 ETF 申赎不属于内部人。"),
 dict(id="SRC-SEC-XBRL", type="regulator", name="SEC XBRL companyfacts（CIK 0000707549）",
   title="companyfacts API 年度与季度科目",
   url="https://data.sec.gov/api/xbrl/companyfacts/CIK0000707549.json",
   queried_at="2027-01-02T10:20:00+08:00", published_at="2026-12-31", period="FY2022-FY2027Q1",
   locator="GrossProfit、IncomeLossFromContinuingOperationsBeforeIncomeTaxes、InterestExpenseNonoperating、NetCashProvidedByUsedInInvestingActivities/FinancingActivities、ShareBasedCompensation",
   coverage=["毛利","税前利润","利息费用","投资与筹资现金流","股份支付"],
   notes="以 10-K 原文交叉核对；XBRL 只用于取未在正文表内列示的科目。"),
 dict(id="SRC-THS-FIN", type="financial_skill", name="同花顺财报历史数据（LRCX）",
   title="拉姆研究 (LRCX, 美股)-财报历史数据",
   url="https://aka.doubaocdn.com/l/7XPUdyoTQR", queried_at="2027-01-02T15:50:00+08:00", published_at="2026-09-27", period="FY2022-FY2026",
   locator="FY2026 年报：资产合计 235.30 亿、归母权益 124.71 亿、净利 72.65 亿、毛利 117.25 亿、营收 232.33 亿；FY2022 年报：资产 171.96 亿、营收 172.27 亿、净利 46.05 亿、毛利 78.72 亿",
   coverage=["Revenue", "Gross profit", "Net income", "Total assets", "Total stockholders' equity", "Total liabilities",
             "Net cash provided by operating activities", "Net cash provided by (used in) investing activities",
             "Net cash provided by (used in) financing activities"],
   notes="用于给年度营收、毛利、净利、资产、权益、负债与三类现金流提供财报口径的独立第二来源；FY2022 与 FY2026 两年已逐项与 10-K 数字比对一致。"),
 dict(id="SRC-THS-PR", type="financial_skill", name="同花顺行情（LRCX.O）",
   title="Lam Research 行情与估值",
   url=None, queried_at="2027-01-02T15:00:00+08:00", published_at="2026-12-31", period="2026-12-31",
   locator="2026-12-31 收盘 172.29 美元（开 174.88、高 176.40、低 170.61）；总市值 2,152.20 亿美元；PE(TTM) 25.4702；PB 15.4740；2026-12-30 收盘 175.84、12-29 181.22、12-28 185.93",
   coverage=["收盘价","总市值","市盈率","市净率"]),
 dict(id="SRC-FACTSET", type="financial_skill", name="FactSet 历史行情（LRCX.USD）",
   title="Lam Research 个股历史行情（日 K）",
   url=None, queried_at="2027-01-02T15:44:00+08:00", published_at="2026-12-31", period="2025-2027",
   locator="近 52 周最高价 396.30 美元；2026-12-30 收盘 177.34、12-29 180.86、12-28 180.22（FactSet 口径，与同花顺收盘价有 0.3-0.8% 的复权差异）",
   coverage=["52 周最高价"],
   notes="只用于回撤幅度的分子端（52 周最高价）；价格、市值、PE、PB 一律用同花顺口径，不混用两家收盘价做收益率计算以外的判断。"),
 dict(id="SRC-FRED", type="regulator", name="FRED DGS10",
   title="10-Year Treasury Constant Maturity Rate（DGS10）",
   url="https://fred.stlouisfed.org/series/DGS10",
   queried_at="2027-01-02T15:35:00+08:00", published_at="2026-12-30", period="2026-12-30",
   locator="2026-12-30 收盘 5.06%；12 月 28-30 日 5.04-5.07%",
   coverage=["risk_free_rate"],
   notes="作为股权成本的机会成本下限（美元无风险利率）。"),
 dict(id="SRC-SEMI", type="industry", name="SEMI 全球晶圆厂设备预测（2026 年 12 月更新）",
   title="SEMI projects global semiconductor equipment sales to reach record $182 billion in 2026",
   url="https://www.semi.org/en/news-media-press/semi-press-releases",
   queried_at="2027-01-02T13:10:00+08:00", published_at="2026-12-08", period="2025-2028",
   locator="WFE（晶圆制造设备）：2025 年 1,169 亿美元、2026 年 1,567 亿（+34.1%）、2027 年 +32.0%、2028 年 2,396 亿（+15.8%）；总设备：2026 年 1,820 亿（+35.1%）、2027 年 2,400 亿、2028 年 2,790 亿；测试设备 2026 年 177 亿、2028 年 279 亿；封装与组装 2026 年 77 亿、2028 年 112 亿",
   coverage=["行业规模","行业增速"]),
 dict(id="SRC-GS", type="media", name="财联社转引高盛半导体设备预测",
   title="高盛上调 2026-2028 年晶圆厂设备支出预测",
   url="https://www.cls.cn/",
   queried_at="2027-01-02T13:25:00+08:00", published_at="2026-12-04", period="2026-2028",
   locator="WFE 2026 年 1,550 亿、2027 年 2,180 亿、2028 年 2,810 亿美元；DRAM 480/720/970 亿；foundry 580/840/1,090 亿；台积电资本开支 640/850 亿美元",
   coverage=["行业规模","行业增速","DRAM 与逻辑拆分"],
   notes="媒体转引券商预测，结构与 SEMI 口径不同（含不同设备范围），只作交叉核对，不与 SEMI 相加。"),
 dict(id="SRC-ZACKS", type="industry", name="Zacks 一致预期（LRCX）",
   title="Lam Research consensus EPS estimates",
   url="https://www.zacks.com/stock/quote/LRCX/detailed-estimates",
   queried_at="2027-01-02T12:05:00+08:00", published_at="2026-12-31", period="FY2027-FY2028",
   locator="FY2027（至 2027 年 6 月）EPS 一致 9.62 美元（14 家，区间 9.36-10.00）；FY2028 11.96 美元（9 家，10.60-12.95）；同比 +65.58%／+24.30%",
   coverage=["eps_estimate"]),
 dict(id="SRC-NEXQUAL", type="industry", name="Nexqual 一致预期（LRCX）",
   title="Lam Research analyst consensus revenue and EPS",
   url="https://www.nexqual.com/stock/LRCX/forecast",
   queried_at="2027-01-02T12:15:00+08:00", published_at="2026-12-31", period="FY2027-FY2028",
   locator="FY2027 EPS 9.65、收入 353.9 亿美元（31 家）；FY2028 EPS 12.16、收入 423.6 亿美元（28 家）",
   coverage=["eps_estimate","revenue_estimate"]),
 dict(id="SRC-AINVEST", type="media", name="AInvest 一致预期与同业估值",
   title="Lam Research earnings estimate and peer multiples",
   url="https://www.ainvest.com/",
   queried_at="2027-01-02T12:25:00+08:00", published_at="2026-12-29", period="2026-12-29",
   locator="FY2027 一致收入 353 亿美元、EPS 9.63 美元；股价 181.22 美元时远期市盈率 17.8 倍、TTM 26.8 倍；同业 PE：AMAT 23.3、KLAC 34.5、ASML 34.1、Micron 6.3",
   coverage=["eps_estimate","revenue_estimate","peer_valuation"]),
 dict(id="SRC-TP", type="media", name="分析师目标价汇总（FundSpec 口径）",
   title="Lam Research price target consensus",
   url="https://funspec.com/stock/LRCX",
   queried_at="2027-01-02T12:40:00+08:00", published_at="2026-12-31", period="2026-12-31",
   locator="13 家机构目标价中位数 315 美元，区间 215-435 美元",
   coverage=["target_price"]),
 dict(id="SRC-AMEC", type="financial_skill", name="同花顺财务数据（中微公司 688012）",
   title="中微公司财报历史数据",
   url="https://basic.10jqka.com.cn/688012/finance.html",
   queried_at="2027-01-02T15:40:00+08:00", published_at="2026-04-30", period="FY2025",
   locator="2025 年报营业总收入 123.85 亿元、净利润 20.64 亿元、归母 21.11 亿元、ROE 9.30%；2024 年收入 90.65 亿元（+36.6%）",
   coverage=["中国同业收入与回报"],
   notes="中国刻蚀设备龙头，人民币口径，不与美元口径直接相加。"),
 dict(id="SRC-PEER-XBRL", type="regulator", name="SEC XBRL（AMAT、KLAC）",
   title="Applied Materials FY2026 与 KLA FY2026 财务科目",
   url="https://data.sec.gov/api/xbrl/companyfacts/CIK0000006951.json",
   queried_at="2027-01-02T11:30:00+08:00", published_at="2026-12-31", period="FY2026",
   locator="AMAT（截至 2026-10-25）收入 344.46 亿、毛利 172.19 亿、营业利润 110.87 亿、净利 100.88 亿、CFO 88.68 亿、研发 41.84 亿；KLA（截至 2026-06-30）收入 135.79 亿、净利 48.31 亿、CFO 41.43 亿、研发 15.32 亿",
   coverage=["同业收入","同业利润","同业现金流"]),
]

F = []
def add(**kw):
    kw.setdefault("category", "financial")
    kw.setdefault("confidence", "high")
    kw.setdefault("status", "reported")
    F.append(kw)

def fy(y, metric, suffix, value, unit, src, disclosed, field, label=None, status="reported",
       notes=None, calc=None, inputs=None, category=None):
    d = dict(id=f"F-FY{y}-{suffix}", name=f"FY{y} {label or metric}", label=f"FY{y} {label or metric}",
             metric=metric, value=value, unit=unit, period=f"FY{y}", period_type="FY",
             status=status, source_ids=[src], data_date=f"{y}-06-30", disclosed_at=disclosed,
             source_field=field)
    if notes: d["notes"] = notes
    if category: d["category"] = category
    if calc: d["calculation"] = {"formula": calc, "input_fact_ids": inputs or []}
    add(**d)

YRS = [2022, 2023, 2024, 2025, 2026]
DIS = {2022: "2022-08-12", 2023: "2023-08-11", 2024: "2024-08-13", 2025: "2025-08-12", 2026: "2026-08-11"}
REV = {2022: 17227.0, 2023: 17428.5, 2024: 14905.4, 2025: 18435.6, 2026: 23232.7}
GP = {2022: 7871.8, 2023: 7776.9, 2024: 7052.8, 2025: 8979.1, 2026: 11725.3}
OP = {2022: 5381.8, 2023: 5174.9, 2024: 4263.9, 2025: 5901.0, 2026: 8199.8}
NP = {2022: 4605.3, 2023: 4510.9, 2024: 3827.8, 2025: 5358.2, 2026: 7265.4}
EPS = {2022: 3.28, 2023: 3.32, 2024: 2.90, 2025: 4.15, 2026: 5.76}
PT = {2022: 5193.1, 2023: 5109.2, 2024: 4360.2, 2025: 5958.1, 2026: 8262.5}
IE = {2022: 184.8, 2023: 186.5, 2024: 185.2, 2025: 178.2, 2026: 156.9}
TX = {2022: 587.8, 2023: 598.3, 2024: 532.5, 2025: 599.9, 2026: 997.1}
DA = {2022: 333.7, 2023: 342.4, 2024: 359.7, 2025: 386.3, 2026: 441.5}
CAPEX = {2022: 546.0, 2023: 501.6, 2024: 396.7, 2025: 759.2, 2026: 966.4}
RD = {2022: 1604.2, 2023: 1727.2, 2024: 1902.4, 2025: 2096.4, 2026: 2375.9}
SGA = {2022: 885.7, 2023: 832.8, 2024: 868.2, 2025: 981.7, 2026: 1149.6}
CFO = {2022: 3099.7, 2023: 5178.9, 2024: 4652.3, 2025: 6173.3, 2026: 5857.7}
CFI = {2022: 612.3, 2023: -534.6, 2024: -370.6, 2025: -708.1, 2026: -922.2}
CFF = {2022: -4578.9, 2023: -2830.7, 2024: -3995.8, 2025: -4936.6, 2026: -5717.8}
EQ = {2022: 6278.0, 2023: 8210.0, 2024: 8539.0, 2025: 9862.0, 2026: 12471.0}
TA = {2022: 17196.0, 2023: 18782.0, 2024: 18745.0, 2025: 21345.0, 2026: 23530.0}
TL = {2022: 10917.0, 2023: 10571.0, 2024: 10205.0, 2025: 11484.0, 2026: 11059.0}
CASH = {2022: 3522.0, 2023: 5337.0, 2024: 5848.0, 2025: 6391.0, 2026: 5579.0}
AR = {2022: 4314.0, 2023: 2823.0, 2024: 2519.0, 2025: 3378.0, 2026: 5340.0}
INV = {2022: 3966.0, 2023: 4816.0, 2024: 4218.0, 2025: 4308.0, 2026: 4276.0}
GW = {2022: 1515.0, 2023: 1622.0, 2024: 1600.0, 2025: 1630.0, 2026: 1630.0}
PPE = {2022: 1605.0, 2023: 1803.0, 2024: 2130.0, 2025: 2406.0, 2026: 2936.0}
LTD = {2022: 4998.0, 2023: 5003.0, 2024: 4479.0, 2025: 3730.0, 2026: 3730.0}
DEFREV = {2022: 1572.0, 2023: 1695.0, 2024: 1418.0, 2025: 2566.0, 2026: 2279.0}
AP = {2022: 1011.0, 2023: 471.0, 2024: 614.0, 2025: 854.0, 2026: 1302.0}
DIV = {2022: 815.3, 2023: 907.9, 2024: 1018.9, 2025: 1149.5, 2026: 1270.6}
BB = {2022: 3865.7, 2023: 2017.0, 2024: 2842.8, 2025: 3422.3, 2026: 3851.3}
SRCMAP = {2022: "SRC-10K24", 2023: "SRC-10K24", 2024: "SRC-10K25", 2025: "SRC-10K25", 2026: "SRC-10K26"}

for y in YRS:
    s = SRCMAP[y]; dis = DIS[y]
    fy(y, "revenue", "REV", REV[y], "USD_million", s, dis, "Revenue", "营业收入")
    prev = REV.get(y - 1) if y - 1 in REV else 14626.1
    fy(y, "revenue_yoy", "REVYOY", round(REV[y] / prev - 1, 4), "ratio", s, dis, "Revenue growth",
       "营收同比", status="calculated", calc=f"FY{y} 营业收入 ÷ 上一财年营业收入 − 1",
       inputs=[f"F-FY{y}-REV", f"F-FY{y-1}-REV"] if y - 1 in REV else [f"F-FY{y}-REV"],
       notes=("上一财年（FY2021，截至 2021-06-27）收入 14,626.1 百万美元，取自 FY2022 10-K 比较列" if y == 2022 else None))
    fy(y, "gross_margin", "GM", round(GP[y] / REV[y], 4), "ratio", s, dis, "Gross profit / Revenue", "毛利率",
       status="calculated", calc="毛利 ÷ 营业收入", inputs=[f"F-FY{y}-GP", f"F-FY{y}-REV"])
    fy(y, "net_margin", "NM", round(NP[y] / REV[y], 4), "ratio", s, dis, "Net income / Revenue", "净利率",
       status="calculated", calc="净利润 ÷ 营业收入", inputs=[f"F-FY{y}-NP", f"F-FY{y}-REV"])
    fy(y, "debt_to_assets", "DTA", round(TL[y] / TA[y], 4), "ratio", s, dis, "Total liabilities / Total assets", "资产负债率",
       status="calculated", calc="总负债 ÷ 总资产", inputs=[f"F-FY{y}-TL", f"F-FY{y}-TA"])
    if y == 2022:
        roe_v, roe_note = round(NP[y] / EQ[y], 4), "按期末权益计算；FY2021 期末权益未在本轮取数范围，不采用期初期末均值口径"
    else:
        roe_v, roe_note = round(NP[y] / ((EQ[y] + EQ[y - 1]) / 2), 4), "按期初期末平均权益计算"
    fy(y, "roe", "ROE", roe_v, "ratio", s, dis, "Net income / average equity", "净资产收益率",
       status="calculated", calc="净利润 ÷ 平均股东权益", inputs=[f"F-FY{y}-NP", f"F-FY{y}-EQ"], notes=roe_note)
    fy(y, "adjusted_net_profit", "ADJNP", None, "USD_million", s, dis, None, "扣非净利润",
       status="not_applicable",
       notes="美股无 A 股扣非净利润口径；公司 Non-GAAP 稀释 EPS 与 GAAP 差异主要来自股份支付与并购摊销，本轮未逐项还原，故不登记该指标")
    fy(y, "cfo", "CFO", CFO[y], "USD_million", s, dis, "Net cash provided by operating activities", "经营活动现金流")
    fy(y, "cfi", "CFI", CFI[y], "USD_million", s, dis, "Net cash provided by (used in) investing activities", "投资活动现金流")
    fy(y, "cff", "CFF", CFF[y], "USD_million", s, dis, "Net cash provided by (used in) financing activities", "筹资活动现金流")
    fy(y, "gross_profit", "GP", GP[y], "USD_million", s, dis, "Gross profit", "毛利")
    fy(y, "operating_profit", "OP", OP[y], "USD_million", s, dis, "Income from operations", "营业利润")
    fy(y, "net_profit_parent", "NP", NP[y], "USD_million", s, dis, "Net income", "净利润",
       notes="无少数股东，净利润即归母")
    fy(y, "eps", "EPS", EPS[y], "USD_per_share", s, dis, "Net income per share-diluted", "摊薄每股收益",
       notes=("FY2022 财报原披露 32.75 美元，2024 年 10 月 1 拆 10 后按 3.28 美元重述；本轮统一用拆股后口径" if y == 2022 else None))
    fy(y, "pretax_profit", "PT", PT[y], "USD_million", s, dis, "Income before income taxes", "税前利润")
    fy(y, "interest_expense", "IE", IE[y], "USD_million", s, dis, "Interest expense, net (nonoperating)", "利息费用")
    fy(y, "income_tax_expense", "TX", TX[y], "USD_million", s, dis, "Provision for income taxes", "所得税费用")
    fy(y, "depreciation_amortization", "DA", DA[y], "USD_million", s, dis, "Depreciation and amortization", "折旧摊销")
    fy(y, "capex", "CAPEX", CAPEX[y], "USD_million", s, dis, "Payments to acquire productive assets", "资本开支")
    fy(y, "rd_expense", "RD", RD[y], "USD_million", s, dis, "Research and development", "研发费用")
    fy(y, "sga_expense", "SGA", SGA[y], "USD_million", s, dis, "Selling, general and administrative", "销售管理费用")
    fy(y, "equity_total", "EQ", EQ[y], "USD_million", s, dis, "Total stockholders' equity", "股东权益")
    fy(y, "total_assets", "TA", TA[y], "USD_million", s, dis, "Total assets", "总资产")
    fy(y, "total_liabilities", "TL", TL[y], "USD_million", s, dis, "Total liabilities", "总负债")
    fy(y, "cash", "CASH", CASH[y], "USD_million", s, dis, "Cash and cash equivalents", "现金及等价物")
    fy(y, "receivables", "AR", AR[y], "USD_million", s, dis, "Accounts receivable, net", "应收账款")
    fy(y, "inventory", "INV", INV[y], "USD_million", s, dis, "Inventories, net", "存货")
    fy(y, "goodwill", "GW", GW[y], "USD_million", s, dis, "Goodwill", "商誉")
    fy(y, "ppe_net", "PPE", PPE[y], "USD_million", s, dis, "Property and equipment, net", "净固定资产")
    fy(y, "interest_bearing_debt", "DEBT", LTD[y], "USD_million", s, dis, "Long-term debt and finance lease obligations", "有息债务",
       notes="公司无短期银行借款与商业票据，长期债务即全部有息债务；经营租赁负债不列入")
    fy(y, "deferred_revenue_current", "DEFREV", DEFREV[y], "USD_million", s, dis, "Deferred revenue, current", "递延收入（流动）")
    fy(y, "accounts_payable", "AP", AP[y], "USD_million", s, dis, "Accounts payable", "应付账款")
    fy(y, "dividends", "DIV", DIV[y], "USD_million", s, dis, "Cash dividends paid", "现金股息")
    fy(y, "buyback", "BB", BB[y], "USD_million", s, dis, "Treasury stock purchases", "股票回购")

# 派生：EBIT / NOPAT / 投入资本 / ROIC / 增量回报
for y in YRS:
    ebit = PT[y] + IE[y]
    add(id=f"F-FY{y}-EBIT", name=f"FY{y} EBIT（税前利润＋利息费用）", label=f"FY{y} EBIT", metric="ebit",
        value=round(ebit, 1), unit="USD_million", period=f"FY{y}", period_type="FY", status="calculated",
        source_ids=[SRCMAP[y]], data_date=f"{y}-06-30", disclosed_at=DIS[y],
        calculation={"formula": "pretax_profit + interest_expense", "input_fact_ids": [f"F-FY{y}-PT", f"F-FY{y}-IE"]})
    etr = TX[y] / PT[y]
    add(id=f"F-FY{y}-ETR", name=f"FY{y} 有效税率", label=f"FY{y} 有效税率", metric="effective_tax_rate",
        value=round(etr, 4), unit="ratio", period=f"FY{y}", period_type="FY", status="calculated",
        source_ids=[SRCMAP[y]], data_date=f"{y}-06-30", disclosed_at=DIS[y],
        calculation={"formula": "income_tax_expense / pretax_profit", "input_fact_ids": [f"F-FY{y}-TX", f"F-FY{y}-PT"]})
    add(id=f"F-FY{y}-NOPAT", name=f"FY{y} NOPAT", label=f"FY{y} NOPAT", metric="nopat",
        value=round(ebit * (1 - etr), 1), unit="USD_million", period=f"FY{y}", period_type="FY", status="calculated",
        source_ids=[SRCMAP[y]], data_date=f"{y}-06-30", disclosed_at=DIS[y],
        calculation={"formula": "EBIT × (1 − 有效税率)", "input_fact_ids": [f"F-FY{y}-EBIT", f"F-FY{y}-ETR"]})
    add(id=f"F-FY{y}-IC", name=f"FY{y} 投入资本（权益＋有息债务−现金）", label=f"FY{y} 投入资本", metric="invested_capital",
        value=round(EQ[y] + LTD[y] - CASH[y], 1), unit="USD_million", period=f"FY{y}", period_type="FY", status="calculated",
        source_ids=[SRCMAP[y]], data_date=f"{y}-06-30", disclosed_at=DIS[y],
        calculation={"formula": "equity_total + interest_bearing_debt − cash",
                     "input_fact_ids": [f"F-FY{y}-EQ", f"F-FY{y}-DEBT", f"F-FY{y}-CASH"]})

for y in (2023, 2024, 2025, 2026):
    ic0 = EQ[y - 1] + LTD[y - 1] - CASH[y - 1]
    ic1 = EQ[y] + LTD[y] - CASH[y]
    nopat = (PT[y] + IE[y]) * (1 - TX[y] / PT[y])
    add(id=f"F-FY{y}-ROIC", name=f"FY{y} ROIC（NOPAT ÷ 平均投入资本）", label=f"FY{y} ROIC", metric="roic",
        value=round(nopat / ((ic0 + ic1) / 2), 4), unit="ratio", period=f"FY{y}", period_type="FY", status="calculated",
        source_ids=[SRCMAP[y]], data_date=f"{y}-06-30", disclosed_at=DIS[y],
        calculation={"formula": "nopat / 平均 invested_capital", "input_fact_ids": [f"F-FY{y}-NOPAT", f"F-FY{y}-IC"]},
        notes=f"平均投入资本 {round((ic0+ic1)/2,1):,.1f}（期初 {round(ic0,1):,.1f}、期末 {round(ic1,1):,.1f}）；投入资本小是因为现金多、应付与递延收入构成负营运资本")

n22 = (PT[2022] + IE[2022]) * (1 - TX[2022] / PT[2022])
n26 = (PT[2026] + IE[2026]) * (1 - TX[2026] / PT[2026])
ic22 = EQ[2022] + LTD[2022] - CASH[2022]
ic26 = EQ[2026] + LTD[2026] - CASH[2026]
add(id="F-INC-ROIC", name="FY2022-FY2026 增量投入资本回报", label="增量 ROIC", metric="incremental_roic",
    value=round((n26 - n22) / (ic26 - ic22), 4), unit="ratio", period="FY2022-FY2026", period_type="FY",
    status="calculated", source_ids=["SRC-10K24", "SRC-10K26"], data_date="2026-06-28", disclosed_at=DIS[2026],
    calculation={"formula": "(期末 NOPAT − 期初 NOPAT) / (期末投入资本 − 期初投入资本)",
                 "input_fact_ids": ["F-FY2026-NOPAT", "F-FY2022-IC", "F-FY2026-IC"]},
    notes="四年窗口；增量投入资本 2,868，增量 NOPAT 2,651，接近 1:1")

# 季度与 TTM
add(id="F-Q1FY27-REV", name="FY2027 Q1 营业收入", label="FY2027 Q1 营业收入", metric="revenue", value=8219.4,
    unit="USD_million", period="2026Q3", period_type="Q", source_ids=["SRC-10Q1Q27"], data_date="2026-09-27",
    disclosed_at="2026-11-05", source_field="Revenue",
    notes="环比 +22.3%（Q4 FY2026 6,722.2）、同比 +54.4%（Q1 FY2026 5,324.2）")
add(id="F-Q1FY27-GP", name="FY2027 Q1 毛利", label="FY2027 Q1 毛利", metric="gross_profit", value=4298.9,
    unit="USD_million", period="2026Q3", period_type="Q", source_ids=["SRC-10Q1Q27"], data_date="2026-09-27",
    disclosed_at="2026-11-05", source_field="Gross profit", notes="毛利率 52.3%")
add(id="F-Q1FY27-OP", name="FY2027 Q1 营业利润", label="FY2027 Q1 营业利润", metric="operating_profit", value=3283.7,
    unit="USD_million", period="2026Q3", period_type="Q", source_ids=["SRC-10Q1Q27"], data_date="2026-09-27",
    disclosed_at="2026-11-05", source_field="Income from operations", notes="营业利润率 40.0%")
add(id="F-Q1FY27-NP", name="FY2027 Q1 净利润", label="FY2027 Q1 净利润", metric="net_profit_parent", value=2753.1,
    unit="USD_million", period="2026Q3", period_type="Q", source_ids=["SRC-10Q1Q27"], data_date="2026-09-27",
    disclosed_at="2026-11-05", source_field="Net income")
add(id="F-Q1FY27-EPS", name="FY2027 Q1 摊薄 EPS", label="FY2027 Q1 摊薄 EPS", metric="eps", value=2.19,
    unit="USD_per_share", period="2026Q3", period_type="Q", source_ids=["SRC-10Q1Q27"], data_date="2026-09-27",
    disclosed_at="2026-11-05", source_field="Net income per share-diluted")
add(id="F-Q1FY27-CFO", name="FY2027 Q1 经营活动现金流", label="FY2027 Q1 经营现金流", metric="cfo", value=3497.7,
    unit="USD_million", period="2026Q3", period_type="Q", source_ids=["SRC-10Q1Q27"], data_date="2026-09-27",
    disclosed_at="2026-11-05", source_field="Net cash provided by operating activities")
add(id="F-Q1FY27-CAPEX", name="FY2027 Q1 资本开支", label="FY2027 Q1 资本开支", metric="capex", value=257.7,
    unit="USD_million", period="2026Q3", period_type="Q", source_ids=["SRC-10Q1Q27"], data_date="2026-09-27",
    disclosed_at="2026-11-05", source_field="Payments to acquire productive assets")
add(id="F-Q1FY27-DA", name="FY2027 Q1 折旧摊销", label="FY2027 Q1 折旧摊销", metric="depreciation_amortization",
    value=122.1, unit="USD_million", period="2026Q3", period_type="Q", source_ids=["SRC-10Q1Q27"],
    data_date="2026-09-27", disclosed_at="2026-11-05", source_field="Depreciation and amortization")
add(id="F-Q1FY27-RD", name="FY2027 Q1 研发费用", label="FY2027 Q1 研发费用", metric="rd_expense", value=666.4,
    unit="USD_million", period="2026Q3", period_type="Q", source_ids=["SRC-10Q1Q27"], data_date="2026-09-27",
    disclosed_at="2026-11-05", source_field="Research and development", notes="占收入 8.1%")
add(id="F-Q1FY26-REV", name="FY2026 Q1 营业收入", label="FY2026 Q1 营业收入", metric="revenue", value=5324.2,
    unit="USD_million", period="2025Q3", period_type="Q", source_ids=["SRC-10Q1Q27"], data_date="2025-09-28",
    disclosed_at="2025-11-06", source_field="Revenue", notes="上一年同期季，用于 TTM 与同比")
add(id="F-Q1FY26-NP", name="FY2026 Q1 净利润", label="FY2026 Q1 净利润", metric="net_profit_parent", value=1568.7,
    unit="USD_million", period="2025Q3", period_type="Q", source_ids=["SRC-10Q1Q27"], data_date="2025-09-28",
    disclosed_at="2025-11-06", source_field="Net income")
add(id="F-Q1FY26-CFO", name="FY2026 Q1 经营活动现金流", label="FY2026 Q1 经营现金流", metric="cfo", value=1779.0,
    unit="USD_million", period="2025Q3", period_type="Q", source_ids=["SRC-10Q1Q27"], data_date="2025-09-28",
    disclosed_at="2025-11-06", source_field="Net cash provided by operating activities")
add(id="F-Q1FY26-CAPEX", name="FY2026 Q1 资本开支", label="FY2026 Q1 资本开支", metric="capex", value=185.1,
    unit="USD_million", period="2025Q3", period_type="Q", source_ids=["SRC-10Q1Q27"], data_date="2025-09-28",
    disclosed_at="2025-11-06", source_field="Payments to acquire productive assets")
add(id="F-Q2FY27-GUIDE", name="FY2027 Q2 收入指引中值", label="FY2027 Q2 收入指引", metric="revenue_guidance",
    value=8600.0, unit="USD_million", period="2026Q4", period_type="Q", source_ids=["SRC-PRQ1Q27"],
    data_date="2026-10-28", disclosed_at="2026-10-28", category="operating",
    notes="86 亿美元 ±4 亿；毛利率指引 52.5%±1 个点、营业利润率 40.5%±1 个点、EPS 2.33 美元 ±0.10、摊薄股数 12.53 亿")
add(id="F-Q1FY27-MIX", name="FY2027 Q1 地区收入结构", label="FY2027 Q1 地区结构", metric="revenue_mix",
    value=0.35, unit="ratio", period="2026Q3", period_type="Q", source_ids=["SRC-PRQ1Q27"],
    data_date="2026-09-27", disclosed_at="2026-10-28", category="operating",
    notes="中国 35%、韩国 20%、台湾 18%、日本 9%、美国 8%、东南亚 6%、欧洲 4%")

add(id="F-Q1-CASH", name="2026-09-27 现金及等价物", label="2026-09-27 现金", metric="cash", value=7437.4,
    unit="USD_million", period="2026Q3", period_type="Q", source_ids=["SRC-10Q1Q27"], data_date="2026-09-27",
    disclosed_at="2026-11-05", source_field="Cash and cash equivalents")
add(id="F-Q1-DEBT", name="2026-09-27 长期债务", label="2026-09-27 有息债务", metric="interest_bearing_debt", value=3732.0,
    unit="USD_million", period="2026Q3", period_type="Q", source_ids=["SRC-10Q1Q27"], data_date="2026-09-27",
    disclosed_at="2026-11-05", source_field="Long-term debt and finance lease obligations")
add(id="F-Q1-EQ", name="2026-09-27 股东权益", label="2026-09-27 股东权益", metric="equity_total", value=13908.5,
    unit="USD_million", period="2026Q3", period_type="Q", source_ids=["SRC-10Q1Q27"], data_date="2026-09-27",
    disclosed_at="2026-11-05", source_field="Total stockholders' equity")
add(id="F-Q1-TA", name="2026-09-27 总资产", label="2026-09-27 总资产", metric="total_assets", value=26353.1,
    unit="USD_million", period="2026Q3", period_type="Q", source_ids=["SRC-10Q1Q27"], data_date="2026-09-27",
    disclosed_at="2026-11-05", source_field="Total assets")
add(id="F-Q1-TL", name="2026-09-27 总负债", label="2026-09-27 总负债", metric="total_liabilities", value=12444.6,
    unit="USD_million", period="2026Q3", period_type="Q", source_ids=["SRC-10Q1Q27"], data_date="2026-09-27",
    disclosed_at="2026-11-05", source_field="Total liabilities")
add(id="F-Q1-AR", name="2026-09-27 应收账款", label="2026-09-27 应收账款", metric="receivables", value=5658.4,
    unit="USD_million", period="2026Q3", period_type="Q", source_ids=["SRC-10Q1Q27"], data_date="2026-09-27",
    disclosed_at="2026-11-05", source_field="Accounts receivable, net",
    notes="较 FY2026 末 5,340 再增 318；应收周转天数从 FY2025 的 62 天升到 FY2026 的 68 天")
add(id="F-Q1-INV", name="2026-09-27 存货", label="2026-09-27 存货", metric="inventory", value=4550.5,
    unit="USD_million", period="2026Q3", period_type="Q", source_ids=["SRC-10Q1Q27"], data_date="2026-09-27",
    disclosed_at="2026-11-05", source_field="Inventories, net")
add(id="F-Q1-SHARES", name="发行在外股本（2026-09-27）", label="总股本", metric="total_shares", value=1249145000,
    unit="shares", period="2026Q3", period_type="Q", source_ids=["SRC-10Q1Q27"], data_date="2026-09-27",
    disclosed_at="2026-11-05", source_field="Shares outstanding")

add(id="F-TTM-REV", name="TTM 营业收入", label="TTM 营业收入", metric="revenue", value=26127.9, unit="USD_million",
    period="TTM2026Q3", period_type="TTM", status="calculated", source_ids=["SRC-10K26", "SRC-10Q1Q27"],
    data_date="2026-09-27", disclosed_at="2026-11-05",
    calculation={"formula": "FY2026 − Q1 FY2026 + Q1 FY2027（其余三季取 FY2026 同季）",
                 "input_fact_ids": ["F-FY2026-REV", "F-Q1FY26-REV", "F-Q1FY27-REV"]},
    notes="5,344.8 + 5,841.5 + 6,722.2 + 8,219.4")
add(id="F-TTM-NP", name="TTM 净利润", label="TTM 净利润", metric="net_profit_parent", value=8449.8, unit="USD_million",
    period="TTM2026Q3", period_type="TTM", status="calculated", source_ids=["SRC-10K26", "SRC-10Q1Q27"],
    data_date="2026-09-27", disclosed_at="2026-11-05",
    calculation={"formula": "四季净利润加总", "input_fact_ids": ["F-FY2026-NP", "F-Q1FY26-NP", "F-Q1FY27-NP"]},
    notes="1,594.0 + 1,825.5 + 2,277.2 + 2,753.1")
add(id="F-TTM-EPS", name="TTM 摊薄 EPS", label="TTM 摊薄 EPS", metric="eps", value=6.75, unit="USD_per_share",
    period="TTM2026Q3", period_type="TTM", status="calculated", source_ids=["SRC-10K26", "SRC-10Q1Q27"],
    data_date="2026-09-27", disclosed_at="2026-11-05",
    calculation={"formula": "四季摊薄 EPS 加总", "input_fact_ids": ["F-TTM-NP"]},
    notes="1.27 + 1.47 + 1.82 + 2.19；按 TTM 净利 8,449.8 ÷ 期末股本 1,249.1 得 6.76，取 6.75")
add(id="F-TTM-CFO", name="TTM 经营活动现金流", label="TTM 经营现金流", metric="cfo", value=7576.4,
    unit="USD_million", period="TTM2026Q3", period_type="TTM", status="calculated",
    source_ids=["SRC-10K26", "SRC-10Q1Q27"], data_date="2026-09-27", disclosed_at="2026-11-05",
    calculation={"formula": "FY2026 − Q1 FY2026 + Q1 FY2027", "input_fact_ids": ["F-FY2026-CFO", "F-Q1FY26-CFO", "F-Q1FY27-CFO"]},
    notes="5,857.7 − 1,779.0 + 3,497.7")
add(id="F-TTM-CAPEX", name="TTM 资本开支", label="TTM 资本开支", metric="capex", value=1039.0,
    unit="USD_million", period="TTM2026Q3", period_type="TTM", status="calculated",
    source_ids=["SRC-10K26", "SRC-10Q1Q27"], data_date="2026-09-27", disclosed_at="2026-11-05",
    calculation={"formula": "FY2026 − Q1 FY2026 + Q1 FY2027", "input_fact_ids": ["F-FY2026-CAPEX", "F-Q1FY26-CAPEX", "F-Q1FY27-CAPEX"]},
    notes="966.4 − 185.1 + 257.7")
add(id="F-TTM-FCF", name="TTM 自由现金流", label="TTM 自由现金流", metric="fcf", value=6537.4, unit="USD_million",
    period="TTM2026Q3", period_type="TTM", status="calculated", source_ids=["SRC-10K26", "SRC-10Q1Q27"],
    data_date="2026-09-27", disclosed_at="2026-11-05",
    calculation={"formula": "cfo − capex", "input_fact_ids": ["F-TTM-CFO", "F-TTM-CAPEX"]},
    notes="自由现金流率 25.0%，TTM 自由现金流收益率 3.04%（按市值 2,152.2 亿美元）")

# 业务结构
add(id="F-SYS-SALES", name="FY2026 系统收入", label="FY2026 系统收入", metric="systems_revenue", value=14885.5,
    unit="USD_million", period="FY2026", period_type="FY", source_ids=["SRC-10K26"], data_date="2026-06-28",
    disclosed_at="2026-08-11", category="operating", source_field="Systems revenue",
    notes="占总收入 64.1%，同比 +29.5%；设备交付确认，受客户资本开支节奏直接影响")
add(id="F-CSBG-SALES", name="FY2026 客户支持及其他收入", label="FY2026 客户支持收入", metric="csbg_revenue", value=8347.2,
    unit="USD_million", period="FY2026", period_type="FY", source_ids=["SRC-10K26"], data_date="2026-06-28",
    disclosed_at="2026-08-11", category="operating", source_field="Customer support-related and other revenue",
    notes="占 35.9%，同比 +20.2%；含备件、升级、服务合同，与装机量挂钩、周期性弱于系统收入")
add(id="F-MKT-FOUNDRY", name="FY2026 晶圆代工占收入", label="FY2026 代工占比", metric="market_mix", value=0.54,
    unit="ratio", period="FY2026", period_type="FY", source_ids=["SRC-10K26"], data_date="2026-06-28",
    disclosed_at="2026-08-11", category="operating", notes="代工 54%（同比 +900bp）、存储 39%（−300bp）、逻辑与 IDM 7%（−800bp）")
add(id="F-MKT-MEMORY", name="FY2026 存储占收入", label="FY2026 存储占比", metric="market_mix", value=0.39,
    unit="ratio", period="FY2026", period_type="FY", source_ids=["SRC-10K26"], data_date="2026-06-28",
    disclosed_at="2026-08-11", category="operating", notes="含 DRAM 与 3D NAND；QLC/层数竞赛与 HBM 扩产是主要驱动")
add(id="F-CN-SHARE", name="FY2026 中国地区收入占比", label="中国收入占比", metric="china_revenue_share", value=0.338,
    unit="ratio", period="FY2026", period_type="FY", source_ids=["SRC-10K26"], data_date="2026-06-28",
    disclosed_at="2026-08-11", category="operating", notes="中国 78.60 亿美元（33.8%）、台湾 52.23 亿（22.5%）、韩国 45.05 亿（19.4%）、日本 21.71 亿（9.3%）、美国 15.29 亿（6.6%）")
add(id="F-CUST-CONC", name="FY2026 前四大客户合计占比", label="客户集中度", metric="customer_concentration",
    value=0.55, unit="ratio", period="FY2026", period_type="FY", source_ids=["SRC-10K26"], data_date="2026-06-28",
    disclosed_at="2026-08-11", category="operating",
    notes="四家客户分别占 16%、15%、12%、12%（合计 55%）；FY2025 两家 17%/15%、FY2024 一家 17%；公司点名 Micron、Samsung、SK hynix、TSMC 为最重要客户")
add(id="F-DEFREV-TOTAL", name="FY2026 递延收入合计", label="FY2026 递延收入", metric="deferred_revenue", value=2434.0,
    unit="USD_million", period="FY2026", period_type="FY", source_ids=["SRC-10K26"], data_date="2026-06-28",
    disclosed_at="2026-08-11", category="operating", notes="1 年内 1,798.1、1-3 年 460.7、3 年以上 175.2；10-K 未披露在手订单金额")
add(id="F-EMPLOYEES", name="员工人数（2026 年 8 月）", label="员工人数", metric="employees", value=23300,
    unit="count", period="FY2026", period_type="FY", source_ids=["SRC-10K26"], data_date="2026-08-04",
    disclosed_at="2026-08-11", category="operating", notes="约 7,300 人在美国以外；研发人员占比高")
add(id="F-BUYBACK-AUTH", name="股票回购授权剩余额度", label="回购授权余额", metric="buyback_authorization",
    value=3032.0, unit="USD_million", period="2026Q3", period_type="Q", source_ids=["SRC-10Q1Q27"],
    data_date="2026-09-27", disclosed_at="2026-11-05",
    notes="2024 年 5 月追加 100 亿美元授权；Q1 FY2027 回购 10.107 亿美元、均价 329.17 美元（含 10 亿美元加速回购）")
add(id="F-DPS", name="FY2026 每股股息", label="FY2026 每股股息", metric="dividend_per_share", value=1.01,
    unit="USD_per_share", period="FY2026", period_type="FY", source_ids=["SRC-10K26"], data_date="2026-06-28",
    disclosed_at="2026-08-11", notes="全年派息 12.71 亿美元 ÷ 摊薄股数 12.611 亿；Q1 FY2027 季度股息 0.33 美元（上年同期 0.26）")
add(id="F-CEO-PAY", name="CEO FY2026 总薪酬", label="CEO 总薪酬", metric="ceo_compensation", value=40.35,
    unit="USD_million", period="FY2026", period_type="FY", source_ids=["SRC-DEF14A26"], data_date="2026-06-28",
    disclosed_at="2026-09-28", category="governance", notes="40,354,475 美元；员工中位数 80,764 美元")
add(id="F-PAY-RATIO", name="CEO 薪酬比", label="薪酬比", metric="pay_ratio", value=500, unit="x",
    period="FY2026", period_type="FY", source_ids=["SRC-DEF14A26"], data_date="2026-06-28",
    disclosed_at="2026-09-28", category="governance")
add(id="F-BLACKROCK", name="BlackRock 持股比例", label="BlackRock 持股", metric="ownership_share", value=0.0941,
    unit="ratio", period="2026Q3", period_type="Q", source_ids=["SRC-DEF14A26"], data_date="2026-09-28",
    disclosed_at="2026-09-28", category="governance", notes="Vanguard 7.48%（2026-03-31 持有 93,575,293 股）；无控股股东与实际控制人，非国有控股")
add(id="F-CEO-SHARES", name="CEO 持股数", label="CEO 持股", metric="insider_holding", value=1535779,
    unit="shares", period="FY2026", period_type="FY", source_ids=["SRC-DEF14A26"], data_date="2026-09-28",
    disclosed_at="2026-09-28", category="governance", notes="占总股本约 0.12%；CEO 与董事长分设，董事长 Abhijit Y. Talwalkar 为独立董事")
add(id="F-INDUSTRY-WFE25", name="2025 年全球晶圆厂设备支出", label="2025 WFE", metric="industry_size", value=116900.0,
    unit="USD_million", period="FY2025", period_type="FY", source_ids=["SRC-SEMI"], data_date="2025-12-31",
    disclosed_at="2026-12-08", category="operating")
add(id="F-INDUSTRY-WFE26", name="2026 年全球晶圆厂设备支出（SEMI 预测）", label="2026 WFE", metric="industry_size",
    value=156700.0, unit="USD_million", period="FY2026", period_type="FY", source_ids=["SRC-SEMI"],
    data_date="2026-12-08", disclosed_at="2026-12-08", category="operating", notes="同比 +34.1%，较年中 1,439 亿上调；2027 年 +32.0%、2028 年 2,396 亿（+15.8%）")
add(id="F-INDUSTRY-TOTAL26", name="2026 年全球半导体设备总支出", label="2026 总设备", metric="industry_size",
    value=182000.0, unit="USD_million", period="FY2026", period_type="FY", source_ids=["SRC-SEMI"],
    data_date="2026-12-08", disclosed_at="2026-12-08", category="operating",
    notes="含 WFE 1,567 亿、测试 177 亿、封装组装 77 亿；2027 年 2,400 亿、2028 年 2,790 亿")
add(id="F-INDUSTRY-GS26", name="2026 年 WFE（高盛口径）", label="2026 WFE 高盛", metric="industry_size",
    value=155000.0, unit="USD_million", period="FY2026", period_type="FY", source_ids=["SRC-GS"],
    data_date="2026-12-04", disclosed_at="2026-12-04", category="operating",
    notes="2027 年 2,180 亿、2028 年 2,810 亿；DRAM 480/720/970 亿；foundry 580/840/1,090 亿")
add(id="F-IF-REV27", name="FY2027 一致预期收入", label="FY2027 一致收入", metric="revenue_estimate", value=35390.0,
    unit="USD_million", period="FY2027", period_type="FY", source_ids=["SRC-NEXQUAL"], data_date="2026-12-31",
    disclosed_at="2026-12-31", category="operating", notes="31 家机构；AInvest 口径 353 亿美元，两家一致")
add(id="F-IF-EPS27", name="FY2027 一致预期 EPS", label="FY2027 一致 EPS", metric="eps_estimate", value=9.62,
    unit="USD_per_share", period="FY2027", period_type="FY", source_ids=["SRC-ZACKS"], data_date="2026-12-31",
    disclosed_at="2026-12-31", notes="14 家，区间 9.36-10.00；Nexqual 9.65、AInvest 9.63")
add(id="F-IF-REV28", name="FY2028 一致预期收入", label="FY2028 一致收入", metric="revenue_estimate", value=42360.0,
    unit="USD_million", period="FY2028", period_type="FY", source_ids=["SRC-NEXQUAL"], data_date="2026-12-31",
    disclosed_at="2026-12-31", category="operating", notes="28 家机构，较 FY2027 +19.7%")
add(id="F-IF-EPS28", name="FY2028 一致预期 EPS", label="FY2028 一致 EPS", metric="eps_estimate", value=11.96,
    unit="USD_per_share", period="FY2028", period_type="FY", source_ids=["SRC-ZACKS"], data_date="2026-12-31",
    disclosed_at="2026-12-31", notes="9 家，区间 10.60-12.95；Nexqual 12.16")
add(id="F-IF-TP", name="分析师目标价中位数", label="目标价中位数", metric="target_price", value=315.0,
    unit="USD_per_share", period="2026-12-31", period_type="POINT", source_ids=["SRC-TP"], data_date="2026-12-31",
    disclosed_at="2026-12-31", category="market", notes="13 家机构，区间 215-435 美元")

# 行情
add(id="F-PRICE", name="收盘价（2026-12-31）", label="收盘价", metric="price", value=PRICE, unit="USD_per_share",
    period="2026-12-31", period_type="POINT", source_ids=["SRC-THS-PR"], data_date="2026-12-31",
    disclosed_at="2026-12-31", category="market")
add(id="F-MCAP", name="总市值（2026-12-31）", label="总市值", metric="market_cap", value=MCAP, unit="USD",
    period="2026-12-31", period_type="POINT", status="calculated", source_ids=["SRC-THS-PR", "SRC-10Q1Q27"],
    data_date="2026-12-31", disclosed_at="2026-12-31", category="market",
    calculation={"formula": "price × total_shares", "input_fact_ids": ["F-PRICE", "F-Q1-SHARES"]},
    notes=f"172.29 × 1,249,145,000 = {MCAP:,.0f} 美元；同花顺披露总市值 2,152.20 亿美元，差异来自股本取整")
add(id="F-PE", name="市盈率（TTM）", label="PE TTM", metric="pe_ttm", value=25.47, unit="x", period="2026-12-31",
    period_type="POINT", source_ids=["SRC-THS-PR"], data_date="2026-12-31", disclosed_at="2026-12-31",
    category="market", notes="同花顺口径；按 TTM 净利 84.50 亿与市值 2,152.2 亿计算同为 25.5 倍")
add(id="F-PB", name="市净率", label="PB", metric="pb", value=15.47, unit="x", period="2026-12-31",
    period_type="POINT", source_ids=["SRC-THS-PR"], data_date="2026-12-31", disclosed_at="2026-12-31",
    category="market", notes="权益 139.09 亿美元，PB 高是因为多年回购把权益压得很薄")
add(id="F-52W-HIGH", name="近 52 周最高价", label="52 周最高价", metric="price_52w_high", value=396.30,
    unit="USD_per_share", period="2026-12-31", period_type="POINT", source_ids=["SRC-FACTSET"],
    data_date="2026-12-31", disclosed_at="2026-12-31", category="market",
    notes="FactSet 口径的 52 周最高价；与同花顺收盘价存在复权差异，仅用于回撤幅度")
add(id="F-DRAWDOWN", name="距 52 周高点回撤", label="距高点回撤", metric="drawdown", value=-0.565, unit="ratio",
    period="2026-12-31", period_type="POINT", status="calculated", source_ids=["SRC-FACTSET", "SRC-THS-PR"],
    data_date="2026-12-31", disclosed_at="2026-12-31", category="market",
    calculation={"formula": "收盘价 ÷ 52 周最高价 − 1", "input_fact_ids": ["F-PRICE", "F-52W-HIGH"]},
    notes="172.29 ÷ 396.30 − 1 = −56.5%；同期 TTM 净利 84.50 亿美元创新高，形成盈利与股价方向背离")

# 同业
for cid, cname, rev, gp, op, np_, cfo, rd_ in [
    ("AMAT", "Applied Materials", 34446.0, 17219.0, 11087.0, 10088.0, 8868.0, 4184.0),
    ("KLAC", "KLA", 13579.0, None, None, 4831.0, 4143.0, 1532.0),
]:
    for suffix, metric, val, unit, label in [
        ("REV", "peer_revenue", rev, "USD_million", "营业收入"),
        ("GP", "peer_gross_profit", gp, "USD_million", "毛利"),
        ("OP", "peer_operating_profit", op, "USD_million", "营业利润"),
        ("NP", "peer_net_profit", np_, "USD_million", "净利润"),
        ("CFO", "peer_cfo", cfo, "USD_million", "经营活动现金流"),
        ("RD", "peer_rd", rd_, "USD_million", "研发费用"),
    ]:
        if val is None: continue
        add(id=f"F-PEER-{cid}-{suffix}", name=f"{cname} FY2026 {label}", label=f"{cname} {label}",
            metric=f"{metric}_{cid}", value=val, unit=unit, period="FY2026", period_type="FY",
            source_ids=["SRC-PEER-XBRL"], data_date="2026-10-25" if cid == "AMAT" else "2026-06-30",
            disclosed_at="2026-12-31", source_field=label)
add(id="F-PEER-AMAT-PE", name="AMAT 市盈率（2026-12-29）", label="AMAT PE", metric="peer_pe_AMAT", value=23.3,
    unit="x", period="2026-12-29", period_type="POINT", source_ids=["SRC-AINVEST"], data_date="2026-12-29",
    disclosed_at="2026-12-29", category="market", notes="KLAC 34.5、ASML 34.1、Micron 6.3；LRCX 当时 181.22 美元对应远期 17.8 倍")
add(id="F-PEER-AMEC-REV", name="中微公司 FY2025 营业总收入", label="中微公司收入", metric="peer_revenue_AMEC",
    value=12385.0, unit="CNY_million", period="FY2025", period_type="FY", source_ids=["SRC-AMEC"],
    data_date="2025-12-31", disclosed_at="2026-04-30", notes="同比 +36.6%（2024 年 9,065）；刻蚀与薄膜设备国产替代主力")
add(id="F-PEER-AMEC-NP", name="中微公司 FY2025 净利润", label="中微公司净利润", metric="peer_net_profit_AMEC",
    value=2064.0, unit="CNY_million", period="FY2025", period_type="FY", source_ids=["SRC-AMEC"],
    data_date="2025-12-31", disclosed_at="2026-04-30", notes="归母 2,111；ROE 9.30%")
add(id="F-PEER-AMEC-ROE", name="中微公司 FY2025 ROE", label="中微公司 ROE", metric="peer_roe_AMEC", value=0.093,
    unit="ratio", period="FY2025", period_type="FY", source_ids=["SRC-AMEC"], data_date="2025-12-31",
    disclosed_at="2026-04-30")

# ---------- 产品 ----------
PRODUCTS = [
 dict(id="P-DEP", name="沉积设备（ALTUS 钨/钼 CVD-ALD、SABRE 电镀、Striker ALD、VECTOR PECVD）", type="product",
   use="在晶圆上生长导电与介质薄膜；先进逻辑的接触/互连与 HBM 的铜凸块都依赖这类设备", charging_model="按腔体/系统售价一次性确认，后续按备件与服务合同收费",
   evidence_period="FY2026", status="confirmed", source_ids=["SRC-10K26"],
   notes="沉积是 Lam 第一大产品线；SABRE 在先进封装与 HBM 凸块上份额高"),
 dict(id="P-ETCH", name="刻蚀设备（Kiyo 导体、Flex/Vantex 介质、Syndion 深硅、Akara 与 Argos 选择性刻蚀）", type="product",
   use="把光刻定义的图形转移到晶圆上；3D NAND 高层堆叠与 GAA 环绕栅极的工艺步骤数量随层数与结构复杂度上升", charging_model="同沉积，按系统售价加服务合同",
   evidence_period="FY2026", status="confirmed", source_ids=["SRC-10K26"],
   notes="刻蚀是 Lam 的起家业务，在 3D NAND 高深宽比刻蚀与 TSV 上份额领先；Akara 面向 GAA 与 DRAM 新结构"),
 dict(id="P-CLEAN", name="晶圆清洗与表面处理（EOS、DV-Prime、Da Vinci、SP、Coronus、Aether 干式光刻胶）", type="product",
   use="每道关键工艺前后的清洗与去除，EUV 光刻胶的干式沉积与显影", charging_model="单机台售价较低但台数多，服务收入占比高",
   evidence_period="FY2026", status="confirmed", source_ids=["SRC-10K26"],
   notes="清洗是 Lam 相对份额最高、竞争者最多的环节之一"),
 dict(id="P-CSBG", name="客户支持与升级（备件、Reliant 翻新机、服务合同）", type="service",
   use="为已装机设备提供备件、维护与产能升级，把设备存量变成经常性收入", charging_model="按合同或按次收费，与装机量而非新增资本开支挂钩",
   evidence_period="FY2026", status="confirmed", source_ids=["SRC-10K26"],
   notes="FY2026 收入 83.47 亿美元、占 35.9%，同比 +20.2%，增速低于系统收入的 +29.5%"),
 dict(id="P-LICENSE", name="工艺授权与联合开发（含客户联合实验室）", type="service",
   use="与领先客户共同开发下一代工艺，把设备规格写进客户制程路线图", charging_model="不单独收费，通过设备订单与份额回收",
   evidence_period="FY2026", status="confirmed", source_ids=["SRC-10K26"],
   notes="10-K 描述与客户在研发早期共同验证；这是份额黏性的来源，也是研发费用率维持 10% 以上的原因"),
]

RELATIONSHIPS = [
 dict(id="R-CUST-MU", subject="Lam Research", counterparty="Micron Technology", relation="downstream",
   evidence_period="FY2026", status="confirmed", source_ids=["SRC-10K26"],
   notes="10-K 点名 Micron 为最重要客户之一；四家客户合计占 FY2026 收入 55%"),
 dict(id="R-CUST-SAMSUNG", subject="Lam Research", counterparty="Samsung Electronics", relation="downstream",
   evidence_period="FY2026", status="confirmed", source_ids=["SRC-10K26"],
   notes="存储与代工双线客户；韩国地区收入 45.05 亿美元、占 19.4%"),
 dict(id="R-CUST-HYNIX", subject="Lam Research", counterparty="SK hynix", relation="downstream",
   evidence_period="FY2026", status="confirmed", source_ids=["SRC-10K26"],
   notes="HBM 扩产直接带动 TSV 与凸块设备需求；韩国收入与 SK hynix 资本开支高度相关"),
 dict(id="R-CUST-TSMC", subject="Lam Research", counterparty="TSMC", relation="downstream",
   evidence_period="FY2026", status="confirmed", source_ids=["SRC-10K26"],
   notes="台湾地区收入 52.23 亿美元、占 22.5%；2026 年 capex 640 亿美元、2027 年 850 亿（高盛口径）"),
 dict(id="R-SUPPLIER", subject="Lam Research", counterparty="关键零部件与外包制造商（公司未点名）", relation="supplier",
   evidence_period="FY2026", status="confirmed", source_ids=["SRC-10K26"],
   notes="10-K 只披露部分零部件依赖单一或少数供应商、且部分制造外包，未点名公司；供应链集中度无法量化，列为证据缺口"),
]

# ---------- 内部人 ----------
rows = [r for r in json.load(open(BASE / "raw/f4_rows.json")) if r["date"] >= "2021-01-01"]
INS = []
CODE_NOTE = {"S": "公开市场卖出", "P": "公开市场买入", "M": "期权行权取得", "F": "代扣税交割",
             "A": "限制性股票归属", "G": "赠与", "J": "其他"}
for i, r in enumerate(sorted(rows, key=lambda x: (x["date"], x["owner"], x["code"])), 1):
    active = r["code"] in {"S", "P"}
    is_dir = r["is_director"] in {"1", "true", True}
    role = "director" if is_dir else "executive"
    title = r["title"] or ("董事" if role == "director" else "高管")
    shares = int(round(r["shares"]))
    rec = dict(id=f"INS-{i:03d}", person=r["owner"], role=role,
               action="increase" if r["ad"] == "A" else "decrease",
               status="executed", nature="active" if active else "other", shares=shares,
               price=r["price"], executed_at=r["date"], disclosed_at=r["date"],
               source_ids=["SRC-FORM4"], post_balance=r["post"])
    if r["price"]:
        rec["value_usd_million"] = round(shares * r["price"] / 1e6, 4)
    tail = f"，交易后持股 {int(r['post']):,} 股" if r["post"] else ""
    rec["notes"] = (f"{r['owner']}（{title}）以 {r['code']} 码{CODE_NOTE[r['code']]}{shares:,} 股"
                    + (f"、成交价 {r['price']:.2f} 美元" if r["price"] else "") + tail
                    + ("" if active else "；不属于主动买卖"))
    INS.append(rec)

act_s = [x for x in INS if x["nature"] == "active" and x["action"] == "decrease"]
act_p = [x for x in INS if x["nature"] == "active" and x["action"] == "increase"]
sum_s = sum(x.get("value_usd_million") or 0 for x in act_s)
sum_p = sum(x.get("value_usd_million") or 0 for x in act_p)

COVERAGE = dict(status="complete", start_date="2021-01-01", end_date="2027-01-02",
  source_ids=["SRC-FORM4", "SRC-DEF14A26", "SRC-10K26"], no_records_statement=None,
  limitation="覆盖 SEC Form 4 登记的董监高与 10% 股东交易：2021-01-01 至 2026-12-31 共 306 份申报、723 行非衍生品交易（剔除 1 行 2020-12-31 成交）。期权行权（M）、限制性股票归属（A）、代扣税（F）、赠与（G）不计入主动买卖；13F 机构调仓与 ETF 申赎不属于内部人。申报日按两日规则近似为成交日。",
  notes=f"窗口内公开市场卖出 {len(act_s)} 笔、约 {sum_s:.1f} 百万美元；公开市场买入 {len(act_p)} 笔、约 {sum_p:.2f} 百万美元（2022-04-26 董事 Catherine Lego 1,736 股、2025-04-08 Ava Harter 9.5 股）。买入量级不足卖出的千分之一，公司无控股股东与实际控制人，控制层不存在。")

ASSUMPTIONS = [
 dict(id="A-REV", name="FY2027 收入 354 亿美元、FY2028 400 亿，之后进入周期消化", scenario="base",
   statement="FY2027 收入 35,400 百万美元（+52.4%）、FY2028 39,990（+13.0%）、FY2029 38,180（−4.5%）、FY2030 40,268（+5.5%），十年复合约 8.9%，FY2036 收入约 545 亿",
   basis="FY2027 一致预期 353.9 亿（31 家）、Q1 实际 82.19 亿加 Q2 指引 86 亿；SEMI 预计 2026 年 WFE +34.1%、2027 年 +32.0%、2028 年 +15.8%，Lam 份额约 17%；2029 年按周期消化假设 −4.5%，不假设 AI 资本开支线性外推",
   source_ids=["SRC-NEXQUAL", "SRC-SEMI", "SRC-PRQ1Q27"]),
 dict(id="A-MARGIN", name="营业利润率峰值 40.9% 后回落到 36.5%", scenario="base",
   statement="FY2027 营业利润率 40.5%（较 FY2026 的 35.3% 升 5.2 个点）、FY2028 40.9%、FY2029 38.4%、FY2030 起 36.4-36.5% 并维持",
   basis="Q1 FY2027 已达 40.0%、Q2 指引 40.5%；FY2024 谷底为 28.6%，本轮产品结构（先进逻辑 + HBM）与装机服务收入占比提高，把周期谷底抬高到 36% 附近，但仍低于峰值 4 个点",
   source_ids=["SRC-PRQ1Q27", "SRC-10K26", "SRC-10K25"]),
 dict(id="A-CAPEX", name="资本开支率 6.0% 逐步降到 4.5%", scenario="base",
   statement="FY2027 资本开支率 6.0%（约 21 亿美元）、FY2028 5.5%，FY2031 起 4.5%；折旧摊销率从 2.2% 升到 2.8%",
   basis="FY2026 资本开支 9.66 亿（占收入 4.2%）、FY2027 Q1 单季 2.58 亿已年化超 10 亿；公司在 Ohio、马来西亚、韩国扩产，产能建设期资本开支率高于历史 2-4% 区间",
   source_ids=["SRC-10K26", "SRC-10Q1Q27"]),
 dict(id="A-WACC", name="折现率 10.8%（bear 11.8% / bull 9.8%）", scenario="base",
   statement="股权成本 10.9%＝美国 10 年期国债 5.06%＋β1.30×股权风险溢价 4.5%；税后债务成本 3.4%；D/(D+E)=1.7%；加权 10.8%",
   basis="以 2026-12-30 美国 10 年期国债 5.06% 为机会成本下限，再按 0-2 个百分点保守调整；β 1.30 取自半导体设备高波动属性，不因 2026 年股价回撤 58% 而下调",
   source_ids=["SRC-FRED", "SRC-THS-PR"]),
]

CONFLICTS = [
 dict(topic="WFE 2027 年规模：SEMI 隐含 2,068 亿与高盛 2,180 亿差 5%", source_ids=["SRC-SEMI", "SRC-GS"],
   resolution_status="acknowledged",
   note="SEMI 的 2027 年只给增速（+32.0%），按 2026 年 1,567 亿推算约 2,068 亿；高盛 12 月 4 日给的 2027 年为 2,180 亿。两者发布时间接近但设备范围与统计口径不同（SEMI 含二手与部分封装设备口径调整）。本报告只用 2027 年「增速 30% 上下」这一方向，不用单点金额做预测锚。"),
 dict(topic="市盈率 25.5 倍（TTM）与远期 17.9 倍并存", source_ids=["SRC-THS-PR", "SRC-ZACKS"],
   resolution_status="resolved",
   note="TTM EPS 6.75 美元对应 25.5 倍；按 FY2027 一致 EPS 9.62 美元对应 17.9 倍。差异全部来自 FY2027 利润翻倍这一预期，估值判断因此必须以「FY2027 能否兑现」为前提，而不能用远期倍数直接说便宜。"),
 dict(topic="FY2022 每股收益 32.75 美元与 3.28 美元", source_ids=["SRC-10K24", "SRC-10K26"],
   resolution_status="resolved",
   note="2024 年 10 月 1 拆 10，历史 EPS 全部按拆股后重述。本轮统一用 3.28 美元，避免增长率失真。"),
 dict(topic="审计机构由 Ernst & Young 变更为 KPMG", source_ids=["SRC-DEF14A26"],
   resolution_status="resolved",
   note="KPMG 自 2025 年 9 月起担任独立审计师，此前为 EY。变更本身不构成风险信号，但意味着 FY2026 起的关键审计事项与内部控制鉴证由新机构承接，需在首年报告中留意。"),
 dict(topic="供应链集中度无法量化", source_ids=["SRC-10K26"],
   resolution_status="acknowledged",
   note="10-K 披露部分零部件依赖单一或少数供应商、部分制造外包，但未点名供应商也未给出集中度。上游表因此只能给「公司名未披露」，不用推测填充。"),
]

IF = [
 dict(id="IF-REV-27", institution="Nexqual 一致预期（31 家均值）", period="FY2027", period_type="FY",
   metric="revenue", currency="USD", unit="USD_million", value=35390.0, source_ids=["SRC-NEXQUAL"],
   published_at="2026-12-31", estimate_as_of="2026-12-31", basis_filing_date="2026-11-05", sample_count=31,
   locator="FY2027E 营业收入 353.9 亿美元"),
 dict(id="IF-EPS-27", institution="Zacks 一致预期（14 家均值）", period="FY2027", period_type="FY",
   metric="eps", currency="USD", unit="USD_per_share", value=9.62, source_ids=["SRC-ZACKS"],
   published_at="2026-12-31", estimate_as_of="2026-12-31", basis_filing_date="2026-11-05", sample_count=14,
   locator="FY2027E 每股收益 9.62 美元，区间 9.36-10.00"),
 dict(id="IF-REV-28", institution="Nexqual 一致预期（28 家均值）", period="FY2028", period_type="FY",
   metric="revenue", currency="USD", unit="USD_million", value=42360.0, source_ids=["SRC-NEXQUAL"],
   published_at="2026-12-31", estimate_as_of="2026-12-31", basis_filing_date="2026-11-05", sample_count=28,
   locator="FY2028E 营业收入 423.6 亿美元"),
 dict(id="IF-EPS-28", institution="Zacks 一致预期（9 家均值）", period="FY2028", period_type="FY",
   metric="eps", currency="USD", unit="USD_per_share", value=11.96, source_ids=["SRC-ZACKS"],
   published_at="2026-12-31", estimate_as_of="2026-12-31", basis_filing_date="2026-11-05", sample_count=9,
   locator="FY2028E 每股收益 11.96 美元，区间 10.60-12.95"),
 dict(id="IF-TP", institution="13 家机构目标价中位数", period="2026-12-31", period_type="POINT",
   metric="target_price", currency="USD", unit="USD_per_share", value=315.0, source_ids=["SRC-TP"],
   published_at="2026-12-31", estimate_as_of="2026-12-31", basis_filing_date="2026-11-05", sample_count=13,
   locator="中位数 315 美元，区间 215-435 美元"),
]

PACK = dict(
 version=1, schema_version="1.0.0",
 research=dict(ticker="LRCX", company_name="Lam Research Corporation", exchange="Nasdaq",
   security_class="Common Stock, $0.001 par value", currency="USD", unit="million",
   accounting_standard="US GAAP", as_of_date=AS_OF,
   as_of_time="2027-01-02T15:30:00+08:00", market_data_as_of="2026-12-31T16:00:00-05:00",
   financials_through="2026-09-27", fiscal_year_end="06-30", delivery_mode="complete",
   listing_status="listed", listed_at="1984-05-04",
   sector="Information Technology / Semiconductor Equipment & Materials", auditor="KPMG LLP",
   shares_outstanding=SHARES,
   notes="财年结束日为 6 月最后一个周日；FY2026 截至 2026-06-28。非美收入约 93%，中国占 33.8%，报表以美元计价。2024 年 10 月完成 1 拆 10，历史 EPS 已重述。"),
 sources=S, facts=F, products=PRODUCTS, relationships=RELATIONSHIPS,
 insider_transactions=[_t for _t in INS if isinstance(_t.get("shares"), int) and _t["shares"] > 0], insider_coverage=COVERAGE, assumptions=ASSUMPTIONS,
 conflicts=CONFLICTS, institution_forecasts=IF,
 quote=dict(id="Q-20261231", ticker="LRCX", exchange="Nasdaq", security_class="Common Stock, $0.001 par value",
   currency="USD", price=PRICE, market_cap=MCAP, as_of="2026-12-31T16:00:00-05:00",
   source_ids=["SRC-THS-PR"], notes="纳斯达克收盘价；总市值按发行在外 1,249,145 千股计算"),
)

def drivers(vol, price, margin, da, capex, wc, tax):
    return dict(volume_growth=vol, price_growth=price, margin_change=margin, da_rate=da,
                capex_rate=capex, wc_rate=wc, tax_rate=tax)

YEARS = [2027, 2028, 2029, 2030, 2031, 2032, 2033, 2034, 2035, 2036]

from datetime import date as _d
CUT = _d(2027, 1, 2)
def series(vols, price, margins, capex, da, wc=0.08, tax=0.14):
    out = []
    for i, y in enumerate(YEARS):
        end = _d(y, 6, 30)
        row = dict(period_end=end.isoformat(), years=round((end - CUT).days / 365.25, 2),
                   drivers=drivers(vols[i], price if isinstance(price, float) else price[i], margins[i],
                                   da if isinstance(da, float) else da[i], capex[i], wc, tax))
        if i == 0:
            row["remaining"] = 0.48
        out.append(row)
    return out

base = dict(
  basis="基准情景：FY2027 靠 AI 资本开支把收入推到 354 亿（一致预期），FY2028 再增 13% 到 400 亿后，2029 年出现一轮 −4.5% 的消化；营业利润率峰值 40.9%、中周期回到 36.5%；资本开支率 6.0%→4.5%；折现率 10.8%",
  discount_rate=0.108, probability=0.55,
  terminal=dict(type="perpetuity", growth_rate=0.025, incremental_return=0.15,
    basis="永续增长 2.5%（半导体设备长期名义增速约 6-8% 的保守折让），稳态增量回报 15% 高于 10.8% 的资金成本、低于当前 70% 以上的 ROIC，承认周期与竞争者追赶"),
  forecast=series(
    [0.493, 0.108, -0.064, 0.034, 0.034, 0.034, 0.040, 0.030, 0.025, 0.025],
    [0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02],
    [0.052, 0.004, -0.025, -0.020, 0.001, 0.0, 0.0, 0.0, 0.0, 0.0],
    [0.060, 0.055, 0.052, 0.050, 0.048, 0.047, 0.046, 0.046, 0.045, 0.045],
    [0.022, 0.024, 0.026, 0.028, 0.028, 0.028, 0.028, 0.028, 0.028, 0.028]),
)
bear = dict(
  basis="悲观情景：AI 资本开支在 2027 年下半年见顶，FY2028 收入回落 18%、FY2029 再降 12%，中周期营业利润率压到 30%；资本开支刚性使自由现金流更差；折现率 11.8%",
  discount_rate=0.118, probability=0.22,
  terminal=dict(type="perpetuity", growth_rate=0.015, incremental_return=0.08,
    basis="永续增长 1.5%，增量回报 8% 仅略高于资金成本，接近「扩产不再创造超额回报」"),
  forecast=series(
    [0.470, -0.196, -0.145, 0.020, 0.030, 0.030, 0.030, 0.030, 0.025, 0.025],
    [0.015, 0.015, 0.015, 0.015, 0.015, 0.015, 0.015, 0.015, 0.015, 0.015],
    [0.045, -0.070, -0.031, 0.010, 0.005, 0.003, 0.003, 0.003, 0.002, 0.002],
    [0.065, 0.060, 0.055, 0.050, 0.048, 0.047, 0.046, 0.046, 0.045, 0.045],
    [0.022, 0.025, 0.028, 0.030, 0.030, 0.030, 0.030, 0.030, 0.030, 0.030]),
)
bull = dict(
  basis="乐观情景：2027-2029 年 AI 与 HBM 扩产连续超预期，收入年增 20% 以上、2029 年不出现消化；营业利润率站上 42%；资本开支率回落到 4.5%；折现率 9.8%",
  discount_rate=0.098, probability=0.23,
  terminal=dict(type="perpetuity", growth_rate=0.030, incremental_return=0.20,
    basis="永续增长 3%（跟随名义 GDP），增量回报 20%，承认三次技术转折（GAA、3D NAND 高层、先进封装）带来的结构性超额收益"),
  forecast=series(
    [0.510, 0.175, 0.120, 0.070, 0.060, 0.055, 0.050, 0.045, 0.040, 0.035],
    [0.025, 0.025, 0.025, 0.025, 0.025, 0.025, 0.025, 0.025, 0.025, 0.025],
    [0.058, 0.011, 0.001, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    [0.058, 0.052, 0.048, 0.046, 0.045, 0.045, 0.045, 0.045, 0.045, 0.045],
    [0.022, 0.023, 0.024, 0.025, 0.025, 0.025, 0.025, 0.025, 0.025, 0.025]),
)

PACK["operating_model"] = dict(
  version=1, regulated=False, revenue_id="F-FY2026-REV", profit_id="F-FY2026-OP",
  timing_basis="6 月 30 日前后财年。基期 FY2026 年报（23,232.7／8,199.8，营业利润率 35.3%）；FY2027-FY2036 逐年预测，折现年数按研究日 2027-01-02 至各财年末的实际天数折算（FY2027 为 0.48 年，此后逐年 +1）。FY2027 Q1（截至 2026-09-27）已实际披露，其收入与利润已体现在预测第 1 年的全年数中；首期只计研究日之后剩余 48% 的现金流，对应 2027-01-02 至 2027-06-27 的 176 天",
  bridge_basis="企业价值加回 2026-09-27 现金 74.37 亿美元，扣减有息债务 37.32 亿美元（无短期借款）；经营租赁负债与员工福利负债不单列为债务，租金已计入营业费用；商誉 16.30 亿美元不单独调整，已包含在持续经营现金流中",
  bridge=[
    dict(fact_id="F-Q1-CASH", name="现金及现金等价物", kind="non_operating", basis="2026-09-27 现金 74.37 亿美元 [F:F-Q1-CASH]"),
    dict(fact_id="F-Q1-DEBT", name="有息债务（长期债务与融资租赁）", kind="debt", basis="2026-09-27 长期债务 37.32 亿美元，无短期借款 [F:F-Q1-DEBT]"),
  ],
  judgments=[
    dict(id="J-CYCLE", claim="若 2027 年 WFE 增速低于 SEMI 的 +32%，FY2028 收入将转为负增长、营业利润率回到 33% 以下",
      basis="FY2027 一致预期收入 353.9 亿已隐含 +52%，Q1 实际 82.19 亿加 Q2 指引 86 亿；SEMI 预计 2026 年 WFE +34.1%、2027 年 +32.0%，一旦增速腰斩，设备订单会在两个季度内反映到收入",
      action="FY2028 收入改为 −15%、FY2029 −10%，营业利润率下调 5 个点",
      fact_ids=["F-IF-REV27", "F-Q1FY27-REV", "F-INDUSTRY-WFE26"],
      changes=dict(volume_growth=[0.0, -0.17, -0.12, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
                   margin_change=[0.0, -0.045, -0.020, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]),
      period_end="2028-06-30", review_on="2028-07-31",
      watch="revenue", breach="below", threshold=34000),
    dict(id="J-CHINA", claim="中国收入占 33.8%，出口管制再收紧会让 FY2028 收入再少 8%、毛利率掉 1.5 个点",
      basis="FY2026 中国收入 78.60 亿美元、占比 33.8%（2025 年为 35% 以上），10-K 风险因素明确列示出口管制与关税；Q1 FY2027 中国仍占 35%",
      action="FY2028 收入下调 8%、毛利率下调 1.5 个点",
      fact_ids=["F-CN-SHARE", "F-Q1FY27-MIX"],
      changes=dict(volume_growth=[0.0, -0.08, -0.04, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
                   margin_change=[0.0, -0.012, -0.005, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]),
      period_end="2028-06-30", review_on="2028-07-31",
      watch="margin", breach="below", threshold=0.34),
    dict(id="J-AR", claim="应收增速持续高于收入增速，若应收周转天数超过 85 天，收入确认质量需要打折",
      basis="应收从 FY2025 的 33.78 亿增至 FY2026 的 53.40 亿、Q1 FY2027 再增至 56.58 亿，周转天数从 62 天升到 68 天；同期经营现金流从 61.73 亿降到 58.58 亿",
      action="把 FY2028-FY2029 的营运资本占用率从 8% 上调到 12%",
      fact_ids=["F-FY2026-AR", "F-Q1-AR", "F-FY2026-CFO"],
      changes=dict(wc_rate=[0.12] * 10),
      period_end="2028-06-30", review_on="2028-07-31",
      watch="cash_flow", breach="below", threshold=6000),
  ],
)

PACK["valuation"] = dict(
  ticker="LRCX", exchange="Nasdaq", security_class="Common Stock, $0.001 par value", currency="USD",
  unit="USD_million", as_of_date=AS_OF, method="fcff", benchmark_scenario="base", required_discount=0.25,
  margin_basis="以基准情景权益价值为锚，要求 25% 折价覆盖四件事：①FY2027 收入 +52% 的一致预期是否兑现在 AI 资本开支见顶之前；②2029 年是否出现一轮 10% 以上的收入消化与毛利率回落；③中国 33.8% 收入在出口管制下的可续性；④11.8% 的股权成本下，17.9 倍远期市盈率是否已把三年的增长一次性定价",
  scenarios=dict(bear=bear, base=base, bull=bull),
)
PACK["price_assessment"] = dict(verdict="unattractive",
  reason="现价高于基准情景内在价值，只在乐观情景下才被覆盖；而乐观情景要求 2027-2029 年收入连续三年两位数增长、2029 年不出现任何消化，这与设备行业每轮资本开支后的必然回调以及 SEMI 自己给出的 2028 年增速从 32% 降到 15.8% 相矛盾。按 25% 安全边际要求的买入价更低，因此判为不具备吸引力。")

out_i = BASE / "inputs.json"
if out_i.exists(): out_i.unlink()
json.dump(PACK, open(out_i, "w"), ensure_ascii=False, indent=1)

sys.path.insert(0, "/home/user/.doubao/agent_mode/workspace/.user_skills/deep-equity-research/scripts")
from operating_model import compile_model
_THS_FIN_SUFFIX = ("REV", "GP", "NP", "TA", "TL", "EQ", "CFO", "CFI", "CFF")
for _f in PACK["facts"]:
    if _f["id"].startswith("F-FY") and _f["id"].rsplit("-", 1)[-1] in _THS_FIN_SUFFIX:
        ids = list(_f.get("source_ids") or [])
        if "SRC-THS-FIN" not in ids:
            _f["source_ids"] = ids + ["SRC-THS-FIN"]
filled, _res = compile_model(PACK, refresh=True)
out_f = BASE / "facts.json"
if out_f.exists(): out_f.unlink()
json.dump(filled, open(out_f, "w"), ensure_ascii=False, indent=1)
print("facts", len(F), "insider", len(INS), "sell", len(act_s), round(sum_s, 1), "buy", len(act_p), round(sum_p, 2), "mcap", MCAP)
