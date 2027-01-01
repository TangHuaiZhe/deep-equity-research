#!/usr/bin/env python3
"""由 SEC 原始披露、Wind 财务指标与 Form 4 装配 WTW 事实包（含经营模型与估值假设）。"""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
RAW = BASE / "raw"

YEARS = ["FY2022", "FY2023", "FY2024", "FY2025"]
END = {"FY2021": "2021-12-31", "FY2022": "2022-12-31", "FY2023": "2023-12-31",
       "FY2024": "2024-12-31", "FY2025": "2025-12-31"}

sources = [
    dict(id="SRC-10K-FY25", type="company_filing", name="SEC EDGAR",
         title="Willis Towers Watson plc 10-K FY2025（财年截至 2025-12-31，2026-02-25 申报）",
         url="https://www.sec.gov/Archives/edgar/data/1140536/000119312526069307/wtw-20251231.htm",
         queried_at="2027-01-02T01:20:00+08:00", published_at="2026-02-25", period="FY2023-FY2025",
         locator="10-K FY2025：合并利润表、资产负债表、现金流量表、收入拆分（Note 4）、分部（Note 5）、商誉（Note 9）、债务（Note 12）、养老金（Note 13）、回购与股息",
         coverage=None, notes="原始文件已下载并文本化，行号见 raw/dl/clean25.txt"),
    dict(id="SRC-10K-FY23", type="company_filing", name="SEC EDGAR",
         title="Willis Towers Watson plc 10-K FY2023（2024-02-22 申报，含 2023/2022/2021 三年报表）",
         url="https://www.sec.gov/Archives/edgar/data/1140536/000095017024018575/wtw-20231231.htm",
         queried_at="2027-01-02T01:24:00+08:00", published_at="2024-02-22", period="FY2021-FY2023",
         locator="10-K FY2023：三年利润表与现金流量表、2023-12-31 资产负债表、分部与调整后口径、审计意见（Deloitte & Touche LLP，2017 年起）、BDO 报告单元商誉减值关键审计事项",
         coverage=None, notes="FY2021 资产负债表项仅用于计算 FY2022 平均投入资本"),
    dict(id="SRC-10K-FY22", type="company_filing", name="SEC EDGAR",
         title="Willis Towers Watson plc 10-K FY2022（财年截至 2022-12-31）",
         url="https://www.sec.gov/Archives/edgar/data/1140536/000095017023004303/wtw-20221231.htm",
         queried_at="2027-01-02T01:22:00+08:00", published_at="2023-02-24", period="FY2020-FY2022",
         locator="10-K FY2022：2022/2021 合并利润表与资产负债表、现金流量表、调整后经营利润口径",
         coverage=None, notes="用于核对 FY2021-FY2022 原始数字"),
    dict(id="SRC-10Q-Q3", type="company_filing", name="SEC EDGAR",
         title="Willis Towers Watson plc 10-Q 2026 年第三季度（截至 2026-09-30）",
         url="https://www.sec.gov/Archives/edgar/data/1140536/000119312526437327/wtw-20260930.htm",
         queried_at="2027-01-02T01:26:00+08:00", published_at="2026-10-29", period="2026Q1-Q3",
         locator="10-Q：九个月利润表、资产负债表、现金流量表、Newfront/Cushon/AFW 收购附注、商誉变动、债务结构",
         coverage=None, notes=None),
    dict(id="SRC-PR-Q3", type="company_filing", name="SEC EDGAR / GlobeNewswire",
         title="WTW 2026 年第三季度业绩新闻稿（8-K exhibit 99.1，2026-10-29）",
         url="https://www.sec.gov/Archives/edgar/data/1140536/000117184326006942/exh_991.htm",
         queried_at="2027-01-02T01:28:00+08:00", published_at="2026-10-29", period="2026Q3",
         locator="新闻稿：季度与九个月收入、有机增速、调整后利润率、调整后 EPS、自由现金流、2026 年指引要素、Propel 计划成本与节约目标",
         coverage=None, notes=None),
    dict(id="SRC-PR-Q4", type="company_filing", name="SEC EDGAR / GlobeNewswire",
         title="WTW 2025 年第四季度与全年业绩新闻稿（8-K exhibit 99.1，2026-02-03）",
         url="https://www.sec.gov/Archives/edgar/data/1140536/000117184326000577/exh_991.htm",
         queried_at="2027-01-02T01:30:00+08:00", published_at="2026-02-03", period="FY2025",
         locator="新闻稿：FY2025 收入 9,708、调整后经营利润 2,449、调整后净利 1,686、调整后 EBITDA 2,640、调整后摊薄 EPS 17.08、自由现金流 1,550、回购 1,650、2026 年考虑项",
         coverage=None, notes=None),
    dict(id="SRC-DEF14A", type="company_filing", name="SEC EDGAR",
         title="WTW DEF 14A（2026 年股东年会，2026-03-27 申报）",
         url="https://www.sec.gov/Archives/edgar/data/1140536/000119312526127613/wtw-20260327.htm",
         queried_at="2027-01-02T01:32:00+08:00", published_at="2026-03-27", period="2026 年会",
         locator="DEF 14A：5% 以上股东（Vanguard 12.33%、BlackRock 8.06%、Dodge & Cox 7.35%、MFS 6.88%、Harris 5.96%）、董事与高管持股（内部人合计 376,907 股）、2025 年薪酬汇总表（CEO Carl Hess 12,793,605 美元）",
         coverage=None, notes=None),
    dict(id="SRC-FORM4", type="regulator", name="SEC EDGAR Form 4",
         title="WTW 内部人 Form 4 全量申报（2023-01-01 至 2026-12-31，672 份）",
         url="https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001140536&type=4",
         queried_at="2027-01-02T01:45:00+08:00", published_at=None, period="2023-01-01 至 2026-12-31",
         locator="EDGAR 全量申报清单→逐份取回 ownershipDocument 原始 XML，解析非衍生品交易行 591 行",
         coverage=None, insider_directions=["increase", "decrease"],
         notes="以同时覆盖买入（P）与卖出（S）的 Form 4 全量为入口，不依赖减持公告"),
    dict(id="SRC-WIND", type="financial_skill", name="Wind Alice（securities_get_financials）",
         title="WTW.O 财务指标与跨报告期记录（2022-2025 年报、2026 三季报）",
         url="", queried_at="2027-01-02T02:05:00+08:00", published_at=None, period="FY2022-FY2025、2026Q1-Q3",
         locator="mcp__wind_alice__securities_get_financials(windCode='WTW.O')：总营业收入、营业利润、净利润、EBITDA、总资产、总负债、普通股权益、股东权益合计、经营/投资/筹资活动现金流、资本性支出、EBIT Margin、ROA、资产负债率、资产周转率",
         coverage=["revenue", "net_profit_parent", "total_assets", "total_liabilities", "equity_total",
                   "equity_parent", "cfo", "cfi", "cff", "capex", "ebit", "ebitda"],
         notes="币种 USD、单位百万元；仅覆盖 FY2022 起四个完整财年与 2026 年三季报，FY2021 无记录，故财务趋势取四个完整财年。销售毛利率行为空值（服务业无营业成本行），毛利率在事实包中标为不适用。"),
    dict(id="SRC-FIN", type="financial_skill", name="同花顺（seed_finance_lookup）",
         title="Willis Towers Watson（WTW，NASDAQ）财报快照（交叉核验）",
         url="", queried_at="2027-01-02T01:38:00+08:00", published_at=None, period="FY2024-FY2025",
         locator="seed_finance_lookup 查询「WTW 2025 年年报 营业收入 净利润 总资产 股东权益 经营现金流」",
         coverage=["revenue", "net_profit_parent", "total_assets", "equity_total", "cfo"],
         notes="仅返回 FY2025 与 FY2024 两期，数值与 Wind、10-K 逐项一致（收入 97.08/99.30 亿、净利 16.05/−0.98 亿、经营现金流 17.75/15.12 亿），用于第二来源交叉；未返回可引用 URL。"),
    dict(id="SRC-MKT", type="market_data_skill", name="同花顺（seed_finance_lookup）",
         title="WTW 2026-12-31 收盘行情快照",
         url="", queried_at="2027-01-02T01:39:00+08:00", published_at=None, period="2026-12-31",
         locator="seed_finance_lookup 查询「WTW 2026-12-31 收盘价、总市值、PE(TTM)、PB、股息率」",
         coverage=None,
         notes="收盘 351.32 美元、总市值 323.97 亿美元、PE(TTM) 20.71、PB 4.17、股息率 1.08%；工具未返回独立 URL。"),
    dict(id="SRC-FRED", type="macro", name="FRED / 美国联邦储备 H.15",
         title="Market Yield on U.S. Treasury Securities at 10-Year Constant Maturity (DGS10)",
         url="https://fred.stlouisfed.org/series/dgs10",
         queried_at="2027-01-02T01:40:00+08:00", published_at="2026-12-31", period="2026-12-30",
         locator="2026-12-30 10 年期美债收益率 5.06%；12-29 5.07%、12-28 5.04%",
         coverage=None, notes="年末最后一个交易日收盘按 CNBC 报道为 5.20%"),
    dict(id="SRC-CNBC", type="industry", name="CNBC",
         title="10-year Treasury yield jumps to 5.2% to end 2026 as oil rallies",
         url="https://www.cnbc.com/2026/12/31/treasury-yields-iran-war.html",
         queried_at="2027-01-02T01:41:00+08:00", published_at="2026-12-31", period="2026-12-31",
         locator="10 年期美债收益率年末收于 5.20%，为 2000 年以来首次年度收在 5.1% 以上",
         coverage=None, notes=None),
    dict(id="SRC-BEINSURE", type="industry", name="Beinsure（引 AM Best 排名与 Marsh 指数）",
         title="The 20 global re/insurance brokers generate $122 bn in revenue as market growth slows in 2026",
         url="https://beinsure.com/news/global-insurance-brokers-generate-122bn/",
         queried_at="2027-01-02T01:42:00+08:00", published_at="2026-11-02", period="2025-2026",
         locator="AM Best 前 20 大经纪商 2025 年合计收入 1,220 亿美元；Marsh 270 亿、Aon 171.8 亿、Gallagher 137.8 亿、WTW 97.1 亿、Brown & Brown 59 亿；2026Q3 有机增速 Marsh 5%、Aon 6%、Gallagher 5%、WTW 4%、Brown & Brown 1.2%；Marsh 全球保险费率指数 2026Q3 −5%（连续第九个季度下跌，财产险 −10%、网络险 −4%、金融与专业责任 −3%、责任险 +1%）；美国独立代理机构占 P&C 直接保费 62%、商业险 87.7%",
         coverage=None, notes=None),
    dict(id="SRC-FBI", type="industry", name="Beinsure 汇总（Fortune Business Insights / The Business Research Company）",
         title="Global Insurance Brokerage Market 2026: Top 20 Largest Brokers, Revenue, and M&A",
         url="https://beinsure.com/global-insurance-brokerage-market-revenue-forecast/",
         queried_at="2027-01-02T01:43:00+08:00", published_at="2026-11-02", period="2025-2034",
         locator="Fortune Business Insights：2025 年 1,253.6 亿美元→2026 年 1,371.4 亿→2034 年 2,824.5 亿（CAGR 9.5%）；The Business Research Company：2025 年 1,254.9 亿→2026 年 1,313.3 亿→2030 年 1,586.1 亿（CAGR 4.8%）；美国经纪并购 2025 年 854 笔、2026 年前九月 473 笔（−7.8%）",
         coverage=None, notes=None),
    dict(id="SRC-GMI", type="industry", name="Global Market Insights",
         title="Insurance Brokers and Agents Market Size & Statistics 2035",
         url="https://www.gminsights.com/toc/details/insurance-brokers-and-agents-market",
         queried_at="2027-01-02T01:44:00+08:00", published_at="2026-08-01", period="2025-2035",
         locator="宽口径「经纪人与代理人中介收入」：2025 年 2,765 亿美元、2026 年 2,996 亿、2035 年 6,534 亿（CAGR 9.1%）；北美 2025 年 1,074 亿",
         coverage=None, notes="含代理、MGA 与数字化平台收入，明显宽于「经纪佣金」口径"),
    dict(id="SRC-MORDOR", type="industry", name="Mordor Intelligence",
         title="Insurance Brokerage Market Size, Trends, Forecast 2031",
         url="https://www.mordorintelligence.com/industry-reports/insurance-brokerage-market",
         queried_at="2027-01-02T01:44:00+08:00", published_at="2026-09-11", period="2025-2031",
         locator="按保费口径：2025 年 3,273.1 亿美元、2026 年 3,592.7 亿、2031 年 5,724.7 亿（CAGR 9.77%）",
         coverage=None, notes="口径为经经纪渠道的保费规模，不是中介佣金收入"),
    dict(id="SRC-AON", type="company_filing", name="SEC EDGAR",
         title="Aon plc 10-K FY2025（财年截至 2025-12-31，2026-02-13 申报）",
         url="https://www.sec.gov/Archives/edgar/data/315293/000162828026008116/aon-20251231.htm",
         queried_at="2027-01-02T01:36:00+08:00", published_at="2026-02-13", period="FY2025",
         locator="Aon FY2025：收入 172 亿美元（+9%，有机 +6%）、GAAP 经营利润率 25.3%、调整后经营利润率 32.4%、归母净利 36.95 亿、自由现金流 32 亿",
         coverage=None, notes="直接对手同口径对比，用于第二章规模与利润率差距"),
]

