# -*- coding: utf-8 -*-
"""生成北方稀土（600111.SH）事实包 facts.json。

数据来源：
- 2020-2025 年度报告、2026 年三季报（巨潮原文，本地 docs/ 已存）
- 同花顺金融数据接口（行情、五年财务、年末市值）
- 精矿季度价格、增持、2027 行动方案等临时公告
- 2026-12-11 券商首次覆盖报告（机构预测）
"""
import json
import pathlib

OUT = pathlib.Path(__file__).with_name("facts.json")
TICKER = "600111.SH"

SOURCES = [
    {"id": "SRC-FIN-001", "type": "financial_skill", "name": "同花顺金融数据",
     "title": "600111 五年财务数据与主要指标查询", "url": "seed_finance_lookup",
     "queried_at": "2026-12-25T10:00:00+08:00", "published_at": None,
     "period": "FY2021-FY2025; 2026Q3", "locator": "seed_finance_lookup: 600111 财务与指标",
     "coverage": ["revenue", "gross_profit", "net_profit_parent", "adjusted_net_profit",
                  "net_profit_total", "roe", "total_assets", "total_liabilities",
                  "equity_parent", "equity_total", "cash", "trading_assets",
                  "interest_bearing_debt", "pretax_profit", "interest_expense",
                  "income_tax_expense", "cfo", "cfi", "cff", "capex",
                  "depreciation_amortization", "inventory", "accounts_receivable"],
     "notes": "返回营业收入、营业成本、归母/扣非/合并净利、ROE、三张表摘要与现金流量净额；毛利率与资产负债率由原始金额自算。"},
    {"id": "SRC-MKT", "type": "market_data_skill", "name": "同花顺行情",
     "title": "600111 收盘价、总市值、PE/PB", "url": "seed_finance_lookup",
     "queried_at": "2026-12-25T10:05:00+08:00", "published_at": "2026-12-24",
     "period": "2026-12-24", "locator": "seed_finance_lookup: 实时行情",
     "coverage": ["price", "market_cap", "pe_ttm", "pb", "shares_outstanding"],
     "notes": "2026-12-24 收盘 34.73 元、总市值 1,255.51 亿元、PE(TTM) 28.82、PB 4.51、总股本 36.1507 亿股"},
    {"id": "SRC-MKT-HIS", "type": "market_data_skill", "name": "同花顺行情",
     "title": "600111 各年末总市值", "url": "seed_finance_lookup",
     "queried_at": "2026-12-25T10:10:00+08:00", "published_at": "2026-12-24",
     "period": "2020-2026", "locator": "seed_finance_lookup: 市值序列",
     "coverage": ["market_cap"], "notes": "年末总市值（2026 年为 12-24 收盘口径）"},
    {"id": "SRC-AR-2020", "type": "company_filing", "name": "巨潮资讯",
     "title": "北方稀土 2020 年年度报告", "url": "https://static.cninfo.com.cn/finalpage/2021-04-15/1209692774.PDF",
     "queried_at": "2026-12-25T10:20:00+08:00", "published_at": "2021-04-15",
     "period": "FY2020", "locator": "合并资产负债表/利润表/现金流量表",
     "coverage": ["revenue", "gross_profit", "net_profit_parent", "net_profit_total",
                  "total_assets", "total_liabilities", "equity_parent", "equity_total",
                  "cash", "trading_assets", "interest_bearing_debt", "pretax_profit",
                  "interest_expense", "income_tax_expense", "cfo", "cfi", "cff", "capex"],
     "notes": "2020 年报表用于计算 2021 年平均投入资本与五年增量 ROIC 的期初值"},
    {"id": "SRC-AR-2025", "type": "company_filing", "name": "巨潮资讯",
     "title": "北方稀土 2025 年年度报告", "url": "https://static.cninfo.com.cn/finalpage/2026-04-18/1225118607.PDF",
     "queried_at": "2026-12-25T10:20:00+08:00", "published_at": "2026-04-17",
     "period": "FY2025", "locator": "合并报表、分行业分产品、关联交易、股东与董监高持股",
     "coverage": ["revenue", "gross_profit", "net_profit_parent", "adjusted_net_profit",
                  "net_profit_total", "roe", "total_assets", "total_liabilities",
                  "equity_parent", "equity_total", "cash", "trading_assets",
                  "interest_bearing_debt", "pretax_profit", "interest_expense",
                  "income_tax_expense", "cfo", "cfi", "cff", "capex",
                  "depreciation_amortization", "segment_revenue", "related_party_purchase"],
     "notes": "含精矿关联采购 94.17 亿元、董监高持股变动表、前十大股东与质押"},
    {"id": "SRC-Q3-2026", "type": "company_filing", "name": "巨潮资讯",
     "title": "北方稀土 2026 年第三季度报告", "url": "https://static.cninfo.com.cn/finalpage/2026-10-24/AN202610231830838460.PDF",
     "queried_at": "2026-12-25T10:20:00+08:00", "published_at": "2026-10-23",
     "period": "2026Q3", "locator": "合并资产负债表/利润表/现金流量表",
     "coverage": ["revenue", "gross_profit", "net_profit_parent", "adjusted_net_profit",
                  "net_profit_total", "total_assets", "total_liabilities", "equity_parent",
                  "equity_total", "cash", "trading_assets", "interest_bearing_debt",
                  "pretax_profit", "interest_expense", "income_tax_expense", "cfo", "capex",
                  "minority_interest"],
     "notes": "前三季度营收 413.33 亿元、归母 36.46 亿元、CFO 44.55 亿元"},
    {"id": "SRC-ORE-PRICE", "type": "company_filing", "name": "巨潮资讯",
     "title": "北方稀土关于 2026 年第一季度稀土精矿关联交易价格的公告（附历史季度价格）",
     "url": "https://static.cninfo.com.cn/finalpage/2026-01-10/AN202601091816879783.PDF",
     "queried_at": "2026-12-25T10:25:00+08:00", "published_at": "2026-01-09",
     "period": "2024Q1-2026Q1", "locator": "精矿交易价格表",
     "coverage": ["ore_price"], "notes": "不含税、干量、REO=50% 基准价，含 REO 每 1% 调整金额"},
    {"id": "SRC-ORE-PRICE-Q4", "type": "company_filing", "name": "巨潮资讯",
     "title": "北方稀土关于 2026 年第四季度稀土精矿关联交易价格的公告",
     "url": "https://static.cninfo.com.cn/finalpage/2026-10-10/AN202610091830268016.PDF",
     "queried_at": "2026-12-25T10:25:00+08:00", "published_at": "2026-10-09",
     "period": "2026Q4", "locator": "精矿交易价格", "coverage": ["ore_price"],
     "notes": "2026Q4 基准价 38,769 元/吨，环比 +0.53%"},
    {"id": "SRC-INC-2025", "type": "company_filing", "name": "巨潮资讯",
     "title": "北方稀土关于控股股东增持公司股份计划实施完毕暨增持结果的公告",
     "url": "https://static.cninfo.com.cn/finalpage/2025-04-02/AN202504011649919285.PDF",
     "queried_at": "2026-12-25T10:30:00+08:00", "published_at": "2025-04-01",
     "period": "2025-03-17~2025-03-31", "locator": "增持结果",
     "coverage": ["insider_trade"], "insider_directions": ["increase"],
     "notes": "包钢集团增持 43,099,222 股（1.19%），均价 23.20 元、金额 9.999 亿元"},
    {"id": "SRC-INC-2026", "type": "company_filing", "name": "巨潮资讯",
     "title": "北方稀土关于控股股东增持公司股份计划的公告（2026-12-23）",
     "url": "https://static.cninfo.com.cn/finalpage/2026-12-24/AN202612231833043695.PDF",
     "queried_at": "2026-12-25T10:30:00+08:00", "published_at": "2026-12-23",
     "period": "2026-12~2027-12", "locator": "增持计划",
     "coverage": ["insider_trade"], "insider_directions": ["increase"],
     "notes": "拟增持 6-12 亿元、不超过总股本 2%，12 个月内集中竞价"},
    {"id": "SRC-AR-ALL", "type": "exchange", "name": "上海证券交易所",
     "title": "600111 历年年度报告与临时公告全量检索（2023-12~2026-12）",
     "url": "https://www.sse.com.cn/assortment/stock/list/info/announcement/index.shtml?productId=600111",
     "queried_at": "2026-12-25T10:40:00+08:00", "published_at": "2026-12-25",
     "period": "2023-12-25~2026-12-25", "locator": "公告检索：增持/减持/权益变动",
     "coverage": ["insider_trade", "shareholder_change"],
     "insider_directions": ["increase", "decrease"],
     "notes": "全量公告检索：期间无控股股东、实控人、董监高减持公告；董监高持股变动表年度内变动为 0"},
    {"id": "SRC-ACT-2027", "type": "company_filing", "name": "巨潮资讯",
     "title": "北方稀土 2027 年度“提质增效重回报”行动方案",
     "url": "https://static.cninfo.com.cn/finalpage/2026-12-19/AN202612181832877203.PDF",
     "queried_at": "2026-12-25T10:35:00+08:00", "published_at": "2026-12-18",
     "period": "2027", "locator": "经营目标与分红政策",
     "coverage": ["guidance", "dividend_policy"],
     "notes": "2027 年营收与归母同比保持稳定增长；分红比例不低于 2025 年"},
    {"id": "SRC-BRK", "type": "research", "name": "券商研究报告",
     "title": "北方稀土（600111）首次覆盖：稀土业务盈利能力持续提升，毛利率与现金流同步改善",
     "url": "docs/RPT1211.pdf", "queried_at": "2026-12-25T10:40:00+08:00",
     "published_at": "2026-12-11", "period": "FY2026E-FY2028E",
     "locator": "投资建议与盈利预测、行业供需",
     "coverage": ["revenue_forecast", "net_profit_forecast", "industry_demand"],
     "notes": "预测 2026-2028 营收 539.01/598.04/648.50 亿元，归母 44.54/50.47/55.31 亿元，增持评级"},
    {"id": "SRC-POLICY", "type": "regulator", "name": "工业和信息化部",
     "title": "2026 年稀土开采、冶炼分离总量控制指标",
     "url": "https://www.miit.gov.cn/", "queried_at": "2026-12-25T10:45:00+08:00",
     "published_at": "2026-02-10", "period": "2026", "locator": "总量控制指标",
     "coverage": ["quota"], "notes": "全国开采 28.5 万吨、冶炼分离 27.5 万吨；北方稀土开采 18.87 万吨"},
    {"id": "SRC-UST10Y", "type": "official_statistics", "name": "Federal Reserve H.15 / FRED",
     "title": "10-Year Treasury Constant Maturity Rate (DGS10)",
     "url": "https://fred.stlouisfed.org/series/DGS10", "queried_at": "2026-12-25T10:50:00+08:00",
     "published_at": "2026-12-22", "period": "2026-12-22", "locator": "DGS10",
     "coverage": ["risk_free_rate"], "notes": "5.02%，与中国 10 年期国债约 1.76% 取较高者作机会成本下限"},
    {"id": "SRC-CN10Y", "type": "market_data_skill", "name": "同花顺",
     "title": "中国 10 年期国债到期收益率", "url": "seed_finance_lookup",
     "queried_at": "2026-12-25T10:50:00+08:00", "published_at": "2026-12-24",
     "period": "2026-12-24", "locator": "10 年国债指数 175.95",
     "coverage": ["risk_free_rate"], "notes": "约 1.76%"},
]

