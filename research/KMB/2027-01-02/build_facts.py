# -*- coding: utf-8 -*-
"""Build the Kimberly-Clark (KMB.O) fact pack from retrieved disclosures."""
import json
from pathlib import Path

HERE = Path(__file__).parent
AS_OF = "2027-01-02"
Q = "2027-01-02T09:20:00+08:00"

S = [
    dict(id="SRC-WIND-FA", type="financial_skill", name="Wind 财务分析（stock_get_company_finance_analysis）",
         title="Kimberly-Clark KMB.O FY2021-FY2025 全表与 9M2026 全表",
         url=None, queried_at=Q, published_at=None, period="FY2021-FY2025、9M2026",
         locator="windCode=KMB.O，reportPeriod=FY2021,FY2022,FY2023,FY2024,FY2025,9M2026，currency=ORIGIN，单位亿美元已折算为百万美元",
         coverage=["revenue", "operating_profit", "ebitda", "net_profit", "net_margin", "roe", "roic", "roa",
                   "debt_to_assets", "cfo", "cfi", "cff", "capex", "total_assets", "total_liabilities",
                   "equity", "eps_diluted", "gross_margin", "adjusted_net_profit", "total_debt",
                   "book_value_per_share"],
         notes="FY2021-FY2024 为含 IFP（国际家庭护理与专业业务）的原报口径，FY2025 为 IFP 划入终止经营后的续营口径，五年序列存在口径断点；Wind 营业利润 FY2025 2,395 与 10-K 的 2,351 相差 44。"),
    dict(id="SRC-WIND-PRICE", type="market_data_skill", name="Wind 行情（securities_get_price）",
         title="KMB.O、PG.N、CL.N 2026-12-31 交易快照", url=None, queried_at=Q, published_at=None,
         period="2026-12-31 收盘", locator="windCodes=[KMB.O,PG.N,CL.N]",
         coverage=["latest_price", "returns_5d", "returns_20d", "returns_60d", "returns_120d", "returns_250d"],
         notes="KMB 收盘 99.18 美元，当日 −0.58%，5 日 −2.30%、20 日 −8.16%、60 日 +3.70%、120 日 −7.83%、250 日 +2.78%，成交额 4.07 亿美元；同日 P&G 172.63（250 日 +25.28%）、高露洁 94.06（250 日 +23.98%）。KMB 已由纽交所转至 Nasdaq 上市，KMB.N 代码失效。"),
    dict(id="SRC-WIND-VAL", type="market_data_skill", name="Wind 估值（stock_get_company_valuation）",
         title="KMB.O 估值倍数与历史分位", url=None, queried_at=Q, published_at=None,
         period="2026-12-31", locator="PE(TTM)、PB、PS、PCF、企业倍数、股息率及 3/5 年分位",
         coverage=["pe_ttm", "pb", "ps", "ev_ebitda", "dividend_yield"],
         notes="PE 9.99（3 年分位 0%）、PB 11.25（3 年分位 0%）、PS 1.99、PCF 26.60、企业倍数 11.76（5 年分位 3.55%）、股息率 5.16%（5 年分位 95.13%）。上述倍数均以并表前的 3.326 亿股与含处置利得的 TTM 利润计算。"),
    dict(id="SRC-WIND-EST", type="financial_skill", name="Wind 一致预期（stock_get_company_earnings_estimate）",
         title="KMB.O 机构一致预期与目标价", url=None, queried_at=Q, published_at=None,
         period="FY2025-FY2028E", locator="12 家机构，一致评级「增持」",
         coverage=["revenue_estimate", "net_profit_estimate", "eps_estimate", "ebitda_estimate", "target_price"],
         notes="目标价 119.38 美元（对现价 +20.37%）；FY2026E 收入 18,759.17／归母 2,270.23／EPS 6.50；FY2027E 27,532.20／2,860.79／7.54；FY2028E 28,203.65／3,251.76／8.59。2027 年收入预测低于两家公司 2025 年合并收入约 4,000 百万美元，EPS 与归母利润亦不自洽（7.54×6.14 亿股＝46 亿美元 vs 预测归母 28.61 亿美元）。"),
    dict(id="SRC-PEER-PG", type="financial_skill", name="Wind 财务分析（PG.N FY2025）",
         title="Procter & Gamble 直接对手同口径财务", url=None, queried_at=Q, published_at=None,
         period="FY2025（财年止 2025-06-30）", locator="windCode=PG.N，reportPeriod=FY2025,9MFY2026，currency=ORIGIN",
         coverage=["revenue", "operating_profit", "ebitda", "net_profit", "equity", "total_assets", "capex", "roic", "gross_margin"],
         notes="收入 84,284、营业利润 20,451、EBITDA 23,452、归母 15,974、权益 52,085、总资产 125,231、资本开支 3,773、ROIC 18.87%、毛利率 51.16%、资产负债率 58.25%、员工 109,000 人。"),
    dict(id="SRC-10K25", type="company_filing", name="SEC EDGAR",
         title="Kimberly-Clark 10-K FY2025（2026-02-12 申报，CIK 55785）",
         url="https://www.sec.gov/Archives/edgar/data/55785/000162828026007567/kmb-20251231.htm",
         queried_at=Q, published_at="2026-02-12", period="FY2023-FY2025",
         locator="利润表（第 935-1000 行）、资产负债表（1000-1075）、现金流量表（1108-1160）、分部数据（2076-2108）、客户集中度（2156-2157）",
         coverage=None, notes="原文件已下载并文本化：raw/clean_10k25.txt（2,713 行）。"),
    dict(id="SRC-10Q3Q26", type="company_filing", name="SEC EDGAR",
         title="Kimberly-Clark 10-Q 2026Q3（2026-11-05 申报）",
         url="https://www.sec.gov/Archives/edgar/data/55785/000162828026070754/kmb-20260930.htm",
         queried_at=Q, published_at="2026-11-05", period="2026Q3、9M2026、IFP 交易与 Kenvue 后续事项",
         locator="利润表（122-160）、资产负债表（165-215）、现金流量表（308-360）、IFP 附注（360-445）、Kenvue 后续事项（770-800）、分部（639-715）、股数封面（55）",
         coverage=None, notes="原文件已下载并文本化：raw/clean_10q3q26.txt（1,146 行）。资产负债表截至 2026-09-30，不含 2026-11-02 并表的 Kenvue。"),
    dict(id="SRC-8K-Q3", type="company_filing", name="SEC EDGAR",
         title="2026Q3 业绩公告（8-K 附件 99.1，2026-11-05）",
         url="https://www.sec.gov/Archives/edgar/data/55785/000162828026070514/kmbq32026ex-991.htm",
         queried_at=Q, published_at="2026-11-05", period="2026Q3、9M2026、2026 年展望",
         locator="季度要点、分部点评、2026 Outlook、non-GAAP 调节（313-380）",
         coverage=None, notes="文本化：raw/clean_q3ex991.txt（488 行）。"),
    dict(id="SRC-8K-CLOSE", type="company_filing", name="SEC EDGAR / 公司公告",
         title="收购 Kenvue 交割公告（8-K 附件 99.1，2026-11-02）",
         url="https://www.sec.gov/Archives/edgar/data/55785/000110465926120990/tm2628636d1_ex99-1.htm",
         queried_at=Q, published_at="2026-11-02", period="交割日与新公司架构",
         locator="十个十亿美元品牌、四业务分部年化销售（北美约 180 亿、亚太重点市场约 43 亿、欧洲中东非洲约 50 亿、新兴市场约 43 亿）、协同目标",
         coverage=None, notes="公司重申运行率协同约 21 亿美元：成本协同约 19 亿美元（三年内）＋收入协同增量利润约 5 亿美元减再投入约 3 亿美元（四年内）。"),
    dict(id="SRC-DEF14A26", type="company_filing", name="SEC EDGAR",
         title="Kimberly-Clark 2026 年委托书（DEF 14A，2026-03-23）",
         url="https://www.sec.gov/Archives/edgar/data/55785/000162828026020404/kmb-20260323.htm",
         queried_at=Q, published_at="2026-03-23", period="截至 2025-12-31 的持股与 2025 年薪酬",
         locator="Security Ownership Information（第 3844-3960 行）、董事会会议次数（1036）、2025 年奖金达成（2349、2658）",
         coverage=None, notes="文本化：raw/clean_def14a26.txt（4,400 行）。"),
    dict(id="SRC-FORM4", type="company_filing", name="SEC EDGAR Form 4",
         title="Kimberly-Clark 内部人交易申报（2023-01-01 至 2026-12-31）",
         url="https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000055785&type=4",
         queried_at=Q, published_at="2026-12-31", period="2023-01-01 至 2026-12-31",
         locator="EDGAR 申报索引 form=4 全部 241 份文件，逐份解析原始 XML",
         coverage=None, insider_directions=["increase", "decrease"],
         notes="本地 raw/f4/*.xml 共 241 份、非衍生品交易 315 行，代码分布 F 115、M 112、A 44、S 37、P 5、G 1、W 1。"),
    dict(id="SRC-KVUE10K", type="company_filing", name="SEC EDGAR",
         title="Kenvue 10-K FY2025（2026-02-20 申报，CIK 1944048）",
         url="https://www.sec.gov/Archives/edgar/data/1944048/000194404826000030/kvue-20251228.htm",
         queried_at=Q, published_at="2026-02-20", period="FY2023-FY2025",
         locator="利润表（1355-1390）、分部销售（1020-1075）、现金流量表（1473-1475）",
         coverage=None, notes="文本化：raw/clean_kvue10k25.txt（3,345 行）。财年止 2025-12-28。"),
    dict(id="SRC-KVUE10Q", type="company_filing", name="SEC EDGAR",
         title="Kenvue 10-Q 2026Q3（2026-10-30 申报）",
         url="https://www.sec.gov/Archives/edgar/data/1944048/000194404826000168/kvue-20260927.htm",
         queried_at=Q, published_at="2026-10-30", period="2026Q3、9M2026",
         locator="利润表（224-244）、资产负债表（173-194）、现金流量表（325-352）、产品责任诉讼附注",
         coverage=None, notes="文本化：raw/clean_kvue10q3.txt（1,494 行）。"),
    dict(id="SRC-FRED", type="industry_source", name="FRED（圣路易斯联储）",
         title="美国 10 年期国债收益率 DGS10",
         url="https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10",
         queried_at=Q, published_at="2026-12-30", period="2026-12-30",
         locator="DGS10 最新值 5.06%（2026-12-29 为 5.07%）",
         coverage=None, notes="按用户口径，美国 10 年期国债作为全球美元投资者的机会成本下限。"),
    dict(id="SRC-EUROMONITOR", type="industry_source", name="Euromonitor International",
         title="Nappies/Diapers/Pants in the US（2026-04）",
         url="https://www.euromonitor.com/nappies-diapers-pants-in-the-us/report?id=411698",
         queried_at=Q, published_at="2026-04-30", period="2025 年零售额份额",
         locator="Competitive Landscape：P&G 39%、Kimberly-Clark 36%，合计 75%（2020 年为 78%）",
         coverage=None, notes="另指出中国进口品牌（Millie Moon、Rascal）两年增长逾三倍，Coterie 于 2025-10 被 Mammoth Brands 以逾 10 亿美元收购。"),
    dict(id="SRC-TWA-PL", type="industry_source", name="Tissue World Americas / ResourceWise",
         title="America: Country Report（2026 年 3/4 月号）",
         url="https://s35898.pcdn.co/wp-content/uploads/2026/04/TW26-MA_r2.pdf",
         queried_at=Q, published_at="2026-04-01", period="2026 年",
         locator="Private label: the engine behind North American growth；自有品牌约占美国生活用纸市场 37% 并继续增长",
         coverage=None, notes="同一来源称美国人均用纸量已领先全球但吨位增长受技术限制，新增纸机投资成本比六年前高约 50%。"),
    dict(id="SRC-KPT-PULP", type="industry_source", name="KP Tissue Inc.（Kruger Products）",
         title="KP Tissue Q3 2026 业绩（2026-11-11）",
         url="https://kptissue.nyc3.digitaloceanspaces.com/prod/54b22a98168113ba8bc59af12c55f5f3.pdf",
         queried_at=Q, published_at="2026-11-11", period="2026Q3",
         locator="Pulp input prices：NBSK 加元均价同比 −6.2%，BEK 同比 +30.6%；预计 NBSK 2026Q4 平稳、2027 有上行压力",
         coverage=None, notes="同一来源披露 Q3 美国业务收入 +7.3%，主要由高端自有品牌纸巾驱动。"),
    dict(id="SRC-MET-CANFOR", type="industry_source", name="MET Magazine（全球卫生用品行业媒体）",
         title="Canfor 永久关闭 Northwood 浆厂，减少 30 万吨 NBSK 产能（2026-12-28）",
         url="https://www.metissue.com/news/canfor-northwood-pulp-mill-closure-nbsk-capacity",
         queried_at=Q, published_at="2026-12-28", period="2026-12-18 关停",
         locator="中国 NBSK 平均报价下跌 13 美元至 645 美元/吨；Canfor 商品浆产能自 2023 年累计削减 83%",
         coverage=None, notes="与 KP Tissue 的浆价口径互为交叉验证：2026 年针叶浆偏弱、阔叶浆偏强。"),
    dict(id="SRC-LITIGATION-1", type="industry_source", name="Lawsuit Informer",
         title="Tylenol 自闭症诉讼追踪（2026-12-27 更新）",
         url="https://lawsuitinformer.com/tylenol-lawsuit-updates",
         queried_at=Q, published_at="2026-12-27", period="截至 2026-12-22",
         locator="MDL 3043：约 550 件于 2026-07 被第二巡回法院恢复、2026-10-28 发回初审法院；未设和解基金、无审判日期；Kenvue 须在 2027-01-14 前申请最高法院复审",
         coverage=None, notes="被告为现名 Kenvue Brands LLC（原 Johnson & Johnson Consumer Inc.）及约二十家零售商的商店品牌。"),
    dict(id="SRC-LITIGATION-2", type="industry_source", name="Marin & Murphy 诉讼事务所",
         title="Acetaminophen 妊娠期诉讼时间线（2026-12-13）",
         url="https://marinmurphylaw.com/acetaminophen-pregnancy-lawsuits",
         queried_at=Q, published_at="2026-12-13", period="截至 2026-12-13",
         locator="JPML 2026-12-01 报告：MDL 3043 在审 113 件、累计提起 777 件；2026 年新立案至少 96 件",
         coverage=None, notes="与 SRC-LITIGATION-1 的 113 件/open 口径一致；两家独立来源交叉。"),
    dict(id="SRC-Q3CALL", type="industry_source", name="The Motley Fool 电话会记录",
         title="Kimberly-Clark 2026Q3 业绩电话会（2026-11-05）",
         url="https://www.fool.com/earnings/call-transcripts/2026/11/05/kimberly-clark-kmb-q3-2026-earnings-call-transcript/",
         queried_at=Q, published_at="2026-11-05", period="2026Q3",
         locator="整合「Ready、Set、Grow」三阶段；北美新品发布推迟至 2027 年初（新产线未达内部质量标准）；印度借 Kenvue 310 万个销售点；2027 年 EPS 相对独立 KC 中个位数稀释、2028 年回到中高个位数复合增长",
         coverage=None, notes="管理层原话与公司公告口径一致，用于 2027 年摊薄与整合节奏判断。"),
    dict(id="SRC-MET-Q3", type="industry_source", name="MET Magazine",
         title="Kimberly-Clark 维持 2026 年展望（2026-11-06）",
         url="https://www.metissue.com/news/kimberly-clark-backs-2026-outlook-despite-china-disruptions",
         queried_at=Q, published_at="2026-11-06", period="2026Q3",
         locator="Q3 调整后营业利润 677（−0.9%）、调整后毛利率 35.5%（−130bp）；9M 调整后营业利润 2,166（+3.0%）、调整后续营 EPS 5.10（+8.5%）；中国区销售受约 770bp 冲击",
         coverage=None, notes="与 8-K 附件 99.1 的 non-GAAP 调节表数字一致。"),
]

