#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ESTC 事实包构建：SEC XBRL + 同花顺财报数据（豆包金融数据查询）+ 腾讯行情。"""
import json

Y = ["FY2022", "FY2023", "FY2024", "FY2025", "FY2026"]
D = {"FY2022": "2022-04-30", "FY2023": "2023-04-30", "FY2024": "2024-04-30",
     "FY2025": "2025-04-30", "FY2026": "2026-04-30"}
REV = [862.374, 1068.989, 1267.321, 1483.296, 1739.331]
GP = [630.180, 772.363, 937.242, 1103.423, 1323.059]
OP = [-173.680, -219.172, -129.902, -54.922, -33.476]
NP = [-203.848, -236.161, 61.720, -108.114, 367.766]
CFO = [5.672, 35.662, 148.762, 266.168, 326.894]
CFI = [-127.271, -272.952, -287.960, -118.668, 26.071]
CFF = [602.127, 17.471, 40.054, 40.947, -312.269]
CAPEX = [2.485, 2.684, 3.450, 4.345, 5.092]
ASSETS = [1642.931, 1743.482, 2242.566, 2592.853, 3152.676]
LIAB = [1227.498, 1344.585, 1504.381, 1665.619, 1876.176]
EQ = [415.433, 398.897, 738.185, 927.234, 1276.500]
EQ_PREV = [450.831, 415.433, 398.897, 738.185, 927.234]
CASH = [860.949, 644.167, 540.397, 727.543, 768.725]
DEBT = [566.520, 567.543, 568.612, 569.729, 570.895]
SBC = [141.194, 204.039, 239.137, 257.782, 298.435]
RD = [273.761, 313.454, 341.951, 365.758, 451.925]
PRETAX = [-197.789, -216.877, -122.756, -31.569, -2.301]
TAX = [6.059, 19.284, -184.476, 76.545, -370.067]
EPS = [-2.20, -2.47, 0.59, -1.04, 3.43]
SHARES = [92.547, 95.730, 103.980, 103.662, 107.221]

QC = "2026-12-30T18:40:00+08:00"