# 单位：百万元
D = {
    2020: dict(rev=21245.9, gp=2493.7, npp=832.6, npa=None, npt=906.1, ta=25529.1, tl=11734.2,
               eqp=10426.6, eqt=13794.9, cash=3985.3, fvtpl=0.0, ibd=9480.0, pretax=1107.6,
               inte=405.7, tax=201.4, cfo=578.3, cfi=-360.7, cff=1359.8, capex=151.4),
    2021: dict(rev=30408.0, gp=8464.0, npp=5130.0, npa=4967.0, npt=5610.0, ta=34708.0, tl=15484.0,
               eqp=15348.0, eqt=19224.0, cash=6493.0, fvtpl=0.0, ibd=3981.0, pretax=6696.0,
               inte=441.0, tax=1086.0, cfo=3794.0, cfi=-1859.0, cff=243.0, capex=329.0),
    2022: dict(rev=37260.0, gp=10355.0, npp=5984.0, npa=6203.0, npt=6359.0, ta=36646.0, tl=11613.0,
               eqp=19831.0, eqt=25033.0, cash=4448.0, fvtpl=0.0, ibd=2026.0, pretax=7437.0,
               inte=350.0, tax=1079.0, cfo=4741.0, cfi=-415.0, cff=-6483.0, capex=1015.0),
    2023: dict(rev=33497.0, gp=4897.0, npp=2371.0, npa=2318.0, npt=2623.0, ta=40497.0, tl=13595.0,
               eqp=21619.0, eqt=26902.0, cash=5302.0, fvtpl=0.0, ibd=5267.0, pretax=3132.0,
               inte=251.0, tax=509.0, cfo=2428.0, cfi=-1823.0, cff=161.0, capex=1114.0),
    2024: dict(rev=32966.0, gp=3377.0, npp=1004.0, npa=901.0, npt=1588.0, ta=45381.0, tl=17225.0,
               eqp=22432.0, eqt=28156.0, cash=5644.0, fvtpl=489.3, ibd=8596.2, pretax=1837.0,
               inte=244.0, tax=249.0, cfo=1026.0, cfi=-1655.0, cff=1003.0, capex=1688.0),
    2025: dict(rev=42563.0, gp=5196.0, npp=2251.0, npa=2056.0, npt=2859.0, ta=48127.8, tl=17270.7,
               eqp=24661.0, eqt=30857.0, cash=4527.6, fvtpl=626.1, ibd=8403.8, pretax=3384.0,
               inte=209.0, tax=526.0, cfo=1115.0, cfi=-1183.0, cff=-955.0, capex=1306.0, da=1063.0),
}
ROE = {2021: 0.3728, 2022: 0.3402, 2023: 0.1144, 2024: 0.0457, 2025: 0.0956}
SRC_BY_YEAR = {2020: ["SRC-AR-2020"], 2021: ["SRC-FIN-001", "SRC-AR-2025"],
               2022: ["SRC-FIN-001", "SRC-AR-2025"], 2023: ["SRC-FIN-001", "SRC-AR-2025"],
               2024: ["SRC-FIN-001", "SRC-AR-2025"], 2025: ["SRC-FIN-001", "SRC-AR-2025"]}