FACTS = []


def F(fid, category, metric, label, value, unit, period, data_date, disclosed_at,
      source_ids, source_field, status="reported", calculation=None, confidence="high",
      notes=None, period_type="FY", restated=False, calc_inputs=None, **extra):
    if status == "calculated" and isinstance(calculation, str):
        calculation = {"formula": calculation, "input_fact_ids": calc_inputs or ["F-FY2025-REVENUE"]}
    row = dict(id=fid, category=category, metric=metric, label=label, value=value, unit=unit,
               period=period, period_type=period_type, data_date=data_date,
               disclosed_at=disclosed_at, source_ids=source_ids, source_field=source_field,
               status=status, calculation=calculation, restated=restated,
               confidence=confidence, notes=notes)
    row.update(extra)
    FACTS.append(row)
    return fid


D = "2026-02-12"
# ---- 五年趋势（FY2021-FY2025），单位百万美元；FY2021-FY2024 含 IFP，FY2025 为续营口径
REV = {2021: 19440.0, 2022: 20175.0, 2023: 20431.0, 2024: 20058.0, 2025: 16447.0}
OP_W = {2021: 2589.0, 2022: 2638.0, 2023: 3071.0, 2024: 2869.0, 2025: 2395.0}
OP_10K = {2023: 1928.0, 2024: 2700.0, 2025: 2351.0}
EBITDA_W = {2021: 3339.0, 2022: 3478.0, 2023: 3197.0, 2024: 4146.0, 2025: 3285.0}
NI = {2021: 1814.0, 2022: 1934.0, 2023: 1764.0, 2024: 2545.0, 2025: 2021.0}
NETM = {2021: 0.0949, 2022: 0.0972, 2023: 0.0863, 2024: 0.1285, 2025: 0.1246}
ROE = {2021: 3.1825, 2022: 3.6456, 2023: 2.4131, 2024: 2.9003, 2025: 1.7259}
ROIC = {2021: 0.2001, 2022: 0.2109, 2023: 0.1944, 2024: 0.2952, 2025: 0.2376}
LEV = {2021: 0.9587, 2022: 0.9610, 2023: 0.9384, 2024: 0.9411, 2025: 0.9047}
CFO = {2021: 2730.0, 2022: 2733.0, 2023: 3542.0, 2024: 3234.0, 2025: 2777.0}
CFI = {2021: -1056.0, 2022: -785.0, 2023: -418.0, 2024: -100.0, 2025: -951.0}
CFF = {2021: -1696.0, 2022: -1760.0, 2023: -2374.0, 2024: -3166.0, 2025: -2179.0}
CAPEX = {2021: 1007.0, 2022: 876.0, 2023: 766.0, 2024: 721.0, 2025: 1138.0}
EPS_D = {2021: 5.35, 2022: 5.72, 2023: 5.21, 2024: 7.55, 2025: 6.07}
ASSETS = {2021: 17837.0, 2022: 17970.0, 2023: 17344.0, 2024: 16546.0, 2025: 17098.0}
EQUITY = {2021: 737.0, 2022: 700.0, 2023: 1068.0, 2024: 975.0, 2025: 1630.0}
GM = {2021: 0.3080, 2022: 0.3083, 2023: 0.3442, 2024: 0.3580, 2025: 0.3601}
BPS = {2021: 1.526, 2022: 1.621, 2023: 2.715, 2024: 2.532, 2025: 4.525}
DISC = {2021: "2022-02-10", 2022: "2023-02-09", 2023: "2024-02-08", 2024: "2025-02-06", 2025: D}

for y in (2021, 2022, 2023, 2024, 2025):
    tag = f"FY{y}"
    dd, disc = f"{y}-12-31", DISC[y]
    src = ["SRC-WIND-FA"] + (["SRC-10K25"] if y >= 2023 else [])
    scope = "含 IFP 原报口径" if y <= 2024 else "续营口径（IFP 已划入终止经营）"
    F(f"F-{tag}-REVENUE", "financial", "revenue", f"{tag} 营业收入", REV[y], "USD_million", tag, dd, disc, src,
      "revenue", notes=f"{scope}；同比 " + (f"{(REV[y]/REV[y-1]-1):+.1%}" if y > 2021 else "—") +
      "。FY2025 收入下降主要来自 IFP 出表，而非需求崩塌")
    if y >= 2023:
        F(f"F-{tag}-OP", "financial", "operating_profit", f"{tag} 营业利润（10-K 报表）", OP_10K[y], "USD_million",
          tag, dd, disc, ["SRC-10K25"], "Operating Profit", notes=f"{scope}")
    else:
        F(f"F-{tag}-OP", "financial", "operating_profit", f"{tag} 营业利润（Wind）", OP_W[y], "USD_million",
          tag, dd, disc, src, "operating_profit", notes=f"{scope}")
    F(f"F-{tag}-EBITDA", "financial", "ebitda", f"{tag} EBITDA（Wind 口径）", EBITDA_W[y], "USD_million", tag, dd, disc, src,
      "ebitda", notes="营业利润＋折旧摊销回算；FY2024 含 97 百万美元无形资产减值与 565 百万美元 PPE 业务出售收益")
    F(f"F-{tag}-GM", "financial", "gross_margin", f"{tag} 毛利率", GM[y], "ratio", tag, dd, disc, src, "gross_margin",
      notes="FY2023 起受纸浆价格回落与产品组合改善推动，从 34.4% 升到 36.0%（续营口径）")
    F(f"F-{tag}-NETM", "financial", "net_margin", f"{tag} 销售净利率", NETM[y], "ratio", tag, dd, disc, src, "net_margin")
    F(f"F-{tag}-NI", "financial", "net_profit_parent", f"{tag} 归母净利润", NI[y], "USD_million", tag, dd, disc, src,
      "net_profit", notes="FY2025 含终止经营 400 百万美元（IFP 处置前经营利润）")
    F(f"F-{tag}-EPS", "financial", "eps_diluted", f"{tag} 稀释每股收益", EPS_D[y], "USD_per_share", tag, dd, disc, src, "eps_diluted")
    F(f"F-{tag}-ASSETS", "financial", "total_assets", f"{tag} 总资产", ASSETS[y], "USD_million", tag, dd, disc, src, "total_assets")
    F(f"F-{tag}-EQUITY", "financial", "equity", f"{tag} 归母股东权益", EQUITY[y], "USD_million", tag, dd, disc, src, "equity",
      notes="长期回购把权益压到极薄，FY2021 仅 7.37 亿美元，故 ROE 超过 100% 属分母失真，不代表资本回报")
    F(f"F-{tag}-BPS", "financial", "book_value_per_share", f"{tag} 每股净资产", BPS[y], "USD_per_share", tag, dd, disc, src, "book_value_per_share")
    F(f"F-{tag}-CFO", "financial", "cfo", f"{tag} 经营活动现金流", CFO[y], "USD_million", tag, dd, disc, src, "cfo")
    F(f"F-{tag}-CFI", "financial", "cfi", f"{tag} 投资活动现金流", CFI[y], "USD_million", tag, dd, disc, src, "cfi")
    F(f"F-{tag}-CFF", "financial", "cff", f"{tag} 筹资活动现金流", CFF[y], "USD_million", tag, dd, disc, src, "cff",
      notes="主要为股息与回购；FY2024 回购规模最大")
    F(f"F-{tag}-CAPEX", "financial", "capex", f"{tag} 资本开支", CAPEX[y], "USD_million", tag, dd, disc, src, "capex")
    F(f"F-{tag}-ROE", "financial", "roe", f"{tag} ROE（Wind）", ROE[y], "ratio", tag, dd, disc, src, "roe",
      notes="分母为被回购压薄的权益，FY2021-FY2025 在 172%-365% 之间，不具备可比性")
    F(f"F-{tag}-ROIC", "financial", "roic", f"{tag} ROIC（Wind）", ROIC[y], "ratio", tag, dd, disc, src, "roic",
      notes="本报告另按 NOPAT÷期末投入资本实算 FY2025 为 20.5%，口径差异见第三章")
    F(f"F-{tag}-LEV", "financial", "debt_to_assets", f"{tag} 资产负债率", LEV[y], "ratio", tag, dd, disc, src, "debt_to_assets")

# ---- 调整后归母净利润（趋势必需字段；公开披露仅 FY2025 有调整后 EPS）
for y in (2021, 2022, 2023, 2024):
    F(f"F-FY{y}-ADJNI", "financial", "adjusted_net_profit", f"FY{y} 调整后归母净利润（缺口）", None,
      "USD_million", f"FY{y}", f"{y}-12-31", DISC[y], ["SRC-WIND-FA"], "adjusted_net_profit", status="missing",
      confidence="unresolved", notes="Wind 财务分析原始返回未覆盖该字段的有效值，公司披露仅给调整后 EPS；缺口不影响估值（估值用调整后营业利润口径）")
F("F-FY2025-ADJNI", "financial", "adjusted_net_profit", "FY2025 调整后归母净利润（缺口）", None,
  "USD_million", "FY2025", "2025-12-31", D, ["SRC-10K25"], "Adjusted EPS 6.12（未披露绝对额）", status="missing",
  confidence="medium",
  notes="公司只披露调整后每股收益 6.12，未披露调整后净利润绝对额；按加权稀释股数 333.6 百万推算约 2,042，报告正文以「约 20.4 亿」表述并注明为推算，不登记为事实")

# ---- 以续营口径重列的三年来（restated）
F("F-FY2025-OP-ADJ", "financial", "adjusted_operating_profit", "FY2025 调整后营业利润（公司口径）", 2731.0, "USD_million",
  "FY2025", "2025-12-31", D, ["SRC-10K25"], "Adjusted Operating Profit",
  notes="剔除 2024 转型计划费用 348 与 Kenvue 交易费用 32；调整后营业利润率 16.6%。GAAP 营业利润 2,351（14.3%）。估值模型以此为利润基期，正文第三章披露口径选择")
F("F-FY2025-ADJEPS", "financial", "eps_adjusted", "FY2025 调整后每股收益", 6.12, "USD_per_share", "FY2025",
  "2025-12-31", D, ["SRC-10K25"], "Adjusted Earnings per Share", notes="同比 −0.6%（FY2024 为 6.16）")
F("F-FY2025-DA", "financial", "depreciation_amortization", "FY2025 折旧摊销", 805.0, "USD_million", "FY2025",
  "2025-12-31", D, ["SRC-10K25"], "Depreciation and amortization")
F("F-FY2025-TAXRATE", "financial", "effective_tax_rate", "FY2025 有效税率（续营）", 0.292, "ratio", "FY2025",
  "2025-12-31", D, ["SRC-10K25"], "599 ÷ 2,052", status="calculated", calculation="599/2052=0.2919",
  calc_inputs=["F-FY2025-OP"], notes="高于法定税率，主要来自境外税率差异与州税")
F("F-FY2025-DEBT", "financial", "total_debt", "FY2025 有息债务", 7168.0, "USD_million", "FY2025", "2025-12-31", D,
  ["SRC-10K25"], "Current debt 694 + Long-term debt 6,474", status="calculated",
  calculation="694+6474=7168", calc_inputs=["F-FY2025-CASH"])
F("F-FY2025-CASH", "financial", "cash", "FY2025 货币资金", 688.0, "USD_million", "FY2025", "2025-12-31", D,
  ["SRC-10K25"], "Cash and cash equivalents")
F("F-FY2025-GOODWILL", "financial", "goodwill", "FY2025 商誉", 1839.0, "USD_million", "FY2025", "2025-12-31", D,
  ["SRC-10K25"], "Goodwill", notes="占总资产 10.8%；Kenvue 并表后（PPA 未完成）将大幅上升")
F("F-FY2025-INTANG", "financial", "intangible", "FY2025 其他无形资产净额", 77.0, "USD_million", "FY2025",
  "2025-12-31", D, ["SRC-10K25"], "Other intangible assets, net")
F("F-FY2025-INV", "financial", "inventory", "FY2025 存货", 1475.0, "USD_million", "FY2025", "2025-12-31", D,
  ["SRC-10K25"], "Inventories")
F("F-FY2025-AR", "financial", "accounts_receivable", "FY2025 应收账款", 1892.0, "USD_million", "FY2025",
  "2025-12-31", D, ["SRC-10K25"], "Accounts receivable")
F("F-FY2025-AP", "financial", "accounts_payable", "FY2025 应付账款", 3388.0, "USD_million", "FY2025",
  "2025-12-31", D, ["SRC-10K25"], "Accounts payable")
F("F-FY2025-DIVPAID", "capital_allocation", "dividends_paid", "FY2025 股息支付", 1660.0, "USD_million", "FY2025",
  "2025-12-31", D, ["SRC-10K25"], "Dividends paid", notes="每股宣告 5.04 美元；已连续 54 年提高股息、92 年未中断派息")