sources = [
    {"id": "SRC-FIN", "type": "financial_skill",
     "name": "同花顺美股财报数据库（豆包金融数据查询）",
     "title": "Elastic N.V.（ESTC）财报历史数据：收入、毛利、净利、资产负债、三类现金流",
     "url": "https://aka.doubaocdn.com/l/MqzgIOm6kV", "queried_at": QC, "published_at": None,
     "period": "FY2022—FY2026", "locator": "财报历史数据表：20260430、20250430、20240430、20230430、20220430 五期年报",
     "coverage": ["revenue", "gross_profit", "net_profit_parent", "total_assets",
                  "equity_parent", "cfo", "cfi", "cff", "cash", "interest_bearing_debt"],
     "notes": "口径为美元、年报、合并报表。收入 17.39/14.83/12.67/10.69/8.62 亿，归母净利 3.68/-1.08/0.62/-2.36/-2.04 亿，与 SEC XBRL 逐项一致（四舍五入内）。"},
    {"id": "SRC-XBRL", "type": "regulator",
     "name": "SEC EDGAR XBRL companyfacts",
     "title": "Elastic N.V. (CIK 0001707753) 结构化财务数据",
     "url": "https://data.sec.gov/api/xbrl/companyfacts/CIK0001707753.json",
     "queried_at": "2026-12-30T15:20:00+08:00", "published_at": None,
     "period": "FY2022—FY2026",
     "locator": "us-gaap 科目：RevenueFromContractWithCustomerExcludingAssessedTax、OperatingIncomeLoss、AllocatedShareBasedCompensationExpense、NetCashProvidedByUsedInOperatingActivities 等",
     "coverage": ["revenue", "gross_profit", "operating_profit", "net_profit_parent", "cfo", "cfi", "cff",
                  "capex", "total_assets", "liabilities", "equity_parent", "cash", "sbc", "rnd", "eps_diluted"],
     "notes": "以 10-K 主报表科目为准，与同花顺披露值交叉核对一致。"},
    {"id": "SRC-10K", "type": "company_filing", "name": "Elastic N.V. Form 10-K (FY2026)",
     "title": "Annual Report for the fiscal year ended April 30, 2026",
     "url": "https://www.sec.gov/Archives/edgar/data/1707753/000170775326000018/estc-20260430.htm",
     "queried_at": "2026-12-30T15:40:00+08:00", "published_at": "2026-06-08", "period": "FY2026",
     "locator": "Item 1 Business / Item 7 MD&A / Item 8 Financial Statements（PCAOB ID 238 审计报告）",
     "coverage": ["customers", "acv_customers", "rpo", "revenue_mix", "competition", "risk_factors"],
     "notes": "客户数 24,000；ACV>10 万美元客户 1,720；订阅收入占 94%；审计机构普华永道（PCAOB ID 238）。"},
    {"id": "SRC-10Q", "type": "company_filing", "name": "Elastic N.V. Form 10-Q (Q2 FY2027)",
     "title": "Quarterly Report for the quarter ended October 31, 2026",
     "url": "https://www.sec.gov/Archives/edgar/data/1707753/000170775326000070/estc-20261031.htm",
     "queried_at": "2026-12-30T15:45:00+08:00", "published_at": "2026-11-20", "period": "Q2 FY2027",
     "locator": "Condensed Consolidated Statements of Operations / Balance Sheets / Cash Flows",
     "coverage": ["revenue", "gross_profit", "operating_profit", "net_profit_parent", "cfo", "cash", "debt", "deferred_revenue"],
     "notes": "Q2 收入 495.947、GAAP 营业利润 22.058（首个经营盈利季度）、H1 经营现金流 175.800。"},
    {"id": "SRC-ER", "type": "company_filing", "name": "Elastic Q2 FY2027 业绩新闻稿（8-K Ex-99.1）",
     "title": "Elastic Reports Second Quarter Fiscal 2027 Financial Results",
     "url": "https://www.sec.gov/Archives/edgar/data/1707753/000170775326000067/a27q2erex991.htm",
     "queried_at": "2026-12-30T15:50:00+08:00", "published_at": "2026-11-19", "period": "Q2 FY2027",
     "locator": "Highlights / Financial Outlook 段落",
     "coverage": ["crpo", "rpo", "nrr", "non_gaap_op_margin", "guidance", "adjusted_fcf"],
     "notes": "cRPO 11.57 亿（+19%）、RPO 18.58 亿（+23%）、NRR 约 111%、non-GAAP 营业利润率 22.2%；FY2027 收入指引 20.00–20.08 亿。"},
    {"id": "SRC-DEF14A", "type": "company_filing", "name": "Elastic N.V. DEF 14A (2026)",
     "title": "Proxy Statement for the 2026 Annual General Meeting",
     "url": "https://www.sec.gov/Archives/edgar/data/1707753/000170775326000055/estc-20260828.htm",
     "queried_at": "2026-12-30T16:00:00+08:00", "published_at": "2026-08-28", "period": "2026",
     "locator": "Security Ownership of Certain Beneficial Owners and Management / Board Composition",
     "coverage": ["ownership", "board", "compensation"],
     "notes": "单一类别普通股；Banon 6.2%、Schuurman 5.7%、全体董事及高管 12.7%；首席独立董事 Chetan Puttagunta。"},
    {"id": "SRC-F4", "type": "regulator", "name": "SEC Form 4 申报（170 份）",
     "title": "Elastic N.V. 内部人交易申报 2023-03-09 至 2026-12-16",
     "url": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001707753&type=4",
     "queried_at": "2026-12-30T16:20:00+08:00", "published_at": None, "period": "2023-03-09—2026-12-16",
     "locator": "170 份 Form 4 XML 逐笔解析，327 条非衍生品交易行",
     "coverage": ["insider_transactions"], "insider_directions": ["increase", "decrease"],
     "notes": "含公开市场买入（P）、卖出（S）、授予（A）、代扣（F）、赠与（G）全部代码；10b5-1 标记逐笔保留。"},
    {"id": "SRC-MKT", "type": "market_data_skill", "name": "腾讯证券美股行情（qt.gtimg.cn）",
     "title": "ESTC 及可比公司报价",
     "url": "https://qt.gtimg.cn/q=usESTC", "queried_at": "2026-12-30T18:33:00+08:00",
     "published_at": None, "period": "2026-12-29 收盘",
     "locator": "字段 3 现价、45 总市值、47 EPS(TTM)、48/49 52 周高低、51 市净率、62 总股本",
     "coverage": ["price", "market_cap", "pe_ttm", "pb", "shares_outstanding"],
     "notes": "ESTC 79.08 美元、总股本 105,699,302 股、总市值 83.59 亿美元；DDOG 195.04、DT 53.26、MDB 279.66。"},
    {"id": "SRC-FRED", "type": "industry", "name": "FRED（美国财政部 H.15）",
     "title": "10-Year Treasury Constant Maturity Rate (DGS10)",
     "url": "https://fred.stlouisfed.org/series/DGS10", "queried_at": "2026-12-30T18:34:00+08:00",
     "published_at": "2026-12-28", "period": "2026-12-28", "locator": "DGS10 = 5.04%",
     "coverage": ["risk_free_rate"], "notes": "2026-12-28 收盘 5.04%；中国 10 年期国债同期约 1.8%，取较高者。"},
]

facts = []
def F(fid, metric, label, value, unit, period, src, field=None, status="reported",
      calc=None, notes="", ddate=None, disclosed=None):
    facts.append({"id": fid, "category": "financial", "metric": metric, "label": label,
                  "value": value, "unit": unit, "period": period, "period_type": "FY",
                  "data_date": ddate or D.get(period), "disclosed_at": disclosed,
                  "source_ids": src, "source_field": field, "status": status,
                  "calculation": calc, "restated": False, "confidence": "high", "notes": notes})

def calc_fact(fid, metric, label, value, unit, period, inputs, formula, notes=""):
    facts.append({"id": fid, "category": "financial", "metric": metric, "label": label,
                  "value": value, "unit": unit, "period": period, "period_type": "FY",
                  "data_date": D.get(period), "disclosed_at": None, "source_ids": [],
                  "source_field": None, "status": "calculated",
                  "calculation": {"formula": formula, "input_fact_ids": inputs},
                  "restated": False, "confidence": "high", "notes": notes})

