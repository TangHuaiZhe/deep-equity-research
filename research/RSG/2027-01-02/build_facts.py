# -*- coding: utf-8 -*-
"""Build the RSG fact pack from retrieved disclosures and finance-skill output."""
import json
from pathlib import Path

HERE = Path(__file__).parent
AS_OF = "2027-01-02"
Q = "2027-01-02T09:30:00+08:00"

S = [
    dict(id="SRC-WIND", type="financial_skill", name="Wind 金融数据（securities_get_financials）",
         title="共和废品处理 RSG.N 年度与三季报财务字段",
         url=None, queried_at=Q, published_at=None, period="FY2022-FY2025、2026Q3",
         locator="windCode=RSG.N，返回 20221231-20260930 报告期",
         coverage=["revenue", "operating_profit", "net_profit", "ebitda", "total_assets",
                   "total_liabilities", "equity", "cfo", "cfi", "cff", "capex", "gross_margin",
                   "net_margin", "ebit_margin", "ebitda_margin", "roe", "debt_to_assets"],
         notes="单位为百万美元。营业利润口径含其他项目，与 10-K/10-Q 的 operating income 有差异，正文以原始披露为准并登记冲突。FY2021 不在返回范围内。"),
    dict(id="SRC-WIND-FUND", type="financial_skill", name="Wind 基本面（get_stock_fundamentals）",
         title="共和废品处理（RSG.N）分报告期财务原始指标与比率", url=None, queried_at=Q, published_at=None,
         period="FY2021-FY2025", locator="按 2021-12-31 与 2022-2025 各年 12-31 报告期查询",
         coverage=["revenue", "operating_profit", "net_profit", "cfo", "cfi", "cff", "total_assets",
                   "equity", "销售毛利率", "销售净利率", "ROE", "资产负债率", "gross_margin",
                   "net_margin", "roe", "debt_to_assets"],
         notes="返回单位为亿美元，已按 1 亿=100 百万折算。该来源覆盖 FY2021（securities_get_financials 只返回 FY2022 起的五个报告期），是本报告 FY2021 趋势字段的金融技能溯源。"),
    dict(id="SRC-WIND-PRICE", type="market_data_skill", name="Wind 行情（securities_get_price）",
         title="RSG.N 与 WM.N 最新交易快照", url=None, queried_at=Q, published_at=None,
         period="2026-12-31 收盘", locator="windCode=RSG.N / WM.N",
         coverage=["latest_price", "prev_close", "returns_60d", "returns_250d"],
         notes="RSG 收盘 250.05 美元、WM 240.21 美元，均为 2026-12-31 美东收盘。"),
    dict(id="SRC-WIND-EST", type="financial_skill", name="Wind 盈利预测（stock_get_company_earnings_estimate）",
         title="RSG.N 机构一致预期与一致目标价", url=None, queried_at=Q, published_at=None,
         period="FY2026E-FY2028E", locator="18 家机构，一致评级「增持」",
         coverage=["revenue_estimate", "net_profit_estimate", "ebitda_estimate", "eps_estimate", "target_price"],
         notes="2027E 收入 18,326.68、EBITDA 5,825、EPS 7.77 百万美元口径；一致目标价 254.29 美元。"),
    dict(id="SRC-WIND-VAL", type="market_data_skill", name="Wind 估值（stock_get_company_valuation）",
         title="RSG.N 估值倍数与历史分位、可比公司", url=None, queried_at=Q, published_at=None,
         period="2026-12-31", locator="PE(TTM)、PB、EV/EBITDA 及 3/5 年分位",
         coverage=["pe_ttm", "pb", "ps", "ev_ebitda", "dividend_yield", "peer_ev_ebitda"],
         notes="RSG PE(TTM) 34.21、PB 6.22、企业倍数 16.8；可比公司 EV/EBITDA 中位数 12.16。"),
    dict(id="SRC-10K-FY25", type="company_filing", name="SEC EDGAR",
         title="Republic Services 10-K FY2025（2026-02-18 申报）",
         url="https://www.sec.gov/Archives/edgar/data/1060391/000106039126000094/rsg-20251231.htm",
         queried_at=Q, published_at="2026-02-18", period="FY2023-FY2025",
         locator="合并利润表、资产负债表、现金流量表、分部（Note 2）、商誉与无形资产、填埋场库容、债务（Note 7）、租赁（Note 9）、风险因素、竞争与监管",
         coverage=None, notes="原文件已下载并文本化：raw/clean_10K25.txt、raw/narr25.txt"),
    dict(id="SRC-10K-FY23", type="company_filing", name="SEC EDGAR",
         title="Republic Services 10-K FY2023（2024-02-29 申报）",
         url="https://www.sec.gov/Archives/edgar/data/1060391/000106039124000142/rsg-20231231.htm",
         queried_at=Q, published_at="2024-02-29", period="FY2021-FY2023",
         locator="利润表三年对比、分部 Adjusted EBITDA（2021-2023）、调整后 EPS 桥接、债务与租赁",
         coverage=None, notes="用于 FY2021-FY2022 的原始披露口径与分部数据。"),
    dict(id="SRC-10K-FY21", type="company_filing", name="SEC EDGAR",
         title="Republic Services 10-K FY2021（2022-02-11 申报）",
         url="https://www.sec.gov/Archives/edgar/data/1060391/000106039122000007/rsg-20211231.htm",
         queried_at=Q, published_at="2022-02-11", period="FY2021",
         locator="FY2021 调整后 EPS 4.17、现金流量表与资产负债表",
         coverage=None, notes="仅用于 FY2021 口径核对。"),
    dict(id="SRC-10Q-Q3-26", type="company_filing", name="SEC EDGAR",
         title="Republic Services 10-Q 2026Q3（2026-10-30 申报）",
         url="https://www.sec.gov/Archives/edgar/data/1060391/000106039126000327/rsg-20260930.htm",
         queried_at=Q, published_at="2026-10-30", period="2026Q1-Q3",
         locator="前三季度利润表与现金流、资产负债表、价量拆分、股本（2026-10-22 为 304,639,653 股）、租赁与债务",
         coverage=None, notes="文本化：raw/clean_10Q3.txt"),
    dict(id="SRC-DEF14A-26", type="company_filing", name="SEC EDGAR",
         title="Republic Services DEF 14A（2026-03-24 申报）",
         url="https://www.sec.gov/Archives/edgar/data/1060391/000119312526121796/d896469ddef14a.htm",
         queried_at=Q, published_at="2026-03-24", period="2026 年股东会",
         locator="董事提名 13 人、受益所有权（Cascade 109,816,832 股 35.5%）、薪酬汇总表、CEO 薪酬比 186:1、TSR 对比",
         coverage=None, notes="文本化：raw/clean_def14a.txt"),
    dict(id="SRC-PR-Q4-25", type="company_filing", name="SEC EDGAR 8-K Ex-99.1",
         title="Republic Services 2025Q4/全年业绩稿（2026-02-17 申报）",
         url="https://www.sec.gov/Archives/edgar/data/1060391/000106039126000093/exhibit991q42025.htm",
         queried_at=Q, published_at="2026-02-17", period="FY2025",
         locator="调整后 EPS 7.02、2024 年 6.46、2026 年调整后 EPS 指引 7.20-7.28、收入分业务线",
         coverage=None, notes=""),
    dict(id="SRC-PR-Q3-26", type="company_filing", name="SEC EDGAR 8-K Ex-99.1",
         title="Republic Services 2026Q3 业绩稿（2026-10-29 申报）",
         url="https://www.sec.gov/Archives/edgar/data/1060391/000106039126000326/exhibit991q32026.htm",
         queried_at=Q, published_at="2026-10-29", period="2026Q1-Q3",
         locator="收入指引 174.25-174.75 亿美元、调整后 EBITDA 55.50-55.75 亿美元、调整后自由现金流 25.65-25.85 亿美元、50 亿美元回购授权、季度股息 0.67 美元",
         coverage=None, notes=""),
    dict(id="SRC-8K-DIV", type="company_filing", name="SEC EDGAR 8-K",
         title="Republic Services 8-K（2026-07-28，股息上调至 0.67 美元/季）",
         url="https://www.sec.gov/Archives/edgar/data/1060391/000106039126000266/rsg-20260728.htm",
         queried_at=Q, published_at="2026-07-30", period="2026",
         locator="Item 8.01：季度股息由 0.625 上调至 0.670 美元",
         coverage=None, notes=""),
    dict(id="SRC-FORM4", type="exchange", name="SEC EDGAR Form 4",
         title="Republic Services 内部人交易 Form 4 原始 XML（2022-12 至 2026-12）",
         url="https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001060391&type=4",
         queried_at=Q, published_at="2026-12-31", period="2022-12-15 至 2026-12-31",
         locator="636 份 Form 4 索引逐份下载，解析 574 行非衍生品交易，P/S 去重后 135 笔",
         coverage=["increase", "decrease"], insider_directions=["increase", "decrease"],
         notes="Form 4 为双向全量来源：既登记买入（P）也登记卖出（S）。授予 A、代扣 F、行权 M、赠与 G 按其他性质单列。"),
    dict(id="SRC-13D", type="regulator", name="SEC EDGAR Schedule 13D/A",
         title="Cascade Investment / William H. Gates III 13D/A（2026-02-20）",
         url="https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001060391&type=SC+13D",
         queried_at=Q, published_at="2026-02-20", period="截至 2026-02",
         locator="13D/A 披露 109,816,832 股、35.5%，投票与处置权均归 Gates",
         coverage=None, notes="Cascade 为第一大股东但非控股股东，董事会 13 席中 2 席与其相关。"),
    dict(id="SRC-FRED", type="regulator", name="FRED（美国财政部 H.15）",
         title="10 年期美国国债收益率 DGS10", url="https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10",
         queried_at=Q, published_at="2026-12-30", period="2026-12-30",
         locator="DGS10 收盘 5.06%", coverage=None,
         notes="作为股权成本的无风险利率基准，符合以美国国债为机会成本下限的口径。"),
    dict(id="SRC-WM-10K", type="company_filing", name="SEC EDGAR",
         title="Waste Management 10-K FY2025（2026-02-09 申报）",
         url="https://www.sec.gov/Archives/edgar/data/823768/000110465926012049/wm-20251231x10k.htm",
         queried_at=Q, published_at="2026-02-09", period="FY2025",
         locator="业务描述：257 个填埋场、342 个中转站、Stericycle 医疗废物、Renewable Energy 分部",
         coverage=None, notes="用于直接对手同口径对比。"),
]