DISC = {2020: "2021-04-15", 2021: "2022-04-15", 2022: "2023-04-22", 2023: "2024-04-19",
        2024: "2025-04-19", 2025: "2026-04-17"}

facts = []


def fact(fid, metric, label, year, value, unit, src, field, status="reported",
         calc=None, notes=None, period=None, ptype="FY", data_date=None):
    facts.append({
        "id": fid, "category": "financial", "metric": metric, "label": label,
        "value": value, "unit": unit, "period": period or f"FY{year}",
        "period_type": ptype,
        "data_date": data_date or (f"{year}-12-31" if ptype == "FY" else "2026-09-30"),
        "disclosed_at": DISC.get(year, "2026-10-23"), "source_ids": src,
        "source_field": field, "status": status, "calculation": calc,
        "restated": False, "confidence": "high", "notes": notes,
    })


METRICS = [
    ("revenue", "营业总收入", "rev", "CNY_million", "revenue", "营业收入"),
    ("gross_profit", "毛利（营业收入-营业成本）", "gp", "CNY_million", "gross_profit", "自算：营业收入 − 营业成本"),
    ("net_profit_parent", "归母净利润", "npp", "CNY_million", "net_profit_parent", None),
    ("adjusted_net_profit", "扣非归母净利润", "npa", "CNY_million", "adjusted_net_profit", "非经常性损益已扣除"),
    ("net_profit_total", "合并净利润（含少数股东）", "npt", "CNY_million", "net_profit_total", None),
    ("total_assets", "总资产", "ta", "CNY_million", "total_assets", None),
    ("total_liabilities", "总负债", "tl", "CNY_million", "total_liabilities", None),
    ("equity_parent", "归母股东权益", "eqp", "CNY_million", "equity_parent", None),
    ("equity_total", "所有者权益合计", "eqt", "CNY_million", "equity_total", "含少数股东权益"),
    ("cash", "货币资金", "cash", "CNY_million", "cash", None),
    ("trading_assets", "交易性金融资产", "fvtpl", "CNY_million", "trading_assets", None),
    ("interest_bearing_debt", "有息负债（短期借款+长期借款+应付债券+一年内到期）", "ibd", "CNY_million",
     "interest_bearing_debt", "按资产负债表科目加总"),
    ("pretax_profit", "利润总额", "pretax", "CNY_million", "pretax_profit", None),
    ("interest_expense", "利息费用", "inte", "CNY_million", "interest_expense", "财务费用明细科目"),
    ("income_tax_expense", "所得税费用", "tax", "CNY_million", "income_tax_expense", None),
    ("cfo", "经营活动现金流量净额", "cfo", "CNY_million", "cfo", None),
    ("cfi", "投资活动现金流量净额", "cfi", "CNY_million", "cfi", None),
    ("cff", "筹资活动现金流量净额", "cff", "CNY_million", "cff", None),
    ("capex", "资本开支（购建长期资产支付现金）", "capex", "CNY_million", "capex", None),
]

for year, d in D.items():
    for metric, label, key, unit, field, note in METRICS:
        val = d.get(key)
        if val is None:
            continue
        fid = f"F-FY{year}-{metric.upper().replace('_', '')}"
        calc = None
        if metric == "gross_profit":
            calc = {"formula": "revenue - cost_of_sales",
                    "inputs": {"revenue": d["rev"], "cost_of_sales": round(d["rev"] - d["gp"], 1)},
                    "input_fact_ids": [f"F-FY{year}-REVENUE"]}
        fact(fid, metric, f"{label}（{year}）", year, round(val, 3), unit, SRC_BY_YEAR[year], field,
             status="calculated" if calc else "reported", calc=calc, notes=note)
    if year in ROE:
        fact(f"F-FY{year}-ROE", "roe", f"加权平均 ROE（{year}）", year, ROE[year], "ratio",
             SRC_BY_YEAR[year], "roe", notes="年报披露的加权平均净资产收益率（归母口径）")
    if d.get("da"):
        fact(f"F-FY{year}-DA", "depreciation_amortization", f"折旧与摊销合计（{year}）", year, d["da"],
             "CNY_million", SRC_BY_YEAR[year], "depreciation_amortization",
             notes="年报现金流量表补充资料：固定资产折旧 9.00 亿 + 使用权资产折旧 0.22 亿 + 无形资产摊销 0.47 亿 + 长期待摊费用摊销 0.94 亿")

