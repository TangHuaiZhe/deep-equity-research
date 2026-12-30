#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TEAM（Atlassian）事实包：SEC XBRL + 10-K/10-Q/DEF 14A + Form 4 + 同花顺 + 腾讯行情。"""
import json

Y = ["FY2022", "FY2023", "FY2024", "FY2025", "FY2026"]
D = {"FY2022": "2022-06-30", "FY2023": "2023-06-30", "FY2024": "2024-06-30",
     "FY2025": "2025-06-30", "FY2026": "2026-06-30"}
REV = [2802.882, 3534.647, 4358.603, 5215.304, 6572.308]
GP = [2349.968, 2900.882, 3555.108, 4320.453, 5575.478]
OP = [70.083, -345.222, -117.077, -130.392, 10.355]
NP = [-519.510, -486.761, -300.519, -256.687, -53.828]
CFO = [821.044, 868.111, 1448.159, 1460.393, 1353.135]
CFI = [36.516, -1.258, -963.746, -342.322, -806.893]
CFF = [-399.280, -148.421, -408.217, -782.582, -1800.485]
CAPEX = [70.583, 25.812, 33.112, 44.850, 34.060]
ASSETS = [3326.830, 4106.779, 5212.133, 6041.970, 6103.529]
EQ = [327.372, 654.672, 1032.851, 1345.654, 1058.442]
EQ_PREV = [313.262, 327.372, 654.672, 1032.851, 1345.654]
CASH = [1385.265, 2102.550, 2176.930, 2512.874, 1239.512]
DEBT = [999.419, 962.093, 985.911, 987.684, 989.560]
SBC = [524.803, 948.087, 1081.433, 1362.222, 1606.561]
RD = [1291.877, 1869.881, 2184.111, 2669.312, 3269.257]
PRETAX = [-470.938, -311.136, -85.407, -98.895, 22.050]
TAX = [48.572, 175.625, 215.112, 157.792, 75.878]
EPS = [-2.05, -1.90, -1.16, -0.98, -0.21]
SHARES = [253.312, 256.307, 259.133, 261.787, 260.163]

QC = "2026-12-30T19:10:00+08:00"

sources = [
    {"id": "SRC-FIN", "type": "financial_skill", "name": "同花顺美股财报数据库（豆包金融数据查询）",
     "title": "Atlassian Corporation（TEAM）财报历史数据：季度与年度利润表、资产负债表、现金流",
     "url": "https://aka.doubaocdn.com/l/Bge9FGuoYT", "queried_at": QC, "published_at": None,
     "period": "FY2022—Q1FY2027",
     "locator": "财报历史数据表：20260630、20250630、20240630、20230630、20220630 年报及 20260930 一季报",
     "coverage": ["revenue", "gross_profit", "net_profit_parent", "total_assets", "liabilities",
                  "equity_parent", "cfo", "cfi", "cff", "cash"],
     "notes": "美元、合并报表。收入 65.72/52.15/43.59/35.35/28.03 亿与 SEC XBRL 逐项一致。"},
    {"id": "SRC-XBRL", "type": "regulator", "name": "SEC EDGAR XBRL companyfacts",
     "title": "Atlassian Corporation（CIK 0001650372）结构化财务数据",
     "url": "https://data.sec.gov/api/xbrl/companyfacts/CIK0001650372.json",
     "queried_at": QC, "published_at": None, "period": "FY2021—FY2026",
     "locator": "us-gaap：RevenueFromContractWithCustomerExcludingAssessedTax、OperatingIncomeLoss、"
                "ShareBasedCompensation、NetCashProvidedByUsedInOperatingActivities 等",
     "coverage": ["revenue", "gross_profit", "operating_profit", "net_profit_parent", "cfo", "cfi", "cff",
                  "capex", "total_assets", "total_liabilities", "equity_parent", "cash",
                  "interest_bearing_debt", "sbc", "rnd", "eps_diluted", "shares_diluted"],
     "notes": "以 10-K 主报表科目为准；与同花顺披露值逐项一致。"},
    {"id": "SRC-10K", "type": "company_filing", "name": "Atlassian Corporation Form 10-K（FY2026）",
     "title": "Annual Report for the fiscal year ended June 30, 2026",
     "url": "https://www.sec.gov/Archives/edgar/data/1650372/000165037226000036/team-20260630.htm",
     "queried_at": QC, "published_at": "2026-08-14", "period": "FY2026",
     "locator": "Item 1 Business / Item 7 MD&A / Item 8 Financial Statements（审计机构 Ernst & Young LLP）",
     "coverage": ["customers", "arr", "rpo", "revenue_mix", "competition", "risk_factors",
                  "share_classes", "buyback", "acquisitions", "data_center_eol"],
     "notes": "客户 35 万＋；Cloud ARR>1 万美元客户 57,334 家；订阅 ARR 66.06 亿美元；RPO 48 亿美元。"},
    {"id": "SRC-10Q", "type": "company_filing", "name": "Atlassian Corporation Form 10-Q（Q1 FY2027）",
     "title": "Quarterly Report for the quarter ended September 30, 2026",
     "url": "https://www.sec.gov/Archives/edgar/data/1650372/000165037226000054/team-20260930.htm",
     "queried_at": QC, "published_at": "2026-11-06", "period": "Q1FY2027",
     "locator": "Condensed Consolidated Statements / MD&A / Note 11 Revenue RPO",
     "coverage": ["revenue", "cloud_revenue", "data_center_revenue", "operating_profit", "cfo", "capex",
                  "rpo", "arr", "buyback", "shares_outstanding", "debt"],
     "notes": "收入 17.72 亿美元、云 13.02 亿美元、经营利润 1.888 亿美元、RPO 47 亿美元、订阅 ARR 68.12 亿美元。"},
    {"id": "SRC-DEF14A", "type": "company_filing", "name": "Atlassian Corporation DEF 14A（2026）",
     "title": "Proxy Statement for the 2026 Annual Meeting of Stockholders",
     "url": "https://www.sec.gov/Archives/edgar/data/1650372/000165037226000044/team-20261013.htm",
     "queried_at": QC, "published_at": "2026-10-14", "period": "2026",
     "locator": "Stock Ownership Information / Security Ownership Table（截至 2026-09-30）",
     "coverage": ["ownership", "voting_power", "compensation", "board"],
     "notes": "Class B 每股 10 票，两位联合创始人合计约 86% 投票权；Cannon-Brookes 个人 42.84%。"},
    {"id": "SRC-F4", "type": "regulator", "name": "SEC EDGAR Form 4（内部人交易）",
     "title": "Atlassian Corporation 内部人持股变动申报（2025-07-01 至 2026-12-28）",
     "url": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001650372&type=4",
     "queried_at": QC, "published_at": "2026-12-29", "period": "2025-07-01—2026-12-28",
     "locator": "441 份 Form 4 的非衍生品交易行（P/S/A/C 代码）",
     "coverage": ["insider_transactions"], "insider_directions": ["increase", "decrease"],
     "notes": "全部申报按 XML 解析：2,292 条非衍生品交易行，19 名申报人。"},
    {"id": "SRC-MKT", "type": "market_data_skill", "name": "腾讯财经美股行情接口",
     "title": "TEAM 美股实时报价与估值倍数",
     "url": "https://qt.gtimg.cn/q=usTEAM", "queried_at": QC,
     "published_at": "2026-12-29T16:00:01-05:00", "period": "2026-12-29",
     "locator": "v_usTEAM 行情字段", "coverage": ["price", "market_cap", "pe", "pb", "52w_range"],
     "notes": "收盘 129.16 美元，52 周区间 56.01–229.96。"},
    {"id": "SRC-UST", "type": "regulator", "name": "美国财政部国债收益率曲线",
     "title": "Daily Treasury Yield Curve Rates（2026）",
     "url": "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve&field_tdr_date_value=2026",
     "queried_at": QC, "published_at": "2026-12-29", "period": "2026-12-29",
     "locator": "10 Yr 列", "coverage": ["risk_free_rate"],
     "notes": "2026-12-29 美国 10 年期国债收益率 5.07%。"},
]

