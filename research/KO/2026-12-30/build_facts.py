#!/usr/bin/env python3
"""生成 The Coca-Cola Company（KO）事实包 facts.json（金额单位：百万美元）。"""
import json

AS_OF = "2026-12-30"
PRICE = 94.70
TOTAL_SHARES = 4302  # 百万股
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
    title="可口可乐（KO）财报历史数据：收入、净利、资产负债、经营现金流与资本开支",
    url="https://aka.doubaocdn.com/l/OwcO2WmlT1", queried_at="2026-12-30T18:05:00+08:00",
    published_at=None, period="FY2021—FY2025",
    locator="财报历史数据表：20251231、20241231、20231231、20221231、20211231 五期年报",
    coverage=["revenue", "net_profit_parent", "total_assets", "total_liabilities",
              "equity_parent", "cfo", "cfi", "cff", "capex", "gross_profit", "gross_margin"],
    notes="2025 年收入 479.41 亿、毛利 295.44 亿、归母净利 131.07 亿、经营现金流 74.08 亿、资本开支 21.12 亿、总资产 1,048.16 亿、负债 705.41 亿；与 SEC XBRL 逐项一致（差异在四舍五入内）。第二个查询返回年报毛利序列：2021 232.98、2022 250.04、2023 272.34、2024 287.37、2025 295.44 亿美元。")
src(id="SRC-XBRL", type="regulator", name="SEC XBRL companyfacts",
    title="The Coca-Cola Company（CIK 0000021344）companyfacts 全量标签",
    url="https://data.sec.gov/api/xbrl/companyfacts/CIK0000021344.json",
    queried_at="2026-12-30T17:55:00+08:00", published_at=None, period="FY2020—FY2025",
    locator="us-gaap：Revenues、GrossProfit、CostOfGoodsAndServicesSold、OperatingIncomeLoss、NetIncomeLoss、EarningsPerShareDiluted、NetCashProvidedByUsedInOperatingActivities/InvestingActivities/FinancingActivities、PaymentsToAcquirePropertyPlantAndEquipment、PaymentsOfDividends、PaymentsForRepurchaseOfCommonStock、DepreciationDepletionAndAmortization、ShareBasedCompensation、InterestExpense、IncomeTaxExpenseBenefit、WeightedAverageNumberOfDilutedSharesOutstanding、Goodwill、MinorityInterest、StockholdersEquity、Assets",
    coverage=["revenue", "gross_profit", "cost_of_goods_sold", "operating_profit", "net_profit_parent",
              "eps_diluted", "cfo", "cfi", "cff", "capex", "dividends_paid", "share_repurchase",
              "depreciation_amortization", "share_based_comp", "interest_expense",
              "income_tax_expense", "pretax_profit", "diluted_shares", "goodwill",
              "minority_interest", "equity_parent", "total_assets", "cash"],
    notes="取 10-K 年度口径；与同花顺历史库一致。2025 年毛利 295.44 亿、营业利润 137.62 亿、权益法收益 20.31 亿。")
src(id="SRC-10K", type="company_filing", name="The Coca-Cola Company 2025 年 Form 10-K",
    title="The Coca-Cola Company 2025 Annual Report on Form 10-K",
    url="https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm",
    queried_at="2026-12-30T17:50:00+08:00", published_at="2026-02-20", period="FY2025",
    locator="Consolidated Statements of Income / Balance Sheets / Cash Flows、Note 1 会计政策、Note 7 持有待售、Note 11 债务、Note 16 税务诉讼、Note 20 分部、MD&A 流动性与资本资源",
    coverage=["segment_revenue", "segment_operating_earnings", "gross_profit", "interest_expense",
              "depreciation_amortization", "held_for_sale_assets", "goodwill", "trademarks",
              "equity_method_investments", "debt", "cash", "tax_litigation", "impairment",
              "capital_expenditures", "dividend_per_share"],
    notes="2025 年 10-K：收入 479.41 亿美元、营业利润 137.62 亿、归母净利 131.07 亿；含 60 亿美元 IRS 税款保证金（2024 年支付）与 61 亿美元 fairlife 或有对价（2025 年 3 月支付）两项一次性现金流。")
src(id="SRC-10Q", type="company_filing", name="The Coca-Cola Company 2026Q3 Form 10-Q",
    title="The Coca-Cola Company 2026 年第三季度（截至 2026-10-02）Form 10-Q",
    url="https://www.sec.gov/Archives/edgar/data/21344/000162828026067844/ko-20261002.htm",
    queried_at="2026-12-30T17:52:00+08:00", published_at="2026-10-28", period="9M2026",
    locator="Consolidated Statements of Income / Balance Sheet / Cash Flows、MD&A 销量与价格、Note 16 分部、Note 7 持有待售、2026 全年指引",
    coverage=["revenue", "operating_profit", "net_profit_parent", "eps_diluted", "cfo", "capex",
              "dividends_paid", "share_repurchase", "total_assets", "equity_parent",
              "interest_bearing_debt", "cash", "goodwill", "trademarks", "equity_method_investments",
              "held_for_sale_assets", "segment_revenue", "segment_operating_earnings",
              "guidance", "equity_income", "accounts_receivable", "inventory", "property_plant_equipment"],
    notes="9M2026 收入 392.32 亿（+9%）、营业利润 134.96 亿（+13%）、归母净利 123.58 亿、经营现金流 124.71 亿；非洲装瓶业务 62.75 亿美元持有待售。")
src(id="SRC-DEF14A", type="company_filing", name="The Coca-Cola Company 2026 年委托书（DEF 14A）",
    title="The Coca-Cola Company 2026 Proxy Statement",
    url="https://www.sec.gov/Archives/edgar/data/21344/000110465926028215/ko-20260429xdef14a.htm",
    queried_at="2026-12-30T17:53:00+08:00", published_at="2026-03-16", period="FY2025",
    locator="Security Ownership of Certain Beneficial Owners、Director Nominees、Governance Practices、Executive Compensation",
    coverage=["ownership", "board", "executive_comp", "say_on_pay", "ceo_transition"],
    notes="5% 以上股东：Berkshire Hathaway 9.29%、Vanguard 8.61%、BlackRock 7.28%（2025-12-31 口径）；12 名董事候选人，除 Quincey 与 Braun 外均独立；2026-03-31 Braun 接任 CEO，Quincey 转执行董事长。")
src(id="SRC-F4", type="regulator", name="SEC Form 4 申报索引",
    title="The Coca-Cola Company 内部人交易（CIK 0000021344，2023-12 至 2026-12）",
    url="https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000021344&type=4&owner=include&count=100",
    queried_at="2026-12-30T17:58:00+08:00", published_at=None, period="2023-12-05—2026-12-08",
    locator="202 份 Form 4 的 XML 逐笔解析（282 条交易行，含 A/F/S/M/DM/DA/G 各类代码）",
    coverage=["insider_transactions"], insider_directions=["increase", "decrease"],
    notes="双向全量来源：窗口内公开市场买入（P）3 笔、14,267 股、约 100 万美元（董事 Max Levchin，2025-10-23/24）；卖出（S）107 笔、5,749,013 股、约 4.397 亿美元。")
src(id="SRC-8K", type="company_filing", name="The Coca-Cola Company 8-K 申报索引（2026）",
    title="The Coca-Cola Company 2026 年 8-K 申报列表",
    url="https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000021344&type=8-K&dateb=&owner=include&count=40",
    queried_at="2026-12-30T17:56:00+08:00", published_at="2026-06-25", period="2026",
    locator="2026-06-25 8-K 第 5.02 项：Jennifer Mann 离职安排",
    coverage=["management_change"],
    notes="执行副总裁、北美运营总裁 Jennifer Mann 2026-06-25 通知离职，7 月 31 日卸任，8 月 1 日起至 2027-04-30 任高级顾问；CFO John Murphy 自 2026-08-01 起兼任北美业务临时负责人。")
src(id="SRC-MKT", type="market_data_skill", name="腾讯自选股行情接口",
    title="KO / PEP / MNST / KDP / STZ 美股 2026-12-29 收盘行情",
    url="https://qt.gtimg.cn/q=usKO,usPEP,usMNST,usKDP,usSTZ",
    queried_at="2026-12-30T17:40:00+08:00", published_at=None, period="2026-12-29",
    locator="收盘价、涨跌幅、52 周区间、总市值、市盈率、市净率、股息率、每股收益",
    coverage=["price", "market_cap", "pe_ttm", "pb", "peer_pe", "peer_market_cap", "week52",
              "dividend_yield", "total_shares"],
    notes="KO 收盘 94.70 美元、总市值 4,073.90 亿美元、PE 27.94、PB 10.90、股息率 2.24%、52 周 65.63–100.01；PEP 141.85 美元/1,933.05 亿/17.84 倍；MNST 44.31 美元/867.37 亿/40.28 倍；KDP 33.50 美元/478.25 亿/30.18 倍；STZ 131.94 美元/223.27 亿/11.83 倍。")