# 2026 年前三季度
Q3 = [
    ("revenue", "营业总收入（2026 前三季度）", 41332.5, "revenue"),
    ("gross_profit", "毛利（2026 前三季度）", 6503.0, "gross_profit"),
    ("net_profit_parent", "归母净利润（2026 前三季度）", 3646.1, "net_profit_parent"),
    ("adjusted_net_profit", "扣非归母净利润（2026 前三季度）", 3655.0, "adjusted_net_profit"),
    ("net_profit_total", "合并净利润（2026 前三季度）", 4373.4, "net_profit_total"),
    ("total_assets", "总资产（2026-09-30）", 51414.0, "total_assets"),
    ("total_liabilities", "总负债（2026-09-30）", 17034.9, "total_liabilities"),
    ("equity_parent", "归母权益（2026-09-30）", 27817.0, "equity_parent"),
    ("equity_total", "所有者权益合计（2026-09-30）", 34379.1, "equity_total"),
    ("cash", "货币资金（2026-09-30）", 6318.7, "cash"),
    ("trading_assets", "交易性金融资产（2026-09-30）", 549.8, "trading_assets"),
    ("interest_bearing_debt", "有息负债（2026-09-30）", 7876.0, "interest_bearing_debt"),
    ("pretax_profit", "利润总额（2026 前三季度）", 5195.2, "pretax_profit"),
    ("interest_expense", "利息费用（2026 前三季度）", 156.6, "interest_expense"),
    ("income_tax_expense", "所得税费用（2026 前三季度）", 821.7, "income_tax_expense"),
    ("cfo", "经营活动现金流量净额（2026 前三季度）", 4454.5, "cfo"),
    ("capex", "资本开支（2026 前三季度）", 864.4, "capex"),
]
for metric, label, val, field in Q3:
    facts.append({
        "id": f"F-2026Q3-{metric.upper().replace('_', '')}", "category": "financial",
        "metric": metric, "label": label, "value": round(val, 3), "unit": "CNY_million",
        "period": "2026Q3", "period_type": "YTD", "data_date": "2026-09-30",
        "disclosed_at": "2026-10-23", "source_ids": ["SRC-Q3-2026"], "source_field": field,
        "status": "reported", "calculation": None, "restated": False, "confidence": "high",
        "notes": "2026 年三季报累计数；有息负债 = 短期借款 25.01 + 一年内到期 14.14 + 长期借款 34.58 + 应付债券 5.03 亿元" if metric == "interest_bearing_debt" else None,
    })

facts.append({
    "id": "F-2026Q3-MINORITY", "category": "financial", "metric": "minority_interest",
    "label": "少数股东权益（2026-09-30）", "value": 6562.1, "unit": "CNY_million",
    "period": "2026Q3", "period_type": "YTD", "data_date": "2026-09-30",
    "disclosed_at": "2026-10-23", "source_ids": ["SRC-Q3-2026"], "source_field": "minority_interest",
    "status": "reported", "calculation": None, "restated": False, "confidence": "high",
    "notes": "估值权益调整中作为其他索取权扣除",
})

# 非财务事实（category 区分）
EXTRA = [
    ("O-ORE-PURCHASE-2025", "operating", "related_party_purchase", "向包钢股份采购稀土精矿金额（2025，含税）",
     9417.0, "CNY_million", ["SRC-AR-2025"], "关联采购占同类交易 100%，约定年供 42 万吨，为公司唯一精矿来源"),
    ("O-SEGMENT-INDUSTRY-2025", "operating", "segment_revenue", "工业业务收入（2025）",
     33087.0, "CNY_million", ["SRC-AR-2025"], "毛利率 13.84%；商业 77.94 亿元（1.92%）、环保 14.70 亿元（23.44%）"),
    ("O-SEGMENT-PRODUCT-2025", "operating", "segment_revenue", "稀土主要产品收入（2025）",
     32637.0, "CNY_million", ["SRC-AR-2025"], "占营收 76.7%，毛利率 13.97%；稀土应用产品及其他 4.50 亿元（4.62%）"),
    ("O-MAGNETIC-2025", "operating", "subsidiary_revenue", "磁性材料子公司北方磁材营业收入（2025）",
     9678.0, "CNY_million", ["SRC-AR-2025"], "净利润 1.20 亿元，净利率约 1.2%"),
    ("O-DIVIDEND-2025", "governance", "dividend", "2025 年度现金分红金额",
     470.0, "CNY_million", ["SRC-AR-2025"], "分红比例 20.88%；2024 年度 1.27 亿元（12.60%）"),
    ("O-QUOTA-2026", "industry", "quota", "2026 年全国稀土开采总量控制指标",
     285000.0, "tonne", ["SRC-POLICY"], "北方稀土 18.87 万吨（约 66%），冶炼分离 18.28 万吨（约 67%）；全国分离指标 27.5 万吨"),
    ("O-PRICE-PRD-2026", "industry", "commodity_price", "氧化镨钕均价（2026 年 1-9 月）",
     740500.0, "CNY_per_tonne", ["SRC-BRK"], "同比 +57.46%；2025 年均价 49.16 万元/吨；2026-12-03 为 73.80 万元/吨"),
    ("O-GUIDANCE-2027", "governance", "guidance", "2027 年经营目标",
     None, "text", ["SRC-ACT-2027"], "营收与归母净利润同比保持稳定增长；分红比例不低于 2025 年（该事实无数值）"),
    ("O-WACC-BASE", "valuation", "discount_rate", "基准情景折现率", 0.07, "ratio", ["SRC-UST10Y", "SRC-CN10Y"],
     "美国 10 年期 5.02% + 2 个百分点；中国 10 年期约 1.76%，取较高者"),
    ("O-FCFF-BASE-2027", "valuation", "fcff", "基准情景 FCFF（2027E）", 2760.0, "CNY_million", ["SRC-BRK"],
     "对应 2026E 营收约 540 亿元、稳态 EBIT 率约 9%、资本开支占营收约 5%"),
]
for fid, cat, metric, label, val, unit, src, note in EXTRA:
    facts.append({
        "id": fid, "category": cat, "metric": metric, "label": label, "value": val, "unit": unit,
        "period": "FY2025" if "2025" in fid else "FY2026E", "period_type": "FY",
        "data_date": "2026-12-25", "disclosed_at": "2026-12-25", "source_ids": src,
        "source_field": None, "status": "reported" if val is not None else "not_applicable",
        "calculation": None, "restated": False, "confidence": "high", "notes": note,
    })