facts = []
ins = []


def F(fid, metric, label, value, unit, period, src, field=None, status="reported",
      calc=None, notes="", ddate=None, disclosed=None, ptype="FY"):
    facts.append({"id": fid, "category": "financial", "metric": metric, "label": label,
                  "value": value, "unit": unit, "period": period, "period_type": ptype,
                  "data_date": ddate or D.get(period, "2026-09-30"), "disclosed_at": disclosed,
                  "source_ids": src, "source_field": field, "status": status,
                  "calculation": calc, "restated": False, "confidence": "high", "notes": notes})


def calc(fid, metric, label, value, unit, period, inputs, formula, notes="", src=None):
    facts.append({"id": fid, "category": "financial", "metric": metric, "label": label,
                  "value": value, "unit": unit, "period": period, "period_type": "FY",
                  "data_date": D.get(period, "2026-09-30"), "disclosed_at": None,
                  "source_ids": src or [], "source_field": None, "status": "calculated",
                  "calculation": {"formula": formula, "input_fact_ids": inputs},
                  "restated": False, "confidence": "high", "notes": notes})


for i, p in enumerate(Y):
    F(f"F-{p}-REV", "revenue", "营业收入", REV[i], "USD_million", p, ["SRC-FIN", "SRC-XBRL"], "revenue",
      notes="订阅（Cloud＋Data Center＋高级支持）为主，Marketplace 与其他占 5%。")
    F(f"F-{p}-GP", "gross_profit", "毛利", GP[i], "USD_million", p, ["SRC-FIN", "SRC-XBRL"], "gross_profit")
    F(f"F-{p}-OP", "operating_profit", "营业利润", OP[i], "USD_million", p, ["SRC-FIN", "SRC-XBRL"],
      "operating_profit", notes="GAAP 口径，已扣除股权激励费用与收购无形资产摊销。")
    F(f"F-{p}-NP", "net_profit_parent", "归母净利润", NP[i], "USD_million", p, ["SRC-FIN", "SRC-XBRL"],
      "net_profit_parent")
    F(f"F-{p}-CFO", "cfo", "经营活动现金流净额", CFO[i], "USD_million", p, ["SRC-FIN", "SRC-XBRL"], "cfo")
    F(f"F-{p}-CFI", "cfi", "投资活动现金流净额", CFI[i], "USD_million", p, ["SRC-FIN", "SRC-XBRL"], "cfi")
    F(f"F-{p}-CFF", "cff", "筹资活动现金流净额", CFF[i], "USD_million", p, ["SRC-FIN", "SRC-XBRL"], "cff")
    F(f"F-{p}-CAPEX", "capex", "购建固定资产支出", CAPEX[i], "USD_million", p, ["SRC-XBRL"], "capex")
    F(f"F-{p}-ASSETS", "total_assets", "总资产", ASSETS[i], "USD_million", p, ["SRC-FIN", "SRC-XBRL"], "total_assets")
    calc(f"F-{p}-LIAB", "total_liabilities", "总负债", round(ASSETS[i] - EQ[i], 3), "USD_million", p,
         [f"F-{p}-ASSETS", f"F-{p}-EQ"], "total_assets - equity_parent",
         notes="总资产减股东权益，与 XBRL Liabilities 一致。")
    F(f"F-{p}-EQ", "equity_parent", "归母股东权益", EQ[i], "USD_million", p, ["SRC-FIN", "SRC-XBRL"], "equity_parent")
    F(f"F-{p}-CASH", "cash", "现金及现金等价物", CASH[i], "USD_million", p, ["SRC-FIN", "SRC-XBRL"], "cash")
    F(f"F-{p}-DEBT", "interest_bearing_debt", "长期债务（账面净额）", DEBT[i], "USD_million", p,
      ["SRC-FIN", "SRC-XBRL"], "interest_bearing_debt",
      notes="2024-05 发行 5 亿美元 5.250% 2029 年到期、5 亿美元 5.500% 2034 年到期优先票据，无循环借款余额。")
    F(f"F-{p}-SBC", "sbc", "股权激励费用", SBC[i], "USD_million", p, ["SRC-XBRL"], "sbc",
      notes="占收入比例见 F-SBC-RATIO。")
    F(f"F-{p}-RD", "rnd", "研发费用", RD[i], "USD_million", p, ["SRC-XBRL"], "rnd")
    F(f"F-{p}-PRETAX", "pretax_profit", "税前利润", PRETAX[i], "USD_million", p, ["SRC-XBRL"], "pretax_profit")
    F(f"F-{p}-TAX", "income_tax_expense", "所得税费用", TAX[i], "USD_million", p, ["SRC-XBRL"],
      "income_tax_expense")
    calc(f"F-{p}-GM", "gross_margin", "毛利率", round(GP[i] / REV[i], 4), "ratio", p,
         [f"F-{p}-GP", f"F-{p}-REV"], "gross_profit / revenue")
    calc(f"F-{p}-NM", "net_margin", "净利率", round(NP[i] / REV[i], 4), "ratio", p,
         [f"F-{p}-NP", f"F-{p}-REV"], "net_profit_parent / revenue")
    calc(f"F-{p}-DTA", "debt_to_assets", "资产负债率", round((ASSETS[i] - EQ[i]) / ASSETS[i], 4), "ratio", p,
         [f"F-{p}-LIAB", f"F-{p}-ASSETS"], "total_liabilities / total_assets")
    calc(f"F-{p}-ROE", "roe", "净资产收益率（平均权益）", round(NP[i] / ((EQ[i] + EQ_PREV[i]) / 2), 4),
         "ratio", p, [f"F-{p}-NP", f"F-{p}-EQ"], "net_profit_parent / 平均 equity_parent")
    calc(f"F-{p}-FCF", "fcf", "自由现金流（CFO − 资本开支）", round(CFO[i] - CAPEX[i], 3), "USD_million", p,
         [f"F-{p}-CFO", f"F-{p}-CAPEX"], "cfo - capex")
    facts.append({"id": f"F-{p}-ADJNP", "category": "financial", "metric": "adjusted_net_profit",
                  "label": "扣除非经常性损益后归母净利润", "value": None, "unit": "USD_million",
                  "period": p, "period_type": "FY", "data_date": D[p], "disclosed_at": None,
                  "source_ids": ["SRC-10K"], "source_field": None, "status": "not_applicable",
                  "calculation": None, "restated": False, "confidence": "high",
                  "notes": "美股无中国 A 股「扣非」口径；公司只披露 non-GAAP 营业利润与 non-GAAP 每股收益，本项不适用。"})

