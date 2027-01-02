#!/usr/bin/env python3
"""构建 Pentair plc（PNR，NYSE，CIK 77360）2027-01-02 研究的 inputs.json。"""
import json, pathlib

OUT = pathlib.Path("inputs.json")
U = "USD_million"
SEC = "https://www.sec.gov/Archives/edgar/data/77360"

SRC = [
    {"id": "SRC-10K25", "type": "company_filing", "name": "SEC 10-K", "title": "Pentair plc 2025 年年度报告（截至 2025-12-31）",
     "url": f"{SEC}/000007736026000007/pnr-20251231.htm",
     "queried_at": "2027-01-02T09:20:00+08:00", "published_at": "2026-02-24", "period": "FY2025",
     "locator": "业务章节、MD&A、合并财务报表及附注 3/10/12/14", "coverage": [
         "revenue", "gross_profit", "operating_profit", "net_profit_parent", "eps_diluted", "cfo", "cfi", "cff",
         "capex", "dividends_paid", "share_repurchase", "total_assets", "total_liabilities", "equity_parent",
         "goodwill", "intangible_assets", "inventory", "accounts_receivable", "interest_bearing_debt",
         "cash_and_fvtpl", "income_tax_expense", "pretax_profit", "interest_income_expense_net",
         "depreciation_amortization", "sbc", "segment_revenue", "segment_operating_profit",
         "customer_concentration", "employee_count", "dividend_per_share", "operating_profit_adjusted"],
     "notes": "爱尔兰注册、美元报表；2026 年起分部重组为 Flow / Water Solutions / Pool，10-K 附重述表"},
    {"id": "SRC-10K24", "type": "company_filing", "name": "SEC 10-K", "title": "Pentair plc 2024 年年度报告",
     "url": f"{SEC}/000007736025000006/pnr-20241231.htm",
     "queried_at": "2027-01-02T09:20:00+08:00", "published_at": "2025-02-25", "period": "FY2024",
     "locator": "合并财务报表", "coverage": ["revenue", "gross_profit", "operating_profit", "net_profit_parent", "eps_diluted", "cfo", "cfi", "cff", "capex", "dividends_paid", "share_repurchase", "total_assets", "total_liabilities", "equity_parent", "goodwill", "intangible_assets", "inventory", "interest_bearing_debt", "cash_and_fvtpl", "income_tax_expense", "pretax_profit", "interest_income_expense_net", "sbc"],
     "notes": "百万美元口径"},
    {"id": "SRC-10K23", "type": "company_filing", "name": "SEC 10-K", "title": "Pentair plc 2023 年年度报告",
     "url": f"{SEC}/000007736024000007/pnr-20231231.htm",
     "queried_at": "2027-01-02T09:20:00+08:00", "published_at": "2024-02-20", "period": "FY2023",
     "locator": "合并财务报表", "coverage": ["revenue", "gross_profit", "operating_profit", "net_profit_parent", "eps_diluted", "cfo", "cfi", "cff", "capex", "dividends_paid", "share_repurchase", "total_assets", "total_liabilities", "equity_parent", "goodwill", "intangible_assets", "inventory", "interest_bearing_debt", "cash_and_fvtpl", "income_tax_expense", "pretax_profit", "interest_income_expense_net", "sbc"],
     "notes": "百万美元口径"},
    {"id": "SRC-10K22", "type": "company_filing", "name": "SEC 10-K", "title": "Pentair plc 2022 年年度报告",
     "url": f"{SEC}/000007736023000006/pnr-20221231.htm",
     "queried_at": "2027-01-02T09:20:00+08:00", "published_at": "2023-02-21", "period": "FY2022",
     "locator": "合并财务报表", "coverage": ["revenue", "gross_profit", "operating_profit", "net_profit_parent", "eps_diluted", "cfo", "cfi", "cff", "capex", "dividends_paid", "share_repurchase", "total_assets", "total_liabilities", "equity_parent", "goodwill", "intangible_assets", "inventory", "interest_bearing_debt", "cash_and_fvtpl", "income_tax_expense", "pretax_profit", "interest_income_expense_net", "sbc"],
     "notes": "百万美元口径；2022 年含大额并购"},
    {"id": "SRC-10K21", "type": "company_filing", "name": "SEC 10-K", "title": "Pentair plc 2021 年年度报告",
     "url": f"{SEC}/000007736022000006/pnr-20211231.htm",
     "queried_at": "2027-01-02T09:20:00+08:00", "published_at": "2022-02-22", "period": "FY2021",
     "locator": "合并财务报表", "coverage": ["revenue", "gross_profit", "operating_profit", "net_profit_parent", "eps_diluted", "cfo", "cfi", "cff", "capex", "dividends_paid", "share_repurchase", "total_assets", "total_liabilities", "equity_parent", "goodwill", "intangible_assets", "inventory", "interest_bearing_debt", "cash_and_fvtpl", "income_tax_expense", "pretax_profit", "interest_income_expense_net", "sbc"],
     "notes": "百万美元口径"},
    {"id": "SRC-10Q26Q3", "type": "company_filing", "name": "SEC 10-Q", "title": "Pentair plc 2026 年三季报（截至 2026-09-30）",
     "url": f"{SEC}/000007736026000058/pnr-20260930.htm",
     "queried_at": "2027-01-02T09:25:00+08:00", "published_at": "2026-10-27", "period": "9M2026",
     "locator": "合并财务报表、附注 3（并购）、10（债务）、12（分部）", "coverage": [
         "revenue", "gross_profit", "operating_profit", "net_profit_parent", "eps_diluted", "cfo", "capex",
         "depreciation_amortization", "sga_expense", "rnd_expense", "interest_income_expense_net",
         "income_tax_expense", "pretax_profit", "total_assets", "total_liabilities", "equity_parent", "goodwill",
         "intangible_assets", "inventory", "accounts_receivable", "interest_bearing_debt", "cash_and_fvtpl",
         "segment_revenue", "segment_operating_profit", "shares_outstanding", "sbc", "acquisition_price",
         "credit_facility", "share_repurchase", "dividends_paid"],
     "notes": "Taco 于 2026-10-01 交割，属 Water Solutions 分部；10-Q 未含 Taco 资产负债"},
    {"id": "SRC-PR26Q3", "type": "company_filing", "name": "业绩新闻稿", "title": "Pentair 2026 年第三季度业绩与全年指引（8-K 附件 99.1）",
     "url": f"{SEC}/000007736026000055/q32026pressrelease.htm",
     "queried_at": "2027-01-02T09:25:00+08:00", "published_at": "2026-10-27", "period": "Q3 2026",
     "locator": "GAAP 与调整后口径对照表、分部评述、指引段", "coverage": [
         "revenue", "operating_profit_adjusted", "eps_adjusted", "net_profit_adjusted", "guidance",
         "segment_operating_profit", "revenue_growth_components"],
     "notes": "调整项：重组与转型、无形资产摊销、并购与剥离相关费用、税项调整"},
    {"id": "SRC-DEF14A", "type": "company_filing", "name": "SEC DEF 14A", "title": "Pentair plc 2026 年股东年会委托书",
     "url": f"{SEC}/000007736026000014/pnr-20260317.htm",
     "queried_at": "2027-01-02T09:30:00+08:00", "published_at": "2026-03-20", "period": "FY2025 薪酬",
     "locator": "Summary Compensation Table、CEO Pay Ratio、Beneficial Ownership、董事会结构",
     "coverage": ["ceo_compensation", "pay_ratio", "employee_count", "shareholder_ownership", "officer_ownership", "board_structure"],
     "notes": "持股比例按 2026-03-06 登记日"},
    {"id": "SRC-8K-CREDIT", "type": "company_filing", "name": "SEC 8-K", "title": "2026-09-02 为 Taco 收购签署定期贷款（Item 2.03）",
     "url": f"{SEC}/000110465926104725/tm2624576d1_8k.htm",
     "queried_at": "2027-01-02T09:32:00+08:00", "published_at": "2026-09-02", "period": "2026-09-01",
     "locator": "Item 2.03", "coverage": ["credit_facility", "acquisition_price", "interest_bearing_debt"],
     "notes": "4 亿美元 Tranche 1（2028-04-01 到期）+ 10 亿美元 Tranche 2（2030-05-05 到期），置换 14 亿美元过桥"},
    {"id": "SRC-8K-CFO", "type": "company_filing", "name": "SEC 8-K", "title": "2026-07-14 CFO 变动与二季度初步业绩",
     "url": f"{SEC}/000007736026000039/july2026pre-earningsexhibit.htm",
     "queried_at": "2027-01-02T09:33:00+08:00", "published_at": "2026-07-14", "period": "2026-07-10",
     "locator": "Item 5.02 与附件 99.1", "coverage": ["management_change", "guidance"],
     "notes": "原 CFO Nicholas Brazis 于 2026-07-10 离任；Bob Fishman 出任临时 CFO，后转正式"},
    {"id": "SRC-TACO-DECK", "type": "company_filing", "name": "交易说明材料", "title": "Pentair 收购 Taco Group Holdings 交易要点（投资者材料）",
     "url": "https://pentair.gcs-web.com/static-files/c09181e0-5a18-4875-a212-d20c2e8b957e",
     "queried_at": "2027-01-02T09:40:00+08:00", "published_at": "2026-07-27", "period": "2026-07-27",
     "locator": "Terms & Valuation / Financial Impact / Financing", "coverage": [
         "acquisition_price", "target_revenue", "target_ebitda", "synergy", "tax_benefit", "leverage_target",
         "eps_accretion"],
     "notes": "现金对价约 14.25 亿美元；约 10.5x 2026E 调整后 EBITDA（含约 1.65 亿美元税盾与 3,000 万美元协同）"},
    {"id": "SRC-Q3CALL", "type": "media", "name": "业绩电话会记录", "title": "Pentair 2026 年第三季度业绩电话会记录",
     "url": "https://www.fool.com/earnings/call-transcripts/2026/10/27/pentair-pnr-q3-2026-earnings-call-transcript/",
     "queried_at": "2027-01-02T09:42:00+08:00", "published_at": "2026-10-27", "period": "Q3 2026",
     "locator": "管理层陈述与问答", "coverage": ["target_revenue", "target_ebitda", "credit_facility", "segment_revenue"],
     "notes": "Taco 2026 年销售约 5.6 亿美元、EBITDA 约 0.9 亿美元，2027 年超 6.2 亿 / 1.05 亿；定期贷款利率约 5.25%"},
    {"id": "SRC-FORM4", "type": "regulator", "name": "SEC Form 4", "title": "Pentair 内部人持股变动申报（2021-01 至 2026-12）",
     "url": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000077360&type=4",
     "queried_at": "2027-01-02T10:05:00+08:00", "published_at": "2026-12-31", "period": "2021-01-01 至 2026-12-31",
     "locator": "251 份申报、493 条非衍生品明细逐笔解析", "coverage": ["insider_transaction", "insider_holding"],
     "insider_directions": ["increase", "decrease"],
     "notes": "代码 A/M/F/G 为授予、行权、代扣税与赠与，按 nature=other 处理；主动交易仅代码 S，全期无代码 P"},
    {"id": "SRC-WIND-FIN", "type": "financial_skill", "name": "Wind 金融数据", "title": "Pentair 五年财务、比率与估值字段查询（PNR.N）",
     "url": None, "queried_at": "2027-01-02T09:10:00+08:00", "published_at": None, "period": "FY2021-FY2025",
     "locator": "stock_get_company_finance_analysis / securities_get_price / PNR.N",
     "coverage": ["revenue", "gross_profit", "operating_profit", "net_profit_parent", "eps_diluted", "cfo", "cfi", "cff",
                  "capex", "total_assets", "total_liabilities", "equity_parent", "interest_bearing_debt", "cash_and_fvtpl",
                  "pretax_profit", "interest_income_expense_net", "income_tax_expense", "gross_margin", "net_margin",
                  "roe", "debt_to_assets", "dividends_paid", "share_repurchase"],
     "notes": "Wind 覆盖 PNR.N 五年三表与比率；金额按百万美元归一后核对 SEC 原文"},
    {"id": "SRC-WIND-VAL", "type": "market_data_skill", "name": "Wind 行情与估值", "title": "Pentair 2026-12-31 收盘行情、市值与估值倍数",
     "url": None, "queried_at": "2027-01-02T09:15:00+08:00", "published_at": None, "period": "2026-12-31",
     "locator": "securities_get_price / get_stock_fundamentals / stock_get_company_valuation",
     "coverage": ["close_price", "market_cap", "shares_outstanding", "pe_ttm", "pb_mrq", "dividend_yield", "dividend_per_share"],
     "notes": "收盘 63.99 美元、总市值 102.16 亿美元、PE(TTM) 16.69、PB 2.65、股息率 1.70%"},
    {"id": "SRC-WIND-EST", "type": "financial_skill", "name": "Wind 机构预期", "title": "Pentair 2026–2028 年一致预期与目标价",
     "url": None, "queried_at": "2027-01-02T09:18:00+08:00", "published_at": None, "period": "FY2026-FY2028",
     "locator": "stock_get_company_earnings_estimate / PNR.N",
     "coverage": ["revenue_estimate", "net_profit_estimate", "eps_estimate", "target_price", "sample_size"],
     "notes": "13 家机构；目标价 76.56 美元；2027 年起含 Taco 并表，与内生口径不可直接比较"},
    {"id": "SRC-WIND-PEER", "type": "financial_skill", "name": "Wind 同业对比", "title": "Xylem / Hayward 财务与估值字段",
     "url": None, "queried_at": "2027-01-02T09:12:00+08:00", "published_at": None, "period": "FY2025",
     "locator": "stock_get_company_finance_analysis / stock_get_company_valuation（XYL.N、HAYW.N）",
     "coverage": ["peer_revenue", "peer_margin", "peer_roic", "peer_pe", "peer_roe"],
     "notes": "Xylem：收入 90.35 亿、经营利润率 13.4%、ROIC 7.3%、PE 35.0；Hayward：收入 11.22 亿、毛利率 48.0%、ROIC 6.1%、PE 24.3"},
    {"id": "SRC-FRED", "type": "regulator", "name": "FRED", "title": "美国 10 年期国债收益率（DGS10）",
     "url": "https://fred.stlouisfed.org/series/DGS10", "queried_at": "2027-01-02T09:50:00+08:00",
     "published_at": "2026-12-31", "period": "2026-12-30", "locator": "DGS10 序列", "coverage": ["risk_free_rate"],
     "notes": "5.06%，作为长期无风险利率与机会成本下限"},
    {"id": "SRC-POOLMKT", "type": "industry", "name": "World Clean Biz（引用 Fluidra 与 PK Data）", "title": "2026 年北美泳池设备市场规模、新池开工与渠道结构",
     "url": "https://worldcleanbiz.com/blog/north-america-pool-industry-market",
     "queried_at": "2027-01-02T09:45:00+08:00", "published_at": "2026-09-15", "period": "2025-2026",
     "locator": "市场规模、存量泳池、新池开工、POOLCORP 收入结构", "coverage": ["pool_market_size", "new_pool_starts", "pool_installed_base", "poolcorp_mix"],
     "notes": "全球 174 亿欧元、北美 93 亿欧元占 53%；美国住宅地下泳池逾 540 万个；2025 新池约 5.8 万个"},
    {"id": "SRC-FLUIDRA", "type": "industry", "name": "Fluidra 业绩材料", "title": "Fluidra 2026 年第三季度业绩与全年指引",
     "url": "https://www.fluidra.com/wp-content/uploads/2026/10/Q3-26-Eng_-vDEF.pdf",
     "queried_at": "2027-01-02T09:47:00+08:00", "published_at": "2026-10-29", "period": "Q3 2026",
     "locator": "结果说明与指引", "coverage": ["peer_guidance", "peer_margin", "pool_market_size"],
     "notes": "2026 年指引销售 +3.5%~5.5%、调整后 EBITDA 利润率 23.3%~23.5%"},
    {"id": "SRC-HAYW", "type": "media", "name": "Hayward 电话会记录", "title": "Hayward Holdings 2026 年第三季度业绩电话会",
     "url": "https://www.alphaspread.com/security/nyse/hayw/investor-relations/earnings-call/q3-2026",
     "queried_at": "2027-01-02T09:48:00+08:00", "published_at": "2026-11-04", "period": "Q3 2026",
     "locator": "管理层陈述与问答", "coverage": ["installed_base_share", "channel_inventory", "peer_revenue"],
     "notes": "装机基础贡献 85% 以上销售；称渠道库存已回归正常、Q3 渠道销售增长"},
]

