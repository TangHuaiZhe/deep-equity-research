import json

P = "research/000858/2026-12-15/facts.json"
d = json.load(open(P))

d["research"].update({
    "market_data_as_of": "2026-12-15T15:00:00+08:00",
    "listed_at": "1998-04-27",
    "security_class": "ordinary",
    "limitations": [],
})

def S(i, typ, name, title, url, pub, period, locator, coverage=None):
    return {"id": i, "type": typ, "name": name, "title": title, "url": url,
            "queried_at": "2026-12-15T10:30:00+08:00", "published_at": pub,
            "period": period, "locator": locator, "coverage": coverage}

PDF = "https://pdf.dfcfw.com/pdf/H2_{}_1.pdf"
d["sources"] = [
    S("SRC-AR-2025", "annual_report", "巨潮资讯网/东方财富公告库", "五粮液 2025 年年度报告",
      PDF.format("AN202604301821851584"), "2026-04-30", "FY2025",
      "合并利润表、资产负债表、现金流量表、经营数据、分部与关联交易章节", "全文 170,417 字已解析"),
    S("SRC-RESTATE", "announcement", "东方财富公告库", "五粮液关于前期会计差错更正的公告（2026/第 011 号）",
      PDF.format("AN202604301821851560"), "2026-04-30", "2025Q1-2025Q3",
      "更正金额表、更正原因说明、对资产负债表与利润表的影响", "全文"),
    S("SRC-Q3-2026", "quarterly_report", "东方财富公告库", "五粮液 2026 年第三季度报告",
      PDF.format("AN202610271831037454"), "2026-10-27", "2026Q1-Q3",
      "合并资产负债表、利润表、现金流量表", "全文"),
    S("SRC-H1-2026", "semi_report", "东方财富公告库", "五粮液 2026 年半年度报告",
      None, "2026-08-28", "2026H1",
      "前五名客户、关联方存款、监管商品余额、分部数据", "正文段落已解析为 2026-h1.txt"),
    S("SRC-GOV-2026", "announcement", "东方财富公告库", "五粮液关于董事长被留置及后续董事长变更的公告",
      PDF.format("AN202602281820143891"), "2026-02-28", "2026-02 至 2026-06",
      "2026-02-28 留置公告；2026-06-26 董事长变更公告 AN202606261824706788", "全文"),
    S("SRC-BUYBACK", "company_filing", "东方财富公告库", "五粮液回购股份方案、报告书与进展公告",
      PDF.format("AN202612021832306701"), "2026-12-02", "2026-04 至 2026-11",
      "方案 AN202604301821851578、报告书 AN202605201822502214、11 月进展", "全文"),
    S("SRC-HOLD-2026", "company_filing", "东方财富公告库", "五粮液关于股东增持计划实施完毕暨增持结果的公告",
      PDF.format("AN202611061831502993"), "2026-11-06", "2026-05 至 2026-11",
      "增持数量、金额、完成后持股比例", "全文"),
    S("SRC-HOLD-2025", "company_filing", "东方财富公告库", "五粮液关于股东增持计划实施完毕的公告",
      PDF.format("AN202510101759664958"), "2025-10-10", "2025-04 至 2025-09",
      "增持数量与金额", "全文"),
    S("SRC-DIV", "announcement", "东方财富公告库", "五粮液 2025 年度与 2025 年中期利润分配实施公告",
      PDF.format("AN202607091826850562"), "2026-07-09", "FY2025",
      "每股派息、现金分红总额；中期分红公告 AN202512101797659481", "全文"),
    S("SRC-RETURN-PLAN", "announcement", "东方财富公告库", "五粮液 2024-2026 年度股东回报规划",
      PDF.format("AN202410301640610528"), "2024-10-30", "2024-2026",
      "每年现金分红不低于当年归母净利润 70% 且不低于 200 亿元（含税）", "全文"),
    S("SRC-BOARD-1205", "announcement", "东方财富公告库", "五粮液董事会决议公告（2026-12-04）",
      PDF.format("AN202612041832387663"), "2026-12-04", "2026-12",
      "2026 年投资计划 13.39 亿元、门户区项目可研调整、向安吉物流采购物流服务", "全文"),
    S("SRC-AUDITOR", "announcement", "东方财富公告库", "五粮液关于变更签字注册会计师的公告",
      PDF.format("AN202612021832306706"), "2026-12-02", "2026-12",
      "签字注册会计师变更", "全文"),
    S("SRC-FIN-001", "financial_skill", "同花顺 iFinD（mcp__ifind__get_security_indicators）",
      "五粮液 2021-2026Q3 财务字段查询", None, None, "FY2021-FY2026Q3",
      "2026-12-15 多次查询：利润表、资产负债表、现金流量表、ROE、资产负债率",
      ["revenue","net_profit_parent","gross_margin","roe","cfo","cfi","cff","capex","depreciation_amortization",
       "dividends_paid","operating_profit","finance_expense","interest_income","income_tax","total_assets",
       "total_liabilities","equity_parent","cash","adjusted_net_profit","net_margin","debt_to_assets",
       "inventory","contract_liabilities","buyback_shares"]),
    S("SRC-MKT-001", "financial_skill", "同花顺 iFinD（mcp__ifind__get_security_indicators）",
      "五粮液 2026-12-15 行情与估值", None, None, "2026-12-15",
      "收盘价、总市值、PE(TTM)、PB、总股本、Beta、波动率",
      ["share_price","market_cap","pe_ttm","pb","shares_outstanding","beta_60m"]),
    S("SRC-FC-001", "broker_report", "东方财富研报数据库（reportapi.eastmoney.com）",
      "五粮液机构盈利预测 2025-09 至 2026-12", None, "2026-12-05", "FY2026-FY2028",
      "共 30 篇研报 EPS 序列；最新四家：国信、万联、东吴、华鑫", "覆盖度统计"),
    S("SRC-IND-001", "official_statistics", "国家统计局 / 中国酒业协会（年报引用）",
      "白酒产量、销售收入与利润总额", "https://data.stats.gov.cn/", "2026-11-20", "2025-2026",
      "2026 年 1-10 月产量 259.2 万千升；2025 年产量 354.9 万千升、销售收入 5,724 亿元", "月度与年度"),
    S("SRC-PRICE-001", "market_price", "同花顺 iFinD 现货报价 / 新浪酒价内参",
      "第八代普五批价与终端零售价", None, "2026-12-14", "2026-12",
      "iFinD 行情价 740 元/瓶；新浪零售均价 778 元/瓶", "日频"),
    S("SRC-PEER-001", "financial_skill", "同花顺 iFinD",
      "茅台、汾酒、泸州老窖、古井贡酒 2025 年财务", None, None, "FY2025",
      "营业收入、归母净利润、毛利率、ROE",
      ["peer_revenue","peer_net_profit","peer_gross_margin","peer_roe"]),
    S("SRC-NEWS-2026", "news", "财经媒体报道与公司回应",
      "2027 财年开票折扣与五粮液会员店上线", None, "2026-12-13", "2026-12",
      "开票价 900 元、出厂价 1,019 元不变；会员店挂牌 870 元、到手 820 元", "媒体转述 + 公司回应"),
]