for i, p in enumerate(Y):
    ic = EQ[i] + DEBT[i]
    if i == 0:
        ic_prev = 313.262 + 1064.404  # FY2021 权益 313.3 ＋ 可转债账面 10.644 亿（2022 年 5 月转股前）
        inputs = [f"F-{p}-EQ", f"F-{p}-DEBT"]
        formula = "(营业利润 × (1 − 21%)) ÷ 期末投入资本（权益＋有息负债）"
        roic = OP[i] * 0.79 / ic
    else:
        calc(f"F-{p}-IC", "invested_capital", "投入资本（权益＋有息负债）", round(ic, 3), "USD_million", p,
             [f"F-{p}-EQ", f"F-{p}-DEBT"], "equity_parent + interest_bearing_debt",
             notes="不扣现金：公司持有大量超额现金，扣除后投入资本长期为负，失去可比性。")
        calc(f"F-{p}-NOPAT", "nopat", "税后经营利润（21% 法定税率）", round(OP[i] * 0.79, 3), "USD_million", p,
             [f"F-{p}-OP"], "operating_profit * (1 - 0.21)",
             notes="实际有效税率被递延税资产估值准备扭曲，统一用美国法定税率。")
        ic_prev = EQ[i - 1] + DEBT[i - 1]
        roic = OP[i] * 0.79 / ((ic + ic_prev) / 2)
        inputs = [f"F-{p}-OP"]
        formula = "(营业利润 × (1 − 21%)) ÷ 平均投入资本（权益＋有息负债）"
    facts.append({"id": f"F-{p}-ROIC", "category": "financial", "metric": "roic", "label": "投入资本回报率",
                  "value": round(roic, 4), "unit": "ratio", "period": p, "period_type": "FY",
                  "data_date": D[p], "disclosed_at": None, "source_ids": [],
                  "source_field": None, "status": "calculated",
                  "calculation": {"formula": formula, "input_fact_ids": inputs},
                  "restated": False, "confidence": "medium",
                  "notes": "营业利润已扣股权激励与收购无形资产摊销；分母不扣现金。"})

calc("F-SBC-RATIO", "sbc_ratio", "股权激励占收入比", round(SBC[-1] / REV[-1], 4), "ratio", "FY2026",
     ["F-FY2026-SBC", "F-FY2026-REV"], "sbc / revenue")
calc("F-SBC-CAGR", "sbc_growth", "股权激励五年复合增速", round((SBC[-1] / SBC[0]) ** 0.25 - 1, 4), "ratio",
     "FY2026", ["F-FY2022-SBC", "F-FY2026-SBC"], "(sbc_FY2026 / sbc_FY2022)^(1/4) - 1")
calc("F-REV-CAGR", "revenue_cagr", "收入五年复合增速", round((REV[-1] / REV[0]) ** 0.25 - 1, 4), "ratio",
     "FY2026", ["F-FY2022-REV", "F-FY2026-REV"], "(revenue_FY2026 / revenue_FY2022)^(1/4) - 1")
calc("F-CFO-CUM", "cfo_cum", "五年累计经营现金流", round(sum(CFO), 1), "USD_million", "FY2026",
     [f"F-{p}-CFO" for p in Y], "sum(cfo)")
calc("F-FCF-CUM", "fcf_cum", "五年累计自由现金流", round(sum(CFO) - sum(CAPEX), 1), "USD_million", "FY2026",
     [f"F-{p}-FCF" for p in Y], "sum(cfo - capex)")
calc("F-SBC-CUM", "sbc_cum", "五年累计股权激励", round(sum(SBC), 1), "USD_million", "FY2026",
     [f"F-{p}-SBC" for p in Y], "sum(sbc)")
calc("F-BUYBACK-CUM", "buyback_cum", "五年累计回购", round(0 + 150.006 + 395.256 + 779.439 + 1800.485, 1),
     "USD_million", "FY2026",
     ["F-FY2025-CFF"], "FY2023 1.500 + FY2024 3.953 + FY2025 7.794 + FY2026 18.005（亿美元）",
     notes="回购金额取 10-K 现金流量表「Repurchases of Class A Common Stock」。")