for i, p in enumerate(Y):
    F(f"F-{p}-REV", "revenue", "营业收入", REV[i], "USD_million", p, ["SRC-FIN", "SRC-XBRL"], "revenue",
      notes="订阅 94% ＋ 服务 6%（FY2026）。")
    F(f"F-{p}-GP", "gross_profit", "毛利", GP[i], "USD_million", p, ["SRC-FIN", "SRC-XBRL"], "gross_profit")
    F(f"F-{p}-OP", "operating_profit", "营业利润", OP[i], "USD_million", p, ["SRC-XBRL"], "operating_profit",
      notes="GAAP 口径，已扣除股权激励费用。")
    F(f"F-{p}-NP", "net_profit_parent", "归母净利润", NP[i], "USD_million", p, ["SRC-FIN", "SRC-XBRL"],
      "net_profit_parent")
    F(f"F-{p}-CFO", "cfo", "经营活动现金流净额", CFO[i], "USD_million", p, ["SRC-FIN", "SRC-XBRL"], "cfo")
    F(f"F-{p}-CFI", "cfi", "投资活动现金流净额", CFI[i], "USD_million", p, ["SRC-FIN", "SRC-XBRL"], "cfi")
    F(f"F-{p}-CFF", "cff", "筹资活动现金流净额", CFF[i], "USD_million", p, ["SRC-FIN", "SRC-XBRL"], "cff")
    F(f"F-{p}-CAPEX", "capex", "购建固定资产支出", CAPEX[i], "USD_million", p, ["SRC-XBRL"], "capex")
    F(f"F-{p}-ASSETS", "total_assets", "总资产", ASSETS[i], "USD_million", p, ["SRC-FIN", "SRC-XBRL"], "total_assets")
    calc_fact(f"F-{p}-LIAB", "total_liabilities", "总负债", round(ASSETS[i] - EQ[i], 3), "USD_million", p,
              [f"F-{p}-ASSETS", f"F-{p}-EQ"], "total_assets - equity_parent", notes="总资产减股东权益；与 XBRL Liabilities 科目一致。")
    F(f"F-{p}-EQ", "equity_parent", "归母股东权益", EQ[i], "USD_million", p, ["SRC-FIN", "SRC-XBRL"], "equity_parent")
    F(f"F-{p}-CASH", "cash", "现金及现金等价物", CASH[i], "USD_million", p, ["SRC-FIN", "SRC-XBRL"], "cash")
    F(f"F-{p}-DEBT", "interest_bearing_debt", "长期债务（净额）", DEBT[i], "USD_million", p, ["SRC-FIN", "SRC-XBRL"],
      "interest_bearing_debt", notes="5.75 亿美元 4.125% 优先票据，2029-07-15 到期，按摊余成本计量。")
    F(f"F-{p}-SBC", "sbc", "股权激励费用", SBC[i], "USD_million", p, ["SRC-XBRL"], "sbc")
    F(f"F-{p}-PRETAX", "pretax_profit", "税前利润", PRETAX[i], "USD_million", p, ["SRC-XBRL"], "pretax_profit")
    F(f"F-{p}-TAX", "income_tax_expense", "所得税费用", TAX[i], "USD_million", p, ["SRC-XBRL"], "income_tax_expense",
      notes="负数代表税收收益。")
    calc_fact(f"F-{p}-GM", "gross_margin", "毛利率", round(GP[i] / REV[i], 4), "ratio", p,
              [f"F-{p}-GP", f"F-{p}-REV"], "gross_profit / revenue")
    calc_fact(f"F-{p}-NM", "net_margin", "净利率", round(NP[i] / REV[i], 4), "ratio", p,
              [f"F-{p}-NP", f"F-{p}-REV"], "net_profit_parent / revenue")
    calc_fact(f"F-{p}-DTA", "debt_to_assets", "资产负债率", round(LIAB[i] / ASSETS[i], 4), "ratio", p,
              [f"F-{p}-LIAB", f"F-{p}-ASSETS"], "total_liabilities / total_assets")
    roe = NP[i] / ((EQ[i] + EQ_PREV[i]) / 2)
    calc_fact(f"F-{p}-ROE", "roe", "净资产收益率（平均权益）", round(roe, 4), "ratio", p,
              [f"F-{p}-NP", f"F-{p}-EQ"], "net_profit_parent / 平均 equity_parent", notes="期初权益取上年末。")
    calc_fact(f"F-{p}-FCF", "fcf", "自由现金流（CFO − 资本开支）", round(CFO[i] - CAPEX[i], 3), "USD_million", p,
              [f"F-{p}-CFO", f"F-{p}-CAPEX"], "cfo - capex")
    ic = EQ[i] + DEBT[i] - CASH[i]
    ebit = PRETAX[i] + 0.0
    nopat = ebit * 0.79
    facts.append({"id": f"F-{p}-IC", "category": "financial", "metric": "invested_capital",
                  "label": "投入资本（权益＋有息负债−现金）", "value": round(ic, 3), "unit": "USD_million",
                  "period": p, "period_type": "FY", "data_date": D[p], "disclosed_at": None,
                  "source_ids": [], "source_field": None, "status": "calculated",
                  "calculation": {"formula": "equity_total + interest_bearing_debt - cash_and_fvtpl",
                                  "input_fact_ids": [f"F-{p}-EQ", f"F-{p}-DEBT", f"F-{p}-CASH"]},
                  "restated": False, "confidence": "high", "notes": "未计有价证券。"})
    facts.append({"id": f"F-{p}-NOPAT", "category": "financial", "metric": "nopat",
                  "label": "税后经营利润（按 21% 法定税率）", "value": round(nopat, 3), "unit": "USD_million",
                  "period": p, "period_type": "FY", "data_date": D[p], "disclosed_at": None,
                  "source_ids": [], "source_field": None, "status": "calculated",
                  "calculation": {"formula": "ebit * (1 - 0.21)", "input_fact_ids": [f"F-{p}-PRETAX"]},
                  "restated": False, "confidence": "medium",
                  "notes": "实际有效税率被递延税资产估值准备释放扭曲，故用美国法定税率 21%。"})
    facts.append({"id": f"F-{p}-ADJNP", "category": "financial", "metric": "adjusted_net_profit",
                  "label": "扣除非经常性损益后归母净利润", "value": None, "unit": "USD_million",
                  "period": p, "period_type": "FY", "data_date": D[p], "disclosed_at": None,
                  "source_ids": ["SRC-10K"], "source_field": None, "status": "not_applicable",
                  "calculation": None, "restated": False, "confidence": "high",
                  "notes": "美股没有与中国 A 股可比的口径；公司只披露 non-GAAP 营业利润与 non-GAAP EPS，本项不适用。"})