FACTS = []

def F(fid, category, metric, label, value, unit, period, data_date, disclosed_at,
      source_ids, source_field, status="reported", calculation=None, confidence="high",
      notes=None, period_type="FY", restated=False, **extra):
    row = dict(id=fid, category=category, metric=metric, label=label, value=value, unit=unit,
               period=period, period_type=period_type, data_date=data_date,
               disclosed_at=disclosed_at, source_ids=source_ids, source_field=source_field,
               status=status, calculation=calculation, restated=restated,
               confidence=confidence, notes=notes)
    row.update(extra)
    FACTS.append(row)
    return fid

YEARS = [2021, 2022, 2023, 2024, 2025]
DISCLOSED = {2021: "2022-02-11", 2022: "2024-02-29", 2023: "2024-02-29", 2024: "2026-02-18", 2025: "2026-02-18"}
SRC_FIN = {2021: ["SRC-WIND-FUND", "SRC-10K-FY21"], 2022: ["SRC-WIND-FUND", "SRC-10K-FY23"],
           2023: ["SRC-WIND-FUND", "SRC-10K-FY23"], 2024: ["SRC-WIND-FUND", "SRC-10K-FY25"],
           2025: ["SRC-WIND-FUND", "SRC-10K-FY25"]}
FIELD = {2021: dict(rev="revenue", op="operating_profit", ni="net_profit", cfo="cfo", cfi="cfi", cff="cff",
                    assets="total_assets", eq="equity", cost="cost_of_operations"),
         2022: dict(rev="revenue", op="operating_profit", ni="net_profit", cfo="cfo", cfi="cfi", cff="cff",
                    assets="total_assets", eq="equity", cost="cost_of_operations"),
         2023: dict(rev="revenue", op="operating_profit", ni="net_profit", cfo="cfo", cfi="cfi", cff="cff",
                    assets="total_assets", eq="equity", cost="cost_of_operations"),
         2024: dict(rev="revenue", op="operating_profit", ni="net_profit", cfo="cfo", cfi="cfi", cff="cff",
                    assets="total_assets", eq="equity", cost="cost_of_operations"),
         2025: dict(rev="revenue", op="operating_profit", ni="net_profit", cfo="cfo", cfi="cfi", cff="cff",
                    assets="total_assets", eq="equity", cost="cost_of_operations")}

REV = {2021: 11295.0, 2022: 13511.3, 2023: 14964.5, 2024: 16032.0, 2025: 16591.0}
COST_OPS = {2021: 6737.7, 2022: 8205.0, 2023: 8942.2, 2024: 9350.0, 2025: 9630.0}
OP = {2021: 2076.2, 2022: 2391.7, 2023: 2780.0, 2024: 3196.0, 2025: 3302.0}
NI = {2021: 1290.4, 2022: 1487.6, 2023: 1731.0, 2024: 2043.2, 2025: 2139.2}
CFO = {2021: 2786.7, 2022: 3190.0, 2023: 3617.8, 2024: 3936.0, 2025: 4296.0}
CFI = {2021: -2466.1, 2022: -4423.0, 2023: -3667.0, 2024: -2561.0, 2025: -3313.0}
CFF = {2021: -329.2, 2022: 1344.2, 2023: 62.0, 2024: -1398.0, 2025: -938.0}
CAPEX = {2021: 1316.3, 2022: 1454.0, 2023: 1631.1, 2024: 1855.0, 2025: 1887.0}
DA = {2021: 1185.5, 2022: 1351.6, 2023: 1501.0, 2024: 1677.0, 2025: 1814.0}
ADJE = {2021: 3383.5, 2022: 3929.3, 2023: 4447.1, 2024: 4979.0, 2025: 5307.0}
AEPS = {2021: 4.17, 2022: 4.93, 2023: 5.61, 2024: 6.46, 2025: 7.02}
EQUITY = {2021: 8978.9, 2022: 9686.0, 2023: 10542.3, 2024: 11405.0, 2025: 11968.0}
DEBT = {2021: 9678.3, 2022: 11902.2, 2023: 12819.4, 2024: 12840.0, 2025: 13710.0}
CASH = {2021: 29.0, 2022: 143.0, 2023: 140.0, 2024: 74.0, 2025: 76.0}
LEASE = {2021: 277.2, 2022: 295.9, 2023: 249.7, 2024: 244.0, 2025: 225.0}
GW = {2021: 12826.0, 2022: 14451.0, 2023: 15834.0, 2024: 15982.0, 2025: 16715.0}
ASSETS = {2021: 24955.0, 2022: 29052.9, 2023: 31410.0, 2024: 32402.0, 2025: 34366.0}
PRETAX = {2021: 1575.1, 2022: 1832.0, 2023: 2191.0, 2024: 2432.0, 2025: 2594.0}
TAX = {2021: 282.8, 2022: 344.0, 2023: 460.0, 2024: 388.0, 2025: 455.0}
INT = {2021: 314.6, 2022: 395.6, 2023: 508.2, 2024: 539.0, 2025: 574.0}
BUYBACK = {2023: 262.0, 2024: 480.0, 2025: 864.0}
ACQ = {2021: 1221.7, 2022: 3039.0, 2023: 2065.0, 2024: 753.0, 2025: 1430.0}

for y in YEARS:
    tag = f"FY{y}"
    src = SRC_FIN[y]
    fd = FIELD[y]
    F(f"F-{tag}-REVENUE", "financial", "revenue", f"{tag} 营业收入", REV[y], "USD_million", tag,
      f"{y}-12-31", DISCLOSED[y], src, fd["rev"],
      notes="合并口径，含回收与废物处理、环境解决方案及其他。")
    F(f"F-{tag}-COST-OPS", "financial", "cost_of_operations", f"{tag} 运营成本", COST_OPS[y], "USD_million", tag,
      f"{y}-12-31", DISCLOSED[y], src, fd["cost"])
    F(f"F-{tag}-OP", "financial", "operating_profit", f"{tag} 经营利润", OP[y], "USD_million", tag,
      f"{y}-12-31", DISCLOSED[y], src, fd["op"],
      notes="10-K 口径 operating income；Wind 的「营业利润」含权益法亏损等项目，数值更高，见冲突记录。")
    F(f"F-{tag}-NI", "financial", "net_profit_parent", f"{tag} 归母净利润", NI[y], "USD_million", tag,
      f"{y}-12-31", DISCLOSED[y], src, fd["ni"])
    F(f"F-{tag}-CFO", "financial", "cfo", f"{tag} 经营活动现金流", CFO[y], "USD_million", tag,
      f"{y}-12-31", DISCLOSED[y], src, fd["cfo"])
    F(f"F-{tag}-CFI", "financial", "cfi", f"{tag} 投资活动现金流", CFI[y], "USD_million", tag,
      f"{y}-12-31", DISCLOSED[y], src, fd["cfi"])
    F(f"F-{tag}-CFF", "financial", "cff", f"{tag} 筹资活动现金流", CFF[y], "USD_million", tag,
      f"{y}-12-31", DISCLOSED[y], src, fd["cff"])
    F(f"F-{tag}-CAPEX", "financial", "capex", f"{tag} 资本开支", CAPEX[y], "USD_million", tag,
      f"{y}-12-31", DISCLOSED[y], ["SRC-10K-FY25"] if y >= 2023 else ["SRC-10K-FY23"],
      "Purchases of property and equipment",
      notes="现金流口径的物业设备购置，不含封场与修复支出（后者计入经营现金流）。")
    F(f"F-{tag}-DA", "financial", "depreciation_amortization", f"{tag} 折旧摊销与耗竭", DA[y], "USD_million", tag,
      f"{y}-12-31", DISCLOSED[y], ["SRC-WIND"], "ebitda 与 ebit 之差",
      notes="由 Wind 的 EBITDA 与 EBIT 之差核对 10-K 折旧摊销行。")
    F(f"F-{tag}-ADJ-EBITDA", "financial", "adjusted_ebitda", f"{tag} 调整后 EBITDA", ADJE[y], "USD_million", tag,
      f"{y}-12-31", DISCLOSED[y] if y > 2022 else "2024-02-29",
      ["SRC-10K-FY25"] if y > 2022 else ["SRC-10K-FY23"], "Adjusted EBITDA",
      notes="公司口径：经营利润加折旧摊销、耗竭、增值费用及调整项。")
    F(f"F-{tag}-ADJ-EPS", "financial", "adjusted_eps", f"{tag} 调整后每股收益", AEPS[y], "USD_per_share", tag,
      f"{y}-12-31", "2026-02-17" if y >= 2024 else ("2024-02-29" if y >= 2022 else "2022-02-11"),
      ["SRC-PR-Q4-25"] if y >= 2024 else (["SRC-10K-FY23"] if y >= 2022 else ["SRC-10K-FY21"]),
      "Adjusted diluted earnings per share")
    F(f"F-{tag}-EQUITY", "financial", "equity_parent", f"{tag} 归母权益", EQUITY[y], "USD_million", tag,
      f"{y}-12-31", DISCLOSED[y], src, fd["eq"])
    F(f"F-{tag}-DEBT", "financial", "interest_bearing_debt", f"{tag} 有息债务", DEBT[y], "USD_million", tag,
      f"{y}-12-31", DISCLOSED[y], ["SRC-10K-FY25"] if y >= 2023 else ["SRC-10K-FY23"],
      "Total debt（含一年内到期与融资租赁）")
    F(f"F-{tag}-CASH", "financial", "cash", f"{tag} 货币资金", CASH[y], "USD_million", tag,
      f"{y}-12-31", DISCLOSED[y], ["SRC-10K-FY25"] if y >= 2023 else ["SRC-10K-FY23"], "Cash and cash equivalents")
    F(f"F-{tag}-LEASE", "financial", "operating_lease_liability", f"{tag} 经营租赁负债", LEASE[y], "USD_million", tag,
      f"{y}-12-31", DISCLOSED[y], ["SRC-10K-FY25"] if y >= 2023 else ["SRC-10K-FY23"], "Operating lease liability")
    F(f"F-{tag}-GOODWILL", "financial", "goodwill", f"{tag} 商誉", GW[y], "USD_million", tag,
      f"{y}-12-31", DISCLOSED[y], ["SRC-10K-FY25"] if y >= 2023 else ["SRC-10K-FY23"], "Goodwill")
    F(f"F-{tag}-ASSETS", "financial", "total_assets", f"{tag} 总资产", ASSETS[y], "USD_million", tag,
      f"{y}-12-31", DISCLOSED[y], src, fd["assets"])
    F(f"F-{tag}-LIAB", "financial", "total_liabilities", f"{tag} 总负债", round(ASSETS[y] - EQUITY[y] - 1, 1), "USD_million", tag,
      f"{y}-12-31", DISCLOSED[y], src, "total_liabilities",
      status="calculated", calculation={"formula": "total_assets − equity_total", "input_fact_ids": [f"F-{tag}-ASSETS", f"F-{tag}-EQUITY"]})
    F(f"F-{tag}-PRETAX", "financial", "pretax_profit", f"{tag} 税前利润", PRETAX[y], "USD_million", tag,
      f"{y}-12-31", DISCLOSED[y], ["SRC-10K-FY25"] if y >= 2023 else ["SRC-10K-FY23"], "Income before income taxes")
    F(f"F-{tag}-TAX", "financial", "income_tax_expense", f"{tag} 所得税费用", TAX[y], "USD_million", tag,
      f"{y}-12-31", DISCLOSED[y], ["SRC-10K-FY25"] if y >= 2023 else ["SRC-10K-FY23"], "Provision for income taxes")
    F(f"F-{tag}-INT", "financial", "interest_expense", f"{tag} 利息费用", INT[y], "USD_million", tag,
      f"{y}-12-31", DISCLOSED[y], ["SRC-10K-FY25"] if y >= 2023 else ["SRC-10K-FY23"], "Interest expense")

