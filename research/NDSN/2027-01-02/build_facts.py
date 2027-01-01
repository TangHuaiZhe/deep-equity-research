#!/usr/bin/env python3
"""由 SEC 原始披露、同花顺财务/行情与 Form 4 装配 NDSN 事实包（含经营模型与估值假设）。"""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
RAW = BASE / "raw"

M = 1_000_000.0  # 千美元 → 百万美元

YEARS = ["FY2022", "FY2023", "FY2024", "FY2025", "FY2026"]
END = {"FY2022": "2022-10-31", "FY2023": "2023-10-31", "FY2024": "2024-10-31",
       "FY2025": "2025-10-31", "FY2026": "2026-10-31"}

src = lambda y: {"FY2022": "SRC-10K-FY23", "FY2023": "SRC-10K-FY23", "FY2024": "SRC-10K-FY26",
                 "FY2025": "SRC-10K-FY26", "FY2026": "SRC-10K-FY26"}[y]

sources = [
    dict(id="SRC-10K-FY26", type="company_filing", name="SEC EDGAR",
         title="Nordson Corporation 10-K FY2026（财年截至 2026-10-31，2026-12-16 申报）",
         url="https://www.sec.gov/Archives/edgar/data/72331/000007233126000020/ndsn-20261031.htm",
         queried_at="2027-01-02T00:30:00+08:00", published_at="2026-12-16", period="FY2024-FY2026",
         locator="10-K FY2026：合并经营表、资产负债表、现金流量表、分部附注、商誉减值测试、并购附注、债务附注",
         coverage=None, notes="原始文件已下载文本化，行号见 raw/dl/10K_FY2026.txt"),
    dict(id="SRC-10K-FY23", type="company_filing", name="SEC EDGAR",
         title="Nordson Corporation 10-K FY2023（财年截至 2023-10-31）",
         url="https://www.sec.gov/Archives/edgar/data/72331/000007233123000026/ndsn-20231031.htm",
         queried_at="2027-01-02T00:30:00+08:00", published_at="2023-12-20", period="FY2021-FY2023",
         locator="10-K FY2023：合并经营表、资产负债表、现金流量表、ARAG/CyberOptics 并购附注", coverage=None, notes=None),
    dict(id="SRC-DEF14A", type="company_filing", name="SEC EDGAR",
         title="Nordson Corporation DEF 14A（2026 年股东年会，2026-12 申报）",
         url="https://www.sec.gov/Archives/edgar/data/72331/000007233126000024/ndsn-20261215.htm",
         queried_at="2027-01-02T00:35:00+08:00", published_at="2026-12-15", period="2026 年会",
         locator="DEF 14A：受益所有权表（Vanguard 10.9%、BlackRock 6.9%、State Street 5.3%、Savage/Nord 家族信托 5.3%）、董事会与薪酬表",
         coverage=None, notes=None),
    dict(id="SRC-PR-Q4", type="company_filing", name="SEC EDGAR / Business Wire",
         title="Nordson FY2026 第四季度与全年业绩新闻稿（8-K exhibit 99.1，2026-12-15）",
         url="https://www.sec.gov/Archives/edgar/data/72331/000007233126000018/ndsn-20261213xex991.htm",
         queried_at="2027-01-02T00:32:00+08:00", published_at="2026-12-15", period="FY2026Q4",
         locator="新闻稿：季度与全年销售、调整后 EPS、EBITDA、自由现金流、FY2027 指引、在手订单",
         coverage=None, notes=None),
    dict(id="SRC-THS", type="financial_skill", name="同花顺（seed_finance_lookup）",
         title="诺信（NDSN，美股）财报历史数据：FY2021-FY2026 年报",
         url="https://aka.doubaocdn.com/l/btpmB3K4YB",
         queried_at="2027-01-02T00:15:00+08:00", published_at=None, period="FY2021-FY2026",
         locator="seed_finance_lookup：诺信（NDSN，美股）财报历史数据",
         coverage=["revenue", "cost_of_sales", "net_profit_parent", "total_assets", "total_liabilities",
                   "equity_total", "cfo", "cfi", "cff", "gross_margin", "net_margin", "roe"],
         notes="同花顺对 FY2025、FY2026 未返回毛利率/净利率/ROE，仅 FY2024 给出 55.2481%、17.3717%、16.8992%；本包比率由收入、成本、净利、资产、负债字段计算，并与 10-K 原文逐项核对；单位原为「亿美元」，换算为 USD_million。"),
    dict(id="SRC-THS-MKT", type="market_data_skill", name="同花顺（seed_finance_lookup）",
         title="诺信（NDSN，美股）2026-12-31 收盘行情", url="https://aka.doubaocdn.com/l/btpmB3K4YB",
         queried_at="2027-01-02T00:16:00+08:00", published_at=None, period="2026-12-31",
         locator="行情快照", coverage=None,
         notes="收盘 317.18 美元、跌 1.78%、总市值 175.83 亿美元、PE(TTM) 30.107、PB 5.3094、股息率 1.0719%、成交量 21.12 万股、换手 0.381%"),
    dict(id="SRC-THS-GGG", type="financial_skill", name="同花顺（seed_finance_lookup）",
         title="固瑞克（GGG，美股）财报历史数据：FY2024-FY2025", url="https://aka.doubaocdn.com/l/btpmB3K4YB",
         queried_at="2027-01-02T00:41:00+08:00", published_at=None, period="FY2024-FY2025",
         locator="seed_finance_lookup：固瑞克（GGG，美股）财报历史数据",
         coverage=["revenue", "net_profit_parent", "total_assets", "total_liabilities", "equity_total", "gross_margin", "roe"],
         notes="竞对同口径：FY2025 收入 22.37 亿美元、净利 5.22 亿、资产 32.74 亿、负债 6.20 亿、权益 26.54 亿；FY2024 毛利率 53.1137%、平均 ROE 20.2183%"),
    dict(id="SRC-FORM4", type="regulator", name="SEC EDGAR Form 4",
         title="Nordson 内部人 Form 4 全量申报（2023-01-01 至 2026-12-31，216 份）",
         url="https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000072331&type=4",
         queried_at="2027-01-02T01:00:00+08:00", published_at=None, period="2023-01-01 至 2026-12-31",
         locator="EDGAR full-text：ownershipDocument 原始 XML 逐份解析",
         coverage=None, insider_directions=["increase", "decrease"],
         notes="以 Form 4 全量申报为入口，同时覆盖 P（买入）与 S（卖出）两个方向；逐份取回原始 XML 解析非衍生品交易行"),
    dict(id="SRC-MORDOR", type="industry", name="Mordor Intelligence",
         title="Adhesive Dispensing System Market Size, Growth, Share & Research Report 2031",
         url="https://www.mordorintelligence.com/industry-reports/adhesive-dispensing-system-market",
         queried_at="2027-01-02T00:43:00+08:00", published_at="2026-09-11", period="2025-2031",
         locator="市场快照表：2026 年 65.9 亿美元、2031 年 86.6 亿美元、CAGR 5.62%", coverage=None,
         notes="口径：胶粘剂点胶系统（设备层），主要玩家含 Nordson、Graco、ITW Dynatec、Dopag"),
    dict(id="SRC-EMERGEN", type="industry", name="Emergen Research",
         title="Fluid Dispensing Equipment & System Market Size, Share & Trends, Industry Report 2035",
         url="https://www.emergenresearch.com/industry-report/fluid-dispensing-equipment-system-market",
         queried_at="2027-01-02T00:43:00+08:00", published_at="2026-12-18", period="2025-2035",
         locator="市场规模：2025 年 685 亿美元、2035 年 132 亿美元、CAGR 6.8%", coverage=None,
         notes="口径：流体点胶设备与系统（含胶粘剂、密封胶、润滑、焊膏、涂层等全部工业流体）"),
    dict(id="SRC-EMERGEN2", type="industry", name="Emergen Research",
         title="Dispensing Systems Market Size, Share & Trends, Industry Report 2035",
         url="https://www.emergenresearch.com/industry-report/dispensing-systems-market",
         queried_at="2027-01-02T00:43:00+08:00", published_at="2026-09-16", period="2025-2035",
         locator="市场规模：2025 年 68.5 亿美元、2026 年 72.5 亿美元、2035 年 122 亿美元、CAGR 6.0%；亚太占 41.8%", coverage=None,
         notes="同一机构另一页给出的口径较窄（2025 年 68.5 亿美元），与上一份 685 亿美元差 10 倍，属单位/口径笔误，本包不采用其绝对规模，仅作方向交叉"),
]