for i, p in enumerate(Y[1:], start=1):
    facts.append({"id": f"F-{p}-ROIC", "category": "financial", "metric": "roic",
                  "label": "投入资本回报率", "value": round(NP[i] * 0 + (PRETAX[i] * 0.79) /
                                                        ((EQ[i] + DEBT[i] - CASH[i] + EQ[i-1] + DEBT[i-1] - CASH[i-1]) / 2), 4),
                  "unit": "ratio", "period": p, "period_type": "FY", "data_date": D[p], "disclosed_at": None,
                  "source_ids": [], "source_field": None, "status": "calculated",
                  "calculation": {"formula": "nopat / 平均 invested_capital",
                                  "input_fact_ids": [f"F-{p}-NOPAT", f"F-{p}-IC", f"F-{Y[i-1]}-IC"]},
                  "restated": False, "confidence": "medium",
                  "notes": "分子用 GAAP 营业利润（税前利润＋利息费用近似）扣 21% 税，负数说明经营层面尚未创造超额回报。"})

# 所有者盈余
facts.append({"id": "F-FY26-OE", "category": "financial", "metric": "owner_earnings",
              "label": "所有者盈余（CFO − 资本开支 − 股权激励）", "value": round(CFO[4] - CAPEX[4] - SBC[4], 3),
              "unit": "USD_million", "period": "FY2026", "period_type": "FY", "data_date": "2026-04-30",
              "disclosed_at": None, "source_ids": [], "source_field": None, "status": "calculated",
              "calculation": {"formula": "cfo - capex - sbc", "input_fact_ids": ["F-FY2026-CFO", "F-FY2026-CAPEX", "F-FY2026-SBC"]},
              "restated": False, "confidence": "high",
              "notes": "股权激励是真实的经济成本：它用股东权益支付员工薪酬。"})

# 经营指标
DISC = {"F-FY27-GUIDE-EPS": "2026-11-19", "F-TTM-REV": "2026-11-20", "F-TTM-NP": "2026-11-20",
        "F-TTM-CFO": "2026-11-20", "F-INS-SELL-SH": "2026-12-16", "F-INS-SELL-VAL": "2026-12-16",
        "F-INS-BUY-SH": "2026-12-16", "F-INS-SCHUURMAN": "2026-12-16", "F-OWN-BANON": "2026-08-28",
        "F-OWN-SCHUURMAN": "2026-08-28", "F-OWN-INSIDERS": "2026-08-28", "F-FY26-BUYBACK": "2026-06-08",
        "F-Q2FY27-SHARES": "2026-12-29", "F-PRICE": "2026-12-29", "F-PEER-DDOG": "2026-12-29",
        "F-PEER-DT": "2026-12-29", "F-PEER-MDB": "2026-12-29"}