# 精矿季度基准价
ORE = [("2024Q1", 20737), ("2024Q2", 16792), ("2024Q3", 16741), ("2024Q4", 17782),
       ("2025Q1", 18618), ("2025Q2", 18825), ("2025Q3", 19109), ("2025Q4", 26205),
       ("2026Q1", 26834), ("2026Q2", 38804), ("2026Q3", 38565), ("2026Q4", 38769)]
for q, p in ORE:
    facts.append({
        "id": f"O-ORE-{q}", "category": "operating", "metric": "ore_price",
        "label": f"稀土精矿交易基准价（{q}）", "value": float(p), "unit": "CNY_per_tonne",
        "period": q, "period_type": "Q", "data_date": "2026-12-25", "disclosed_at": "2026-12-25",
        "source_ids": ["SRC-ORE-PRICE", "SRC-ORE-PRICE-Q4"], "source_field": "ore_price",
        "status": "reported", "calculation": None, "restated": False, "confidence": "high",
        "notes": "不含税、干量，REO=50%；季度定价，与氧化镨钕市价联动",
    })

# ---- ROIC 家族（手工计算，input_fact_ids 指向原始披露事实）----
def fid(year, metric):
    return f"F-FY{year}-{metric.upper().replace('_', '')}"

ic = {}
for y, d in D.items():
    ic[y] = d["eqt"] + d["ibd"] - (d["cash"] + d["fvtpl"])
    ebit = d["pretax"] + d["inte"]
    tr = d["tax"] / d["pretax"]
    nopat = ebit * (1 - tr)
    base_ids = [fid(y, "equity_total"), fid(y, "interest_bearing_debt"), fid(y, "cash"),
                fid(y, "trading_assets")]
    facts.append({
        "id": f"F-FY{y}-INVESTEDCAPITAL", "category": "financial", "metric": "invested_capital",
        "label": f"投入资本（{y} 年末）", "value": round(ic[y], 1), "unit": "CNY_million",
        "period": f"FY{y}", "period_type": "FY", "data_date": f"{y}-12-31",
        "disclosed_at": DISC[y], "source_ids": SRC_BY_YEAR[y], "source_field": None,
        "status": "calculated",
        "calculation": {"formula": "equity_total + interest_bearing_debt - cash - trading_assets",
                        "input_fact_ids": base_ids},
        "restated": False, "confidence": "high",
        "notes": "投入资本 = 所有者权益合计 + 有息负债 − 货币资金 − 交易性金融资产",
    })
    facts.append({
        "id": f"F-FY{y}-EBIT", "category": "financial", "metric": "ebit", "label": f"EBIT（{y}）",
        "value": round(ebit, 1), "unit": "CNY_million", "period": f"FY{y}", "period_type": "FY",
        "data_date": f"{y}-12-31", "disclosed_at": DISC[y], "source_ids": SRC_BY_YEAR[y],
        "source_field": None, "status": "calculated",
        "calculation": {"formula": "pretax_profit + interest_expense",
                        "input_fact_ids": [fid(y, "pretax_profit"), fid(y, "interest_expense")]},
        "restated": False, "confidence": "high", "notes": "息税前利润",
    })
    facts.append({
        "id": f"F-FY{y}-TAXRATE", "category": "financial", "metric": "effective_tax_rate",
        "label": f"实际税率（{y}）", "value": round(tr, 4), "unit": "ratio", "period": f"FY{y}",
        "period_type": "FY", "data_date": f"{y}-12-31", "disclosed_at": DISC[y],
        "source_ids": SRC_BY_YEAR[y], "source_field": None, "status": "calculated",
        "calculation": {"formula": "income_tax_expense / pretax_profit",
                        "input_fact_ids": [fid(y, "income_tax_expense"), fid(y, "pretax_profit")]},
        "restated": False, "confidence": "high", "notes": "所得税费用 / 利润总额",
    })
    facts.append({
        "id": f"F-FY{y}-NOPAT", "category": "financial", "metric": "nopat",
        "label": f"NOPAT（{y}）", "value": round(nopat, 1), "unit": "CNY_million",
        "period": f"FY{y}", "period_type": "FY", "data_date": f"{y}-12-31",
        "disclosed_at": DISC[y], "source_ids": SRC_BY_YEAR[y], "source_field": None,
        "status": "calculated",
        "calculation": {"formula": "ebit * (1 - effective_tax_rate)",
                        "input_fact_ids": [f"F-FY{y}-EBIT", f"F-FY{y}-TAXRATE"]},
        "restated": False, "confidence": "high", "notes": "税后经营利润",
    })
    if y > 2020:
        avg_ic = (ic[y] + ic[y - 1]) / 2
        roic = nopat / avg_ic
        facts.append({
            "id": f"F-FY{y}-ROIC", "category": "financial", "metric": "roic",
            "label": f"ROIC（{y}）", "value": round(roic, 4), "unit": "ratio",
            "period": f"FY{y}", "period_type": "FY", "data_date": f"{y}-12-31",
            "disclosed_at": DISC[y], "source_ids": SRC_BY_YEAR[y], "source_field": None,
            "status": "calculated",
            "calculation": {"formula": "nopat / ((invested_capital_t + invested_capital_t-1) / 2)",
                            "input_fact_ids": [f"F-FY{y}-NOPAT", f"F-FY{y}-INVESTEDCAPITAL",
                                               f"F-FY{y-1}-INVESTEDCAPITAL"]},
            "restated": False, "confidence": "high", "notes": "期末投入资本取当期与上期平均",
        })
    if y > 2021:
        n0 = D[2021]["pretax"] + D[2021]["inte"]
        n0 *= 1 - D[2021]["tax"] / D[2021]["pretax"]
        incr = (nopat - n0) / (ic[y] - ic[2021])
        facts.append({
            "id": f"F-INCR-ROIC-{y}", "category": "financial", "metric": "incremental_roic",
            "label": f"增量投入资本回报（2021→{y}）", "value": round(incr, 4), "unit": "ratio",
            "period": f"FY{y}", "period_type": "FY", "data_date": f"{y}-12-31",
            "disclosed_at": DISC[y], "source_ids": SRC_BY_YEAR[y], "source_field": None,
            "status": "calculated",
            "calculation": {"formula": "(nopat_t - nopat_2021) / (invested_capital_t - invested_capital_2021)",
                            "input_fact_ids": [f"F-FY{y}-NOPAT", "F-FY2021-NOPAT",
                                               f"F-FY{y}-INVESTEDCAPITAL", "F-FY2021-INVESTEDCAPITAL"]},
            "restated": False, "confidence": "high",
            "notes": "以 2021 年为基年的增量资本回报，衡量新增投入资本是否创造超额回报",
        })