src(id="SRC-MORDOR", type="industry", name="Mordor Intelligence",
    title="Non-Alcoholic Beverages Market Size, Growth & Industry Analysis",
    url="https://www.mordorintelligence.com/industry-reports/non-alcoholic-beverage-market",
    queried_at="2026-12-30T18:04:00+08:00", published_at="2026-12-29", period="2026—2032",
    locator="Market Snapshot 与正文：2026 年终端消费 1.16 万亿美元、2027 年 1.2 万亿、2032 年 1.43 万亿；销量 2027 年 1.13 万亿升、2032 年 1.23 万亿升",
    coverage=["market_size", "market_volume", "market_growth"],
    notes="非酒精饮料（NARTD）口径，按最终消费者售价计，含消费税。")
src(id="SRC-RM", type="industry", name="Research and Markets（引用 Mordor 口径的软饮专题）",
    title="Soft Drinks - Market Share Analysis, Industry Trends & Statistics, Growth Forecasts (2027-2032)",
    url="https://www.researchandmarkets.com/reports/5986071/soft-drinks-market-share-analysis-industry",
    queried_at="2026-12-30T18:04:00+08:00", published_at="2026-12-01", period="2026—2032",
    locator="报告摘要：2026 年软饮市场 7,406 亿美元、销量 4,276 亿升；2027—2032 年金额 CAGR 4.93%、销量 CAGR 2.9%；碳酸饮料占 45.27%，北美占 34.24%",
    coverage=["market_size", "market_volume", "market_growth", "category_share"],
    notes="软饮（soft drinks）口径窄于 NARTD；引述可口可乐系统 2025 年全球单箱销量 338 亿箱、碳酸饮料占 69%、美国占 16%。")
src(id="SRC-IMARC", type="industry", name="IMARC Group",
    title="Soft Drinks Market Size, Share & Report Forecast 2034",
    url="http://www.shturl.cc/2a0a49f70a689d65b2dd99a583a6ab1d",
    queried_at="2026-12-30T18:04:00+08:00", published_at="2026-10-30", period="2025—2034",
    locator="2025 年全球软饮市场 6,534 亿美元、2034 年 9,021 亿美元、2026—2034 年 CAGR 3.54%、北美份额 35.5%",
    coverage=["market_size", "market_growth"],
    notes="第三方口径用于交叉核对市场规模量级；与 Research and Markets 的差异来自品类边界与是否含消费税。")
src(id="SRC-FRED", type="market_data", name="FRED 利率",
    title="10 年期美国国债收益率",
    url="https://fred.stlouisfed.org/series/DGS10",
    queried_at="2026-12-30T18:00:00+08:00", published_at="2026-12-28", period="2026-12-28",
    locator="DGS10 5.04%",
    coverage=["risk_free_rate"], notes="用于股权成本与折现率下限。")

# ------------------------------------------------------------------ 五年财务
D = {
    2021: dict(rev=38655, cogs=15357, gp=23298, op=10308, np=9771, eps=2.25, cfo=12625,
               cfi=-2765, cff=-6786, capex=1367, div=7252, bb=111, assets=94354, eq=22999,
               nci=1861, cash=9684, ap=14619, taxpay=686, sh=4340, sbc=337, pretax=12425,
               tax=2621, int=1597, da=1452, eqinc=1438),
    2022: dict(rev=43004, cogs=18000, gp=25004, op=10909, np=9542, eps=2.19, cfo=11018,
               cfi=-763, cff=-10250, capex=1484, div=7616, bb=1418, assets=92763, eq=24105,
               nci=1721, cash=9519, ap=15749, taxpay=1203, sh=4350, sbc=356, pretax=11686,
               tax=2115, int=882, da=1260, eqinc=1472),
    2023: dict(rev=45754, cogs=18520, gp=27234, op=11311, np=10714, eps=2.47, cfo=11599,
               cfi=-3349, cff=-8310, capex=1852, div=7952, bb=2289, assets=97703, eq=25941,
               nci=1539, cash=9366, ap=15485, taxpay=1569, sh=4339, sbc=254, pretax=12952,
               tax=2249, int=1527, da=1128, eqinc=1691),
    2024: dict(rev=47061, cogs=18324, gp=28737, op=9992, np=10631, eps=2.46, cfo=6805,
               cfi=2524, cff=-6910, capex=2064, div=8359, bb=1795, assets=100549, eq=24856,
               nci=1516, cash=10828, ap=21712, taxpay=1387, sh=4320, sbc=286, pretax=13086,
               tax=2437, int=1656, da=1075, eqinc=1770),
    2025: dict(rev=47941, cogs=18397, gp=29544, op=13762, np=13107, eps=3.04, cfo=7408,
               cfi=-67, cff=-8140, capex=2112, div=8779, bb=746, assets=104816, eq=32169,
               nci=2106, cash=10270, ap=14813, taxpay=525, sh=4313, sbc=279, pretax=15998,
               tax=2861, int=1654, da=1050, eqinc=2031),
}
DISC = {2021: "2022-02-22", 2022: "2023-02-21", 2023: "2024-02-20", 2024: "2025-02-20",
        2025: "2026-02-20"}