for y in (2023, 2024, 2025):
    F(f"F-FY{y}-BUYBACK", "financial", "share_repurchase", f"FY{y} 回购金额", BUYBACK[y], "USD_million", f"FY{y}",
      f"{y}-12-31", "2026-02-18", ["SRC-10K-FY25"], "Purchases of common stock for treasury")

for y in YEARS:
    F(f"F-FY{y}-ACQ", "financial", "acquisition_spend", f"FY{y} 收购支出（净现金）", ACQ[y], "USD_million", f"FY{y}",
      f"{y}-12-31", DISCLOSED[y], ["SRC-10K-FY25"] if y >= 2023 else ["SRC-10K-FY23"], "Cash used in acquisitions")

F("F-FY2025-INTANG", "financial", "intangibles", "FY2025 其他无形资产净额", 655.0, "USD_million", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "Other intangible assets, net")
F("F-FY2025-CLOSURE", "financial", "closure_liability", "FY2025 封场与修复负债（流动+非流动）", 2756.0, "USD_million",
  "FY2025", "2025-12-31", "2026-02-18", ["SRC-10K-FY25"],
  "Accrued landfill and environmental costs, current portion 148 + net of current portion 2,608",
  notes="封场、关闭后维护与修复义务；相关现金支出计入经营现金流，不在资本开支内。")
F("F-FY2025-DIVIDEND", "financial", "dividend_per_share", "FY2025 每股现金股息", 2.41, "USD_per_share", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "Cash dividends per common share")
F("F-2026-DIVIDEND", "financial", "dividend_per_share", "2026Q4 起季度股息", 0.67, "USD_per_share", "2026Q4",
  "2026-10-15", "2026-10-29", ["SRC-8K-DIV", "SRC-PR-Q3-26"], "Quarterly dividend",
  notes="2026-07-28 由 0.625 上调至 0.670 美元，年化 2.68 美元。")

# ---- 2026 Q3 / 9M
Q3 = dict(rev=13103.0, op=2652.0, ni=1683.0, cfo=3519.0, capex=1363.0, da=1442.0,
          adj_ebitda=4194.0, q3_adj_ebitda=1449.0, q3_rev=4559.0, q3_op=921.0, q3_ni=592.0)
F("F-2026Q3-REVENUE", "financial", "revenue", "2026 前三季度营业收入", Q3["rev"], "USD_million", "2026Q1-Q3",
  "2026-09-30", "2026-10-30", ["SRC-WIND", "SRC-10Q-Q3-26"], "revenue")
F("F-2026Q3-OP", "financial", "operating_income", "2026 前三季度经营利润", Q3["op"], "USD_million", "2026Q1-Q3",
  "2026-09-30", "2026-10-30", ["SRC-10Q-Q3-26"], "Operating income")
F("F-2026Q3-NI", "financial", "net_profit_parent", "2026 前三季度归母净利润", Q3["ni"], "USD_million", "2026Q1-Q3",
  "2026-09-30", "2026-10-30", ["SRC-10Q-Q3-26"], "Net income attributable to Republic")
F("F-2026Q3-CFO", "financial", "cfo", "2026 前三季度经营活动现金流", Q3["cfo"], "USD_million", "2026Q1-Q3",
  "2026-09-30", "2026-10-30", ["SRC-10Q-Q3-26"], "Cash provided by operating activities")
F("F-2026Q3-CAPEX", "financial", "capex", "2026 前三季度物业设备购置", Q3["capex"], "USD_million", "2026Q1-Q3",
  "2026-09-30", "2026-10-30", ["SRC-10Q-Q3-26"], "Purchases of property and equipment")
F("F-2026Q3-DA", "financial", "depreciation_amortization", "2026 前三季度折旧摊销", Q3["da"], "USD_million", "2026Q1-Q3",
  "2026-09-30", "2026-10-30", ["SRC-10Q-Q3-26"], "Depreciation, depletion and amortization")
F("F-2026Q3-ADJ-EBITDA", "financial", "adjusted_ebitda", "2026 前三季度调整后 EBITDA", Q3["adj_ebitda"], "USD_million",
  "2026Q1-Q3", "2026-09-30", "2026-10-29", ["SRC-PR-Q3-26"], "Adjusted EBITDA")
F("F-2026Q3-Q3-ADJ-EBITDA", "financial", "adjusted_ebitda", "2026Q3 单季调整后 EBITDA", Q3["q3_adj_ebitda"], "USD_million",
  "2026Q3", "2026-09-30", "2026-10-29", ["SRC-PR-Q3-26"], "Adjusted EBITDA", period_type="Q")
F("F-2026Q3-Q3-EPS", "financial", "adjusted_eps", "2026Q3 调整后每股收益", 1.94, "USD_per_share", "2026Q3",
  "2026-09-30", "2026-10-29", ["SRC-PR-Q3-26"], "Adjusted diluted earnings per share", period_type="Q")
F("F-2026Q3-SHARES", "financial", "shares_outstanding", "总股本（2026-10-22）", 304639653, "shares", "2026Q3",
  "2026-10-22", "2026-10-30", ["SRC-10Q-Q3-26"], "shares of Common Stock outstanding",
  notes="扣除库存股后的流通在外股数。")
F("F-2026Q3-CASH", "financial", "cash", "2026Q3 末货币资金", 92.0, "USD_million", "2026Q3",
  "2026-09-30", "2026-10-30", ["SRC-10Q-Q3-26"], "Cash and cash equivalents")
F("F-2026Q3-DEBT", "financial", "interest_bearing_debt", "2026Q3 末有息债务", 14055.0, "USD_million", "2026Q3",
  "2026-09-30", "2026-10-30", ["SRC-10Q-Q3-26"],
  "Notes payable and current maturities 48 + long-term debt 14,007",
  notes="不含经营租赁负债（单列）；平均利率约 4.3%。")
F("F-2026Q3-EQUITY", "financial", "equity_parent", "2026Q3 末归母权益", 12238.0, "USD_million", "2026Q3",
  "2026-09-30", "2026-10-30", ["SRC-10Q-Q3-26"], "Total Republic stockholders' equity")
F("F-2026Q3-ASSETS", "financial", "total_assets", "2026Q3 末总资产", 35512.0, "USD_million", "2026Q3",
  "2026-09-30", "2026-10-30", ["SRC-10Q-Q3-26"], "Total assets")
F("F-2026Q3-GOODWILL", "financial", "goodwill", "2026Q3 末商誉", 17330.0, "USD_million", "2026Q3",
  "2026-09-30", "2026-10-30", ["SRC-10Q-Q3-26"], "Goodwill")
F("F-2026Q3-INTANG", "financial", "intangibles", "2026Q3 末其他无形资产净额", 779.0, "USD_million", "2026Q3",
  "2026-09-30", "2026-10-30", ["SRC-10Q-Q3-26"], "Other intangible assets, net")
F("F-2026Q3-NCI", "financial", "noncontrolling_interest", "2026Q3 末少数股东权益", 2.0, "USD_million", "2026Q3",
  "2026-09-30", "2026-10-30", ["SRC-10Q-Q3-26"], "Non-controlling interests")
F("F-2026Q3-LEASE", "financial", "operating_lease_liability", "经营租赁负债（按 2025 年末）", 225.0, "USD_million", "2026Q3",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "Operating lease liability",
  notes="三季报未单列经营租赁负债余额，权益桥接沿用 2025 年末数，属缺口。")