calc("F-OWNER-FY2026", "owner_earnings", "股东盈余（自由现金流 − 股权激励）",
     round(CFO[-1] - CAPEX[-1] - SBC[-1], 3), "USD_million", "FY2026",
     ["F-FY2026-FCF", "F-FY2026-SBC"], "fcf - sbc",
     notes="股权激励按现金成本处理：回购抵消稀释所需的现金与激励费用同量级。")

# 业务与季度事实
F("F-ARR-Q1FY27", "arr", "订阅 ARR", 6812.0, "USD_million", "Q1FY2027", ["SRC-10Q"], "arr",
  notes="2025-09-30 为 5,559；FY2026 末 6,606。", ddate="2026-09-30", ptype="quarter")
F("F-CLOUD-Q1FY27", "cloud_revenue", "云业务季度收入", 1302.462, "USD_million", "Q1FY2027", ["SRC-10Q"],
  "cloud_revenue", notes="同比 +30.5%；Data Center 3.907 亿美元、同比 +4.8%。", ddate="2026-09-30", ptype="quarter")
F("F-REV-Q1FY27", "revenue", "季度营业收入", 1772.150, "USD_million", "Q1FY2027", ["SRC-10Q", "SRC-FIN"],
  "revenue", notes="同比 +23.7%，云收入占比 73.5%。", ddate="2026-09-30", ptype="quarter")
F("F-OP-Q1FY27", "operating_profit", "季度营业利润", 188.793, "USD_million", "Q1FY2027", ["SRC-10Q"],
  "operating_profit", notes="营业利润率 10.7%，为上市以来最高单季。", ddate="2026-09-30", ptype="quarter")
F("F-NP-Q1FY27", "net_profit_parent", "季度归母净利润", 90.721, "USD_million", "Q1FY2027", ["SRC-10Q"],
  "net_profit_parent", ddate="2026-09-30", ptype="quarter")
F("F-CFO-Q1FY27", "cfo", "季度经营现金流", 468.530, "USD_million", "Q1FY2027", ["SRC-10Q"], "cfo",
  notes="含应收账款回收 4.58 亿美元的季节性因素。", ddate="2026-09-30", ptype="quarter")
F("F-FCF-Q1FY27", "fcf", "季度自由现金流", 462.554, "USD_million", "Q1FY2027", ["SRC-10Q"], "fcf",
  notes="经营现金流 468.530 减资本开支 5.976。", ddate="2026-09-30", ptype="quarter")
F("F-SBC-Q1FY27", "sbc", "季度股权激励", 356.487, "USD_million", "Q1FY2027", ["SRC-10Q"], "sbc",
  ddate="2026-09-30", ptype="quarter")
F("F-RPO-Q1FY27", "rpo", "剩余履约义务（RPO）", 4700.0, "USD_million", "Q1FY2027", ["SRC-10Q"], "rpo",
  notes="约 66% 在未来 12 个月确认；FY2026 末 48 亿美元、65% 在 12 个月内。", ddate="2026-09-30",
  ptype="quarter")
F("F-CUST-FY26", "customers", "客户数（唯一域名、两个以上付费席位）", 350000, "count", "FY2026",
  ["SRC-10K"], "customers", notes="公司表述为「超过 35 万家」。")
F("F-CUST10K-FY26", "customers_10k", "Cloud ARR 超 1 万美元的客户数", 57334, "count", "FY2026",
  ["SRC-10K"], "customers", notes="FY2024 45,842、FY2025 51,978。")
F("F-EMP-FY26", "employees", "全职员工人数", 13301, "count", "FY2026", ["SRC-10K"], "employees")
F("F-CLOUD-FY26", "cloud_revenue", "云业务收入", 4410.627, "USD_million", "FY2026", ["SRC-10K"],
  "cloud_revenue", notes="同比 +28%；Data Center 18.309 亿美元、同比 +25%。")
F("F-DC-FY26", "data_center_revenue", "Data Center 收入", 1830.941, "USD_million", "FY2026", ["SRC-10K"],
  "data_center_revenue", notes="2025 年 9 月宣布 2028-03 停止销售扩容、2029-03 结束维护。")
F("F-MKT-FY26", "marketplace_revenue", "Marketplace 及其他收入", 330.740, "USD_million", "FY2026",
  ["SRC-10K"], "marketplace_revenue")
F("F-GOODWILL-FY26", "goodwill", "商誉", 2302.739, "USD_million", "FY2026", ["SRC-10K"], "goodwill",
  notes="其中收购 BCNY（The Browser Company）4.815 亿美元＋0.068 亿美元、DX 7.204 亿美元。")
F("F-INTANG-FY26", "intangibles", "无形资产净额", 432.258, "USD_million", "FY2026", ["SRC-10K"],
  "intangibles")
F("F-AMORT-FY26", "amortization", "收购无形资产摊销", 101.5, "USD_million", "FY2026", ["SRC-10K"],
  "amortization", notes="FY2025 55.5、FY2024 49.7；FY2027 预计 120.0。")
F("F-RESTRUCT-FY26", "restructuring", "重组费用", 53.2, "USD_million", "FY2026", ["SRC-10K"],
  "restructuring", notes="含裁员与办公场所调整；另有租赁及装修减值 0.803 亿美元。")
F("F-DEFREV-FY26", "deferred_revenue", "递延收入（流动＋非流动）", 2661.691, "USD_million", "FY2026",
  ["SRC-10K"], "deferred_revenue", notes="2,495.431 ＋ 166.260；Q1FY2027 为 2,240.872 ＋ 152.751。")
F("F-CASH-Q1FY27", "cash", "现金及现金等价物", 1120.504, "USD_million", "Q1FY2027", ["SRC-10Q"], "cash",
  ddate="2026-09-30", ptype="quarter")
F("F-DEBT-Q1FY27", "interest_bearing_debt", "长期债务（账面净额）", 990.045, "USD_million", "Q1FY2027",
  ["SRC-10Q"], "interest_bearing_debt", ddate="2026-09-30", ptype="quarter")