F = []
def f(i, metric, label, value, period="FY2025", ptype="FY", date="2025-12-31",
      disc="2026-04-30", src=("SRC-FIN-001",), field=None, cat="financial", unit="CNY_million"):
    F.append({"id": i, "category": cat, "metric": metric, "label": label, "value": value,
              "unit": unit, "period": period, "period_type": ptype, "data_date": date,
              "disclosed_at": disc, "source_ids": list(src), "source_field": field or metric,
              "status": "reported", "confidence": "high"})

FY = {
 2021: dict(rev=662.09, np=233.77, gm=75.35, roe=25.30, cfo=267.75, capex=15.39, da=9.17, div=108.74,
            op=325.52, fin=-17.32, ii=18.01, tax=79.43, ta=1356.21, cash=823.36, tl=342.29, eq=990.69,
            cfi=-14.97, cff=-112.69, ded=233.28),
 2022: dict(rev=739.69, np=266.91, gm=75.42, roe=25.28, cfo=244.31, capex=17.81, da=9.65, div=126.81,
            op=371.74, fin=-20.26, ii=20.76, tax=91.33, ta=1527.15, cash=923.58, tl=360.31, eq=1140.25,
            cfi=-17.16, cff=-131.05, ded=266.63),
 2023: dict(rev=832.72, np=302.11, gm=75.79, roe=25.06, cfo=417.42, capex=29.57, da=9.82, div=158.94,
            op=420.04, fin=-24.73, ii=24.88, tax=103.92, ta=1654.33, cash=1154.56, tl=330.84, eq=1295.58,
            cfi=-29.32, cff=-163.00, ded=301.16),
 2024: dict(rev=891.75, np=318.53, gm=77.05, roe=23.35, cfo=339.40, capex=26.66, da=12.19, div=192.41,
            op=442.00, fin=-28.34, ii=28.76, tax=109.70, ta=1882.52, cash=1273.99, tl=518.57, eq=1332.85,
            cfi=-26.42, cff=-196.22, ded=317.42),
 2025: dict(rev=405.29, np=89.54, gm=77.54, roe=6.89, cfo=297.06, capex=19.67, da=12.75, div=280.05,
            op=122.51, fin=-26.62, ii=26.93, tax=28.82, ta=1899.84, cash=1270.14, tl=678.04, eq=1199.32,
            cfi=-19.71, cff=-283.92, ded=88.16),
}
for y, v in FY.items():
    disc = f"{y+1}-04-30"
    f(f"F-FY{y}-REV", "revenue", "营业收入", v["rev"]*100, f"FY{y}", "FY", f"{y}-12-31", disc)
    f(f"F-FY{y}-NP", "net_profit_parent", "归母净利润", v["np"]*100, f"FY{y}", "FY", f"{y}-12-31", disc)
    f(f"F-FY{y}-GM", "gross_margin", "毛利率", v["gm"], f"FY{y}", "FY", f"{y}-12-31", disc, unit="percent")
    f(f"F-FY{y}-ROE", "roe", "ROE（加权）", v["roe"], f"FY{y}", "FY", f"{y}-12-31", disc, unit="percent")
    f(f"F-FY{y}-CFO", "cfo", "经营活动现金流量净额", v["cfo"]*100, f"FY{y}", "FY", f"{y}-12-31", disc)
    f(f"F-FY{y}-CAPEX", "capex", "购建固定资产等支付的现金", v["capex"]*100, f"FY{y}", "FY", f"{y}-12-31", disc)
    f(f"F-FY{y}-DA", "depreciation_amortization", "折旧与摊销", v["da"]*100, f"FY{y}", "FY", f"{y}-12-31", disc)
    f(f"F-FY{y}-DIV", "dividends_paid", "分配股利支付的现金", v["div"]*100, f"FY{y}", "FY", f"{y}-12-31", disc)
    f(f"F-FY{y}-OP", "operating_profit", "营业利润", v["op"]*100, f"FY{y}", "FY", f"{y}-12-31", disc)
    f(f"F-FY{y}-FIN", "finance_expense", "财务费用", v["fin"]*100, f"FY{y}", "FY", f"{y}-12-31", disc)
    f(f"F-FY{y}-II", "interest_income", "利息收入", v["ii"]*100, f"FY{y}", "FY", f"{y}-12-31", disc)
    f(f"F-FY{y}-TAX", "income_tax", "所得税费用", v["tax"]*100, f"FY{y}", "FY", f"{y}-12-31", disc)
    f(f"F-FY{y}-TA", "total_assets", "资产总计", v["ta"]*100, f"FY{y}", "FY", f"{y}-12-31", disc)
    f(f"F-FY{y}-CASH", "cash", "货币资金", v["cash"]*100, f"FY{y}", "FY", f"{y}-12-31", disc)
    f(f"F-FY{y}-TL", "total_liabilities", "负债合计", v["tl"]*100, f"FY{y}", "FY", f"{y}-12-31", disc)
    f(f"F-FY{y}-EQ", "equity_parent", "归属于母公司股东权益", v["eq"]*100, f"FY{y}", "FY", f"{y}-12-31", disc)
    f(f"F-FY{y}-DED", "adjusted_net_profit", "扣非归母净利润", v["ded"]*100, f"FY{y}", "FY", f"{y}-12-31", disc)
    f(f"F-FY{y}-CFI", "cfi", "投资活动现金流量净额", v["cfi"]*100, f"FY{y}", "FY", f"{y}-12-31", disc)
    f(f"F-FY{y}-CFF", "cff", "筹资活动现金流量净额", v["cff"]*100, f"FY{y}", "FY", f"{y}-12-31", disc)
    f(f"F-FY{y}-NM", "net_margin", "净利率", round(v["np"]/v["rev"]*100, 2), f"FY{y}", "FY", f"{y}-12-31", disc, unit="percent")
    f(f"F-FY{y}-DTA", "debt_to_assets", "资产负债率", round(v["tl"]/v["ta"]*100, 2), f"FY{y}", "FY", f"{y}-12-31", disc, unit="percent")