F("F-FY2025-BUYBACK", "capital_allocation", "share_repurchase", "FY2025 回购支出", 141.0, "USD_million", "FY2025",
  "2025-12-31", D, ["SRC-10K25"], "Share repurchases")
F("F-FY2025-SHARES", "capital_structure", "shares_outstanding", "FY2025 年末流通股数", 331900000, "shares",
  "FY2025", "2025-12-31", D, ["SRC-10K25"], "shares outstanding", period_type="POINT",
  notes="已发行 378.6 百万股、库存股 46.7 百万股（推算）；10-Q 封面 2026-10-29 为 332,614,474 股")
F("F-FY2025-EMPLOYEES", "operating", "employees", "FY2025 年末员工数", 36000, "persons", "FY2025",
  "2025-12-31", D, ["SRC-10K25"], "approximately 36,000 employees", period_type="POINT",
  notes="FY2021 为 45,000 人，转型计划累计减少约 9,000 人")
F("F-FY2025-SEG-NA-REV", "segment", "revenue", "FY2025 北美分部收入", 10753.0, "USD_million", "FY2025",
  "2025-12-31", D, ["SRC-10K25"], "NA Segment Net Sales")
F("F-FY2025-SEG-NA-OP", "segment", "operating_profit", "FY2025 北美分部营业利润", 2553.0, "USD_million", "FY2025",
  "2025-12-31", D, ["SRC-10K25"], "NA Segment Operating Profit", notes="分部利润率 23.7%，远高于公司整体 14.3%")
F("F-FY2025-SEG-IPC-REV", "segment", "revenue", "FY2025 国际个人护理分部收入", 5694.0, "USD_million", "FY2025",
  "2025-12-31", D, ["SRC-10K25"], "IPC Segment Net Sales")
F("F-FY2025-SEG-IPC-OP", "segment", "operating_profit", "FY2025 国际个人护理分部营业利润", 796.0, "USD_million",
  "FY2025", "2025-12-31", D, ["SRC-10K25"], "IPC Segment Operating Profit", notes="分部利润率 14.0%")
F("F-FY2025-SEG-CORP", "segment", "operating_profit", "FY2025 公司及其他（未分摊）", -998.0, "USD_million", "FY2025",
  "2025-12-31", D, ["SRC-10K25"], "Corporate & Other", notes="含转型计划费用 348 与交易费用")
F("F-FY2025-WALMART", "governance", "customer_concentration", "沃尔玛占净销售比重", 0.16, "ratio", "FY2025",
  "2025-12-31", D, ["SRC-10K25"], "Walmart ... approximately 16% of net sales", status="reported",
  notes="10-K 原文：2025 与 2024 年沃尔玛约占净销售 16%、2023 年约 15%，主要计入北美分部；渠道集中度是定价权的现实约束")

# ---- 9M2026 / Q3 2026（续营）
F("F-9M26-REV", "financial", "revenue", "9M2026 营业收入", 12486.0, "USD_million", "9M2026", "2026-09-30",
  "2026-11-05", ["SRC-10Q3Q26", "SRC-WIND-FA"], "Net Sales", period_type="RANGE", notes="同比 +1.0%（9M2025 12,367）")
F("F-9M26-OP", "financial", "operating_profit", "9M2026 营业利润（GAAP）", 1902.0, "USD_million", "9M2026",
  "2026-09-30", "2026-11-05", ["SRC-10Q3Q26", "SRC-WIND-FA"], "Operating Profit", period_type="RANGE",
  notes="含其他收支净额 −160（主要为出售生产设施收益）；同比 +3.1%")
F("F-9M26-NI", "financial", "net_profit_parent", "9M2026 归母净利润", 2803.0, "USD_million", "9M2026",
  "2026-09-30", "2026-11-05", ["SRC-10Q3Q26", "SRC-WIND-FA"], "Net Income Attributable to Kimberly-Clark Corporation",
  period_type="RANGE", notes="含终止经营 1,436（其中 IFP 处置税前利得 1,444）")
F("F-9M26-CONT", "financial", "net_profit_continuing", "9M2026 续营归母净利润（扣除终止经营）", 1389.0, "USD_million",
  "9M2026", "2026-09-30", "2026-11-05", ["SRC-10Q3Q26"], "Income from Continuing Operations", period_type="RANGE",
  notes="未扣少数股东 22；作为 TTM 续营利润的组成部分")
F("F-9M26-DISC", "financial", "discontinued_operations", "9M2026 终止经营净利润", 1436.0, "USD_million", "9M2026",
  "2026-09-30", "2026-11-05", ["SRC-10Q3Q26"], "Income from Discontinued Operations, Net of Income Taxes",
  period_type="RANGE", notes="其中 IFP 交易处置税前利得 1,444")
F("F-9M26-EPS", "financial", "eps_diluted", "9M2026 稀释每股收益", 8.41, "USD_per_share", "9M2026", "2026-09-30",
  "2026-11-05", ["SRC-10Q3Q26"], "Diluted EPS", period_type="RANGE", notes="续营口径 4.10（9M2025 3.73）")
F("F-9M26-ADJEPS", "financial", "eps_adjusted", "9M2026 续营调整后每股收益", 5.10, "USD_per_share", "9M2026",
  "2026-09-30", "2026-11-05", ["SRC-8K-Q3", "SRC-MET-Q3"], "Adjusted EPS from continuing operations",
  period_type="RANGE", notes="同比 +8.5%；Q3 单季 1.70（+17.2%）")
F("F-9M26-ADJOP", "financial", "operating_profit", "9M2026 调整后营业利润", 2166.0, "USD_million", "9M2026",
  "2026-09-30", "2026-11-05", ["SRC-8K-Q3", "SRC-MET-Q3"], "Adjusted Operating Profit", period_type="RANGE",
  notes="同比 +3.0%；Q3 单季 677（−0.9%）")
F("F-9M26-DA", "financial", "depreciation_amortization", "9M2026 折旧摊销（续营）", 544.0, "USD_million", "9M2026",
  "2026-09-30", "2026-11-05", ["SRC-10Q3Q26"], "Depreciation and amortization", period_type="RANGE")
F("F-9M26-INTEREST", "financial", "interest_expense", "9M2026 利息费用", 159.0, "USD_million", "9M2026",
  "2026-09-30", "2026-11-05", ["SRC-10Q3Q26"], "Interest expense", period_type="RANGE", notes="9M2025 为 196")
F("F-9M26-TAX", "financial", "income_tax", "9M2026 所得税费用", 476.0, "USD_million", "9M2026", "2026-09-30",
  "2026-11-05", ["SRC-10Q3Q26"], "Provision for income taxes", period_type="RANGE")
F("F-9M26-EQINC", "financial", "equity_income", "9M2026 权益法投资收益", 137.0, "USD_million", "9M2026",
  "2026-09-30", "2026-11-05", ["SRC-10Q3Q26"], "Share of net income of equity companies", period_type="RANGE",
  notes="含 Arbex 合资公司净亏 20；去年同期亦为 137")
F("F-9M26-CFO", "financial", "cfo", "9M2026 经营活动现金流", 2408.0, "USD_million", "9M2026", "2026-09-30",
  "2026-11-05", ["SRC-10Q3Q26"], "Cash provided by operations", period_type="RANGE",
  notes="含长期许可协议所得 444；9M2025 为 1,805")
F("F-9M26-CAPEX", "financial", "capex", "9M2026 资本开支", 1039.0, "USD_million", "9M2026", "2026-09-30",
  "2026-11-05", ["SRC-10Q3Q26"], "Capital spending", period_type="RANGE", notes="9M2025 为 741，增幅大")
F("F-9M26-DIVPAID", "capital_allocation", "dividends_paid", "9M2026 股息支付", 1268.0, "USD_million", "9M2026",
  "2026-09-30", "2026-11-05", ["SRC-10Q3Q26"], "Dividends paid", period_type="RANGE")
F("F-9M26-BUYBACK", "capital_allocation", "share_repurchase", "9M2026 回购支出", 0.0, "USD_million", "9M2026",
  "2026-09-30", "2026-11-05", ["SRC-10Q3Q26"], "Share repurchases", period_type="RANGE",
  notes="为并购留出现金，前三季度完全停止回购")
F("F-9M26-GM", "financial", "gross_margin", "9M2026 毛利率", 0.3667, "ratio", "9M2026", "2026-09-30",
  "2026-11-05", ["SRC-10Q3Q26", "SRC-WIND-FA"], "gross_margin", status="calculated",
  calculation="4578/12486=0.3667", period_type="RANGE",
  calc_inputs=["F-9M26-REV"], notes="Q3 单季 34.9%，调整后 35.5%（−130bp）")
F("F-9M26-LEV", "financial", "debt_to_assets", "9M2026 资产负债率", 0.8265, "ratio", "9M2026", "2026-09-30",
  "2026-11-05", ["SRC-WIND-FA"], "debt_to_assets", period_type="RANGE", notes="并购交割前口径，不含 Kenvue")
F("F-9M26-ASSETS", "financial", "total_assets", "2026-09-30 总资产", 17719.0, "USD_million", "9M2026",
  "2026-09-30", "2026-11-05", ["SRC-10Q3Q26"], "Total Assets", period_type="POINT")
F("F-9M26-EQUITY", "financial", "equity", "2026-09-30 归母股东权益", 2932.0, "USD_million", "9M2026",
  "2026-09-30", "2026-11-05", ["SRC-10Q3Q26"], "Total Equity Attributable to Kimberly-Clark (2,932)",
  period_type="POINT", notes="含少数股东后合计 3,074")
F("F-9M26-CASH", "financial", "cash", "2026-09-30 货币资金", 1874.0, "USD_million", "9M2026", "2026-09-30",
  "2026-11-05", ["SRC-10Q3Q26"], "Cash and cash equivalents", period_type="POINT")
F("F-9M26-DEBT", "financial", "total_debt", "2026-09-30 有息债务", 6491.0, "USD_million", "9M2026",
  "2026-09-30", "2026-11-05", ["SRC-10Q3Q26"], "Current debt 621 + Long-term debt 5,870",
  status="calculated", calculation="621+5870=6491", calc_inputs=["F-9M26-CASH"], period_type="POINT",
  notes="并购交割前口径；IFP Term Loan 约 13 亿美元随交割转入 Arbex 合资公司、对 KMB 无追索")
F("F-9M26-STDEBT", "financial", "current_debt", "2026-09-30 一年内到期债务", 621.0, "USD_million", "9M2026",
  "2026-09-30", "2026-11-05", ["SRC-10Q3Q26"], "Current debt", period_type="POINT")
F("F-9M26-LTDEBT", "financial", "long_term_debt", "2026-09-30 长期债务", 5870.0, "USD_million", "9M2026",
  "2026-09-30", "2026-11-05", ["SRC-10Q3Q26"], "Long-term debt", period_type="POINT")
F("F-9M26-EQINV", "financial", "equity_investment", "2026-09-30 权益法投资", 1592.0, "USD_million", "9M2026",
  "2026-09-30", "2026-11-05", ["SRC-10Q3Q26"], "Investments in equity companies", period_type="POINT",
  notes="含 Arbex 合资公司 49% 权益（公允价值 1,242）；FY2025 末仅 330")
F("F-9M26-INV", "financial", "inventory", "2026-09-30 存货", 1579.0, "USD_million", "9M2026", "2026-09-30",
  "2026-11-05", ["SRC-10Q3Q26"], "Inventories", period_type="POINT")
F("F-9M26-AR", "financial", "accounts_receivable", "2026-09-30 应收账款", 1975.0, "USD_million", "9M2026",
  "2026-09-30", "2026-11-05", ["SRC-10Q3Q26"], "Accounts receivable", period_type="POINT")
F("F-9M26-AP", "financial", "accounts_payable", "2026-09-30 应付账款", 3417.0, "USD_million", "9M2026",
  "2026-09-30", "2026-11-05", ["SRC-10Q3Q26"], "Accounts payable", period_type="POINT")
F("F-9M26-SHARES", "capital_structure", "shares_outstanding", "2026-10-29 流通股数（并购交割前）",
  332614474, "shares", "9M2026", "2026-10-29", "2026-11-05", ["SRC-10Q3Q26"], "shares of common stock outstanding",
  period_type="POINT", notes="10-Q 封面；Kenvue 交割另新发 281.1 百万股，两者合计构成本报告市值口径")
F("F-9M26-SEG-NA-OP", "segment", "operating_profit", "9M2026 北美分部营业利润", 2005.0, "USD_million", "9M2026",
  "2026-09-30", "2026-11-05", ["SRC-10Q3Q26"], "NA operating profit", period_type="RANGE", notes="Q3 657（+2.7%）")
F("F-9M26-SEG-IPC-OP", "segment", "operating_profit", "9M2026 国际个人护理分部营业利润", 575.0, "USD_million",
  "9M2026", "2026-09-30", "2026-11-05", ["SRC-10Q3Q26"], "IPC operating profit", period_type="RANGE",
  notes="Q3 144（−32.7%）；中国社媒事件单季拖累约 16.8 个百分点")
F("F-Q3-26-ORG", "operating", "organic_growth", "2026Q3 有机销售增长", -0.013, "ratio", "2026Q3", "2026-09-30",
  "2026-11-05", ["SRC-8K-Q3"], "Organic Sales Growth", period_type="Q",
  notes="北美有机 +0.4%（量 +2.0%、价 −1.8%），国际个人护理 −4.6%")
F("F-9M26-VOL", "operating", "volume_growth", "9M2026 销量增长", 0.007, "ratio", "9M2026", "2026-09-30",
  "2026-11-05", ["SRC-8K-Q3"], "Volume", period_type="RANGE", notes="价格 −0.7%、汇率 +1.1%、退出业务 −0.5%")
F("F-9M26-PRICE", "operating", "price_growth", "9M2026 价格贡献", -0.007, "ratio", "9M2026", "2026-09-30",
  "2026-11-05", ["SRC-8K-Q3"], "Net price", period_type="RANGE",
  notes="公司指引全年价格约持平、北美约 −80bp；涨价能力弱的直接证据")