facts = []


def _ptype(period):
    if period in ("2026Q1-Q3", "2026Q4TTM"):
        return "YTD" if period == "2026Q1-Q3" else "TTM"
    if period == "2026Q3":
        return "Q"
    if period in ("FY2022-FY2025", "FY2026-FY2028"):
        return "PERIOD"
    if period == "2026-12-31":
        return "POINT"
    return "FY"


def add(fid, metric, label, value, unit, period, source_ids, status="reported", field=None,
        calc=None, notes=None, category="financial", data_date=None, disclosed_at=None):
    facts.append(dict(id=fid, category=category, metric=metric, label=label, value=value, unit=unit,
                      period=period, period_type=_ptype(period), data_date=data_date or END.get(period),
                      disclosed_at=disclosed_at or {"SRC-10K-FY25": "2026-02-25",
                                                    "SRC-10K-FY23": "2024-02-22",
                                                    "SRC-10K-FY22": "2023-02-24",
                                                    "SRC-WIND": "2026-10-29"}.get(source_ids[0]),
                      source_ids=source_ids, source_field=field, status=status,
                      calculation=calc, restated=False, confidence="high", notes=notes))


D = {
    "revenue": {"FY2022": 8866, "FY2023": 9483, "FY2024": 9930, "FY2025": 9708},
    "cost": {"FY2022": 7688, "FY2023": 8118, "FY2024": 9303, "FY2025": 7474},
    "salaries": {"FY2022": 5065, "FY2023": 5344, "FY2024": 5502, "FY2025": 5625},
    "opex": {"FY2022": 1776, "FY2023": 1815, "FY2024": 1833, "FY2025": 1408},
    "op": {"FY2022": 1178, "FY2023": 1365, "FY2024": 627, "FY2025": 2234},
    "interest": {"FY2022": 208, "FY2023": 235, "FY2024": 263, "FY2025": 260},
    "other": {"FY2022": 288, "FY2023": 146, "FY2024": -262, "FY2025": -21},
    "pretax": {"FY2022": 1258, "FY2023": 1276, "FY2024": 102, "FY2025": 1953},
    "tax": {"FY2022": 194, "FY2023": 215, "FY2024": 192, "FY2025": 318},
    "net": {"FY2022": 1009, "FY2023": 1055, "FY2024": -98, "FY2025": 1605},
    "assets": {"FY2022": 31769, "FY2023": 29090, "FY2024": 27681, "FY2025": 29530},
    "equity": {"FY2022": 10093, "FY2023": 9593, "FY2024": 8017, "FY2025": 8052},
    "equity_parent": {"FY2022": 10016, "FY2023": 9520, "FY2024": 7940, "FY2025": 7976},
    "cash": {"FY2022": 1262, "FY2023": 1424, "FY2024": 1890, "FY2025": 3132},
    "debt": {"FY2022": 4721, "FY2023": 5217, "FY2024": 5309, "FY2025": 6306},
    "lease": {"FY2022": 746, "FY2023": 717, "FY2024": 620, "FY2025": 597},
    "goodwill": {"FY2022": 10173, "FY2023": 10195, "FY2024": 8799, "FY2025": 8938},
    "intang": {"FY2022": 2273, "FY2023": 2016, "FY2024": 1295, "FY2025": 1141},
    "recv": {"FY2022": 2387, "FY2023": 2572, "FY2024": 2494, "FY2025": 2702},
    "fid": {"FY2022": 11772, "FY2023": 9073, "FY2024": 9504, "FY2025": 10445},
    "pension_liab": {"FY2022": 480, "FY2023": 563, "FY2024": 615, "FY2025": 660},
    "pension_asset": {"FY2022": 827, "FY2023": 588, "FY2024": 530, "FY2025": 529},
    "cfo": {"FY2022": 812, "FY2023": 1345, "FY2024": 1512, "FY2025": 1775},
    "cfi": {"FY2022": -173, "FY2023": -1085, "FY2024": 250, "FY2025": 447},
    "cff": {"FY2022": -3445, "FY2023": -1200, "FY2024": -459, "FY2025": -936},
    "capex": {"FY2022": 204, "FY2023": 242, "FY2024": 245, "FY2025": 229},
    "da": {"FY2022": 567, "FY2023": 505, "FY2024": 456, "FY2025": 418},
    "div": {"FY2022": 369, "FY2023": 352, "FY2024": 354, "FY2025": 358},
    "buyback": {"FY2022": 3530, "FY2023": 1000, "FY2024": 901, "FY2025": 1650},
}
D2021 = {"equity": 13308, "debt": 4587, "lease": 884, "cash": 4486}
ADJ_OP = {"FY2022": 1851, "FY2023": 2082, "FY2024": 2378, "FY2025": 2449}