facts.append({
    "id": "F-ROIC-FIVEYR-AVG", "category": "financial", "metric": "roic_five_year_average",
    "label": "五年平均 ROIC（2021-2025）", "value": round(sum(
        [D[y]["pretax"] + D[y]["inte"] for y in range(2021, 2026)][i] *
        (1 - D[2021 + i]["tax"] / D[2021 + i]["pretax"]) /
        ((ic[2021 + i] + ic[2020 + i]) / 2) for i in range(5)) / 5, 4),
    "unit": "ratio", "period": "FY2021-FY2025", "period_type": "FY", "data_date": "2025-12-31",
    "disclosed_at": "2026-04-17", "source_ids": ["SRC-FIN-001"], "source_field": None,
    "status": "calculated",
    "calculation": {"formula": "五年 ROIC 算术平均",
                    "input_fact_ids": [f"F-FY{y}-ROIC" for y in range(2021, 2026)]},
    "restated": False, "confidence": "high", "notes": "2021-2025 年 ROIC 的算术平均值",
})

PRODUCTS = [
    {"id": "P-001", "name": "稀土氧化物与稀土金属（氧化镨钕、镨钕金属、氧化镧铈等）",
     "type": "material", "revenue_contribution": "2025 年稀土主要产品收入 326.37 亿元，占营收 76.7%",
     "status": "confirmed", "source_ids": ["SRC-AR-2025"],
     "use": "钕铁硼永磁材料、抛光粉、催化剂、贮氢合金、球化剂与特种合金的原料",
     "charging_model": "按产品挂牌价/协议价随行就市，价格随氧化镨钕等第三方报价与配额松紧波动",
     "evidence_period": "FY2025"},
    {"id": "P-002", "name": "稀土磁性材料（钕铁硼毛坯及磁体）",
     "type": "material", "revenue_contribution": "子公司北方磁材 2025 年收入 96.78 亿元（内部与外部合计），净利润 1.20 亿元",
     "status": "confirmed", "source_ids": ["SRC-AR-2025"],
     "use": "新能源车驱动电机、风电、变频家电、工业电机、消费电子",
     "charging_model": "按毛坯/成品磁体吨价销售，加工费属性强，单吨盈利受镨钕价格与客户结构影响",
     "evidence_period": "FY2025"},
    {"id": "P-003", "name": "抛光材料、催化材料与贮氢材料",
     "type": "material", "revenue_contribution": None,
     "status": "confirmed", "source_ids": ["SRC-AR-2025", "SRC-BRK"],
     "use": "半导体与面板抛光、汽车尾气催化、镍氢电池",
     "charging_model": "按吨销售，规模较小，未单独披露收入",
     "evidence_period": "FY2025"},
]

RELATIONSHIPS = [
    {"id": "REL-001", "subject": "中国北方稀土（集团）高科技股份有限公司",
     "counterparty": "内蒙古包钢钢联股份有限公司（包钢股份，600010.SH）",
     "relation": "supplier", "product": "白云鄂博稀土精矿（REO≈50%）",
     "evidence_period": "FY2025", "status": "confirmed",
     "source_ids": ["SRC-AR-2025", "SRC-ORE-PRICE", "SRC-ORE-PRICE-Q4"],
     "notes": "控股股东包钢（集团）公司同时控制双方；2025 年采购 94.17 亿元（含税）、约占营业成本 25%，为唯一精矿来源，价格按季度公式确定"},
    {"id": "REL-002", "subject": "中国北方稀土（集团）高科技股份有限公司",
     "counterparty": "包钢（集团）公司", "relation": "partner", "product": "控股股东支持（增持、资源与配额协调）",
     "evidence_period": "2025-2026", "status": "confirmed",
     "source_ids": ["SRC-INC-2025", "SRC-INC-2026", "SRC-AR-2025"],
     "notes": "持股 38.03%；2025 年增持 9.999 亿元。关系性质为控股股东，本表按 partner 登记"},
]

INSIDERS = [
    {"id": "INS-001", "person": "包钢（集团）公司", "role": "controlling_shareholder",
     "action": "increase", "status": "executed", "nature": "active",
     "disclosed_at": "2025-04-01", "executed_from": "2025-03-17", "executed_at": "2025-03-31",
     "shares": 43099222, "price": 23.20, "amount": 999890000, "method": "集中竞价",
     "holding_after": 1374799791, "source_ids": ["SRC-INC-2025", "SRC-AR-ALL"],
     "notes": "占总股本 1.19%，金额 9.999 亿元；增持后持股 38.03%"},
    {"id": "INS-002", "person": "包钢（集团）公司", "role": "controlling_shareholder",
     "action": "increase", "status": "planned", "nature": "active",
     "disclosed_at": "2026-12-23", "executed_at": None, "shares": None,
     "amount": 900000000, "method": "集中竞价",
     "source_ids": ["SRC-INC-2026", "SRC-AR-ALL"],
     "notes": "拟增持 6-12 亿元、不超过总股本 2%，12 个月内实施；amount 取区间中值作估计"},
    {"id": "INS-003", "person": "嘉鑫有限公司（持股 5% 以上股东，非控制层）", "role": "related_party",
     "action": "decrease", "status": "executed", "nature": "active",
     "disclosed_at": "2026-04-17", "executed_at": "2025-12-31", "shares": 48800000,
     "source_ids": ["SRC-AR-2025", "SRC-AR-ALL"],
     "notes": "2025 年内减持 4,880 万股，持股比例降至 2.79%；非控股股东、非实控人、非董监高"},
]