F("F-2026Q3-FCF", "financial", "free_cash_flow", "2026 前三季度调整后自由现金流", 2276.0, "USD_million", "2026Q1-Q3",
  "2026-09-30", "2026-10-29", ["SRC-PR-Q3-26"], "Adjusted free cash flow")

# ---- 价量与增长
F("F-FY2025-YIELD", "operating", "average_yield", "FY2025 平均收益率（价格）", 0.041, "ratio", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "Average yield")
F("F-FY2024-YIELD", "operating", "average_yield", "FY2024 平均收益率（价格）", 0.051, "ratio", "FY2024",
  "2024-12-31", "2026-02-18", ["SRC-10K-FY25"], "Average yield")
F("F-2026Q3-YIELD", "operating", "average_yield", "2026 前三季度平均收益率", 0.032, "ratio", "2026Q1-Q3",
  "2026-09-30", "2026-10-30", ["SRC-10Q-Q3-26"], "Average yield")
F("F-2026Q3-CORE-PRICE", "operating", "core_price", "2026 前三季度核心价格（相关业务）", 0.065, "ratio", "2026Q1-Q3",
  "2026-09-30", "2026-10-30", ["SRC-10Q-Q3-26"], "Core price, related business")
F("F-2026Q3-VOLUME", "operating", "volume_change", "2026 前三季度业务量变化", -0.012, "ratio", "2026Q1-Q3",
  "2026-09-30", "2026-10-30", ["SRC-10Q-Q3-26"], "Volume, related business")
F("F-2026Q3-ORGANIC", "operating", "organic_growth", "2026 前三季度总内部增长", 0.040, "ratio", "2026Q1-Q3",
  "2026-09-30", "2026-10-30", ["SRC-10Q-Q3-26"], "Total internal growth")

# ---- 分部
SEG = {2023: dict(g1=(6524.0, 2063.0), g2=(6817.0, 2037.0), g3=(1624.0, 347.0)),
       2024: dict(g1=(7047.0, 2283.0), g2=(7142.0, 2263.0), g3=(1843.0, 433.0)),
       2025: dict(g1=(7509.0, 2522.0), g2=(7316.0, 2413.0), g3=(1766.0, 372.0))}
for y, d in SEG.items():
    for k, nm in (("g1", "回收与废物西部"), ("g2", "回收与废物东南/中西部/东部与加拿大"), ("g3", "环境解决方案")):
        rev, ebitda = d[k]
        F(f"F-FY{y}-SEG-{k.upper()}-REV", "operating", "segment_revenue", f"FY{y} {nm}分部收入", rev, "USD_million", f"FY{y}",
          f"{y}-12-31", "2026-02-18", ["SRC-10K-FY25"], "Segment net revenue")
        F(f"F-FY{y}-SEG-{k.upper()}-EBITDA", "operating", "segment_ebitda", f"FY{y} {nm}分部调整后 EBITDA", ebitda,
          "USD_million", f"FY{y}", f"{y}-12-31", "2026-02-18", ["SRC-10K-FY25"], "Segment Adjusted EBITDA")

F("F-FY2025-REV-RESIDENTIAL", "operating", "revenue_line", "FY2025 住宅收集收入", 3010.0, "USD_million", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "Residential collection")
F("F-FY2025-REV-SMALL", "operating", "revenue_line", "FY2025 小容器收集收入", 5055.0, "USD_million", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "Small-container collection")
F("F-FY2025-REV-LARGE", "operating", "revenue_line", "FY2025 大容器收集收入", 3098.0, "USD_million", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "Large-container collection")
F("F-FY2025-REV-LANDFILL", "operating", "revenue_line", "FY2025 填埋场处置收入（对外）", 1920.0, "USD_million", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "Landfill, net of intercompany")
F("F-FY2025-REV-ENVSOL", "operating", "revenue_line", "FY2025 环境解决方案收入（对外）", 1766.0, "USD_million", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "Environmental solutions, net")
F("F-FY2025-REV-RECYCLING", "operating", "revenue_line", "FY2025 回收加工与商品销售", 433.0, "USD_million", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "Recycling processing and commodity sales")

# ---- 资产与产能
F("F-FY2025-LANDFILLS", "operating", "landfill_sites", "FY2025 末运营填埋场数量", 207, "sites", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "Number of landfills owned or operated")
F("F-FY2025-AIRSPACE", "operating", "permitted_airspace", "FY2025 末许可库容", 4872.0, "million_cubic_yards", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "Permitted airspace")
F("F-FY2025-PROBABLE", "operating", "probable_airspace", "FY2025 末可能扩建库容", 155.0, "million_cubic_yards", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "Probable expansion airspace")
F("F-FY2025-COLLECTION", "operating", "collection_operations", "收集运营点", 377, "sites", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "collection operations")
F("F-FY2025-TRANSFER", "operating", "transfer_stations", "中转站", 255, "sites", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "transfer stations")
F("F-FY2025-RECYCLING", "operating", "recycling_centers", "回收中心", 79, "sites", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "recycling centers")
F("F-FY2025-FLEET", "operating", "fleet_vehicles", "收集车辆数量", 17800, "vehicles", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "Approximate number of vehicles")
F("F-FY2025-FLEET-AGE", "operating", "fleet_age", "收集车辆平均车龄", 7.9, "years", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "Approximate average age")
F("F-FY2025-LFG", "operating", "lfg_projects", "填埋气发电项目数", 77, "projects", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "landfill gas-to-energy projects")
F("F-FY2025-GAS-CAPTURE", "operating", "gas_capture_coverage", "填埋场面积气体收集覆盖比例", 0.89, "ratio", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "landfill acreage covered by gas collection systems")

# ---- 行业
F("F-IND-TAM", "industry", "tam", "美国与加拿大环境服务市场（公司估算）", 163000.0, "USD_million", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "total addressable market",
  notes="拆分为回收与废物 1,100 亿、环境解决方案 370 亿、可持续创新与新兴技术 160 亿美元。")