LABEL = dict(revenue="总收入", cost="服务成本合计", salaries="薪酬与福利", opex="其他经营费用",
             op="经营利润", interest="利息费用", other="其他收益（净额）", pretax="税前利润",
             tax="所得税费用", net="归母净利润", assets="资产总计", equity="股东权益合计",
             equity_parent="归母股东权益", cash="现金及现金等价物", debt="有息债务合计",
             lease="租赁负债合计", goodwill="商誉", intang="无形资产净额", recv="应收账款净额",
             fid="代客资金（受托资产）", pension_liab="退休福利负债", pension_asset="退休福利资产",
             cfo="经营活动现金流净额", cfi="投资活动现金流净额", cff="筹资活动现金流净额",
             capex="资本开支（含软件）", da="折旧与摊销", div="现金股息支付", buyback="股份回购金额")

METRIC = dict(revenue="revenue", cost="cost_of_sales", salaries="salaries_and_benefits",
              opex="other_operating_expenses", op="operating_profit", interest="interest_expense",
              other="other_income", pretax="pretax_profit", tax="income_tax_expense",
              net="net_profit_parent", assets="total_assets", equity="equity_total",
              equity_parent="equity_parent", cash="cash_and_equivalents",
              debt="interest_bearing_debt", lease="lease_liabilities", goodwill="goodwill",
              intang="intangible_assets", recv="receivables", fid="fiduciary_assets",
              pension_liab="pension_liability", pension_asset="pension_assets",
              cfo="cfo", cfi="cfi", cff="cff", capex="capex",
              da="depreciation_amortization", div="dividends_paid", buyback="share_repurchases")

WIND_FIELDS = {"revenue": "revenue", "net": "net_profit_parent", "assets": "total_assets",
               "equity": "equity_total", "equity_parent": "equity_parent", "cfo": "cfo",
               "cfi": "cfi", "cff": "cff", "capex": "capex"}
OP_NOTES = ("FY2022 含减值 81、重组 99、交易与转型 181；FY2023 含重组 68、交易与转型 386；"
            "FY2024 含 TRANZACT 相关商誉减值 1,042 与重组 61；FY2025 减值与重组均为零、交易与转型仅 23。"
            "均在经营利润内，不剔除")

for y in YEARS:
    base_src = {"FY2022": "SRC-10K-FY22", "FY2023": "SRC-10K-FY23"}.get(y, "SRC-10K-FY25")
    for k, series in D.items():
        src_ids = ([("SRC-WIND")] if k in WIND_FIELDS else []) + [base_src]
        if k in ("revenue", "net", "assets", "equity", "cfo") and y in ("FY2024", "FY2025"):
            src_ids = src_ids + ["SRC-FIN"]
        add(f"F-{y}-{k.upper()}", METRIC[k], f"{y} {LABEL[k]}", series[y], "USD_million", y, src_ids,
            field=WIND_FIELDS.get(k, k), notes=(OP_NOTES if k == "op" else None))
for k, v in D2021.items():
    add(f"F-FY2021-{k.upper()}", METRIC[k], f"FY2021 期末{LABEL[k]}", v, "USD_million", "FY2021",
        ["SRC-10K-FY22"], field=k, notes="仅用于计算 FY2022 平均投入资本与平均权益，不构成趋势年份")

for i, y in enumerate(YEARS):
    prev = YEARS[i - 1] if i > 0 else "FY2021"
    rev, cost, net = D["revenue"][y], D["cost"][y], D["net"][y]
    eq, assets, op = D["equity"][y], D["assets"][y], D["op"][y]
    eqp = D["equity_parent"][y]
    prev_eq = D["equity"][prev] if prev in D else D2021["equity"]
    prev_eqp = D["equity_parent"][prev] if prev in D else None
    avg_eq = (eqp + prev_eqp) / 2 if prev_eqp is not None else eqp
    liab = assets - eq
    ic = eq + D["debt"][y] + D["lease"][y] - D["cash"][y]
    prev_ic = (D[prev]["equity"] + D[prev]["debt"] + D[prev]["lease"] - D[prev]["cash"]) \
        if prev in D else (D2021["equity"] + D2021["debt"] + D2021["lease"] - D2021["cash"])
    avg_ic = (ic + prev_ic) / 2
    base_src = {"FY2022": "SRC-10K-FY22", "FY2023": "SRC-10K-FY23"}.get(y, "SRC-10K-FY25")

    add(f"F-{y}-NOPAT-N", "nopat_normalized", f"{y} 税后经营利润（21% 正常税率）", round(op * 0.79, 3),
        "USD_million", y, [base_src], status="calculated",
        calc={"formula": "operating_profit × (1 − 21%)", "value": round(op * 0.79, 3),
              "input_fact_ids": [f"F-{y}-OP"]},
        notes="用于 ROIC 与经营模型，避免个别年份税务一次性项目")
    add(f"F-{y}-NOPAT-ADJ", "nopat_adjusted", f"{y} 调整后税后经营利润", round(ADJ_OP[y] * 0.79, 3),
        "USD_million", y, ["SRC-10K-FY25"], status="calculated",
        calc={"formula": "adjusted_operating_income × (1 − 21%)", "value": round(ADJ_OP[y] * 0.79, 3),
              "input_fact_ids": [f"F-{y}-ADJ-OP"]})
    add(f"F-{y}-IC", "invested_capital", f"{y} 期末投入资本", round(ic, 3), "USD_million", y, [base_src],
        status="calculated",
        calc={"formula": "equity_total + interest_bearing_debt + lease_liabilities − cash",
              "value": round(ic, 3),
              "input_fact_ids": [f"F-{y}-EQUITY", f"F-{y}-DEBT", f"F-{y}-LEASE", f"F-{y}-CASH"]},
        notes="不含代客资金（资产与负债等额对冲，净额为零）")
    add(f"F-{y}-NM", "net_margin", f"{y} 净利率（归母口径）", round(net / rev, 6), "ratio", y,
        ["SRC-WIND"], status="calculated",
        calc={"formula": "net_profit_parent / revenue", "value": round(net / rev, 6),
              "input_fact_ids": [f"F-{y}-NET", f"F-{y}-REVENUE"]},
        notes="Wind 披露的销售净利率按含少数股东的净利润计算，与此处归母口径差 0.1-0.2pp")
    add(f"F-{y}-ROE", "roe", f"{y} 净资产收益率（平均归母权益）", round(net / avg_eq, 6), "ratio", y,
        ["SRC-WIND"], status="calculated",
        calc={"formula": "net_profit_parent / 平均归母权益", "value": round(net / avg_eq, 6),
              "input_fact_ids": ([f"F-{y}-NET", f"F-{y}-EQUITY_PARENT", f"F-{prev}-EQUITY_PARENT"]
                                 if prev_eqp is not None else
                                 [f"F-{y}-NET", f"F-{y}-EQUITY_PARENT"])},
        notes=("FY2022 平均权益以年末数近似：Wind 未覆盖 FY2021 归母权益，FY2021 若用股东权益合计 13,308 近似，"
               "ROE 为 7.9%，与 8.1% 相差 0.2pp" if prev_eqp is None else None))
    add(f"F-{y}-DTA", "debt_to_assets", f"{y} 资产负债率", round(liab / assets, 6), "ratio", y,
        ["SRC-WIND"], status="calculated",
        calc={"formula": "total_liabilities / total_assets", "value": round(liab / assets, 6),
              "input_fact_ids": [f"F-{y}-LIAB", f"F-{y}-ASSETS"]},
        notes="含代客资金；剔除代客资金后另算，见报告第三章")
    add(f"F-{y}-LIAB", "total_liabilities", f"{y} 负债合计", round(liab, 3), "USD_million", y, ["SRC-WIND"],
        field="total_liabilities")
    add(f"F-{y}-ROIC", "roic", f"{y} 投入资本回报率（GAAP 经营利润）", round(op * 0.79 / avg_ic, 6),
        "ratio", y, ["SRC-WIND"], status="calculated",
        calc={"formula": "nopat_normalized / 平均投入资本", "value": round(op * 0.79 / avg_ic, 6),
              "input_fact_ids": [f"F-{y}-NOPAT-N", f"F-{y}-IC"]},
        notes="含商誉减值与重组等一次性项目，故 2024 年偏低")
    add(f"F-{y}-ROIC-ADJ", "roic_adjusted", f"{y} 投入资本回报率（调整后经营利润）",
        round(ADJ_OP[y] * 0.79 / avg_ic, 6), "ratio", y, ["SRC-WIND"], status="calculated",
        calc={"formula": "nopat_adjusted / 平均投入资本", "value": round(ADJ_OP[y] * 0.79 / avg_ic, 6),
              "input_fact_ids": [f"F-{y}-NOPAT-ADJ", f"F-{y}-IC"]},
        notes="剔除减值、无形资产摊销、重组与交易费用后的口径，用于护城河资本回报检验")
    for y2 in (y,):
        add(f"F-{y2}-ADJ-OP", "adjusted_operating_income", f"{y2} 调整后经营利润", ADJ_OP[y2],
            "USD_million", y2, ["SRC-10K-FY25"], category="adjusted",
            notes="公司口径：剔除减值、无形资产摊销、重组与交易转型费用后的经营利润")