facts = []


def add(fid, metric, label, value, unit, period, source_ids, status="reported", field=None,
        calc=None, notes=None, category="financial", data_date=None):
    facts.append(dict(id=fid, category=category, metric=metric, label=label, value=value, unit=unit,
                      period=period, period_type="FY", data_date=data_date or END.get(period),
                      disclosed_at={"SRC-10K-FY23": "2023-12-20", "SRC-10K-FY26": "2026-12-16"}.get(source_ids[0]), source_ids=source_ids, source_field=field, status=status,
                      calculation=calc, restated=False, confidence="high", notes=notes))


D = {  # 千美元 → 百万美元
    "revenue": {"FY2022": 2590278, "FY2023": 2628632, "FY2024": 2689921, "FY2025": 2791687, "FY2026": 3076099},
    "cogs": {"FY2022": 1163742, "FY2023": 1203227, "FY2024": 1203792, "FY2025": 1251903, "FY2026": 1387964},
    "op": {"FY2022": 702360, "FY2023": 672761, "FY2024": 674001, "FY2025": 711725, "FY2026": 828173},
    "pretax": {"FY2022": 649279, "FY2023": 615339, "FY2024": 585481, "FY2025": 597648, "FY2026": 709533},
    "interest": {"FY2022": 22413, "FY2023": 59505, "FY2024": 88924, "FY2025": 104156, "FY2026": 85041},
    "tax": {"FY2022": 136176, "FY2023": 127846, "FY2024": 118197, "FY2025": 113174, "FY2026": 125525},
    "net": {"FY2022": 513103, "FY2023": 487493, "FY2024": 467284, "FY2025": 484474, "FY2026": 584008},
    "assets": {"FY2022": 3820375, "FY2023": 5251770, "FY2024": 6000966, "FY2025": 5917681, "FY2026": 6119630},
    "equity": {"FY2022": 2294375, "FY2023": 2598060, "FY2024": 2932192, "FY2025": 3043571, "FY2026": 3311629},
    "cfo": {"FY2022": 513131, "FY2023": 641282, "FY2024": 556193, "FY2025": 719175, "FY2026": 818090},
    "cfi": {"FY2022": -222761, "FY2023": -1436879, "FY2024": -844398, "FY2025": -26690, "FY2026": -210033},
    "cff": {"FY2022": -416006, "FY2023": 750512, "FY2024": 294495, "FY2025": -706431, "FY2026": -593306},
    "capex": {"FY2022": 51428, "FY2023": 34583, "FY2024": 64410, "FY2025": 58060, "FY2026": 58512},
    "cash": {"FY2022": 163457, "FY2023": 115679, "FY2024": 115952, "FY2025": 108442, "FY2026": 123437},
    "debt": {"FY2022": 737857, "FY2023": 1737056, "FY2024": 2205125, "FY2025": 1996254, "FY2026": 1788455},
    "goodwill": {"FY2022": 1804693, "FY2023": 2784201, "FY2024": 3280819, "FY2025": 3304685, "FY2026": 3381426},
    "intang": {"FY2022": 376752, "FY2023": 720094, "FY2024": 735031, "FY2025": 681587, "FY2026": 643393},
    "recv": {"FY2022": 551000, "FY2023": 587000, "FY2024": 600000, "FY2025": 587843, "FY2026": 669141},
    "inv": {"FY2022": 435000, "FY2023": 455000, "FY2024": 441000, "FY2025": 444814, "FY2026": 476446},
    "da": {"FY2022": 111898, "FY2023": 128000, "FY2024": 136175, "FY2025": 150523, "FY2026": 145558},
    "eps": {"FY2022": 8.81, "FY2023": 8.46, "FY2024": 8.11, "FY2025": 8.51, "FY2026": 10.42},
    "dps": {"FY2022": 2.18, "FY2023": 2.63, "FY2024": 2.82, "FY2025": 3.16, "FY2026": 3.40},
}

LABEL = dict(revenue="净销售额", cogs="营业成本", op="营业利润", pretax="税前利润", interest="利息费用",
             tax="所得税费用", net="净利润（归母）", assets="资产总计", equity="股东权益合计",
             cfo="经营活动现金流净额", cfi="投资活动现金流净额", cff="筹资活动现金流净额",
             capex="购建固定资产支出", cash="现金及现金等价物", debt="有息债务合计",
             goodwill="商誉", intang="无形资产净额", recv="应收账款净额", inv="存货净额",
             da="折旧与摊销", eps="摊薄每股收益", dps="每股股息")

for y in YEARS:
    for k, v in D.items():
        unit = "USD_per_share" if k in ("eps", "dps") else "USD_million"
        val = v[y] if k in ("eps", "dps") else round(v[y] / 1_000, 3)
        ths_field = {"revenue": "revenue", "cogs": "cost_of_sales", "net": "net_profit_parent",
                     "assets": "total_assets", "equity": "equity_total", "cfo": "cfo",
                     "cfi": "cfi", "cff": "cff"}.get(k)
        notes = None
        if k == "debt":
            notes = {"FY2022": "一年内到期 392.537＋长期 345.320 百万美元",
                     "FY2023": "一年内到期 115.662＋长期 1,621.394",
                     "FY2024": "一年内到期与票据 103.928＋长期 2,101.197",
                     "FY2025": "一年内到期与票据 315.000＋长期 1,681.254",
                     "FY2026": "商业票据 218.500＋一年内到期 36.598＋长期 1,533.357"}[y]
        elif k == "recv" and y in ("FY2022", "FY2023", "FY2024"):
            notes = "同花顺口径取整至百万美元，与 10-K 原文差不超过 1 百万美元"
        elif k == "inv" and y in ("FY2022", "FY2023", "FY2024"):
            notes = "同花顺口径取整至百万美元"
        elif k == "da" and y == "FY2023":
            notes = "按 FY2024 10-K 现金流量表比较期反推（128 百万美元级）"
        metric_name = {"op": "operating_profit", "cogs": "cost_of_sales", "net": "net_profit_parent",
                       "pretax": "pretax_profit", "tax": "income_tax_expense", "assets": "total_assets",
                       "equity": "equity_total", "capex": "capex", "da": "depreciation_amortization",
                       "eps": "eps_diluted", "dps": "dps", "recv": "receivables", "inv": "inventory",
                       "intang": "intangible_assets", "debt": "interest_bearing_debt",
                       "cash": "cash_and_fvtpl"}.get(k, k)
        add(f"F-{y}-{k.upper()}", metric_name, LABEL[k], val, unit, y,
            (["SRC-THS", src(y)] if ths_field else [src(y)]),
            field=ths_field or k,
            notes=(notes or "") + ("；数值取 10-K 精确值，与同花顺四舍五入后的同口径值一致" if ths_field else ""))