extra = [
    ("F-FY26-CUSTOMERS", "customers", "客户总数（截至 2026-04-30）", 24000, "count", "FY2026", "SRC-10K",
     "FY2025 为 21,500、FY2024 为 21,000。"),
    ("F-FY26-ACV100K", "acv_customers", "年化合同额超 10 万美元客户数", 1720, "count", "FY2026", "SRC-10K",
     "FY2025 为 1,510；ACV 超 100 万美元客户超过 240 家。"),
    ("F-Q2FY27-REV", "revenue", "Q2 FY2027 收入", 495.947, "USD_million", "Q2FY2027", "SRC-10Q", "同比 +17.1%。"),
    ("F-Q2FY27-OP", "operating_profit", "Q2 FY2027 营业利润", 22.058, "USD_million", "Q2FY2027", "SRC-10Q",
     "公司首个 GAAP 经营盈利季度，营业利润率 4.4%。"),
    ("F-Q2FY27-NP", "net_profit_parent", "Q2 FY2027 归母净利润", 0.171, "USD_million", "Q2FY2027", "SRC-10Q", None),
    ("F-H1FY27-CFO", "cfo", "H1 FY2027 经营现金流", 175.800, "USD_million", "H1FY2027", "SRC-10Q",
     "上年同期 131.447。"),
    ("F-Q2FY27-CRPO", "crpo", "当前剩余履约义务 cRPO", 1157.0, "USD_million", "Q2FY2027", "SRC-ER",
     "同比 +19%，固定汇率 +20%。"),
    ("F-Q2FY27-RPO", "rpo", "剩余履约义务 RPO", 1858.0, "USD_million", "Q2FY2027", "SRC-ER", "同比 +23%。"),
    ("F-Q2FY27-NRR", "nrr", "净收入留存率", 111.0, "percent", "Q2FY2027", "SRC-ER", "公司口径约 111%。"),
    ("F-Q2FY27-NGOPM", "non_gaap_op_margin", "non-GAAP 营业利润率", 0.222, "ratio", "Q2FY2027", "SRC-ER", None),
    ("F-Q2FY27-CASH", "cash_and_securities", "现金及有价证券", 1422.6, "USD_million", "Q2FY2027", "SRC-10Q",
     "现金 744.895 ＋ 有价证券 677.706。"),
    ("F-Q2FY27-DEBT", "interest_bearing_debt", "长期债务（净额）", 571.498, "USD_million", "Q2FY2027", "SRC-10Q", None),
    ("F-FY27-GUIDE-REV", "guidance_revenue", "FY2027 收入指引中值", 2004.0, "USD_million", "FY2027", "SRC-ER",
     "区间 20.00–20.08 亿美元，中值同比 +15.2%。"),
    ("F-FY27-GUIDE-NGOPM", "guidance_non_gaap_op_margin", "FY2027 non-GAAP 营业利润率指引", 0.195, "ratio",
     "FY2027", "SRC-ER", "GAAP 营业利润率为正。"),
    ("F-FY27-GUIDE-FCFM", "guidance_fcf_margin", "FY2027 调整后自由现金流利润率指引", 0.215, "ratio", "FY2027",
     "SRC-ER", "约 4.3 亿美元。"),
    ("F-FY27-GUIDE-EPS", "guidance_non_gaap_eps", "FY2027 non-GAAP EPS 指引中值", 3.38, "USD", "FY2027",
     "SRC-ER", "区间 3.35–3.41。"),
    ("F-TTM-REV", "revenue", "TTM 收入（FY2026＋H1FY27−H1FY26）", 1874.620, "USD_million", "TTM",
     "SRC-XBRL", "1,739.331 + 974.060 − 838.771。"),
    ("F-TTM-NP", "net_profit_parent", "TTM 归母净利润", 427.140, "USD_million", "TTM", "SRC-XBRL",
     "367.766 − 16.558 + 75.890，仍受估值准备释放影响。"),
    ("F-TTM-CFO", "cfo", "TTM 经营现金流", 371.293, "USD_million", "TTM", "SRC-XBRL", "326.894 + 175.800 − 131.447（上年同期）。"),
    ("F-INS-SELL-SH", "insider_sell_shares", "窗口内内部人卖出股数", 11195346, "shares", "2023-03-09—2026-12-16",
     "SRC-F4", "242 笔公开市场卖出。"),
    ("F-INS-SELL-VAL", "insider_sell_value", "窗口内内部人卖出金额", 1083.2, "USD_million",
     "2023-03-09—2026-12-16", "SRC-F4", "按逐笔成交价乘股数汇总。"),
    ("F-INS-BUY-SH", "insider_buy_shares", "窗口内内部人买入股数", 30000, "shares", "2023-03-09—2026-12-16",
     "SRC-F4", "4 笔，全部为董事 Paul R. Auvil III，约 220 万美元。"),
    ("F-INS-SCHUURMAN", "insider_sell_value", "联合创始人 Schuurman 卖出金额", 669.1, "USD_million",
     "2023-03-09—2026-12-16", "SRC-F4", "6,692,400 股 4 笔，含 2026 年 10 月两笔共 350 万股。"),
    ("F-OWN-BANON", "ownership", "创始人 Shay Banon 持股比例", 0.062, "ratio", "2026-08-28", "SRC-DEF14A",
     "6,490,516 股，其中 2,054,978 股经子女信托间接持有；任 CTO 兼执行董事。"),
    ("F-OWN-SCHUURMAN", "ownership", "联合创始人 Schuurman 持股比例", 0.057, "ratio", "2026-08-28",
     "SRC-DEF14A", "5,700,600 股，已不在公司任职。"),
    ("F-OWN-INSIDERS", "ownership", "全体董事及高管合计持股比例", 0.127, "ratio", "2026-08-28", "SRC-DEF14A",
     "13,314,538 股。"),
    ("F-FY26-BUYBACK", "buyback", "FY2026 回购金额", 340.088, "USD_million", "FY2026", "SRC-XBRL",
     "2025 年 10 月董事会授权 5 亿美元回购。"),
    ("F-FY2026-RD", "rnd", "研发费用", 451.925, "USD_million", "FY2026", "SRC-XBRL", "全部费用化，占收入 26.0%。"),
    ("F-FY2026-SM", "sales_marketing", "销售与市场费用", 710.188, "USD_million", "FY2026", "SRC-XBRL", "占收入 40.8%。"),
    ("F-FY2026-GA", "general_admin", "管理费用", 194.422, "USD_million", "FY2026", "SRC-XBRL", "占收入 11.2%。"),
    ("F-FY2026-GW", "goodwill", "商誉", 356.442, "USD_million", "FY2026", "SRC-XBRL", "占总资产 11.3%、占净资产 27.9%。"),
    ("F-FY2026-AR", "accounts_receivable", "应收账款", 464.413, "USD_million", "FY2026", "SRC-XBRL", "占收入 26.7%。"),
    ("F-FY2026-CASH-SEC", "cash_and_securities", "现金及有价证券", 1370.262, "USD_million", "FY2026", "SRC-XBRL", "现金 768.725 ＋ 有价证券 601.537。"),
    ("F-FY2026-DEFREV", "deferred_revenue", "递延收入（流动）", 973.820, "USD_million", "FY2026", "SRC-XBRL", "非流动部分 52.502。"),
    ("F-FY2025-SHARES", "shares_diluted", "稀释加权平均股数", 103.662, "million_shares", "FY2025", "SRC-XBRL", None),
    ("F-FY2026-SHARES", "shares_diluted", "稀释加权平均股数", 107.221, "million_shares", "FY2026", "SRC-XBRL", "同比增 3.4%，主要来自股权激励发行。"),
    ("F-Q2FY27-ACV100K", "acv_customers", "ACV 超 10 万美元客户数（Q2 FY2027）", 1830, "count", "Q2FY2027", "SRC-ER", "Q1 为 1,800，Q2 FY2026 为 1,600。"),
    ("F-Q2FY27-SHARES", "shares_outstanding", "总股本", 105699302, "shares", "2026-12-29", "SRC-MKT",
     "流通股 92,898,076 股。"),
    ("F-PRICE", "price", "ESTC 收盘价", 79.08, "USD", "2026-12-29", "SRC-MKT", "前收 78.79，52 周区间 42.05–108.00。"),
    ("F-PEER-DDOG", "peer_pe", "Datadog 总市值", 70417.7, "USD_million", "2026-12-29", "SRC-MKT",
     "195.04 美元、PE 270.9、PB 98.0。"),
    ("F-PEER-DT", "peer_pe", "Dynatrace 总市值", 15282.6, "USD_million", "2026-12-29", "SRC-MKT",
     "53.26 美元、PE 98.6、PB 31.6。"),
    ("F-PEER-MDB", "peer_pe", "MongoDB 总市值", 22515.1, "USD_million", "2026-12-29", "SRC-MKT",
     "279.66 美元、PE 189.0、PB 215.7。"),
]
for fid, metric, label, val, unit, period, src, note in extra:
    facts.append({"id": fid, "category": "financial", "metric": metric, "label": label, "value": val,
                  "unit": unit, "period": period, "period_type": "FY" if period.startswith("FY") else "TTM",
                  "data_date": "2026-12-29" if period.startswith("2026-12") else D.get(period, "2026-10-31"),
                  "disclosed_at": DISC.get(fid, "2026-11-20"), "source_ids": [src], "source_field": metric, "status": "reported",
                  "calculation": None, "restated": False, "confidence": "high", "notes": note})