# 2026Q3
q3 = dict(rev=328.58, np=97.11, ded=94.41, cost=66.07, taxsur=48.59, sell=77.98, adm=20.03,
          fin=-15.24, ii=15.50, op=132.11, cfo=0.47, cash=1117.30, inv=241.97, contract=89.27,
          sup=237.67, othca=68.00, arfin=10.22, ta=1694.34, tl=510.42, eq=1183.92, mi=19.00)
for k, (met, lab, val, unit) in {
    "REV": ("revenue", "营业收入", q3["rev"], "CNY_million"),
    "NP": ("net_profit_parent", "归母净利润", q3["np"], "CNY_million"),
    "DED": ("adjusted_net_profit", "扣非净利润", q3["ded"], "CNY_million"),
    "COST": ("cost_of_sales", "营业成本", q3["cost"], "CNY_million"),
    "TAXSUR": ("taxes_and_surcharges", "税金及附加", q3["taxsur"], "CNY_million"),
    "SELL": ("selling_expense", "销售费用", q3["sell"], "CNY_million"),
    "ADM": ("admin_expense", "管理费用", q3["adm"], "CNY_million"),
    "FIN": ("finance_expense", "财务费用", q3["fin"], "CNY_million"),
    "II": ("interest_income", "利息收入", q3["ii"], "CNY_million"),
    "OP": ("operating_profit", "营业利润", q3["op"], "CNY_million"),
    "CFO": ("cfo", "经营活动现金流量净额", q3["cfo"], "CNY_million"),
    "CASH": ("cash", "货币资金", q3["cash"], "CNY_million"),
    "INV": ("inventory", "存货", q3["inv"], "CNY_million"),
    "CONTRACT": ("contract_liabilities", "合同负债", q3["contract"], "CNY_million"),
    "SUP": ("regulated_goods_payable", "其他流动负债—监管商品款项", q3["sup"], "CNY_million"),
    "OTHCA": ("other_current_assets", "其他流动资产", q3["othca"], "CNY_million"),
    "ARFIN": ("receivables_financing", "应收款项融资", q3["arfin"], "CNY_million"),
    "TA": ("total_assets", "资产总计", q3["ta"], "CNY_million"),
    "TL": ("total_liabilities", "负债合计", q3["tl"], "CNY_million"),
    "EQ": ("equity_parent", "归属于母公司股东权益", q3["eq"], "CNY_million"),
    "MI": ("minority_interest", "少数股东权益", q3["mi"], "CNY_million"),
}.items():
    f(f"F-2026Q3-{k}", met, lab, val*100, "2026Q3", "Q3", "2026-09-30", "2026-10-27", ("SRC-Q3-2026",))

f("F-2025-9M-NP", "net_profit_parent", "2025 年前三季归母净利润（重述后）", 6475.0, "Q32025", "YTD", "2025-09-30", "2026-04-30", ("SRC-RESTATE",))
f("F-2026Q3-REV-YOY", "revenue_growth", "营业收入同比增速", 7.25, "2026Q3", "Q3", "2026-09-30", "2026-10-27", ("SRC-Q3-2026",), unit="percent")
f("F-2026Q3-NP-YOY", "net_profit_growth", "归母净利润同比增速", 49.98, "2026Q3", "Q3", "2026-09-30", "2026-10-27", ("SRC-Q3-2026",), unit="percent")

# 分季度
for q, rev, np_, cfo in [("Q1", 228.38, 80.63, None), ("Q2", 55.79, 6.90, None), ("Q3", 44.42, 9.58, None)]:
    f(f"F-2026Q{q}-REV", "revenue_quarter", "单季营业收入", rev*100, f"2026{q}", "quarter", "2026-09-30", "2026-10-27", ("SRC-Q3-2026",))
    f(f"F-2026Q{q}-NP", "net_profit_quarter", "单季归母净利润", np_*100, f"2026{q}", "quarter", "2026-09-30", "2026-10-27", ("SRC-Q3-2026",))
for q, rev, np_, cfo in [("Q1", 170.86, 44.16, 158.49), ("Q2", 64.24, 2.08, 152.88), ("Q3", 71.28, 18.51, -28.89), ("Q4", 98.91, 24.80, 14.59)]:
    f(f"F-2025Q{q}-REV", "revenue_quarter", "单季营业收入（重述后）", rev*100, f"2025{q}", "quarter", "2025-12-31", "2026-04-30", ("SRC-RESTATE",))
    f(f"F-2025Q{q}-NP", "net_profit_quarter", "单季归母净利润（重述后）", np_*100, f"2025{q}", "quarter", "2025-12-31", "2026-04-30", ("SRC-RESTATE",))
    f(f"F-2025Q{q}-CFO", "cfo_quarter", "单季经营现金流（重述后）", cfo*100, f"2025{q}", "quarter", "2025-12-31", "2026-04-30", ("SRC-RESTATE",))