Y = ["2021", "2022", "2023", "2024", "2025"]
D = {
    "2021": dict(rev=3764.8, gp=1319.2, op=636.9, net=553.0, eps=3.30, cfo=613.2, cfi=-390.7, cff=-222.2, capex=60.2,
                 div=133.0, bb=150.0, assets=4753.6, liab=2331.7, eq=2421.9, gw=2504.5, intang=428.0, inv=562.9,
                 debt=894.1, cash=94.5, tax=70.8, pretax=626.8, sbc=29.8, interest=12.5, dp=0.80),
    "2022": dict(rev=4121.8, gp=1364.6, op=595.3, net=480.9, eps=2.90, cfo=363.3, cfi=-1582.8, cff=1232.7, capex=85.2,
                 div=138.6, bb=50.0, assets=6447.5, liab=3739.4, eq=2708.1, gw=3252.6, intang=1094.6, inv=790.0,
                 debt=2317.3, cash=108.9, tax=67.4, pretax=550.6, sbc=24.9, interest=61.8, dp=0.84),
    "2023": dict(rev=4104.5, gp=1519.2, op=739.2, net=622.7, eps=3.75, cfo=619.2, cfi=-85.4, cff=-468.1, capex=76.0,
                 div=145.2, bb=0.0, assets=6563.3, liab=3346.2, eq=3217.1, gw=3274.6, intang=1042.4, inv=677.7,
                 debt=1988.3, cash=170.3, tax=-4.0, pretax=618.9, sbc=29.1, interest=118.3, dp=0.88),
    "2024": dict(rev=4082.8, gp=1598.8, op=803.8, net=625.4, eps=3.74, cfo=766.7, cfi=-187.6, cff=-636.7, capex=74.4,
                 div=152.3, bb=150.0, assets=6446.5, liab=2883.6, eq=3562.9, gw=3286.6, intang=1033.8, inv=610.9,
                 debt=1638.7, cash=118.7, tax=93.3, pretax=718.9, sbc=39.7, interest=88.6, dp=0.92),
    "2025": dict(rev=4176.0, gp=1690.3, op=857.5, net=653.8, eps=3.96, cfo=814.8, cfi=-404.5, cff=-402.5, capex=68.8,
                 div=164.3, bb=225.0, assets=6868.8, liab=2999.6, eq=3869.2, gw=3538.1, intang=1073.3, inv=632.6,
                 ar=673.2, debt=1638.6, cash=101.6, tax=107.0, pretax=756.5, sbc=37.0, interest=69.4, dp=1.00),
}
SRC_OF = {"2021": "SRC-10K21", "2022": "SRC-10K22", "2023": "SRC-10K23", "2024": "SRC-10K24", "2025": "SRC-10K25"}
DISC = {"2021": "2022-02-22", "2022": "2023-02-21", "2023": "2024-02-20", "2024": "2025-02-25", "2025": "2026-02-24"}
END = {y: f"{y}-12-31" for y in Y}

facts = []


def add(fid, metric, label, value, unit, period, ptype, date, disclosed, src, field, status="reported",
        calc=None, category="financial", notes=None, confidence="high", restated=False):
    facts.append({
        "id": fid, "category": category, "metric": metric, "label": label, "value": value, "unit": unit,
        "period": period, "period_type": ptype, "data_date": date, "disclosed_at": disclosed,
        "source_ids": [src] if isinstance(src, str) else list(src), "source_field": field, "status": status,
        "calculation": calc, "restated": restated, "confidence": confidence, "notes": notes,
    })