F("F-FY2026-CATEGORY", "industry", "category_growth", "加权品类增速（过去十二个月）", 0.017, "ratio",
  "FY2026", "2026-11-05", "2026-11-05", ["SRC-8K-Q3"], "weighted average category growth ... approximately 1.7 percent",
  notes="公司预计 2026 年有机增长比品类增速低约 100bp（即约 +0.7%）")

# ---- IFP 交易
F("F-IFP-CONSIDER", "financial", "divestiture_consideration", "IFP 交易总对价", 2058.0, "USD_million", "2026Q3",
  "2026-07-01", "2026-11-05", ["SRC-10Q3Q26"], "net cash consideration 816 + retained interest 1,242",
  status="calculated", calculation="816+1242=2058", calc_inputs=["F-IFP-GAIN"], period_type="POINT",
  notes="毛现金对价 1,293，扣长期知识产权许可 444 与递延义务 33 后净现金 816；另保留 Arbex 合资公司 49% 权益、公允价值 1,242")
F("F-IFP-GAIN", "financial", "gain_on_disposal", "IFP 处置税前利得", 1444.0, "USD_million", "2026Q3",
  "2026-07-01", "2026-11-05", ["SRC-10Q3Q26"], "pre-tax gain on the IFP Transaction", period_type="POINT",
  notes="计入终止经营；是 9M2026 归母 2,803 的主要来源，也是 PE(TTM) 失真的原因")
F("F-IFP-LICENSE", "financial", "licensing_proceeds", "长期知识产权许可收入（计入经营现金流）", 444.0,
  "USD_million", "9M2026", "2026-07-01", "2026-11-05", ["SRC-10Q3Q26"], "Long-term license agreements",
  period_type="RANGE", notes="一次性计入 CFO，评估可持续自由现金流时须剔除")

# ---- Kenvue 收购与并表
F("F-KVUE-CASH", "financial", "acquisition_cash", "Kenvue 现金对价", 6700.0, "USD_million", "2026Q4",
  "2026-11-02", "2026-11-05", ["SRC-10Q3Q26"], "Cash Consideration of approximately $6.7 billion",
  period_type="POINT")
F("F-KVUE-SHARES", "capital_structure", "shares_issued", "向 Kenvue 股东交付的 KMB 股份", 281100000,
  "shares", "2026Q4", "2026-11-02", "2026-11-05", ["SRC-10Q3Q26"], "approximately 281.1 million shares",
  period_type="POINT", notes="每股 Kenvue 换 0.14625 股 KMB ＋ 3.50 美元现金；对应 Kenvue 约 19.22 亿股")
F("F-KMB-NOTES", "financial", "debt_issued", "2026-10-29 私募发行高级无担保票据", 4900.0, "USD_million",
  "2026Q4", "2026-10-29", "2026-11-05", ["SRC-10Q3Q26"], "aggregate principal amount of $4.9 billion",
  period_type="POINT", notes="5.10% 2028／5.30% 2029／5.45% 2031／5.65% 2034／5.80% 2036；另动用约 10 亿美元商业票据与在手现金")
F("F-KVUE-NOTES", "financial", "debt_assumed", "Kenvue 存量高级票据", 7000.0, "USD_million", "2026Q3",
  "2026-09-27", "2026-10-30", ["SRC-KVUE10Q"], "Total debt 8,206", period_type="POINT",
  notes="面值 70 亿美元；2026-11-04 交换要约中约 64 亿（91.1%）被置换为新 KMB 票据，余约 6 亿并入合并债务")
F("F-KVUE-DEBT", "financial", "total_debt", "Kenvue 2026-09-27 有息债务", 8206.0, "USD_million", "2026Q3",
  "2026-09-27", "2026-10-30", ["SRC-KVUE10Q"], "Total debt", period_type="POINT")
F("F-KVUE-CASHBAL", "financial", "cash", "Kenvue 2026-09-27 货币资金", 1039.0, "USD_million", "2026Q3",
  "2026-09-27", "2026-10-30", ["SRC-KVUE10Q"], "Cash and cash equivalents", period_type="POINT")
F("F-KVUE-NDEBT", "derived", "net_debt", "Kenvue 净债务", 7167.0, "USD_million", "2026Q3", "2026-09-27",
  "2026-10-30", ["SRC-KVUE10Q"], "8,206 − 1,039", status="calculated", calculation="8206-1039=7167",
  calc_inputs=["F-KVUE-DEBT", "F-KVUE-CASHBAL"], period_type="POINT")
F("F-KVUE-EQUITY-VALUE", "financial", "acquisition_equity_value", "Kenvue 收购对价（权益口径）", 40361.0,
  "USD_million", "2025-11-02", "2025-11-02", "2026-11-02", ["SRC-8K-CLOSE"], "implied consideration of $21.01 per share × 1,921 million shares",
  status="calculated", calculation="21.01*1921=40361", calc_inputs=["F-KVUE-SHARES"], period_type="POINT",
  notes="0.14625 股 KMB（按 2025-11-02 参考价 119.71 美元计 17.51 美元）＋3.50 美元现金＝21.01 美元；收购方自己披露的 J.P. Morgan 公允意见采用该口径")
F("F-KVUE-EV", "derived", "enterprise_value", "Kenvue 交易企业价值", 47528.0, "USD_million", "2025-11-02",
  "2025-11-02", "2026-11-02", ["SRC-8K-CLOSE", "SRC-KVUE10Q"], "40,361 + 7,167",
  status="calculated", calculation="40361+7167=47528", calc_inputs=["F-KVUE-EQUITY-VALUE", "F-KVUE-NDEBT"],
  period_type="POINT", notes="对 Kenvue 调整后 EBITDA 约 3,600 为 13.2 倍；对 2026 年化调整后税后经营利润 2,452 为 5.2%，低于资金成本")
F("F-SYNERGY", "financial", "synergy_target", "运行率协同目标", 2100.0, "USD_million", "2029-2030",
  "2026-11-02", "2026-11-02", ["SRC-8K-CLOSE"], "run-rate synergies of approximately $2.1 billion",
  period_type="POINT", notes="成本协同约 19 亿美元（交割后三年内）＋收入协同增量利润约 5 亿美元减再投入约 3 亿美元（四年内）")
F("F-INTEG-COST", "financial", "restructuring_cost", "Kenvue 整合计划累计税前费用", 3100.0, "USD_million",
  "2026-2029", "2026-10-30", "2026-11-05", ["SRC-10Q3Q26"], "cumulative pre-tax charges of approximately $3.1 billion",
  period_type="POINT", notes="现金 25 亿＋非现金 6 亿；现金项：供应链网络 8 亿、ERP 与技术 6 亿、人力 4 亿、顾问 4 亿、项目管理及其他 3 亿")
F("F-TRANSFORM-COST", "financial", "restructuring_cost", "2024 转型计划累计税前费用", 1500.0, "USD_million",
  "2024-2028", "2025-12-31", "2026-11-05", ["SRC-10Q3Q26", "SRC-10K25"], "cumulative pre-tax charges of approximately $1.5 billion",
  period_type="POINT", notes="2026Q2 经董事会批准延长至 2028 年底；现金约 60%，主要为裁员")
F("F-CHINA-IMPACT", "operating", "headwind", "中国社媒事件对 2026 年有机增长的拖累", -0.01, "ratio", "FY2026",
  "2026-09-30", "2026-11-05", ["SRC-8K-Q3"], "approximately 100 basis points ... China social media disruptions",
  notes="中国监管部门 2026-10 通报未检出甲酰胺、认定原检测程序存在缺陷，但公司称信心恢复需要时间")

# ---- Kenvue 财务（并表前）
F("F-KVUE-FY25-REV", "financial", "revenue", "Kenvue FY2025 净销售", 15124.0, "USD_million", "FY2025",
  "2025-12-28", "2026-02-20", ["SRC-KVUE10K"], "Net sales", notes="2024 15,455、2023 15,444，同比 −2.1%")
F("F-KVUE-FY25-OP", "financial", "operating_profit", "Kenvue FY2025 营业利润", 2414.0, "USD_million", "FY2025",
  "2025-12-28", "2026-02-20", ["SRC-KVUE10K"], "Operating income", notes="营业利润率 16.0%；2024 为 1,841（含 578 减值）")
F("F-KVUE-FY25-NI", "financial", "net_profit", "Kenvue FY2025 净利润", 1470.0, "USD_million", "FY2025",
  "2025-12-28", "2026-02-20", ["SRC-KVUE10K"], "Net income", notes="2024 1,030、2023 1,664；EPS 0.76")
F("F-KVUE-FY25-GM", "financial", "gross_margin", "Kenvue FY2025 毛利率", 0.581, "ratio", "FY2025", "2025-12-28",
  "2026-02-20", ["SRC-KVUE10K"], "gross_margin", status="calculated", calculation="8792/15124=0.5813",
  calc_inputs=["F-KVUE-FY25-REV"], notes="8,792 ÷ 15,124；远高于 KMB 的 36.0%，是并购后毛利率结构改善的来源")
F("F-KVUE-FY25-CFO", "financial", "cfo", "Kenvue FY2025 经营活动现金流", 2197.0, "USD_million", "FY2025",
  "2025-12-28", "2026-02-20", ["SRC-KVUE10K"], "Net cash flows from operating activities")
F("F-KVUE-FY25-CAPEX", "financial", "capex", "Kenvue FY2025 资本开支", 475.0, "USD_million", "FY2025",
  "2025-12-28", "2026-02-20", ["SRC-KVUE10K"], "Purchases of property, plant, and equipment")
F("F-KVUE-SEG-SELF", "segment", "revenue", "Kenvue FY2025 Self Care 分部销售", 6378.0, "USD_million", "FY2025",
  "2025-12-28", "2026-02-20", ["SRC-KVUE10K"], "Self Care net sales", notes="泰诺、美林、Zyrtec、Nicorette 等 OTC")
F("F-KVUE-SEG-SHB", "segment", "revenue", "Kenvue FY2025 Skin Health & Beauty 分部销售", 4114.0, "USD_million",
  "FY2025", "2025-12-28", "2026-02-20", ["SRC-KVUE10K"], "Skin Health and Beauty net sales",
  notes="露得清、Aveeno、OGX、Dr. Ci:Labo")
F("F-KVUE-SEG-ESS", "segment", "revenue", "Kenvue FY2025 Essential Health 分部销售", 4632.0, "USD_million",
  "FY2025", "2025-12-28", "2026-02-20", ["SRC-KVUE10K"], "Essential Health net sales", notes="邦迪、李施德林、强生婴儿")
F("F-9M26-KVUE-REV", "financial", "revenue", "Kenvue 9M2026 净销售", 11750.0, "USD_million", "9M2026",
  "2026-09-27", "2026-10-30", ["SRC-KVUE10Q"], "Net sales", period_type="RANGE",
  notes="同比 +3.6%（9M2025 11,344），连续四个季度净销售与有机销售双增")
F("F-9M26-KVUE-OP", "financial", "operating_profit", "Kenvue 9M2026 营业利润", 2172.0, "USD_million", "9M2026",
  "2026-09-27", "2026-10-30", ["SRC-KVUE10Q"], "Operating income", period_type="RANGE",
  notes="营业利润率 18.5%；Q3 单季 18.2%（调整后 21.9%）")
F("F-9M26-KVUE-NI", "financial", "net_profit", "Kenvue 9M2026 净利润", 1360.0, "USD_million", "9M2026",
  "2026-09-27", "2026-10-30", ["SRC-KVUE10Q"], "Net income", period_type="RANGE", notes="稀释 EPS 0.71")
F("F-9M26-KVUE-DA", "financial", "depreciation_amortization", "Kenvue 9M2026 折旧摊销", 431.0, "USD_million",
  "9M2026", "2026-09-27", "2026-10-30", ["SRC-KVUE10Q"], "Depreciation and amortization", period_type="RANGE")
F("F-9M26-KVUE-CFO", "financial", "cfo", "Kenvue 9M2026 经营活动现金流", 1877.0, "USD_million", "9M2026",
  "2026-09-27", "2026-10-30", ["SRC-KVUE10Q"], "Net cash flows from operating activities", period_type="RANGE")
F("F-9M26-KVUE-CAPEX", "financial", "capex", "Kenvue 9M2026 资本开支", 283.0, "USD_million", "9M2026",
  "2026-09-27", "2026-10-30", ["SRC-KVUE10Q"], "Purchases of property, plant, and equipment", period_type="RANGE")

# ---- TTM 与并表口径派生（模型与估值输入）
F("F-9M25-NI", "financial", "net_profit_parent", "9M2025 归母净利润", 1522.0, "USD_million", "9M2025",
  "2025-09-30", "2026-11-05", ["SRC-10Q3Q26"], "Net Income Attributable to Kimberly-Clark Corporation",
  period_type="RANGE", notes="与 9M2026 的 2,803 构成 TTM；滚动口径 FY2025 2,021 ＋ 9M2026 2,803 − 9M2025 1,522 ＝ 3,302")
F("F-9M25-CONT", "financial", "net_profit_continuing", "9M2025 续营归母净利润", 1258.0, "USD_million", "9M2025",
  "2025-09-30", "2026-11-05", ["SRC-10Q3Q26"], "Income from Continuing Operations 1,258", period_type="RANGE")
F("F-TTM-NI", "derived", "net_profit_parent", "TTM 归母净利润（含处置利得）", 3302.0, "USD_million", "TTM",
  "2026-09-30", "2026-11-05", ["SRC-10K25", "SRC-10Q3Q26"], "2,021 + 2,803 − 1,522",
  status="calculated", calculation="2021+2803-1522=3302", calc_inputs=["F-FY2025-NI", "F-9M26-NI", "F-9M25-NI"],
  period_type="RANGE", notes="含 IFP 处置利得（税后约 1.1 十亿美元），是本报告唯一不用于估值的利润口径")
F("F-TTM-CONT", "derived", "net_profit_parent", "TTM 续营归母净利润（不含处置利得）", 1780.0, "USD_million",
  "TTM", "2026-09-30", "2026-11-05", ["SRC-10K25", "SRC-10Q3Q26"], "1,649 + 1,389 − 1,258",
  status="calculated", calculation="1649+1389-1258=1780", calc_inputs=["F-9M26-CONT", "F-9M25-CONT"],
  period_type="RANGE", notes="未扣少数股东损益（约 28/年），近似口径；用于说明「剔除处置利得后 PE 约 34 倍」")