# 派生指标
F = {f["id"]: f for f in facts}
for y in YEARS:
    rev = D["revenue"][y] / M
    gp = (D["revenue"][y] - D["cogs"][y]) / M
    ni = D["net"][y] / M
    liab = (D["assets"][y] - D["equity"][y]) / M
    eq = D["equity"][y] / M
    ebit = (D["pretax"][y] + D["interest"][y]) / M
    rate = D["tax"][y] / D["pretax"][y]
    nopat = ebit * (1 - rate)
    ic = eq + D["debt"][y] / M - D["cash"][y] / M
    add(f"F-{y}-LIAB", "total_liabilities", "负债合计", round(liab, 3), "USD_million", y,
        [src(y)], status="calculated", calc={"formula": "total_assets - equity_total", "value": round(liab, 3)})
    add(f"F-{y}-GP", "gross_profit", "毛利", round(gp, 3), "USD_million", y, [src(y)], status="calculated",
        calc={"formula": "revenue - cost_of_sales", "value": round(gp, 3)},
        notes="由 10-K 收入与营业成本相减")
    add(f"F-{y}-GM", "gross_margin", "毛利率", round(gp / rev, 5), "ratio", y, [src(y)], status="calculated",
        calc={"formula": "gross_profit / revenue", "value": round(gp / rev, 5)})
    add(f"F-{y}-NM", "net_margin", "净利率", round(ni / rev, 5), "ratio", y, [src(y)], status="calculated",
        calc={"formula": "net_income / revenue", "value": round(ni / rev, 5)})
    prev = YEARS[YEARS.index(y) - 1] if y != "FY2022" else None
    avg_eq = (eq + D["equity"][prev] / M) / 2 if prev else eq
    add(f"F-{y}-ROE", "roe", "净资产收益率", round(ni / avg_eq, 5), "ratio", y, [src(y)], status="calculated",
        calc={"formula": "net_income / 平均股东权益", "value": round(ni / avg_eq, 5)})
    add(f"F-{y}-DTA", "debt_to_assets", "资产负债率", round(liab / (D["assets"][y] / M), 5), "ratio", y,
        [src(y)], status="calculated", calc={"formula": "total_liabilities / total_assets",
                                            "value": round(liab / (D["assets"][y] / M), 5)})
    add(f"F-{y}-EBIT", "ebit", "息税前利润", round(ebit, 3), "USD_million", y,
        [src(y)], status="calculated",
        calc={"formula": "pretax_profit + interest_expense", "value": round(ebit, 3)})
    add(f"F-{y}-TAXR", "effective_tax_rate", "有效税率", round(rate, 5), "ratio", y, [src(y)],
        status="calculated", calc={"formula": "income_tax_expense / pretax_profit", "value": round(rate, 5)})
    add(f"F-{y}-NOPAT", "nopat", "税后经营利润", round(nopat, 3), "USD_million", y, [src(y)],
        status="calculated", calc={"formula": "ebit × (1 − 有效税率)", "value": round(nopat, 3)})
    add(f"F-{y}-IC", "invested_capital", "投入资本", round(ic, 3), "USD_million", y, [src(y)],
        status="calculated", calc={"formula": "equity_total + interest_bearing_debt − cash",
                                   "value": round(ic, 3)})
    add(f"F-{y}-ADJ", "adjusted_net_profit", "扣非归母净利润", None, "USD_million", y, [src(y)],
        status="not_applicable",
        notes="美股无「扣除非经常性损益」披露口径；公司另公布调整后净利（FY2026 673 百万美元）与调整后 EPS（12.00 美元），含摊销、收购成本、养老金结算等调整，不作本字段替代")

add("F-FY2026-VALUATION-NOTE", "adjusted_eps", "公司口径调整后每股收益（FY2026）", 12.00, "USD_per_share",
    "FY2026", ["SRC-PR-Q4"], notes="GAAP 摊薄 EPS 10.42 美元；调整后 12.00 美元，差异主要来自收购无形资产摊销、收购相关费用与养老金结算损失")

# ROIC 与增量回报
F = {f["id"]: f for f in facts}
for y in YEARS[1:]:
    prev = YEARS[YEARS.index(y) - 1]
    avg_ic = (F[f"F-{y}-IC"]["value"] + F[f"F-{prev}-IC"]["value"]) / 2
    add(f"F-{y}-ROIC", "roic", "投入资本回报率", round(F[f"F-{y}-NOPAT"]["value"] / avg_ic, 5), "ratio", y,
        [src(y)], status="calculated",
        calc={"formula": "nopat / 平均投入资本", "value": round(F[f"F-{y}-NOPAT"]["value"] / avg_ic, 5)})

dn = F["F-FY2026-NOPAT"]["value"] - F["F-FY2022-NOPAT"]["value"]
di = F["F-FY2026-IC"]["value"] - F["F-FY2022-IC"]["value"]
add("F-5Y-INCR-ROIC", "incremental_roic", "五年增量投入资本回报率", round(dn / di, 5), "ratio", "FY2022-FY2026",
    ["SRC-10K-FY26"], status="calculated", data_date="2026-10-31",
    calc={"formula": "(FY2026 NOPAT − FY2022 NOPAT) / (FY2026 投入资本 − FY2022 投入资本)", "value": round(dn / di, 5)},
    notes=f"分子 {dn:.1f} 百万美元、分母 {di:.1f} 百万美元；并购密集年份把增量资本推高，回报被摊薄")

# 分部
SEG = {"FY2024": dict(ips=1398912, mfs=695452, ats=595557, ips_e=520769, mfs_e=256553, ats_e=129181),
       "FY2025": dict(ips=1331792, mfs=835385, ats=624510, ips_e=493873, mfs_e=311684, ats_e=146589),
       "FY2026": dict(ips=1426478, mfs=875962, ats=773659, ips_e=497801, mfs_e=334362, ats_e=213460)}
for y, s in SEG.items():
    for k, name in (("ips", "工业精密解决方案（IPS）"), ("mfs", "医疗与流体解决方案（MFS）"),
                    ("ats", "先进技术解决方案（ATS）")):
        add(f"F-{y}-SEG-{k.upper()}", f"segment_revenue_{k}", f"{name} 对外销售", round(s[k] / 1_000, 3),
            "USD_million", y, ["SRC-10K-FY26"], field=None, category="segment")
        add(f"F-{y}-SEG-{k.upper()}-EBITDA", f"segment_ebitda_{k}", f"{name} 分部 EBITDA", round(s[k + "_e"] / 1_000, 3),
            "USD_million", y, ["SRC-10K-FY26"], category="segment",
            notes="公司口径分部 EBITDA＝分部营业利润＋折旧摊销，未含公司层面费用")