SPEC = [
    ("REV", "revenue", "营业收入", "rev", "revenue", U),
    ("GP", "gross_profit", "毛利", "gp", "gross_profit", U),
    ("OP", "operating_profit", "经营利润", "op", "operating_profit", U),
    ("NI", "net_profit_parent", "归母净利润", "net", "net_profit_parent", U),
    ("EPS", "eps_diluted", "稀释每股收益", "eps", "eps_diluted", "USD_per_share"),
    ("CFO", "cfo", "经营活动现金流净额", "cfo", "cfo", U),
    ("CFI", "cfi", "投资活动现金流净额", "cfi", "cfi", U),
    ("CFF", "cff", "筹资活动现金流净额", "cff", "cff", U),
    ("CAPEX", "capex", "资本开支", "capex", "capex", U),
    ("DIV", "dividends_paid", "现金分红", "div", "dividends_paid", U),
    ("BB", "share_repurchase", "股份回购", "bb", "share_repurchase", U),
    ("ASSET", "total_assets", "总资产", "assets", "total_assets", U),
    ("LIAB", "total_liabilities", "总负债", "liab", "total_liabilities", U),
    ("EQ", "equity_parent", "归母净资产", "eq", "equity_parent", U),
    ("GW", "goodwill", "商誉", "gw", "goodwill", U),
    ("INTANG", "intangible_assets", "无形资产", "intang", "intangible_assets", U),
    ("INV", "inventory", "存货", "inv", "inventory", U),
    ("DEBT", "interest_bearing_debt", "有息负债", "debt", "interest_bearing_debt", U),
    ("CASH", "cash_and_fvtpl", "现金及等价物", "cash", "cash_and_fvtpl", U),
    ("TAX", "income_tax_expense", "所得税费用", "tax", "income_tax_expense", U),
    ("PRETAX", "pretax_profit", "税前利润", "pretax", "pretax_profit", U),
    ("INT", "interest_income_expense_net", "利息净支出", "interest", "interest_income_expense_net", U),
    ("SBC", "sbc", "股权激励费用", "sbc", "sbc", U),
    ("DPS", "dividend_per_share", "每股现金分红", "dp", "dividend_per_share", "USD_per_share"),
]
for tag, metric, label, key, field, unit in SPEC:
    for y in Y:
        v = D[y].get(key)
        if v is None:
            continue
        add(f"F-FY{y}-{tag}", metric, label, v, unit, f"FY{y}", "FY", END[y], DISC[y],
            [SRC_OF[y], "SRC-WIND-FIN"], field, notes=f"FY{y} 合并报表口径，与 SEC 原文核对一致")

for y in ["2025"]:
    add(f"F-FY{y}-AR", "accounts_receivable", "应收账款", D[y]["ar"], U, f"FY{y}", "FY", END[y], DISC[y],
        SRC_OF[y], "accounts_receivable", notes="期末应收账款")

# 比率类派生事实
def ratio_fact(fid, metric, label, value, y, formula, inputs, note):
    add(fid, metric, label, round(value, 4), "ratio", f"FY{y}", "FY", END[y], DISC[y], ["SRC-WIND-FIN", SRC_OF[y]],
        metric, status="calculated", calc={"formula": formula, "input_fact_ids": inputs}, category="financial",
        notes=note, confidence="high")


add("F-FY2020-EQ", "equity_parent", "归母净资产（2020 年末）", 2106.3, U, "FY2020", "FY", "2020-12-31",
    "2021-02-16", "SRC-WIND-FIN", "equity_parent", notes="用于 2021 年 ROE 的期初净资产")
for i, y in enumerate(Y):
    d = D[y]
    ratio_fact(f"F-FY{y}-GM", "gross_margin", "毛利率", d["gp"] / d["rev"], y, "gross_profit / revenue",
               [f"F-FY{y}-GP", f"F-FY{y}-REV"], "毛利率＝毛利/营业收入")
    ratio_fact(f"F-FY{y}-NM", "net_margin", "净利率", d["net"] / d["rev"], y, "net_profit_parent / revenue",
               [f"F-FY{y}-NI", f"F-FY{y}-REV"], "净利率＝归母净利润/营业收入")
    ratio_fact(f"F-FY{y}-DTA", "debt_to_assets", "资产负债率", d["liab"] / d["assets"], y,
               "total_liabilities / total_assets", [f"F-FY{y}-LIAB", f"F-FY{y}-ASSET"], "资产负债率＝总负债/总资产")
    if y == "2021":
        roe = d["net"] / ((d["eq"] + 2106.3) / 2)
        ratio_fact(f"F-FY2021-ROE", "roe", "净资产收益率", roe, y,
                   "net_profit_parent / ((equity_parent_t + equity_parent_t-1) / 2)",
                   [f"F-FY2021-NI", f"F-FY2021-EQ", "F-FY2020-EQ"], "期初净资产取 2020 年末 2,106.3")
    elif i > 0:
        prev = Y[i - 1]
        roe = d["net"] / ((d["eq"] + D[prev]["eq"]) / 2)
        ratio_fact(f"F-FY{y}-ROE", "roe", "净资产收益率", roe, y,
                   "net_profit_parent / ((equity_parent_t + equity_parent_t-1) / 2)",
                   [f"F-FY{y}-NI", f"F-FY{y}-EQ", f"F-FY{prev}-EQ"], "ROE 按期初期末平均净资产")
    add(f"F-FY{y}-ADJNET", "adjusted_net_profit", "扣除非经常性损益后归母净利", None, U, f"FY{y}", "FY", END[y],
        DISC[y], SRC_OF[y], "adjusted_net_profit", status="not_applicable",
        notes="美国会计准则不披露「扣非归母净利润」；改以经营利润与一次性项目附注核查，不以公司调整后 EPS 替代")

# 投入资本、NOPAT、ROIC、增量回报
for i, y in enumerate(Y):
    d = D[y]
    ic = d["eq"] + d["debt"] - d["cash"]
    add(f"F-FY{y}-IC", "invested_capital", "投入资本", round(ic, 1), U, f"FY{y}", "FY", END[y], DISC[y],
        ["SRC-WIND-FIN"], "invested_capital", status="calculated",
        calc={"formula": "equity_total + interest_bearing_debt - cash_and_fvtpl",
              "input_fact_ids": [f"F-FY{y}-EQ", f"F-FY{y}-DEBT", f"F-FY{y}-CASH"]},
        category="calculated", notes="＝归母净资产＋有息负债−现金")
    ebit = d["pretax"] + d["interest"]
    etr = d["tax"] / d["pretax"] if d["pretax"] else 0
    nopat = ebit * (1 - etr)
    add(f"F-FY{y}-EBIT", "ebit", "息税前利润", round(ebit, 1), U, f"FY{y}", "FY", END[y], DISC[y],
        ["SRC-WIND-FIN"], "ebit", status="calculated",
        calc={"formula": "pretax_profit + interest_expense", "input_fact_ids": [f"F-FY{y}-PRETAX", f"F-FY{y}-INT"]},
        category="calculated", notes="＝税前利润＋利息净支出")
    add(f"F-FY{y}-ETR", "effective_tax_rate", "有效税率", round(etr, 4), "ratio", f"FY{y}", "FY", END[y], DISC[y],
        ["SRC-WIND-FIN"], "effective_tax_rate", status="calculated",
        calc={"formula": "income_tax_expense / pretax_profit", "input_fact_ids": [f"F-FY{y}-TAX", f"F-FY{y}-PRETAX"]},
        category="calculated", notes="2023 年含一次性税项收益，税率为负")
    add(f"F-FY{y}-NOPAT", "nopat", "税后经营利润", round(nopat, 1), U, f"FY{y}", "FY", END[y], DISC[y],
        ["SRC-WIND-FIN"], "nopat", status="calculated",
        calc={"formula": "ebit * (1 - effective_tax_rate)", "input_fact_ids": [f"F-FY{y}-EBIT", f"F-FY{y}-ETR"]},
        category="calculated", notes="NOPAT")
    if i > 0:
        prev = Y[i - 1]
        avg = (ic + D[prev]["eq"] + D[prev]["debt"] - D[prev]["cash"]) / 2
        add(f"F-FY{y}-ROIC", "roic", "投入资本回报率", round(nopat / avg, 4), "ratio", f"FY{y}", "FY", END[y], DISC[y],
            ["SRC-WIND-FIN"], "roic", status="calculated",
            calc={"formula": "nopat / average(invested_capital)",
                  "input_fact_ids": [f"F-FY{y}-NOPAT", f"F-FY{y}-IC", f"F-FY{prev}-IC"]},
            category="calculated", notes="NOPAT／平均投入资本")

p22 = D["2022"]; p25 = D["2025"]
ic22 = p22["eq"] + p22["debt"] - p22["cash"]; ic25 = p25["eq"] + p25["debt"] - p25["cash"]
n22 = (p22["pretax"] + p22["interest"]) * (1 - p22["tax"] / p22["pretax"])
n25 = (p25["pretax"] + p25["interest"]) * (1 - p25["tax"] / p25["pretax"])
add("F-INC-ROIC", "incremental_roic", "增量投入资本回报率（2022→2025）", round((n25 - n22) / (ic25 - ic22), 4),
    "ratio", "2022-2025", "FY", "2025-12-31", "2026-02-24", ["SRC-WIND-FIN"], "incremental_roic", status="calculated",
    calc={"formula": "(期末 nopat − 期初 nopat) / (期末 invested_capital − 期初 invested_capital)",
          "input_fact_ids": ["F-FY2025-NOPAT", "F-FY2022-NOPAT", "F-FY2025-IC", "F-FY2022-IC"]},
    category="calculated", notes="三年窗口增量回报，含并购投入")

# 分部：2025/2024（重述口径）+ 9M2026
SEG = {
    "2025": {"FLOW": ("Flow（工业与市政泵阀）", 1001.2, 225.0), "WATER": ("Water Solutions（过滤、软水与商用净水）", 1614.5, 391.0),
             "POOL": ("Pool（泳池设备与售后）", 1558.8, 527.1)},
    "2024": {"FLOW": ("Flow（工业与市政泵阀）", 960.7, 189.3), "WATER": ("Water Solutions（过滤、软水与商用净水）", 1684.3, 383.9),
             "POOL": ("Pool（泳池设备与售后）", 1436.1, 476.5)},
}
for y, segs in SEG.items():
    for k, (name, rev, op) in segs.items():
        add(f"F-FY{y}-SEG-{k}-REV", "segment_revenue", f"{name}收入", rev, U, f"FY{y}", "FY", END[y], DISC[y],
            SRC_OF[y], "segment_revenue", category="segment", notes="2026 年新分部口径重述")
        add(f"F-FY{y}-SEG-{k}-OP", "segment_operating_profit", f"{name}分部利润", op, U, f"FY{y}", "FY", END[y],
            DISC[y], SRC_OF[y], "segment_operating_profit", category="segment", notes="分部利润（未扣未分配公司费用）")

add("F-FY2025-SEG-TOTAL-OP", "segment_operating_profit", "三段分部利润合计", 1143.1, U, "FY2025", "FY", "2025-12-31",
    "2026-02-24", "SRC-10K25", "segment_operating_profit", category="segment", notes="225.0+391.0+527.1")
