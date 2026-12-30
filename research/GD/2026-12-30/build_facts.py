#!/usr/bin/env python3
"""生成 General Dynamics（GD）事实包 facts.json（金额单位：百万美元）。"""
import json

AS_OF = "2026-12-30"
PRICE = 380.47
TOTAL_SHARES = 270223709
FACTS, SOURCES = [], []
MODEL = json.load(open("model_out.json"))


def add(fid, metric, label, value, unit, period, *, period_type="FY", data_date=None,
        source_ids=("SRC-XBRL",), source_field=None, status="reported", formula=None,
        inputs=None, disclosed=None, notes="", category="financial", confidence="high"):
    f = {"id": fid, "category": category, "metric": metric, "label": label, "value": value,
         "unit": unit, "period": period, "period_type": period_type, "data_date": data_date,
         "disclosed_at": disclosed, "source_ids": list(source_ids), "source_field": source_field,
         "status": status, "calculation": None, "restated": False, "confidence": confidence,
         "notes": notes}
    if status == "calculated":
        f["calculation"] = {"formula": formula, "input_fact_ids": list(inputs)}
    FACTS.append(f)
    return fid


def src(**kw):
    SOURCES.append(kw)


# ------------------------------------------------------------------ 来源
src(id="SRC-FIN", type="financial_skill", name="同花顺美股财报数据库（豆包金融数据查询）",
    title="通用动力（GD）年报历史数据：收入、净利、资产负债、经营现金流与资本开支",
    url="https://aka.doubaocdn.com/l/VIFwebxRSy", queried_at="2026-12-30T17:40:00+08:00",
    published_at=None, period="FY2021—FY2025",
    locator="财报历史数据表：20251231、20241231、20231231、20221231、20211231 五期年报",
    coverage=["revenue", "net_profit_parent", "total_assets", "total_liabilities",
              "equity_parent", "cfo", "cfi", "cff", "capex", "gross_margin"],
    notes="2025 年收入 525.50 亿、归母净利 42.10 亿、经营现金流 51.10 亿、资本开支 11.61 亿、总资产 572.49 亿、负债 316.27 亿、权益 256.22 亿；2024 年经营现金流接口为 41.06 亿、XBRL 为 41.12 亿，差异在四舍五入范围内，正文用 XBRL。毛利率接口仅返回 2024 年 15.43%，与国防合同成本口径不可比，正文不采用。")
src(id="SRC-XBRL", type="regulator", name="SEC XBRL companyfacts",
    title="General Dynamics Corporation（CIK 0000040533）companyfacts 全量标签",
    url="https://data.sec.gov/api/xbrl/companyfacts/CIK0000040533.json",
    queried_at="2026-12-30T17:35:00+08:00", published_at=None, period="FY2020—FY2025",
    locator="us-gaap：Revenues、OperatingIncomeLoss、NetIncomeLoss、EarningsPerShareDiluted、NetCashProvidedByUsedInOperatingActivities/InvestingActivities/FinancingActivities、PaymentsToAcquirePropertyPlantAndEquipment、PaymentsOfDividends、PaymentsForRepurchaseOfCommonStock、LongTermDebt、CashAndCashEquivalentsAtCarryingValue、StockholdersEquity、WeightedAverageNumberOfDilutedSharesOutstanding、ShareBasedCompensation、IncomeLossFromContinuingOperationsBeforeIncomeTaxes…、IncomeTaxExpenseBenefit",
    coverage=["revenue", "operating_profit", "net_profit_parent", "eps_diluted", "cfo", "cfi", "cff",
              "capex", "dividends_paid", "share_repurchase", "long_term_debt", "cash",
              "diluted_shares", "pretax_profit", "income_tax_expense", "share_based_comp"],
    notes="取 10-K 年度口径；总资产、总负债、股东权益与同花顺一致。")
src(id="SRC-10K", type="company_filing", name="General Dynamics 2025 年 Form 10-K",
    title="General Dynamics Corporation 2025 Annual Report on Form 10-K",
    url="https://www.sec.gov/Archives/edgar/data/40533/000004053326000006/gd-20251231.htm",
    queried_at="2026-12-30T17:36:00+08:00", published_at="2026-01-30", period="FY2025",
    locator="Item 1 Business、Item 7 MD&A、Consolidated Balance Sheet、Note K 债务、分部附注、backlog 章节、非 GAAP 的 ROIC 表",
    coverage=["segment_revenue", "segment_operating_earnings", "backlog", "goodwill",
              "customer_advances", "depreciation_amortization", "interest_expense",
              "company_reported_roic", "product_revenue"],
    notes="2025 年末在手订单 1,180 亿美元、总估计合同价值 1,789 亿；公司自算 ROIC 2025 年 14.2%、2024 年 13.2%。")
src(id="SRC-10Q", type="company_filing", name="General Dynamics 2026Q3 Form 10-Q",
    title="General Dynamics Corporation 2026 年第三季度（截至 2026-10-04）Form 10-Q",
    url="https://www.sec.gov/Archives/edgar/data/40533/000004053326000038/gd-20261004.htm",
    queried_at="2026-12-30T17:37:00+08:00", published_at="2026-10-30", period="9M2026",
    locator="Consolidated Statement of Earnings / Balance Sheet / Cash Flows、MD&A 分部与 backlog 表、Note J 承诺与或有事项、2026 全年展望",
    coverage=["revenue", "net_profit_parent", "operating_profit", "eps_diluted", "cfo", "capex",
              "dividends_paid", "total_assets", "total_liabilities", "equity_parent", "debt",
              "cash", "backlog", "guidance", "segment_revenue", "segment_operating_earnings",
              "goodwill", "customer_advances", "legal_proceedings", "product_revenue"],
    notes="总在手订单 2,203.39 亿美元（已拨款 1,117.96 亿、未拨款 1,085.43 亿），潜在合同价值 503.30 亿，总估计合同价值 2,706.69 亿美元；披露 SEC 与司法部对 Electric Boat 潜艇合同会计的调查。")
src(id="SRC-DEF14A", type="company_filing", name="General Dynamics 2026 年委托书（DEF 14A）",
    title="General Dynamics Corporation 2026 Proxy Statement",
    url="https://www.sec.gov/Archives/edgar/data/40533/000130817926000168/gd014595-def14a.htm",
    queried_at="2026-12-30T17:38:00+08:00", published_at="2026-03-27", period="FY2025",
    locator="Security Ownership of Certain Beneficial Owners、Executive Compensation、Governance",
    coverage=["ownership", "board", "executive_comp", "say_on_pay"],
    notes="5% 以上股东：Longview Asset Management 10.0%、Vanguard 8.9%、BlackRock 5.4%、Newport Trust 5.0%（2026-03-11 口径）。")
src(id="SRC-F4", type="regulator", name="SEC Form 4 申报索引",
    title="General Dynamics 内部人交易（CIK 0000040533，2023-06 至 2026-12）",
    url="https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000040533&type=4&owner=include&count=100",
    queried_at="2026-12-30T17:45:00+08:00", published_at=None, period="2023-06-15—2026-12-16",
    locator="338 份 Form 4 的 XML 逐笔解析（703 条交易行，含 A/F/S/M/DM/DA/G 各类代码）",
    coverage=["insider_transactions"], insider_directions=["increase", "decrease"],
    notes="双向全量来源：每份 Form 4 同时记录取得（A/M/G）与处置（S/F/D）。窗口内公开市场买入（P）0 笔；卖出（S）93 笔、1,226,784 股、约 3.747 亿美元。")