for y in YEARS:
    add(f"F-{y}-ADJ-NI", "adjusted_net_profit", f"{y} 调整后净利润", None, "USD_million", y,
        ["SRC-PR-Q4"], status="not_applicable",
        notes=("公司披露 FY2024 调整后净利 1,665、FY2025 1,686（调整后摊薄 EPS 16.29、17.08）；"
               "FY2022-FY2023 未取得公司口径调整后净利原件，且该字段不在金融数据技能覆盖范围内，"
               "本列不得追溯为可复算趋势，报告第三章以调整后经营利润与 GAAP 归母净利并列"
               if y in ("FY2024", "FY2025") else
               "FY2022-FY2023 公司未在年度新闻稿给出可直接引用的调整后净利，金融技能亦未覆盖；报告以调整后经营利润替代，缺口在此列明"))
    add(f"F-{y}-GM", "gross_margin", f"{y} 毛利率", None, "ratio", y, ["SRC-WIND"],
        status="not_applicable",
        notes="服务业无营业成本行，10-K 与 Wind 均不披露毛利率；Wind 该行为空值。报告以经营利润率（2025 年 23.0%）与净利率（16.5%）替代，并在第三章说明")
for y, eps in (("FY2024", 16.29), ("FY2025", 17.08)):
    add(f"F-{y}-ADJ-EPS", "adjusted_eps_diluted", f"{y} 调整后摊薄每股收益", eps, "USD_per_share", y,
        ["SRC-PR-Q4"], category="adjusted")

# ---------- 分部与服务 ----------
SEG = {"FY2022": dict(hwc=5287, rb=3460, hwc_op=1382, rb_op=734),
       "FY2023": dict(hwc=5582, rb=3735, hwc_op=1565, rb_op=813),
       "FY2024": dict(hwc=5777, rb=4038, hwc_op=1717, rb_op=958),
       "FY2025": dict(hwc=5254, rb=4334, hwc_op=1681, rb_op=1072)}
for y, s in SEG.items():
    src = {"FY2022": "SRC-10K-FY22", "FY2023": "SRC-10K-FY23"}.get(y, "SRC-10K-FY25")
    for key, met, lab in (("hwc", "segment_revenue_hwc", "健康、财富与职业（HWC）分部收入"),
                          ("rb", "segment_revenue_rb", "风险与经纪（R&B）分部收入"),
                          ("hwc_op", "segment_operating_income_hwc", "HWC 分部经营利润"),
                          ("rb_op", "segment_operating_income_rb", "R&B 分部经营利润")):
        add(f"F-{y}-SEG-{key.upper()}", met, f"{y} {lab}", s[key], "USD_million", y, [src],
            category="segment",
            notes=("分部收入合计与合并收入的差额为代客资金利息与公司层面项目" if key == "hwc" else None))

SVC = dict(broking=4334, consulting=3284, outsourced=1165, other=644)
for k, v in SVC.items():
    add(f"F-FY2025-SVC-{k.upper()}", f"revenue_service_{k}", f"FY2025 服务收入：{k}", v, "USD_million",
        "FY2025", ["SRC-10K-FY25"], category="segment",
        notes="按 10-K Note 4 分服务类型：经纪 4,334、咨询 3,284、外包管理 1,165、其他 644，合计 9,427，另有代垫费用与利息 281")
for k, v, lab in (("NA", 4604, "北美"), ("EU", 3645, "欧洲"), ("INTL", 1178, "国际（亚太与其他）")):
    add(f"F-FY2025-GEO-{k}", "revenue_geography", f"FY2025 {lab}收入", v, "USD_million", "FY2025",
        ["SRC-10K-FY25"], category="segment")
for seg, v, met in (("HWC", 6406, "goodwill_hwc"), ("RB", 2532, "goodwill_rb")):
    add(f"F-FY2025-GW-{seg}", met, f"FY2025 期末 {seg} 报告单元商誉", v, "USD_million", "FY2025",
        ["SRC-10K-FY25"])

# ---------- 2026 年进度 ----------
add("F-FY2026-9M-REV", "revenue", "2026 年前九个月收入", 7338, "USD_million", "2026Q1-Q3",
    ["SRC-WIND", "SRC-PR-Q3"], field="revenue", data_date="2026-09-30",
    notes="同比 +8.4%；有机 +4%、收购贡献 3%、汇率 1%")
add("F-FY2026-9M-OP", "operating_profit", "2026 年前九个月经营利润", 1244, "USD_million", "2026Q1-Q3",
    ["SRC-PR-Q3"], data_date="2026-09-30")
add("F-FY2026-9M-NET", "net_profit_parent", "2026 年前九个月归母净利润", 829, "USD_million",
    "2026Q1-Q3", ["SRC-WIND", "SRC-PR-Q3"], field="net_profit_parent", data_date="2026-09-30")
add("F-FY2026-9M-CFO", "cfo", "2026 年前九个月经营现金流", 1213, "USD_million", "2026Q1-Q3",
    ["SRC-WIND"], field="cfo", data_date="2026-09-30")
add("F-FY2026-9M-ADJ-OP", "adjusted_operating_income", "2026 年前九个月调整后经营利润", 1556,
    "USD_million", "2026Q1-Q3", ["SRC-PR-Q3"], category="adjusted", data_date="2026-09-30",
    notes="调整后经营利润率 21.2%，同比 +100bps")
add("F-FY2026-9M-ADJ-EPS", "adjusted_eps_diluted", "2026 年前九个月调整后摊薄 EPS", 10.70,
    "USD_per_share", "2026Q1-Q3", ["SRC-PR-Q3"], category="adjusted", data_date="2026-09-30",
    notes="同比 +19%")
add("F-FY2026-9M-FCF", "free_cash_flow", "2026 年前九个月自由现金流", 1064, "USD_million",
    "2026Q1-Q3", ["SRC-PR-Q3"], data_date="2026-09-30")
add("F-FY2025-FCF", "free_cash_flow", "FY2025 自由现金流（公司口径）", 1550, "USD_million", "FY2025",
    ["SRC-PR-Q4"], notes="CFO 1,775 − 资本开支 229 = 1,546，与公司口径 1,550 差 4 百万美元")
add("F-FY2025-ADJ-EBITDA", "adjusted_ebitda", "FY2025 调整后 EBITDA（公司口径）", 2640,
    "USD_million", "FY2025", ["SRC-PR-Q4"], notes="占收入 27.2%")

Q3 = dict(cash=1946, debt=6532, lease=566, goodwill=9778, equity_parent=7764, equity=7840,
          assets=29996, pension_liab=583, pension_asset=586, nci=76)
Q3_FIELD = dict(assets="total_assets", equity="equity_total", equity_parent="equity_parent")
for k, v in Q3.items():
    add(f"F-2026Q3-{k.upper()}", METRIC.get(k, k), f"2026-09-30 {LABEL.get(k, '少数股东权益')}", v,
        "USD_million", "2026Q1-Q3",
        ["SRC-WIND"] if k in Q3_FIELD else ["SRC-10Q-Q3"], field=Q3_FIELD.get(k), data_date="2026-09-30")

# ---------- 并购、剥离与商誉 ----------
add("F-ACQ-NEWFRONT", "acquisition_price_newfront", "Newfront 收购对价（2026-01-27 交割）", 1050.0,
    "USD_million", "FY2026", ["SRC-10Q-Q3"], data_date="2026-01-27",
    notes="9 亿美元现金＋1.5 亿美元置换股权；标的为美国科技驱动的商业保险经纪，2026 年 2 月起并表")
add("F-ACQ-CUSHON", "acquisition_price_cushon", "Cushon 收购对价（2026 年交割）", 200.0, "USD_million",
    "FY2026", ["SRC-10Q-Q3"], data_date="2026-06-30",
    notes="1.5 亿英镑现金（约 2.0 亿美元）＋最多 1 亿英镑或有对价；英国职场养老金平台")
add("F-ACQ-AFW", "acquisition_price_afw", "AFW 51% 股权对价（2026 年交割）", 58.0, "USD_million",
    "FY2026", ["SRC-10Q-Q3"], data_date="2026-09-30", notes="取得控制权，少数股东保留 49%")
add("F-DIV-TRANZACT", "divestiture_tranzact", "TRANZACT 处置相关商誉减值", 1042.0, "USD_million",
    "FY2024", ["SRC-10K-FY25"], data_date="2024-12-31",
    notes="BDO 报告单元商誉减值 1,042；2024-12-31 交割，出售所得 619；标的自 2024 年收入 785、经营利润 148")
add("F-DIV-WILLISRE", "divestiture_willis_re_earnout", "Willis Re 出售的或有对价（2025-04 收到）",
    750.0, "USD_million", "FY2025", ["SRC-10K-FY25"], data_date="2025-04-30",
    notes="2025 年 4 月收到的 earnout，相关收益 2024 年已确认；2025 年投资活动现金流中的出售所得 870 含此笔")