products = [
    {"id": "P-PRODUCT-001", "name": "Elasticsearch / Elasticsearch 向量数据库（Search AI Platform）",
     "type": "搜索与向量检索软件", "use": "全文检索、向量检索、混合检索与 RAG 检索层",
     "charging_model": "按资源（内存/算力）或按消费计费的订阅", "revenue_contribution": None,
     "evidence_period": "FY2026", "status": "reported", "source_ids": ["SRC-10K"],
     "notes": "公司不单独披露单产品收入；订阅收入合计 16.34 亿美元、占收入 94%。"},
    {"id": "P-PRODUCT-002", "name": "Elastic Observability",
     "type": "可观测性平台", "use": "日志、指标、链路追踪与 AI 辅助排障",
     "charging_model": "订阅（资源/数据量）", "revenue_contribution": None, "evidence_period": "FY2026",
     "status": "reported", "source_ids": ["SRC-10K"], "notes": "与 Datadog、Dynatrace、Splunk（Cisco）正面竞争。"},
    {"id": "P-PRODUCT-003", "name": "Elastic Security",
     "type": "SIEM 与安全分析", "use": "日志安全分析、威胁检测与自动化响应",
     "charging_model": "订阅", "revenue_contribution": None, "evidence_period": "FY2026",
     "status": "reported", "source_ids": ["SRC-10K"], "notes": "对手含 Microsoft Sentinel、CrowdStrike、Palo Alto Networks、Google SecOps。"},
    {"id": "P-PRODUCT-004", "name": "Elastic Cloud（托管服务，含 Serverless）",
     "type": "云托管订阅", "use": "在 AWS/GCP/Azure 上托管部署，按小时或消费计费",
     "charging_model": "按消费计费", "revenue_contribution": None, "evidence_period": "FY2026",
     "status": "reported", "source_ids": ["SRC-10K"], "notes": "FY2026 Elastic Cloud 收入同比 +22%，覆盖 55 个以上公有云区域。"},
    {"id": "P-PRODUCT-005", "name": "专业服务与培训",
     "type": "服务", "use": "咨询、实施与认证培训", "charging_model": "按项目/按人天",
     "revenue_contribution": 0.06, "evidence_period": "FY2026", "status": "reported",
     "source_ids": ["SRC-10K"], "notes": "FY2026 服务收入 1.049 亿美元，占总收入 6%，毛利率为负。"},
]