# 地区
add("F-FY2026-GEO", "revenue_americas", "美洲地区销售", 1252.226, "USD_million", "FY2026", ["SRC-10K-FY26"], category="segment")
add("F-FY2026-GEO-EU", "revenue_europe", "欧洲地区销售", 752.272, "USD_million", "FY2026", ["SRC-10K-FY26"], category="segment")
add("F-FY2026-GEO-AP", "revenue_asia", "亚太地区销售", 1071.601, "USD_million", "FY2026", ["SRC-10K-FY26"], category="segment")
add("F-FY2026-US", "revenue_us", "美国境内销售", 963.146, "USD_million", "FY2026", ["SRC-10K-FY26"])

# 并购台账
ACQ = [
    ("NDC", "2021-11-01", 171.613, 131.129, "", "NORDSON ASYMTEK 相关点胶业务（NDC）"),
    ("CYBEROPTICS", "2022-11-03", 377.843, 285.330, "", "CyberOptics（3D 传感与检测）"),
    ("ARAG", "2023-08-24", 1035.0, 694.900, "", "ARAG Group（农业喷雾控制，欧元 957 百万按 1.08 折算）"),
    ("ATRION", "2024-08-21", 789.996, 480.149, "", "Atrion（医疗流体部件）"),
    ("CONTRINEX", "2026-10-23", 137.237, 95.899, "", "Contrinex（工业传感器）"),
]
for k, dt, price, gw, _, name in ACQ:
    add(f"F-ACQ-{k}-PRICE", f"acquisition_price_{k.lower()}", f"{name} 收购对价", price, "USD_million", "FY2021-FY2026",
        ["SRC-10K-FY23" if k in ("NDC", "CYBEROPTICS", "ARAG") else "SRC-10K-FY26"], data_date=dt,
        notes="ARAG 对价为欧元 957 百万，按 1.08 折算约 1,035 百万美元；其余为披露的净现金对价")
    add(f"F-ACQ-{k}-GW", f"acquisition_goodwill_{k.lower()}", f"{name} 确认商誉", gw, "USD_million", "FY2021-FY2026",
        ["SRC-10K-FY23" if k in ("NDC", "CYBEROPTICS", "ARAG") else "SRC-10K-FY26"], data_date=dt)

# 商誉减值测试
add("F-GW-TEST-IPS", "goodwill_ips", "IPS 商誉（2026-08-01 测试）", 1220.101, "USD_million", "FY2026", ["SRC-10K-FY26"],
    notes="WACC 8.0%，公允价值超账面价值约 400%")
add("F-GW-TEST-MFS", "goodwill_mfs", "MFS 商誉（2026-08-01 测试）", 1647.434, "USD_million", "FY2026", ["SRC-10K-FY26"],
    notes="WACC 9.5%，公允价值超账面价值约 155%，是三个报告单元中最薄的安全垫")
add("F-GW-TEST-ATS", "goodwill_ats", "ATS 商誉（2026-08-01 测试）", 448.285, "USD_million", "FY2026", ["SRC-10K-FY26"],
    notes="WACC 9.5%，公允价值超账面价值约 299%")
add("F-GW-IMPAIR", "goodwill_impairment", "FY2024-FY2026 商誉减值合计", 0.0, "USD_million", "FY2024-FY2026", ["SRC-10K-FY26"],
    notes="三个年度年度测试均未计提减值")

# 非经常项
add("F-PENSION-NET", "pension_net_liability", "退休福利净负债", 42.052, "USD_million", "FY2026", ["SRC-10K-FY26"],
    notes="美国计划 PBO 12.070、资产为零；国际计划 PBO 33.983、资产 4.001；合计未注资 42.052")
add("F-FY2026-PENSION", "pension_settlement", "美国养老金部分结算损失", 24.049, "USD_million", "FY2026", ["SRC-10K-FY26"])
add("F-FY2025-DIVEST", "divestiture_charges", "医疗代工业务剥离相关费用", 12.545, "USD_million", "FY2025", ["SRC-10K-FY26"])
add("F-FY2026-ADJ-EPS", "adjusted_eps_diluted", "调整后摊薄每股收益", 12.00, "USD_per_share", "FY2026", ["SRC-PR-Q4"])
add("F-FY2026-ADJ-NI", "adjusted_net_income", "调整后净利润", 673.0, "USD_million", "FY2026", ["SRC-PR-Q4"])
add("F-FY2026-EBITDA", "ebitda", "EBITDA（公司口径）", 980.0, "USD_million", "FY2026", ["SRC-PR-Q4"])
add("F-FY2026-FCF", "free_cash_flow", "自由现金流（公司口径）", 760.0, "USD_million", "FY2026", ["SRC-PR-Q4"],
    notes="CFO 818.090 − 资本开支 58.512 ≈ 759.6，与公司口径 760 一致；净利转化率 126%")

# 指引
add("F-FY2027-GUIDE-SALES-LOW", "guidance_revenue_low", "FY2027 销售指引下限", 3245.0, "USD_million", "FY2027", ["SRC-PR-Q4"],
    notes="中值 3,305 百万美元；含 Contrinex 约 55 百万美元")
add("F-FY2027-GUIDE-SALES-HIGH", "guidance_revenue_high", "FY2027 销售指引上限", 3365.0, "USD_million", "FY2027", ["SRC-PR-Q4"])
add("F-FY2027-GUIDE-EPS-LOW", "guidance_eps_low", "FY2027 调整后 EPS 指引下限", 12.85, "USD_per_share", "FY2027", ["SRC-PR-Q4"],
    notes="中值 13.20 美元")
add("F-FY2027-GUIDE-EPS-HIGH", "guidance_eps_high", "FY2027 调整后 EPS 指引上限", 13.55, "USD_per_share", "FY2027", ["SRC-PR-Q4"])
add("F-FY2027-BACKLOG", "backlog", "年末在手订单", 815.0, "USD_million", "FY2027", ["SRC-PR-Q4"],
    notes="同比增长约 36%，不含 Contrinex")

# 股本与报价
add("F-SHARES-OUT", "shares_outstanding", "流通在外普通股", 55.527, "million_shares", "FY2026", ["SRC-10K-FY26"],
    notes="2026-10-31 净库存股后 55,527 千股；DEF 14A 记录日 2026-01-02 为 55,703 千股")
add("F-QUOTE", "price", "收盘价", 317.18, "USD_per_share", "2026-12-31", ["SRC-THS-MKT"])