# 资产负债表关键项
f("F-FY2025-INV", "inventory", "存货", 20065.0, "FY2025", "FY", "2025-12-31", "2026-04-30", ("SRC-AR-2025",))
f("F-FY2025-CONTRACT", "contract_liabilities", "合同负债", 13460.0, "FY2025", "FY", "2025-12-31", "2026-04-30", ("SRC-AR-2025",))
f("F-FY2025-SUP", "regulated_goods_payable", "其他流动负债—监管商品款项", 26315.0, "FY2025", "FY", "2025-12-31", "2026-04-30", ("SRC-AR-2025",))
f("F-FY2025-MI", "minority_interest", "少数股东权益", 1900.0, "FY2025", "FY", "2025-12-31", "2026-04-30", ("SRC-AR-2025",))
f("F-FY2025-SUPGOODS", "regulated_goods", "其他流动资产—监管商品", 4907.0, "FY2025", "FY", "2025-12-31", "2026-04-30", ("SRC-AR-2025",))
f("F-FY2024-CONTRACT", "contract_liabilities", "合同负债", 11690.0, "FY2024", "FY", "2024-12-31", "2025-04-30", ("SRC-AR-2025",))
f("F-FY2024-INV", "inventory", "存货", 18234.0, "FY2024", "FY", "2024-12-31", "2025-04-30", ("SRC-AR-2025",))

# 会计差错更正
f("F-REST-Q1-OLD", "revenue_as_reported", "2025Q1 营业收入（更正前）", 36940.0, "2025Q1", "quarter", "2025-03-31", "2026-04-30", ("SRC-RESTATE",))
f("F-REST-Q1-NEW", "revenue_restated", "2025Q1 营业收入（更正后）", 17086.0, "2025Q1", "quarter", "2025-03-31", "2026-04-30", ("SRC-RESTATE",))
f("F-REST-9M-OLD", "revenue_as_reported", "2025 前三季营业收入（更正前）", 60945.0, "2025Q3", "Q3", "2025-09-30", "2026-04-30", ("SRC-RESTATE",))
f("F-REST-9M-NEW", "revenue_restated", "2025 前三季营业收入（更正后）", 30638.0, "2025Q3", "Q3", "2025-09-30", "2026-04-30", ("SRC-RESTATE",))
f("F-REST-9M-NP", "net_profit_restated_delta", "2025 前三季归母净利润调减额", -15037.0, "2025Q3", "Q3", "2025-09-30", "2026-04-30", ("SRC-RESTATE",))
f("F-REST-Q3-OCA", "other_current_assets_delta", "2025Q3 末其他流动资产调增额", 8403.0, "2025Q3", "Q3", "2025-09-30", "2026-04-30", ("SRC-RESTATE",))
f("F-REST-Q3-OCL", "other_current_liabilities_delta", "2025Q3 末其他流动负债调增额", 27442.0, "2025Q3", "Q3", "2025-09-30", "2026-04-30", ("SRC-RESTATE",))

# 经营数据
f("F-FY2025-LIQREV", "liquor_revenue", "酒类营业收入", 37104.0, "FY2025", "FY", "2025-12-31", "2026-04-30", ("SRC-AR-2025",))
f("F-FY2025-VOL", "sales_volume", "酒类销售量", 112960, "FY2025", "FY", "2025-12-31", "2026-04-30", ("SRC-AR-2025",), unit="tonne")
f("F-FY2025-PROD", "production_volume", "酒类生产量", 127777, "FY2025", "FY", "2025-12-31", "2026-04-30", ("SRC-AR-2025",), unit="tonne")
f("F-FY2025-FGINV", "finished_goods_inventory", "成品酒库存量", 47616, "FY2025", "FY", "2025-12-31", "2026-04-30", ("SRC-AR-2025",), unit="tonne")
f("F-FY2025-BASE", "base_liquor_inventory", "半成品基酒库存量", 212271, "FY2025", "FY", "2025-12-31", "2026-04-30", ("SRC-AR-2025",), unit="tonne")
f("F-FY2025-CAP", "designed_capacity", "设计产能", 210227, "FY2025", "FY", "2025-12-31", "2026-04-30", ("SRC-AR-2025",), unit="tonne")
f("F-FY2025-UTIL", "actual_capacity", "实际产能", 133291, "FY2025", "FY", "2025-12-31", "2026-04-30", ("SRC-AR-2025",), unit="tonne")
f("F-FY2025-TOP5", "top5_customer_revenue", "前五名客户销售额", 5897.0, "FY2025", "FY", "2025-12-31", "2026-04-30", ("SRC-AR-2025",))
f("F-FY2025-TOP5PCT", "top5_customer_share", "前五名客户销售占比", 14.55, "FY2025", "FY", "2025-12-31", "2026-04-30", ("SRC-AR-2025",), unit="percent")
f("F-FY2025-WLYREV", "wuliangye_product_revenue", "五粮液产品营业收入", 27936.0, "FY2025", "FY", "2025-12-31", "2026-04-30", ("SRC-AR-2025",))
f("F-FY2025-WLYGM", "wuliangye_product_gross_margin", "五粮液产品毛利率", 89.55, "FY2025", "FY", "2025-12-31", "2026-04-30", ("SRC-AR-2025",), unit="percent")
f("F-FY2025-DEALERS", "dealer_count", "经销商数量", 3733, "FY2025", "FY", "2025-12-31", "2026-04-30", ("SRC-AR-2025",), unit="count")
f("F-2026H1-TOP5", "top5_customer_revenue", "前五名客户销售额", 10195.0, "2026H1", "H1", "2026-06-30", "2026-08-28", ("SRC-H1-2026",))
f("F-2026H1-TOP5PCT", "top5_customer_share", "前五名客户销售占比", 35.87, "2026H1", "H1", "2026-06-30", "2026-08-28", ("SRC-H1-2026",), unit="percent")
f("F-2026H1-FINCASH", "related_party_deposit", "存放集团财务公司存款", 45362.0, "2026H1", "H1", "2026-06-30", "2026-08-28", ("SRC-H1-2026",))
f("F-2026H1-BANKCASH", "related_party_deposit", "存放宜宾市商业银行存款", 13517.0, "2026H1", "H1", "2026-06-30", "2026-08-28", ("SRC-H1-2026",))