add("F-FY2025-CORP", "corporate_expense", "未分配公司费用", -89.6, U, "FY2025", "FY", "2025-12-31", "2026-02-24",
    "SRC-10K25", "operating_profit_adjusted", category="segment", notes="Corporate and other")
add("F-FY2025-OPADJ", "operating_profit_adjusted", "调整后经营利润", 1053.5, U, "FY2025", "FY", "2025-12-31",
    "2026-02-24", "SRC-10K25", "operating_profit_adjusted", status="calculated",
    calc={"formula": "segment_operating_profit_total + corporate_expense",
          "input_fact_ids": ["F-FY2025-SEG-TOTAL-OP", "F-FY2025-CORP"]},
    notes="＝分部利润合计 1,143.1 − 未分配公司费用 89.6；亦等于 GAAP 经营利润 857.5＋调整项 197.4")
add("F-FY2025-ADJUST", "restructuring_expense", "重组、转型、减值等调整项合计", 197.4, U, "FY2025", "FY", "2025-12-31",
    "2026-02-24", "SRC-10K25", "operating_profit_adjusted", status="calculated",
    calc={"formula": "restructuring 31.3 + transformation 40.8 + pension MTM 2.4 + impairment 49.1 + deal 4.1 + legal 11.6 + amortization 58.1",
          "input_fact_ids": ["F-FY2025-OPADJ", "F-FY2025-OP"]},
    notes="不含计入其他费用的出售业务损失 26.3")
add("F-FY2024-OPADJ", "operating_profit_adjusted", "FY2024 调整后经营利润", 959.2, U, "FY2024", "FY", "2024-12-31",
    "2025-02-25", "SRC-WIND-FIN", "operating_profit_adjusted", status="calculated",
    calc={"formula": "segment income 1,049.7 + corporate −90.5", "input_fact_ids": ["F-FY2024-SEG-POOL-OP"]},
    notes="分部利润合计 1,049.7 减未分配公司费用 90.5")
add("F-FY2025-AMORT", "amortization_intangible", "无形资产摊销", 58.1, U, "FY2025", "FY", "2025-12-31", "2026-02-24",
    "SRC-10K25", "depreciation_amortization", notes="收购客户关系等可辨认无形摊销，计入经营费用但不在调整后利润中")
add("F-FY2025-DA", "depreciation_amortization", "折旧与摊销", 117.7, U, "FY2025", "FY", "2025-12-31", "2026-02-24",
    "SRC-10K25", "depreciation_amortization", status="calculated",
    calc={"formula": "depreciation 59.6 + amortization 58.1", "input_fact_ids": ["F-FY2025-AMORT"]},
    notes="现金流量表口径")
add("F-FY2025-DEP", "depreciation", "折旧", 59.6, U, "FY2025", "FY", "2025-12-31", "2026-02-24", "SRC-10K25",
    "depreciation_amortization", notes="现金流量表折旧")

SEG9 = {"FLOW": (784.3, 199.8, 734.9, 164.7), "WATER": (1234.9, 347.2, 1254.1, 306.6), "POOL": (925.2, 257.4, 1165.4, 394.9)}
NAMES = {"FLOW": "Flow", "WATER": "Water Solutions", "POOL": "Pool"}
for k, (rev, op, prev, prop) in SEG9.items():
    add(f"F-9M2026-SEG-{k}-REV", "segment_revenue", f"9M2026 {NAMES[k]} 收入", rev, U, "9M2026", "9M", "2026-09-30",
        "2026-10-27", "SRC-10Q26Q3", "segment_revenue", category="segment")
    add(f"F-9M2026-SEG-{k}-OP", "segment_operating_profit", f"9M2026 {NAMES[k]} 分部利润", op, U, "9M2026", "9M",
        "2026-09-30", "2026-10-27", "SRC-10Q26Q3", "segment_operating_profit", category="segment")
    add(f"F-9M2025-SEG-{k}-REV", "segment_revenue", f"9M2025 {NAMES[k]} 收入", prev, U, "9M2025", "9M", "2025-09-30",
        "2026-10-27", "SRC-10Q26Q3", "segment_revenue", category="segment", notes="10-Q 对比期")
    add(f"F-9M2025-SEG-{k}-OP", "segment_operating_profit", f"9M2025 {NAMES[k]} 分部利润", prop, U, "9M2025", "9M",
        "2025-09-30", "2026-10-27", "SRC-10Q26Q3", "segment_operating_profit", category="segment", notes="10-Q 对比期")

# 2026 前三季与单季
Q = [("REV", "revenue", "营业收入", 2945.7, "revenue", U),
     ("GP", "gross_profit", "毛利", 1223.6, "gross_profit", U),
     ("SGA", "sga_expense", "销售及管理费用", 579.6, "sga_expense", U),
     ("RND", "rnd_expense", "研发费用", 71.6, "rnd_expense", U),
     ("OP", "operating_profit", "经营利润", 572.4, "operating_profit", U),
     ("PRETAX", "pretax_profit", "税前利润", 509.6, "pretax_profit", U),
     ("INT", "interest_income_expense_net", "利息净支出", 61.2, "interest_income_expense_net", U),
     ("TAX", "income_tax_expense", "所得税费用", 75.1, "income_tax_expense", U),
     ("NI", "net_profit_parent", "归母净利润", 446.1, "net_profit_parent", U),
     ("EPS", "eps_diluted", "稀释每股收益", 2.76, "eps_diluted", "USD_per_share"),
     ("CFO", "cfo", "经营活动现金流净额", 673.7, "cfo", U),
     ("CAPEX", "capex", "资本开支", 54.2, "capex", U),
     ("DA", "depreciation_amortization", "折旧与摊销", 91.2, "depreciation_amortization", U),
     ("SBC", "sbc", "股权激励费用", 23.6, "sbc", U),
     ("BB", "share_repurchase", "股份回购", 350.0, "share_repurchase", U),
     ("DIV", "dividends_paid", "现金分红", 130.8, "dividends_paid", U)]
for tag, metric, label, val, field, unit in Q:
    add(f"F-9M2026-{tag}", metric, label, val, unit, "9M2026", "9M", "2026-09-30", "2026-10-27", "SRC-10Q26Q3", field)
for tag, metric, label, val, field, unit in [("REV", "revenue", "营业收入", 976.4, "revenue", U),
                                            ("OP", "operating_profit", "经营利润", 195.9, "operating_profit", U),
                                            ("NI", "net_profit_parent", "归母净利润", 145.1, "net_profit_parent", U),
                                            ("EPS", "eps_diluted", "稀释每股收益", 0.91, "eps_diluted", "USD_per_share")]:
    add(f"F-Q3-2026-{tag}", metric, label, val, unit, "Q3 2026", "Q", "2026-09-30", "2026-10-27", "SRC-10Q26Q3", field)
add("F-Q3-2026-OPADJ", "operating_profit_adjusted", "Q3 2026 调整后经营利润", 242.0, U, "Q3 2026", "Q", "2026-09-30",
    "2026-10-27", "SRC-PR26Q3", "operating_profit_adjusted", notes="调整后经营利润率 24.8%，同比下降 8%")
add("F-Q3-2026-EPSADJ", "eps_adjusted", "Q3 2026 调整后每股收益", 1.18, "USD_per_share", "Q3 2026", "Q", "2026-09-30",
    "2026-10-27", "SRC-PR26Q3", "eps_adjusted")
add("F-FY2026-GUID-REV", "guidance_revenue_growth", "2026 年收入增速指引", -0.03, "ratio", "FY2026", "FY",
    "2026-12-31", "2026-10-27", "SRC-PR26Q3", "guidance", notes="全年销售同比下降约 3%（约 40.5 亿美元）")
add("F-FY2026-GUID-EPS", "guidance_eps", "2026 年 GAAP 每股收益指引", 3.76, "USD_per_share", "FY2026", "FY",
    "2026-12-31", "2026-10-27", "SRC-PR26Q3", "guidance")
add("F-FY2026-GUID-EPSADJ", "guidance_eps_adjusted", "2026 年调整后每股收益指引", 4.70, "USD_per_share", "FY2026",
    "FY", "2026-12-31", "2026-10-27", "SRC-PR26Q3", "guidance")
add("F-Q3-2026-POOL-ROS", "segment_ros", "Q3 2026 Pool 分部利润率", 0.246, "ratio", "Q3 2026", "Q", "2026-09-30",
    "2026-10-27", "SRC-PR26Q3", "revenue_growth_components", category="segment", notes="同比 −8.2 个百分点")
add("F-9M2026-POOL-ROS", "segment_ros", "9M2026 Pool 分部利润率", 0.278, "ratio", "9M2026", "9M", "2026-09-30",
    "2026-10-27", "SRC-10Q26Q3", "segment_operating_profit", category="segment", notes="同比 −6.1 个百分点（2025 年 33.9%）")
add("F-9M2026-POOL-MIX", "revenue_growth_components", "9M2026 Pool 销量增速", -0.255, "ratio", "9M2026", "9M",
    "2026-09-30", "2026-10-27", "SRC-10Q26Q3", "revenue_growth_components", category="segment",
    notes="量 −25.5%、价 +4.7%，合计 −20.6%；价格来自提价与结构")
add("F-9M2026-POOL-PRICE", "revenue_growth_components", "9M2026 Pool 价格增速", 0.047, "ratio", "9M2026", "9M",
    "2026-09-30", "2026-10-27", "SRC-10Q26Q3", "revenue_growth_components", category="segment",
    notes="与销量项同表")

BS = [("CASH", "cash_and_fvtpl", "现金及等价物", 74.0, "cash_and_fvtpl"),
      ("AR", "accounts_receivable", "应收账款", 500.6, "accounts_receivable"),
      ("INV", "inventory", "存货", 655.0, "inventory"),
      ("GW", "goodwill", "商誉", 3518.6, "goodwill"),
      ("INTANG", "intangible_assets", "无形资产", 1025.6, "intangible_assets"),
      ("ASSET", "total_assets", "总资产", 6665.0, "total_assets"),
      ("LIAB", "total_liabilities", "总负债", 2805.2, "total_liabilities"),
      ("EQ", "equity_parent", "归母净资产", 3859.8, "equity_parent"),
      ("DEBT", "interest_bearing_debt", "有息负债", 1484.1, "interest_bearing_debt")]
for tag, metric, label, val, field in BS:
    add(f"F-2026Q3-{tag}", metric, label, val, U, "2026Q3", "Q", "2026-09-30", "2026-10-27", "SRC-10Q26Q3", field,
        notes="2026-09-30 资产负债表，未含 Taco")