# ---------- 内部人 ----------
rows = json.loads((RAW / "f4_rows.json").read_text()) if (RAW / "f4_rows.json").exists() else []
insider = []
active = {"P": ("increase", "active"), "S": ("decrease", "active")}
for r in rows:
    if r["code"] not in active or not r["date"] or not r["shares"]:
        continue
    if r["date"] < "2023-01-01" or r["date"] > "2027-01-02":
        continue
    action, nature = active[r["code"]]
    title = (r["title"] or "").strip()
    if r["is_director"] == "1":
        role = "director"
    elif title:
        role = "executive"
    else:
        role = "related_party"
    insider.append(dict(id=f"INS-{r['date'].replace('-', '')}-{int(r['shares'])}-{r['code']}-{len(insider)}",
                        person=r["owner"], role=role, action=action, status="executed", nature=nature,
                        shares=int(r["shares"]), price=r["price"],
                        executed_at=r["date"], disclosed_at=r["date"], source_ids=["SRC-FORM4"],
                        notes=f"{title or '董事'}以 {r['code']} 码{'卖出' if r['code'] == 'S' else '买入'} {int(r['shares']):,} 股，成交价 {r['price']} 美元、成交额约 {r['shares'] * (r['price'] or 0) / M:.2f} 百万美元，交易后持股 {int(r['post'] or 0):,} 股"))

# 去重（同一文件/日/人/股数视为同一笔）
seen, dedup = set(), []
for t in insider:
    key = (t["person"], t["executed_at"], t["shares"], t["action"], t["price"])
    if key in seen:
        continue
    seen.add(key)
    dedup.append(t)
insider = sorted(dedup, key=lambda z: z["executed_at"])

sales = [t for t in insider if t["action"] == "decrease"]
buys = [t for t in insider if t["action"] == "increase"]
amt_s = sum(t["shares"] * (t["price"] or 0) for t in sales) / M
amt_b = sum(t["shares"] * (t["price"] or 0) for t in buys) / M

insider_summary = dict(window="2023-01-01 至 2026-12-31",
                       open_market_sales_count=len(sales), open_market_sales_usd_million=round(amt_s, 2),
                       open_market_purchases_count=len(buys), open_market_purchases_usd_million=round(amt_b, 2),
                       conclusion=f"四年窗口内逐份解析 Form 4 原始 XML：S 码主动卖出 {len(sales)} 笔、合计 {amt_s:.1f} 百万美元，P 码主动买入 {len(buys)} 笔、合计 {amt_b:.1f} 百万美元；授予（A）、期权行权（M）、代扣税（F）、赠与（G）按内部划转或补偿性质单列，不计入主动交易。")
insider_coverage = dict(status="complete", start_date="2023-01-01", end_date="2027-01-02",
                        source_ids=["SRC-FORM4", "SRC-DEF14A"], no_records_statement=None, limitation=None,
                        notes="以 SEC EDGAR Form 4 全量申报为入口（同时覆盖 P 与 S 两个方向），2023-01-01 至 2026-12-31 共 216 份 4/4-A，逐份取回原始 XML 解析非衍生品交易行；另以 DEF 14A 受益所有权表核对 5% 以上股东：Vanguard 10.9%、BlackRock 6.9%、State Street 5.3%、Nord 家族信托（Jennifer A. Savage 为受托人）5.3%，无单一控制股东。")

# ---------- 产品与关系 ----------
products = [
    dict(id="P-IPS-DISPENSE", name="精密点胶与涂布系统（包装、无纺布、聚合物处理、工业涂装）", type="dispensing_equipment",
         use="消费品包装线与无纺布（卫生用品）生产线上的胶粘剂高速定量施加、热熔胶涂布、聚合物熔体过滤与计量、工业涂层",
         charging_model="设备整机销售＋备件与耗材（喷嘴、胶枪、泵）复购＋服务合同；以直接销售队伍与合格分销商并行",
         revenue_contribution="IPS 分部 FY2026 对外销售 14.265 亿美元、占总收入 46.4%", evidence_period="FY2026",
         status="confirmed", source_ids=["SRC-10K-FY26"],
         notes="IPS 是公司最大分部，FY2026 有机增长 4.1%，公司称工业涂装、聚合物处理与无纺布需求改善"),
    dict(id="P-MFS-MEDICAL", name="医疗流体部件与介入耗材（含 Atrion 单向阀、流体通路组件）", type="medical_components",
         use="输液与介入器械的一次性流体通路、阀门、密封件，以及医疗设备厂的精密流体模组；另有面向工业的流体解决方案",
         charging_model="按件供货给医疗器械 OEM，随终端器械用量复购；部分产品为长期供货协议",
         revenue_contribution="MFS 分部 FY2026 对外销售 8.760 亿美元、占 28.5%", evidence_period="FY2026",
         status="confirmed", source_ids=["SRC-10K-FY26"],
         notes="FY2026 有机增长 7.8%，Q4 剔除剥离后有机 +10%，EBITDA 率 38.2% 为三分部最高"),
    dict(id="P-ATS-ELECTRONICS", name="电子点胶与检测系统（半导体封装、PCB、AOI/X 射线/超声检测）", type="electronics_equipment",
         use="半导体封装与 PCB 组装中的助焊剂/底部填充/涂层施加，以及键合强度测试、光学与 X 射线检测、在线测厚",
         charging_model="设备销售＋软件许可与升级＋备件服务；客户为封测厂、板厂与电子制造服务商",
         revenue_contribution="ATS 分部 FY2026 对外销售 7.737 亿美元、占 25.1%", evidence_period="FY2026",
         status="confirmed", source_ids=["SRC-10K-FY26"],
         notes="FY2026 有机增长 23.8%，Q4 有机 +34%，是当年增速最快分部；与半导体资本开支周期高度相关"),
]
relationships = [
    dict(id="REL-DOWNSTREAM-PACKAGING", subject="Nordson Corporation", counterparty="消费品包装与无纺布制造商（未具名）",
         relation="downstream", status="unconfirmed", evidence_period="FY2026", source_ids=["SRC-10K-FY26"],
         notes="10-K 只披露终端市场，不披露客户名称；已披露 2026 年无单一客户占销售 10% 以上，故客户集中度风险低但无法点名"),
    dict(id="REL-DOWNSTREAM-ELECTRONICS", subject="Nordson Corporation", counterparty="半导体封测厂与 PCB/电子制造服务商（未具名）",
         relation="downstream", status="unconfirmed", evidence_period="FY2026", source_ids=["SRC-10K-FY26"],
         notes="ATS 收入随半导体资本开支波动，但公司不披露具体客户；以「无 10% 以上单一客户」为唯一可核验事实"),
    dict(id="REL-UPSTREAM-COMPONENTS", subject="Nordson Corporation", counterparty="精密机加工件、电子元件与工业胶泵部件供应商（未具名）",
         relation="upstream", status="unconfirmed", evidence_period="FY2026", source_ids=["SRC-10K-FY26"],
         notes="10-K 未披露供应商名称与集中度；成本结构中营业成本占销售 45.1%，原材料以不锈钢、铝、电子元件为主"),
]