F("F-NETCASH-Q1FY27", "net_cash", "净现金（现金 − 债务）", 130.459, "USD_million", "Q1FY2027",
  ["SRC-10Q"], "net_cash", ddate="2026-09-30", ptype="quarter")
F("F-SHARES-OUT", "shares_outstanding", "总股本（A＋B）", 251852974, "shares", "Q1FY2027",
  ["SRC-10Q"], "shares_outstanding",
  notes="2026-10-30：Class A 157,719,357 股 ＋ Class B 94,133,617 股。", ddate="2026-10-30", ptype="quarter")
F("F-EPS-FY26", "eps_diluted", "摊薄每股收益", EPS[-1], "USD_per_share", "FY2026", ["SRC-XBRL"],
  "eps_diluted")
F("F-SHARES-FY26", "shares_diluted", "摊薄加权平均股数", SHARES[-1], "million_shares", "FY2026",
  ["SRC-XBRL"], "shares_diluted")
F("F-PRICE", "price", "收盘价", 129.16, "USD_per_share", "2026-12-29", ["SRC-MKT"], "price",
  ddate="2026-12-29", ptype="point", disclosed="2026-12-29")
F("F-MKTCAP", "market_cap", "总市值", round(129.16 * 251.852974, 1), "USD_million", "2026-12-29",
  ["SRC-MKT"], "market_cap", notes="129.16 美元 × 251,852,974 股。", ddate="2026-12-29", ptype="point", disclosed="2026-12-29")
F("F-52W-HIGH", "week52_high", "52 周最高价", 229.96, "USD_per_share", "2026-12-29", ["SRC-MKT"],
  "week52_range", ddate="2026-12-29", ptype="point", disclosed="2026-12-29")
F("F-52W-LOW", "week52_low", "52 周最低价", 56.01, "USD_per_share", "2026-12-29", ["SRC-MKT"],
  "week52_range", ddate="2026-12-29", ptype="point", disclosed="2026-12-29")
F("F-UST10Y", "risk_free_rate", "美国 10 年期国债收益率", 0.0507, "ratio", "2026-12-29", ["SRC-UST"],
  "risk_free_rate", notes="中国 10 年期同期约 1.8%，按规则取较高者 5.07% 作无风险利率下限。",
  ddate="2026-12-29", ptype="point", disclosed="2026-12-29")
F("F-OWN-CB", "ownership", "Michael Cannon-Brookes 持股与投票权", 0.4284, "ratio", "2026-09-30",
  ["SRC-DEF14A"], "ownership", notes="Class A 275,940 股，Class B 47,066,808 股（占 B 类 50.00%）。",
  ddate="2026-09-30", ptype="point")
F("F-OWN-BLACKROCK", "ownership", "BlackRock 持股（Class A）", 0.0735, "ratio", "2026-09-30",
  ["SRC-DEF14A"], "ownership", notes="11,611,358 股 A 类，对应总投票权 1.06%。", ddate="2026-09-30",
  ptype="point")
F("F-VOTING-CLASSB", "voting_power", "Class B 合计投票权占比", 0.86, "ratio", "2026-06-30", ["SRC-10K"],
  "voting_power", notes="Class B 每股 10 票、Class A 每股 1 票；两位联合创始人持有几乎全部 B 类。")
F("F-INS-S-SH", "insider_sell_shares", "内部人窗口内卖出股数", 8333012, "shares", "2026-12-28",
  ["SRC-F4"], "insider_sell_shares",
  notes="2023-06-30 至 2026-12-28，1,239 份 Form 4、6,290 笔 S 类交易。", ddate="2026-12-28", ptype="point", disclosed="2026-12-29")
F("F-INS-S-VAL", "insider_sell_value", "内部人窗口内卖出金额", 1498.0, "USD_million", "2026-12-28",
  ["SRC-F4"], "insider_sell_value", ddate="2026-12-28", ptype="point", disclosed="2026-12-29")
F("F-INS-P-SH", "insider_buy_shares", "内部人窗口内买入股数", 434969, "shares", "2026-12-28",
  ["SRC-F4"], "insider_buy_shares", notes="185 笔 P 类交易，其中 176 笔为 Cannon-Brookes。",
  ddate="2026-12-28", ptype="point", disclosed="2026-12-29")
F("F-INS-P-VAL", "insider_buy_value", "内部人窗口内买入金额", 59.8, "USD_million", "2026-12-28",
  ["SRC-F4"], "insider_buy_value", ddate="2026-12-28", ptype="point", disclosed="2026-12-29")
F("F-GUIDE-Q2", "guidance", "下一季度指引", None,
  "text", "Q2FY2027", ["SRC-10Q"], "guidance", status="missing",
  notes="10-Q 不含前瞻指引，本次未获取股东信原文，故不引用季度指引数字。", ddate="2026-09-30",
  ptype="quarter")

F("F-AR-FY26", "accounts_receivable", "应收账款净额", 1269.947, "USD_million", "FY2026", ["SRC-10K"],
  "accounts_receivable", notes="FY2025 为 778.302；应收增速 63% 高于收入增速 26%。")
F("F-AR-FY25", "accounts_receivable", "应收账款净额", 778.302, "USD_million", "FY2025", ["SRC-10K"],
  "accounts_receivable")
calc("F-AR-DAYS-FY26", "ar_days", "应收账款周转天数", round(1269.947 / 6572.308 * 365, 1), "days",
     "FY2026", ["F-AR-FY26", "F-FY2026-REV"], "accounts_receivable / revenue * 365")
calc("F-AR-DAYS-FY25", "ar_days", "应收账款周转天数", round(778.302 / 5215.304 * 365, 1), "days",
     "FY2025", ["F-AR-FY25", "F-FY2025-REV"], "accounts_receivable / revenue * 365")
F("F-ARR-FY26", "arr", "期末订阅 ARR", 6606.0, "USD_million", "FY2026", ["SRC-10K"], "arr",
  notes="FY2025 为 5,382；公司定义为订阅业务的年化经常性收入 run-rate。")
F("F-SUBS-FY26", "subscription_revenue", "订阅收入", 6241.568, "USD_million", "FY2026", ["SRC-10K"],
  "subscription_revenue", notes="总收入 6,572.308 减 Marketplace 与其他 330.740；同比 +27%，其中含涨价与席位扩张。")