add("F-2026Q3-SHARES", "shares_outstanding", "总股本", 159.65, "million_shares", "2026Q3", "Q", "2026-10-16",
    "2026-10-27", "SRC-WIND-VAL", "shares_outstanding", notes="159,651,490 股（10-Q 封面）")

# Taco
add("F-TACO-PRICE", "acquisition_price", "Taco 收购对价", 1425.0, U, "2026-10-01", "point", "2026-10-01", "2026-10-27",
    "SRC-10Q26Q3", "acquisition_price", category="segment", notes="全现金，含常规调整；10-Q 附注 3")
add("F-TACO-SEG", "segment_revenue", "Taco 归属分部", None, U, "2026-10-01", "point", "2026-10-01", "2026-10-27",
    "SRC-10Q26Q3", "acquisition_price", status="not_applicable", category="segment",
    notes="归入 Water Solutions 分部（10-Q 附注 3 原文），不单列收入")
add("F-TACO-REV2026", "target_revenue", "Taco 2026E 收入", 560.0, U, "2026E", "FY", "2026-12-31", "2026-10-27",
    "SRC-Q3CALL", "target_revenue", category="target", status="reported",
    notes="电话会口径约 5.6 亿美元；交易材料另写约 5.4 亿美元，冲突见 C-TACO-REV")
add("F-TACO-EBITDA2026", "target_ebitda", "Taco 2026E EBITDA", 90.0, U, "2026E", "FY", "2026-12-31", "2026-10-27",
    "SRC-Q3CALL", "target_ebitda", category="target", status="reported", notes="约 16% 利润率；交易材料称调整后 EBITDA 利润率高于 20%")
add("F-TACO-REV2027", "target_revenue", "Taco 2027E 收入", 620.0, U, "2027E", "FY", "2026-10-27", "2026-10-27",
    "SRC-Q3CALL", "target_revenue", category="target", status="reported", notes="公司称超过 6.2 亿美元")
add("F-TACO-EBITDA2027", "target_ebitda", "Taco 2027E EBITDA", 105.0, U, "2027E", "FY", "2026-10-27", "2026-10-27",
    "SRC-Q3CALL", "target_ebitda", category="target", status="reported", notes="公司称超过 1.05 亿美元")
add("F-TACO-SYNERGY", "synergy", "Taco 年化成本协同目标", 30.0, U, "2029", "FY", "2026-07-27", "2026-07-27",
    "SRC-TACO-DECK", "synergy", category="target", notes="采购与规模效应，未来数年逐步到位")
add("F-TACO-TAXBENEFIT", "tax_benefit", "Taco 交易税盾估计", 165.0, U, "2026-10-01", "point", "2026-10-01",
    "2026-07-27", "SRC-TACO-DECK", "tax_benefit", category="target", notes="资产摊销税盾，用于计算倍数")
add("F-TACO-MULTIPLE", "ev_ebitda", "Taco 收购倍数（含税盾与协同）", 10.5, "x", "2026-10-01", "point", "2026-10-01",
    "2026-07-27", "SRC-TACO-DECK", "acquisition_price", category="target",
    notes="不含税盾与协同约 15.8x 2026E EBITDA")
add("F-TACO-ACCRETION", "eps_accretion", "Taco 对 2027 年调整后 EPS 增厚", 0.125, "USD_per_share", "2027E", "FY",
    "2026-07-27", "2026-07-27", "SRC-TACO-DECK", "eps_accretion", category="target", status="reported",
    notes="区间 0.10–0.15 美元，取中值")
add("F-TACO-LEVERAGE", "leverage_target", "交割时净杠杆", 2.4, "x", "2026-10-01", "point", "2026-10-01", "2026-07-27",
    "SRC-TACO-DECK", "leverage_target", category="target", notes="目标 24 个月内降到 1.5x 以下")
add("F-TERMLOAN", "interest_bearing_debt", "Taco 收购定期贷款", 1400.0, U, "2026-10-01", "point", "2026-10-01",
    "2026-10-27", "SRC-8K-CREDIT", "credit_facility", notes="Tranche 1 4 亿美元 2028-04-01 到期、Tranche 2 10 亿美元 2030-05-05 到期，交割日全额提取")
add("F-PF-DEBT", "interest_bearing_debt", "交割后有息债务（备考）", 2884.1, U, "2026Q4", "Q", "2026-10-01",
    "2026-10-27", "SRC-10Q26Q3", "interest_bearing_debt", status="calculated",
    calc={"formula": "2026-09-30 有息负债 1,484.1 + 交割日定期贷款 1,400.0",
          "input_fact_ids": ["F-2026Q3-DEBT", "F-TERMLOAN"]},
    category="calculated", notes="Tranche 1 4 亿美元（2028-04-01 到期）+ Tranche 2 10 亿美元（2030-05-05 到期）；现金 74.0 视为最低经营现金，不再加回")

# 行情与估值
add("F-MKT-PRICE", "close_price", "收盘价", 63.99, "USD_per_share", "2026-12-31", "point", "2026-12-31", "2026-12-31",
    "SRC-WIND-VAL", "close_price", category="market")
add("F-MKT-MCAP", "market_cap", "总市值", 10216.3, U, "2026-12-31", "point", "2026-12-31", "2026-12-31",
    "SRC-WIND-VAL", "market_cap", category="market", notes="159.65 百万股×63.99 美元")
add("F-MKT-PE", "pe_ttm", "市盈率（TTM）", 16.69, "x", "2026-12-31", "point", "2026-12-31", "2026-12-31",
    "SRC-WIND-VAL", "pe_ttm", category="market")
add("F-MKT-PB", "pb_mrq", "市净率", 2.65, "x", "2026-12-31", "point", "2026-12-31", "2026-12-31", "SRC-WIND-VAL",
    "pb_mrq", category="market")
add("F-MKT-DY", "dividend_yield", "股息率", 0.017, "ratio", "2026-12-31", "point", "2026-12-31", "2026-12-31",
    "SRC-WIND-VAL", "dividend_yield", category="market")
add("F-MKT-DPS", "dividend_per_share", "2026 年每股分红", 1.08, "USD_per_share", "FY2026", "FY", "2026-12-31",
    "2026-12-31", "SRC-WIND-VAL", "dividend_per_share", category="market", notes="连续第 50 年提高股息")
add("F-RF-10Y", "risk_free_rate", "美国 10 年期国债收益率", 0.0506, "ratio", "2026-12-30", "point", "2026-12-30",
    "2026-12-31", "SRC-FRED", "risk_free_rate", category="market")

IND = [
    ("POOLMKT-GLOBAL", "pool_market_size", "全球泳池设备市场规模", 17400.0, "EUR_million", "2025", "FY", "2025-12-31",
     "SRC-POOLMKT", "pool_market_size", "Fluidra 2025 年报口径"),
    ("POOLMKT-NA", "pool_market_size", "北美泳池设备市场规模", 9300.0, "EUR_million", "2025", "FY", "2025-12-31",
     "SRC-POOLMKT", "pool_market_size", "占全球约 53%"),
    ("POOLMKT-POOLS", "pool_installed_base", "美国住宅地下泳池存量", 5.4, "million_units", "2025", "FY", "2025-12-31",
     "SRC-POOLMKT", "pool_installed_base", "逾 540 万个"),
    ("POOLMKT-NEW25", "new_pool_starts", "美国新池开工（2025）", 58.0, "thousand_units", "2025", "FY", "2025-12-31",
     "SRC-POOLMKT", "new_pool_starts", "约为 25 年均值 10 万个的六成"),
    ("POOLMKT-NEW26", "new_pool_starts", "美国新池开工（2026E）", 56.5, "thousand_units", "2026", "FY", "2026-12-31",
     "SRC-POOLMKT", "new_pool_starts", "区间 5.5–5.8 万个"),
    ("POOLMKT-MIX", "poolcorp_mix", "泳池渠道维护/改造/新建占比", 0.64, "ratio", "2025", "FY", "2025-12-31",
     "SRC-POOLMKT", "poolcorp_mix", "维护修理 64%、改造升级 22%、新建 14%"),
    ("HAYW-INSTALLED", "installed_base_share", "Hayward 装机基础占销售额比重", 0.85, "ratio", "2026", "FY",
     "2026-11-04", "SRC-HAYW", "installed_base_share", "管理层称售后与替换占 85% 以上"),
]
for fid, metric, label, val, unit, per, pt, dt, src, field, note in IND:
    add("F-" + fid, metric, label, val, unit, per, pt, dt, dt, src, field, category="industry", notes=note)

add("F-FY2025-CUST", "customer_concentration", "单一客户占合并净销售额比重", 0.18, "ratio", "FY2025", "FY",
    "2025-12-31", "2026-02-24", "SRC-10K25", "customer_concentration", category="segment",
    notes="10-K 原文：Pool 分部一名客户 2025 年占合并净销售额约 18%，2024 年为 15%；未点名")
add("F-FY2025-GEO", "geographic_revenue", "美国以外收入占比", 0.30, "ratio", "FY2025", "FY", "2025-12-31",
    "2026-02-24", "SRC-10K25", "customer_concentration", category="segment", notes="10-K：美国以外约 30%")
add("F-FY2025-EMP", "employee_count", "员工人数", 9191, "persons", "2025-10-01", "point", "2025-10-01", "2026-03-20",
    "SRC-DEF14A", "employee_count", category="governance", notes="委托书薪酬比口径")

GOV = [("F-GOV-CEOCOMP", "ceo_compensation", "CEO 2025 年总薪酬", 11.374, "USD_million", "ceo_compensation"),
       ("F-GOV-PAYRATIO", "pay_ratio", "CEO 与员工薪酬中位数之比", 210.0, "x", "pay_ratio"),
       ("F-GOV-CEOSH", "officer_ownership", "CEO 持股数", 1472323, "shares", "officer_ownership"),
       ("F-GOV-DNO", "officer_ownership", "董事与高管合计持股比例", 0.0126, "ratio", "shareholder_ownership"),
       ("F-GOV-VANGUARD", "shareholder_ownership", "Vanguard 持股比例", 0.1232, "ratio", "shareholder_ownership"),
       ("F-GOV-BLACKROCK", "shareholder_ownership", "BlackRock 持股比例", 0.0923, "ratio", "shareholder_ownership"),
       ("F-GOV-STATEST", "shareholder_ownership", "State Street 持股比例", 0.0570, "ratio", "shareholder_ownership")]