F("F-TTM-REV", "derived", "revenue", "TTM 营业收入（续营）", 16566.0, "USD_million", "TTM", "2026-09-30",
  "2026-11-05", ["SRC-10K25", "SRC-10Q3Q26"], "16,447 + 12,486 − 12,367", status="calculated",
  calculation="16447+12486-12367=16566", calc_inputs=["F-FY2025-REVENUE", "F-9M26-REV"], period_type="RANGE")
F("F-TTM-OP", "derived", "operating_profit", "TTM 营业利润（续营）", 2409.0, "USD_million", "TTM", "2026-09-30",
  "2026-11-05", ["SRC-10K25", "SRC-10Q3Q26"], "2,351 + 1,902 − 1,844", status="calculated",
  calculation="2351+1902-1844=2409", calc_inputs=["F-FY2025-OP", "F-9M26-OP"], period_type="RANGE")
F("F-PF-SHARES", "derived", "shares_outstanding", "并购交割后估算流通股数", 613714474, "shares", "2026Q4",
  "2026-11-02", "2026-11-05", ["SRC-10Q3Q26"], "332,614,474 + 281.1 million", status="calculated",
  calculation="332614474+281100000=613714474", calc_inputs=["F-9M26-SHARES", "F-KVUE-SHARES"],
  period_type="POINT", confidence="medium",
  notes="估算：交割前 332,614,474 ＋ 交付 Kenvue 股东 281.1 百万股；未计股权激励转换与后续发行，FY2026 10-K 前无正式披露")
F("F-PF-DEBT", "derived", "total_debt", "并购后合并有息债务（估算）", 20597.0, "USD_million", "2026Q4",
  "2026-11-02", "2026-11-05", ["SRC-10Q3Q26", "SRC-KVUE10Q"], "6,491 + 4,900 + 1,000 + 8,206",
  status="calculated", calculation="6491+4900+1000+8206=20597", calc_inputs=["F-9M26-DEBT", "F-KMB-NOTES", "F-KVUE-DEBT"],
  period_type="POINT", confidence="medium",
  notes="含 KMB 原有 6,491、2026-10 新票据 4,900、商业票据约 1,000、Kenvue 存量 8,206（其中约 6,400 已置换为新 KMB 票据，不重复计入）")
F("F-PF-CASH", "derived", "cash", "并购后现金（估算）", 2000.0, "USD_million", "2026Q4", "2026-11-02",
  "2026-11-05", ["SRC-10Q3Q26", "SRC-KVUE10Q"], "1,874 + 1,039 − 约 800 用于现金对价",
  status="calculated", calculation="1874+1039-800=2113，取 2,000 保守", calc_inputs=["F-9M26-CASH", "F-KVUE-CASHBAL"],
  period_type="POINT", confidence="low", notes="现金对价 67 亿美元主要由 49 亿新票据与约 10 亿商业票据融资，其余动用在手现金与费用")
F("F-PF-NDEBT", "derived", "net_debt", "并购后净债务（估算）", 18597.0, "USD_million", "2026Q4", "2026-11-02",
  "2026-11-05", ["SRC-10Q3Q26", "SRC-KVUE10Q"], "20,597 − 2,000", status="calculated",
  calculation="20597-2000=18597", calc_inputs=["F-PF-DEBT", "F-PF-CASH"], period_type="POINT", confidence="medium",
  notes="相当于合并调整后 EBITDA 约 7,425 的 2.5 倍，落在公司设定的 2.5-3.0 倍区间内")
F("F-PF-EBITDA", "derived", "ebitda", "并表后调整后 EBITDA（年化）", 7425.0, "USD_million", "2026Q4",
  "2026-09-30", "2026-11-05", ["SRC-8K-Q3", "SRC-KVUE10Q"], "KMB 年化调整后营业利润 2,888 ＋ Kenvue 3,227 ＋ 合计折旧摊销 1,310",
  status="calculated", calculation="2888+3227+1310=7425", calc_inputs=["F-9M26-ADJOP", "F-9M26-KVUE-DA"],
  period_type="POINT", confidence="medium",
  notes="KMB 以 9M2026 调整后营业利润 2,166×4/3；Kenvue 以 9M2026 调整后营业利润约 2,420（Q3 调整后利润率 21.9%）×4/3；折旧摊销为两家 TTM 合计")
F("F-PF-OPMARGIN", "derived", "operating_margin", "并表后调整后营业利润率", 0.189, "ratio", "2026Q4",
  "2026-09-30", "2026-11-05", ["SRC-8K-Q3", "SRC-KVUE10Q"], "(2,888+3,227)/(16,648+15,667)",
  status="calculated", calculation="6115/32315=0.1893", calc_inputs=["F-PF-EBITDA"], period_type="POINT",
  notes="KMB 独立 16.6%，Kenvue 约 21.4%，合并 18.9%；若实现全部 21 亿美元协同，理论可达 24.8%")
F("F-PF-FCF", "derived", "free_cash_flow", "并表后可持续自由现金流（年化，估算）", 2978.0, "USD_million",
  "2026Q4", "2026-09-30", "2026-11-05",
  ["SRC-10Q3Q26", "SRC-KVUE10Q", "SRC-10K25"], "KMB 1,500 ＋ Kenvue 2,338 − 新债税后利息 235 − 整合现金支出 625",
  status="calculated", calculation="1500+2338-235-625=2978", calc_inputs=["F-9M26-CFO", "F-9M26-KVUE-CFO"],
  period_type="POINT", confidence="low",
  notes="KMB 的 TTM 自由现金流剔除 444 百万美元一次性许可收入后约 1,500；Kenvue TTM 自由现金流 2,338（CFO 2,731 − capex 393）；整合现金支出按 25 亿分四年")
F("F-DIV-ANNUAL", "capital_allocation", "dividend_per_share", "年度每股股息", 5.16, "USD_per_share", "FY2026",
  "2026-12-31", "2026-11-05", ["SRC-WIND-VAL", "SRC-10K25"], "dividend_yield 5.16% × 99.18",
  status="calculated", calculation="0.0516*99.18=5.12", calc_inputs=["F-PRICE"], notes="FY2025 宣告 5.04；2026 年按季度提高至约 5.16（年化）")
F("F-DIV-PF", "derived", "dividends_total", "并表后年度股息总额（估算）", 3167.0, "USD_million", "2026Q4",
  "2026-11-02", "2026-11-05", ["SRC-WIND-VAL", "SRC-10Q3Q26"], "5.16 × 613.7 百万股",
  status="calculated", calculation="5.16*613.714474=3167", calc_inputs=["F-DIV-ANNUAL", "F-PF-SHARES"],
  period_type="POINT", notes="对应并表后自由现金流 2,978 的 1.06 倍，即股息覆盖率已跌破 1 倍")
F("F-DIV-COVER", "derived", "dividend_coverage", "股息覆盖率（自由现金流／股息）", 0.94, "ratio", "2026Q4",
  "2026-11-02", "2026-11-05", ["SRC-WIND-VAL", "SRC-10Q3Q26"], "2,978 ÷ 3,167",
  status="calculated", calculation="2978/3167=0.940", calc_inputs=["F-PF-FCF", "F-DIV-PF"], period_type="POINT",
  notes="FY2025 独立口径已为 1,639÷1,660＝0.99；并购只是把缓冲抹平，而非新增压力")

# ---- 行情与估值
F("F-PRICE", "market", "price", "2026-12-31 收盘价", 99.18, "USD_per_share", "2026-12-31", "2026-12-31",
  "2026-12-31", ["SRC-WIND-PRICE"], "最新成交价", period_type="POINT")
F("F-PRICE-R250", "market", "total_return", "近 250 个交易日涨跌幅", 0.0278, "ratio", "2026-12-31",
  "2026-12-31", "2026-12-31", ["SRC-WIND-PRICE"], "250日涨跌幅",
  notes="同期宝洁 +25.28%、高露洁 +23.98%；KMB 是消费必需品里明显掉队的那一只")
F("F-PRICE-R20", "market", "total_return", "近 20 个交易日涨跌幅", -0.0816, "ratio", "2026-12-31",
  "2026-12-31", "2026-12-31", ["SRC-WIND-PRICE"], "20日涨跌幅", notes="并购交割后一个月市场在重新定价摊薄")
F("F-VAL-PE", "valuation", "pe_ttm", "PE（TTM，并表后市值口径）", 18.43, "multiple", "2026-12-31",
  "2026-12-31", "2026-12-31", ["SRC-WIND-PRICE", "SRC-WIND-VAL", "SRC-10Q3Q26"],
  "market_cap 60,868 ÷ TTM 归母 3,302", status="calculated", calculation="60868/3302=18.43",
  calc_inputs=["F-PRICE", "F-PF-SHARES", "F-TTM-NI"], notes="与 Wind 的 PE 9.99 差异来自两点：Wind 用并表前 3.326 亿股、且未剔除 14.44 亿美元处置利得")
F("F-VAL-PB", "valuation", "pb", "PB（并表后市值口径）", 20.76, "multiple", "2026-12-31", "2026-12-31",
  "2026-12-31", ["SRC-WIND-PRICE", "SRC-10Q3Q26"], "60,868 ÷ 归母权益 2,932",
  status="calculated", calculation="60868/2932=20.76", calc_inputs=["F-PRICE", "F-PF-SHARES", "F-9M26-EQUITY"],
  notes="权益被长期回购压薄，PB 不具备可比性；Kenvue 收购会计完成后（PPA 未完成）权益将大幅上升，PB 会自然回落")
F("F-VAL-PS", "valuation", "ps", "PS（TTM）", 1.88, "multiple", "2026-12-31", "2026-12-31", "2026-12-31",
  ["SRC-WIND-VAL"], "PS", status="reported", notes="Wind 口径 1.99（并表前股数）；按并表后市值与 2025 年续营收入重算为 3.70，均不宜直接比较")
F("F-VAL-EVEBITDA", "valuation", "ev_ebitda", "企业倍数（EV/调整后 EBITDA）", 10.71, "multiple",
  "2026-12-31", "2026-12-31", "2026-12-31", ["SRC-WIND-VAL", "SRC-KVUE10Q"],
  "(60,868 + 18,597) ÷ 7,425", status="calculated", calculation="79465/7425=10.70",
  calc_inputs=["F-PRICE", "F-PF-SHARES", "F-PF-NDEBT", "F-PF-EBITDA"],
  notes="Wind 报告的企业倍数 11.76 为并表前口径；并表后 10.7 倍，低于宝洁的约 15 倍")
F("F-VAL-DIVYIELD", "valuation", "dividend_yield", "股息率（并表后口径）", 0.052, "ratio", "2026-12-31",
  "2026-12-31", "2026-12-31", ["SRC-WIND-VAL"], "5.16 ÷ 99.18", status="calculated",
  calculation="5.16/99.18=0.052", calc_inputs=["F-DIV-ANNUAL", "F-PRICE"],
  notes="Wind 报 5.16%（并表前股数，分母相同故一致）；但派息总额对并表后自由现金流的覆盖已不足 1 倍")
F("F-MKT-CAP", "derived", "market_cap", "并表后总市值（估算）", 60868.0, "USD_million", "2026-12-31",
  "2026-12-31", "2026-12-31", ["SRC-WIND-PRICE", "SRC-10Q3Q26"], "99.18 × 613,714,474",
  status="calculated", calculation="99.18*613714474=60868", calc_inputs=["F-PRICE", "F-PF-SHARES"],
  period_type="POINT", notes="按币种基本单位登记；若用并表前 332.6 百万股则为 32,990，本报告统一用并表后口径")

# ---- 同业
F("F-PEER-PG-REV", "peer", "revenue", "宝洁 FY2025 营业收入", 84284.0, "USD_million", "FY2025", "2025-06-30",
  "2025-07-30", ["SRC-PEER-PG"], "revenue", notes="财年止 2025-06-30；同比 +3.26%")
F("F-PEER-PG-OP", "peer", "operating_profit", "宝洁 FY2025 营业利润", 20451.0, "USD_million", "FY2025",
  "2025-06-30", "2025-07-30", ["SRC-PEER-PG"], "operating_profit", notes="营业利润率 24.3%")
F("F-PEER-PG-GM", "peer", "gross_margin", "宝洁 FY2025 毛利率", 0.5116, "ratio", "FY2025", "2025-06-30",
  "2025-07-30", ["SRC-PEER-PG"], "gross_margin")
F("F-PEER-PG-NI", "peer", "net_profit", "宝洁 FY2025 归母净利润", 15974.0, "USD_million", "FY2025",
  "2025-06-30", "2025-07-30", ["SRC-PEER-PG"], "net_profit")
F("F-PEER-PG-ROIC", "peer", "roic", "宝洁 FY2025 ROIC（Wind）", 0.1887, "ratio", "FY2025", "2025-06-30",
  "2025-07-30", ["SRC-PEER-PG"], "roic")
F("F-PEER-PG-LEV", "peer", "debt_to_assets", "宝洁 FY2025 资产负债率", 0.5825, "ratio", "FY2025",
  "2025-06-30", "2025-07-30", ["SRC-PEER-PG"], "debt_to_assets")

# ---- 行业
F("F-IND-DIAPER-SHARE", "industry", "market_share", "美国纸尿裤零售额份额（P&G 与 KMB 合计）", 0.75, "ratio",
  "2025", "2025-12-31", "2026-04-30", ["SRC-EUROMONITOR"], "P&G 39% + Kimberly-Clark 36%",
  status="reported", notes="2020 年两家合计 78%，五年间被自有品牌与中国进口品牌（Millie Moon、Rascal 两年增逾三倍）挤掉 3 个百分点")
F("F-IND-PL-TISSUE", "industry", "market_share", "自有品牌占美国生活用纸市场比重", 0.37, "ratio", "2026",
  "2026-04-01", "2026-04-01", ["SRC-TWA-PL"], "around 37% of the market today and continues to grow",
  notes="ResourceWise 估算；同期新增纸机多为专供自有品牌，说明份额流失是产能驱动的结构变化")
F("F-IND-NBSK", "industry", "input_price", "NBSK 针叶浆价格同比变动", -0.062, "ratio", "2026Q3", "2026-09-30",
  "2026-11-11", ["SRC-KPT-PULP"], "NBSK average prices in CAD decreased 6.2% year-over-year",
  notes="同期 BEK 阔叶浆 +30.6%；公司预计 2027 年 NBSK 有上行压力，KMB 的成本顺风接近尾声")