ASSUMPTIONS = [
    {"id": "A-WACC", "name": "基准情景折现率", "value": 0.07, "unit": "ratio", "scenario": "base",
     "basis": "无风险利率取美国 10 年期国债 5.02%（2026-12-22）与中国 10 年期约 1.76% 的较高者，再加 2pp 保守调整；公司为强周期资源加工企业、无定价权且精矿成本受关联定价约束，风险溢价不再下调。",
     "source_ids": ["SRC-UST10Y", "SRC-CN10Y"]},
    {"id": "A-WACC-BEAR", "name": "悲观情景折现率", "value": 0.075, "unit": "ratio", "scenario": "bear",
     "basis": "价格下行叠加盈利波动加大，风险溢价上调 0.5pp。", "source_ids": ["SRC-UST10Y"]},
    {"id": "A-WACC-BULL", "name": "乐观情景折现率", "value": 0.065, "unit": "ratio", "scenario": "bull",
     "basis": "需求端确认放量、配额议价能力提升，风险溢价下调 0.5pp。", "source_ids": ["SRC-UST10Y"]},
    {"id": "A-REV-2026", "name": "2026 年营业收入", "value": 54000.0, "unit": "CNY_million", "scenario": "base",
     "basis": "前三季度 413.33 亿元，Q4 精矿价 38,769 元/吨、氧化镨钕 73.80 万元/吨仍处高位，按 Q4 约 127 亿元推算；与券商 539.01 亿元基本一致。",
     "source_ids": ["SRC-Q3-2026", "SRC-BRK"]},
    {"id": "A-MARGIN-BASE", "name": "稳态毛利率（基准）", "value": 0.12, "unit": "ratio", "scenario": "base",
     "basis": "2021-2025 毛利率 27.8%/27.8%/14.6%/10.2%/12.2%，中周期约 12-14%；基准情景按价格回落至 65-75 万元/吨取 12%。",
     "source_ids": ["SRC-FIN-001"]},
    {"id": "A-CAPEX", "name": "资本开支占营业收入比重", "value": 0.05, "unit": "ratio", "scenario": "base",
     "basis": "2021-2025 资本开支 3.3/10.2/11.1/16.9/13.1 亿元，占营收 1.1%-5.1%；绿色冶炼二期剩余待投约 55 亿元，按营收 5% 计。",
     "source_ids": ["SRC-FIN-001", "SRC-AR-2025"]},
    {"id": "A-TERMINAL-BASE", "name": "永续增长率（基准）", "value": 0.02, "unit": "ratio", "scenario": "base",
     "basis": "稀土需求长期随新能源与电机节能增长，但配额扩张限制价格弹性，取 2.0%。", "source_ids": ["SRC-POLICY"]},
]

INSTITUTION_FORECASTS = [
    {"id": "FC-2026E-NP", "kind": "estimate", "institution": "券商首次覆盖报告", "institution_group": "SRC-BRK",
     "source_ids": ["SRC-BRK"], "locator": "投资建议与盈利预测", "published_at": "2026-12-11",
     "estimate_as_of": "2026-12-11", "basis_filing_date": "2026-10-23", "period": "FY2026",
     "period_type": "FY", "metric": "net_profit_parent", "value": 4454.0, "currency": "CNY",
     "unit": "CNY_million", "notes": "增持评级；EPS 1.23 元"},
    {"id": "FC-2027E-NP", "kind": "estimate", "institution": "券商首次覆盖报告", "institution_group": "SRC-BRK",
     "source_ids": ["SRC-BRK"], "locator": "投资建议与盈利预测", "published_at": "2026-12-11",
     "estimate_as_of": "2026-12-11", "basis_filing_date": "2026-10-23", "period": "FY2027",
     "period_type": "FY", "metric": "net_profit_parent", "value": 5047.0, "currency": "CNY",
     "unit": "CNY_million", "notes": "EPS 1.40 元"},
    {"id": "FC-2028E-NP", "kind": "estimate", "institution": "券商首次覆盖报告", "institution_group": "SRC-BRK",
     "source_ids": ["SRC-BRK"], "locator": "投资建议与盈利预测", "published_at": "2026-12-11",
     "estimate_as_of": "2026-12-11", "basis_filing_date": "2026-10-23", "period": "FY2028",
     "period_type": "FY", "metric": "net_profit_parent", "value": 5531.0, "currency": "CNY",
     "unit": "CNY_million", "notes": "EPS 1.53 元"},
    {"id": "FC-GAP-AGG", "kind": "gap", "institution": None, "source_ids": ["SRC-BRK"],
     "published_at": "2026-12-11", "period": "FY2026", "period_type": "FY",
     "metric": "net_profit_parent", "value": None, "currency": "CNY", "unit": "CNY_million",
     "notes": "仅取得 1 家同口径预测，未达三家独立样本，不计算一致预期均值/中位数"},
]


def adj(basis_cash, basis_fv, basis_debt, basis_min):
    return [
        {"name": "货币资金", "basis": basis_cash, "amount": 6318.7, "kind": "non_operating"},
        {"name": "交易性金融资产", "basis": basis_fv, "amount": 549.8, "kind": "non_operating"},
        {"name": "有息负债", "basis": basis_debt, "amount": -7876.0, "kind": "debt"},
        {"name": "少数股东权益", "basis": basis_min, "amount": -6562.1, "kind": "other_claim"},
    ]


BI = "2026Q3 短期借款 25.01 + 一年内到期 14.14 + 长期借款 34.58 + 应付债券 5.03 亿元"