for fid, metric, label, val, unit, field in GOV:
    add(fid, metric, label, val, unit, "FY2025", "FY", "2025-12-31", "2026-03-20", "SRC-DEF14A", field,
        category="governance", notes="登记日 2026-03-06")
add("F-GOV-NOCTRL", "controlling_shareholder", "控股股东", None, "ratio", "2026-03-06", "point", "2026-03-06",
    "2026-03-20", "SRC-DEF14A", "shareholder_ownership", status="not_applicable", category="governance",
    notes="无单一股东超过 20%，前三大均为指数基金，公司无控股股东与实际控制人；10-K 未披露控股股东")

PEER = [("XYL-REV", "peer_revenue", "Xylem 2025 年收入", 9035.0, U),
        ("XYL-OPM", "peer_margin", "Xylem 2025 年经营利润率", 0.1339, "ratio"),
        ("XYL-ROIC", "peer_roic", "Xylem 2025 年 ROIC", 0.0734, "ratio"),
        ("XYL-PE", "peer_pe", "Xylem 市盈率（TTM）", 34.97, "x"),
        ("HAYW-REV", "peer_revenue", "Hayward 2025 年收入", 1122.2, U),
        ("HAYW-GM", "peer_margin", "Hayward 2025 年毛利率", 0.48, "ratio"),
        ("HAYW-OPM", "peer_margin", "Hayward 2025 年经营利润率", 0.209, "ratio"),
        ("HAYW-ROIC", "peer_roic", "Hayward 2025 年 ROIC", 0.0614, "ratio"),
        ("HAYW-PE", "peer_pe", "Hayward 市盈率（TTM）", 24.3, "x"),
        ("FDR-GUID", "peer_guidance", "Fluidra 2026 年收入指引增速", 0.045, "ratio"),
        ("FDR-MARGIN", "peer_margin", "Fluidra 2026 年调整后 EBITDA 利润率指引", 0.234, "ratio")]
for fid, metric, label, val, unit in PEER:
    src = "SRC-FLUIDRA" if fid.startswith("FDR") else "SRC-WIND-PEER"
    add("F-" + fid, metric, label, val, unit, "FY2025", "FY", "2025-12-31", "2026-12-31", src, metric,
        category="industry", notes="同业对比，口径见来源")

EST = [("2026-REV", "revenue_estimate", "2026E 营业收入", 4036.7, U, "2026E"),
       ("2026-NI", "net_profit_estimate", "2026E 净利润", 612.7, U, "2026E"),
       ("2026-EPS", "eps_estimate", "2026E 每股收益", 3.84, "USD_per_share", "2026E"),
       ("2027-REV", "revenue_estimate", "2027E 营业收入", 4721.1, U, "2027E"),
       ("2027-NI", "net_profit_estimate", "2027E 净利润", 776.1, U, "2027E"),
       ("2027-EPS", "eps_estimate", "2027E 每股收益", 4.86, "USD_per_share", "2027E"),
       ("2028-REV", "revenue_estimate", "2028E 营业收入", 4902.4, U, "2028E"),
       ("2028-NI", "net_profit_estimate", "2028E 净利润", 869.7, U, "2028E"),
       ("2028-EPS", "eps_estimate", "2028E 每股收益", 5.45, "USD_per_share", "2028E")]
for fid, metric, label, val, unit, per in EST:
    add("F-EST-" + fid, metric, label, val, unit, per, "FY", "2026-12-31",
        "2026-12-31", "SRC-WIND-EST", metric, category="forecast", status="reported",
        notes="13 家机构一致预期；2027 年起含 Taco 并表")
add("F-EST-TARGET", "target_price", "机构目标价", 76.56, "USD_per_share", "2026-12-31", "point", "2026-12-31",
    "2026-12-31", "SRC-WIND-EST", "target_price", category="forecast", status="reported", notes="13 家均值或中值")

# 增减持：Form 4 逐笔（仅代码 S）
ROWS = [
    ("2021-05-10", "JACKO JOHN H", "executive", 10066, 69.522),
    ("2021-05-10", "JACKO JOHN H", "executive", 9159, 69.5934),
    ("2021-05-10", "JACKO JOHN H", "executive", 11754, 69.4396),
    ("2021-12-01", "GLENN T MICHAEL", "director", 6307, 74.80),
    ("2022-08-22", "Rolchigo Philip M.", "executive", 2531, 47.8956),
    ("2022-12-01", "GLENN T MICHAEL", "director", 3947, 46.75),
    ("2022-12-15", "BRYAN GLYNIS", "director", 3947, 45.14),
    ("2023-08-07", "Stauch John L", "executive", 32596, 71.4216),
    ("2023-11-06", "Rolchigo Philip M.", "executive", 4000, 60.7678),
    ("2023-12-01", "GLENN T MICHAEL", "director", 2260, 64.40),
    ("2023-12-13", "JONES DAVID A /WI", "director", 2260, 67.85),
    ("2023-12-14", "Rolchigo Philip M.", "executive", 2427, 72.00),
    ("2024-05-22", "Pedretti Jerome O", "executive", 23991, 84.4325),
    ("2024-05-22", "Pedretti Jerome O", "executive", 756, 84.8914),
    ("2024-07-30", "JONES DAVID A /WI", "director", 2004, 88.44),
    ("2024-07-31", "JONES DAVID A /WI", "director", 2004, 89.00),
    ("2024-11-01", "Rolchigo Philip M.", "executive", 3588, 99.67),
    ("2024-12-02", "GLENN T MICHAEL", "director", 4008, 109.14),
    ("2025-02-14", "Pilla Stephen J", "executive", 7200, 98.14),
    ("2025-04-28", "JONES DAVID A /WI", "director", 6558, 89.9401),
    ("2025-11-14", "Fishman Robert P", "executive", 1937, 105.5177),
    ("2025-11-14", "Fishman Robert P", "executive", 321, 105.5177),
    ("2025-11-14", "Fishman Robert P", "executive", 1431, 105.4117),
    ("2025-11-14", "Fishman Robert P", "executive", 1491, 105.3670),
    ("2025-11-14", "Fishman Robert P", "executive", 425, 105.3068),
    ("2025-11-14", "Fishman Robert P", "executive", 476, 105.3068),
    ("2025-11-14", "Fishman Robert P", "executive", 1086, 105.3670),
    ("2025-11-14", "Fishman Robert P", "executive", 619, 105.4117),
    ("2025-12-01", "GLENN T MICHAEL", "director", 6558, 104.33),
    ("2026-02-11", "Speetzen Michael T", "director", 7000, 99.9922),
    ("2026-02-25", "Rolchigo Philip M.", "executive", 6493, 103.22),
    ("2026-12-01", "GLENN T MICHAEL", "director", 5244, 71.18),
]
insider = []
for idx, (date, person, role, shares, price) in enumerate(ROWS, 1):
    insider.append({
        "id": f"INS-{idx:03d}", "person": person, "role": role, "action": "decrease", "status": "executed",
        "nature": "active", "shares": int(shares), "price": price, "executed_at": date, "disclosed_at": date,
        "source_ids": ["SRC-FORM4"], "value_usd_million": round(shares * price / 1e6, 2),
        "notes": "Form 4 交易代码 S，公开市场卖出；不含代码 A/M/F 的授予、行权与代扣税",
    })

products = [
    {"id": "P-POOL", "name": "泳池设备与售后替换件（水泵、过滤器、加热器、盐氯机、灯具、清洗机器人）", "type": "product",
     "status": "confirmed", "evidence_period": "FY2025",
     "use": "住宅与商用泳池的水循环、过滤、加热、消毒、照明与清洁；既有泳池的替换与改造占多数，新池建设是小部分",
     "charging_model": "通过泳池专业分销渠道与零售按整机与配件销售，售后替换件复购；FY2025 收入 15.588 亿美元、占 37.3%、分部利润率 33.8%",
     "revenue_contribution": 0.373, "source_ids": ["SRC-10K25", "SRC-10Q26Q3"],
     "notes": "9M2026 收入 9.252 亿美元（−20.6%），分部利润率降到 27.8%"},
    {"id": "P-WATER", "name": "商用与家用净水、过滤与软水系统（Everpure 等）", "type": "product",
     "status": "confirmed", "evidence_period": "FY2025",
     "use": "餐饮与便利店饮品用水、商用冰机与咖啡设备过滤、家庭全屋软水与过滤；滤芯为耗材型复购",
     "charging_model": "设备一次性销售＋滤芯耗材按年更换，部分商用客户签服务合同；FY2025 收入 16.145 亿美元、占 38.7%、分部利润率 24.2%",
     "revenue_contribution": 0.387, "source_ids": ["SRC-10K25", "SRC-10Q26Q3"],
     "notes": "9M2026 收入 12.349 亿美元（−1.5%）、分部利润 3.472 亿（+13.2%），是最稳的一段"},
    {"id": "P-FLOW", "name": "工业、市政与消防泵阀（Aurora、Fairbanks Morse 等）", "type": "product",
     "status": "confirmed", "evidence_period": "FY2025",
     "use": "市政供水与污水输送、工业流程、消防泵组与井用泵；项目型订单，含 Hydra-Stop 不停水接管设备",
     "charging_model": "按项目与设备销售，含备件与服务；FY2025 收入 10.012 亿美元、占 24.0%、分部利润率 22.5%",
     "revenue_contribution": 0.240, "source_ids": ["SRC-10K25", "SRC-10Q26Q3"],
     "notes": "9M2026 收入 7.843 亿美元（+6.7%）、分部利润 1.998 亿（+21.3%），Hydra-Stop 与价格贡献"},
    {"id": "P-TACO", "name": "Taco 水力平衡、循环泵与换热机组", "type": "product",
     "status": "confirmed", "evidence_period": "2026-10-01 起",
     "use": "商业楼宇暖通水系统与数据中心液冷回路的循环、增压、水力平衡与换热",
     "charging_model": "通过暖通批发与工程渠道销售设备与配件，售后与替换件占比高；2027 年预计收入超 6.2 亿美元、EBITDA 超 1.05 亿美元",
     "revenue_contribution": None, "source_ids": ["SRC-10Q26Q3", "SRC-TACO-DECK", "SRC-Q3CALL"],
     "notes": "2026-10-01 交割，并入 Water Solutions 分部；并表后约占合并收入 13%"},
    {"id": "P-AFTERMARKET", "name": "售后替换件、滤芯与保修服务", "type": "service",
     "status": "confirmed", "evidence_period": "FY2025",
     "use": "装机基础（泳池、净水、泵阀）的年度维护、滤芯与密封件更换、保修与现场服务",
     "charging_model": "按件与按次收费，毛利率高于整机；10-K 称 Pool 分部多数收入来自售后与替换，未单独披露占比",
     "revenue_contribution": None, "source_ids": ["SRC-10K25", "SRC-HAYW"],
     "notes": "同业 Hayward 称装机基础贡献 85% 以上销售，是本行业售后属性的外部佐证"},
]