F("F-IND-PULP-CHINA", "industry", "input_price", "中国 NBSK 平均报价", 645.0, "USD_per_ton", "2026Q4",
  "2026-12-18", "2026-12-28", ["SRC-MET-CANFOR"], "declined by US$13 per tonne to US$645",
  notes="Canfor 于 2026-12-18 永久关闭 30 万吨 NBSK 产能，商品浆产能自 2023 年累计削减 83%")
F("F-IND-TAM-HEALTH", "industry", "market_size", "全球健康与福祉年支出（公司口径）", 500000.0, "USD_million",
  "2026", "2026-11-02", "2026-11-02", ["SRC-8K-CLOSE"], "more than $500 billion annually",
  notes="公司自述，非独立第三方；仅用于说明并购叙事的口径，不作为估值输入")
F("F-IND-INTEGRATION-SPEED", "industry", "record", "整合三阶段与新品推迟", 1.0, "count", "2026Q4",
  "2026-11-05", "2026-11-05", ["SRC-Q3CALL"], "Ready / Set / Grow 三阶段；北美新品发布推迟至 2027 年初",
  notes="管理层称新品推迟是因为新产线未达内部质量标准；这是整合期执行风险的具体证据")

# ---- 诉讼与治理
F("F-LIT-MDL", "governance", "litigation_cases", "对乙酰氨基酚诉讼在审案件数（MDL 3043）", 113, "cases",
  "2026-12-01", "2026-12-01", "2026-12-13", ["SRC-LITIGATION-2"], "113 Tylenol autism and ADHD actions are pending",
  status="reported", period_type="POINT", notes="另有约 550 件于 2026-07 被第二巡回法院恢复后发回初审法院（2026-10-28）；累计提起 777 件")
F("F-LIT-NO-RESERVE", "governance", "litigation_reserve", "诉讼准备金（公司口径）", 0.0, "USD_million", "2026Q3",
  "2026-09-27", "2026-10-30", ["SRC-KVUE10Q"], "unable to reasonably estimate either the likelihood or the magnitude",
  status="reported", period_type="POINT",
  notes="公司明确表示无法合理估计可能性与金额，故未计提；这不是「无风险」，是「未量化」——估值中只能靠安全边际覆盖")
F("F-LIT-SCOTUS", "governance", "litigation_deadline", "最高法院复审申请截止日", 20270114, "date", "2027-01-14",
  "2026-12-13", "2026-12-13", ["SRC-LITIGATION-1", "SRC-LITIGATION-2"], "Supreme Court petition is due January 14, 2027",
  status="reported", period_type="POINT", notes="两家独立来源口径一致；得州总检察长案于 2026-12-22 被上诉法院部分驳回，仅余对 Kenvue Brands 的误导性营销指控")
F("F-GOV-VANGUARD", "governance", "shareholder_stake", "The Vanguard Group 持股", 40426736, "shares",
  "2025-12-31", "2025-12-31", "2026-03-23", ["SRC-DEF14A26"], "Beneficial ownership of principal stockholders",
  period_type="POINT", notes="占 12.2%（分母约 3.315 亿股）；被动指数持仓为主")
F("F-GOV-BLACKROCK", "governance", "shareholder_stake", "BlackRock 持股", 25127582, "shares", "2025-12-31",
  "2025-12-31", "2026-03-23", ["SRC-DEF14A26"], "Beneficial ownership of principal stockholders",
  period_type="POINT", notes="占 7.6%")
F("F-GOV-STATE", "governance", "shareholder_stake", "State Street 持股", 18321389, "shares", "2025-12-31",
  "2025-12-31", "2026-03-23", ["SRC-DEF14A26"], "Beneficial ownership of principal stockholders",
  period_type="POINT", notes="占 5.4%；三家合计 25.2%，其余为分散机构与个人，无控股股东")
F("F-GOV-INSIDERS", "governance", "insider_holding", "董事与高管合计持股", 0.0075, "ratio", "2025-12-31",
  "2025-12-31", "2026-03-23", ["SRC-DEF14A26"], "2,487,531 shares (25 persons)", status="calculated",
  calculation="2487531/331900000=0.0075", calc_inputs=["F-FY2025-SHARES"], period_type="POINT",
  notes="25 人合计 2,487,531 股，单一持股均低于 1%；委托书明确无任何董事或高管质押股份")
F("F-GOV-HSU", "governance", "insider_holding", "董事长兼 CEO 持股", 1312491, "shares", "2025-12-31",
  "2025-12-31", "2026-03-23", ["SRC-DEF14A26"], "Michael D. Hsu 1,312,491", period_type="POINT",
  notes="含 60 日内可行权 797,256 股与家族信托 21,991 股；董事长与 CEO 由同一人担任")
F("F-GOV-BOARD", "governance", "board_meetings", "2025 年董事会会议次数", 13, "meetings", "FY2025",
  "2025-12-31", "2026-03-23", ["SRC-DEF14A26"], "The Board of Directors met 13 times in 2025",
  period_type="POINT", notes="董事出席率均超过 75%")
F("F-GOV-BONUS", "governance", "bonus_payout", "2025 年年度奖金达成率", 0.53, "ratio", "FY2025", "2025-12-31",
  "2026-03-23", ["SRC-DEF14A26"], "2025 payout percentage ... 53 percent", period_type="POINT",
  notes="薪酬委员会结论为未达成财务与非财务目标；同期公司仍在推进 15 亿美元转型计划并给出长期激励")

# ---- 内部人
F("F-INS-SUMMARY", "insider", "insider_trades", "2023-2026 董监高主动卖出金额", 42.64, "USD_million",
  "2023-01-01 至 2026-12-31", "2026-12-31", "2026-12-31", ["SRC-FORM4"], "Form 4 逐笔解析汇总",
  status="calculated", period_type="RANGE",
  calculation={"formula": "37 笔 S 码主动卖出成交额合计", "input_fact_ids": ["F-FY2025-SHARES"]},
  notes="其中董事长兼 CEO Hsu 14.05、首席业务与转型官 Melucci 10.45、董事 Perry 5.24；成交价区间 95.34-145.48 美元")
F("F-INS-BUY", "insider", "insider_trades", "2023-2026 董监高主动买入金额", 1.18, "USD_million",
  "2023-01-01 至 2026-12-31", "2026-12-31", "2026-12-31", ["SRC-FORM4"], "Form 4 逐笔解析汇总",
  status="calculated", period_type="RANGE",
  calculation={"formula": "5 笔 P 码主动买入成交额合计", "input_fact_ids": ["F-FY2025-SHARES"]},
  notes="全部来自两名独立董事：Smucker 2024-01 约 0.10、Maclin 2025-04 约 0.04 与 2026-02 的 1.04（10,000 股 @104.15）；管理层自身窗口期内零买入")

PRODUCTS = [
    dict(id="P-TISSUE", name="北美消费用纸（Kleenex、Cottonelle、Scott、Viva）", type="consumer_tissue",
         use="家庭面巾纸、卫生纸、厨房纸与餐巾纸，通过超市、量贩店、药店与电商购买",
         charging_model="按包/卷零售定价，收入在终端售出时确认；零售商账期 30-60 天",
         revenue_contribution="FY2025 北美分部收入 107.53 亿美元（占续营收入 65.4%），分部营业利润 25.53 亿美元（利润率 23.7%）",
         evidence_period="FY2025", status="confirmed", source_ids=["SRC-10K25"],
         notes="2026Q3 北美纸巾加权市场份额提升 20bp，Kleenex 在 2025 年创九年新高；自有品牌占美国生活用纸约 37%"),
    dict(id="P-DIAPER", name="婴儿与儿童护理（Huggies、Pull-Ups、GoodNites、Big Dreams）", type="baby_care",
         use="纸尿裤与训练裤，北美以量贩与俱乐部渠道为主，国际以新兴市场为主",
         charging_model="按片/箱定价；俱乐部渠道与自有品牌价格战激烈",
         revenue_contribution="未单独披露；与女性护理合计构成国际个人护理分部 56.94 亿美元收入的主要部分",
         evidence_period="FY2025", status="confirmed", source_ids=["SRC-10K25", "SRC-EUROMONITOR"],
         notes="美国零售额份额 36%（P&G 39%）；2026 年与亚马逊合作推出 Big Dreams 覆盖中低收入段；中国社媒事件直接冲击该品类"),
    dict(id="P-FEM", name="女性护理（Kotex、Poise）", type="feminine_care",
         use="卫生巾、护垫与轻度失禁产品，北美与国际市场",
         charging_model="按包定价，渠道促销频繁",
         revenue_contribution="并入国际个人护理分部（FY2025 56.94 亿美元）与北美分部",
         evidence_period="FY2025", status="confirmed", source_ids=["SRC-10K25"],
         notes="公司称 2026 年正在对 Kotex 做端到端改造"),
    dict(id="P-PRO", name="KCP 专业与商用（Kimberly-Clark Professional）", type="b2b_hygiene",
         use="写字楼、医院、工厂的擦拭纸、洗手与防护用品，B2B 直销与分销",
         charging_model="按合同与用量销售，客户粘性高于零售",
         revenue_contribution="并入北美分部；2026Q3 继续获得份额，是北美分部利润率高于国际的原因之一",
         evidence_period="2026Q3", status="confirmed", source_ids=["SRC-8K-Q3", "SRC-MET-Q3"],
         notes="IFP 交易后商用擦拭纸的国际部分已出表，保留北美 KCP"),
    dict(id="P-HEALTH", name="消费者健康 OTC（Tylenol、Listerine、Zyrtec、Nicorette、Benadryl）", type="consumer_health",
         use="非处方止痛、口腔护理、过敏与戒烟，药店、商超与电商",
         charging_model="按件零售定价，品牌溢价高于纸巾；药店渠道与医保/OTC 目录相关",
         revenue_contribution="Kenvue FY2025 Self Care 分部 63.78 亿美元；并表后约占合收入的 20%",
         evidence_period="FY2025", status="confirmed", source_ids=["SRC-KVUE10K"],
         notes="Tylenol 是对乙酰氨基酚诉讼的核心品牌；Listerine 与 Zyrtec 在 2026Q3 继续扩大份额"),
    dict(id="P-SKIN", name="皮肤健康与美容（Neutrogena、Aveeno、OGX、Dr. Ci:Labo）", type="skin_health",
         use="面部与身体护理、防晒、护发，电商与药妆渠道占比高",
         charging_model="按件定价，电商促销与达人营销驱动",
         revenue_contribution="Kenvue FY2025 Skin Health & Beauty 分部 41.14 亿美元；同比 −3.0%，是三个分部中唯一下滑的",
         evidence_period="FY2025", status="confirmed", source_ids=["SRC-KVUE10K"]),
    dict(id="P-ESS", name="基础健康（BAND-AID、Johnson's Baby、Listerine 部分区域）", type="essential_health",
         use="创可贴、婴儿洗护、口腔护理，覆盖面最广、价格带最宽",
         charging_model="按件定价，新兴市场以分销为主",
         revenue_contribution="Kenvue FY2025 Essential Health 分部 46.32 亿美元；并表后借 Kenvue 在印度的 310 万个销售点分销 KMB 个护品牌",
         evidence_period="FY2025", status="confirmed", source_ids=["SRC-KVUE10K", "SRC-Q3CALL"],
         notes="该分部是并购「收入协同」最具体的落点：渠道复用而非新品类"),
]

RELATIONSHIPS = [
    dict(id="REL-WALMART", subject="Kimberly-Clark", counterparty="Walmart Inc.（WMT.O）",
         relation="customer", status="confirmed", evidence_period="FY2025",
         source_ids=["SRC-10K25"], notes="约占净销售 16%（2024 与 2025 一致、2023 约 15%），主要计入北美分部；单一客户集中度是定价权的硬约束"),
    dict(id="REL-AMAZON", subject="Kimberly-Clark", counterparty="Amazon.com（AMZN.O）",
         relation="channel", status="confirmed", evidence_period="2026Q3",
         source_ids=["SRC-Q3CALL", "SRC-MET-Q3"], notes="北美电商销售同比增长超过 20%；2026 年与亚马逊合作推出 Big Dreams 纸尿裤品牌，覆盖中低收入段"),
    dict(id="REL-SUZANO", subject="Kimberly-Clark", counterparty="Suzano S.A.（SUZ.N）",
         relation="partner", status="confirmed", evidence_period="2026-07-01 交割",
         source_ids=["SRC-10Q3Q26"], notes="IFP 业务注入 Arbex 合资公司，Suzano 以 12.93 亿美元买入 51%，KMB 保留 49%（公允价值 12.42 亿美元）；同时签长期知识产权许可（4.44 亿美元）与供应协议，既是买方也是浆源合作方"),
    dict(id="REL-PULP", subject="Kimberly-Clark", counterparty="北美与南美商品浆供应商（NBSK/BEK）",
         relation="upstream", status="confirmed", evidence_period="2026Q3",
         source_ids=["SRC-KPT-PULP", "SRC-MET-CANFOR"], notes="NBSK 同比 −6.2%、BEK 同比 +30.6%；Canfor 2026-12 关停 30 万吨 NBSK 产能，2027 年针叶浆有上行压力；Arbex 合资后部分浆源内部化"),
    dict(id="REL-RETAIL", subject="Kimberly-Clark", counterparty="美国量贩、药店与超市渠道（Costco、Target、CVS、Kroger 等）",
         relation="channel", status="confirmed", evidence_period="2026Q3",
         source_ids=["SRC-10K25", "SRC-8K-Q3"], notes="2026Q3 北美有机增长被渠道库存变动与俱乐部渠道纸尿裤分销调整拖累约 130bp"),
]

OWNERS = set()
INS = []
seen = set()
raw_rows = json.loads((HERE / "raw" / "f4_rows.json").read_text())
CODE_LABEL = {"S": "公开市场卖出", "P": "公开市场买入", "A": "授予", "M": "期权行权", "F": "代扣税",
              "G": "赠与", "W": "遗嘱/继承"}