for y, d in D.items():
    p, dd = f"FY{y}", f"{y}-12-31"
    disc = DISC[y]
    add(f"F-{p}-REV", "revenue", "营业收入", d["rev"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-FIN", "SRC-XBRL"), source_field="revenue",
        notes="浓缩液与成品合计的净营业收入。")
    add(f"F-{p}-GP", "gross_profit", "毛利", d["gp"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-FIN", "SRC-XBRL", "SRC-10K"), source_field="gross_profit")
    add(f"F-{p}-OP", "operating_profit", "营业利润", d["op"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-XBRL", "SRC-FIN"), source_field="operating_profit")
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
        notes="现金流量表「购置物业、厂房及设备」支出。")
    add(f"F-{p}-DIV", "dividends_paid", "现金分红", d["div"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-XBRL",), source_field="dividends_paid")
    add(f"F-{p}-BB", "share_repurchase", "股票回购", d["bb"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-XBRL",), source_field="share_repurchase")
    add(f"F-{p}-ASSETS", "total_assets", "总资产", d["assets"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-FIN", "SRC-XBRL"), source_field="total_assets")
    add(f"F-{p}-EQ", "equity_parent", "归母股东权益", d["eq"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-FIN", "SRC-XBRL"), source_field="equity_parent")
    liab = d["assets"] - d["eq"] - d["nci"]
    add(f"F-{p}-LIAB", "total_liabilities", "总负债", liab, "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-FIN", "SRC-XBRL"), status="calculated",
        formula="总资产 − 归母权益 − 少数股东权益",
        inputs=(f"F-{p}-ASSETS", f"F-{p}-EQ"), source_field="total_liabilities",
        notes="同花顺「负债合计」不含少数股东权益，口径一致。")
    add(f"F-{p}-CASH", "cash_and_fvtpl", "现金及等价物", d["cash"], "USD_million", p,
        data_date=dd, disclosed=disc, source_ids=("SRC-XBRL", "SRC-10K"), source_field="cash")
    add(f"F-{p}-AP", "accounts_payable", "应付账款及预提费用", d["ap"], "USD_million", p,
        data_date=dd, disclosed=disc, source_ids=("SRC-10K",), source_field="debt")
    add(f"F-{p}-SH", "diluted_shares", "稀释加权股数", d["sh"], "million_shares", p,
        data_date=dd, disclosed=disc, source_ids=("SRC-XBRL",), source_field="diluted_shares")
    add(f"F-{p}-SBC", "share_based_comp", "股权激励费用", d["sbc"], "USD_million", p,
        data_date=dd, disclosed=disc, source_ids=("SRC-XBRL",), source_field="share_based_comp")
    add(f"F-{p}-PRETAX", "pretax_profit", "税前利润", d["pretax"], "USD_million", p,
        data_date=dd, disclosed=disc, source_ids=("SRC-XBRL",), source_field="pretax_profit")
    add(f"F-{p}-TAX", "income_tax_expense", "所得税费用", d["tax"], "USD_million", p,
        data_date=dd, disclosed=disc, source_ids=("SRC-XBRL",), source_field="income_tax_expense")
    add(f"F-{p}-INT", "interest_expense", "利息费用", d["int"], "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-10K", "SRC-XBRL"), source_field="interest_expense")
    add(f"F-{p}-DA", "depreciation_amortization", "折旧与摊销", d["da"], "USD_million", p,
        data_date=dd, disclosed=disc, source_ids=("SRC-XBRL",), source_field="depreciation_amortization")
    add(f"F-{p}-EQINC", "equity_income", "权益法投资收益", d["eqinc"], "USD_million", p,
        data_date=dd, disclosed=disc, source_ids=("SRC-10K",), source_field="equity_method_investments")

for y, d in D.items():
    p, dd = f"FY{y}", f"{y}-12-31"
    disc = DISC[y]
    add(f"F-{p}-GM", "gross_margin", "毛利率", round(d["gp"] / d["rev"], 4), "ratio", p,
        data_date=dd, disclosed=disc, source_ids=("SRC-XBRL", "SRC-FIN"), status="calculated",
        formula="毛利 ÷ 营业收入", inputs=(f"F-{p}-GP", f"F-{p}-REV"))
    add(f"F-{p}-OM", "operating_margin", "营业利润率", round(d["op"] / d["rev"], 4), "ratio", p,
        data_date=dd, disclosed=disc, source_ids=("SRC-XBRL",), status="calculated",
        formula="营业利润 ÷ 营业收入", inputs=(f"F-{p}-OP", f"F-{p}-REV"))
    add(f"F-{p}-NM", "net_margin", "净利率", round(d["np"] / d["rev"], 4), "ratio", p,
        data_date=dd, disclosed=disc, source_ids=("SRC-XBRL", "SRC-FIN"), status="calculated",
        formula="归母净利 ÷ 营业收入", inputs=(f"F-{p}-NP", f"F-{p}-REV"))
    add(f"F-{p}-D2A", "debt_to_assets", "资产负债率", round((d["assets"] - d["eq"] - d["nci"]) / d["assets"], 4),
        "ratio", p, data_date=dd, disclosed=disc, source_ids=("SRC-FIN", "SRC-XBRL"),
        status="calculated", formula="总负债 ÷ 总资产", inputs=(f"F-{p}-LIAB", f"F-{p}-ASSETS"))
    prev = D.get(y - 1)
    avg_eq = (d["eq"] + prev["eq"]) / 2 if prev else d["eq"]
    add(f"F-{p}-ROE", "roe", "ROE（平均权益）", round(d["np"] / avg_eq, 4), "ratio", p,
        data_date=dd, disclosed=disc, source_ids=("SRC-FIN", "SRC-XBRL"), status="calculated",
        formula="归母净利 ÷ 期初期末平均归母权益",
        inputs=(f"F-{p}-NP", f"F-{p}-EQ") + ((f"F-FY{y-1}-EQ",) if prev else ()))
    ic = d["assets"] - d["cash"] - d["ap"] - d["taxpay"]
    add(f"F-{p}-IC", "invested_capital", "期末投入资本", ic, "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-10K",), status="calculated",
        formula="总资产 − 现金 − 应付账款及预提 − 应付所得税",
        inputs=(f"F-{p}-ASSETS", f"F-{p}-CASH", f"F-{p}-AP"))
    rate = d["tax"] / d["pretax"]
    nopat = round((d["op"] + d["eqinc"]) * (1 - rate), 1)
    add(f"F-{p}-NOPAT", "nopat", "NOPAT（含权益法收益）", nopat, "USD_million", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-10K",), status="calculated",
        formula="（营业利润 ＋ 权益法投资收益）×（1 − 实际税率）",
        inputs=(f"F-{p}-OP", f"F-{p}-EQINC", f"F-{p}-TAX", f"F-{p}-PRETAX"))
    add(f"F-{p}-ROIC", "roic", "ROIC", round(nopat / ic, 4), "ratio", p, data_date=dd,
        disclosed=disc, source_ids=("SRC-10K",), status="calculated",
        formula="NOPAT ÷ 期末投入资本", inputs=(f"F-{p}-NOPAT", f"F-{p}-IC"))

for y in range(2021, 2026):
    add(f"F-FY{y}-ADJ", "adjusted_net_profit", "扣非归母净利润", None, "ratio", f"FY{y}",
        data_date=f"{y}-12-31", disclosed=DISC[y], source_ids=("SRC-10K",),
        status="not_applicable",
        notes="美国 GAAP 无「扣除非经常性损益后净利润」口径，公司仅披露可比（comparable）EPS，故不适用。")

# ------------------------------------------------------------------ 前三季与指引
Q = [("F-9M26-REV", "revenue", "营业收入（前三季）", 39232, "9M2026", "2026-10-02", "2026-10-28"),
     ("F-9M25-REV", "revenue", "营业收入（上年同期前三季）", 36119, "9M2025", "2025-09-26", "2025-10-22"),
     ("F-9M26-OP", "operating_profit", "营业利润（前三季）", 13496, "9M2026", "2026-10-02", "2026-10-28"),
     ("F-9M25-OP", "operating_profit", "营业利润（上年同期前三季）", 11921, "9M2025", "2025-09-26", "2025-10-22"),
     ("F-9M26-NP", "net_profit_parent", "归母净利润（前三季）", 12358, "9M2026", "2026-10-02", "2026-10-28"),
     ("F-9M25-NP", "net_profit_parent", "归母净利润（上年同期前三季）", 10836, "9M2025", "2025-09-26", "2025-10-22"),
     ("F-9M26-EPS", "eps_diluted", "稀释每股收益（前三季）", 2.86, "9M2026", "2026-10-02", "2026-10-28"),
     ("F-9M26-CFO", "cfo", "经营活动现金流（前三季）", 12471, "9M2026", "2026-10-02", "2026-10-28"),
     ("F-9M25-CFO", "cfo", "经营活动现金流（上年同期前三季）", 3652, "9M2025", "2025-09-26", "2025-10-22"),
     ("F-9M26-CAPEX", "capex", "资本开支（前三季）", 1063, "9M2026", "2026-10-02", "2026-10-28"),
     ("F-9M26-DIV", "dividends_paid", "现金分红（前三季）", 6842, "9M2026", "2026-10-02", "2026-10-28"),
     ("F-9M26-BB", "share_repurchase", "股票回购（前三季）", 900, "9M2026", "2026-10-02", "2026-10-28"),
     ("F-9M26-EQINC", "equity_income", "权益法投资收益（前三季）", 1641, "9M2026", "2026-10-02", "2026-10-28"),
     ("F-3Q26-REV", "revenue", "营业收入（第三季度）", 13380, "Q3FY2026", "2026-10-02", "2026-10-28"),
     ("F-3Q26-OP", "operating_profit", "营业利润（第三季度）", 4465, "Q3FY2026", "2026-10-02", "2026-10-28"),
     ("F-3Q26-NP", "net_profit_parent", "归母净利润（第三季度）", 4009, "Q3FY2026", "2026-10-02", "2026-10-28"),
     ("F-3Q26-EPS", "eps_diluted", "稀释每股收益（第三季度）", 0.93, "Q3FY2026", "2026-10-02", "2026-10-28")]
for fid, m, lab, v, per, dd, dz in Q:
    add(fid, m, lab, v, "USD_per_share" if m == "eps_diluted" else "USD_million", per,
        period_type="9M" if per.startswith("9M") else "Q", data_date=dd, disclosed=dz,
        source_ids=("SRC-10Q",), source_field=m)

for fid, m, lab, v, note in [
        ("F-3Q26-ASSETS", "total_assets", "总资产（期末）", 107950, ""),
        ("F-3Q26-EQ", "equity_parent", "归母股东权益（期末）", 37372, "期内因非洲装瓶业务处置前的汇率与重分类变化明显抬升。"),
        ("F-3Q26-DEBT", "interest_bearing_debt", "有息负债（期末）", 41619, "短期借款 73 ＋ 一年内到期长期债务 4,923 ＋ 长期债务 36,623。"),
        ("F-3Q26-CASH", "cash_and_fvtpl", "现金及现金等价物（期末）", 13454, "另有短期投资 2.31 亿、有价证券 29.10 亿。"),
        ("F-3Q26-GW", "goodwill", "商誉", 15408, "年初 154.91 亿；非洲装瓶业务商誉 33.61 亿已转入持有待售。"),
        ("F-3Q26-TM", "trademarks", "无限期商标", 12459, "年初 125.31 亿；BodyArmor 商标 2025 年减值 9.60 亿。"),
        ("F-3Q26-EMI", "equity_method_investments", "权益法投资", 20710, "主要系 CCEP、Coca-Cola FEMSA、Monster 等联营与合营。"),
        ("F-3Q26-HFS", "held_for_sale_assets", "持有待售资产", 6275, "非洲装瓶业务，预计 2026 年第四季度交割。"),
        ("F-3Q26-AR", "accounts_receivable", "应收账款", 3571, ""),
        ("F-3Q26-INV", "inventory", "存货", 4410, ""),
        ("F-3Q26-PPE", "property_plant_equipment", "物业厂房及设备净额", 9485, "累计折旧 90.19 亿。"),
        ("F-3Q26-AP", "accounts_payable", "应付账款及预提费用", 15633, "")]:
    add(fid, m, lab, v, "USD_million", "Q3FY2026", period_type="POINT", data_date="2026-10-02",
        disclosed="2026-10-28", source_ids=("SRC-10Q",), source_field=m, notes=note)

for fid, m, lab, v, unit, note in [
        ("F-FY26-GUIDE-ORG", "guidance_organic_revenue", "FY2026 有机收入增速指引", 0.05,
         "ratio", "Q3 业绩稿上调为「至少 5%」，此前为 5%–6% 区间的低端表述。"),
        ("F-FY26-GUIDE-EPS", "guidance_eps_growth", "FY2026 可比 EPS 增速指引", 0.11, "ratio",
         "含约 3% 汇率顺风、约 1% 并购逆风。"),
        ("F-FY26-GUIDE-TAX", "guidance_tax_rate", "FY2026 有效税率指引", 0.197, "ratio", ""),
        ("F-FY26-GUIDE-FCF", "guidance_fcf", "FY2026 自由现金流指引", 13000, "USD_million",
         "公司口径：经营现金流 ≥152 亿美元、资本开支约 22 亿美元。"),
        ("F-FY27-HEADWIND-REV", "fy2027_revenue_headwind", "FY2027 可比收入并购逆风", -0.08, "ratio",
         "非洲装瓶业务出售完成后，报告收入约 −8% 的并购逆风。"),
        ("F-FY27-HEADWIND-EPS", "fy2027_eps_headwind", "FY2027 可比 EPS 并购逆风", -0.02, "ratio", "")]:
    add(fid, m, lab, v, unit, "FY2026" if "26" in fid else "FY2027", period_type="POINT",
        data_date="2026-10-02", disclosed="2026-10-28", source_ids=("SRC-10Q",),
        source_field="guidance", category="guidance", notes=note)

# ------------------------------------------------------------------ 分部
for code, name, rev, oe in [("EMEA", "欧洲、中东与非洲", 11513, 4298),
                            ("LATAM", "拉丁美洲", 6334, 3742),
                            ("NA", "北美", 19586, 5070),
                            ("AP", "亚太", 5638, 2042),
                            ("BI", "装瓶投资", 5735, 426)]:
    add(f"F-FY2025-SEG-{code}-REV", f"segment_revenue_{code.lower()}", f"{name}营业收入", rev,
        "USD_million", "FY2025", data_date="2025-12-31", disclosed="2026-02-20",
        source_ids=("SRC-10K",), source_field="segment_revenue", category="segment")
    add(f"F-FY2025-SEG-{code}-OE", f"segment_operating_earnings_{code.lower()}", f"{name}营业利润", oe,
        "USD_million", "FY2025", data_date="2025-12-31", disclosed="2026-02-20",
        source_ids=("SRC-10K",), source_field="segment_operating_earnings", category="segment")
add("F-FY2025-SEG-CORP-OE", "segment_operating_earnings_corporate", "公司总部与抵销（营业利润）",
    -1816, "USD_million", "FY2025", data_date="2025-12-31", disclosed="2026-02-20",
    source_ids=("SRC-10K",), source_field="segment_operating_earnings", category="segment")
for code, name, rev, oe in [("EMEA", "欧洲、中东与非洲", 9356, 3739),
                            ("LATAM", "拉丁美洲", 5475, 3367),
                            ("NA", "北美", 15687, 5067),
                            ("AP", "亚太", 4652, 1755),
                            ("BI", "装瓶投资", 4690, 487)]:
    add(f"F-9M26-SEG-{code}-REV", f"segment_revenue_{code.lower()}", f"{name}营业收入（前三季）", rev,
        "USD_million", "9M2026", period_type="9M", data_date="2026-10-02", disclosed="2026-10-28",
        source_ids=("SRC-10Q",), source_field="segment_revenue", category="segment")
    add(f"F-9M26-SEG-{code}-OE", f"segment_operating_earnings_{code.lower()}", f"{name}营业利润（前三季）", oe,
        "USD_million", "9M2026", period_type="9M", data_date="2026-10-02", disclosed="2026-10-28",
        source_ids=("SRC-10Q",), source_field="segment_operating_earnings", category="segment")
add("F-9M26-SEG-CORP-OE", "segment_operating_earnings_corporate", "公司总部与抵销（营业利润，前三季）",
    -919, "USD_million", "9M2026", period_type="9M", data_date="2026-10-02", disclosed="2026-10-28",
    source_ids=("SRC-10Q",), source_field="segment_operating_earnings", category="segment")

# ------------------------------------------------------------------ 汇总与回报
add("F-REV-5Y", "revenue_5y", "五年累计营业收入", sum(d["rev"] for d in D.values()), "USD_million",
    "FY2021-FY2025", period_type="5Y", data_date="2025-12-31", disclosed="2026-02-20",
    source_ids=("SRC-XBRL", "SRC-FIN"), status="calculated", formula="FY2021–FY2025 营业收入合计",
    inputs=tuple(f"F-FY{y}-REV" for y in range(2021, 2026)))
add("F-CFO-5Y", "cfo_5y", "五年累计经营现金流", sum(d["cfo"] for d in D.values()), "USD_million",
    "FY2021-FY2025", period_type="5Y", data_date="2025-12-31", disclosed="2026-02-20",
    source_ids=("SRC-XBRL", "SRC-FIN"), status="calculated", formula="FY2021–FY2025 经营现金流合计",
    inputs=tuple(f"F-FY{y}-CFO" for y in range(2021, 2026)))
add("F-CAPEX-5Y", "capex_5y", "五年累计资本开支", sum(d["capex"] for d in D.values()), "USD_million",
    "FY2021-FY2025", period_type="5Y", data_date="2025-12-31", disclosed="2026-02-20",
    source_ids=("SRC-XBRL", "SRC-FIN"), status="calculated", formula="FY2021–FY2025 资本开支合计",
    inputs=tuple(f"F-FY{y}-CAPEX" for y in range(2021, 2026)))
add("F-FCF-5Y", "fcf_5y", "五年累计自由现金流", sum(d["cfo"] for d in D.values()) - sum(d["capex"] for d in D.values()), "USD_million", "FY2021-FY2025",
    period_type="5Y", data_date="2025-12-31", disclosed="2026-02-20",
    source_ids=("SRC-XBRL", "SRC-FIN"), status="calculated", formula="五年经营现金流 − 五年资本开支",
    inputs=("F-CFO-5Y", "F-CAPEX-5Y"))
add("F-NP-5Y", "net_profit_5y", "五年累计归母净利", sum(d["np"] for d in D.values()), "USD_million",
    "FY2021-FY2025", period_type="5Y", data_date="2025-12-31", disclosed="2026-02-20",
    source_ids=("SRC-XBRL", "SRC-FIN"), status="calculated", formula="FY2021–FY2025 归母净利合计",
    inputs=tuple(f"F-FY{y}-NP" for y in range(2021, 2026)))
add("F-DIV-5Y", "dividends_5y", "五年累计分红", sum(d["div"] for d in D.values()), "USD_million",
    "FY2021-FY2025", period_type="5Y", data_date="2025-12-31", disclosed="2026-02-20",
    source_ids=("SRC-XBRL",), status="calculated", formula="五年分红合计",
    inputs=tuple(f"F-FY{y}-DIV" for y in range(2021, 2026)))
add("F-BB-5Y", "buyback_5y", "五年累计回购", sum(d["bb"] for d in D.values()), "USD_million",
    "FY2021-FY2025", period_type="5Y", data_date="2025-12-31", disclosed="2026-02-20",
    source_ids=("SRC-XBRL",), status="calculated", formula="五年回购合计",
    inputs=tuple(f"F-FY{y}-BB" for y in range(2021, 2026)))
add("F-REV-5Y-CHG", "revenue_change_5y", "五年收入变化", round(47941 / 38655 - 1, 4), "ratio",
    "FY2021-FY2025", period_type="5Y", data_date="2025-12-31", disclosed="2026-02-20",
    source_ids=("SRC-XBRL", "SRC-FIN"), status="calculated",
    formula="FY2025 收入 ÷ FY2021 收入 − 1", inputs=("F-FY2025-REV", "F-FY2021-REV"))
add("F-SHARES-CHG", "share_count_change", "股本变化（FY2021→FY2025）", round(4313 / 4340 - 1, 4),
    "ratio", "FY2021-FY2025", period_type="5Y", data_date="2025-12-31", disclosed="2026-02-20",
    source_ids=("SRC-XBRL",), status="calculated", formula="FY2025 稀释股数 ÷ FY2021 稀释股数 − 1",
    inputs=("F-FY2025-SH", "F-FY2021-SH"))
add("F-TTM-REV", "ttm_revenue", "TTM 营业收入", 51054, "USD_million", "TTM9M2026",
    period_type="TTM", data_date="2026-10-02", disclosed="2026-10-28", source_ids=("SRC-10Q",),
    status="calculated", formula="FY2025 收入 ＋ 9M2026 − 9M2025",
    inputs=("F-FY2025-REV", "F-9M26-REV", "F-9M25-REV"))
add("F-TTM-NP", "ttm_net_profit", "TTM 归母净利", 14629, "USD_million", "TTM9M2026",
    period_type="TTM", data_date="2026-10-02", disclosed="2026-10-28", source_ids=("SRC-10Q",),
    status="calculated", formula="FY2025 归母净利 ＋ 9M2026 − 9M2025",
    inputs=("F-FY2025-NP", "F-9M26-NP", "F-9M25-NP"))
add("F-TTM-EPS", "ttm_eps", "TTM 稀释每股收益", 3.39, "USD_per_share", "TTM9M2026",
    period_type="TTM", data_date="2026-10-02", disclosed="2026-10-28",
    source_ids=("SRC-10Q", "SRC-MKT"), source_field="eps_diluted",
    notes="公司未直接披露 TTM EPS，按 TTM 净利 146.29 亿 ÷ 43.14 亿股约 3.39 美元。")
add("F-FCF-9M26", "fcf_9m", "前三季自由现金流", 11408, "USD_million", "9M2026",
    period_type="9M", data_date="2026-10-02", disclosed="2026-10-28", source_ids=("SRC-10Q",),
    status="calculated", formula="经营现金流 − 资本开支", inputs=("F-9M26-CFO", "F-9M26-CAPEX"))
add("F-INCR-ROIC", "incremental_roic", "增量投入资本回报（2021→2025）", 0.376, "ratio",
    "FY2021-FY2025", period_type="5Y", data_date="2025-12-31", disclosed="2026-02-20",
    source_ids=("SRC-10K",), status="calculated",
    formula="NOPAT 增量 ÷ 投入资本增量（79,208 − 69,365）",
    inputs=("F-FY2025-NOPAT", "F-FY2021-NOPAT", "F-FY2025-IC", "F-FY2021-IC"),
    notes="受应付账款在 2024 年冲高、2025 年回落影响，增量分母被压低，数值偏高；五年平均 ROIC 14.9% 更可靠。")
add("F-ROIC-AVG5", "roic_average_5y", "五年平均 ROIC", 0.149, "ratio", "FY2021-FY2025",
    period_type="5Y", data_date="2025-12-31", disclosed="2026-02-20", source_ids=("SRC-10K",),
    status="calculated", formula="五年 ROIC 算术平均",
    inputs=tuple(f"F-FY{y}-ROIC" for y in range(2021, 2026)))

# ------------------------------------------------------------------ 市场
add("F-MKT-PRICE", "price", "收盘价", PRICE, "USD_per_share", "2026-12-29", period_type="POINT",
    data_date="2026-12-29", disclosed="2026-12-29", source_ids=("SRC-MKT",), source_field="price",
    category="market")
add("F-SHARES-TOTAL", "total_shares", "总股本", TOTAL_SHARES, "million_shares", "2026-12-29",
    period_type="POINT", data_date="2026-12-29", disclosed="2026-12-29", source_ids=("SRC-MKT",),
    source_field="total_shares", category="market", notes="已发行 7,040 百万股，库存股 2,738 百万股，流通 4,302 百万股。")
add("F-MKT-CAP", "market_cap", "总市值", 407390, "USD_million", "2026-12-29", period_type="POINT",
    data_date="2026-12-29", disclosed="2026-12-29", source_ids=("SRC-MKT",),
    source_field="market_cap", category="market")
add("F-MKT-PE", "pe_ttm", "市盈率（TTM）", 27.94, "x", "2026-12-29", period_type="POINT",
    data_date="2026-12-29", disclosed="2026-12-29", source_ids=("SRC-MKT",), source_field="pe_ttm",
    category="market", notes="按 TTM 归母净利 146.29 亿自算约 27.8 倍，与接口值一致。")
add("F-MKT-PB", "pb", "市净率", 10.90, "x", "2026-12-29", period_type="POINT",
    data_date="2026-12-29", disclosed="2026-12-29", source_ids=("SRC-MKT",), source_field="pb",
    category="market", notes="4,073.90 ÷ 373.72 亿期末归母权益。")
add("F-MKT-YIELD", "dividend_yield", "股息率", 0.0224, "ratio", "2026-12-29", period_type="POINT",
    data_date="2026-12-29", disclosed="2026-12-29", source_ids=("SRC-MKT",),
    source_field="dividend_yield", category="market", notes="年化每股股息约 2.12 美元。")
add("F-MKT-52W", "week52_range", "52 周区间", 0, "USD_per_share", "2026-12-29",
    period_type="POINT", data_date="2026-12-29", disclosed="2026-12-29", source_ids=("SRC-MKT",),
    source_field="week52", category="market", notes="65.63–100.01 美元。")
for t, pe, cap in [("PEP", 17.84, 193305), ("MNST", 40.28, 86737), ("KDP", 30.18, 47825),
                   ("STZ", 11.83, 22327)]:
    add(f"F-PEER-{t}-PE", "peer_pe", f"{t} 市盈率（TTM）", pe, "x", "2026-12-29",
        period_type="POINT", data_date="2026-12-29", disclosed="2026-12-29",
        source_ids=("SRC-MKT",), source_field="peer_pe", category="market")
    add(f"F-PEER-{t}-CAP", "peer_market_cap", f"{t} 总市值", cap, "USD_million", "2026-12-29",
        period_type="POINT", data_date="2026-12-29", disclosed="2026-12-29",
        source_ids=("SRC-MKT",), source_field="peer_market_cap", category="market")
add("F-RF", "risk_free_rate", "10 年期美国国债收益率", 0.0504, "ratio", "2026-12-28",
    period_type="POINT", data_date="2026-12-28", disclosed="2026-12-28", source_ids=("SRC-FRED",),
    source_field="risk_free_rate", category="market")
add("F-WACC", "wacc", "加权平均资本成本（基准）", 0.070, "ratio", "2026-12-30",
    period_type="POINT", data_date="2026-12-30", disclosed="2026-12-30",
    source_ids=("SRC-FRED", "SRC-MKT"), source_field="risk_free_rate", category="market",
    notes="股权成本约 7.9%（10 年期美债 5.04% ＋ β 约 0.6 × 风险溢价 4.7%），税后债务成本约 3.6%，债务权重约 3%，加权后约 7.7%；基准取 7.0%，已对宽护城河与低β给予让步。")

# ------------------------------------------------------------------ 行业
add("F-MKT-SOFT-2026", "market_size", "全球软饮市场规模（2026）", 740600, "USD_million", "FY2026",
    period_type="POINT", data_date="2026-12-01", disclosed="2026-12-01", source_ids=("SRC-RM",),
    source_field="market_size", category="industry",
    notes="Research and Markets 口径：软饮 2026 年 7,406 亿美元、销量 4,276 亿升；2027—2032 年金额 CAGR 4.93%、销量 CAGR 2.9%。")
add("F-MKT-NARTD-2026", "market_size", "全球非酒精饮料终端销售额（2026）", 1160000, "USD_million",
    "FY2026", period_type="POINT", data_date="2026-12-29", disclosed="2026-12-29",
    source_ids=("SRC-MORDOR",), source_field="market_size", category="industry",
    notes="Mordor 口径：按最终消费者售价计（含消费税）1.16 万亿美元，2032 年 1.43 万亿；销量 2027 年 1.13 万亿升、2032 年 1.23 万亿升。")
add("F-MKT-SOFT-2025-IMARC", "market_size", "全球软饮市场规模（2025，IMARC 口径）", 653400,
    "USD_million", "FY2025", period_type="POINT", data_date="2025-12-31", disclosed="2026-10-30",
    source_ids=("SRC-IMARC",), source_field="market_size", category="industry",
    notes="第三方交叉核对：2025 年 6,534 亿美元、2026—2034 年 CAGR 3.54%、北美份额 35.5%。")
add("F-MKT-VOLUME", "market_volume", "全球软饮销量（2026）", 427600, "million_liters", "FY2026",
    period_type="POINT", data_date="2026-12-01", disclosed="2026-12-01", source_ids=("SRC-RM",),
    source_field="market_volume", category="industry")
add("F-MKT-CARB-SHARE", "category_share", "碳酸饮料占软饮市场比重（2026）", 0.4527, "ratio",
    "FY2026", period_type="POINT", data_date="2026-12-01", disclosed="2026-12-01",
    source_ids=("SRC-RM",), source_field="category_share", category="industry")
add("F-KO-SYSTEM-CASES", "system_unit_cases", "可口可乐系统全球单箱销量（2025）", 33800,
    "million_unit_cases", "FY2025", period_type="POINT", data_date="2025-12-31", disclosed="2026-12-01",
    source_ids=("SRC-RM",), source_field="market_size", category="industry",
    notes="338 亿箱，碳酸饮料占 69%、美国占 16%；该数据引自第三方汇总，与公司 10-K 的口径（未披露绝对箱数）不同，仅用于规模参照。")
add("F-KO-REV-SHARE", "revenue_share_of_market", "可口可乐收入占软饮市场比重（2025，示意）", 0.0647,
    "ratio", "FY2025", period_type="POINT", data_date="2025-12-31", disclosed="2026-12-01",
    source_ids=("SRC-RM", "SRC-XBRL"), source_field="market_size", category="industry",
    notes="479.41 ÷ 7,406 = 6.5%，但公司收入是浓缩液与成品批发价、市场口径是零售终端价，两者不可直接相加，仅表示量级。")

# ------------------------------------------------------------------ 产品 / 关系 / 内部人
PACK = {}
PACK["products"] = [
    {"id": "P-PRODUCT-001", "name": "可口可乐商标饮料（经典、零度、健怡等）", "type": "浓缩液与成品",
     "use": "全球即饮碳酸饮料", "charging_model": "向装瓶商销售浓缩液，按箱计价；部分市场自营装瓶",
     "revenue_contribution": None, "evidence_period": "FY2025", "status": "reported",
     "source_ids": ["SRC-10K"],
     "notes": "Trademark Coca-Cola 占海外单箱销量的 48%；碳酸饮料占系统销量 69%。"},
    {"id": "P-PRODUCT-002", "name": "水、运动饮料与咖啡茶（Dasani、Powerade、Costa 等）", "type": "浓缩液与成品",
     "use": "非碳酸即饮饮料", "charging_model": "浓缩液按箱计价，部分品类为成品销售",
     "revenue_contribution": None, "evidence_period": "FY2025", "status": "reported",
     "source_ids": ["SRC-10K"], "notes": "非碳酸饮料占系统单箱销量约 31%，是公司拉平碳酸品类波动的第二支柱。"},
    {"id": "P-PRODUCT-003", "name": "果汁、乳品与植物基（Minute Maid、fairlife 等）", "type": "成品与浓缩液",
     "use": "家庭与即饮营养饮品", "charging_model": "成品销售为主，fairlife 为全资子公司",
     "revenue_contribution": None, "evidence_period": "FY2025", "status": "reported",
     "source_ids": ["SRC-10K", "SRC-10Q"],
     "notes": "fairlife 2025 年 3 月支付 61 亿美元或有对价尾款，累计对价负债 61.73 亿美元，是当年 CFO 被压低的主因之一。"},
    {"id": "P-PRODUCT-004", "name": "装瓶投资（Coca-Cola Consolidated、CCEP、非洲装瓶等股权）", "type": "控股与参股装瓶",
     "use": "控制关键市场的生产与分销", "charging_model": "按持股比例合并或权益法核算",
     "revenue_contribution": 0.1196, "evidence_period": "FY2025", "status": "reported",
     "source_ids": ["SRC-10K", "SRC-10Q"],
     "notes": "装瓶投资分部 FY2025 收入 57.35 亿、营业利润 4.26 亿（7.4%）；非洲装瓶业务 2026 年转入持有待售，2026Q4 交割。"},
    {"id": "P-PRODUCT-005", "name": "浓缩液生产与品牌授权", "type": "品牌授权",
     "use": "向全球装瓶伙伴授权商标与浓缩液配方", "charging_model": "浓缩液加价 ＋ 品牌授权费，几乎无成品库存",
     "revenue_contribution": None, "evidence_period": "FY2025", "status": "reported",
     "source_ids": ["SRC-10K"],
     "notes": "五大装瓶伙伴含 FEMSA、CCEP、Coca-Cola HBC；浓缩液模式的毛利率 61.6%，是 30% 营业利润率的来源。"},
]
PACK["relationships"] = [
    {"id": "REL-BOTTLERS", "subject": "The Coca-Cola Company", "counterparty": "全球装瓶伙伴（CCEP、Coca-Cola FEMSA、Coca-Cola HBC 等）",
     "relation": "channel", "confirmed": True, "evidence_period": "FY2025", "status": "active",
     "evidence": "10-K 披露浓缩液销售给装瓶伙伴、由其完成灌装与分销；五大装瓶伙伴含 FEMSA、CCEP、CCHBC",
     "source_ids": ["SRC-10K"], "notes": "公司不直接面对多数终端消费者，渠道议价与装瓶商资本开支决定铺货速度。"},
    {"id": "REL-RETAIL", "subject": "The Coca-Cola Company", "counterparty": "全球零售与餐饮客户（商超、便利店、快餐连锁）",
     "relation": "customer", "confirmed": False, "evidence_period": "FY2025", "status": "active",
     "evidence": "10-K 只按渠道类别描述客户结构，未披露单一客户收入占比",
     "source_ids": ["SRC-10K"], "notes": "餐饮渠道（含麦当劳等）是销量与品牌曝光的核心场景，具体合同未披露。"},
    {"id": "REL-SUPPLIER", "subject": "The Coca-Cola Company", "counterparty": "甜味剂、铝罐与浓缩液原料供应商",
     "relation": "supplier", "confirmed": False, "evidence_period": "FY2025", "status": "active",
     "evidence": "10-K 只按类别描述原料与包装成本风险（高果糖浆、铝、树脂、咖啡豆），未点名供应商与采购金额",
     "source_ids": ["SRC-10K"], "notes": "原材料价格与关税会直接进入浓缩液成本；公司不披露单一供应商依赖度。"},
    {"id": "REL-MONSTER", "subject": "The Coca-Cola Company", "counterparty": "Monster Beverage Corporation",
     "relation": "partner", "confirmed": True, "evidence_period": "FY2025", "status": "active",
     "evidence": "公司持有 Monster 少数股权并按权益法核算，同时负责其部分国际分销",
     "source_ids": ["SRC-10K"], "notes": "能量饮料高增长赛道由参股而非自营覆盖，权益法收益是利润表的重要补充。"},
]
PACK["insider_transactions"] = [
    {"id": "INS-0001", "person": "QUINCEY JAMES", "role": "executive", "action": "decrease",
     "status": "executed", "nature": "active", "executed_at": "2025-05-30", "disclosed_at": "2025-05-30",
     "shares": 266403, "price": 72.08, "currency": "USD", "source_ids": ["SRC-F4"],
     "notes": "时任董事长兼 CEO，当日 4 笔合计 26.64 万股；窗口内累计减持 275.59 万股、约 2.11 亿美元。"},
    {"id": "INS-0002", "person": "QUINCEY JAMES", "role": "executive", "action": "decrease",
     "status": "executed", "nature": "active", "executed_at": "2026-02-19", "disclosed_at": "2026-02-19",
     "shares": 150000, "price": 78.5, "currency": "USD", "source_ids": ["SRC-F4"],
     "notes": "卸任 CEO 前减持；2026-03-31 起转任执行董事长。"},
    {"id": "INS-0003", "person": "BRAUN HENRIQUE", "role": "executive", "action": "decrease",
     "status": "executed", "nature": "active", "executed_at": "2026-11-27", "disclosed_at": "2026-11-27",
     "shares": 93887, "price": 97.21, "currency": "USD", "source_ids": ["SRC-F4"],
     "notes": "现任 CEO，上任 8 个月内两笔合计 9.39 万股、约 913 万美元，成交价 97.13–97.39 美元。"},
    {"id": "INS-0004", "person": "MURPHY JOHN", "role": "executive", "action": "decrease",
     "status": "executed", "nature": "active", "executed_at": "2026-07-31", "disclosed_at": "2026-07-31",
     "shares": 152483, "price": 87.31, "currency": "USD", "source_ids": ["SRC-F4"],
     "notes": "CFO，卸任 CFO 当日单笔减持 15.25 万股、约 1,331 万美元；次日起来兼任北美业务临时负责人。"},
    {"id": "INS-0005", "person": "MANN JENNIFER", "role": "executive", "action": "decrease",
     "status": "executed", "nature": "active", "executed_at": "2026-07-31", "disclosed_at": "2026-07-31",
     "shares": 60000, "price": 87.3, "currency": "USD", "source_ids": ["SRC-F4"],
     "notes": "北美运营总裁，离职当日减持；2026-06-25 已通知离职，8 月 1 日起转任高级顾问至 2027-04-30。"},
    {"id": "INS-0006", "person": "LEVCHIN MAX", "role": "director", "action": "increase",
     "status": "executed", "nature": "active", "executed_at": "2025-10-23", "disclosed_at": "2025-10-23",
     "shares": 9500, "price": 70.0, "currency": "USD", "source_ids": ["SRC-F4"],
     "notes": "董事，窗口内唯一买入方向；两日合计 14,267 股、约 100 万美元。"},
]
add("F-INS-SELL-SH", "insider_sell_shares", "窗口内内部人卖出股数", 5749013, "shares",
    "2023-12-05—2026-12-08", period_type="POINT", data_date="2026-12-08", disclosed="2026-12-08",
    source_ids=("SRC-F4",), source_field="insider_transactions", category="governance",
    notes="卖出 107 笔；其中 Quincey 275.59 万股、Murphy 47.03 万股、Braun 21.69 万股。")
add("F-INS-SELL-VAL", "insider_sell_value", "窗口内内部人卖出金额", 439.7, "USD_million",
    "2023-12-05—2026-12-08", period_type="POINT", data_date="2026-12-08", disclosed="2026-12-08",
    source_ids=("SRC-F4",), source_field="insider_transactions", category="governance",
    notes="按成交价×股数估算。")
add("F-INS-BUY-SH", "insider_buy_shares", "窗口内内部人买入股数", 14267, "shares",
    "2023-12-05—2026-12-08", period_type="POINT", data_date="2026-12-08", disclosed="2026-12-08",
    source_ids=("SRC-F4",), source_field="insider_transactions", category="governance",
    notes="公开市场买入 3 笔，全部来自董事 Max Levchin（2025-10-23/24），约 100 万美元。")

PACK["insider_coverage"] = {
    "status": "complete",
    "start_date": "2023-12-05",
    "end_date": "2026-12-30",
    "source_ids": ["SRC-F4"],
    "scope": "董事、高管及其直接持股的公开市场与衍生品交易（A/F/S/M/DM/DA/G 各类代码）",
    "no_records_statement": "覆盖 2023-12 至 2026-12 的 202 份 Form 4、282 条交易行：公开市场买入（P）3 笔合计 14,267 股（约 100 万美元，均为董事 Max Levchin），卖出（S）107 笔合计 5,749,013 股、约 4.397 亿美元；授予（A/G）、行权（M）、代扣（F/DM/DA）不计入主动交易。",
    "limitation": "Form 4 只覆盖内部人本人及其直接/间接持股；Berkshire Hathaway 等 5% 以上股东的 13D/G 变动、以及公司自身回购不在本次检索范围。"}

# ------------------------------------------------------------------ 股权与治理
for fid, lab, v, note in [
        ("F-OWN-BRK", "Berkshire Hathaway 持股比例", 0.0929, "4 亿股，通过子公司持有，截至 2025-12-31。"),
        ("F-OWN-VG", "Vanguard 持股比例", 0.0861, "370,726,586 股。"),
        ("F-OWN-BLK", "BlackRock 持股比例", 0.0728, "313,228,689 股。")]:
    add(fid, "ownership_ratio", lab, v, "ratio", "FY2025", period_type="POINT",
        data_date="2025-12-31", disclosed="2026-03-16", source_ids=("SRC-DEF14A",),
        source_field="ownership", category="governance", notes=note)
add("F-OWN-STRUCT", "ownership_structure", "股权结构性质（无控股股东）", 0, "count", "FY2025",
    period_type="POINT", data_date="2025-12-31", disclosed="2026-03-16", source_ids=("SRC-DEF14A",),
    source_field="ownership", category="governance",
    notes="单一普通股类别，无双层股权；最大股东 Berkshire 9.29%，无任何股东持股超过 10%，无控股股东与实际控制人，非国有控股。")
add("F-BOARD-SIZE", "board_size", "董事会人数（2026 年候选人）", 12, "count", "FY2026",
    period_type="POINT", data_date="2026-03-16", disclosed="2026-03-16", source_ids=("SRC-DEF14A",),
    source_field="board", category="governance",
    notes="12 名候选人，除 Quincey 与 Braun 外均为纽交所规则下的独立董事；采用多数票当选与辞职承诺、股东代理准入（proxy access）与召开特别会议权。")
add("F-CEO-CHANGE", "ceo_transition", "CEO 更替（2026-03-31 生效）", 1, "count", "Q1FY2026",
    period_type="POINT", data_date="2026-03-31", disclosed="2026-03-16",
    source_ids=("SRC-DEF14A",), source_field="ceo_transition", category="governance",
    notes="Henrique Braun 2026-03-31 接任 CEO，Quincey 转执行董事长，董事长与 CEO 职务分离；Braun 年薪 145 万美元、年度激励目标 200%。")
add("F-MGMT-EXIT", "management_change", "北美运营总裁离职（2026-07-31）", 1, "count", "Q3FY2026",
    period_type="POINT", data_date="2026-07-31", disclosed="2026-06-25", source_ids=("SRC-8K",),
    source_field="management_change", category="governance",
    notes="Jennifer Mann 卸任，CFO John Murphy 自 2026-08-01 起兼任北美业务临时负责人，管理层在 CEO 交接年出现关键岗位空缺。")

# ------------------------------------------------------------------ 税务诉讼与一次性事项
add("F-TAX-DEPOSIT", "tax_litigation", "IRS 税款保证金（2024-09-10 缴纳）", 6000, "USD_million",
    "FY2024", period_type="POINT", data_date="2024-09-10", disclosed="2025-02-20",
    source_ids=("SRC-10K",), source_field="tax_litigation", category="risk",
    notes="2007–2009 年转让定价争议，税务法院 2024-08-02 裁定补税 27 亿、含利息合计 60 亿，公司全额缴纳并停息；2025 年末应收利息 3.85 亿。")
add("F-TAX-3M", "tax_litigation_precedent", "第八巡回法院 3M 案判决（2025-10-01）", 1, "count",
    "FY2025", period_type="POINT", data_date="2025-10-01", disclosed="2026-02-20",
    source_ids=("SRC-10K",), source_field="tax_litigation", category="risk",
    notes="第八巡回法院推翻税务法院对 blocked-income 法规的支持，公司称「高度支持我方立场」；若最终胜诉可退回全部或部分 60 亿美元。")
add("F-BODYARMOR", "impairment", "BodyArmor 商标减值（2025）", 960, "USD_million", "FY2025",
    period_type="POINT", data_date="2025-12-31", disclosed="2026-02-20",
    source_ids=("SRC-10K",), source_field="impairment", category="risk",
    notes="2024 年另有 41.63 亿美元其他营业费用（含 BodyArmor 商誉与商标减值），使当年营业利润率降至 21.2%。")
add("F-HFS-AFRICA", "held_for_sale_assets", "非洲装瓶业务持有待售资产", 6275, "USD_million",
    "Q3FY2026", period_type="POINT", data_date="2026-10-02", disclosed="2026-10-28",
    source_ids=("SRC-10Q",), source_field="held_for_sale_assets", category="operating",
    notes="2025 年末 53.42 亿美元；商誉 33.61 亿随之转出；预计 2026Q4 交割，带来约 8% 的收入并购逆风。")
add("F-FAIRLIFE", "contingent_consideration", "fairlife 或有对价尾款（2025-03 支付）", 6100,
    "USD_million", "FY2025", period_type="POINT", data_date="2025-03-31", disclosed="2026-02-20",
    source_ids=("SRC-10K",), source_field="debt", category="financial",
    notes="累计对价负债 61.73 亿美元；与 2024 年 60 亿美元税款保证金一起，构成 2024—2025 年 CFO 被压低的两项一次性现金流出。")

# ------------------------------------------------------------------ 估值
PACK["valuation"] = {
    "as_of_date": AS_OF, "ticker": "KO", "exchange": "NYSE", "security_class": "common_stock",
    "method": "fcff", "currency": "USD", "unit": "USD_million",
    "benchmark_scenario": "base", "required_discount": 0.3,
    "scenarios": {}, "sensitivity": MODEL["sensitivity"],
    "reverse_dcf": MODEL["reverse_dcf"], "owner_earnings": MODEL["owner_earnings"],
    "margin_basis": (f"以概率加权权益价值 {MODEL['weighted_equity']/100:.0f} 亿美元为基准，要求 30% 折价作安全边际，"
                     f"对应整体估值上限约 {MODEL['cap_30pct']/100:.0f} 亿美元（每股约 {MODEL['cap_30pct_per_share']:.0f} 美元）；"
                     f"基准情景权益价值 {MODEL['base']['equity_value']/100:.0f} 亿美元，对应每股 {MODEL['base']['per_share']:.0f} 美元。"),
}
for k in ("bear", "base", "bull"):
    s = MODEL[k]
    PACK["valuation"]["scenarios"][k] = {
        "cash_flows": [{"years": f["years"], "amount": f["amount"]} for f in s["cash_flows"]],
        "discount_rate": s["discount_rate"],
        "terminal": s["terminal"],
        "terminal_share": s["terminal_share"],
        "equity_adjustments": s["equity_adjustments"],
        "probability": s["probability"],
        "equity_value": s["equity_value"],
        "per_share": s["per_share"],
        "note": {"bear": "量价转负、利润率回落至 28% 附近、折现率 7.5%",
                 "base": "有机收入中个位数增长、利润率缓慢升至 31.5%、折现率 7.0%",
                 "bull": "新兴市场放量、利润率升至 33.3%、折现率 6.6%"}[k]}

PACK["quote"] = {"market_cap": 407390 * 10**6, "price": PRICE, "currency": "USD",
                 "as_of": "2026-12-29T16:03:51-05:00", "ticker": "KO", "exchange": "NYSE",
                 "security_class": "common_stock", "source_ids": ["SRC-MKT"],
                 "notes": "纽约证券交易所收盘价；总股本 43.02 亿股（已发行 70.40 亿股减库存股 27.38 亿股）。"}

PACK["price_assessment"] = {
    "verdict": "unattractive",
    "reason": (f"概率加权权益价值 {MODEL['weighted_equity']/100:.0f} 亿美元，比 {MODEL['assumptions']['price']:.2f} 美元对应的 "
               f"{MODEL['assumptions']['cap']/100:.0f} 亿美元总市值低约 {abs(MODEL['expected_return'])*100:.0f}%，"
               f"期望回报 {MODEL['expected_return']*100:.1f}%；即使乐观情景也只有每股 {MODEL['bull']['per_share']:.0f} 美元，"
               f"较现价低 {abs(MODEL['bull']['upside'])*100:.0f}%。现价对应约 30 倍 TTM 自由现金流（134 亿美元），"
               "隐含长期要求回报率只有 6% 出头，比 10 年期美债 5.04% 高不足 1.5 个百分点，没有为销量下滑、糖税扩围与"
               "税务诉讼尾部风险留下补偿。生意质量没有问题，价格已经把「类债资产」的溢价打满。")}

PACK["research"] = {"company_name": "The Coca-Cola Company", "ticker": "KO", "exchange": "NYSE",
                    "security_class": "common_stock", "currency": "USD", "unit": "USD_million",
                    "accounting_standard": "US GAAP", "as_of_date": AS_OF,
                    "financials_through": "2026-10-02", "market_data_as_of": "2026-12-29T16:03:51-05:00",
                    "delivery_mode": "complete", "industry": "软饮料与必需消费品",
                    "fiscal_year_end": "12-31", "latest_period": "9M2026"}

PACK["assumptions"] = [
    {"id": "A-01", "name": "折现率（WACC）", "scenario": "all",
     "value": "基准 7.0%、悲观 7.5%、乐观 6.6%",
     "basis": "股权成本约 7.9%（10 年期美债 5.04% ＋ β 0.6 × 风险溢价 4.7%），税后债务成本 3.6%，债务权重 3%；基准取 7.0%，低于公式值，已对品牌稳定性让步",
     "source_ids": ["SRC-FRED", "SRC-MKT"]},
    {"id": "A-02", "name": "永续增速", "scenario": "all", "value": "2.0%–2.75%，基准 2.5%",
     "basis": "与美国长期名义 GDP 及全球软饮销量 2.9% 的长期增速匹配", "source_ids": ["SRC-RM"]},
    {"id": "A-03", "name": "情景概率", "scenario": "all", "value": "悲观 30%、基准 45%、乐观 25%",
     "basis": "销量已连续多年低增长、糖税与健康趋势偏逆风，按风险方向主观赋值",
     "source_ids": ["SRC-10Q"]},
    {"id": "A-04", "name": "税率", "scenario": "all", "value": "19.7%",
     "basis": "公司 2026 年指引的有效税率", "source_ids": ["SRC-10Q"]},
    {"id": "A-05", "name": "资本开支", "scenario": "all", "value": "营业收入的 4.3%",
     "basis": "FY2026 指引约 22 亿美元 ÷ 收入 512.9 亿", "source_ids": ["SRC-10Q"]},
    {"id": "A-06", "name": "折旧摊销", "scenario": "all", "value": "营业收入的 2.1%",
     "basis": "FY2025 为 10.50 亿占 2.2%，逐年小幅下降", "source_ids": ["SRC-XBRL"]},
    {"id": "A-07", "name": "营运资本占用", "scenario": "all", "value": "收入增量的 2%",
     "basis": "应付账款与预提的波动会掩盖真实占用，按低比例保守处理", "source_ids": ["SRC-10Q"]},
    {"id": "A-08", "name": "权益法投资收益", "scenario": "all", "value": "2026 年 22 亿美元、年增 3%",
     "basis": "9M2026 为 16.41 亿美元，同比继续增长；按税后现金计入 FCFF", "source_ids": ["SRC-10Q"]},
]
PACK["conflicts"] = [
    {"id": "C-01", "topic": "FY2026 收入口径", "detail": "9M2026 收入同比 +9%，但有机增长仅 +7%（量 +6%、价/组合 +1%、汇率 +2%、结构 −1%）。",
     "source_ids": ["SRC-10Q"], "resolution_status": "resolved",
     "resolution": "正文一律区分「报告增长」与「有机增长」，估值用有机增长口径。"},
    {"id": "C-02", "topic": "自由现金流", "detail": "FY2026 指引 FCF ≥130 亿美元，但 9M2026 CFO 124.71 亿中含工作资本释放，2024—2025 年则被 60 亿税款保证金与 61 亿 fairlife 对价压低。",
     "source_ids": ["SRC-10Q", "SRC-10K"], "resolution_status": "resolved",
     "resolution": "估值不用报告 CFO，改用正常化 FCFF（NOPAT ＋ 折旧摊销 − 资本开支 − 营运资本增量 ＋ 权益法税后收益）。"},
    {"id": "C-03", "topic": "市场规模", "detail": "软饮 2026 年 7,406 亿美元（Research and Markets）与 2025 年 6,534 亿美元（IMARC）差异约 13%，来自品类边界与是否含消费税。",
     "source_ids": ["SRC-RM", "SRC-IMARC"], "resolution_status": "resolved",
     "resolution": "正文并列两个口径并说明差异，不把单一数字当作精确值；公司收入占市场比重只作量级示意。"},
]
PACK["institution_forecasts"] = [
    {"id": "IF-GAP-001", "kind": "gap", "institution": None, "period": "FY2027", "metric": "eps",
     "value": None, "source_ids": [],
     "notes": "本次未取得可核验的卖方一致预期（缺少样本数、预测期与口径说明），报告不展示一致预期，三情景全部由公司指引与自建假设推出。"}]

PACK["schema_version"] = "1.0.0"
PACK["meta"] = {"as_of_date": AS_OF, "ticker": "KO", "company": "The Coca-Cola Company",
                "exchange": "NYSE", "currency": "USD", "unit": "USD_million",
                "fiscal_year_end": "12-31", "latest_period": "9M2026",
                "facts_count": len(FACTS), "sources_count": len(SOURCES)}
PACK["facts"] = FACTS
PACK["sources"] = SOURCES
json.dump(PACK, open("facts.json", "w"), ensure_ascii=False, indent=1)
print("facts", len(FACTS), "sources", len(SOURCES))