# 分红与回报
for y, dps, amt, payout in [(2021, 3.023, 117.3, 50.2), (2022, 3.782, 146.8, 55.0), (2023, 4.670, 181.3, 60.0),
                            (2024, 5.745, 223.0, 70.0), (2025, 5.156, 200.14, 223.5)]:
    f(f"F-DIV-{y}", "dividend_per_share", "每 10 股派息（元/10 股）", dps*10, f"FY{y}", "FY", f"{y}-12-31", f"{y+1}-07-09", ("SRC-DIV",), unit="CNY_per_10_shares")
    f(f"F-DIVAMT-{y}", "dividends_declared", "现金分红总额", amt*100, f"FY{y}", "FY", f"{y}-12-31", f"{y+1}-07-09", ("SRC-DIV",))
    f(f"F-PAYOUT-{y}", "payout_ratio", "现金分红占归母净利润比例", payout, f"FY{y}", "FY", f"{y}-12-31", f"{y+1}-07-09", ("SRC-DIV",), unit="percent")

# 回购与增持
f("F-BUYBACK-PLAN", "buyback_plan_amount", "回购方案金额上限", 10000.0, "2026", "FY", "2026-05-18", "2026-04-28", ("SRC-BUYBACK",))
f("F-BUYBACK-SHARES", "buyback_shares", "累计回购股数", 25937238, "2026", "FY", "2026-11-30", "2026-12-02", ("SRC-BUYBACK",), unit="share")
f("F-BUYBACK-AMT", "buyback_amount", "累计回购金额", 1900.7, "2026", "FY", "2026-11-30", "2026-12-02", ("SRC-BUYBACK",))
f("F-BUYBACK-LOW", "buyback_price_low", "回购价格下限", 70.19, "2026", "FY", "2026-11-30", "2026-12-02", ("SRC-BUYBACK",), unit="CNY_per_share")
f("F-BUYBACK-HIGH", "buyback_price_high", "回购价格上限（成交）", 85.25, "2026", "FY", "2026-11-30", "2026-12-02", ("SRC-BUYBACK",), unit="CNY_per_share")
f("F-HOLD-2026-SH", "shareholder_increase_shares", "集团增持股份数", 40967501, "2026", "FY", "2026-11-06", "2026-11-06", ("SRC-HOLD-2026",), unit="share")
f("F-HOLD-2026-AMT", "shareholder_increase_amount", "集团增持金额", 30139.8, "2026", "FY", "2026-11-06", "2026-11-06", ("SRC-HOLD-2026",))
f("F-HOLD-2026-PCT", "shareholder_stake_after", "增持后集团及一致行动人合计持股", 56.14, "2026", "FY", "2026-11-06", "2026-11-06", ("SRC-HOLD-2026",), unit="percent")
f("F-HOLD-2025-SH", "shareholder_increase_shares", "集团增持股份数", 6273266, "2025", "FY", "2025-09-30", "2025-10-10", ("SRC-HOLD-2025",), unit="share")
f("F-HOLD-2025-AMT", "shareholder_increase_amount", "集团增持金额", 8000.4, "2025", "FY", "2025-09-30", "2025-10-10", ("SRC-HOLD-2025",))

# 行情
f("F-MKT-PRICE", "share_price", "收盘价", 77.91, "2026-12-15", "point", "2026-12-15", "2026-12-15", ("SRC-MKT-001",), unit="CNY_per_share", cat="market")
f("F-MKT-MCAP", "market_cap", "总市值", 302416.08, "2026-12-15", "point", "2026-12-15", "2026-12-15", ("SRC-MKT-001",), cat="market")
f("F-MKT-PE", "pe_ttm", "PE(TTM)", 24.8078, "2026-12-15", "point", "2026-12-15", "2026-12-15", ("SRC-MKT-001",), unit="multiple", cat="market")
f("F-MKT-PB", "pb", "PB", 2.55, "2026-12-15", "point", "2026-12-15", "2026-12-15", ("SRC-MKT-001",), unit="multiple", cat="market")
f("F-MKT-SHARES", "shares_outstanding", "总股本", 3881608005, "2026-12-15", "point", "2026-12-15", "2026-12-15", ("SRC-MKT-001",), unit="share", cat="market")
f("F-MKT-BETA", "beta_60m", "Beta（60 个月）", 1.2031, "2026-12-15", "point", "2026-12-15", "2026-12-15", ("SRC-MKT-001",), unit="multiple", cat="market")
f("F-MKT-MCAP-2021", "market_cap", "2021-12-31 总市值", 864279.0, "FY2021", "point", "2021-12-31", "2021-12-31", ("SRC-MKT-001",), cat="market")
f("F-MKT-MCAP-2025", "market_cap", "2025-12-12 总市值", 433187.0, "FY2025", "point", "2025-12-12", "2025-12-12", ("SRC-MKT-001",), cat="market")