add("F-GW-PEAK", "goodwill_peak", "商誉历史峰值（2023-12-31）", 10195, "USD_million", "FY2023",
    ["SRC-10K-FY23"])
add("F-GW-IMPAIR", "goodwill_impairment_cumulative", "FY2022-FY2025 累计商誉减值", 1123.0,
    "USD_million", "FY2022-FY2025", ["SRC-10K-FY25"], data_date="2025-12-31",
    notes="FY2022 81＋FY2024 1,042；溢价清偿率 11.0%（1,123÷峰值 10,195）；剩余商誉 8,938（HWC 6,406／R&B 2,532）")

# ---------- 债务、养老金与资本配置 ----------
add("F-DEBT-RATE", "weighted_average_interest_rate", "有息债务加权平均利率", 0.0432, "ratio", "FY2025",
    ["SRC-10K-FY25"], notes="利息费用 260 ÷ 平均有息债务约 5,800 ≈ 4.4%")
add("F-PENSION-NET", "pension_net_asset", "退休福利净额（2026-09-30，资产为正）", 3.0, "USD_million",
    "2026Q1-Q3", ["SRC-10Q-Q3"], data_date="2026-09-30",
    notes="负债 583、资产 586；2025-12-31 为负债 660 对资产 529（净负债 131）")
add("F-BUYBACK-AUTH", "repurchase_authorization_remaining", "剩余回购授权（2025-12-31）", 1300.0,
    "USD_million", "FY2025", ["SRC-10K-FY25"],
    notes="按 2025-12-31 收盘 328.60 美元可回购约 3.93 百万股；2026 年前九个月已回购 970")
add("F-BUYBACK-4Y", "share_repurchases_4y", "FY2022-FY2025 累计回购", 7081.0, "USD_million",
    "FY2022-FY2025", ["SRC-10K-FY25", "SRC-10K-FY23"], data_date="2025-12-31")
add("F-DIV-4Y", "dividends_4y", "FY2022-FY2025 累计现金股息", 1433.0, "USD_million",
    "FY2022-FY2025", ["SRC-10K-FY25", "SRC-10K-FY23"], data_date="2025-12-31")
add("F-DPS-2026", "dps", "2026 年年化每股股息", 3.84, "USD_per_share", "FY2026", ["SRC-10K-FY25"],
    data_date="2026-02-03", notes="2026 年 2 月董事会批准季度股息 0.96 美元")

# ---------- 指引与计划 ----------
add("F-GUIDE-2026", "guidance_organic_growth", "2026 年有机增长指引", 0.04, "ratio", "FY2026",
    ["SRC-PR-Q3"], data_date="2026-10-29", notes="公司口径「中个位数」有机增长；前九个月实际 +4%")
add("F-PROPEL-COST", "restructuring_program_cost", "Propel 计划现金成本（2026-2028）", 625.0,
    "USD_million", "FY2026-FY2028", ["SRC-PR-Q3"], data_date="2026-10-29",
    notes="2026 年 10 月宣布的 AI 与流程再造计划：三年 6.25 亿美元现金成本，目标年化节约 4 亿美元，2028 年调整后经营利润率约 30%")
add("F-PROPEL-SAVE", "restructuring_program_savings", "Propel 目标年化节约", 400.0, "USD_million",
    "FY2026-FY2028", ["SRC-PR-Q3"], data_date="2026-10-29")
add("F-WILLISRE-JV", "associates_headwind", "Willis Re 合资公司对 2026 年调整后 EPS 的拖累", -0.30,
    "USD_per_share", "FY2026", ["SRC-PR-Q3"], data_date="2026-10-29")

# ---------- 股本与行情 ----------
add("F-SHARES-OUT", "shares_outstanding", "流通在外普通股", 92.3, "million_shares", "2026Q1-Q3",
    ["SRC-10Q-Q3"], data_date="2026-09-30",
    notes="2025-12-31 为 95.08 百万股，回购后降至 92.3 百万股")
add("F-QUOTE", "price", "收盘价", 351.32, "USD_per_share", "2026-12-31", ["SRC-MKT"])
add("F-MKT-CAP", "market_cap", "总市值", 32397.0, "USD_million", "2026-12-31", ["SRC-MKT"])
add("F-PE-TTM", "pe_ttm", "市盈率（TTM）", 20.71, "x", "2026-12-31", ["SRC-MKT"])
add("F-PB", "pb", "市净率", 4.17, "x", "2026-12-31", ["SRC-MKT"])
add("F-DIV-YIELD", "dividend_yield", "股息率", 0.0108, "ratio", "2026-12-31", ["SRC-MKT"])
add("F-NET-TTM", "net_profit_ttm", "归母净利润（TTM）", 1564.0, "USD_million", "2026Q4TTM",
    ["SRC-PR-Q3", "SRC-PR-Q4"], status="calculated", data_date="2026-09-30",
    calc={"formula": "FY2025 归母净利 1,605 − 2025 年前九个月 870 ＋ 2026 年前九个月 829", "value": 1564.0,
          "input_fact_ids": ["F-FY2025-NET", "F-FY2026-9M-NET"]},
    notes="与 PE(TTM) 20.71 复算一致：323.97 亿美元 ÷ 15.64 亿美元 = 20.71；2025 年前九个月 870 取自 10-Q 比较期，未单列事实")

# ---------- 行业与对手 ----------
add("F-IND-TOP20", "industry_top20_revenue", "全球前 20 大经纪商 2025 年合计收入", 122000.0,
    "USD_million", "FY2025", ["SRC-BEINSURE"], category="industry", data_date="2025-12-31",
    notes="AM Best 排名口径；Marsh 270 亿、Aon 171.8 亿、Gallagher 137.8 亿、WTW 97.1 亿、Brown & Brown 59 亿")
add("F-IND-MKT-NARROW", "industry_market_size", "全球保险经纪市场（窄口径，2026E）", 131330.0,
    "USD_million", "FY2026", ["SRC-FBI"], category="industry",
    notes="The Business Research Company：2026 年 1,313.3 亿美元；Fortune Business Insights 同期 1,371.4 亿")
add("F-IND-MKT-BROAD", "industry_market_size", "全球经纪人与代理人中介收入（宽口径，2025）", 276500.0,
    "USD_million", "FY2025", ["SRC-GMI"], category="industry",
    notes="Global Market Insights：2025 年 2,765 亿美元、2035 年 6,534 亿（CAGR 9.1%）；Mordor 按保费口径 2025 年 3,273.1 亿")
add("F-IND-RATE", "industry_price_change", "全球商业保险费率变化（2026Q3）", -0.05, "ratio", "2026Q3",
    ["SRC-BEINSURE"], category="industry", data_date="2026-09-30",
    notes="Marsh 全球保险费率指数：连续第九个季度下跌；财产险 −10%、网络险 −4%、金融与专业责任 −3%、责任险 +1%")
add("F-IND-ORGANIC", "industry_organic_growth", "WTW 2026Q3 有机增速", 0.04, "ratio", "2026Q3",
    ["SRC-BEINSURE"], category="industry", data_date="2026-09-30",
    notes="同期 Marsh 5%、Aon 6%、Gallagher 5%、Brown & Brown 1.2%")
add("F-IND-MA", "industry_ma_count", "美国保险经纪并购笔数（2026 年前九月）", 473, "count",
    "2026Q1-Q3", ["SRC-FBI"], category="industry", data_date="2026-09-30",
    notes="2025 年全年 854 笔，2026 年前九月 473 笔、同比 −7.8%")
add("F-PEER-AON-REV", "peer_revenue", "Aon FY2025 收入", 17200.0, "USD_million", "FY2025",
    ["SRC-AON"], category="peer", notes="+9%，有机 +6%")
add("F-PEER-AON-ADJ-OPM", "peer_adjusted_operating_margin", "Aon FY2025 调整后经营利润率", 0.324,
    "ratio", "FY2025", ["SRC-AON"], category="peer", notes="GAAP 经营利润率 25.3%")
add("F-PEER-AON-NI", "peer_net_profit", "Aon FY2025 归母净利润", 3695.0, "USD_million", "FY2025",
    ["SRC-AON"], category="peer", notes="摊薄 EPS 17.02 美元")
add("F-PEER-AON-FCF", "peer_free_cash_flow", "Aon FY2025 自由现金流", 3200.0, "USD_million",
    "FY2025", ["SRC-AON"], category="peer", notes="自由现金流利润率 18.6%")