relationships = [
    {"id": "REL-POOLCORP", "subject": "Pentair plc", "counterparty": "Pool Corporation（POOL，北美最大泳池产品分销商）",
     "relation": "customer", "evidence_period": "FY2025", "status": "inferred", "source_ids": ["SRC-10K25", "SRC-POOLMKT"],
     "notes": "10-K 明确「Pool 分部一名客户占 2025 年合并净销售额约 18%（2024 年 15%）」但未点名；结合渠道结构判断为 POOLCORP，故标为推断而非确认"},
    {"id": "REL-DIST", "subject": "Pentair plc", "counterparty": "泳池专业分销与暖通批发渠道（POOLCORP 之外的区域分销商）",
     "relation": "channel", "evidence_period": "FY2025", "status": "inferred", "source_ids": ["SRC-10K25", "SRC-POOLMKT"],
     "notes": "10-K 说明 Pool 客户为批发与零售分销商、终端为服务商与业主；渠道库存是公司季度销售波动的直接来源"},
]

assumptions = [
    {"id": "A-WACC", "label": "基准折现率（WACC）", "name": "基准折现率", "scenario": "base", "value": 0.090, "unit": "ratio",
     "basis": "美国 10 年期国债 5.06% 作机会成本下限，加约 5.2 个点股权风险溢价；债务权重约 22%、税后债务成本约 4.4%",
     "rationale": "机会成本下限取美国 10 年期国债 5.06%，加约 5.2 个点股权风险溢价得股权成本 10.3%；按交割后市值权重债务约 22%、税后债务成本约 4.4%，得 8.9%~9.0%，取 9.0%",
     "source_ids": ["SRC-FRED", "SRC-WIND-VAL"], "confidence": "medium"},
    {"id": "A-WACC-RANGE", "label": "折现率区间", "name": "乐观情景折现率", "scenario": "bull", "value": 0.084, "unit": "ratio",
     "basis": "β 降到 0.95、杠杆快速回落，股权成本降到 9.6%，WACC 8.4%",
     "rationale": "乐观 8.4%（β 降到 0.95 且杠杆快速回落）、悲观 9.9%（β 升到 1.2、并购整合溢价未消）",
     "source_ids": ["SRC-TACO-DECK"], "confidence": "low"},
    {"id": "A-TACO-MARGIN", "label": "Taco 经营利润率（扣折旧摊销后）", "name": "Taco 并表利润率", "scenario": "base", "value": 0.127, "unit": "ratio",
     "basis": "2027E EBITDA 1.05 亿美元占收入 17%，按设备类资产折旧摊销约占收入 4 个百分点折算",
     "rationale": "2027E EBITDA 1.05 亿美元占收入 17%，按设备类资产折旧摊销约占收入 4 个百分点折算为 12.7%；协同到位后 2029 年升到 15%",
     "source_ids": ["SRC-Q3CALL", "SRC-TACO-DECK"], "confidence": "medium"},
    {"id": "A-POOL", "label": "Pool 分部 2027 年收入增速", "name": "Pool 分部增速", "scenario": "base", "value": -0.02, "unit": "ratio",
     "basis": "渠道库存重置在 2026 年完成，2027 年新池开工停在 5.5–5.8 万个、售后替换支撑价格上行",
     "rationale": "渠道库存重置在 2026 年完成，2027 年新池开工停在 5.5–5.8 万个、售后替换支撑价格 +3%~4%，量持平略降；给 −2%",
     "source_ids": ["SRC-POOLMKT", "SRC-HAYW"], "confidence": "low"},
    {"id": "A-TAX", "label": "现金税率", "name": "现金税率", "scenario": "base", "value": 0.155, "unit": "ratio",
     "basis": "2025 年有效税率 14.1%，爱尔兰与瑞士税基叠加全球最低税 15% 下限",
     "rationale": "2025 年有效税率 14.1%，爱尔兰与瑞士税基叠加全球最低税 15% 下限，取 15.5%",
     "source_ids": ["SRC-10K25"], "confidence": "medium"},
    {"id": "A-TERMINAL", "label": "永续增长率", "name": "永续增长率", "scenario": "base", "value": 0.025, "unit": "ratio",
     "basis": "跟随住宅存量与名义 GDP，取 2.5%；稳态增量回报 12%，再投资率约 21%",
     "rationale": "泳池与水务设备长期跟随住宅存量与名义 GDP，取 2.5%；永续期增量回报 12% 高于资本成本，再投资率 20.8%",
     "source_ids": ["SRC-POOLMKT"], "confidence": "low"},
    {"id": "A-MARGIN", "label": "要求安全边际", "name": "要求安全边际", "scenario": "base", "value": 0.30, "unit": "ratio",
     "basis": "净杠杆约 2.4 倍、Pool 需求周期与并购整合三重不确定性",
     "rationale": "交割后净杠杆约 2.4 倍、Pool 需求周期与并购整合三重不确定性，维持 30% 折价要求",
     "source_ids": ["SRC-TACO-DECK"], "confidence": "medium"},
]

conflicts = [
    {"id": "C-TACO-REV", "topic": "Taco 2026 年收入与利润率", "status": "open", "resolution_status": "unresolved",
     "description": "三季度电话会与管理层称 2026 年销售约 5.6 亿美元、EBITDA 约 0.9 亿美元（16%）；7 月交易材料写「约 5.4 亿美元收入、调整后 EBITDA 利润率高于 20%」。两者相差 3.7% 且利润率口径差 4 个百分点，可能是 2026 年实际数上调或 EBITDA 定义不同",
     "source_ids": ["SRC-Q3CALL", "SRC-TACO-DECK"],
     "resolution": "建模采用电话会口径（5.6 亿收入、16% EBITDA），协同后升到 19%；报告披露这一冲突，不把 20% 以上利润率当作已确认事实"},
    {"id": "C-POOLSHARE", "topic": "Pool 渠道下滑的归因", "status": "open", "resolution_status": "unresolved",
     "description": "公司称 Q3 Pool 下滑 18% 源于与主要渠道伙伴完成库存重置；同期 Hayward 称 Q3 渠道销售增长、库存已回归正常并提升份额。两者对同一渠道的描述不一致",
     "source_ids": ["SRC-PR26Q3", "SRC-HAYW"],
     "resolution": "按公司口径建模，但把「份额流失」写进判断台账与悲观情景触发条件，要求 2027 年 Pool 收入增速转正来证伪"},
    {"id": "C-EPS", "topic": "2026 年 EPS 口径", "status": "resolved", "resolution_status": "resolved",
     "description": "公司指引 GAAP 3.76 美元、调整后 4.70 美元；Wind 一致预期 3.84 美元（更接近 GAAP 但略高）",
     "source_ids": ["SRC-PR26Q3", "SRC-WIND-EST"],
     "resolution": "以公司指引 GAAP 口径为基准，预期差 2% 记入预测误差，不用调整后口径冒充实际"},
    {"id": "C-SEGMENT", "topic": "分部口径变更", "status": "resolved", "resolution_status": "resolved",
     "description": "2026 年起把住宅与灌溉水处理业务从 Flow 划入 Water Solutions，FY2025 数据已重述；旧分部数据不可直接比较",
     "source_ids": ["SRC-10K25"],
     "resolution": "统一采用 2026 年重述口径，旧口径只作定性参考"},
    {"id": "C-2027REV", "topic": "2027 年收入增速与一致预期的差异", "status": "resolved", "resolution_status": "resolved",
     "description": "一致预期 2027 年收入 +17.0%，远高于 2026 年 −3%，差异来自 Taco 并表而非内生增长",
     "source_ids": ["SRC-WIND-EST", "SRC-TACO-DECK"],
     "resolution": "拆分内生 +2.0% 与并表 6.2 亿美元分别建模，避免把并表当成增长"},
]

inst = [{"id": "INST-PNR-2026", "institution": "Wind 一致预期（13 家机构）", "source_ids": ["SRC-WIND-EST"],
        "locator": "stock_get_company_earnings_estimate / PNR.N", "published_at": "2026-12-31",
        "estimate_as_of": "2026-12-31", "period": "FY2026-FY2028", "period_type": "FY", "kind": "aggregate",
        "metric": "revenue", "value": 4721.1, "currency": "USD", "unit": U, "sample_count": 13,
        "aggregation": "consensus", "sample_window": "2026-11-01 至 2026-12-31",
        "calculation": None,
        "notes": "2026E 收入 4,036.7、净利 612.7、EPS 3.84；2027E 4,721.1 / 776.1 / 4.86；2028E 4,902.4 / 869.7 / 5.45；目标价 76.56 美元"}]