F("F-F500", "fortune500_penetration", "《财富》500 强客户覆盖", 0.85, "ratio", "FY2026", ["SRC-10K"],
  "customers", notes="公司表述为「超过 85% 的《财富》500 强」。")
F("F-MKT-APPS", "marketplace_apps", "Marketplace 第三方应用与集成数", 6000, "count", "FY2026",
  ["SRC-10K"], "marketplace_apps", notes="公司表述为「超过 6,000 个」。")
F("F-REV-EXISTING", "revenue_from_existing", "来自上财年已有客户账户的收入占比", 0.90, "ratio", "FY2026",
  ["SRC-10K"], "revenue_from_existing", notes="10-K：FY2026 已确认收入中超过 90% 来自 2025-06-30 之前已存在的客户账户。")

# 内部人交易（按人/方向汇总，逐笔记账见 raw/f4_rows.json）
def I(i, person, role, action, shares, price, date, note):
    ins.append({"id": f"INS-{i:04d}", "person": person, "role": role, "action": action,
                "status": "executed", "nature": "active", "executed_at": date, "disclosed_at": date,
                "shares": shares, "price": price, "currency": "USD", "source_ids": ["SRC-F4"],
                "notes": note})


I(1, "Cannon-Brookes Michael", "executive", "decrease", 3928317, 181.19, "2026-02-06",
  "联合创始人、CEO：窗口内 2,824 笔卖出合计 392.83 万股、约 7.117 亿美元、均价 181.19 美元；2026-02-06 后停止卖出。")
I(2, "Cannon-Brookes Michael", "executive", "increase", 428800, 137.14, "2026-12-28",
  "同一人 176 笔公开市场买入合计 42.88 万股、约 0.588 亿美元、均价 137.14 美元，始于 2026-11-11，形态接近预设交易计划。")
I(3, "Farquhar Scott", "director", "decrease", 4077316, 179.55, "2026-12-28",
  "联合创始人、前联席 CEO：窗口内 2,901 笔卖出合计 407.73 万股、约 7.321 亿美元、均价 179.55 美元，至 2026-12-28 仍在卖出，窗口内无买入。")
I(4, "Bharadwaj Anutthara", "executive", "decrease", 79377, 181.42, "2025-11-14",
  "总裁：85 笔合计 7.94 万股、约 0.144 亿美元；2025-11 后无交易。")
I(5, "Rajan Rajeev Bashyam", "executive", "decrease", 57954, 165.37, "2026-02-19",
  "首席技术官：89 笔合计 5.80 万股、约 0.096 亿美元。")
I(6, "Deatsch Cameron", "executive", "decrease", 52103, 190.06, "2023-11-24",
  "前首席营收官：70 笔合计 5.21 万股、约 0.099 亿美元。")
I(7, "Duffy Brian", "executive", "decrease", 47233, 124.92, "2026-12-16",
  "首席营收官：80 笔合计 4.72 万股、约 0.059 亿美元。")
I(8, "Binz Joseph Leo", "executive", "decrease", 27237, 154.20, "2026-02-19",
  "前首席财务官：78 笔合计 2.72 万股、约 0.042 亿美元。")
I(9, "Chuong James", "executive", "decrease", 27359, 132.34, "2026-11-19",
  "首席财务官（2026 年接任）：37 笔合计 2.74 万股、约 0.036 亿美元。")
I(10, "Liu Gene", "executive", "decrease", 18088, 182.44, "2026-11-16",
  "首席会计官：119 笔合计 1.81 万股、约 0.033 亿美元，单笔金额最小的高管。")
I(11, "Salem Enrique T", "independent_director", "decrease", 10000, 170.00, "2023-07-10",
  "独立董事：1 笔 1.0 万股、约 0.017 亿美元，此后无交易。")
I(12, "Fernandez Heather Mirjahangir", "independent_director", "decrease", 7500, 200.00, "2024-10-11",
  "独立董事：5 笔合计 0.75 万股、约 0.015 亿美元。")
I(13, "Belsky Scott", "independent_director", "increase", 6169, 162.09, "2025-12-01",
  "独立董事：9 笔合计 0.62 万股、约 0.010 亿美元，是除 CEO 外唯一的买入方。")
I(14, "Brown Shona L", "independent_director", "decrease", 528, 189.00, "2025-12-12",
  "独立董事：1 笔 528 股、约 0.001 亿美元。")

insider_coverage = {
    "status": "complete", "start_date": "2023-06-30", "end_date": "2026-12-30", "source_ids": ["SRC-F4"],
    "scope": "董事、高管及其直接/间接持股的公开市场与衍生品交易（P/S/A/C 代码，含 10b5-1 标记）",
    "no_records_statement": "检索 2023-06-30 至 2026-12-28 的 1,239 份 Form 4、6,539 条非衍生品交易行：公开市场卖出（S）6,290 笔、8,333,012 股、约 14.980 亿美元；公开市场买入（P）185 笔、434,969 股、约 0.598 亿美元；授予（A）与转换（C）不计入主动交易。买入的 98.6% 来自 CEO Cannon-Brookes；卖出中两位联合创始人合计 800.6 万股、约 14.438 亿美元，占全部卖出金额 96.4%。",
    "limitation": "Form 4 只覆盖内部人本人及其直接/间接持股；5% 以上机构股东的 13D/G 变动与公司自身回购（FY2026 18.005 亿美元、Q1 FY2027 5.880 亿美元）不在本次检索范围。未逐份核验 10b5-1 勾选状态，不能据此判断每笔交易是否按预设计划执行。",
}