VALUATION = {
    "ticker": TICKER, "exchange": "SSE", "security_class": "A股普通股",
    "as_of_date": "2026-12-25", "method": "fcff", "currency": "CNY", "unit": "CNY_million",
    "benchmark_scenario": "base", "required_discount": 0.30,
    "margin_basis": "以概率加权内在价值相对当前总市值的折价衡量：基准情景权益价值约 761 亿元，考虑无定价权、精矿 100% 关联采购、2026 年利润处于价格高点、同业扩产与配额政策不确定性，要求 30% 折价后最高观察市值约 533 亿元。",
    "scenarios": {
        "bear": {
            "discount_rate": 0.075, "probability": 0.25,
            "cash_flows": [{"years": 1, "amount": 1200.0}, {"years": 2, "amount": 1600.0},
                           {"years": 3, "amount": 2000.0}, {"years": 4, "amount": 2200.0}],
            "terminal": {"type": "perpetuity", "growth_rate": 0.01, "next_cash_flow": 2222.0},
            "equity_adjustments": adj("2026Q3 货币资金 63.19 亿元", "2026Q3 交易性金融资产 5.50 亿元", BI,
                                      "2026Q3 少数股东权益 65.62 亿元"),
        },
        "base": {
            "discount_rate": 0.07, "probability": 0.50,
            "cash_flows": [{"years": 1, "amount": 2760.0}, {"years": 2, "amount": 3360.0},
                           {"years": 3, "amount": 4120.0}, {"years": 4, "amount": 4580.0}],
            "terminal": {"type": "perpetuity", "growth_rate": 0.02, "next_cash_flow": 4671.6},
            "equity_adjustments": adj("2026Q3 货币资金 63.19 亿元", "2026Q3 交易性金融资产 5.50 亿元", BI,
                                      "2026Q3 少数股东权益 65.62 亿元"),
        },
        "bull": {
            "discount_rate": 0.065, "probability": 0.25,
            "cash_flows": [{"years": 1, "amount": 4000.0}, {"years": 2, "amount": 5000.0},
                           {"years": 3, "amount": 6000.0}, {"years": 4, "amount": 6500.0}],
            "terminal": {"type": "perpetuity", "growth_rate": 0.025, "next_cash_flow": 6662.5},
            "equity_adjustments": adj("2026Q3 货币资金 63.19 亿元", "2026Q3 交易性金融资产 5.50 亿元", BI,
                                      "2026Q3 少数股东权益 65.62 亿元"),
        },
    },
}

PACK = {
    "schema_version": "1.0.0",
    "research": {
        "company_name": "中国北方稀土（集团）高科技股份有限公司",
        "ticker": TICKER, "exchange": "SSE", "security_class": "A股普通股",
        "as_of_date": "2026-12-25", "financials_through": "2026-09-30",
        "delivery_mode": "complete", "listed_at": "1997-09-24",
        "market_data_as_of": "2026-12-24T15:00:00+08:00", "currency": "CNY",
        "unit": "CNY_million", "accounting_standard": "中国企业会计准则",
        "limitations": [
            "机构预期样本仅 1 家（2026-12-11 首次覆盖），无法形成一致预期，2027-2030 年现金流为自建假设。",
            "2025 年前五名客户与供应商名称未在年报具名披露，客户关系无法逐家核验，仅登记可核验的精矿供应关系。",
            "控股股东与上市公司同受内蒙古国资委控制，精矿关联交易定价属结构性安排，外部无法独立验证其是否等同市场价。",
        ],
    },
    "sources": SOURCES,
    "facts": facts,
    "products": PRODUCTS,
    "relationships": RELATIONSHIPS,
    "insider_transactions": INSIDERS,
    "insider_coverage": {
        "status": "complete", "start_date": "2023-12-25", "end_date": "2026-12-25",
        "source_ids": ["SRC-AR-ALL", "SRC-INC-2025", "SRC-INC-2026", "SRC-AR-2025"],
        "no_records_statement": "交易所与公司公告全量检索（2023-12-25 至 2026-12-25）未发现控股股东、实际控制人及董监高的减持记录；2025 年报董监高持股变动表年初与年末均为 23,760 股、年度内变动 0。",
        "limitation": "控制层交易可用公告与年报双向核验；持股 5% 以上股东嘉鑫有限公司 2025 年减持 4,880 万股已单列，不属控制层。",
    },
    "assumptions": ASSUMPTIONS,
    "conflicts": [],
    "institution_forecasts": INSTITUTION_FORECASTS,
    "quote": {
        "ticker": TICKER, "exchange": "SSE", "security_class": "A股普通股",
        "market_cap": 125551000000.0, "price": 34.73, "currency": "CNY",
        "as_of": "2026-12-24T15:00:00+08:00", "source_ids": ["SRC-MKT"],
        "notes": "2026-12-24 收盘 34.73 元；总股本 36.1507 亿股；PE(TTM) 28.82、PB 4.51。2026-12-25 上午盘中 36.60 元（+5.4%）、市值约 1,323 亿元，盘中波动未纳入估值口径。",
    },
    "valuation": VALUATION,
    "price_assessment": {
        "verdict": "unattractive",
        "reason": "总市值 1,255.51 亿元，基准情景权益价值 760.8 亿元（21.04 元/股），现价溢价 65.0%；悲观 237.9 亿元（6.58 元/股）、乐观 1,400.9 亿元（38.75 元/股），概率加权 790.1 亿元（21.85 元/股），期望回报 -37.1%；按 30% 安全边际，最高观察市值 532.6 亿元（14.73 元/股）。公司 100% 精矿来自关联方包钢股份、产品是配额决定供给的挂牌价大宗，无定价权，2026 年利润处在价格高点，投资结论为不考虑。",
    },
    "market_history": [
        {"year": 2020, "market_cap": 47557.0}, {"year": 2021, "market_cap": 166394.0},
        {"year": 2022, "market_cap": 90557.0}, {"year": 2023, "market_cap": 69915.0},
        {"year": 2024, "market_cap": 76712.0}, {"year": 2025, "market_cap": 166727.0},
        {"year": 2026, "market_cap": 125551.0},
    ],
}

OUT.write_text(json.dumps(PACK, ensure_ascii=False, indent=1))
print("facts:", len(facts), "sources:", len(SOURCES), "->", OUT)