judgments = [
    {"id": "J-POOL", "claim": "若 Pool 2027 年收入再降 8%、利润率再丢 3 个百分点，基准权益价值下降约两成",
     "basis": "9M2026 Pool 收入 −20.6%（量 −25.5%、价 +4.7%）、分部利润率从 33.9% 降到 27.8%；Hayward 同期称渠道库存正常且份额提升，说明份额可能真的丢了，而不仅是渠道去库存",
     "fact_ids": ["F-9M2026-SEG-POOL-REV", "F-9M2026-POOL-MIX", "F-9M2026-POOL-ROS", "F-FY2025-CUST"],
     "period_end": "2027-12-31", "review_on": "2028-02-28", "watch": "revenue", "breach": "below", "threshold": 4300,
     "action": "把 2027 年销量增速下调到 −8%、利润率增量再减 3 个百分点，重算权益价值",
     "changes": {"volume_growth": [-0.033, 0.015, 0.02, 0.02, 0.02], "margin_change": [-0.020, 0.005, 0.005, 0.003, 0.002]}},
    {"id": "J-TACO", "claim": "若 Taco 2027 年收入只到 5.5 亿美元、EBITDA 利润率 13%，2027 年 EPS 增厚归零",
     "basis": "对价 14.25 亿美元对应 2026E EBITDA 90 的 15.8 倍（含税盾与协同约 10.5 倍）；单体现金回报 4.4%、税前协同全兑现也只有 8–9%，低于 9% 的资本成本，任何不及预期都会放大摊薄",
     "fact_ids": ["F-TACO-PRICE", "F-TACO-EBITDA2026", "F-TACO-MULTIPLE", "F-TACO-SYNERGY"],
     "period_end": "2027-12-31", "review_on": "2028-02-28", "watch": "revenue", "breach": "below", "threshold": 4500,
     "action": "把 2027 年销量增速下调到 +12%、利润率增量再减 2 个百分点",
     "changes": {"volume_growth": [0.113, 0.03, 0.028, 0.026, 0.024], "margin_change": [-0.017, 0.004, 0.004, 0.002, 0.001]}},
    {"id": "J-LEVER", "claim": "若自由现金流只恢复到 7 亿美元、净杠杆停在 2 倍以上，融资成本上行会吃掉 2028 年后的利润率改善",
     "basis": "交割后备考有息债务 28.84 亿美元，定期贷款利率约 5.25%，年利息约 1.4 亿美元；9M2026 经营现金流 6.74 亿、资本开支仅 0.54 亿，自由现金流对收入敏感",
     "fact_ids": ["F-PF-DEBT", "F-9M2026-CFO", "F-TACO-LEVERAGE"],
     "period_end": "2028-12-31", "review_on": "2029-02-28", "watch": "cash_flow", "breach": "below", "threshold": 750,
     "action": "把 2028 年起利润率增量下调到 0.002 并重算",
     "changes": {"margin_change": [-0.004, 0.004, 0.004, 0.002, 0.001]}},
]

operating_model = {
    "version": 1,
    "regulated": False,
    "revenue_id": "F-FY2025-REV",
    "profit_id": "F-FY2025-OP",
    "timing_basis": "12 月 31 日财年。基期 FY2025（收入 41.76 亿美元、调整后经营利润 10.535 亿美元，利润率 25.2%）；FY2026 已结束但年报未披露，用 roll_forward 把收入与利润率推到 2026-12-31（公司指引销售 −3%、调整后 EPS 4.70 美元），2027–2031 为完整预测年，首期折现 0.997 年（2027-01-02 至 2027-12-31）。",
    "bridge_basis": "只扣减交割后备考有息债务 28.84 亿美元（9/30 的 14.84 亿 + 交割日定期贷款 14 亿），不加回现金 0.74 亿美元——那是交割后的最低经营现金，不属非经营资产；营运资本变化已计入现金流，不重复调整。",
    "bridge": [
        {"fact_id": "F-2026Q3-DEBT", "name": "2026-09-30 有息负债", "kind": "debt",
         "basis": "循环额度 2.01 亿 + 定期贷款 5.00 亿 + 2029 与 2032 票据各 4.00 亿，扣发行成本 0.17 亿"},
        {"fact_id": "F-TERMLOAN", "name": "交割日新增定期贷款", "kind": "debt",
         "basis": "为 Taco 对价提取的 14 亿美元定期贷款，2026-10-01 全额提取"},
    ],
    "judgments": judgments,
}

BASE_F = [("2027-12-31", 0.173, 0.009), ("2028-12-31", 0.032, 0.008), ("2029-12-31", 0.030, 0.006),
          ("2030-12-31", 0.029, 0.003), ("2031-12-31", 0.028, 0.002)]
BEAR_F = [("2027-12-31", 0.101, -0.002), ("2028-12-31", 0.015, 0.005), ("2029-12-31", 0.015, 0.005),
          ("2030-12-31", 0.015, 0.002), ("2031-12-31", 0.015, 0.002)]
BULL_F = [("2027-12-31", 0.198, 0.021), ("2028-12-31", 0.050, 0.008), ("2029-12-31", 0.048, 0.006),
          ("2030-12-31", 0.040, 0.004), ("2031-12-31", 0.038, 0.003)]


def drivers(vol, margin, first=False):
    return {"volume_growth": vol, "price_growth": 0.0, "margin_change": margin,
            "da_rate": 0.028, "capex_rate": 0.0165, "wc_rate": 0.08, "tax_rate": 0.155}


def scen(basis, rate, prob, g, inc, roll_g, roll_m, rows, first_years=0.997):
    fc = []
    for i, (pe, vol, mg) in enumerate(rows):
        fc.append({"period_end": pe, "years": round(first_years + i, 3), "drivers": drivers(vol, mg)})
    return {"basis": basis, "discount_rate": rate, "probability": prob,
            "terminal": {"type": "perpetuity", "growth_rate": g, "incremental_return": inc,
                         "basis": f"永续增速 {g:.1%}、稳态增量回报 {inc:.0%}，再投资率 {g/inc:.1%}"},
            "roll_forward": {"period_end": "2026-12-31", "revenue_growth": roll_g, "margin_change": roll_m,
                             "basis": "FY2026 收入 = FY2025 41.76 亿美元 ×（1+增速）；利润率自 25.2% 起调整"},
            "forecast": fc}


valuation = {
    "ticker": "PNR", "exchange": "NYSE", "security_class": "Ordinary Shares（爱尔兰注册普通股，美元计价）",
    "currency": "USD", "unit": U, "as_of_date": "2027-01-02", "method": "fcff", "benchmark_scenario": "base",
    "required_discount": 0.30,
    "margin_basis": "以基准情景权益价值为锚要求 30% 折价：交割后备考有息债务 28.84 亿美元、净杠杆约 2.4 倍；Pool 分部贡献 2025 年分部利润的 46%，2026 年销量 −25.5% 说明这块利润并不稳固；商誉 35.18 亿美元占净资产 91%，Taco 再添商誉后减值风险上升。",
    "benchmark_note": "基准情景为 Taco 并表后的备考实体，2027 年起含 6.2 亿美元并表收入",
    "scenarios": {
        "bear": scen("悲观情景：Pool 2027 年收入再降 8%、渠道份额继续流失；Taco 只做到 5.5 亿美元收入、EBITDA 利润率 13%；收入 2027 年 +10.1% 后停在 1.5%，经营利润率从 22.0% 缓慢回到 22.7%，永续增速 1.5%、增量回报 8.5% 仅略高于资金成本",
                    0.099, 0.35, 0.015, 0.085, -0.035, -0.0113, BEAR_F),
        "base": scen("基准情景：2027 年收入 +17.3%（内生 +2.0% 与 Taco 并表 6.2 亿美元），之后 3.2%/3.0%/2.9%/2.8%；Taco 摊薄使利润率从 24.3% 降到 23.0%，协同与 80/20 生产力把利润率推到 2031 年 25.4%；永续增速 2.5%、增量回报 12%",
                    0.090, 0.45, 0.025, 0.12, -0.030, -0.0064, BASE_F),
        "bull": scen("乐观情景：Pool 渠道重置结束、2027 年收入回到 +4% 内生，Taco 做到 6.4 亿美元且协同提前兑现；2027 年收入 +19.8%，利润率 2027 年 24.4% 后升到 2031 年 27.4%，永续增速 3.0%、增量回报 14%",
                    0.084, 0.20, 0.030, 0.14, -0.025, -0.0013, BULL_F),
    },
}

pack = {
    "version": 1,
    "schema_version": "1.0.0",
    "research": {
        "company_name": "Pentair plc", "ticker": "PNR", "exchange": "NYSE",
        "security_class": "Ordinary Shares（爱尔兰注册普通股，美元计价）", "currency": "USD", "unit": "million",
        "accounting_standard": "US GAAP", "as_of_date": "2027-01-02", "financials_through": "2026-09-30",
        "market_data_as_of": "2026-12-31T16:00:00-05:00", "delivery_mode": "complete", "fiscal_year_end": "12-31",
        "sector": "水处理与泳池设备（工业）", "country": "IE/US", "website": "https://www.pentair.com",
        "description": "全球水处理与泳池设备商，三段业务：Flow（工业与市政泵阀）、Water Solutions（商用与家用净水过滤）、Pool（泳池设备与售后）。2025 年收入 41.76 亿美元、调整后经营利润 10.535 亿美元；2026-10-01 以 14.25 亿美元现金收购 Taco，切入商业暖通与数据中心液冷回路。",
    },
    "sources": SRC,
    "facts": facts,
    "products": products,
    "relationships": relationships,
    "insider_transactions": insider,
    "insider_coverage": {
        "status": "complete", "start_date": "2021-01-01", "end_date": "2027-01-02", "source_ids": ["SRC-FORM4"],
        "no_records_statement": None,
        "limitation": "覆盖 SEC Form 4：EDGAR 公司申报列表 2021-01-01 至 2026-12-31 共 251 份，全部 XML 解析成功，得 493 条非衍生品明细；不含 10b5-1 计划的事前授权文件、未申报的境外员工持股计划与继承过户。",
        "notes": "代码分布 F 240、A 157、M 56、S 32、G 8；主动交易只有 32 笔代码 S 卖出，合计约 1,394 万美元、涉及 10 位申报人，全期未出现代码 P（公开市场买入），衍生品表亦无买入。",
    },
    "assumptions": assumptions,
    "conflicts": conflicts,
    "institution_forecasts": inst,
    "quote": {"id": "Q-20261231", "ticker": "PNR", "exchange": "NYSE",
              "security_class": "Ordinary Shares（爱尔兰注册普通股，美元计价）", "currency": "USD",
              "price": 63.99, "market_cap": 10216300000.0, "as_of": "2026-12-31T16:00:00-05:00",
              "source_ids": ["SRC-WIND-VAL"], "notes": "纽交所 2026-12-31 收盘 63.99 美元；总市值 102.16 亿美元（159.65 百万股）"},
    "operating_model": operating_model,
    "valuation": valuation,
    "price_assessment": {
        "verdict": "unattractive",
        "reason": "现价 102.16 亿美元总市值对应 2026 年调整后 EPS 21.8 倍、2027 年一致预期 13.2 倍，市场已按「Pool 渠道重置结束 + Taco 协同全额兑现」定价；基准情景权益价值低于现价，需要 30% 折价后的观察市值才形成安全边际。主要反方风险：若 2027 年 Pool 收入转正、Taco 协同提前到位且数据中心液冷订单放量，基准利润率可能仍偏保守；此外公司连续 50 年增股息、自由现金流稳定，估值下限有支撑。",
    },
}

OUT.write_text(json.dumps(pack, ensure_ascii=False, indent=1), encoding="utf-8")
print("facts", len(facts), "insiders", len(insider), "products", len(products), "rel", len(relationships))