src(id="SRC-MKT", type="market_data_skill", name="腾讯自选股行情接口",
    title="GD / LMT / NOC 美股 2026-12-29 收盘行情",
    url="https://qt.gtimg.cn/q=usGD,usLMT,usNOC",
    queried_at="2026-12-30T17:33:00+08:00", published_at=None, period="2026-12-29",
    locator="收盘价、涨跌幅、52 周区间、总市值、流通市值、市盈率、市净率、股息率、总股本",
    coverage=["price", "market_cap", "pe_ttm", "pb", "peer_pe", "peer_market_cap", "week52",
              "dividend_yield", "total_shares"],
    notes="GD 收盘 380.47 美元、总市值 1,028.12 亿美元、总股本 2.7022 亿股、PE 22.38、PB 3.77、股息率 1.67%、52 周 303.95–398.08；LMT 627.32 美元、总市值 1,449.14 亿、PE 22.28；NOC 582.75 美元、总市值 827.88 亿、PE 18.39。")
src(id="SRC-CRS-NDAA", type="industry", name="美国国会研究服务处（CRS）",
    title="FY2026 NDAA: Summary of Funding Authorizations（IN12621 系列）",
    url="http://www.shturl.cc/a101bf940b5e8d247bd65af737045d5d",
    queried_at="2026-12-30T17:47:00+08:00", published_at="2026-01-20", period="FY2026",
    locator="Table 1：050 National Defense 授权额，以及 P.L. 119-60 签署说明",
    coverage=["defense_budget_authorization"],
    notes="FY2026 国防授权法（P.L. 119-60，2025-12-18 签署）授权国家安全预算 8,906 亿美元，比总统请求的 8,826 亿多 80 亿；其中国防部 8,557 亿。")
src(id="SRC-CRS-APPR", type="industry", name="美国国会研究服务处（CRS）",
    title="FY2026 Department of Defense Appropriations: In Brief",
    url="http://www.shturl.cc/51d7922d40a16b666d2b42ef315f3ecc",
    queried_at="2026-12-30T17:48:00+08:00", published_at="2026-04-02", period="FY2026",
    locator="Summary 与 Figure 1：P.L. 119-75 拨款额、P.L. 119-21 强制性资金",
    coverage=["defense_appropriation", "defense_mandatory_funding"],
    notes="FY2026 国防拨款法（P.L. 119-75，2026-02-03 签署）为国防部相关活动拨款 8,392 亿美元，比请求多 84 亿；2025 年和解法（P.L. 119-21）另提供 1,562 亿美元强制性国防资金。")
src(id="SRC-FRED", type="market_data", name="FRED 利率",
    title="10 年期美国国债收益率",
    url="https://fred.stlouisfed.org/series/DGS10",
    queried_at="2026-12-30T09:00:00+08:00", published_at="2026-12-28", period="2026-12-28",
    locator="DGS10 5.04%",
    coverage=["risk_free_rate"], notes="用于股权成本与折现率下限。")

# ------------------------------------------------------------------ 五年财务
D = {
    2020: dict(eq=15661, debt=13117, cash=2824),
    2021: dict(rev=38469, op=4163, np=3257, eps=11.55, cfo=4271, cfi=-882, cff=-4590, capex=887,
               div=1315, bb=1828, assets=50073, liab=32432, eq=17641, debt=11606, cash=1603,
               sh=282.017, sbc=126, pretax=3873, tax=616, int=431),
    2022: dict(rev=39407, op=4211, np=3390, eps=12.19, cfo=4579, cfi=-1489, cff=-3471, capex=1114,
               div=1369, bb=1229, assets=51585, liab=33017, eq=18568, debt=10590, cash=1242,
               sh=278.169, sbc=165, pretax=4036, tax=646, int=391),
    2023: dict(rev=42272, op=4245, np=3315, eps=12.02, cfo=4710, cfi=-941, cff=-3094, capex=904,
               div=1428, bb=434, assets=54810, liab=33511, eq=21299, debt=9340, cash=1913,
               sh=275.725, sbc=181, pretax=3984, tax=669, int=399, da=863),
    2024: dict(rev=47716, op=4796, np=3782, eps=13.63, cfo=4112, cfi=-953, cff=-3369, capex=916,
               div=1529, bb=1501, assets=55880, liab=33817, eq=22063, debt=8762, cash=1697,
               sh=277.485, sbc=183, pretax=4540, tax=758, int=393, da=886),
    2025: dict(rev=52550, op=5356, np=4210, eps=15.45, cfo=5120, cfi=-1284, cff=-3190, capex=1161,
               div=1593, bb=637, assets=57249, liab=31627, eq=25622, debt=8013, cash=2333,
               sh=272.425, sbc=196, pretax=5103, tax=893, int=402, da=924),
}
add("F-FY2020-EQ", "equity_parent", "归母股东权益（FY2020 期末）", 15661, "USD_million", "FY2020",
    data_date="2020-12-31", disclosed="2021-01-29", source_ids=("SRC-XBRL",),
    source_field="equity_parent")
add("F-FY2020-DEBT", "interest_bearing_debt", "有息负债（FY2020 期末）", 13117, "USD_million",
    "FY2020", data_date="2020-12-31", disclosed="2021-01-29", source_ids=("SRC-XBRL",),
    source_field="long_term_debt")
add("F-FY2020-CASH", "cash_and_fvtpl", "现金及等价物（FY2020 期末）", 2824, "USD_million", "FY2020",
    data_date="2020-12-31", disclosed="2021-01-29", source_ids=("SRC-XBRL",), source_field="cash")