# 价格与行业
f("F-PRICE-WHOLESALE", "wholesale_price", "普五（52 度 500ml）行情价", 740, "2026-12-14", "point", "2026-12-14", "2026-12-14", ("SRC-PRICE-001",), unit="CNY_per_bottle", cat="industry")
f("F-PRICE-RETAIL", "retail_price", "普五终端零售均价", 778, "2026-12-14", "point", "2026-12-14", "2026-12-14", ("SRC-PRICE-001",), unit="CNY_per_bottle", cat="industry")
f("F-PRICE-LIST", "ex_factory_price", "普五出厂价", 1019, "2026-12", "point", "2026-12-14", "2026-12-14", ("SRC-PRICE-001",), unit="CNY_per_bottle", cat="industry")
f("F-PRICE-INVOICE", "invoice_price_fy2027", "2027 财年开票价", 900, "2027", "point", "2026-12-05", "2026-12-05", ("SRC-NEWS-2026",), unit="CNY_per_bottle", cat="industry")
f("F-PRICE-DISCOUNT", "price_inversion", "批价相对出厂价倒挂额", -279, "2026-12-14", "point", "2026-12-14", "2026-12-14", ("SRC-PRICE-001",), unit="CNY_per_bottle", cat="industry")
f("F-IND-OUTPUT", "industry_output", "白酒产量（1-10 月）", 259.2, "2026-10", "YTD", "2026-10-31", "2026-11-20", ("SRC-IND-001",), unit="10k_kiloliter", cat="industry")
f("F-IND-OUTPUT-YOY", "industry_output_growth", "白酒产量同比", -4.3, "2026-10", "YTD", "2026-10-31", "2026-11-20", ("SRC-IND-001",), unit="percent", cat="industry")
f("F-IND-2025", "industry_sales", "白酒行业销售收入", 572400.0, "FY2025", "FY", "2025-12-31", "2026-04-30", ("SRC-IND-001",), cat="industry")
f("F-IND-2025-YOY", "industry_sales_growth", "白酒行业销售收入同比", -7.5, "FY2025", "FY", "2025-12-31", "2026-04-30", ("SRC-IND-001",), unit="percent", cat="industry")
f("F-IND-PROFIT-YOY", "industry_profit_growth", "白酒行业利润总额同比", -13.3, "FY2025", "FY", "2025-12-31", "2026-04-30", ("SRC-IND-001",), unit="percent", cat="industry")
f("F-IND-LISTED-Q1", "listed_liquor_revenue", "20 家上市白酒企业一季度营业收入", 132633.0, "2026Q1", "Q1", "2026-03-31", "2026-07-15", ("SRC-IND-001",), cat="industry")
f("F-IND-LISTED-Q1-YOY", "listed_liquor_revenue_growth", "20 家上市白酒企业一季度收入同比", -0.7, "2026Q1", "Q1", "2026-03-31", "2026-07-15", ("SRC-IND-001",), unit="percent", cat="industry")
f("F-IND-RETAIL", "tobacco_liquor_retail", "烟酒类零售额（1-10 月）", 554700.0, "2026-10", "YTD", "2026-10-31", "2026-11-20", ("SRC-IND-001",), cat="industry")
f("F-IND-RETAIL-YOY", "tobacco_liquor_retail_growth", "烟酒类零售额同比", 11.7, "2026-10", "YTD", "2026-10-31", "2026-11-20", ("SRC-IND-001",), unit="percent", cat="industry")

# 同行
# 治理
f("F-GOV-DETENTION", "chairman_detention", "董事长被留置日期（文本）", 20260228, "2026-02", "point", "2026-02-28", "2026-02-28", ("SRC-GOV-2026",), unit="date", cat="governance")
f("F-GOV-CHANGE", "chairman_change", "董事长变更日期（文本）", 20260626, "2026-06", "point", "2026-06-26", "2026-06-26", ("SRC-GOV-2026",), unit="date", cat="governance")
f("F-BOARD-INVEST", "investment_plan", "2026 年投资计划", 1339.0, "2026", "FY", "2026-12-04", "2026-12-04", ("SRC-BOARD-1205",), cat="governance")
f("F-BOARD-PORTAL", "portal_project_investment", "五粮液门户区项目总投资", 4985.0, "2026", "FY", "2026-12-04", "2026-12-04", ("SRC-BOARD-1205",), cat="governance")
f("F-BOARD-LOGISTICS", "related_party_purchase", "向安吉物流采购生产物流服务（2027-2029）", 652.0, "2027-2029", "FY", "2026-12-04", "2026-12-04", ("SRC-BOARD-1205",), cat="governance")

# 疑虑/冲突记录：年报"无重大会计差错更正"与季报重述
d["conflicts"] = [{
    "id": "C-001",
    "topic": "2025 年报称报告期无重大会计差错更正，但 2026-04-30 同时披露对 2025 年季报的差错更正",
    "items": ["SRC-AR-2025", "SRC-RESTATE"],
    "source_ids": ["SRC-AR-2025", "SRC-RESTATE"],
    "resolution": "两项并不矛盾：更正针对 2025 年季度报告的列报，未改变 2024 年比较数，年报的表述按年度口径成立；但季度收入被调减 303 亿元，说明原确认口径不成立。结论按更正后数据使用，并在正文标注口径差异。",
    "resolution_status": "resolved"}]

d["products"] = [
  {"id": "P-001", "name": "五粮液产品（第八代普五等）", "type": "产品", "use": "千元价格带高端浓香白酒，商务宴请与礼赠为主",
   "charging_model": "出厂价 1,019 元/瓶（52 度 500ml），经经销商与直销渠道销售", "revenue_contribution": 68.9,
   "evidence_period": "FY2025", "status": "confirmed", "source_ids": ["SRC-AR-2025"],
   "notes": "2025 年收入 279.36 亿元，同比 −58.84%，毛利率 89.55%"},
  {"id": "P-002", "name": "其他酒产品（五粮春、五粮醇、尖庄等）", "type": "产品", "use": "百元至三百元价格带的系列酒",
   "charging_model": "经销为主，按出厂价结算", "revenue_contribution": 22.6,
   "evidence_period": "FY2025", "status": "confirmed", "source_ids": ["SRC-AR-2025"],
   "notes": "2025 年收入 91.68 亿元，同比 −39.89%，毛利率 66.10%"},
  {"id": "P-003", "name": "非酒类业务（塑胶、印刷、玻璃、物流等配套）", "type": "产品", "use": "为酒类生产提供包装与物流配套，部分对外销售",
   "charging_model": "按件/按吨结算", "revenue_contribution": 8.5,
   "evidence_period": "FY2025", "status": "confirmed", "source_ids": ["SRC-AR-2025"],
   "notes": "2025 年收入 34.25 亿元，同比 −43.38%，毛利率 10.23%"},
]