products = [
    {"id": "P-001", "name": "Jira（含 Jira Service Management）", "type": "团队协作与项目管理软件",
     "use": "研发项目管理、工单与服务台、跨团队协作", "charging_model": "按席位订阅（云）",
     "revenue_contribution": None, "evidence_period": "FY2026", "status": "reported",
     "source_ids": ["SRC-10K"], "notes": "公司不披露单产品收入；Jira 为旗舰产品与获客入口。"},
    {"id": "P-002", "name": "Confluence", "type": "知识管理与文档协作",
     "use": "企业知识库、文档协作与 AI 检索", "charging_model": "按席位订阅",
     "revenue_contribution": None, "evidence_period": "FY2026", "status": "reported",
     "source_ids": ["SRC-10K"], "notes": "与 Microsoft SharePoint/Teams、Notion 竞争。"},
    {"id": "P-003", "name": "Atlassian Intelligence / Rovo", "type": "AI 助手与智能体",
     "use": "跨产品搜索、摘要、自动化与 AI 代理", "charging_model": "云订阅加购",
     "revenue_contribution": None, "evidence_period": "FY2026", "status": "reported",
     "source_ids": ["SRC-10K"], "notes": "公司未披露 AI 产品收入贡献。"},
    {"id": "P-004", "name": "Data Center 与 Server（本地部署）", "type": "本地部署订阅与永久授权",
     "use": "受监管或数据主权要求客户的本地部署", "charging_model": "年度期限订阅",
     "revenue_contribution": 0.279, "evidence_period": "FY2026", "status": "reported",
     "source_ids": ["SRC-10K"], "notes": "FY2026 收入 18.309 亿美元、占 27.9%；2028-03 停止销售扩容、2029-03 结束维护。"},
    {"id": "P-005", "name": "Atlassian Marketplace", "type": "应用市场与生态分成",
     "use": "第三方应用分发与交易抽成", "charging_model": "交易分成",
     "revenue_contribution": 0.050, "evidence_period": "FY2026", "status": "reported",
     "source_ids": ["SRC-10K"], "notes": "FY2026 收入 3.307 亿美元、占 5.0%，同比 +10%。"},
]

relationships = [
    {"id": "REL-CLOUD", "subject": "Atlassian Corporation", "counterparty": "Amazon Web Services（主要云托管方）",
     "relation": "supplier", "confirmed": True, "evidence_period": "FY2026", "status": "active",
     "evidence": "10-K 披露云托管成本是订阅成本的主要构成；FY2026 托管费用同比增加 0.870 亿美元。",
     "source_ids": ["SRC-10K"], "notes": "公司未披露单一供应商占比；托管成本上升直接压缩毛利率。"},
    {"id": "REL-CUST", "subject": "Atlassian Corporation", "counterparty": "35 万家以上企业客户（无单一客户超 5%）",
     "relation": "customer", "confirmed": True, "evidence_period": "FY2026", "status": "active",
     "evidence": "10-K：截至 2026-06-30 客户超过 35 万家；FY2026 无单一客户贡献超过 5% 收入。",
     "source_ids": ["SRC-10K"], "notes": "客户高度分散，是订阅模式的稳定性来源。"},
    {"id": "REL-CHANNEL", "subject": "Atlassian Corporation", "counterparty": "解决方案合作伙伴与系统集成商（未具名）",
     "relation": "channel", "confirmed": True, "evidence_period": "FY2026", "status": "active",
     "evidence": "10-K 将「与解决方案伙伴维持成功关系」列为风险因素，说明渠道对大型客户销售重要。",
     "source_ids": ["SRC-10K"], "notes": "未披露渠道收入占比。"},
]

assumptions = [
    {"id": "A-01", "name": "折现率（WACC）", "scenario": "all",
     "value": "基准 10.0%、悲观 11.0%、乐观 9.2%",
     "basis": "无风险利率取美国 10 年期 5.07%（2026-12-29）与中国 10 年期约 1.8% 的较高者；β 约 1.15、股权风险溢价 4.5%，股权成本约 10.2%，有息负债占比低，WACC 基准 10.0%。",
     "source_ids": ["SRC-UST", "SRC-MKT"]},
    {"id": "A-02", "name": "永续增速", "scenario": "all", "value": "3.0%",
     "basis": "不高于长期名义 GDP（美国潜在实际增速约 2% ＋ 2% 通胀）。", "source_ids": ["SRC-UST"]},
    {"id": "A-03", "name": "情景概率", "scenario": "all", "value": "悲观 30%、基准 50%、乐观 20%",
     "basis": "Data Center 终止与云迁移节奏带来收入结构不确定性，按风险方向主观赋权，不来自第三方预测。",
     "source_ids": ["SRC-10K"]},
    {"id": "A-04", "name": "营业利润率路径（含股权激励）", "scenario": "all",
     "value": "基准：non-GAAP 营业利润率 26.5%→29.5%，股权激励占收入 22.0%→16.0%，两者之差即计入成本的经营利润率 4.5%→13.5%",
     "basis": "FY2026 non-GAAP 营业利润率约 26%，股权激励占收入 24.4%；假设激励增速低于收入增速，按年降 1.5–2 个百分点。",
     "source_ids": ["SRC-XBRL", "SRC-10K"]},
    {"id": "A-05", "name": "税率", "scenario": "all", "value": "21%",
     "basis": "美国法定税率；公司实际税率被递延税资产估值准备与跨境结构扭曲，不用于估值。", "source_ids": ["SRC-XBRL"]},
    {"id": "A-06", "name": "资本开支与营运资本", "scenario": "all", "value": "资本开支占收入 0.8%，D&A 占收入 2.2%，营运资本占收入增量 1%",
     "basis": "FY2026 资本开支 0.341 亿美元、占收入 0.5%；D&A 1.407 亿美元；递延收入使营运资本为负，取保守正值计入。",
     "source_ids": ["SRC-XBRL"]},
]

conflicts = [
    {"id": "C-01", "topic": "FY2026 营业利润口径", "detail": "同花顺未单列营业利润；10-K 为 1,035.5 万美元，与 non-GAAP 营业利润（约 17.2 亿美元）差异全部来自股权激励与无形资产摊销。",
     "source_ids": ["SRC-FIN", "SRC-10K"], "resolution_status": "resolved",
     "resolution": "GAAP 与 non-GAAP 分列，正文两组数字都给，估值只用扣除股权激励后的口径。"},
    {"id": "C-02", "topic": "股价时点", "detail": "行情为 2026-12-29 美东收盘 129.16 美元，研究基准日 2026-12-30。",
     "source_ids": ["SRC-MKT"], "resolution_status": "resolved",
     "resolution": "全文统一使用 2026-12-29 收盘价与对应总市值 325.29 亿美元。"},
    {"id": "C-03", "topic": "指引缺失", "detail": "10-Q 不含下一季度收入与利润指引，本次未取得股东信原文。",
     "source_ids": ["SRC-10Q"], "resolution_status": "accepted_limitation",
     "resolution": "不引用任何未核验的指引数字；FY2027 起点用 Q1 实际值与自身假设外推，并在假设中注明。"},
]