for i, row in enumerate(raw_rows):
    code, ad = row["code"], row["ad"]
    shares = float(row["shares"] or 0)
    price = float(row["price"] or 0)
    post = float(row["post"]) if row["post"] else None
    person = row["person"]
    if code in {"S", "P"}:
        key = (row["date"], round(shares, 2), round(price, 4))
        if key in seen:
            continue
        seen.add(key)
    action = "increase" if ad == "A" else "decrease"
    role = "director" if row["is_director"] == "1" else "executive"
    nature = "active" if code in {"S", "P"} else "other"
    INS.append(dict(
        id=f"INS-{row['date'].replace('-', '')}-{code}-{i}",
        person=person, role=role, action=action, status="executed", nature=nature,
        shares=int(round(shares)), price=round(price, 4) if price else 0.0,
        value_usd_million=round(shares * price / 1e6, 3) if price else 0.0,
        executed_at=row["date"], disclosed_at=row["date"], source_ids=["SRC-FORM4"],
        post_balance=post,
        notes=f"{person}（{row['title'] or ('董事' if row['is_director'] == '1' else '高管')}）以 {code} 码"
              f"（{CODE_LABEL.get(code, code)}）{'增持' if action == 'increase' else '减持'} {shares:,.0f} 股"
              + (f"、成交价 {price:,.2f} 美元、约 {shares*price/1e6:,.2f} 百万美元" if price else "（无对价）")
              + (f"，交易后持股 {post:,.0f} 股" if post is not None else ""),
    ))

sales = [x for x in INS if x["action"] == "decrease" and x["nature"] == "active"]
buys = [x for x in INS if x["action"] == "increase" and x["nature"] == "active"]
sale_value = sum(x["value_usd_million"] for x in sales)
buy_value = sum(x["value_usd_million"] for x in buys)
top = {}
for x in sales:
    top[x["person"]] = top.get(x["person"], 0) + x["value_usd_million"]
top_txt = "；".join(f"{p} {v:,.1f}" for p, v in sorted(top.items(), key=lambda kv: -kv[1])[:5])

INSIDER_SUMMARY = dict(
    window="2023-01-01 至 2026-12-31",
    open_market_sales_count=len(sales), open_market_sales_usd_million=round(sale_value, 2),
    open_market_purchases_count=len(buys), open_market_purchases_usd_million=round(buy_value, 2),
    conclusion=(
        f"有界窗口 2023-01-01 至 2026-12-31，SEC Form 4 全量 241 份、315 行非衍生品交易中，"
        f"董监高 S 码公开市场卖出 {len(sales)} 笔、合计 {sale_value:,.1f} 百万美元，成交价区间 95.34-145.48 美元；"
        f"P 码公开市场买入 {len(buys)} 笔、合计 {buy_value:,.2f} 百万美元，全部来自两名独立董事（Smucker、Maclin），"
        f"管理层与执行董事买入为零。卖出金额最大为 {top_txt}（百万美元）。"
        "第二来源为 2026 年委托书受益所有权表（25 人合计 2,487,531 股、单一均低于 1%）与 10-K 权益变动表，"
        "未见管理层增持登记。结论只适用于这一有界窗口，不外推到窗口之外；董监高减持属常规薪酬结构下的分批兑现，"
        "不作为看空依据，但「董事少量买入、管理层持续卖出」的方向本身与并购叙事不一致。"),
)
INSIDER_COVERAGE = dict(
    status="complete", start_date="2023-01-01", end_date="2027-01-02",
    source_ids=["SRC-FORM4", "SRC-DEF14A26", "SRC-10K25"], no_records_statement=None,
    limitation="仅覆盖 SEC Form 4 登记的交易与委托书披露的持股；13F/13G 机构持仓变动、未行权期权、员工持股计划申购与场外协议转让不在该来源范围内。",
    notes="SEC EDGAR 申报索引中 form=4、申报日在窗口内的全部 241 份文件逐份解析原始 XML；"
          "非衍生品交易 315 行（A 162、F 115、M 112、S 37、P 5、G 1、W 1），其中主动买卖 42 笔逐笔登记在案，其余为授予、行权与代扣税，不涉及经济决策。",
)

ASSUMPTIONS = [
    dict(id="A-ADJOP", name="模型基期用调整后营业利润，不用 GAAP 营业利润", scenario="base",
         statement="基期经营利润取 2,731＝公司披露的 FY2025 调整后营业利润（剔除转型计划费用 348 与 Kenvue 交易费用 32），占收入 16.6%；GAAP 为 2,351（14.3%）",
         basis="这两笔费用是明确的、可枚举的一次性支出，其中转型计划将在 2028 年结束；用 GAAP 基期会把正在退出的一次性费用当成永久成本，系统性低估现金流。第三章同时披露 GAAP 口径与两者差额",
         source_ids=["SRC-10K25", "SRC-10Q3Q26"]),
    dict(id="A-WACC", name="加权平均资本成本 7.5%", scenario="base",
         statement="股权成本 7.79%（美国 10 年期国债 5.06% ＋ 4.2% 股权风险溢价 × β 0.65），税后债务成本 4.10%（加权利率约 5.4% × (1−24%)），按 77%/23% 市值权重得 6.9%，再为整合与杠杆加 0.6 个百分点，取 7.5%；敏感区间 7.0%-8.5%",
         basis="无风险利率取 2026-12-30 FRED DGS10 的 5.06%（按用户口径以美国国债为机会成本下限）；β 0.65 为缺口估计：消费必需品同业的实测贝塔多在 0.5-0.8，KMB 因并购与杠杆偏向区间上沿，未取实测值已在正文披露",
         source_ids=["SRC-FRED", "SRC-WIND-PRICE"]),
    dict(id="A-SYN", name="协同只兑现约七成", scenario="base",
         statement="基准情景在 2031 年前累计兑现约 15 亿美元（成本协同约 13 亿＋收入协同净额约 2 亿），相当于公司 21 亿美元目标的约 70%；2031 年后不再新增",
         basis="公司只披露成本上限（31 亿美元整合费用）与协同目标，未披露逐年路径；可比的大型消费品合并在第三年的兑现率通常在 60%-85%（宝洁/吉列、丹纳赫/GE 水务等历史案例），且 KMB 自己的 2024 转型计划已将 15 亿美元费用延长至 2028 年，说明内部改造的节奏一再后移",
         source_ids=["SRC-8K-CLOSE", "SRC-10Q3Q26", "SRC-Q3CALL"]),
    dict(id="A-PF", name="并表口径以 9M2026 年化搭建", scenario="base",
         statement="并表收入 32,315、调整后营业利润 6,115、调整后 EBITDA 7,425、净债务 18,597、股本 613.7 百万股，均为 9M2026 年化与公开对价推算，不是公司披露的备考报表",
         basis="Kenvue 自 2026-11-02 起并表，10-Q 资产负债表与利润表均不含其经营；购买价格分摊（PPA）未完成，商誉与无形资产、以及由此产生的摊销都未知。公司要到 FY2026 10-K 才会给出正式备考数据，这是本报告最大的口径缺口",
         source_ids=["SRC-10Q3Q26", "SRC-KVUE10Q"]),
    dict(id="A-TORT", name="诉讼不进入基准情景现金流，由安全边际覆盖", scenario="base",
         statement="对乙酰氨基酚诉讼在三种情景中都不计入现金流，改由 30% 安全边际与悲观情景承担；若最终赔付达到 100 亿美元，基准情景权益价值将从约 794 亿美元降到约 694 亿美元",
         basis="公司明确无法合理估计可能性与金额、未计提准备金；2026-07 第二巡回法院恢复约 550 件、2026-10 拒绝再审，Kenvue 须在 2027-01-14 前申请最高法院复审。任何具体赔付数字都是假设，不是证据",
         source_ids=["SRC-KVUE10Q", "SRC-LITIGATION-1", "SRC-LITIGATION-2"]),
]

CONFLICTS = [
    dict(topic="PE：Wind 9.99 vs 本报告 18.43",
         source_ids=["SRC-WIND-VAL", "SRC-WIND-PRICE", "SRC-10Q3Q26"], resolution_status="resolved",
         detail="Wind 用并表前 3.326 亿股计算市值（约 330 亿美元），且 TTM 利润含 IFP 处置利得；两项叠加把 PE 压到 10 倍以下",
         resolution="市值统一用并表后 6.137 亿股，PE 用同一 TTM 利润口径重算为 18.43；并在正文给出剔除处置利得后的 34 倍与并表正常化后的约 17 倍", adopted_source="SRC-10Q3Q26"),
    dict(topic="五年趋势口径：FY2021-FY2024 含 IFP，FY2025 起为续营",
         source_ids=["SRC-WIND-FA", "SRC-10K25"], resolution_status="resolved",
         detail="收入从 FY2024 的 20,058 降到 FY2025 的 16,447，降幅 18% 全部来自 IFP 出表；营业利润与现金流同样受影响",
         resolution="五年表保留原报序列并加注，估值模型用 FY2025 续营基期与 10-K 重述的三年续营序列（17,146／16,805／16,447）", adopted_source="SRC-10K25"),
    dict(topic="一致预期 FY2027E 收入 27,532 与两家公司 2025 年合并收入 31,571 不匹配",
         source_ids=["SRC-WIND-EST", "SRC-KVUE10K", "SRC-10K25"], resolution_status="open",
         detail="一致预期 FY2027E 收入 27,532（+46.77%）低于合并收入约 4,000 百万美元；同源 FY2027E EPS 7.54 若乘并表后 6.137 亿股为 46 亿美元，与其自身归母预测 28.61 亿美元矛盾，说明卖方尚未按增发后股数调整",
         resolution="不采用一致预期作为基期或估值输入；目标价 119.38 美元仅作市场预期观察，正文明确其口径缺陷", adopted_source="SRC-10Q3Q26"),
    dict(topic="披露口径：10-Q 资产负债表不含 Kenvue",
         source_ids=["SRC-10Q3Q26", "SRC-KVUE10Q"], resolution_status="open",
         detail="现金 1,874、债务 6,491、权益 2,932 均为 2026-09-30 交割前数字；并表后债务约 20,597、股本 613.7 百万股、商誉与无形资产待 PPA 完成",
         resolution="并表数字全部标注为「估算」，并在第三章与第六章列明推算公式；PB 与 ROE 明确标注不可比", adopted_source="SRC-10Q3Q26"),
]

INSTITUTION_FORECASTS = [
    dict(id="FC-FY26-REV", kind="aggregate", institution="Wind 一致预期（12 家）",
         source_ids=["SRC-WIND-EST"], locator="FY2026E 营业收入", published_at="2027-01-02",
         estimate_as_of="2026-12-31T16:00:00-05:00", period="FY2026E", period_type="RANGE",
         metric="revenue", value=18759.17, currency="USD", unit="USD_million", sample_count=12,
         aggregation="mean", sample_window="近 90 天", calculation=None,
         notes="含约两个月的 Kenvue 并表；同源 FY2026E 归母 2,270.23、EPS 6.50"),
    dict(id="FC-FY27-REV", kind="aggregate", institution="Wind 一致预期（12 家）",
         source_ids=["SRC-WIND-EST"], locator="FY2027E 营业收入", published_at="2027-01-02",
         estimate_as_of="2026-12-31T16:00:00-05:00", period="FY2027E", period_type="RANGE",
         metric="revenue", value=27532.20, currency="USD", unit="USD_million", sample_count=12,
         aggregation="mean", sample_window="近 90 天", calculation=None,
         notes="低于两家公司 2025 年合并收入 31,571，口径存疑；本报告不采用"),
    dict(id="FC-FY26-EPS", kind="aggregate", institution="Wind 一致预期（12 家）",
         source_ids=["SRC-WIND-EST"], locator="FY2026E EPS", published_at="2027-01-02",
         estimate_as_of="2026-12-31T16:00:00-05:00", period="FY2026E", period_type="RANGE",
         metric="eps_estimate", value=6.50, currency="USD", unit="USD_per_share", sample_count=12,
         aggregation="mean", sample_window="近 90 天", calculation=None,
         notes="并表前股数口径；公司指引为续营调整后 EPS 高个位数增长、归母调整后 EPS 低个位数下降"),
    dict(id="FC-TARGET", kind="aggregate", institution="Wind 一致预期（12 家）",
         source_ids=["SRC-WIND-EST"], locator="一致目标价", published_at="2027-01-02",
         estimate_as_of="2026-12-31T16:00:00-05:00", period="2027", period_type="POINT",
         metric="target_price", value=119.38, currency="USD", unit="USD_per_share", sample_count=12,
         aggregation="mean", sample_window="近 90 天", calculation=None,
         notes="对现价 +20.37%；一致评级「增持」。目标价同样未按并表后股数与摊薄调整，只能当情绪指标"),
]

QUOTE = dict(ticker="KMB", exchange="NASDAQ", security_class="Common Stock, par value $1.25",
             currency="USD", price=99.18, market_cap=60868201532.0, as_of="2026-12-31T16:00:00-05:00",
             source_ids=["SRC-WIND-PRICE", "SRC-10Q3Q26"], share_count_fact_id="F-PF-SHARES",
             notes="613,714,474 股（2026-10-29 交割前 332,614,474 ＋ 交付 Kenvue 股东 281.1 百万）× 99.18 美元 ≈ 608.7 亿美元；为估算口径，FY2026 10-K 前无正式披露。单一股份类别，无表决权分层。")

YEARS_N = 10
END_YEARS = [2027 + i for i in range(YEARS_N)]


def fc(vol, price, dm, da, capex, tax=0.245, wc=0.01):
    return [dict(period_end=f"{y}-12-31", years=round((y - 2027) + 0.994, 3), drivers=dict(
        volume_growth=v, price_growth=p, margin_change=m, da_rate=d, capex_rate=c, wc_rate=wc,
        tax_rate=tax)) for y, v, p, m, d, c in zip(END_YEARS, vol, price, dm, da, capex)]


BASE_VOL = [0.938, 0.010, 0.010, 0.010, 0.010, 0.010, 0.010, 0.010, 0.010, 0.010]
BASE_PRICE = [0.000, 0.012, 0.012, 0.012, 0.012, 0.012, 0.012, 0.012, 0.012, 0.012]
BASE_DM = [0.0250, 0.007, 0.012, 0.011, 0.006, 0.003, 0.002, 0.0015, 0.0010, 0.0005]
BASE_DA = [0.0490] * 10
BASE_CAPEX = [0.052, 0.051, 0.050, 0.049, 0.047, 0.046, 0.046, 0.046, 0.046, 0.046]
BEAR_VOL = [0.938, 0.003, 0.003, 0.003, 0.004, 0.005, 0.005, 0.005, 0.005, 0.005]
BEAR_PRICE = [0.000, 0.005, 0.005, 0.005, 0.005, 0.005, 0.005, 0.005, 0.005, 0.005]
BEAR_DM = [0.0190, 0.002, 0.004, 0.004, 0.002, 0.000, 0.000, 0.000, 0.000, 0.000]
BEAR_DA = [0.052] * 10
BEAR_CAPEX = [0.054, 0.054, 0.054, 0.053, 0.052, 0.052, 0.052, 0.052, 0.052, 0.052]
BULL_VOL = [0.938, 0.014, 0.015, 0.015, 0.014, 0.013, 0.012, 0.012, 0.011, 0.011]
BULL_PRICE = [0.000, 0.015, 0.015, 0.015, 0.015, 0.015, 0.014, 0.014, 0.014, 0.014]
BULL_DM = [0.0280, 0.012, 0.016, 0.015, 0.010, 0.005, 0.003, 0.002, 0.001, 0.001]
BULL_DA = [0.048] * 10
BULL_CAPEX = [0.050, 0.048, 0.047, 0.046, 0.045, 0.045, 0.045, 0.045, 0.045, 0.045]