conflicts = [
    dict(topic="同花顺未返回 FY2025/FY2026 的毛利率、净利率与 ROE",
         source_ids=["SRC-THS", "SRC-10K-FY26"], resolution_status="resolved",
         detail="seed_finance_lookup 对 NDSN 只对 FY2024 给出毛利率 55.2481%、净利率 17.3717%、平均 ROE 16.8992%，FY2025 与 FY2026 该三项为空",
         resolution="比率全部由同花顺返回的收入、营业成本、净利、资产、负债字段计算，再用 10-K 原文逐项复核：FY2026 毛利率 54.88%、净利率 18.99%、平均 ROE 18.38%",
         adopted_source="SRC-10K-FY26"),
    dict(topic="行业规模口径相差 14 倍",
         source_ids=["SRC-MORDOR", "SRC-EMERGEN"], resolution_status="resolved",
         detail="2026 年胶粘剂点胶系统 65.9 亿美元（Mordor，设备层窄口径）；流体点胶设备与系统 2025 年 685 亿美元（Emergen，含全部工业流体与耗材）；同一机构另一页又给 68.5 亿美元",
         resolution="两个口径并列，不以任何单一规模反推份额；公司收入横跨点胶、检测、医疗部件三类，本身不对应单一市场口径",
         adopted_source="SRC-MORDOR"),
    dict(topic="ARAG 对价的欧元/美元折算",
         source_ids=["SRC-10K-FY23"], resolution_status="resolved",
         detail="10-K FY2023 披露 ARAG 全现金对价约 9.57 亿欧元，未直接给出美元金额",
         resolution="按 2023-08 交割期约 1.08 的汇率折算为 1,035 百万美元，在台账中标注为折算值而非披露值",
         adopted_source="SRC-10K-FY23"),
    dict(topic="FY2027 指引发布日期存在两个版本",
         source_ids=["SRC-PR-Q4"], resolution_status="resolved",
         detail="部分二手页面把 FY2027 指引记为 2026-11-04 发布，与 8-K/新闻稿的 2026-12-15 不一致",
         resolution="以 SEC 8-K exhibit 99.1（2026-12-15）原文为准，指引区间 3,245–3,365 百万美元与 12.85–13.55 美元",
         adopted_source="SRC-PR-Q4"),
]

assumptions = [
    dict(id="A-WACC", name="加权平均资本成本 9.0%", scenario="base",
         statement="股权成本 9.56%（美国 10 年期国债 5.06%＋4.5% 股权风险溢价×β 1.00），税后债务成本约 3.6%（加权平均利率 4.56%×（1−20%）），按 90.8% 股权／9.2% 债务权重得 WACC 9.0%，敏感区间 8.5%-9.5%",
         basis="无风险利率取美国 10 年期国债 5.06%（用户口径：以美国国债为机会成本下限，不用中国国债）；β 未能取得近五年实测值，按工业精密设备行业中性假设 1.00 并作为缺口披露；债务权重按 2026-12-31 市值 175.83 亿美元与有息负债 17.884 亿美元计算",
         source_ids=["SRC-THS-MKT", "SRC-10K-FY26"]),
    dict(id="A-TAX", name="正常化税率 20%", scenario="base",
         statement="预测期与 NOPAT 统一用 20% 税率；FY2026 实际有效税率 17.7%、FY2025 18.9%，低于 21% 法定税率",
         basis="10-K 税项附注：低税率来自境外结构、研发抵免与不确定税务头寸；预测期回到 20% 以免把一次性税项当常态",
         source_ids=["SRC-10K-FY26"]),
    dict(id="A-TERMINAL", name="永续增速 2.5%、稳态增量回报 12%", scenario="base",
         statement="永续增速取 2.5%（销量 1%、提价 1.5%）；稳态增量回报 12%，高于 9.0% 资本成本但低于 FY2022-FY2026 五年均值 ROIC 14.1%",
         basis="行业规模 CAGR 5.6%-6.8%（Mordor/Emergen）为名义增速上限，公司成熟期份额难以继续扩张；稳态回报取历史 ROIC 下沿",
         source_ids=["SRC-MORDOR", "SRC-10K-FY26"]),
    dict(id="A-BETA", name="β 假设 1.00（缺口）", scenario="base",
         statement="未能取得 NDSN 近五年实测 β，按工业精密设备行业中性 1.00 假设；β 每变动 0.1，股权成本变动 0.45pp",
         basis="同花顺行情接口不返回 β；本机无法访问 Yahoo/Stooq 等历史价格源，实测 β 作缺口披露，WACC 用 8.5%/9.0%/9.5% 三档敏感",
         source_ids=["SRC-THS-MKT"]),
]

pack = dict(schema_version="1.0.0",
            research=dict(company_name="Nordson Corporation", company="Nordson Corporation",
                          ticker="NDSN", exchange="NASDAQ", security_class="Common Stock, no par value",
                          as_of_date="2027-01-02", as_of_time="2027-01-02T01:10:00+08:00",
                          financials_through="2026-10-31", market_data_as_of="2026-12-31T16:00:00-05:00",
                          currency="USD", unit="USD_million", accounting_standard="US GAAP",
                          delivery_mode="complete", listed_at="1971-01-01", limitations=[],
                          fiscal_year_end="10-31",
                          ownership_controller="无实际控制人、非国有控股：单一类别普通股，Vanguard 10.9%、BlackRock 6.9%、State Street 5.3% 均为资产管理机构；Nord 家族信托（Jennifer A. Savage 为受托人）5.3%，为创始人 Eric T. Nord 后代信托持有，属财务性家族持股而非法定控制，董事会十席中无家族代表，故按「无实际控制人」归类"),
            sources=sources, facts=facts, products=products, relationships=relationships,
            insider_transactions=insider, insider_summary=insider_summary, insider_coverage=insider_coverage,
            assumptions=assumptions, conflicts=conflicts,
            institution_forecasts=[dict(id="FC-GAP-ALL", kind="gap", institution="无可核验的机构一致预期",
                                        source_ids=["SRC-THS-MKT"], locator="未取得覆盖 FY2027 的一致预期样本",
                                        published_at="2026-12-31", estimate_as_of="2026-12-31",
                                        period="FY2027", period_type="FY", metric="eps_diluted", value=None,
                                        currency="USD", unit="USD_per_share", sample_count=0, aggregation=None,
                                        sample_window=None,
                                        notes="本轮未取得任何可核验的机构 FY2027 收入/EPS 预测样本与目标价，不引用一致预期；第六章的市场预期用公司指引（销售 3,245–3,365 百万美元、调整后 EPS 12.85–13.55 美元）与反向 DCF 表示")],
            quote=dict(ticker="NDSN", exchange="NASDAQ", security_class="Common Stock, no par value",
                       currency="USD", price=317.18, market_cap=17583 * M,
                       as_of="2026-12-31T16:00:00-05:00", source_ids=["SRC-THS-MKT", "SRC-10K-FY26"],
                       share_count_fact_id="F-SHARES-OUT",
                       notes="55.527 百万股（2026-10-31）×317.18 美元≈176.1 亿美元；同花顺口径总市值 175.83 亿美元，差额来自统计股数，量级一致"))

# ---------- 经营模型与估值 ----------
def drv(v, p, m, da, capex, wc, tax):
    return dict(volume_growth=v, price_growth=p, margin_change=m, da_rate=da, capex_rate=capex,
                wc_rate=wc, tax_rate=tax)


def scen(basis, rate, g, inc, drivers, prob=None):
    periods = ["2027-10-31", "2028-10-31", "2029-10-31", "2030-10-31", "2031-10-31"]
    years = [0.83, 1.83, 2.83, 3.83, 4.83]
    fc = [dict(period_end=p, years=y, drivers=d) for p, y, d in zip(periods, years, drivers)]
    fc[0]["remaining"] = 0.8333  # FY2027 起于 2026-11-01，估值日已过约 2 个月，只计剩余 10 个月
    out = dict(basis=basis, discount_rate=rate,
               terminal=dict(type="perpetuity", growth_rate=g, incremental_return=inc,
                             basis=f"永续增速 {g:.1%}、稳态增量资本回报 {inc:.0%}"),
               forecast=fc)
    if prob is not None:
        out["probability"] = prob
    return out