d["relationships"] = [
  {"id": "REL-O01", "subject": "宜宾五粮液股份有限公司", "counterparty": "宜宾发展控股集团有限公司", "relation": "partner",
   "product": "股权", "evidence_period": "2026-11", "status": "confirmed", "source_ids": ["SRC-HOLD-2026"],
   "notes": "持股 34.43%，为宜宾市国资委全资持有"},
  {"id": "REL-O02", "subject": "宜宾五粮液股份有限公司", "counterparty": "四川省宜宾五粮液集团有限公司", "relation": "partner",
   "product": "股权与商标许可", "evidence_period": "2026-11", "status": "confirmed", "source_ids": ["SRC-HOLD-2026"],
   "notes": "持股 21.70%，与宜宾发展控股合计 56.14%；同时是商标许可方"},
  {"id": "REL-C01", "subject": "宜宾五粮液股份有限公司", "counterparty": "前五名客户（经销商）", "relation": "customer",
   "product": "五粮液及系列酒", "evidence_period": "FY2025", "status": "confirmed", "source_ids": ["SRC-AR-2025"],
   "notes": "2025 年合计 58.97 亿元、占 14.55%；2026H1 升至 101.95 亿元、占 35.87%"},
  {"id": "REL-C02", "subject": "宜宾五粮液股份有限公司", "counterparty": "四川省宜宾五粮液集团财务有限公司", "relation": "upstream",
   "product": "存款与结算服务", "evidence_period": "2026H1", "status": "confirmed", "source_ids": ["SRC-H1-2026"],
   "notes": "公司持股 40.56%，2026-06-30 存款 453.62 亿元，利息收入 4.43 亿元"},
  {"id": "REL-C03", "subject": "宜宾五粮液股份有限公司", "counterparty": "宜宾市商业银行", "relation": "upstream",
   "product": "存款", "evidence_period": "2026H1", "status": "confirmed", "source_ids": ["SRC-H1-2026"],
   "notes": "2026-06-30 存款 135.17 亿元，利息收入 1.50 亿元"},
  {"id": "REL-S01", "subject": "宜宾五粮液股份有限公司", "counterparty": "四川省宜宾五粮液集团有限公司", "relation": "supplier",
   "product": "商标与土地许可", "evidence_period": "FY2025", "status": "confirmed", "source_ids": ["SRC-AR-2025"],
   "notes": "商标使用费按酒类销售收入 1.27% 加按吨固定费计付"},
  {"id": "REL-S02", "subject": "宜宾五粮液股份有限公司", "counterparty": "四川安吉物流集团有限公司", "relation": "supplier",
   "product": "生产物流服务", "evidence_period": "2027-2029", "status": "confirmed", "source_ids": ["SRC-BOARD-1205"],
   "notes": "2026-12-04 董事会通过，三年合计 6.52 亿元，关联方"},
  {"id": "REL-D01", "subject": "宜宾五粮液股份有限公司", "counterparty": "全国经销商体系（3,733 家）", "relation": "channel",
   "product": "经销与直销", "evidence_period": "FY2025", "status": "confirmed", "source_ids": ["SRC-AR-2025"],
   "notes": "经销收入 225.92 亿元、直销 145.12 亿元；五粮液经销商 2,562 家、浓香系列酒 1,171 家"},
]

d["insider_transactions"] = [
  {"id": "INS-2025-01", "person": "四川省宜宾五粮液集团有限公司", "role": "controlling_shareholder", "action": "increase",
   "status": "executed", "nature": "active", "shares": 6273266, "executed_at": "2025-09-30", "disclosed_at": "2025-10-10",
   "method": "集中竞价", "price": None, "amount": 800040000, "stake_before": 0.5492, "stake_after": 0.5508,
   "source_ids": ["SRC-HOLD-2025"], "notes": "2025-04-09 至 2025-09-30 增持 0.16%，金额 8.00 亿元"},
  {"id": "INS-2026-01", "person": "四川省宜宾五粮液集团有限公司", "role": "controlling_shareholder", "action": "increase",
   "status": "executed", "nature": "active", "shares": 40967501, "executed_at": "2026-11-06", "disclosed_at": "2026-11-06",
   "method": "集中竞价", "price": None, "amount": 3013980000, "stake_before": 0.5508, "stake_after": 0.5614,
   "source_ids": ["SRC-HOLD-2026"], "notes": "2026-05-07 至 2026-11-06 增持 1.06%，金额 30.14 亿元"},
]

d["insider_coverage"] = {
  "status": "complete",
  "start_date": "2023-06-01",
  "end_date": "2026-12-15",
  "source_ids": ["SRC-HOLD-2025", "SRC-HOLD-2026", "SRC-BUYBACK"],
  "no_records_statement": "2023-06-01 至 2026-12-15 期间，控股股东及一致行动人未发生减持，仅有两笔增持；公司于 2026 年 5 月启动回购并注销。",
  "limitation": "已逐笔覆盖控股股东增持与公司回购的原始公告（2025-04 至 2026-11）；董监高个人二级市场买卖未逐笔取得原始公告，构成覆盖限制，不影响对控股股东方向的判断。"}