# ---------- 内部人 ----------
rows = json.loads((RAW / "f4_rows.json").read_text())
insider, seen = [], set()
for r in rows:
    if r["code"] not in ("P", "S") or not r["date"] or not r["shares"]:
        continue
    if r["date"] < "2023-01-01" or r["date"] > "2026-12-31":
        continue
    key = (r["owner"], r["date"], r["shares"], r["code"], r["price"])
    if key in seen:
        continue
    seen.add(key)
    title = (r["title"] or "").strip()
    role = "director" if r["is_director"] == "1" else ("executive" if title else "related_party")
    insider.append(dict(
        id=f"INS-{r['date'].replace('-', '')}-{int(r['shares'])}-{r['code']}-{len(insider)}",
        person=r["owner"], role=role, action="decrease" if r["code"] == "S" else "increase",
        status="executed", nature="active", shares=int(r["shares"]), price=r["price"],
        executed_at=r["date"], disclosed_at=r["date"], source_ids=["SRC-FORM4"],
        notes=(f"{title or '董事'}以 {r['code']} 码{'卖出' if r['code'] == 'S' else '买入'} "
               f"{int(r['shares']):,} 股，成交价 {r['price']} 美元、约 "
               f"{r['shares'] * (r['price'] or 0) / 1e6:.2f} 百万美元，交易后持股 {int(r['post'] or 0):,} 股")))
insider.sort(key=lambda z: z["executed_at"])
sales = [t for t in insider if t["action"] == "decrease"]
buys = [t for t in insider if t["action"] == "increase"]
amt_s = sum(t["shares"] * (t["price"] or 0) for t in sales) / 1e6
amt_b = sum(t["shares"] * (t["price"] or 0) for t in buys) / 1e6

insider_summary = dict(
    window="2023-01-01 至 2026-12-31",
    open_market_sales_count=len(sales), open_market_sales_usd_million=round(amt_s, 2),
    open_market_purchases_count=len(buys), open_market_purchases_usd_million=round(amt_b, 2),
    conclusion=(f"四年窗口逐份解析 Form 4 原始 XML：S 码主动卖出 {len(sales)} 笔、合计 {amt_s:.1f} 百万美元；"
                f"P 码主动买入 {len(buys)} 笔、合计 {amt_b:.1f} 百万美元。买入集中在 2026 年 2-5 月股价回落到"
                f" 255-285 美元区间：CEO Carl Hess 于 2026-05-04 买入 2,000 股（255.08 美元），"
                f"R&B 总裁 Lucy Clarke 于 2026-02-13 与 2026-05-06 两次合计买入 5,396 股，"
                f"董事 Hammond 于 2026-02-12 买入 241 股。因存在真实主动买入，不触发「主动内部人全是减持」规则。"
                f"授予（A）、代扣税（F）、期权行权（X/M）、赠与（G）按补偿或内部划转性质单列，不计入主动交易。"))
insider_coverage = dict(
    status="complete", start_date="2023-01-01", end_date="2027-01-02",
    source_ids=["SRC-FORM4", "SRC-DEF14A"], no_records_statement=None, limitation=None,
    notes=("以 SEC EDGAR Form 4 全量清单（672 份，2023-01-01 至 2026-12-31）为入口，同时覆盖 P（买入）与 S（卖出）"
           "两个方向，逐份取回原始 XML 解析出 591 行非衍生品交易；另用 DEF 14A 受益所有权表核对：Vanguard 12.33%、"
           "BlackRock 8.06%、Dodge & Cox 7.35%、MFS 6.88%、Harris 5.96%，内部人合计 376,907 股（不足 1%），"
           "无单一控制股东。"))

# ---------- 产品与关系 ----------
products = [
    dict(id="P-RB-BROKING", name="保险与再保险经纪（R&B 分部：商业险、专业险、再保与批发）",
         type="insurance_broking",
         use="为企业客户安排财产险、责任险、网络险、专业责任险与员工福利计划，向承保人询价、设计自留与转分保结构，理赔时代表客户谈判",
         charging_model="按保费一定比例收取佣金（新单与续保），部分客户按小时或固定费付费；再保与批发业务另有安排费，少数业务收取或有佣金",
         revenue_contribution="FY2025 经纪类收入 4,334 百万美元、占 44.6%（R&B 分部收入 4,346 百万美元）",
         evidence_period="FY2025", status="confirmed", source_ids=["SRC-10K-FY25"],
         notes="收入随「保费规模 × 费率 × 佣金率」变动；2026Q3 全球商业险费率 −5%，连续九个季度下跌"),
    dict(id="P-HWC-CONSULTING", name="人力资本与精算咨询（HWC 分部：健康、财富、职业）", type="consulting",
         use="为雇主设计健康与福利方案、养老金与退休计划精算、薪酬与人才咨询、职业评估与绩效体系",
         charging_model="按项目或按人头收费，养老金精算与福利经纪多为年度续约，部分按管理资产规模收费",
         revenue_contribution="FY2025 咨询类收入 3,284 百万美元、占 33.8%；HWC 分部收入 5,254 百万美元",
         evidence_period="FY2025", status="confirmed", source_ids=["SRC-10K-FY25"],
         notes="受监管的养老金与福利计划带来多年合约与高续约率，是收入里最稳的一块"),
    dict(id="P-HWC-OUTSOURCING", name="福利与养老金计划外包管理（Benefits Delivery & Administration）",
         type="outsourcing",
         use="受托管理企业健康福利账户、养老金发放与合规申报，处理参保人变更与理赔流程",
         charging_model="按参保人数收取人均月度管理费，合同多为三至五年",
         revenue_contribution="FY2025 外包管理收入 1,165 百万美元、占 12.0%", evidence_period="FY2025",
         status="confirmed", source_ids=["SRC-10K-FY25"],
         notes="原含 TRANZACT（2024-12-31 出售），出售后收入基数下降、集团利润率被动上升"),
]
relationships = [
    dict(id="REL-UPSTREAM-INSURERS", subject="Willis Towers Watson plc",
         counterparty="全球财产险与责任险承保人（Chubb、AIG、Zurich、Beazley 等，公司未点名）",
         relation="upstream", status="unconfirmed", evidence_period="FY2025", source_ids=["SRC-10K-FY25"],
         notes="经纪商向承保人取得承保能力，佣金由承保人支付；10-K 不披露承保人名单与集中度，只说明无单一客户占收入 10% 以上"),
    dict(id="REL-DOWNSTREAM-CLIENTS", subject="Willis Towers Watson plc",
         counterparty="跨国与中型企业客户（公司未点名）",
         relation="downstream", status="unconfirmed", evidence_period="FY2025", source_ids=["SRC-10K-FY25"],
         notes="以北美与欧洲中大型企业为主，服务 140 多个国家、约 47,000 名员工；10-K 披露无单一客户占收入 10% 以上"),
]

conflicts = [
    dict(topic="全球保险经纪市场规模相差 2.7 倍",
         source_ids=["SRC-FBI", "SRC-GMI", "SRC-MORDOR"], resolution_status="resolved",
         detail="Fortune Business Insights 与 The Business Research Company 给 2025 年经纪佣金口径 1,253-1,255 亿美元；Global Market Insights 的「经纪人与代理人中介收入」为 2,765 亿；Mordor 按经经纪渠道的保费口径给 3,273 亿",
         resolution="三个口径并列，不做加总或换算；判断 WTW 份额只用窄口径作分母，并标明口径",
         adopted_source="SRC-FBI"),
    dict(topic="WTW 全球排名：第三还是第四",
         source_ids=["SRC-BEINSURE"], resolution_status="resolved",
         detail="WTW 长期被市场列为三大全球经纪商之一；AM Best 2025 年收入排名中 Gallagher 137.8 亿美元已超过 WTW 97.1 亿，WTW 位列第四",
         resolution="排名按 AM Best 合并收入口径记为第四；公司披露未自称具体名次，不构成与公司陈述的直接冲突",
         adopted_source="SRC-BEINSURE"),
    dict(topic="10 年期美债收益率年末点位：5.06% 还是 5.20%",
         source_ids=["SRC-FRED", "SRC-CNBC"], resolution_status="resolved",
         detail="FRED 记录 2026-12-30 为 5.06%；CNBC 报道 12-31 收盘升至 5.20%",
         resolution="折现率基准取年末收盘 5.20%，敏感性中测试 5.06% 口径（WACC 约低 0.1pp）",
         adopted_source="SRC-CNBC"),
    dict(topic="营业利润口径：10-K 经营利润与 Wind 营业利润差 23-280 百万美元",
         source_ids=["SRC-10K-FY25", "SRC-WIND"], resolution_status="resolved",
         detail="FY2025 10-K 经营利润 2,234、Wind 营业利润 2,257（差 23，为交易与转型费用）；FY2022 10-K 1,178、Wind 1,458（差 280，主要是其他收益 288 计入）",
         resolution="估值与 ROIC 一律用 10-K 经营利润（含一次性项目），Wind 营业利润只作第二来源核对，不混用",
         adopted_source="SRC-10K-FY25"),
    dict(topic="金融数据技能覆盖期数不一致",
         source_ids=["SRC-WIND", "SRC-FIN"], resolution_status="resolved",
         detail="Wind 覆盖 FY2022-FY2025 四个完整财年与 2026 三季报；同花顺只返回 FY2025 与 FY2024 两期；两家均未覆盖 FY2021",
         resolution="财务趋势取四个完整财年（FY2022-FY2025），FY2021 仅作平均投入资本与平均权益的分母并在正文说明，不构成趋势年份",
         adopted_source="SRC-WIND"),
]