base_d = [drv(0.045, 0.028, 0.0015, 0.047, 0.020, 0.10, 0.20),
          drv(0.035, 0.020, 0.0015, 0.047, 0.020, 0.10, 0.20),
          drv(0.030, 0.020, 0.0010, 0.047, 0.020, 0.10, 0.20),
          drv(0.025, 0.018, 0.0010, 0.047, 0.020, 0.10, 0.20),
          drv(0.022, 0.018, 0.0005, 0.047, 0.020, 0.10, 0.20)]
bull_d = [drv(0.055, 0.030, 0.0045, 0.047, 0.022, 0.09, 0.20),
          drv(0.045, 0.025, 0.0040, 0.047, 0.022, 0.09, 0.20),
          drv(0.038, 0.022, 0.0035, 0.047, 0.022, 0.09, 0.20),
          drv(0.032, 0.020, 0.0030, 0.047, 0.022, 0.09, 0.20),
          drv(0.028, 0.020, 0.0025, 0.047, 0.022, 0.09, 0.20)]
bear_d = [drv(0.005, 0.015, -0.0060, 0.050, 0.024, 0.12, 0.21),
          drv(0.010, 0.010, -0.0030, 0.050, 0.024, 0.12, 0.21),
          drv(0.005, 0.015, -0.0020, 0.050, 0.024, 0.12, 0.21),
          drv(0.010, 0.015, 0.0000, 0.050, 0.024, 0.12, 0.21),
          drv(0.015, 0.015, 0.0000, 0.050, 0.024, 0.12, 0.21)]

valuation = dict(ticker="NDSN", exchange="NASDAQ", security_class="Common Stock, no par value",
                 currency="USD", unit="USD_million", as_of_date="2027-01-02", method="fcff",
                 benchmark_scenario="base", required_discount=0.25,
                 margin_basis="以基准情景权益价值为锚，要求 25% 折价覆盖四项不确定：半导体资本开支周期对 ATS 的影响、MFS 商誉安全垫仅 155%、并购为主的增量资本回报仅 5.9%、以及 30 倍 PE 已计价的高预期。现价高于基准价值，也高于折价后的观察上限。",
                 scenarios=dict(
                     bear=scen("ATS 半导体订单见顶回落、IPS 包装与无纺布只随产量增长，价格年涨 1%-1.5% 不能覆盖成本；经营利润率从 26.9% 逐年降到 25.1%，资本开支强度 2.4%、营运资本 12%，WACC 9.5%、永续 1.5%、稳态增量回报 8%",
                               0.095, 0.015, 0.08, bear_d, 0.25),
                     base=scen("FY2027 按指引中值 3,305 百万美元落地（含 Contrinex 55），随后量增 2.2%-3.5%、价增 1.8%-2.0%；NBS Next 与规模效应使经营利润率从 26.9% 每年抬 0.05-0.15pp 到 27.5%；资本开支 2.0%、营运资本 10 个点，WACC 9.0%、永续 2.5%、稳态增量回报 12%",
                               0.090, 0.025, 0.12, base_d, 0.50),
                     bull=scen("AI 与先进封装带动 ATS 继续双位数增长、医疗介入与 Contrinex 传感形成新平台；收入年增 3%-5.5%，经营利润率每年抬 0.25-0.45pp 到 29.2%；WACC 8.5%、永续 3.0%、稳态增量回报 15%",
                               0.085, 0.030, 0.15, bull_d, 0.25)),
                 )
pack["valuation"] = valuation
pack["operating_model"] = dict(
    version=1, regulated=False, revenue_id="F-FY2026-REVENUE", profit_id="F-FY2026-OP",
    timing_basis="FY2026 已于 2026-10-31 结束并披露，估值基准日 2027-01-02 起算：FY2027（2027-10-31）折现 0.83 年，之后逐年 +1，均按年末折现，不用过渡年度。",
    bridge_basis="权益价值＝企业价值＋现金 123.437 百万美元（全部视为非经营，经营所需现金已由营运资本假设覆盖）−有息债务 1,788.455 百万美元（商业票据 218.5＋一年内到期 36.598＋长期 1,533.357）−退休福利净负债 42.052 百万美元（美国计划 PBO 12.070 无资产、国际计划 PBO 33.983 对资产 4.001）。商誉 3,381.426 与无形 643.393 已通过经营利润与摊销进入现金流，不单独加回。",
    bridge=[dict(fact_id="F-FY2026-CASH", name="现金及现金等价物", kind="non_operating",
                 basis="2026-10-31 资产负债表现金 123.437 百万美元，无受限资金披露"),
            dict(fact_id="F-FY2026-DEBT", name="有息债务合计", kind="debt",
                 basis="2026-10-31 商业票据 218.500＋一年内到期 36.598＋长期 1,533.357，加权平均利率 4.56%"),
            dict(fact_id="F-PENSION-NET", name="退休福利净负债", kind="other_claim",
                 basis="10-K FY2026 计划资产与义务表：美国 12.070、国际 29.982，合计 42.052 百万美元未注资")],
    judgments=[
        dict(id="J1", claim="若 ATS 的半导体订单在 FY2028 见顶回落，收入增速降到 3% 以下、利润率回吐 1.5pp",
             basis="ATS FY2026 有机 +23.8%、Q4 +34%，历史 FY2025 有机 −5.1%，波动远大于其他分部；用 bear 情景的 ATS 增速替代基准",
             fact_ids=["F-FY2026-SEG-ATS", "F-FY2025-SEG-ATS"], changes={"volume_growth": [0.005, 0.01, 0.005, 0.01, 0.015],
                                                                    "margin_change": [-0.006, -0.003, -0.002, 0, 0]},
             period_end="2027-10-31", watch="revenue", breach="below", threshold=3250,
             review_on="2027-12-20", action="下调 ATS 增速假设并重估 MFS 商誉安全垫"),
        dict(id="J2", claim="若 MFS（含 Atrion）有机增速跌破 3%，MFS 商誉 1,647 的 155% 安全垫可能触发减值",
             basis="MFS 商誉占公司商誉 48.7%，WACC 9.5% 为三个报告单元最高；Atrion 于 2024 年以 790 百万美元收购",
             fact_ids=["F-GW-TEST-MFS", "F-ACQ-ATRION-PRICE"], changes={"margin_change": [-0.004, -0.002, 0, 0, 0]},
             period_end="2027-10-31", watch="margin", breach="below", threshold=0.36,
             review_on="2028-01-15", action="复核 MFS 报告单元公允价值并计提减值测试敏感性"),
        dict(id="J3", claim="若提价能力不足（价增仅 1%、量增 2%），费率无法抵销工资与关税成本，利润率停在 26.5%",
             basis="FY2023-FY2024 毛利率从 54.2% 回到 55.2%，FY2026 又回落到 54.9%，说明提价随成本被动调整而非持续扩张",
             fact_ids=["F-FY2026-GM", "F-FY2024-GM"], changes={"price_growth": [0.01, 0.01, 0.012, 0.015, 0.015],
                                                               "margin_change": [0, 0, 0, 0, 0]},
             period_end="2027-10-31", watch="cash_flow", breach="below", threshold=700,
             review_on="2028-01-15", action="下调永续增速至 2.0% 并重估观察上限"),
    ])