d["assumptions"] = [
  {"id": "A-REV-2026", "name": "2026E 营业收入 424 亿元", "scenario": "all",
   "basis": "前三季 328.58 亿元，Q4 按 95 亿元（2025Q4 重述后 98.91 亿元，2027 年春节偏晚压后打款）推算；仅为模型起点，不构成指引",
   "source_ids": ["SRC-Q3-2026", "SRC-RESTATE"]},
  {"id": "A-REV-2027", "name": "2027E 营业收入 415 亿元（基准）", "scenario": "base",
   "basis": "2027 财年普五开票价降至 900 元（−11.7%），量的恢复被价格让利抵消；监管商品款项释放约 20 亿元计入收入",
   "source_ids": ["SRC-PRICE-001", "SRC-Q3-2026"]},
  {"id": "A-MARGIN", "name": "2027-2031 年核心 EBIT 利润率 28%-31%（基准）", "scenario": "base",
   "basis": "核心 EBIT 剔除利息收入：2025 年 23.6%、2026 前三季 35.5%（含监管商品高毛利确认），正常化中枢取 28% 起步、随产品结构每年 +0.5-0.8 个百分点",
   "source_ids": ["SRC-FIN-001"]},
  {"id": "A-WACC", "name": "WACC 8.5%（基准）", "scenario": "base",
   "basis": "Rf 1.8%（10 年期国债）、ERP 5.5%、Beta 1.2031，Ke=8.4%；无有息负债，WACC=Ke 取 8.5%；悲观 9.0%、乐观 8.0%",
   "source_ids": ["SRC-MKT-001"]},
  {"id": "A-NWC", "name": "2027 年营运资本增加 20 亿元", "scenario": "base",
   "basis": "监管商品款项由 237.67 亿元降至约 215 亿元，货物交付确认收入但不产生现金流入，构成 FCF 拖累",
   "source_ids": ["SRC-Q3-2026"]},
  {"id": "A-DIV", "name": "2026-2028 年每年现金分红不低于 200 亿元", "scenario": "all",
   "basis": "《2024-2026 年度股东回报规划》承诺每年不低于当年归母净利 70% 且不低于 200 亿元；2026 年利润约 110 亿元，分红率将超过 180%",
   "source_ids": ["SRC-RETURN-PLAN"]},
]

d["institution_forecasts"] = []
for inst, date, e26, e27, e28, note in [
    ("国信证券", "2026-12-05", 2.91, 3.29, 3.75, "下调至 2026 年 2.91 元"),
    ("万联证券", "2026-11-20", 3.46, 3.79, 4.10, "维持增持"),
    ("东吴证券", "2026-10-30", 3.21, 3.67, 4.04, "三季报点评后下调"),
    ("华鑫证券", "2026-08-28", 4.11, 4.60, 5.08, "中报后预测")]:
    for per, val in [("FY2026", e26), ("FY2027", e27), ("FY2028", e28)]:
        d["institution_forecasts"].append({
            "id": f"FC-{per}-{inst[:2]}{date[5:7]}", "kind": "estimate", "institution": inst,
            "source_ids": ["SRC-FC-001"], "locator": f"{date} 研报", "published_at": date,
            "estimate_as_of": date, "basis_filing_date": "2026-10-27", "period": per,
            "period_type": "FY", "metric": "每股收益", "value": val,
            "currency": "CNY", "unit": "CNY_per_share", "notes": note})

d["quote"] = {"ticker": "000858", "exchange": "SZSE", "security_class": "ordinary",
              "market_cap": 302416080000, "price": 77.91, "currency": "CNY",
              "as_of": "2026-12-15T15:00:00+08:00", "source_ids": ["SRC-MKT-001"],
              "notes": "2026-12-15 收盘，总股本 3,881,608,005 股"}

def scen(prob, rate, g, flows, nxt, cash_lbl, adj):
    return {"discount_rate": rate, "shares": 3881608005,
            "cash_flows": [{"years": round(1.04 + i, 2), "amount": v * 1e8} for i, v in enumerate(flows)],
            "terminal": {"type": "perpetuity", "growth_rate": g, "next_cash_flow": nxt * 1e8},
            "equity_adjustments": adj, "probability": prob}

ADJ = [
  {"name": "货币资金与应收款项融资", "basis": "2026-09-30 货币资金 1,117.30 亿元 + 应收款项融资 10.22 亿元",
   "amount": 112752000000, "kind": "non_operating"},
  {"name": "少数股东权益", "basis": "2026-09-30 少数股东权益约 19.00 亿元",
   "amount": -1900000000, "kind": "other_claim"},
]

d["valuation"] = {
  "ticker": "000858", "exchange": "SZSE", "security_class": "ordinary", "as_of_date": "2026-12-15",
  "method": "fcff", "currency": "CNY", "benchmark_scenario": "base", "required_discount": 0.25,
  "margin_basis": "基准情景权益价值 2,444 亿元，要求 25% 折价（观察上限 1,833 亿元，约 47.22 元/股）；折价用于吸收监管商品款项释放节奏、2027 年开票降价与治理层更替的不确定性",
  "scenarios": {
    "bear": scen(0.3, 0.09, 0.0, [32.6, 55.75, 59.9, 62.1, 63.0], 63.0,
                 "现金", ADJ),
    "base": scen(0.5, 0.085, 0.015, [64.15, 83.85, 93.25, 98.6, 102.8], 104.9,
                 "现金", ADJ),
    "bull": scen(0.2, 0.08, 0.025, [102.3, 128.0, 139.8, 145.9, 149.9], 153.6,
                 "现金", ADJ)},
}
d["price_assessment"] = {
  "verdict": "unattractive",
  "reason": "报价总市值 3,024 亿元，高于基准情景权益价值 2,444 亿元约 23.7%，也高于 25% 安全边际对应的观察上限 1,833 亿元（约 47.22 元/股）65%。三情景中只有乐观情景（3,526 亿元）高于报价，概率加权期望 2,458 亿元对应期望回报 −18.7%；让期望值等于报价的隐含乐观概率为 72.3%，而研究判断只有 20%。即使 2027 年报表利润因监管商品款项释放而增长，真实现金口径收入已连续两年收缩，200 亿元分红靠消耗 1,117 亿元现金垫维持。价格已把最好情形当成基准，缺乏吸引力。"}

for item in F:
    if item.get("unit") == "percent":
        item["value"] = round(item["value"] / 100, 6)
        item["unit"] = "ratio"

d["facts"] = F

json.dump(d, open(P, "w"), ensure_ascii=False, indent=1)
print("facts:", len(F), "sources:", len(d["sources"]))