assumptions = [
    dict(id="A-WACC", name="加权平均资本成本 8.6%", scenario="base",
         statement="股权成本 9.3%（10 年期美债 5.20% ＋ 4.5% 股权风险溢价 × β 0.92），税后债务成本 3.5%（利率 4.4% × (1−21%)），按 83% 股权／17% 债务权重得 8.6%，敏感区间 7.9%-9.4%",
         basis="无风险利率取 2026-12-31 收盘 5.20%，按用户口径以美国国债为机会成本下限、不用中国国债；β 未取得近五年实测值，按保险经纪行业的中低波动特征假设 0.92 并作为缺口披露；债务权重按 2026-12-31 总市值 323.97 亿美元与 2026-09-30 有息债务 65.32 亿美元计算",
         source_ids=["SRC-CNBC", "SRC-MKT", "SRC-10Q-Q3"]),
    dict(id="A-TAX", name="经营税率 21%", scenario="base",
         statement="预测期税后经营利润统一按 21% 计算；FY2025 实际有效税率 16.3%、FY2024 异常（税前仅 102 百万美元、有效税率 188%）",
         basis="10-K 税项：低税率来自无形资产摊销抵扣、境外结构与研发抵免；预测期回到 21% 法定税率，避免把税务一次性收益当常态",
         source_ids=["SRC-10K-FY25"]),
    dict(id="A-TERMINAL", name="永续增速 3.0%、稳态增量回报 12%", scenario="base",
         statement="永续增速 3.0%（保费通胀 3%-4% 减去费率下行拖累）；稳态增量回报 12%，高于 8.6% 资本成本、低于 FY2025 调整后 ROIC 16.2%",
         basis="商业险费率 2026Q3 −5%、连续九个季度下跌，长期只能靠暴露增长与新客户；稳态 12% 反映规模劣势下的再投资回报",
         source_ids=["SRC-BEINSURE", "SRC-10K-FY25"]),
    dict(id="A-BETA", name="β 假设 0.92（缺口）", scenario="base",
         statement="未取得 WTW 近五年实测 β，按保险经纪行业 0.9-1.0 区间取 0.92；β 每变动 0.1，股权成本变动 0.45pp",
         basis="金融数据技能未返回 β 字段，取不到历史价格序列；以 WACC 7.9%/8.6%/9.4% 三档覆盖 β 0.8-1.1 的可能区间",
         source_ids=["SRC-MKT"]),
    dict(id="A-MODEL-CASH", name="模型现金流高于报表自由现金流约 200 百万美元", scenario="base",
         statement="模型用经营利润折企业自由现金流，不再扣利息、也不把租赁付款计入资本开支；报表自由现金流还包含现金利息与租赁付款，故模型口径每年高约 200 百万美元",
         basis="FY2025 报表自由现金流 1,550；模型同口径（EBIT 2,234×0.79＋折旧摊销 418−资本开支 229−营运资本增量）约 1,741，差额主要来自税后利息约 205 与租赁现金约 97",
         source_ids=["SRC-10K-FY25"]),
]

SRC_DATE = {"SRC-10K-FY25": "2026-02-25", "SRC-10K-FY23": "2024-02-22", "SRC-10K-FY22": "2023-02-24",
            "SRC-10Q-Q3": "2026-10-29", "SRC-PR-Q3": "2026-10-29", "SRC-PR-Q4": "2026-02-03",
            "SRC-DEF14A": "2026-03-27", "SRC-FORM4": "2026-12-31", "SRC-WIND": "2026-10-29",
            "SRC-FIN": "2026-02-25", "SRC-MKT": "2026-12-31", "SRC-FRED": "2026-12-31",
            "SRC-CNBC": "2026-12-31", "SRC-BEINSURE": "2026-11-02", "SRC-FBI": "2026-11-02",
            "SRC-GMI": "2026-08-01", "SRC-MORDOR": "2026-09-11", "SRC-AON": "2026-02-13"}
PERIOD_DATE = {"FY2021": "2021-12-31", "FY2022": "2022-12-31", "FY2023": "2023-12-31",
               "FY2024": "2024-12-31", "FY2025": "2025-12-31", "FY2026": "2026-10-29",
               "2026Q1-Q3": "2026-09-30", "2026Q4TTM": "2026-09-30", "2026Q3": "2026-09-30",
               "FY2026-FY2028": "2026-10-29", "FY2022-FY2025": "2025-12-31", "2026-12-31": "2026-12-31",
               "2026": "2026-12-31"}
for f in facts:
    if not f.get("data_date"):
        f["data_date"] = PERIOD_DATE.get(f["period"])
    if not f.get("disclosed_at") and f.get("source_ids"):
        f["disclosed_at"] = SRC_DATE.get(f["source_ids"][0])

pack = dict(
    schema_version="1.0.0",
    research=dict(company_name="Willis Towers Watson Public Limited Company", company="Willis Towers Watson",
                  ticker="WTW", exchange="NASDAQ",
                  security_class="Ordinary Shares, nominal value $0.000304635",
                  as_of_date="2027-01-02", as_of_time="2027-01-02T02:30:00+08:00",
                  financials_through="2025-12-31", market_data_as_of="2026-12-31T16:00:00-05:00",
                  currency="USD", unit="USD_million", accounting_standard="US GAAP",
                  delivery_mode="complete", listed_at="2016-01-04", limitations=[],
                  fiscal_year_end="12-31",
                  ownership_controller="无实际控制人、非国有控股：爱尔兰注册的单一类别普通股公司，前五大股东全为资产管理机构（Vanguard 12.33%、BlackRock 8.06%、Dodge & Cox 7.35%、MFS 6.88%、Harris 5.96%），合计 42.6%；董事会以独立董事为主、董事长亦为独立董事，不存在家族、产业集团或国资委背景的控股股东，穿透到最终受益人为分散的公募基金与养老金持有人"),
    sources=sources, facts=facts, products=products, relationships=relationships,
    insider_transactions=insider, insider_summary=insider_summary, insider_coverage=insider_coverage,
    assumptions=assumptions, conflicts=conflicts,
    institution_forecasts=[dict(id="FC-GAP-ALL", kind="gap", institution="无可核验的机构一致预期",
                                source_ids=["SRC-MKT"], locator="未取得覆盖 FY2026/FY2027 的一致预期样本",
                                published_at="2026-12-31", estimate_as_of="2026-12-31",
                                period="FY2027", period_type="FY", metric="eps_diluted", value=None,
                                currency="USD", unit="USD_per_share", sample_count=0, aggregation=None,
                                sample_window=None,
                                notes="本轮未取得可核验的机构 FY2026/FY2027 收入与 EPS 预测样本及目标价，不引用一致预期；第六章的市场预期用公司披露的前九个月实际（调整后 EPS 10.70 美元、有机 +4%）与反向 DCF 表示")],
    quote=dict(ticker="WTW", exchange="NASDAQ", security_class="Ordinary Shares, nominal value $0.000304635",
               currency="USD", price=351.32, market_cap=32397 * 1e6,
               as_of="2026-12-31T16:00:00-05:00", source_ids=["SRC-MKT", "SRC-10Q-Q3"],
               share_count_fact_id="F-SHARES-OUT",
               notes="92.3 百万股（2026-09-30）×351.32 美元≈324.3 亿美元；同花顺总市值 323.97 亿美元，差额来自股数时点，量级一致"))


# ---------- 经营模型与估值 ----------
def drv(v, p, m, da, capex, wc, tax):
    return dict(volume_growth=v, price_growth=p, margin_change=m, da_rate=da, capex_rate=capex,
                wc_rate=wc, tax_rate=tax)


def scen(basis_text, rate, g, inc, drivers, roll, prob):
    periods = ["2027-12-31", "2028-12-31", "2029-12-31", "2030-12-31", "2031-12-31"]
    years = [1.0, 2.0, 3.0, 4.0, 5.0]
    return dict(basis=basis_text, discount_rate=rate,
                terminal=dict(type="perpetuity", growth_rate=g, incremental_return=inc,
                              basis=f"永续增速 {g:.1%}、稳态增量资本回报 {inc:.0%}"),
                roll_forward=roll, probability=prob,
                forecast=[dict(period_end=p, years=y, drivers=d)
                          for p, y, d in zip(periods, years, drivers)])


base_d = [drv(0.030, 0.000, 0.0080, 0.044, 0.024, 0.18, 0.21),
          drv(0.032, 0.003, 0.0150, 0.044, 0.024, 0.18, 0.21),
          drv(0.033, 0.005, 0.0100, 0.044, 0.024, 0.18, 0.21),
          drv(0.032, 0.005, 0.0060, 0.044, 0.024, 0.18, 0.21),
          drv(0.030, 0.005, 0.0040, 0.044, 0.024, 0.18, 0.21)]