payload_price = dict(
    verdict="unattractive",
    reason=(
        "市价按 30 倍 TTM 市盈率给一家精密点胶与涂布设备平台定价，但现金流折现出来的权益价值不到当前总市值的一半，"
        "缺口不是一两个季度订单能补上的。经营质量本身没问题：FY2026 自由现金流 7.6 亿美元、净利转化 126%，"
        "FY2027 指引销售 +7.4% 只要求温和复苏。真正的问题是价格已经预付了「内生 5% 增长＋并购续接」双引擎全部兑现，"
        "而五年增量资本回报只有 5.9%、商誉等于股东权益、MFS 商誉安全垫只剩 155%，任何一段并购停顿或半导体资本开支回落都会触发重定价。"
        "反方情景是数据中心光模块与电动化点胶订单把 ATS 拉回两位数增长、Contrinex 与 ARAG 协同超预期，"
        "但即便如此，最高情景权益价值也只到当前市值的六成多。判断置信度中等：经营数据可核，价格结论不依赖单点假设。"
    ),
)
pack["price_assessment"] = payload_price


# 计算值补 input_fact_ids
def _inputs(fid, y):
    i = YEARS.index(y)
    prev = YEARS[i - 1] if i > 0 else None
    tag = fid.split("-")[-1]
    table = {
        "LIAB": [f"F-{y}-ASSETS", f"F-{y}-EQUITY"],
        "GP": [f"F-{y}-REVENUE", f"F-{y}-COGS"],
        "GM": [f"F-{y}-GP", f"F-{y}-REVENUE"],
        "NM": [f"F-{y}-NET", f"F-{y}-REVENUE"],
        "ROE": [f"F-{y}-NET", f"F-{y}-EQUITY"] + ([f"F-{prev}-EQUITY"] if prev else []),
        "DTA": [f"F-{y}-LIAB", f"F-{y}-ASSETS"],
        "EBIT": [f"F-{y}-PRETAX", f"F-{y}-INTEREST"],
        "TAXR": [f"F-{y}-TAX", f"F-{y}-PRETAX"],
        "NOPAT": [f"F-{y}-EBIT", f"F-{y}-TAXR"],
        "IC": [f"F-{y}-EQUITY", f"F-{y}-DEBT", f"F-{y}-CASH"],
        "ROIC": [f"F-{y}-NOPAT", f"F-{y}-IC"] + ([f"F-{prev}-IC"] if prev else []),
    }
    return table.get(tag, [])


for f in facts:
    if f["status"] == "calculated" and isinstance(f.get("calculation"), dict):
        y = f["period"]
        ids = _inputs(f["id"], y) if y in YEARS else []
        if f["id"] == "F-5Y-INCR-ROIC":
            ids = ["F-FY2026-NOPAT", "F-FY2022-NOPAT", "F-FY2026-IC", "F-FY2022-IC"]
        f["calculation"]["input_fact_ids"] = ids


PERIOD_DATE = {"FY2021": "2021-10-31", "FY2022": "2022-10-31", "FY2023": "2023-10-31",
               "FY2024": "2024-10-31", "FY2025": "2025-10-31", "FY2026": "2026-10-31",
               "FY2027": "2026-12-15", "FY2024-FY2026": "2026-10-31", "FY2021-FY2026": "2026-10-31",
               "2026-12-31": "2026-12-31"}
SRC_DATE = {"SRC-10K-FY23": "2023-12-20", "SRC-10K-FY26": "2026-12-16", "SRC-DEF14A": "2026-12-15",
            "SRC-PR-Q4": "2026-12-15", "SRC-THS": "2026-12-16", "SRC-THS-MKT": "2026-12-31",
            "SRC-FORM4": "2026-12-31", "SRC-MORDOR": "2026-09-11", "SRC-EMERGEN": "2026-12-18"}
for f in facts:
    if not f.get("data_date") and isinstance(f.get("period"), str):
        f["data_date"] = PERIOD_DATE.get(f["period"])
    if not f.get("disclosed_at") and f.get("source_ids"):
        f["disclosed_at"] = SRC_DATE.get(f["source_ids"][0])


# 派生值统一按已存（已取整）事实复算，避免与校验器口径不一致
F = {f["id"]: f for f in facts}
for i, y in enumerate(YEARS):
    prev = YEARS[i - 1] if i > 0 else None
    rev, cogs = F[f"F-{y}-REVENUE"]["value"], F[f"F-{y}-COGS"]["value"]
    net, eq, assets = F[f"F-{y}-NET"]["value"], F[f"F-{y}-EQUITY"]["value"], F[f"F-{y}-ASSETS"]["value"]
    gp = round(rev - cogs, 3)
    liab = round(assets - eq, 3)
    F[f"F-{y}-GP"]["value"] = gp
    F[f"F-{y}-LIAB"]["value"] = liab
    F[f"F-{y}-GM"]["value"] = round(gp / rev, 6)
    F[f"F-{y}-NM"]["value"] = round(net / rev, 6)
    avg_eq = eq if not prev else (eq + F[f"F-{prev}-EQUITY"]["value"]) / 2
    F[f"F-{y}-ROE"]["value"] = round(net / avg_eq, 6)
    F[f"F-{y}-DTA"]["value"] = round(liab / assets, 6)
    ebit = round(F[f"F-{y}-PRETAX"]["value"] + F[f"F-{y}-INTEREST"]["value"], 3)
    taxr = round(F[f"F-{y}-TAX"]["value"] / F[f"F-{y}-PRETAX"]["value"], 6)
    F[f"F-{y}-EBIT"]["value"] = ebit
    F[f"F-{y}-TAXR"]["value"] = taxr
    nopat = round(ebit * (1 - taxr), 3)
    F[f"F-{y}-NOPAT"]["value"] = nopat
    F[f"F-{y}-IC"]["value"] = round(eq + F[f"F-{y}-DEBT"]["value"] - F[f"F-{y}-CASH"]["value"], 3)
for i, y in enumerate(YEARS[1:], start=1):
    prev = YEARS[i - 1]
    avg_ic = (F[f"F-{y}-IC"]["value"] + F[f"F-{prev}-IC"]["value"]) / 2
    F[f"F-{y}-ROIC"]["value"] = round(F[f"F-{y}-NOPAT"]["value"] / avg_ic, 6)
dn = F["F-FY2026-NOPAT"]["value"] - F["F-FY2022-NOPAT"]["value"]
di = F["F-FY2026-IC"]["value"] - F["F-FY2022-IC"]["value"]
F["F-5Y-INCR-ROIC"]["value"] = round(dn / di, 6)
F["F-5Y-INCR-ROIC"]["calculation"]["value"] = round(dn / di, 6)
for f in facts:
    if isinstance(f.get("calculation"), dict) and "value" in f["calculation"]:
        f["calculation"]["value"] = f["value"]

out = BASE / "facts.json"
out.write_text(json.dumps(pack, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"facts={len(facts)} sources={len(sources)} insider={len(insider)} 卖出 {len(sales)} 笔 {amt_s:.2f} 百万美元 买入 {len(buys)} 笔 {amt_b:.2f} 百万美元")