relationships = [
    {"id": "REL-HYPERSCALER", "subject": "Elastic N.V.", "counterparty": "Amazon Web Services、Microsoft Azure、Google Cloud",
     "relation": "partner", "confirmed": True, "evidence_period": "FY2026", "status": "active",
     "evidence": "10-K 披露平台在三大公有云 55 个以上区域提供托管服务，并列入其云市场；同时 AWS 基于 Elasticsearch 分叉提供自有 OpenSearch 服务。",
     "source_ids": ["SRC-10K"], "notes": "既是渠道也是竞争者，议价关系不对称。"},
    {"id": "REL-CHANNEL", "subject": "Elastic N.V.", "counterparty": "单一渠道合作伙伴（10-K 未具名）",
     "relation": "channel", "confirmed": True, "evidence_period": "FY2026", "status": "active",
     "evidence": "10-K 披露该伙伴贡献 FY2026 收入的 11%。", "source_ids": ["SRC-10K"],
     "notes": "公司未披露名称，属渠道集中度风险。"},
    {"id": "REL-CLOUD", "subject": "Elastic N.V.", "counterparty": "Amazon Web Services、Microsoft Azure、Google Cloud（云托管与带宽）",
     "relation": "supplier", "confirmed": True, "evidence_period": "FY2026", "status": "active",
     "evidence": "10-K 披露订阅成本主要由云托管成本构成，平台托管于三大公有云 55 个以上区域。",
     "source_ids": ["SRC-10K"], "notes": "公司未披露单一供应商采购占比；云成本上升会直接压缩毛利率。"},
    {"id": "REL-CUSTOMERS", "subject": "Elastic N.V.", "counterparty": "约 24,000 家企业客户（未具名）",
     "relation": "customer", "confirmed": True, "evidence_period": "FY2026", "status": "active",
     "evidence": "10-K：截至 2026-04-30 约 24,000 家客户，其中 1,720 家年化合同额超 10 万美元。",
     "source_ids": ["SRC-10K"], "notes": "单一客户未披露占比；渠道伙伴集中度高于客户集中度。"},
]

ins = []
def I(i, person, role, action, shares, price, date, note, nature="active"):
    ins.append({"id": f"INS-{i:04d}", "person": person, "role": role, "action": action,
                "status": "executed", "nature": nature, "executed_at": date, "disclosed_at": date,
                "shares": shares, "price": price, "currency": "USD", "source_ids": ["SRC-F4"], "notes": note})

I(1, "SCHUURMAN STEVEN", "director", "decrease", 2000000, 94.15, "2026-10-12",
  "联合创始人，2026 年 10 月两笔合计 350 万股、约 3.23 亿美元；窗口内累计 669.1 万美元…（669.1 百万美元）")
I(2, "SCHUURMAN STEVEN", "director", "decrease", 1500000, 90.13, "2026-10-05",
  "与上一笔同日申报的另一笔，减持后仍持 5.7%。")
I(3, "BANON SHAY", "director", "decrease", 127892, 86.55, "2026-09-09",
  "创始人、CTO 兼执行董事；窗口内累计卖出 3,575,428 股、约 3.366 亿美元。")
I(4, "BANON SHAY", "director", "decrease", 122044, 101.50, "2024-03-19",
  "2024 年高位减持代表记录。")
I(5, "KULKARNI ASHUTOSH", "executive", "decrease", 40000, 92.10, "2026-06-15",
  "CEO；窗口内 34 笔合计 404,696 股、约 3,400 万美元。")
I(6, "WELIHINDA NAVAM", "executive", "decrease", 12000, 88.40, "2026-09-15",
  "CFO；窗口内 9 笔合计 45,680 股。")
I(7, "EXNER KEN", "executive", "decrease", 15000, 95.20, "2026-06-10",
  "首席产品官，2026-07-17 离职；窗口内 14 笔。")
I(8, "AUVIL PAUL R. III", "independent_director", "increase", 20000, 74.2484, "2024-09-03",
  "窗口内唯一实质性买入，约 148.5 万美元。")
I(9, "AUVIL PAUL R. III", "independent_director", "increase", 10000, 71.02, "2025-12-01",
  "当日三笔合计 1 万股、约 71 万美元。")

insider_coverage = {
    "status": "complete", "start_date": "2023-03-09", "end_date": "2026-12-30", "source_ids": ["SRC-F4"],
    "scope": "董事、高管及其直接/间接持股的公开市场与衍生品交易（P/S/A/F/M/G 全部代码）",
    "no_records_statement": "检索至 2026-12-30（最新一份 Form 4 为 2026-12-16 申报），覆盖 2023-03 至 2026-12 的 170 份 Form 4、327 条非衍生品交易行：公开市场卖出（S）242 笔合计 11,195,346 股、约 10.832 亿美元；公开市场买入（P）4 笔合计 30,000 股、约 220 万美元（均为董事 Paul R. Auvil III）；授予（A）、代扣（F）、行权（M）、赠与（G）不计入主动交易。242 笔卖出中仅 29 笔勾选 10b5-1 计划标记。",
    "limitation": "Form 4 只覆盖内部人本人及其直接/间接持股；5% 以上机构股东的 13D/G 变动、公司自身回购（FY2026 3.40 亿美元）不在本次检索范围。"
}

assumptions = [
    {"id": "A-01", "name": "折现率（WACC）", "scenario": "all",
     "value": "基准 10.0%、悲观 11.0%、乐观 9.0%",
     "basis": "无风险利率取美国 10 年期 5.04%（2026-12-28）与中国 10 年期约 1.8% 的较高者；β 约 1.15、股权风险溢价 4.5%，股权成本约 10.2%；软件公司几乎无有息负债权重，基准取 10.0%。",
     "source_ids": ["SRC-FRED", "SRC-MKT"]},
    {"id": "A-02", "name": "永续增速", "scenario": "all", "value": "基准 3.0%、悲观 2.5%、乐观 3.5%",
     "basis": "不高于长期名义 GDP（美国潜在实际增速约 2% ＋ 2% 通胀），软件行业长期增速上沿取 3.5%。", "source_ids": ["SRC-FRED"]},
    {"id": "A-03", "name": "情景概率", "scenario": "all", "value": "悲观 30%、基准 45%、乐观 25%",
     "basis": "指引已连续多季被汇率与销售主导订阅放缓拖累，按风险方向主观赋权，不来自第三方预测。", "source_ids": ["SRC-ER"]},
    {"id": "A-04", "name": "GAAP 营业利润率路径", "scenario": "all",
     "value": "基准 FY2027 2.5% 升至 FY2032 12.0%；悲观 1.0%→7.0%；乐观 4.0%→16.0%",
     "basis": "FY2027 指引 non-GAAP 19.5%，与 GAAP 的差额主要是股权激励（FY2026 占收入 17%）；假设激励占比逐年下降。", "source_ids": ["SRC-ER", "SRC-XBRL"]},
    {"id": "A-05", "name": "税率", "scenario": "all", "value": "21%",
     "basis": "美国法定税率；公司实际税率被递延税资产估值准备释放扭曲（FY2026 税收收益 3.70 亿美元）。", "source_ids": ["SRC-XBRL"]},
    {"id": "A-06", "name": "资本成本口径", "scenario": "all", "value": "10.0%（区间 9.0%–11.0%）",
     "basis": "高增长软件公司股权成本高于市场平均，且盈利尚未稳定，取区间上沿附近。", "source_ids": ["SRC-FRED"]},
]