for y, d in D.items():
    if y == 2020:
        continue
    p, dd = f"FY{y}", f"{y}-12-31"
    disc = f"{y + 1}-01-30"
    add(f"F-{p}-REV", "revenue", "营业收入", d["rev"], "USD_million", p, data_date=dd, disclosed=disc,
        source_ids=("SRC-FIN", "SRC-XBRL"), source_field="revenue", notes="年报口径：产品与服务收入合计。")
    add(f"F-{p}-OP", "operating_profit", "营业利润", d["op"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-XBRL", "SRC-10K"), source_field="operating_profit")
    add(f"F-{p}-NP", "net_profit_parent", "归母净利润", d["np"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-FIN", "SRC-XBRL"), source_field="net_profit_parent")
    add(f"F-{p}-EPS", "eps_diluted", "稀释每股收益", d["eps"], "USD_per_share", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-XBRL",), source_field="eps_diluted")
    add(f"F-{p}-CFO", "cfo", "经营活动现金流净额", d["cfo"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-FIN", "SRC-XBRL"), source_field="cfo")
    add(f"F-{p}-CFI", "cfi", "投资活动现金流净额", d["cfi"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-FIN", "SRC-XBRL"), source_field="cfi")
    add(f"F-{p}-CFF", "cff", "筹资活动现金流净额", d["cff"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-FIN", "SRC-XBRL"), source_field="cff")
    add(f"F-{p}-CAPEX", "capex", "资本开支", d["capex"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-FIN", "SRC-XBRL"), source_field="capex",
        notes="现金流量表「物业设备资金支出」。")
    add(f"F-{p}-DIV", "dividends_paid", "现金分红", d["div"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-XBRL",), source_field="dividends_paid")
    add(f"F-{p}-BB", "share_repurchase", "股票回购", d["bb"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-XBRL",), source_field="share_repurchase")
    add(f"F-{p}-ASSETS", "total_assets", "总资产", d["assets"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-FIN", "SRC-XBRL"), source_field="total_assets")
    add(f"F-{p}-LIAB", "total_liabilities", "总负债", d["liab"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-FIN", "SRC-XBRL"), source_field="total_liabilities")
    add(f"F-{p}-EQ", "equity_parent", "归母股东权益", d["eq"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-FIN", "SRC-XBRL"), source_field="equity_parent")
    add(f"F-{p}-DEBT", "interest_bearing_debt", "有息负债（含一年内到期）", d["debt"], "USD_million",
        p, data_date=dd, disclosed=disc, source_ids=("SRC-XBRL",), source_field="long_term_debt",
        notes="长期债务合计，含一年内到期的长期债务部分。")
    add(f"F-{p}-CASH", "cash_and_fvtpl", "现金及等价物", d["cash"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-XBRL",), source_field="cash")
    add(f"F-{p}-SH", "diluted_shares", "稀释加权股数", d["sh"], "million_shares", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-XBRL",), source_field="diluted_shares")
    add(f"F-{p}-SBC", "share_based_comp", "股权激励费用", d["sbc"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-XBRL",), source_field="share_based_comp")
    add(f"F-{p}-PRETAX", "pretax_profit", "税前利润", d["pretax"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-XBRL",), source_field="pretax_profit")
    add(f"F-{p}-TAX", "income_tax_expense", "所得税费用", d["tax"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-XBRL",), source_field="income_tax_expense")
    add(f"F-{p}-INT", "interest_expense", "利息费用", d["int"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-10K",), source_field="interest_expense")
    if d.get("da"):
        add(f"F-{p}-DA", "depreciation_amortization", "折旧与摊销", d["da"], "USD_million", p,
            data_date=dd, disclosed=disc, source_ids=("SRC-10K",),
            source_field="depreciation_amortization")

for y, d in D.items():
    if y == 2020:
        continue
    p, dd = f"FY{y}", f"{y}-12-31"
    disc = f"{y + 1}-01-30"
    prev = D[y - 1]
    add(f"F-{p}-NM", "net_margin", "净利率", round(d["np"] / d["rev"], 4), "ratio", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-XBRL", "SRC-FIN"), status="calculated",
        formula="归母净利 ÷ 营业收入", inputs=(f"F-{p}-NP", f"F-{p}-REV"))
    add(f"F-{p}-OM", "operating_margin", "营业利润率", round(d["op"] / d["rev"], 4), "ratio", p,
        data_date=dd, disclosed=disc, source_ids=("SRC-XBRL",), status="calculated",
        formula="营业利润 ÷ 营业收入", inputs=(f"F-{p}-OP", f"F-{p}-REV"))
    if y == 2021:
        add(f"F-{p}-ROE", "roe", "ROE（期末权益，首年无期初可比数）", round(d["np"] / d["eq"], 4),
            "ratio", p, data_date=dd, disclosed=disc, source_ids=("SRC-FIN", "SRC-XBRL"),
            status="calculated", formula="归母净利 ÷ 期末归母权益",
            inputs=(f"F-{p}-NP", f"F-{p}-EQ"))
    else:
        avg_eq = (d["eq"] + prev["eq"]) / 2
        add(f"F-{p}-ROE", "roe", "ROE（平均权益）", round(d["np"] / avg_eq, 4), "ratio", p,
            data_date=dd, disclosed=disc, source_ids=("SRC-FIN", "SRC-XBRL"), status="calculated",
            formula="归母净利 ÷ 期初期末平均归母权益",
            inputs=(f"F-{p}-NP", f"F-{p}-EQ", f"F-FY{y-1}-EQ"))
    add(f"F-{p}-D2A", "debt_to_assets", "资产负债率", round(d["liab"] / d["assets"], 4), "ratio", p,
        data_date=dd, disclosed=disc, source_ids=("SRC-FIN", "SRC-XBRL"), status="calculated",
        formula="总负债 ÷ 总资产", inputs=(f"F-{p}-LIAB", f"F-{p}-ASSETS"))
    ic = d["eq"] + d["debt"] - d["cash"]
    ic0 = prev["eq"] + prev["debt"] - prev["cash"]
    add(f"F-{p}-IC", "invested_capital", "期末投入资本", ic, "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-XBRL",), status="calculated",
        formula="归母权益 ＋ 有息负债 − 现金",
        inputs=(f"F-{p}-EQ", f"F-{p}-DEBT", f"F-{p}-CASH"))
    add(f"F-{p}-EBIT", "ebit", "EBIT", d["pretax"] + d["int"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-XBRL", "SRC-10K"), status="calculated",
        formula="税前利润 ＋ 利息费用", inputs=(f"F-{p}-PRETAX", f"F-{p}-INT"))
    rate = round(d["tax"] / d["pretax"], 4)
    add(f"F-{p}-TAXR", "effective_tax_rate", "有效税率", rate, "ratio", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-XBRL",), status="calculated",
        formula="所得税费用 ÷ 税前利润", inputs=(f"F-{p}-TAX", f"F-{p}-PRETAX"))
    nopat = round((d["pretax"] + d["int"]) * (1 - rate), 1)
    add(f"F-{p}-NOPAT", "nopat", "NOPAT", nopat, "USD_million", p, data_date=dd, disclosed=disc,
        source_ids=("SRC-XBRL", "SRC-10K"), status="calculated",
        formula="EBIT ×（1 − 有效税率）", inputs=(f"F-{p}-EBIT", f"F-{p}-TAXR"))
    add(f"F-{p}-ROIC", "roic", "ROIC", round(nopat / ((ic + ic0) / 2), 4), "ratio", p,
        data_date=dd, disclosed=disc, source_ids=("SRC-XBRL",), status="calculated",
        formula="NOPAT ÷ 期初期末平均投入资本",
        inputs=(f"F-{p}-NOPAT", f"F-{p}-IC", f"F-FY{y-1}-EQ"))

for y in range(2021, 2026):
    add(f"F-FY{y}-GM", "gross_margin", "毛利率", None, "ratio", f"FY{y}", data_date=f"{y}-12-31",
        disclosed=f"{y + 1}-01-30", source_ids=("SRC-10K",), status="not_applicable",
        notes="公司损益表不设毛利与营业成本行，成本按合同与项目归集，毛利口径不可比，故不适用。")
    add(f"F-FY{y}-ADJ", "adjusted_net_profit", "扣非归母净利润", None, "ratio", f"FY{y}",
        data_date=f"{y}-12-31", disclosed=f"{y + 1}-01-30", source_ids=("SRC-10K",),
        status="not_applicable",
        notes="美国 GAAP 无「扣除非经常性损益后净利润」口径，公司亦不披露，故不适用。")

for y, v, n in [(2023, 0.123, "2023 年 12.3%"), (2024, 0.132, "2024 年 13.2%"),
                (2025, 0.142, "2025 年 14.2%")]:
    add(f"F-FY{y}-CROIC", "company_reported_roic", f"公司口径 ROIC（{y}）", v, "ratio", f"FY{y}",
        data_date=f"{y}-12-31", disclosed=f"{y + 1}-01-30", source_ids=("SRC-10K",),
        source_field="company_reported_roic",
        notes=f"公司非 GAAP 口径：税后净营业利润 ÷ 平均投入资本，{n}；与本文自算口径差异来自摊销加回与投入资本定义。")

# ------------------------------------------------------------------ 前三季与指引
Q = [("F-9M26-REV", "revenue", "营业收入（前三季）", 42141, "9M2026", "2026-10-04", "2026-10-30"),
     ("F-9M25-REV", "revenue", "营业收入（上年同期前三季）", 38171, "9M2025", "2025-09-28", "2025-10-24"),
     ("F-9M26-NP", "net_profit_parent", "归母净利润（前三季）", 3514, "9M2026", "2026-10-04", "2026-10-30"),
     ("F-9M25-NP", "net_profit_parent", "归母净利润（上年同期前三季）", 3067, "9M2025", "2025-09-28", "2025-10-24"),
     ("F-9M26-OP", "operating_profit", "营业利润（前三季）", 4407, "9M2026", "2026-10-04", "2026-10-30"),
     ("F-9M26-EPS", "eps_diluted", "稀释每股收益（前三季）", 12.83, "9M2026", "2026-10-04", "2026-10-30"),
     ("F-9M26-CFO", "cfo", "经营活动现金流（前三季）", 5745, "9M2026", "2026-10-04", "2026-10-30"),
     ("F-9M26-CAPEX", "capex", "资本开支（前三季）", 918, "9M2026", "2026-10-04", "2026-10-30"),
     ("F-9M26-DIV", "dividends_paid", "现金分红（前三季）", 1263, "9M2026", "2026-10-04", "2026-10-30"),
     ("F-3Q26-REV", "revenue", "营业收入（第三季度）", 14566, "Q3FY2026", "2026-10-04", "2026-10-30")]
for fid, m, lab, v, per, dd, dz in Q:
    add(fid, m, lab, v, "USD_per_share" if m == "eps_diluted" else "USD_million", per,
        period_type="9M" if per.startswith("9M") else "Q", data_date=dd, disclosed=dz,
        source_ids=("SRC-10Q",), source_field=m)
for fid, m, lab, v, note in [
        ("F-3Q26-ASSETS", "total_assets", "总资产（期末）", 60205, ""),
        ("F-3Q26-EQ", "equity_parent", "归母股东权益（期末）", 27292, ""),
        ("F-3Q26-DEBT", "interest_bearing_debt", "有息负债（期末）", 7016, "短期债务 7.56 亿＋长期债务 62.60 亿。"),
        ("F-3Q26-CASH", "cash_and_fvtpl", "现金及等价物（期末）", 2017, ""),
        ("F-3Q26-ADV", "customer_advances", "客户预付款与保证金", 11083, "较年初 98.24 亿增加 12.59 亿。"),
        ("F-3Q26-GW", "goodwill", "商誉", 20849, "年初 210.09 亿，本期汇率与其他调整 −1.60 亿。"),
        ("F-3Q26-AR", "accounts_receivable", "应收账款", 2406, "另有未开票应收 83.80 亿美元。"),
        ("F-3Q26-INV", "inventory", "存货", 9124, "其中在制品 58.89 亿、原材料 31.11 亿。"),
        ("F-3Q26-INTANG", "intangible_assets", "无形资产", 1231, "")]:
    add(fid, m, lab, v, "USD_million", "Q3FY2026", period_type="POINT", data_date="2026-10-04",
        disclosed="2026-10-30", source_ids=("SRC-10Q",), source_field=m, notes=note)

for fid, m, lab, v, note, unit in [
        ("F-FY26-GUIDE-REV", "guidance_revenue", "FY2026 收入指引（中点）", 56650, "区间 565–568 亿美元。", "USD_million"),
        ("F-FY26-GUIDE-OM", "guidance_operating_margin", "FY2026 经营利润率指引", 0.105, "公司表述为 around 10.5%。", "ratio"),
        ("F-FY26-GUIDE-EPS", "guidance_eps", "FY2026 稀释 EPS 指引（中点）", 17.25, "区间 17.20–17.30 美元。", "USD_per_share"),
        ("F-FY26-GUIDE-INT", "guidance_interest", "FY2026 净利息费用指引", 215, "公司口径净利息。", "USD_million")]:
    add(fid, m, lab, v, unit, "FY2026", data_date="2026-10-04", disclosed="2026-10-30",
        source_ids=("SRC-10Q",), source_field="guidance", category="guidance", notes=note)

# ------------------------------------------------------------------ 分部与订单
for code, name, rev, oe in [("AEROSPACE", "航空航天（湾流公务机）", 13110, 1746),
                            ("MARINE", "海洋系统（核潜艇与水面舰）", 16723, 1177),
                            ("COMBAT", "作战系统（陆战车辆与弹药）", 9246, 1331),
                            ("TECH", "技术（GDIT 信息服务）", 13471, 1277)]:
    add(f"F-FY2025-SEG-{code}-REV", f"segment_revenue_{code.lower()}", f"{name}营业收入", rev,
        "USD_million", "FY2025", data_date="2025-12-31", disclosed="2026-01-30",
        source_ids=("SRC-10K",), source_field="segment_revenue", category="segment")
    add(f"F-FY2025-SEG-{code}-OE", f"segment_operating_earnings_{code.lower()}", f"{name}经营利润", oe,
        "USD_million", "FY2025", data_date="2025-12-31", disclosed="2026-01-30",
        source_ids=("SRC-10K",), source_field="segment_operating_earnings", category="segment")
for code, name, rev, oe in [("AEROSPACE", "航空航天", 10340, 1516), ("MARINE", "海洋系统", 13963, 1049),
                            ("COMBAT", "作战系统", 6959, 958), ("TECH", "技术", 10879, 1024)]:
    add(f"F-9M26-SEG-{code}-REV", f"segment_revenue_{code.lower()}", f"{name}营业收入（前三季）", rev,
        "USD_million", "9M2026", period_type="9M", data_date="2026-10-04", disclosed="2026-10-30",
        source_ids=("SRC-10Q",), source_field="segment_revenue", category="segment")
    add(f"F-9M26-SEG-{code}-OE", f"segment_operating_earnings_{code.lower()}", f"{name}经营利润（前三季）", oe,
        "USD_million", "9M2026", period_type="9M", data_date="2026-10-04", disclosed="2026-10-30",
        source_ids=("SRC-10Q",), source_field="segment_operating_earnings", category="segment")

for fid, lab, v, note, m, sf, unit in [
        ("F-BACKLOG-TOTAL", "在手订单总额", 220339, "其中已拨款 1,117.96 亿、未拨款 1,085.43 亿；2026Q2 末 1,364.98 亿，单季增加 838 亿。", "backlog", "backlog", "USD_million"),
        ("F-BACKLOG-DEF", "国防分部在手订单", 194954, "航空航天以外的三个国防分部合计，2026Q2 末约 1,125 亿。", "backlog", "backlog", "USD_million"),
        ("F-BACKLOG-AERO", "航空航天在手订单", 25385, "其中已拨款 244.60 亿。", "backlog", "backlog", "USD_million"),
        ("F-BACKLOG-MARINE", "海洋系统在手订单", 146865, "Q2 末 651.82 亿，单季增加 816.83 亿，主要来自潜艇建造合同。", "backlog", "backlog", "USD_million"),
        ("F-BACKLOG-COMBAT", "作战系统在手订单", 28684, "", "backlog", "backlog", "USD_million"),
        ("F-BACKLOG-TECH", "技术在手订单", 19405, "", "backlog", "backlog", "USD_million"),
        ("F-POTENTIAL-ALL", "估计潜在合同价值", 50330, "加总在手订单后，总估计合同价值 2,706.69 亿美元。", "potential_contract_value", "backlog", "USD_million"),
        ("F-BACKLOG-2025", "在手订单总额（2025 年末）", 118000, "2024 年末 906 亿；2025 年末总估计合同价值 1,789 亿。", "backlog", "backlog", "USD_million"),
        ("F-BTB-Q3", "国防分部订单出货比（Q3）", 8.5, "航空航天 Q3 为 1.4 倍。", "book_to_bill", "backlog", "x"),
        ("F-BTB-9M", "国防分部订单出货比（前三季）", 4.1, "", "book_to_bill", "backlog", "x")]:
    add(fid, m, lab, v, unit, "Q3FY2026", period_type="POINT", data_date="2026-10-04",
        disclosed="2026-10-30", source_ids=("SRC-10Q",), source_field=sf, category="operating",
        notes=note)

add("F-BACKLOG-CONV-27", "backlog_conversion", "2027 年底前确认的在手订单比例", 0.30, "ratio",
    "Q3FY2026", period_type="POINT", data_date="2026-10-04", disclosed="2026-10-30",
    source_ids=("SRC-10Q",), source_field="backlog", category="operating",
    notes="公司称约 30% 的剩余履约义务将在 2027 年底前确认收入，另有 25% 在 2029 年底前。")
add("F-LEGAL-EB", "legal_proceeding", "Electric Boat 潜艇合同会计调查", 0, "count", "Q3FY2026",
    period_type="POINT", data_date="2026-10-04", disclosed="2026-10-30", source_ids=("SRC-10Q",),
    source_field="legal_proceedings", category="risk",
    notes="2026 年 8 月 SEC 与司法部民事司就 Electric Boat 潜艇合同成本记录、账单与会计处理展开调查；公司收到国防部监察长与 SEC 传票，正配合，称无法估计结果与损失区间，若结果不利可能产生重大影响。")

# ------------------------------------------------------------------ 汇总与回报
add("F-REV-5Y", "revenue_5y", "五年累计营业收入", 222177, "USD_million", "FY2021-FY2025",
    period_type="5Y", data_date="2025-12-31", disclosed="2026-01-30",
    source_ids=("SRC-XBRL", "SRC-FIN"), status="calculated", formula="FY2021–FY2025 营业收入合计",
    inputs=tuple(f"F-FY{y}-REV" for y in range(2021, 2026)))
add("F-CFO-5Y", "cfo_5y", "五年累计经营现金流", 22792, "USD_million", "FY2021-FY2025",
    period_type="5Y", data_date="2025-12-31", disclosed="2026-01-30",
    source_ids=("SRC-XBRL", "SRC-FIN"), status="calculated", formula="FY2021–FY2025 经营现金流合计",
    inputs=tuple(f"F-FY{y}-CFO" for y in range(2021, 2026)))
add("F-CAPEX-5Y", "capex_5y", "五年累计资本开支", 4982, "USD_million", "FY2021-FY2025",
    period_type="5Y", data_date="2025-12-31", disclosed="2026-01-30",
    source_ids=("SRC-XBRL", "SRC-FIN"), status="calculated", formula="FY2021–FY2025 资本开支合计",
    inputs=tuple(f"F-FY{y}-CAPEX" for y in range(2021, 2026)))
add("F-FCF-5Y", "fcf_5y", "五年累计自由现金流", 17810, "USD_million", "FY2021-FY2025",
    period_type="5Y", data_date="2025-12-31", disclosed="2026-01-30",
    source_ids=("SRC-XBRL", "SRC-FIN"), status="calculated", formula="五年经营现金流 − 五年资本开支",
    inputs=("F-CFO-5Y", "F-CAPEX-5Y"))
add("F-NP-5Y", "net_profit_5y", "五年累计归母净利", 17954, "USD_million", "FY2021-FY2025",
    period_type="5Y", data_date="2025-12-31", disclosed="2026-01-30",
    source_ids=("SRC-XBRL", "SRC-FIN"), status="calculated", formula="FY2021–FY2025 归母净利合计",
    inputs=tuple(f"F-FY{y}-NP" for y in range(2021, 2026)))
add("F-FCF-RATIO-5Y", "fcf_ratio_5y", "五年累计自由现金流/收入", 0.0802, "ratio", "FY2021-FY2025",
    period_type="5Y", data_date="2025-12-31", disclosed="2026-01-30",
    source_ids=("SRC-XBRL", "SRC-FIN"), status="calculated",
    formula="五年累计自由现金流 ÷ 五年累计营业收入", inputs=("F-FCF-5Y", "F-REV-5Y"))
add("F-CFO-NP-5Y", "cfo_to_np_5y", "五年经营现金流/净利润", 1.269, "ratio", "FY2021-FY2025",
    period_type="5Y", data_date="2025-12-31", disclosed="2026-01-30",
    source_ids=("SRC-XBRL", "SRC-FIN"), status="calculated",
    formula="五年累计经营现金流 ÷ 五年累计归母净利", inputs=("F-CFO-5Y", "F-NP-5Y"))
add("F-DIV-5Y", "dividends_5y", "五年累计分红", 7134, "USD_million", "FY2021-FY2025",
    period_type="5Y", data_date="2025-12-31", disclosed="2026-01-30",
    source_ids=("SRC-XBRL",), status="calculated", formula="五年分红合计",
    inputs=tuple(f"F-FY{y}-DIV" for y in range(2021, 2026)))
add("F-BB-5Y", "buyback_5y", "五年累计回购", 5629, "USD_million", "FY2021-FY2025",
    period_type="5Y", data_date="2025-12-31", disclosed="2026-01-30",
    source_ids=("SRC-XBRL",), status="calculated", formula="五年回购合计",
    inputs=tuple(f"F-FY{y}-BB" for y in range(2021, 2026)))
add("F-REV-5Y-CHG", "revenue_change_5y", "五年收入变化", 0.3661, "ratio", "FY2021-FY2025",
    period_type="5Y", data_date="2025-12-31", disclosed="2026-01-30",
    source_ids=("SRC-XBRL", "SRC-FIN"), status="calculated",
    formula="FY2025 收入 ÷ FY2021 收入 − 1", inputs=("F-FY2025-REV", "F-FY2021-REV"))
add("F-SHARES-CHG", "share_count_change", "股本变化（FY2021→FY2025）", -0.034, "ratio",
    "FY2021-FY2025", period_type="5Y", data_date="2025-12-31", disclosed="2026-01-30",
    source_ids=("SRC-XBRL",), status="calculated", formula="FY2025 稀释股数 ÷ FY2021 稀释股数 − 1",
    inputs=("F-FY2025-SH", "F-FY2021-SH"))
add("F-TTM-NP", "ttm_net_profit", "TTM 归母净利", 4657, "USD_million", "TTM9M2026",
    period_type="TTM", data_date="2026-10-04", disclosed="2026-10-30",
    source_ids=("SRC-10Q",), status="calculated",
    formula="FY2025 归母净利 ＋ 9M2026 − 9M2025", inputs=("F-FY2025-NP", "F-9M26-NP", "F-9M25-NP"))

# ------------------------------------------------------------------ 市场
add("F-MKT-PRICE", "price", "收盘价", PRICE, "USD_per_share", "2026-12-29", period_type="POINT",
    data_date="2026-12-29", disclosed="2026-12-29", source_ids=("SRC-MKT",), source_field="price",
    category="market")
add("F-SHARES-TOTAL", "total_shares", "总股本", TOTAL_SHARES, "shares", "2026-12-29",
    period_type="POINT", data_date="2026-12-29", disclosed="2026-12-29", source_ids=("SRC-MKT",),
    source_field="total_shares", category="market")
add("F-MKT-CAP", "market_cap", "总市值", 102812, "USD_million", "2026-12-29", period_type="POINT",
    data_date="2026-12-29", disclosed="2026-12-29", source_ids=("SRC-MKT",),
    source_field="market_cap", category="market", notes="流通市值 918.94 亿美元。")
add("F-MKT-PE", "pe_ttm", "市盈率（TTM）", 22.38, "x", "2026-12-29", period_type="POINT",
    data_date="2026-12-29", disclosed="2026-12-29", source_ids=("SRC-MKT",), source_field="pe_ttm",
    category="market", notes="行情接口 22.38 倍；按 TTM 净利 46.57 亿自算约 22.1 倍。")
add("F-MKT-PB", "pb", "市净率", 3.77, "x", "2026-12-29", period_type="POINT", data_date="2026-12-29",
    disclosed="2026-12-29", source_ids=("SRC-MKT",), source_field="pb", category="market",
    notes="1,028.12 ÷ 272.92 亿期末归母权益。")
add("F-MKT-YIELD", "dividend_yield", "股息率", 0.0167, "ratio", "2026-12-29", period_type="POINT",
    data_date="2026-12-29", disclosed="2026-12-29", source_ids=("SRC-MKT",),
    source_field="dividend_yield", category="market", notes="年化每股股息 6.36 美元。")
add("F-MKT-52W", "week52_range", "52 周区间", 0, "USD_per_share", "2026-12-29", period_type="POINT",
    data_date="2026-12-29", disclosed="2026-12-29", source_ids=("SRC-MKT",),
    source_field="week52", category="market", notes="303.95–398.08 美元。")
add("F-PEER-LMT-PE", "peer_pe", "洛克希德马丁 PE（TTM）", 22.28, "x", "2026-12-29",
    period_type="POINT", data_date="2026-12-29", disclosed="2026-12-29", source_ids=("SRC-MKT",),
    source_field="peer_pe", category="market")
add("F-PEER-NOC-PE", "peer_pe", "诺斯罗普格鲁曼 PE（TTM）", 18.39, "x", "2026-12-29",
    period_type="POINT", data_date="2026-12-29", disclosed="2026-12-29", source_ids=("SRC-MKT",),
    source_field="peer_pe", category="market")
add("F-PEER-LMT-CAP", "peer_market_cap", "洛克希德马丁总市值", 144914, "USD_million", "2026-12-29",
    period_type="POINT", data_date="2026-12-29", disclosed="2026-12-29", source_ids=("SRC-MKT",),
    source_field="peer_market_cap", category="market")
add("F-PEER-NOC-CAP", "peer_market_cap", "诺斯罗普格鲁曼总市值", 82788, "USD_million", "2026-12-29",
    period_type="POINT", data_date="2026-12-29", disclosed="2026-12-29", source_ids=("SRC-MKT",),
    source_field="peer_market_cap", category="market")
add("F-DEF-AUTH", "defense_budget_authorization", "FY2026 国防授权额", 890600, "USD_million", "FY2026",
    period_type="POINT", data_date="2025-12-18", disclosed="2026-01-20", source_ids=("SRC-CRS-NDAA",),
    source_field="defense_budget_authorization", category="industry",
    notes="P.L. 119-60 授权 050 国家安全预算 8,906 亿美元，比请求的 8,826 亿多 80 亿。")
add("F-DEF-APPR", "defense_appropriation", "FY2026 国防部拨款额", 839200, "USD_million", "FY2026",
    period_type="POINT", data_date="2026-02-03", disclosed="2026-04-02", source_ids=("SRC-CRS-APPR",),
    source_field="defense_appropriation", category="industry",
    notes="P.L. 119-75 为国防部相关活动拨款 8,392 亿美元，比请求多 84 亿。")
add("F-DEF-MAND", "defense_mandatory_funding", "FY2026 国防强制性资金", 156216, "USD_million",
    "FY2026", period_type="POINT", data_date="2025-07-04", disclosed="2026-04-02",
    source_ids=("SRC-CRS-APPR",), source_field="defense_mandatory_funding", category="industry",
    notes="P.L. 119-21（2025 年和解法）第二编为国防部提供 1,562.16 亿美元强制性资金。")
add("F-RF", "risk_free_rate", "10 年期美国国债收益率", 0.0504, "ratio", "2026-12-28",
    period_type="POINT", data_date="2026-12-28", disclosed="2026-12-28", source_ids=("SRC-FRED",),
    source_field="risk_free_rate", category="market")
add("F-WACC", "wacc", "加权平均资本成本（基准）", 0.075, "ratio", "2026-12-30", period_type="POINT",
    data_date="2026-12-30", disclosed="2026-12-30", source_ids=("SRC-FRED", "SRC-MKT"),
    source_field="risk_free_rate", category="market",
    notes="股权成本约 7.9%，税后债务成本约 3.5%，债务权重 6%，加权约 7.5%。")

# ------------------------------------------------------------------ 产品 / 关系 / 内部人
PACK = {}
PACK["products"] = [
 {"id": "P-PRODUCT-001", "name": "湾流公务机（G700/G800/G500 等）", "type": "整机销售",
  "use": "企业与私人公务航空、跨洲飞行", "charging_model": "按机型与选装定价，交付后转售后服务合同",
  "revenue_contribution": 0.2495, "evidence_period": "FY2025", "status": "reported",
  "source_ids": ["SRC-10K"], "notes": "航空航天分部 FY2025 收入 131.10 亿美元、经营利润 17.46 亿（13.3%）。"},
 {"id": "P-PRODUCT-002", "name": "核动力潜艇（弗吉尼亚级、哥伦比亚级）", "type": "军工总装",
  "use": "美国海军水下作战与战略威慑", "charging_model": "成本加成型与固定价格激励合同，按进度收款",
  "revenue_contribution": None, "evidence_period": "9M2026", "status": "reported",
  "source_ids": ["SRC-10K", "SRC-10Q"],
  "notes": "FY2025 潜艇收入 126.08 亿美元、占海洋系统 75%；9M2026 核动力潜艇收入 106.24 亿。"},
 {"id": "P-PRODUCT-003", "name": "水面舰艇（阿利·伯克级驱逐舰、T-AO 补给舰）", "type": "军工总装",
  "use": "海军水面作战与舰队补给", "charging_model": "固定价格激励与成本加成合同",
  "revenue_contribution": None, "evidence_period": "9M2026", "status": "reported",
  "source_ids": ["SRC-10K", "SRC-10Q"],
  "notes": "FY2025 水面舰艇 29.32 亿美元、修理与其他服务 11.83 亿；9M2026 分别 24.58 亿与 8.81 亿。"},
 {"id": "P-PRODUCT-004", "name": "陆战车辆与弹药（艾布拉姆斯、斯特赖克、155 毫米炮弹）", "type": "军工制造",
  "use": "陆军装甲装备与火炮弹药", "charging_model": "固定价格与成本加成合同，含对外军售",
  "revenue_contribution": None, "evidence_period": "9M2026", "status": "reported",
  "source_ids": ["SRC-10K", "SRC-10Q"],
  "notes": "作战系统 FY2025 收入 92.46 亿、经营利润 13.31 亿（14.4%）；9M2026 军用车辆 35.03 亿、武器系统与弹药 24.17 亿。"},
 {"id": "P-PRODUCT-005", "name": "GDIT 信息技术与网络服务", "type": "技术服务",
  "use": "政府与国防机构的 IT、云、网络与任务系统外包", "charging_model": "按工时与成本加成，多年期服务合同",
  "revenue_contribution": None, "evidence_period": "9M2026", "status": "reported",
  "source_ids": ["SRC-10K", "SRC-10Q"],
  "notes": "技术分部 FY2025 收入 134.71 亿、经营利润 12.77 亿（9.5%）；9M2026 IT 服务 71.82 亿、C5ISR 36.97 亿。"},
 {"id": "P-PRODUCT-006", "name": "湾流售后与飞机服务", "type": "售后服务",
  "use": "公务机维护、大修、航材与培训", "charging_model": "按工时与航材计价，长期服务合同",
  "revenue_contribution": None, "evidence_period": "9M2026", "status": "reported",
  "source_ids": ["SRC-10K", "SRC-10Q"],
  "notes": "服务收入并入航空航天分部，9M2026 飞机服务收入 31.10 亿美元，未单独披露利润。"},
]
PACK["relationships"] = [
 {"id": "REL-DOD", "subject": "General Dynamics Corporation", "counterparty": "美国国防部及各军种",
  "relation": "customer", "confirmed": True, "evidence_period": "FY2025", "status": "active",
  "evidence": "10-K 披露美国政府为最大客户，约占合并收入七成", "source_ids": ["SRC-10K"],
  "notes": "单一客户集中度极高，预算与拨款周期直接影响收入节奏。"},
 {"id": "REL-NAVY", "subject": "General Dynamics Corporation", "counterparty": "美国海军（海军海上系统司令部）",
  "relation": "customer", "confirmed": True, "evidence_period": "Q3FY2026", "status": "active",
  "evidence": "2026Q3 哥伦比亚级与弗吉尼亚级潜艇授标使国防分部订单环比增 73%，海洋系统在手订单达 1,468.65 亿美元",
  "source_ids": ["SRC-10Q"], "notes": "海洋系统分部收入几乎全部来自海军。"},
 {"id": "REL-SUPPLIER", "subject": "General Dynamics Corporation", "counterparty": "核动力部件与特种材料供应商（含单一来源）",
  "relation": "supplier", "confirmed": False, "evidence_period": "FY2025", "status": "active",
  "evidence": "10-K 只按类别描述关键与单一来源供应商风险，未点名具体供应商与采购金额",
  "source_ids": ["SRC-10K"], "notes": "核动力部件、铸件与电子元件存在单一来源依赖，具体采购额未披露。"},
]
PACK["insider_transactions"] = [
 {"id": "INS-0001", "person": "NOVAKOVIC PHEBE N", "role": "executive", "action": "decrease",
  "status": "executed", "nature": "active", "executed_at": "2025-06-13", "disclosed_at": "2025-06-13",
  "shares": 177611, "price": 283.119, "currency": "USD", "source_ids": ["SRC-F4"],
  "notes": "董事长兼 CEO，行权后卖出；窗口内累计减持 59.35 万股、约 1.80 亿美元。"},
 {"id": "INS-0002", "person": "NOVAKOVIC PHEBE N", "role": "executive", "action": "decrease",
  "status": "executed", "nature": "active", "executed_at": "2025-08-18", "disclosed_at": "2025-08-18",
  "shares": 118573, "price": 313.498, "currency": "USD", "source_ids": ["SRC-F4"], "notes": "行权后卖出。"},
 {"id": "INS-0003", "person": "NOVAKOVIC PHEBE N", "role": "executive", "action": "decrease",
  "status": "executed", "nature": "active", "executed_at": "2026-11-05", "disclosed_at": "2026-11-05",
  "shares": 31279, "price": 360.052, "currency": "USD", "source_ids": ["SRC-F4"], "notes": "卖出。"},
 {"id": "INS-0004", "person": "Burns Mark Lagrand", "role": "executive", "action": "decrease",
  "status": "executed", "nature": "active", "executed_at": "2026-05-12", "disclosed_at": "2026-05-12",
  "shares": 33915, "price": 345.238, "currency": "USD", "source_ids": ["SRC-F4"],
  "notes": "执行副总裁；窗口内累计减持 17.74 万股、约 5,793 万美元。"},
 {"id": "INS-0005", "person": "Burns Mark Lagrand", "role": "executive", "action": "decrease",
  "status": "executed", "nature": "active", "executed_at": "2026-05-11", "disclosed_at": "2026-05-11",
  "shares": 28641, "price": 343.664, "currency": "USD", "source_ids": ["SRC-F4"], "notes": "卖出。"},
 {"id": "INS-0006", "person": "Gilliland Marguerite Amy", "role": "executive", "action": "decrease",
  "status": "executed", "nature": "active", "executed_at": "2025-08-08", "disclosed_at": "2025-08-08",
  "shares": 33740, "price": 315.201, "currency": "USD", "source_ids": ["SRC-F4"],
  "notes": "执行副总裁；2026-07-31 再卖 26,210 股@378.423，窗口内累计 13.09 万股。"},
 {"id": "INS-0007", "person": "Gallopoulos Gregory S", "role": "executive", "action": "decrease",
  "status": "executed", "nature": "active", "executed_at": "2025-06-13", "disclosed_at": "2025-06-13",
  "shares": 30509, "price": 284.364, "currency": "USD", "source_ids": ["SRC-F4"],
  "notes": "高级副总裁、总法律顾问；窗口内累计 11.58 万股、约 3,239 万美元。"},
 {"id": "INS-0008", "person": "Roualet Mark C.", "role": "executive", "action": "decrease",
  "status": "executed", "nature": "active", "executed_at": "2024-01-26", "disclosed_at": "2024-01-26",
  "shares": 24200, "price": 263.425, "currency": "USD", "source_ids": ["SRC-F4"],
  "notes": "执行副总裁；同日另有 18,712、21,030、9,388 股三笔卖出，合计 7.33 万股。"},
]
add("F-INS-SELL-SH", "insider_sell_shares", "窗口内内部人卖出股数", 1226784, "shares",
    "2023-06-15—2026-12-16", period_type="POINT", data_date="2026-12-16", disclosed="2026-12-16",
    source_ids=("SRC-F4",), source_field="insider_transactions",
    category="governance", notes="卖出 93 笔；公开市场买入 0 笔。")
add("F-INS-SELL-VAL", "insider_sell_value", "窗口内内部人卖出金额", 374.7, "USD_million",
    "2023-06-15—2026-12-16", period_type="POINT", data_date="2026-12-16", disclosed="2026-12-16",
    source_ids=("SRC-F4",), source_field="insider_transactions",
    category="governance", notes="按成交价×股数估算；其中董事长兼 CEO 约 1.80 亿美元。")

PACK["insider_coverage"] = {
    "status": "complete",
    "start_date": "2023-06-15",
    "end_date": "2026-12-30",
    "source_ids": ["SRC-F4"],
    "scope": "董事、高管及其直接持股的公开市场与衍生品交易（A/F/S/M/DM/DA/G 各类代码）",
    "no_records_statement": "覆盖 2023-06 至 2026-12 的 338 份 Form 4、703 条交易行：公开市场买入（P）0 笔，卖出（S）93 笔合计 1,226,784 股、约 3.75 亿美元；授予（A/G）、行权（M）、代扣（F/DM/DA）不计入主动交易。",
    "limitation": "Form 4 只覆盖内部人本人及其直接/间接持股，10% 以上股东的 13D/G 变动不在本次检索范围。"}

PACK["assumptions"] = [
 {"id": "A-01", "name": "折现率（WACC）", "scenario": "all", "value": "基准 7.5%、悲观 8.0%、乐观 7.0%",
  "basis": "股权成本约 7.9%（10 年期美债 5.04% ＋ β 0.61 × 风险溢价 4.7%），税后债务成本 3.5%，债务权重 6%",
  "source_ids": ["SRC-FRED", "SRC-MKT"]},
 {"id": "A-02", "name": "永续增速", "scenario": "all", "value": "1.75%–2.50%，基准 2.25%",
  "basis": "与美国长期名义 GDP 及国防预算实际增速匹配", "source_ids": ["SRC-10Q"]},
 {"id": "A-03", "name": "情景概率", "scenario": "all", "value": "悲观 30%、基准 45%、乐观 25%",
  "basis": "订单能见度高但交付与利润率风险偏下行，按风险方向主观赋值",
  "source_ids": ["SRC-10Q"]},
 {"id": "A-04", "name": "税率", "scenario": "all", "value": "18%",
  "basis": "2026 年前三季实际税率 17.6%，2021–2025 区间 15.9%–17.5%", "source_ids": ["SRC-10Q"]},
 {"id": "A-05", "name": "资本开支", "scenario": "all", "value": "营业收入的 2.0%",
  "basis": "FY2025 资本开支 11.61 亿占收入 2.2%，9M2026 为 9.18 亿占 2.2%", "source_ids": ["SRC-10Q"]},
 {"id": "A-06", "name": "营运资本占用", "scenario": "all", "value": "收入增量的 5%",
  "basis": "客户预付款与存货、应收相互抵销后的净占用，保守按现金流出处理",
  "source_ids": ["SRC-10Q"]},
 {"id": "A-07", "name": "资本成本用于护城河判断", "scenario": "all", "value": "7.5%",
  "basis": "与估值基准折现率一致，用于比较 ROIC 是否高于资本成本", "source_ids": ["SRC-FRED"]},
]
PACK["conflicts"] = [
 {"id": "C-01", "topic": "FY2024 经营现金流", "detail": "同花顺接口 41.06 亿美元、SEC XBRL 41.12 亿美元。",
  "source_ids": ["SRC-FIN", "SRC-XBRL"], "resolution_status": "resolved",
  "resolution": "采用 XBRL 的 41.12 亿；差异 0.06 亿在四舍五入范围内，不影响结论。"},
 {"id": "C-02", "topic": "市盈率", "detail": "行情接口 22.38 倍，按 TTM 归母净利 46.57 亿自算 22.1 倍。",
  "source_ids": ["SRC-MKT"], "resolution_status": "resolved",
  "resolution": "正文以自算 22.1 倍为讨论口径，并在事实中同时登记接口值；差异来自 TTM 净利口径与总股本取数时点。"},
]
PACK["institution_forecasts"] = [
 {"id": "IF-GAP-001", "kind": "gap", "institution": None, "period": "FY2027", "metric": "eps",
  "value": None, "source_ids": [],
  "notes": "本次未取得可核验的卖方一致预期（无样本数、预测期与口径），报告不展示一致预期，三情景全部由公司指引与自建假设推出。"}]

# ------------------------------------------------------------------ 估值
PACK["valuation"] = {
    "as_of_date": AS_OF, "ticker": "GD", "exchange": "NYSE", "security_class": "common_stock",
    "method": "fcff", "currency": "USD", "unit": "USD_million",
    "benchmark_scenario": "base", "required_discount": 0.3,
    "scenarios": {}, "sensitivity": MODEL["sensitivity"],
    "reverse_dcf": MODEL["reverse_dcf"], "reverse_terminal": MODEL["reverse_terminal"],
    "owner_earnings": MODEL["owner_earnings"],
    "margin_basis": f"以概率加权权益价值 {MODEL['weighted_equity']/100:.2f} 亿美元为基准，要求 30% 折价作安全边际，对应整体估值上限约 {MODEL['margin_of_safety_cap']/100:.0f} 亿美元。",
}
for k in ("bear", "base", "bull"):
    s = MODEL["scenarios"][k]
    PACK["valuation"]["scenarios"][k] = {
        "cash_flows": s["cash_flows"], "discount_rate": s["discount_rate"],
        "terminal": s["terminal"], "terminal_share": s["terminal_share"],
        "equity_adjustments": s["equity_adjustments"], "probability": s["probability"],
        "equity_value": s["equity_value"], "per_share": s["per_share"], "note": s["note"]}

PACK["quote"] = {"market_cap": round(PRICE * TOTAL_SHARES), "price": PRICE, "currency": "USD",
                 "as_of": "2026-12-29T16:03:51-05:00", "ticker": "GD", "exchange": "NYSE",
                 "security_class": "common_stock", "source_ids": ["SRC-MKT"],
                 "notes": "纽约证券交易所收盘价；总股本 270,223,709 股。"}

PACK["price_assessment"] = {
    "verdict": "wait",
    "reason": f"概率加权权益价值 {MODEL['weighted_equity']/100:.0f} 亿美元，比 {MODEL['market_cap']/100:.0f} 亿美元的整体估值低约 8%，期望回报 {MODEL['expected_return']*100:.1f}%；要求 30% 安全边际对应的整体估值上限约 {MODEL['margin_of_safety_cap']/100:.0f} 亿美元，比现价低 36%。在手订单 2,203 亿美元是真实需求背书，但股价已按 11.6% 的终值经营利润率定价，高于基准的 10.9%，未给交付与合规风险留折扣。"}

PACK["research"] = {"company_name": "General Dynamics Corporation", "ticker": "GD", "exchange": "NYSE",
                    "security_class": "common_stock", "currency": "USD", "unit": "USD_million",
                    "accounting_standard": "US GAAP", "as_of_date": AS_OF,
                    "financials_through": "2026-10-04", "market_data_as_of": "2026-12-29T16:03:51-05:00",
                    "delivery_mode": "complete", "industry": "航空航天与国防",
                    "fiscal_year_end": "12-31", "latest_period": "9M2026"}
PACK["schema_version"] = "1.0.0"
PACK["meta"] = {"as_of_date": AS_OF, "ticker": "GD", "company": "General Dynamics Corporation",
                "exchange": "NYSE", "currency": "USD", "unit": "USD_million",
                "fiscal_year_end": "12-31", "latest_period": "9M2026",
                "facts_count": len(FACTS), "sources_count": len(SOURCES)}
PACK["facts"] = FACTS
PACK["sources"] = SOURCES
json.dump(PACK, open("facts.json", "w"), ensure_ascii=False, indent=1)
print("facts", len(FACTS), "sources", len(SOURCES))