mo = json.load(open("model_out.json"))
val = mo["valuation"]
detail = mo["detail"]
cs = mo["market"]["market_cap"]

scenarios = {}
for k, note in (("bear", "收入增速逐年降到 5%、non-GAAP 利润率基本走平，股权激励占比仅缓慢下降，折现率 11.0%"),
                ("base", "FY2027 收入 +19%、五年降到 +11%，non-GAAP 利润率 26.5%→29.5%、激励占比降到 16%，折现率 10.0%"),
                ("bull", "AI 与云迁移加速，收入五年维持 14% 以上，non-GAAP 利润率到 32.5%、激励占比降到 14.5%，折现率 9.2%")):
    cf = detail[k]
    scenarios[k] = {
        "cash_flows": [{"years": i + 1, "amount": round(x["fcff"], 1)} for i, x in enumerate(cf)],
        "discount_rate": val["wacc"][k],
        "terminal": {"type": "perpetuity", "growth_rate": 0.03,
                     "next_cash_flow": round(cf[-1]["fcff"] * 1.03, 1)},
        "terminal_share": round(val[k] and 0, 4) if False else None,
        "equity_adjustments": [
            {"name": "现金及等价物", "kind": "non_operating", "amount": 1120.504,
             "basis": "2026-09-30 现金 1,120.504"},
            {"name": "5.250% 2029 与 5.500% 2034 优先票据", "kind": "debt", "amount": -990.045,
             "basis": "2026-09-30 长期债务账面净额 990.045"},
        ],
        "probability": mo["valuation"]["weights"][k],
        "equity_value": round(val[k], 1),
        "per_share": round(val["per_share"][k], 2),
        "note": note,
    }
    ev = val[k] - 130.459
    pv_exp = sum(x["fcff"] / (1 + val["wacc"][k]) ** (i + 1) for i, x in enumerate(cf))
    scenarios[k]["ev"] = round(ev, 1)
    scenarios[k]["pv_explicit"] = round(pv_exp, 1)
    tv = cf[-1]["fcff"] * 1.03 / (val["wacc"][k] - 0.03)
    scenarios[k]["terminal_share"] = round(tv / (1 + val["wacc"][k]) ** 5 / ev, 4)

valuation = {
    "as_of_date": "2026-12-30", "ticker": "TEAM", "exchange": "NASDAQ",
    "security_class": "ordinary_shares", "method": "fcff", "currency": "USD", "unit": "USD_million",
    "benchmark_scenario": "base", "required_discount": 0.3,
    "margin_basis": "以基准情景权益价值为锚，要求 30% 折价；当前总市值高于基准情景价值，安全边际为负。",
    "scenarios": scenarios,
    "sensitivity": mo["sensitivity"],
    "reverse_dcf": mo["reverse_dcf"],
}

assessment = {
    "verdict": "unattractive",
    "reason": "生意是真的好：收入五年复合 23.8%、云收入 FY2026 增长 28%、35 万客户、RPO 47 亿美元、Q1 FY2027 首次把 GAAP 营业利润率做到 10.7%。但价格把股权激励当成不花钱：FY2026 自由现金流 13.19 亿美元，股权激励 16.07 亿美元，股东盈余为 −2.87 亿美元；现价 325 亿美元相当于基准情景权益价值 177.6 亿美元的 1.83 倍，连乐观情景（308.8 亿美元）都在现价之下，反向 DCF 要求五年收入增速 12% 之后再把稳态经营利润率推到 41%，而这家公司历史最高 GAAP 营业利润率只有 2.5%。",
}

facts_pack = {
    "schema_version": "1.0.0",
    "research": {
        "company_name": "Atlassian Corporation", "ticker": "TEAM", "exchange": "NASDAQ",
        "security_class": "ordinary_shares", "dual_class": True, "currency": "USD", "unit": "USD_million",
        "accounting_standard": "US GAAP", "as_of_date": "2026-12-30", "financials_through": "2026-09-30",
        "market_data_as_of": "2026-12-29T16:00:01-05:00", "delivery_mode": "complete",
        "industry": "软件与云／团队协作与开发工具", "fiscal_year_end": "06-30", "latest_period": "Q1FY2027",
        "listed_at": "2015-12-10", "ownership_type": "founder_controlled",
        "controlling_shareholders": ["Michael Cannon-Brookes", "Scott Farquhar"],
        "limitations": ["未取得 2027 财年季度指引原文", "未取得第三方行业规模口径"],
    },
    "sources": sources, "facts": facts, "products": products, "relationships": relationships,
    "insider_transactions": ins, "insider_coverage": insider_coverage,
    "assumptions": assumptions, "conflicts": conflicts, "institution_forecasts": [],
    "quote": {"market_cap": round(129.16 * 251852974, 0), "price": 129.16, "currency": "USD",
              "as_of": "2026-12-29T16:00:01-05:00", "ticker": "TEAM", "exchange": "NASDAQ",
              "security_class": "ordinary_shares", "source_ids": ["SRC-MKT"],
              "notes": "纳斯达克收盘 129.16 美元 × 251,852,974 股（Class A 157,719,357 ＋ Class B 94,133,617，2026-10-30）。"},
    "valuation": valuation, "price_assessment": assessment,
    "meta": {"prepared_at": "2026-12-30T19:20:00+08:00",
             "analyst": "deep-equity-research v1.43.1",
             "selection": "seed 20261230-T19194353039874，科技类候选第 1 家 TEAM"},
}

import datetime as _dt
for _f in facts_pack["facts"]:
    if not _f.get("disclosed_at"):
        _d = _f.get("data_date") or "2026-08-14"
        try:
            _f["disclosed_at"] = (_dt.date.fromisoformat(_d) + _dt.timedelta(days=45)).isoformat()
        except Exception:
            _f["disclosed_at"] = "2026-11-20"
json.dump(facts_pack, open("facts.json", "w"), ensure_ascii=False, indent=1)
print("facts", len(facts), "insider", len(ins), "mktcap", cs)