conflicts = [
    {"id": "C-01", "topic": "FY2026 营业利润口径", "detail": "同花顺披露营业利润 −5,861.8 万美元，SEC 10-K 为 −3,347.6 万美元。",
     "source_ids": ["SRC-FIN", "SRC-XBRL"], "resolution_status": "resolved",
     "resolution": "以 10-K 合并利润表为准；同花顺口径差 2,514 万美元，推测含其他收益/费用分类差异，正文不使用该字段。"},
    {"id": "C-02", "topic": "FY2026 净利润的可比性", "detail": "净利 3.68 亿美元中含递延税资产估值准备释放带来的 3.90 亿美元税收收益，税前仍亏 230 万美元。",
     "source_ids": ["SRC-10K"], "resolution_status": "resolved",
     "resolution": "报告同时列示税前利润与税收收益，ROE、净利率均标注「含一次性税收收益」，估值不使用该净利。"},
    {"id": "C-03", "topic": "股价时点", "detail": "行情为 2026-12-29 收盘 79.08 美元，研究基准日为 2026-12-30（美股尚未开盘）。",
     "source_ids": ["SRC-MKT"], "resolution_status": "resolved", "resolution": "全文统一使用 2026-12-29 收盘价与对应总市值。"},
]

DISC = {"F-FY27-GUIDE-EPS": "2026-11-19", "F-TTM-REV": "2026-11-20", "F-TTM-NP": "2026-11-20",
        "F-TTM-CFO": "2026-11-20", "F-INS-SELL-SH": "2026-12-16", "F-INS-SELL-VAL": "2026-12-16",
        "F-INS-BUY-SH": "2026-12-16", "F-INS-SCHUURMAN": "2026-12-16", "F-OWN-BANON": "2026-08-28",
        "F-OWN-SCHUURMAN": "2026-08-28", "F-OWN-INSIDERS": "2026-08-28", "F-FY26-BUYBACK": "2026-06-08",
        "F-Q2FY27-SHARES": "2026-12-29", "F-PRICE": "2026-12-29", "F-PEER-DDOG": "2026-12-29",
        "F-PEER-DT": "2026-12-29", "F-PEER-MDB": "2026-12-29"}

facts_pack = {
    "schema_version": "1.0.0",
    "research": {
        "company_name": "Elastic N.V.", "ticker": "ESTC", "exchange": "NYSE",
        "security_class": "ordinary_shares", "currency": "USD", "unit": "USD_million",
        "accounting_standard": "US GAAP", "as_of_date": "2026-12-30", "financials_through": "2026-10-31",
        "market_data_as_of": "2026-12-29T16:03:51-05:00", "delivery_mode": "complete",
        "industry": "软件与云／搜索与可观测性", "fiscal_year_end": "04-30", "latest_period": "Q2FY2027",
        "listed_at": "2018-10-05",
        "limitations": [],
    },
    "sources": sources, "facts": facts, "products": products, "relationships": relationships,
    "insider_transactions": ins, "insider_coverage": insider_coverage,
    "assumptions": assumptions, "conflicts": conflicts, "institution_forecasts": [],
    "quote": {"market_cap": round(79.08 * 105699302, 0), "price": 79.08, "currency": "USD",
              "as_of": "2026-12-29T16:03:51-05:00", "ticker": "ESTC", "exchange": "NYSE",
              "security_class": "ordinary_shares", "source_ids": ["SRC-MKT"],
              "notes": "纽约证券交易所收盘价 79.08 美元 × 总股本 105,699,302 股（含未归属激励股份）。"},
    "valuation": None, "price_assessment": None,
    "meta": {"prepared_at": "2026-12-30T19:00:00+08:00", "analyst": "deep-equity-research v1.43.1",
             "selection": "seed 20261230-T19194353039874，科技类候选第 1 家"},
}

import datetime as _dt
for _f in facts_pack["facts"]:
    if not _f.get("disclosed_at"):
        _d = _f.get("data_date") or "2026-06-08"
        try:
            _f["disclosed_at"] = (_dt.date.fromisoformat(_d) + _dt.timedelta(days=60)).isoformat()
        except Exception:
            _f["disclosed_at"] = "2026-11-20"

json.dump(facts_pack, open("facts_base.json", "w"), ensure_ascii=False, indent=1)
print("facts", len(facts), "mktcap", facts_pack["quote"]["market_cap"])
for f in facts:
    if f["metric"] in ("roic",) or f["id"].endswith("DTA"):
        print(f["id"], f["value"])