bull_d = [drv(0.050, 0.015, 0.0230, 0.044, 0.024, 0.15, 0.21),
          drv(0.048, 0.015, 0.0180, 0.044, 0.024, 0.15, 0.21),
          drv(0.045, 0.015, 0.0140, 0.044, 0.024, 0.15, 0.21),
          drv(0.042, 0.015, 0.0100, 0.044, 0.024, 0.15, 0.21),
          drv(0.038, 0.015, 0.0080, 0.044, 0.024, 0.15, 0.21)]
bear_d = [drv(0.010, -0.010, -0.0050, 0.046, 0.026, 0.25, 0.22),
          drv(0.010, -0.010, -0.0040, 0.046, 0.026, 0.25, 0.22),
          drv(0.015, -0.005, -0.0030, 0.046, 0.026, 0.25, 0.22),
          drv(0.018, 0.000, -0.0020, 0.046, 0.026, 0.25, 0.22),
          drv(0.020, 0.005, -0.0010, 0.046, 0.026, 0.25, 0.22)]

pack["valuation"] = dict(
    ticker="WTW", exchange="NASDAQ", security_class="Ordinary Shares, nominal value $0.000304635",
    currency="USD", unit="USD_million", as_of_date="2027-01-02", method="fcff",
    benchmark_scenario="base", required_discount=0.25,
    margin_basis="以基准情景权益价值为锚，要求 25% 折价覆盖四项不确定：商业险费率连续九个季度下跌对佣金收入的传导、Propel 计划 6.25 亿美元投入能否兑出 4 亿美元年化节约、Newfront 10.5 亿美元收购的整合与商誉、以及排名滑到第四后的规模劣势。",
    scenarios=dict(
        bear=scen("商业险费率继续下跌、价格贡献转负，量增只有 1%-2%；Propel 节约兑现慢，GAAP 经营利润率从 21.7% 降到 20.5%；营运资本占用 25%、资本开支 2.6%，WACC 9.4%、永续 2.0%、稳态增量回报 9%",
                  0.094, 0.020, 0.09, bear_d,
                  dict(period_end="2026-12-31", revenue_growth=0.065, margin_change=-0.013,
                       basis="2026 年收入 10,339（+6.5%：前九个月 7,338 已实现 +8%，Q4 因费率下行与 Newfront 高基数放缓）、经营利润率 21.7%"), 0.25),
        base=scen("2026 年收入 10,469（+7.9%，含 Newfront 约 230）、GAAP 经营利润率 21.7%；2027 年量增 3.0%、价格零贡献，2028 年起量增 3.0%-3.3%、价增 0.3%-0.5%，Propel 节约逐步落地使利润率升到 26.0%；资本开支 2.4%、营运资本 18%，WACC 8.6%、永续 3.0%、稳态增量回报 12%",
                  0.086, 0.030, 0.12, base_d,
                  dict(period_end="2026-12-31", revenue_growth=0.079, margin_change=-0.013,
                       basis="2026 年收入＝FY2025 9,708×(1+7.9%)，前九个月 7,338、Q4 约 3,131；经营利润率 21.7%（调整后约 26.0% 减摊销 2.2pp 与 Propel／交易费用 2.1pp）"), 0.50),
        bull=scen("费率触底、Newfront 带来科技型中小客户增量，量增 3.8%-5.0%、价增 1.5%；Propel 提前达成 30% 调整后利润率，GAAP 利润率升到 29.0%；WACC 7.9%、永续 3.5%、稳态增量回报 14%",
                  0.079, 0.035, 0.14, bull_d,
                  dict(period_end="2026-12-31", revenue_growth=0.088, margin_change=-0.010,
                       basis="2026 年收入 10,562（+8.8%，Newfront 全年贡献与 Cushon 落地）、经营利润率 22.0%"), 0.25)))

pack["operating_model"] = dict(
    version=1, regulated=False, revenue_id="F-FY2025-REVENUE", profit_id="F-FY2025-OP",
    timing_basis="FY2025 已于 2025-12-31 结束并披露；FY2026 已结束但年报未出（预计 2027-02 披露），按过渡年度只把收入与利润率滚到 2026-12-31，不折现其现金流；FY2027 起逐年按 12-31 折现，首期为完整年度（remaining=1），折现年数 1.0-5.0。",
    bridge_basis="权益价值＝企业价值＋现金 1,946 − 有息债务 6,532（2026-09-30）− 租赁负债 566 − 少数股东权益 76 ＋ 退休福利净额 3（负债 583 对资产 586）。商誉 9,778 与无形资产 1,141 已通过经营利润与摊销进入现金流，不单独加回；代客资金 10,445 与代客资金负债等额对冲，不计入桥接。",
    bridge=[dict(fact_id="F-2026Q3-CASH", name="现金及现金等价物", kind="non_operating",
                 basis="2026-09-30 现金 1,946；代客资金已单独列示并按等额与负债抵消，此处按全部非经营处理"),
            dict(fact_id="F-2026Q3-DEBT", name="有息债务合计", kind="debt",
                 basis="2026-09-30 一年内到期 749＋长期 5,783，加权平均利率约 4.4%"),
            dict(fact_id="F-2026Q3-LEASE", name="租赁负债", kind="debt",
                 basis="2026-09-30 一年内 118＋长期 448；租赁付款不在资本开支内，按债务处理"),
            dict(fact_id="F-2026Q3-NCI", name="少数股东权益", kind="other_claim",
                 basis="总权益 7,840 减归母 7,764，差 76，主要来自 AFW 49% 少数股东"),
            dict(fact_id="F-PENSION-NET", name="退休福利净额", kind="non_operating",
                 basis="2026-09-30 退休福利资产 586 对负债 583，净额 3 百万美元资产，按非经营资产加回")],
    judgments=[
        dict(id="J1", claim="若商业险费率继续下跌使佣金价格贡献转负，2027 年收入增速将跌破 4%，R&B 的规模劣势放大",
             basis="Marsh 全球保险费率指数 2026Q3 −5%、连续九个季度下跌；WTW 2026Q3 有机 +3%，低于 Aon 6% 与 Marsh 5%",
             fact_ids=["F-IND-RATE", "F-IND-ORGANIC", "F-FY2025-SEG-RB"],
             changes={"volume_growth": [0.01, 0.01, 0.015, 0.02, 0.02],
                      "price_growth": [-0.01, -0.01, -0.005, 0.0, 0.005]},
             period_end="2027-12-31", watch="revenue", breach="below", threshold=10800,
             review_on="2028-02-28", action="下调 R&B 有机增速、重估 3% 永续增速与观察上限"),
        dict(id="J2", claim="若 Newfront 与 Cushon 合计不能带来 3% 以上收入增量，10.5 亿美元收购的回报低于资本成本",
             basis="Newfront 对价 1,050（9 亿现金＋1.5 亿置换股权），2026 年预计贡献收入约 250、调整后 EBITDA 率低于集团 27.2%",
             fact_ids=["F-ACQ-NEWFRONT", "F-FY2025-ADJ-EBITDA"],
             changes={"volume_growth": [0.02, 0.025, 0.03, 0.03, 0.03]},
             period_end="2027-12-31", watch="cash_flow", breach="below", threshold=1750,
             review_on="2028-02-28", action="把外延增长从基准情景剔除并重估商誉减值风险"),
        dict(id="J3", claim="若 Propel 到 2028 年做不到 30% 调整后经营利润率，6.25 亿美元现金成本无法在五年内收回",
             basis="公司指引 2028 年调整后经营利润率约 30%、年化节约 4 亿美元；2026 年前九个月 21.2%、全年约 26%",
             fact_ids=["F-PROPEL-COST", "F-PROPEL-SAVE", "F-FY2026-9M-ADJ-OP"],
             changes={"margin_change": [-0.005, 0.002, 0.004, 0.004, 0.003]},
             period_end="2027-12-31", watch="margin", breach="below", threshold=0.23,
             review_on="2028-02-28", action="下调利润率路径并重算终值占比"),
    ])

pack["price_assessment"] = dict(
    verdict="unattractive",
    reason=("20.7 倍 TTM 市盈率、约 15 倍企业自由现金流，给一家有机增长 4%、排名刚滑到全球第四的经纪商定价，"
            "折现出来的权益价值低于当前总市值。生意本身是好的：收入 97 亿美元、调整后经营利润率 25.2%、"
            "报表自由现金流 15.5 亿、四个财年回购 70.8 亿美元。问题在两处：佣金收入挂在保费上，"
            "全球商业险费率已连续九个季度下跌、2026Q3 同比 −5%，价格贡献正从顺风变逆风；规模劣势可量化，"
            "调整后经营利润率比 Aon 低 7.2 个百分点、有机增速低 2 个百分点。反方情景是费率触底、Newfront 与 Propel 同时兑现，即使那样权益价值也不明显高于现价。"
            "判断置信度中等：经营数据可核，价格结论依赖 8.6% 的资本成本与 2026 年 21.7% 的 GAAP 利润率回落幅度。"))

out = BASE / "facts.json"
out.write_text(json.dumps(pack, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"facts={len(facts)} sources={len(sources)} insider={len(insider)} "
      f"卖出 {len(sales)} 笔 {amt_s:.2f} 百万美元 买入 {len(buys)} 笔 {amt_b:.2f} 百万美元")