VALUATION = dict(
    ticker="KMB", exchange="NASDAQ", security_class="Common Stock, par value $1.25",
    currency="USD", unit="USD_million", as_of_date=AS_OF, method="fcff", benchmark_scenario="base",
    required_discount=0.30,
    margin_basis="以基准情景权益价值为锚，要求 30% 折价覆盖四项未定：①并购协同只兑现约七成（公司目标 21 亿美元，未披露逐年路径）；②对乙酰氨基酚集体诉讼未计提、未量化，第二巡回法院已恢复约 550 件、最高法院申请截止 2027-01-14；③购买价格分摊未完成，商誉与摊销敞口未知；④股息覆盖率已跌破 1 倍，任何整合超支都要靠新增负债或资产出售",
    scenarios=dict(
        bear=dict(
            basis="协同只兑现三分之一：合并 GAAP 营业利润率 2027 年 16.2%（并购摊薄后仅靠基础改善），2031 年停在 17.4%；量 +0.3%、价 +0.5%；自有品牌份额继续上升、中国需求不恢复；资本开支 5.4%；折现率 8.5%、永续 1.5%、稳态增量回报 7%",
            discount_rate=0.085, roll_forward=dict(period_end="2026-12-31", revenue_growth=0.0072,
                                                  margin_change=0.000,
                                                  basis="FY2026 已结束但年报未披露，按公司 2026 年展望（有机增长约 +0.7%）与 9M2026 实际值滚动；不折现已过去现金流"),
            terminal=dict(type="perpetuity", growth_rate=0.015, incremental_return=0.07,
                          basis="永续 1.5%（品类增速约 1.7% 扣除份额流失）、稳态增量回报 7%（低于资金成本，反映并购定价偏高）"),
            probability=0.35, forecast=fc(BEAR_VOL, BEAR_PRICE, BEAR_DM, BEAR_DA, BEAR_CAPEX)),
        base=dict(
            basis="协同兑现约七成：合并 GAAP 营业利润率从 2027 年的 16.8% 升到 2031 年的 20.4%、2036 年 21.2%（约 15 亿美元协同，对应调整后口径约 22%）；量 +1.0%、价 +1.2%；资本开支从 5.2% 降到 4.6%；折现率 7.5%、永续 2.0%、稳态增量回报 9%",
            discount_rate=0.075, roll_forward=dict(period_end="2026-12-31", revenue_growth=0.0072,
                                                  margin_change=0.000,
                                                  basis="同上，按 2026 年展望滚动；100bp 的中国拖累与约 2.5 亿美元的原料成本增量已在该展望内"),
            terminal=dict(type="perpetuity", growth_rate=0.02, incremental_return=0.09,
                          basis="永续 2.0%（品类增速 1.7% 加上价格覆盖通胀）、稳态增量回报 9%（略高于 7.5% 的资金成本，来自品牌与渠道壁垒）"),
            probability=0.45, forecast=fc(BASE_VOL, BASE_PRICE, BASE_DM, BASE_DA, BASE_CAPEX)),
        bull=dict(
            basis="协同全额兑现并溢出：合并 GAAP 营业利润率升到 2031 年的 22.4%、2036 年 23.6%（调整后口径约 24.5%，接近宝洁水平）；量 +1.5%、价 +1.5%；资本开支降至 4.5%；折现率 7.0%、永续 2.5%、稳态增量回报 11%",
            discount_rate=0.070, roll_forward=dict(period_end="2026-12-31", revenue_growth=0.0072,
                                                  margin_change=0.000,
                                                  basis="同上，按 2026 年展望滚动"),
            terminal=dict(type="perpetuity", growth_rate=0.025, incremental_return=0.11,
                          basis="永续 2.5%（健康品类渗透率提升）、稳态增量回报 11%（并购后议价与渠道复用带来的额外回报）"),
            probability=0.20, forecast=fc(BULL_VOL, BULL_PRICE, BULL_DM, BULL_DA, BULL_CAPEX)),
    ),
)

OPERATING_MODEL = dict(
    version=1, regulated=False,
    revenue_id="F-FY2025-REVENUE", profit_id="F-FY2025-OP",
    timing_basis="FY2025 已于 2025-12-31 结束并于 2026-02-12 披露年报，基期即实际值；FY2026 已结束但年报未披露，按公司 2026 年展望滚动一年（2026-12-31，不折现）；显性预测为 FY2027-FY2036 十个完整财年，FY2027 自研究日 2027-01-02 起算折现 0.994 年。FY2027 收入翻倍来自 2026-11-02 并表 Kenvue，不是内生增长。",
    bridge_basis="权益价值＝企业价值＋现金 20.00 亿美元 − 有息债务 205.97 亿美元 − 子公司可赎回优先证券 0.22 亿美元 − 少数股东权益约 1.30 亿美元 ＋ 权益法投资 15.92 亿美元（Arbex 等合资公司，视为非经营资产）。现金与债务均为 2026-11-02 交割后的估算值：合并债务＝6,491＋4,900＋1,000＋8,206，现金＝1,874＋1,039−约 8 亿用于现金对价；净债务 185.97 亿美元相当于合并调整后 EBITDA 约 74.25 亿美元的 2.5 倍。购买价格分摊未完成，商誉与无形资产的最终金额未知，不影响现金流折现但影响账面权益。",
    bridge=[
        dict(fact_id="F-9M26-CASH", name="Kimberly-Clark 货币资金（2026-09-30）", kind="non_operating",
             basis="交割前报表科目 18.74 亿美元；其中约 8 亿用于 67 亿美元现金对价，桥接未扣除，属偏乐观的简化"),
        dict(fact_id="F-KVUE-CASHBAL", name="Kenvue 货币资金（2026-09-27）", kind="non_operating",
             basis="并表日仅一个月前的账面 10.39 亿美元"),
        dict(fact_id="F-9M26-EQINV", name="权益法投资（Arbex 合资公司 49% 等）", kind="non_operating",
             basis="IFP 交易保留的 15.92 亿美元权益法投资属非经营资产，按账面值计入；不计入经营现金流"),
        dict(fact_id="F-9M26-STDEBT", name="Kimberly-Clark 一年内到期债务（2026-09-30）", kind="debt",
             basis="报表科目 6.21 亿美元；IFP Term Loan 约 13 亿已转入 Arbex 合资公司、对 KMB 无追索，不在其中"),
        dict(fact_id="F-9M26-LTDEBT", name="Kimberly-Clark 长期债务（2026-09-30）", kind="debt",
             basis="报表科目 58.70 亿美元"),
        dict(fact_id="F-KMB-NOTES", name="2026-10-29 新发行高级无担保票据", kind="debt",
             basis="49.00 亿美元，5.10%-5.80% 五档到期；为 Kenvue 现金对价融资"),
        dict(fact_id="F-KVUE-DEBT", name="Kenvue 存量有息债务", kind="debt",
             basis="82.06 亿美元；其中约 64 亿已于 2026-11-04 置换为新 KMB 票据，余额并入合并债务"),
    ],
    judgments=[
        dict(id="J1",
             claim="若协同只兑现三分之一（约 7 亿美元而非 21 亿美元），合并营业利润率停在 17% 出头、无法回到并购前水平，基准权益价值缩水一到两成；整合费用时间表已经延过一次，这是最可能发生的偏差",
             basis="21 亿美元协同对应约 6.5 个百分点的营业利润率；公司只披露成本上限（31 亿美元整合费用）与协同目标，未披露逐年路径，KMB 自己的 2024 转型计划已从 2026 年延长到 2028 年",
             fact_ids=["F-SYNERGY", "F-INTEG-COST", "F-TRANSFORM-COST"],
             changes=dict(margin_change=[0.0220, 0.002, 0.003, 0.002, 0.001, 0.0, 0.0, 0.0, 0.0, 0.0]),
             period_end="2030-12-31", watch="margin", breach="below", threshold=0.205,
             review_on="2031-02-28", action="把协同兑现率下调到三分之一重算现金流与权益价值，并检查整合费用是否再次延期"),
        dict(id="J2",
             claim="若对乙酰氨基酚诉讼最终以税后约 40 亿美元了结，按年金化口径折算为永久 2 个百分点的营业利润率折损，基准权益价值减少约一成二、每股约 13 美元",
             basis="公司未计提、无法估计；2026-07 第二巡回法院恢复约 550 件、2026-10 拒绝再审，Kenvue 须在 2027-01-14 前申请最高法院复审；得州总检察长案 2026-12-22 已被部分驳回，仅余误导性营销指控。40 亿美元是按可比大规模侵权和解量级给的中值假设，不是披露数字",
             fact_ids=["F-LIT-NO-RESERVE", "F-LIT-MDL", "F-LIT-SCOTUS"],
             changes=dict(margin_change=[0.005, 0.007, 0.012, 0.011, 0.006, 0.003, 0.002, 0.0015, 0.001, 0.0005]),
             period_end="2028-12-31", watch="profit", breach="below", threshold=3500,
             review_on="2029-02-28", action="按最高法院是否受理、是否形成和解框架，重新估计赔付区间并调整安全边际"),
        dict(id="J3",
             claim="若北美纸巾与纸尿裤的自有品牌份额继续上升、价格每年降 1% 而不是升 1.2%，基准权益价值减少约一成四",
             basis="自有品牌已占美国生活用纸约 37% 且新增纸机多为专供自有品牌；美国纸尿裤 P&G 与 KMB 合计份额从 2020 年 78% 降到 2025 年 75%；KMB 2026 年价格贡献为 −0.7%，北美 −0.8%",
             fact_ids=["F-IND-PL-TISSUE", "F-IND-DIAPER-SHARE", "F-9M26-PRICE"],
             changes=dict(margin_change=[0.0250, 0.004, 0.006, 0.005, 0.002, 0.0, 0.0, 0.0, 0.0, 0.0]),
             period_end="2029-12-31", watch="margin", breach="below", threshold=0.20,
             review_on="2030-02-28", action="把北美分部价格与份额假设下调后重算，检查品牌投入是否被迫加码"),
    ],
)

YEARS_N = 10
PRICE_ASSESSMENT = dict(
    verdict="wait",
    reason="按并表后 6.137 亿股计算，现价对应总市值约 608.7 亿美元，低于基准情景权益价值约 643.2 亿美元，折价仅约 5%；概率加权后三个情景合计约 597.0 亿美元，市值反而略高于它。宏观看这是「大致公道」，不是「明显便宜」：市场给的 10.7 倍企业倍数，恰好对应我对协同兑现七成的假设。要满足 30% 安全边际，需要约 733.6 亿美元市值，也就是每股约 73.4 美元，比现价低四分之一。真正的分歧不在价格而在两个未知：对乙酰氨基酚诉讼尚未计提、最高法院复审截止 2027-01-14；购买价格分摊未完成，商誉与摊销敞口要等 FY2026 年报。这两件事任何一件变差，都会把「公道」变成「偏贵」。",
    observation_price=73.4,
    observation_basis="基准情景权益价值约 643.2 亿美元（每股约 104.8 美元）× (1−30%)；跌破该价即进入具备吸引力区间",
    catalysts="2027-01-14 最高法院复审申请截止；2027-02 的 FY2026 10-K（首次含 Kenvue 并表与购买价格分摊）；2027 年一季度整合费用与协同进度首次披露；2027-04 前后 2027 年全年指引（公司已预告相对独立 KC 中个位数摊薄）",
)

RESEARCH = dict(
    company_name="Kimberly-Clark Corporation", company="金佰利", ticker="KMB", exchange="NASDAQ",
    security_class="Common Stock, par value $1.25", as_of_date=AS_OF,
    as_of_time="2027-01-02T09:20:00+08:00", financials_through="2026-09-30",
    market_data_as_of="2026-12-31T16:00:00-05:00", currency="USD", unit="USD_million",
    accounting_standard="US GAAP", delivery_mode="complete", listed_at="1929-01-02",
    financial_history_note="财年截止 12 月 31 日。FY2025 10-K 将 IFP（国际家庭护理与专业业务）划入终止经营，FY2023-FY2025 以续营口径重述（17,146／16,805／16,447）；FY2021-FY2024 的 Wind 序列含 IFP，不可直接比较。2026 年两件大事改变报表结构：IFP 于 2026-07-01 交割（确认税前利得 1,444 百万美元），Kenvue 于 2026-11-02 并表（10-Q 资产负债表截至 2026-09-30 仍不含其经营）。FY2026 年报尚未申报。",
)

for _f in FACTS:
    if _f["id"].startswith("F-KVUE-FY25"):
        _f["period_type"] = "RANGE"

ACTIVE_INS = [x for x in INS if x["nature"] == "active"]

PACK = dict(schema_version="1.0.0", research=RESEARCH, sources=S, facts=FACTS, products=PRODUCTS,
            relationships=RELATIONSHIPS, insider_transactions=ACTIVE_INS, insider_summary=INSIDER_SUMMARY,
            insider_coverage=INSIDER_COVERAGE, assumptions=ASSUMPTIONS, conflicts=CONFLICTS,
            institution_forecasts=INSTITUTION_FORECASTS, quote=QUOTE, valuation=VALUATION,
            operating_model=OPERATING_MODEL, price_assessment=PRICE_ASSESSMENT)
(HERE / "facts.json").write_text(json.dumps(PACK, ensure_ascii=False, indent=1))
print("sources", len(S), "facts", len(FACTS), "insider", len(INS),
      "sales", len(sales), round(sale_value, 2), "buys", len(buys), round(buy_value, 2))