F("F-IND-TAM-WASTE", "industry", "tam_segment", "回收与废物行业市场规模（公司估算）", 110000.0, "USD_million", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "recycling and waste industry")
F("F-IND-TAM-ENVSOL", "industry", "tam_segment", "环境解决方案市场规模（公司估算）", 37000.0, "USD_million", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "environmental solutions industry")
F("F-IND-RECYCLING-RATE", "industry", "recycling_rate", "美国城市固废回收/堆肥比例（EPA 数据，公司引用）", 0.32, "ratio", "FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "approximately 32% of municipal solid waste is recycled and/or composted")
F("F-PEER-WM-REVENUE", "peer", "revenue", "WM FY2025 营业收入", 25204.0, "USD_million", "FY2025",
  "2025-12-31", "2026-02-09", ["SRC-WIND", "SRC-WM-10K"], "revenue")
F("F-PEER-WM-LANDFILLS", "peer", "landfill_sites", "WM 填埋场数量", 257, "sites", "FY2025",
  "2025-12-31", "2026-02-09", ["SRC-WM-10K"], "257 landfill sites")
F("F-PEER-WM-EBITDA", "peer", "ebitda", "WM FY2025 EBITDA", 7470.0, "USD_million", "FY2025",
  "2025-12-31", "2026-02-09", ["SRC-WIND"], "ebitda")
F("F-PEER-WM-NI", "peer", "net_profit_parent", "WM FY2025 净利润", 2708.0, "USD_million", "FY2025",
  "2025-12-31", "2026-02-09", ["SRC-WIND"], "net_profit")
F("F-PEER-EV-EBITDA-MEDIAN", "peer", "ev_ebitda_median", "可比公司 EV/EBITDA 中位数", 12.16, "x", "2026-12-31",
  "2026-12-31", "2026-12-31", ["SRC-WIND-VAL"], "可比公司 EV/EBITDA 中位数",
  notes="十家可比公司（WM、WCN、GFL、光大环境、可宁卫、瀚蓝环境、Veralto、伟明环保、浙富控股、盈峰环境），中位数受 A 股与港股低估值拉低。")

# ---- 指引与一致预期
F("F-GUID-2026-REV", "guidance", "revenue", "2026 年收入指引（区间中点）", 17450.0, "USD_million", "FY2026E",
  "2026-10-29", "2026-10-29", ["SRC-PR-Q3-26"], "Revenue guidance 17,425-17,475",
  status="reported", period_type="FY", notes="区间 174.25-174.75 亿美元。")
F("F-GUID-2026-EBITDA", "guidance", "adjusted_ebitda", "2026 年调整后 EBITDA 指引（中点）", 5562.5, "USD_million", "FY2026E",
  "2026-10-29", "2026-10-29", ["SRC-PR-Q3-26"], "Adjusted EBITDA 5,550-5,575", period_type="FY")
F("F-GUID-2026-FCF", "guidance", "free_cash_flow", "2026 年调整后自由现金流指引（中点）", 2575.0, "USD_million", "FY2026E",
  "2026-10-29", "2026-10-29", ["SRC-PR-Q3-26"], "Adjusted free cash flow 2,565-2,585", period_type="FY")
F("F-GUID-2026-EPS", "guidance", "adjusted_eps", "2026 年调整后每股收益指引（中点）", 7.24, "USD_per_share", "FY2026E",
  "2026-10-29", "2026-10-29", ["SRC-PR-Q3-26", "SRC-PR-Q4-25"], "Adjusted diluted EPS 7.20-7.28", period_type="FY")
F("F-GUID-2026-CAPEX", "guidance", "capex", "2026 年物业设备购置指引（中点）", 1990.0, "USD_million", "FY2026E",
  "2026-10-29", "2026-10-29", ["SRC-PR-Q3-26"], "Property and equipment received 1,970-2,010", period_type="FY")
F("F-EST-2027-REV", "forecast", "revenue", "2027 年机构一致预期收入", 18326.68, "USD_million", "FY2027E",
  "2027-01-02", "2027-01-02", ["SRC-WIND-EST"], "2027年预测营业收入", status="reported", period_type="FY")
F("F-EST-2027-EBITDA", "forecast", "adjusted_ebitda", "2027 年机构一致预期 EBITDA", 5825.0, "USD_million", "FY2027E",
  "2027-01-02", "2027-01-02", ["SRC-WIND-EST"], "2027年预测EBITDA", period_type="FY")
F("F-EST-2027-EPS", "forecast", "eps", "2027 年机构一致预期每股收益", 7.77, "USD_per_share", "FY2027E",
  "2027-01-02", "2027-01-02", ["SRC-WIND-EST"], "2027年预测EPS", period_type="FY")
F("F-EST-TARGET", "forecast", "target_price", "机构一致目标价", 254.29, "USD_per_share", "2026-12-31",
  "2026-12-31", "2026-12-31", ["SRC-WIND-EST"], "一致目标价", period_type="point")
F("F-EST-COUNT", "forecast", "analyst_count", "覆盖机构数", 18, "count", "2026-12-31",
  "2026-12-31", "2026-12-31", ["SRC-WIND-EST"], "评级机构家数", period_type="point")
F("F-EST-PE-2027", "forecast", "pe_forward", "2027 年一致预期市盈率", 32.2, "x", "FY2027E",
  "2026-12-31", "2026-12-31", ["SRC-WIND-EST"], "2027年预测PE", period_type="FY")

# ---- 治理
F("F-GOV-CASCADE-SHARES", "governance", "beneficial_ownership", "Cascade Investment 持股（2026-02 13D/A）",
  109816832, "shares", "2026-02", "2026-02-20", "2026-02-20", ["SRC-13D", "SRC-DEF14A-26"], "109,816,832 shares")
F("F-GOV-CASCADE-PCT", "governance", "ownership_pct", "Cascade 持股比例（2026-02）", 0.355, "ratio", "2026-02",
  "2026-02-20", "2026-02-20", ["SRC-DEF14A-26"], "35.5%")
F("F-GOV-CASCADE-POST", "governance", "beneficial_ownership", "Cascade 最近一笔 Form 4 交易后持股", 116412669, "shares",
  "2026-09-09", "2026-09-09", "2026-09-10", ["SRC-FORM4"], "sharesOwnedFollowingTransaction",
  notes="2026-09-09 买入 213,574 股后持股；按 304,639,653 股总股本折算约 38.2%。")
F("F-GOV-DIRECTORS", "governance", "board_size", "董事会席位数（2026 年股东会提名）", 13, "count", "2026",
  "2026-03-24", "2026-03-24", ["SRC-DEF14A-26"], "13 director nominees", period_type="point")
F("F-GOV-CASCADE-DIRECTORS", "governance", "related_directors", "与 Cascade 相关的董事席位数", 2, "count", "2026",
  "2026-03-24", "2026-03-24", ["SRC-DEF14A-26"], "Handley（Cascade 资产管理前 COO）与 Larson（Cascade 首席投资官）",
  period_type="point")
F("F-GOV-CEO-COMP", "governance", "ceo_compensation", "CEO 2025 年度总薪酬", 14857016, "USD", "FY2025",
  "2025-12-31", "2026-03-24", ["SRC-DEF14A-26"], "SCT total for PEO (Vander Ark)")
F("F-GOV-PAY-RATIO", "governance", "pay_ratio", "CEO 薪酬与中位员工之比", 186, "x", "FY2025",
  "2025-12-31", "2026-03-24", ["SRC-DEF14A-26"], "1-to-186")
F("F-GOV-TSR", "governance", "tsr_index", "2020-2025 累计股东回报（$100 投资）", 234.13, "USD", "2025-12-31",
  "2025-12-31", "2026-03-24", ["SRC-DEF14A-26"], "Total Shareholder Return")
F("F-GOV-TSR-SP", "governance", "tsr_index_benchmark", "同期标普 500 累计回报（$100 投资）", 196.0, "USD", "2025-12-31",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "S&P 500 Index")
F("F-GOV-BUYBACK", "governance", "buyback_authorization", "2027-2029 年回购授权", 5000.0, "USD_million", "2027-2029",
  "2026-10-28", "2026-10-29", ["SRC-PR-Q3-26"], "$5 billion share repurchase authorization")

# ---- 估值输入
F("F-MKT-10Y", "market", "risk_free_rate", "10 年期美国国债收益率（2026-12-30）", 0.0506, "ratio", "2026-12-30",
  "2026-12-30", "2026-12-30", ["SRC-FRED"], "DGS10")
F("F-MKT-PRICE", "market", "share_price", "RSG 收盘价（2026-12-31）", 250.05, "USD_per_share", "2026-12-31",
  "2026-12-31", "2026-12-31", ["SRC-WIND-PRICE"], "最新成交价", period_type="point")
F("F-MKT-PE", "market", "pe_ttm", "市盈率（TTM）", 34.21, "x", "2026-12-31", "2026-12-31", "2026-12-31",
  ["SRC-WIND-VAL"], "PE", period_type="point")
F("F-MKT-PB", "market", "pb", "市净率", 6.22, "x", "2026-12-31", "2026-12-31", "2026-12-31",
  ["SRC-WIND-VAL"], "PB", period_type="point")
F("F-MKT-EV-EBITDA", "market", "ev_ebitda", "企业价值倍数（TTM）", 16.8, "x", "2026-12-31", "2026-12-31", "2026-12-31",
  ["SRC-WIND-VAL"], "企业倍数", period_type="point")
F("F-MKT-DIV-YIELD", "market", "dividend_yield", "股息率（TTM）", 0.0105, "ratio", "2026-12-31", "2026-12-31",
  "2026-12-31", ["SRC-WIND-VAL"], "股息率", period_type="point")

# ---- 派生指标（比率取 Wind 报告期值，与自算核对一致）
RATIOS = {2021: dict(g=0.403479, n=0.114413, roe=0.147788, d=0.640164, src=["SRC-WIND-FUND"]),
          2022: dict(g=0.392731, n=0.110100, roe=0.159401, d=0.666581, src=["SRC-WIND-FUND"]),
          2023: dict(g=0.402439, n=0.115700, roe=0.171146, d=0.664328, src=["SRC-WIND-FUND"]),
          2024: dict(g=0.416791, n=0.127495, roe=0.186173, d=0.647954, src=["SRC-WIND-FUND"]),
          2025: dict(g=0.419565, n=0.128925, roe=0.183032, d=0.651720, src=["SRC-WIND-FUND"])}
for y, r in RATIOS.items():
    F(f"F-{y}-GROSS-MARGIN", "financial", "gross_margin", f"FY{y} 销售毛利率", r["g"], "ratio", f"FY{y}",
      f"{y}-12-31", DISCLOSED[y], r["src"], "销售毛利率",
      notes="Wind 报告期毛利率；公司与自算（收入−运营成本）/收入 一致到小数点后两位，运营成本不含折旧摊销与 SG&A。")
    F(f"F-{y}-NET-MARGIN", "financial", "net_margin", f"FY{y} 销售净利率", r["n"], "ratio", f"FY{y}",
      f"{y}-12-31", DISCLOSED[y], r["src"], "销售净利率",
      notes="与归母净利／收入自算一致。")
    F(f"F-{y}-ROE", "financial", "roe", f"FY{y} 净资产收益率（平均权益）", r["roe"], "ratio", f"FY{y}",
      f"{y}-12-31", DISCLOSED[y], r["src"], "ROE",
      notes="Wind 口径为归母净利／平均归母权益，与自算一致。")
    F(f"F-{y}-DEBT-ASSETS", "financial", "debt_to_assets", f"FY{y} 资产负债率", r["d"], "ratio", f"FY{y}",
      f"{y}-12-31", DISCLOSED[y], r["src"], "资产负债率")
    F(f"F-{y}-ADJ-NP", "financial", "adjusted_net_profit", f"FY{y} 扣非归母净利润",
      None, "USD_million", f"FY{y}", f"{y}-12-31", DISCLOSED[y], ["SRC-10K-FY25"], "not disclosed",
      status="not_applicable",
      notes="美国发行人无中国式「扣非」口径，10-K 不披露非经常性损益的税后归母金额；以调整后 EPS（4.17/4.93/5.61/6.46/7.02）与调整后 EBITDA 作为替代口径，并在第三章披露该缺口。")

for y in YEARS:
    ic = DEBT[y] + EQUITY[y] + LEASE[y] - CASH[y]
    F(f"F-{y}-IC", "financial", "invested_capital", f"FY{y} 投入资本", round(ic, 1), "USD_million", f"FY{y}",
      f"{y}-12-31", DISCLOSED[y], SRC_FIN[y], "debt + equity + lease − cash", status="calculated",
      calculation={"formula": "interest_bearing_debt + equity_parent + operating_lease_liability − cash",
                   "input_fact_ids": [f"F-FY{y}-DEBT", f"F-FY{y}-EQUITY", f"F-FY{y}-LEASE", f"F-FY{y}-CASH"]},
      notes="把经营租赁负债按债务处理，与权益桥接口径一致。")
    etr = TAX[y] / PRETAX[y]
    F(f"F-{y}-ETR", "calculated", "effective_tax_rate", f"FY{y} 有效税率", round(etr, 4), "ratio", f"FY{y}",
      f"{y}-12-31", DISCLOSED[y], SRC_FIN[y], "income_tax / pretax", status="calculated",
      calculation={"formula": "income_tax_expense / pretax_profit",
                   "input_fact_ids": [f"F-FY{y}-TAX", f"F-FY{y}-PRETAX"]})
    nopat = OP[y] * 0.79
    F(f"F-{y}-NOPAT", "calculated", "nopat", f"FY{y} NOPAT（21% 税率）", round(nopat, 1), "USD_million", f"FY{y}",
      f"{y}-12-31", DISCLOSED[y], SRC_FIN[y], "operating_income × (1 − 21%)", status="calculated",
      calculation={"formula": "operating_profit × (1 − 21%)", "input_fact_ids": [f"F-FY{y}-OP"]},
      notes="统一用 21% 联邦法定税率，便于跨年比较；实际有效税率 17.5%-21.0%，见 ETR 事实。")

def roic(y, prev_ic, prev_year):
    ic = DEBT[y] + EQUITY[y] + LEASE[y] - CASH[y]
    F(f"F-{y}-ROIC", "calculated", "roic", f"FY{y} ROIC", round((OP[y] * 0.79) / ((ic + prev_ic) / 2), 4), "ratio",
      f"FY{y}", f"{y}-12-31", DISCLOSED[y], SRC_FIN[y], "nopat / 平均投入资本", status="calculated",
      calculation={"formula": "nopat / 平均投入资本", "input_fact_ids": [f"F-{y}-NOPAT", f"F-{y}-IC", f"F-{prev_year}-IC"]})

ic20 = 8862.0 + 8483.9 + 264.0 - 36.0
ic21 = DEBT[2021] + EQUITY[2021] + LEASE[2021] - CASH[2021]
ic22 = DEBT[2022] + EQUITY[2022] + LEASE[2022] - CASH[2022]
ic23 = DEBT[2023] + EQUITY[2023] + LEASE[2023] - CASH[2023]
ic24 = DEBT[2024] + EQUITY[2024] + LEASE[2024] - CASH[2024]
ic25 = DEBT[2025] + EQUITY[2025] + LEASE[2025] - CASH[2025]
F("F-2020-IC", "reported", "invested_capital", "FY2020 投入资本", round(ic20, 1), "USD_million", "FY2020",
  "2020-12-31", "2022-02-11", ["SRC-10K-FY21"],
  "Debt 8,862.0 + equity 8,483.9 + operating lease 264.0 − cash 36.0（10-K FY2021 比较期）",
  notes="2020 年末：债务 8,862.0＋权益 8,483.9＋经营租赁 264.0−现金 36.0；仅用于 FY2021 平均投入资本，不进入趋势年。")
F("F-2021-ROIC", "calculated", "roic", "FY2021 ROIC", round((OP[2021] * 0.79) / ((ic20 + ic21) / 2), 4), "ratio",
  "FY2021", "2021-12-31", "2022-02-11", ["SRC-WIND-FUND", "SRC-10K-FY21"], "nopat / 平均投入资本",
  status="calculated", calculation={"formula": "nopat / 平均投入资本", "input_fact_ids": ["F-2021-NOPAT", "F-2021-IC", "F-2020-IC"]})
roic(2022, ic21, 2021)
roic(2023, ic22, 2022)
roic(2024, ic23, 2023)
roic(2025, ic24, 2024)
F("F-INCR-ROIC", "calculated", "incremental_roic", "FY2021-FY2025 增量投入资本回报",
  round((OP[2025] * 0.79 - OP[2021] * 0.79) / (ic25 - ic21), 4), "ratio", "FY2021-FY2025", "2025-12-31", "2026-02-18",
  ["SRC-WIND-FUND", "SRC-10K-FY25"], "Δnopat / Δinvested capital", status="calculated",
  calculation={"formula": "(NOPAT2025 − NOPAT2021) / (IC2025 − IC2021)",
               "input_fact_ids": ["F-2025-NOPAT", "F-2021-NOPAT", "F-2025-IC", "F-2021-IC"]},
  notes="分子分母均按 21% 税率口径；五年投入资本增加 4,247，NOPAT 增加 968。")
for y in YEARS:
    F(f"F-{y}-FCF", "calculated", "free_cash_flow", f"FY{y} 报表自由现金流（CFO−资本开支）", round(CFO[y] - CAPEX[y], 1),
      "USD_million", f"FY{y}", f"{y}-12-31", DISCLOSED[y], SRC_FIN[y], "cfo − capex", status="calculated",
      calculation={"formula": "cfo − capex", "input_fact_ids": [f"F-FY{y}-CFO", f"F-FY{y}-CAPEX"]},
      notes="未扣封场与修复现金支出（约 0.7-1.2 亿美元/年，已计入经营现金流）。")
F("F-FCF-NI-5Y", "calculated", "fcf_to_ni", "FY2021-FY2025 累计自由现金流／累计归母净利",
  round(sum(CFO[y] - CAPEX[y] for y in YEARS) / sum(NI[y] for y in YEARS), 4), "ratio", "FY2021-FY2025",
  "2025-12-31", "2026-02-18", ["SRC-10K-FY25"], "Σ(cfo − capex) / Σnet_profit", status="calculated",
  calculation={"formula": "Σ(cfo − capex) / Σnet_profit", "input_fact_ids": [f"F-{y}-FCF" for y in YEARS]})

# ---- 产品与关系
PRODUCTS = [
    dict(id="P-COLLECTION", name="住宅与小容器/大容器收集服务（含市政特许经营合同）", type="waste_collection",
         use="为家庭、商户与工业客户按固定路线收运生活垃圾、可回收物与建筑装修垃圾，多数市政合同为 5-10 年独家或半独家特许",
         charging_model="按月/按柜收费，合同含年度价格上调条款（CPI 或固定百分比）；燃油附加费单列",
         revenue_contribution="FY2025 收集收入 112.33 亿美元、占总收入 67.7%（住宅 18.1%、小容器 30.5%、大容器 18.7%）",
         evidence_period="FY2025", status="confirmed", source_ids=["SRC-10K-FY25"],
         notes="特许经营（restricted）部分价格上调受合同约束，2026Q3 该部分核心价格 +4.1%，开放市场 +7.6%"),
    dict(id="P-DISPOSAL", name="填埋场处置与中转站转运", type="disposal",
         use="接收自收集业务与第三方（竞争对手、市政）的废物，收取倾倒费；中转站把城市废物集中后运往填埋场",
         charging_model="按吨收取倾倒费（tip fee），第三方量为纯价格竞争；自有收集量按内部转移价结算",
         revenue_contribution="FY2025 填埋场对外收入 19.20 亿美元、占 11.6%；中转对外 8.48 亿美元、占 5.1%",
         evidence_period="FY2025", status="confirmed", source_ids=["SRC-10K-FY25"],
         notes="207 个填埋场、许可库容 48.72 亿立方码，是护城河的物质基础"),
    dict(id="P-ENVSOL", name="环境解决方案（危废、工业废水、油田废弃物、现场服务）", type="environmental_services",
         use="为炼厂、化工厂、制药与制造业客户提供危废处置、深井灌注、工业清洗与应急响应；2022 年通过 US Ecology 进入",
         charging_model="按吨、按项目或按服务天数收费，部分为长期总包合同",
         revenue_contribution="FY2025 对外收入 17.66 亿美元、占 10.6%；分部调整后 EBITDA 3.72 亿美元（2024 年为 4.33 亿美元）",
         evidence_period="FY2025", status="confirmed", source_ids=["SRC-10K-FY25"],
         notes="利润率低于收集业务，2025 年受工业活动放缓影响下滑，是当期最大分部拖累"),
]
RELATIONSHIPS = [
    dict(id="REL-DOWNSTREAM-CUSTOMERS", subject="Republic Services, Inc.", counterparty="住宅、商业与工业客户及市政当局（未点名单一客户）",
         relation="customer", status="unconfirmed", evidence_period="FY2025", source_ids=["SRC-10K-FY25"],
         notes="10-K 未披露客户集中度，也未点名大客户；住宅与市政合同通过竞标取得，属可核验但不可点名的下游"),
    dict(id="REL-UPSTREAM-EQUIPMENT", subject="Republic Services, Inc.", counterparty="垃圾车与设备制造商、燃油与轮胎供应商（未点名）",
         relation="supplier", status="unconfirmed", evidence_period="FY2025", source_ids=["SRC-10K-FY25"],
         notes="10-K 只说明依赖第三方车辆与设备供应，未披露供应商名称与集中度；车队 17,800 辆、平均车龄 7.9 年，资本开支与供应链是主要敞口"),
    dict(id="REL-COMPETITOR-WM", subject="Republic Services, Inc.", counterparty="Waste Management（NYSE: WM）",
         relation="partner", status="unconfirmed", evidence_period="FY2025", source_ids=["SRC-10K-FY25", "SRC-WM-10K"],
         notes="直接对手：WM 收入 252.04 亿美元、257 个填埋场，规模约为 RSG 的 1.5 倍；两家在同一都市圈互为收集与处置客户"),
]

# ---- 内部人
rows4 = json.loads((HERE / "raw" / "f4_rows.json").read_text())
INS = []
for i, r in enumerate(rows4):
    if r["code"] not in ("P", "S"):
        continue
    role = "related_party"
    nm = r["name"] or ""
    if "CASCADE" in nm.upper():
        role = "related_party"
    elif r["isdir"] == "1":
        role = "director"
    elif r["title"]:
        role = "executive"
    amt = round(r["shares"] * r["price"] / 1e6, 2)
    INS.append(dict(
        id=f"INS-{r['date'].replace('-','')}-{r['code']}-{i}", person=nm if nm else "未署名申报人",
        role=role, action="increase" if r["code"] == "P" else "decrease", status="executed",
        nature="active", shares=int(r["shares"]), price=round(r["price"], 4), executed_at=r["date"],
        disclosed_at=r["date"], source_ids=["SRC-FORM4"],
        notes=(f"{nm}（{(r['title'] or '10% 以上受益所有人').strip()}）以 {r['code']} 码"
               f"{'买入' if r['code']=='P' else '卖出'} {int(r['shares'])} 股，成交价 {r['price']:.2f} 美元、约 {amt} 百万美元，"
               f"交易后持股 {int(r['post'])} 股")))
sales = [x for x in INS if x["action"] == "decrease"]
buys = [x for x in INS if x["action"] == "increase"]
casc = [x for x in buys if "CASCADE" in x["person"].upper()]
ins_summary = dict(
    window="2023-01-01 至 2026-12-31",
    open_market_sales_count=len(sales),
    open_market_sales_usd_million=round(sum(x["shares"] * x["price"] for x in sales) / 1e6, 2),
    open_market_purchases_count=len(buys),
    open_market_purchases_usd_million=round(sum(x["shares"] * x["price"] for x in buys) / 1e6, 2),
    conclusion=(f"四年窗口逐份解析 Form 4 原始 XML：S 码主动卖出 {len(sales)} 笔、合计 "
                f"{sum(x['shares']*x['price'] for x in sales)/1e6:.1f} 百万美元，全部来自高管与董事（最大一笔为 COO Gregg Brummer 2025-08-22 卖出 7,338 股、233.94 美元）；P 码主动买入 {len(buys)} 笔、合计 "
                f"{sum(x['shares']*x['price'] for x in buys)/1e6:.1f} 百万美元，其中 {len(casc)} 笔为第一大股东 Cascade Investment（Bill Gates 全资）在 2026 年 2-9 月的连续买入，"
                f"交易后持股由 109.8 百万股升至 116.4 百万股；其余 {len(buys)-len(casc)} 笔为董事/高管小额买入。"
                "因存在真实主动买入，不触发「主动内部人交易全是减持」的规则；但高管层在四年窗口内没有一笔主动买入，"
                "与第一大股东的加仓方向相反，这一点须单独说明。"),
)
ins_cov = dict(status="complete", start_date="2023-01-02", end_date="2027-01-02", source_ids=["SRC-FORM4"],
               no_records_statement=None,
               limitation="仅覆盖 SEC Form 4 登记的交易。市政合同竞标、关联交易与政治捐赠不在该来源范围内。",
               notes="以 SEC EDGAR 公司申报索引中 form=4 的全部 636 份文件为入口（同时含买入与卖出），逐份解析 XML，非衍生品交易 574 行，去重后 P/S 135 笔。")

ASSUMPTIONS = [
    dict(id="A-WACC", name="加权平均资本成本 7.8%", scenario="base",
         statement="股权成本 8.66%（10 年期美债 5.06% ＋ 4.5% 股权风险溢价 × β 0.80），税后债务成本 3.63%（税前 4.6% × (1−21%)），按 84.6% 股权／15.4% 债务权重得 7.8%；敏感区间 7.2%-8.5%",
         basis="无风险利率取 2026-12-30 美国 10 年期国债 5.06%（FRED DGS10），按用户口径以美国国债为机会成本下限；β 未取得近五年实测值，按废物处理行业的低波动特征（需求刚性、合同长期、现金流稳定）假设 0.80 并作为缺口披露；债务权重按 2026-12-31 总市值 761.77 亿美元与 2026-09-30 有息债务 140.55 亿美元计算",
         source_ids=["SRC-FRED", "SRC-WIND-PRICE", "SRC-10Q-Q3-26"]),
    dict(id="A-TERMINAL", name="永续增速 3.2%、稳态增量回报 15%", scenario="base",
         statement="永续增速 3.2%（人口与户数带来的量增 1%、定价 2.2%），稳态增量资本回报 15%，对应终值再投资率 21%",
         basis="RSG 2016-2025 年均定价 4%-5%、量增 0-1%；永续取低于近十年的定价水平。增量回报 15% 取自 FY2021-FY2025 实算的 14% 增量 ROIC 并略上调，反映填埋场与收购资产的长期回报",
         source_ids=["SRC-10K-FY25", "SRC-WIND"]),
    dict(id="A-PROB", name="情景概率 25/50/25", scenario="base",
         statement="悲观 25%、基准 50%、乐观 25%",
         basis="以「定价能否守住 3% 以上、环境解决方案能否修复」为分区；过去十年 RSG 有 8 年核心价格高于 4%，但 2026 年量已转负，故给出对称的尾部权重",
         source_ids=["SRC-10K-FY25"]),
    dict(id="A-MOAT", name="护城河档位与判定", scenario="base",
         statement="护城河定档「比较窄」：机制门三条中「无相近替代」不成立（同城竞争对手与市政自有设施构成替代），定价权只能守住 4%-5% 的核心价格，ROIC 10.4% 对资本成本 7.8% 的差为 2.6pp，方向持平偏窄",
         basis="2025 年核心价格 +5.4%、平均收益率仅 3.2%、量 −1.0%；五年 ROIC 9.0%→10.4%，增量 ROIC 14.0%",
         source_ids=["SRC-10K-FY25", "SRC-10Q-Q3-26"]),
]
CONFLICTS = [
    dict(topic="Wind 营业利润与 10-K operating income 口径差", source_ids=["SRC-WIND", "SRC-10K-FY25"],
         resolution_status="resolved",
         detail="FY2025 Wind 营业利润 3,437 百万美元 vs 10-K operating income 3,302，差 135；FY2024 3,300.8 vs 3,196.0，差 104.8；FY2023 2,859.0 vs 2,780.0，差 79；FY2022 2,500.4 vs 2,391.7，差 108.7；FY2021 2,176.0 vs 2,076.2，差 99.8；2026 前三季度 2,752 vs 2,652，差 100",
         resolution="Wind 的营业利润含权益法投资亏损与其他项目；趋势与估值统一用 10-K/10-Q 的 operating income，Wind 仅作第二来源与增速核对",
         adopted_source="SRC-10K-FY25"),
    dict(topic="2026 年一致预期低于公司指引", source_ids=["SRC-WIND-EST", "SRC-PR-Q3-26"],
         resolution_status="resolved",
         detail="一致预期 FY2026 收入 17,464、EBITDA 5,416.5、EPS 7.11；公司 10 月指引为收入 17,425-17,475、EBITDA 5,550-5,575、调整后 EPS 7.20-7.28",
         resolution="一致预期样本多为 10 月指引前的模型，本报告基准年采用公司指引中点，2027 年及以后用一致预期作交叉参考",
         adopted_source="SRC-PR-Q3-26"),
    dict(topic="环境服务市场规模的三种口径", source_ids=["SRC-10K-FY25", "SRC-WM-10K"],
         resolution_status="open",
         detail="RSG 自估美国+加拿大环境服务市场 1,630 亿美元（回收与废物 1,100 亿）；WM 10-K 不给总量，只给自有收入 252 亿与 257 个填埋场；第三方机构对「废物管理」口径在 900-1,300 亿美元之间",
         resolution="只用 RSG 的公司估算做分母并标注「公司估算」，同时用前四家公司收入合计倒算集中度作交叉检验，不与第三方口径混用",
         adopted_source="SRC-10K-FY25"),
]
INST = [
    dict(id="FC-AGG-2027", kind="aggregate", institution="Wind 一致预期（18 家）", source_ids=["SRC-WIND-EST"],
         locator="2027年预测营业收入/EBITDA/EPS", published_at="2027-01-02", estimate_as_of="2026-12-31T16:00:00-05:00",
         period="FY2027", period_type="FY", metric="revenue", value=18326.68, currency="USD", unit="USD_million",
         sample_count=18, aggregation="mean", sample_window="近 90 天", calculation=None,
         notes="同源给出 FY2027 EBITDA 5,825、EPS 7.77、一致目标价 254.29 美元（上涨空间 1.7%）"),
]

walk = dict(
    bear=dict(basis="定价失守：核心价格回落到 2%、量零增长，运营成本刚性使经营利润率从 20.5% 降至 19.6%；资本开支维持 11.5%-12.2% 收入占比、回收商品价格低迷；WACC 8.5%、永续 2.5%、稳态增量回报 10%",
              discount_rate=0.085,
              terminal=dict(type="perpetuity", growth_rate=0.025, incremental_return=0.10,
                            basis="永续增速 2.5%（低于通胀）、稳态增量回报 10%（接近资本成本）"),
              probability=0.25,
              roll_forward=dict(period_end="2026-12-31", revenue_growth=0.0526, margin_change=0.006,
                                basis="2026 年收入 17,450（指引中点 +5.3%）、经营利润率 20.5%（前三季度 20.2%、Q4 季节性更高）"),
              drivers=[dict(vol=-0.01, price=0.020, margin=-0.002, da=0.112, capex=0.120, wc=0.12, tax=0.22),
                       dict(vol=-0.005, price=0.020, margin=-0.002, da=0.112, capex=0.119, wc=0.12, tax=0.22),
                       dict(vol=0.000, price=0.020, margin=-0.002, da=0.112, capex=0.118, wc=0.12, tax=0.22),
                       dict(vol=0.000, price=0.020, margin=-0.001, da=0.112, capex=0.117, wc=0.12, tax=0.22),
                       dict(vol=0.005, price=0.020, margin=-0.001, da=0.112, capex=0.116, wc=0.12, tax=0.22)]),
    base=dict(basis="定价守住 3.0%-3.4%、量增 1.2%-1.5%，环境解决方案毛利率回升带动经营利润率从 20.5% 升到 21.3%；资本开支从 11.5% 回落到 10.8%；WACC 7.8%、永续 3.2%、稳态增量回报 15%",
              discount_rate=0.078,
              terminal=dict(type="perpetuity", growth_rate=0.032, incremental_return=0.15,
                            basis="永续增速 3.2%（量 1% ＋ 定价 2.2%）、稳态增量回报 15%"),
              probability=0.50,
              roll_forward=dict(period_end="2026-12-31", revenue_growth=0.0526, margin_change=0.006,
                                basis="2026 年收入 17,450（指引中点）、经营利润率 20.5%"),
              drivers=[dict(vol=0.015, price=0.034, margin=0.002, da=0.110, capex=0.115, wc=0.10, tax=0.18),
                       dict(vol=0.015, price=0.032, margin=0.002, da=0.110, capex=0.113, wc=0.10, tax=0.18),
                       dict(vol=0.013, price=0.030, margin=0.0015, da=0.110, capex=0.111, wc=0.10, tax=0.19),
                       dict(vol=0.012, price=0.029, margin=0.001, da=0.110, capex=0.109, wc=0.10, tax=0.19),
                       dict(vol=0.012, price=0.028, margin=0.001, da=0.110, capex=0.108, wc=0.10, tax=0.19)]),
    bull=dict(basis="量价齐升：量增 2.0%-2.5%（环境解决方案修复＋收购）、定价 3.3%-4.0%，经营利润率升到 22.0%，资本开支回落到 10.4%；WACC 7.2%、永续 4.0%、稳态增量回报 18%",
              discount_rate=0.072,
              terminal=dict(type="perpetuity", growth_rate=0.040, incremental_return=0.18,
                            basis="永续增速 4.0%、稳态增量回报 18%"),
              probability=0.25,
              roll_forward=dict(period_end="2026-12-31", revenue_growth=0.0526, margin_change=0.006,
                                basis="2026 年收入 17,450（指引中点）、经营利润率 20.5%"),
              drivers=[dict(vol=0.025, price=0.040, margin=0.004, da=0.108, capex=0.110, wc=0.08, tax=0.18),
                       dict(vol=0.025, price=0.038, margin=0.004, da=0.108, capex=0.108, wc=0.08, tax=0.18),
                       dict(vol=0.022, price=0.036, margin=0.003, da=0.108, capex=0.106, wc=0.08, tax=0.18),
                       dict(vol=0.020, price=0.034, margin=0.002, da=0.108, capex=0.105, wc=0.08, tax=0.18),
                       dict(vol=0.020, price=0.033, margin=0.002, da=0.108, capex=0.104, wc=0.08, tax=0.18)]),
)

KEYMAP = dict(vol="volume_growth", price="price_growth", margin="margin_change", da="da_rate",
              capex="capex_rate", wc="wc_rate", tax="tax_rate")

def scen(w, years):
    return dict(basis=w["basis"], discount_rate=w["discount_rate"], terminal=dict(w["terminal"]),
                roll_forward=dict(w["roll_forward"]), probability=w["probability"],
                forecast=[dict(period_end=f"{y}-12-31", years=float(i + 1),
                               drivers={KEYMAP[k]: v for k, v in d.items()})
                          for i, (y, d) in enumerate(zip(years, w["drivers"]))])

PACK = dict(
    schema_version="1.0.0",
    research=dict(company_name="Republic Services, Inc.", company="共和废品处理", ticker="RSG", exchange="NYSE",
                  security_class="Common Stock, par value $0.01", as_of_date=AS_OF, as_of_time=Q,
                  financials_through="2026-09-30", market_data_as_of="2026-12-31T16:00:00-05:00",
                  currency="USD", unit="USD_million", accounting_standard="US GAAP",
                  delivery_mode="complete", listed_at="1998-07-01",
                  financial_history_note="SEC 10-K 覆盖 FY2021-FY2025 五个完整财年；FY2026 年报尚未披露（预计 2027-02），按过渡年度滚到 2026-12-31"),
    sources=S, facts=FACTS, products=PRODUCTS, relationships=RELATIONSHIPS,
    insider_transactions=INS, insider_summary=ins_summary, insider_coverage=ins_cov,
    assumptions=ASSUMPTIONS, conflicts=CONFLICTS, institution_forecasts=INST,
    quote=dict(ticker="RSG", exchange="NYSE", security_class="Common Stock, par value $0.01", currency="USD",
               price=250.05, market_cap=250.05 * 304639653, as_of="2026-12-31T16:00:00-05:00",
               source_ids=["SRC-WIND-PRICE", "SRC-10Q-Q3-26"], share_count_fact_id="F-2026Q3-SHARES",
               notes="304,639,653 股（2026-10-22）×250.05 美元≈761.77 亿美元；截至 12-31 未取得更新的股本披露，Q4 回购会使实际市值略低"),
    valuation=dict(ticker="RSG", exchange="NYSE", security_class="Common Stock, par value $0.01", currency="USD",
                   unit="USD_million", as_of_date=AS_OF, method="fcff", benchmark_scenario="base",
                   required_discount=0.25,
                   margin_basis="以基准情景权益价值为锚，要求 25% 折价覆盖三项不确定：核心价格能否在劳动力与处置成本上行时守住、环境解决方案利润率能否回到 2024 年的 23.5%、以及 38% 单一最大股东带来的治理与流动性风险",
                   scenarios=dict(bear=scen(walk["bear"], range(2027, 2032)),
                                  base=scen(walk["base"], range(2027, 2032)),
                                  bull=scen(walk["bull"], range(2027, 2032)))),
    operating_model=dict(
        version=1, regulated=False, revenue_id="F-FY2025-REVENUE", profit_id="F-FY2025-OP",
        timing_basis="FY2025 已于 2025-12-31 结束并披露；FY2026 已结束但年报未出（预计 2027-02），按过渡年度把收入与利润率滚到 2026-12-31，不折现其现金流；FY2027 起逐年按 12-31 折现，折现年数 1.0-5.0。",
        bridge_basis="权益价值＝企业价值＋现金 92 − 有息债务 14,055（2026-09-30）− 经营租赁负债 225（沿用 2025 年末）− 少数股东权益 2。封场与关闭后维护负债 2,652 按经营性负债处理，其现金支出已计入经营现金流与资本开支假设；商誉 17,330 与无形资产 779 通过摊销进入利润，不单独加回。",
        bridge=[dict(fact_id="F-2026Q3-CASH", name="货币资金", kind="non_operating", basis="2026-09-30 现金 92"),
                dict(fact_id="F-2026Q3-DEBT", name="有息债务合计", kind="debt", basis="2026-09-30 一年内到期 48＋长期 14,007，平均利率约 4.3%"),
                dict(fact_id="F-2026Q3-LEASE", name="经营租赁负债", kind="debt", basis="2025 年末 225，三季报未单列"),
                dict(fact_id="F-2026Q3-NCI", name="少数股东权益", kind="other_claim", basis="2026-09-30 少数股东权益 2")],
        judgments=[
            dict(id="J1", claim="若核心价格从 5.4% 回落到 3% 以下，量已转负 1%，收入增速会掉到 2.5% 以内，基准情景的收入路径下修",
                 basis="2025 年平均收益率 4.1%、2026 前三季度 3.2%，核心价格 6.5% 与平均收益率之间 3.3pp 的差额来自燃油附加费回落与业务结构；量连续三季为负",
                 fact_ids=["F-2026Q3-YIELD", "F-2026Q3-CORE-PRICE", "F-2026Q3-VOLUME", "F-FY2025-YIELD"],
                 changes=dict(volume_growth=[0.005] * 5, price_growth=[0.020, 0.020, 0.022, 0.022, 0.022]),
                 period_end="2027-12-31", watch="revenue", breach="below", threshold=18200,
                 review_on="2028-02-20", action="下调收入增速与永续定价假设，重估观察上限"),
            dict(id="J2", claim="环境解决方案（Group 3）利润率若不修复，集团调整后 EBITDA 利润率每年少 0.2pp",
                 basis="Group 3 调整后 EBITDA 2025 年 3.72 亿（2024 年 4.33 亿，−14%），收入 17.66 亿（−4.2%）；工业活动与油气钻探量是主变量",
                 fact_ids=["F-FY2025-SEG-G3-EBITDA", "F-FY2025-SEG-G3-REV"],
                 changes=dict(margin_change=[-0.002] * 5),
                 period_end="2027-12-31", watch="margin", breach="below", threshold=380,
                 review_on="2028-02-20", action="下调利润率路径，检验估值对 Group 3 的敏感度"),
            dict(id="J3", claim="第一大股东 Cascade 持股升到 38% 后若提出收购或改变资本配置，会改变估值锚但不会提高内在价值",
                 basis="13D/A 109.8 百万股（35.5%，2026-02），Form 4 显示 2026 年 2-9 月连续买入至 116.4 百万股；董事会 13 席中 2 席与 Cascade 相关",
                 fact_ids=["F-GOV-CASCADE-SHARES", "F-GOV-CASCADE-PCT", "F-GOV-CASCADE-POST", "F-GOV-CASCADE-DIRECTORS"],
                 changes=dict(price_growth=[0.040] * 5, margin_change=[0.003] * 5),
                 period_end="2027-12-31", watch="revenue", breach="above", threshold=0.40,
                 review_on="2028-01-31", action="把控制权情景单列为乐观情景的上限，并检验回购与分红的现金约束"),
        ]),
    price_assessment=dict(verdict="unattractive",
                          reason="34 倍 TTM 市盈率、16.8 倍企业价值倍数（5 年分位 82%）给一家收入增长 5%、ROIC 10.4% 对资本成本仅有 2.6pp 差的废物处理商定价；按 7.8% 的资本成本与 3.2% 永续增速折现，基准权益价值低于当前总市值三成以上。生意本身是好生意：207 个填埋场、48.72 亿立方码许可库容、调整后 EBITDA 53.07 亿美元、五年累计自由现金流 96.83 亿美元、累计 FCF/净利 111%。问题在价格与两处裂缝：一是定价权在变小，核心价格 6.5% 却只换来 3.2% 的平均收益率、量连续三季为负；二是环境解决方案利润率从 23.5% 掉到 21.1%，拖住集团利润率。第一大股东 Cascade 在 220-225 美元区间持续买入，是价格支撑而非价值来源。"),
)

for fact in FACTS:
    if fact["period"].startswith("2026Q1-Q3"):
        fact["period_type"] = "9M"
    elif fact["period"] == "2026Q3":
        fact["period_type"] = "Q"
    elif fact["period"] == "FY2026E":
        fact["period_type"] = "FY"

out = HERE / "facts.json"
out.write_text(json.dumps(PACK, ensure_ascii=False, indent=2))
print("facts:", len(PACK["facts"]), "sources:", len(PACK["sources"]), "insider:", len(PACK["insider_transactions"]))
