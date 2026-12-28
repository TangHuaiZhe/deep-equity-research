#!/usr/bin/env python3
"""Build the Tuopu Group (601689.SH) fact pack from cached disclosures/API data."""
from __future__ import annotations

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
RAW = BASE / "raw"
AS_OF = "2026-12-28"
MARKET_DATE = "2026-12-25"
FIN_THROUGH = "2026-09-30"


def rows(name: str):
    data = json.loads((RAW / name).read_text())
    return data.get("result", {}).get("data") or data.get("data") or []


def annual_map(name: str):
    out = {}
    for r in rows(name):
        date = str(r.get("REPORT_DATE") or "")
        if date.startswith("FY") or date[5:10] == "12-31":
            out[date[:4]] = r
    return out


inc = annual_map("income.json")
bal = annual_map("balance.json")
cf = annual_map("cashflow.json")
q3 = next(r for r in rows("income.json") if str(r.get("REPORT_DATE", "")).startswith("2026-09-30"))
q3b = next(r for r in rows("balance.json") if str(r.get("REPORT_DATE", "")).startswith("2026-09-30"))
q3c = next(r for r in rows("cashflow.json") if str(r.get("REPORT_DATE", "")).startswith("2026-09-30"))

sources = [
    {"id": "S-EM-FIN", "type": "financial_skill", "title": "东方财富财务报表与主要指标接口缓存", "url": "local://raw/income.json,balance.json,cashflow.json,mainfindata.json", "published_at": "2026-12-28", "queried_at": "2026-12-28T00:00:00+08:00", "coverage": ["TOTAL_OPERATE_INCOME", "PARENT_NETPROFIT", "DEDUCT_PARENT_NETPROFIT", "XSMLL", "XSJLL", "ROEJQ", "ZCFZL", "NETCASH_OPERATE", "NETCASH_INVEST", "NETCASH_FINANCE", "CONSTRUCT_LONG_ASSET", "TOTAL_ASSETS", "TOTAL_LIABILITIES", "TOTAL_PARENT_EQUITY", "MONETARYFUNDS", "ACCOUNTS_RECE", "INVENTORY", "FIXED_ASSET", "CIP", "INTANGIBLE_ASSET", "GOODWILL", "SHORT_LOAN", "NONCURRENT_LIAB_1YEAR", "LONG_LOAN", "BOND_PAYABLE", "LEASE_LIAB", "ACCOUNTS_PAYABLE", "CONTRACT_LIAB", "PREPAYMENT"], "authority": "structured_database", "notes": "用于趋势与比率定位；金额以年报原文和三季报原文交叉核验。"},
    {"id": "S-ANNUAL-2025", "type": "company_filing", "title": "拓普集团2025年年度报告", "url": "http://www.sse.com.cn/disclosure/listedinfo/announcement/c/new/2026-03-24/601689_20260324_GA6O.pdf", "published_at": "2026-03-24", "authority": "exchange_filing"},
    {"id": "S-Q3-2026", "type": "company_filing", "title": "拓普集团2026年第三季度报告", "url": "local://pdf/2026q3.pdf", "published_at": "2026-10-30", "authority": "exchange_filing"},
    {"id": "S-MIIT-202611", "type": "regulator", "title": "工业和信息化部：2026年11月汽车工业经济运行情况", "url": "https://www.miit.gov.cn/jgsj/zbys/qcgy/art/2026/art_cb0183be256840ac9bcbba97ece8c751.html", "published_at": "2026-12-11", "authority": "regulator"},
    {"id": "S-INDUSTRY-MARGIN", "type": "broker_research", "title": "东吴证券：汽车零部件配套件毛利与库存跟踪研报", "url": "https://pdf.dfcfw.com/pdf/H3_AP202612011832234749_1.pdf", "published_at": "2026-12-01", "authority": "broker_research"},
    {"id": "S-SINA-PRICE", "type": "media", "title": "新浪财经：汽车零部件年降与成本压力调查", "url": "https://finance.sina.com.cn/stock/bxjj/2026-12-08/doc-inkcmqtf3062976.shtml", "published_at": "2026-12-08", "authority": "media"},
    {"id": "S-CN10Y", "type": "regulator", "title": "中债国债收益率曲线", "url": "https://yield.chinabond.com.cn/cbweb-cbrc-web/cbrc/showCbrc", "published_at": "2026-12-25", "authority": "official_curve"},
    {"id": "S-US10Y", "type": "broker_research", "title": "东方财富宏观周报引用美债10年期收益率约5.04%", "url": "https://pdf.dfcfw.com/pdf/H3_AP202612281833205729_1.pdf", "published_at": "2026-12-28", "authority": "market_data"},
    {"id": "S-INS-HAO-2024", "type": "company_filing", "title": "邬好年增持计划实施完毕公告", "url": "local://pdf/2024-vice-increase-complete.pdf", "published_at": "2024-03-21", "authority": "exchange_filing", "insider_directions": ["increase"]},
    {"id": "S-INS-WU-2024", "type": "company_filing", "title": "邬建树及派舍置业增持计划实施完毕公告", "url": "local://pdf/2024-increase-complete.pdf", "published_at": "2024-07-03", "authority": "exchange_filing", "insider_directions": ["increase"]},
    {"id": "S-INS-2025", "type": "company_filing", "title": "实际控制人、副董事长提前终止减持计划暨减持结果公告", "url": "local://pdf/2025-reduction-result.pdf", "published_at": "2025-09-18", "authority": "exchange_filing", "insider_directions": ["increase", "decrease"]},
    {"id": "S-EM-INS", "type": "financial_skill", "title": "东方财富董监高持股变动与重要股东增减持接口缓存", "url": "local://raw/exec_hold.json,shareholder_increase.json", "published_at": "2026-12-28", "queried_at": "2026-12-28T00:00:00+08:00", "coverage": ["RPT_EXECUTIVE_HOLD_DETAILS", "RPT_SHARE_HOLDER_INCREASE"], "insider_directions": ["increase", "decrease"], "authority": "structured_database"},
    {"id": "S-ACQ-WHUHU", "type": "company_filing", "title": "芜湖长鹏汽车部件有限公司股权收购进展/交割公告", "url": "https://data.eastmoney.com/notices/detail/601689/AN202503101644234593.html", "published_at": "2025-05-13", "authority": "exchange_filing"},
    {"id": "S-PROJECT-DELAY", "type": "company_filing", "title": "募投项目延期公告：智能制造产业园延至2028年12月", "url": "local://pdf/2026-project-delay.pdf", "published_at": "2026-12-01", "authority": "exchange_filing"},
    {"id": "S-HSHARE", "type": "company_filing", "title": "H股发行获中国证监会备案公告", "url": "local://pdf/2026-hshare-csrc.pdf", "published_at": "2026-11-10", "authority": "regulator"},
    {"id": "S-QUOTE", "type": "financial_skill", "title": "Wind/腾讯行情：拓普集团2026-12-25收盘价、市值与估值", "url": "https://qt.gtimg.cn/q=sh601689", "published_at": "2026-12-25", "queried_at": "2026-12-28T00:00:00+08:00", "coverage": ["close", "market_cap", "pe_ttm", "pb"], "authority": "market_quote"},
    {"id": "S-PEERS", "type": "financial_skill", "title": "三花智控、中鼎股份、新泉股份、岱美股份财务接口缓存", "url": "local://raw/peer_*.json", "published_at": "2026-12-28", "queried_at": "2026-12-28T00:00:00+08:00", "coverage": ["TOTAL_OPERATE_INCOME", "PARENT_NETPROFIT", "XSMLL", "XSJLL", "ROEJQ", "ZCFZL"], "authority": "structured_database"},
]
for _source in sources:
    _source["name"] = _source["title"]

facts = []

DISCLOSURE_DATES = {"2021": "2022-04-15", "2022": "2023-04-18", "2023": "2024-04-23", "2024": "2025-04-24", "2025": "2026-03-24"}


def add_fact(fid, metric, period, value, unit="CNY_yi", label=None, source="S-EM-FIN", field=None, status="reported", period_type="FY", data_date=None, disclosed=None, category="financial", confidence="high", notes=None, calculation=None):
    if data_date is None and period_type == "FY":
        data_date = f"{period[-4:]}-12-31"
    if disclosed is None and period_type == "FY":
        disclosed = DISCLOSURE_DATES.get(period[-4:])
    facts.append({
        "id": fid, "category": category, "metric": metric, "label": label or metric,
        "value": value, "unit": unit, "period": period, "period_type": period_type,
        "data_date": data_date or (f"{period}-12-31" if period_type == "FY" else FIN_THROUGH),
        "disclosed_at": disclosed or ("2026-03-24" if period == "FY2025" else None),
        "source_ids": [source] if isinstance(source, str) else source,
        "source_field": field, "status": status, "confidence": confidence,
        **({"notes": notes} if notes else {}),
        **({"calculation": calculation} if calculation else {}),
    })

metrics = [
    ("revenue", "TOTAL_OPERATE_INCOME", "营业收入", "CNY_yi", 1e8),
    ("net_profit_parent", "PARENT_NETPROFIT", "归母净利润", "CNY_yi", 1e8),
    ("adjusted_net_profit", "DEDUCT_PARENT_NETPROFIT", "扣非归母净利润", "CNY_yi", 1e8),
    ("gross_margin", "XSMLL", "毛利率", "ratio", 100),
    ("net_margin", "XSJLL", "净利率", "ratio", 100),
    ("roe", "ROEJQ", "加权ROE", "ratio", 100),
    ("debt_to_assets", "ZCFZL", "资产负债率", "ratio", 100),
    ("cfo", "NETCASH_OPERATE", "经营现金流净额", "CNY_yi", 1e8),
    ("cfi", "NETCASH_INVEST", "投资现金流净额", "CNY_yi", 1e8),
    ("cff", "NETCASH_FINANCE", "筹资现金流净额", "CNY_yi", 1e8),
    ("capex", "CONSTRUCT_LONG_ASSET", "购建固定资产等支付现金", "CNY_yi", 1e8),
]
for y in map(str, range(2021, 2026)):
    src = inc[y] if y in inc else {}
    cfrow = cf.get(y, {})
    for metric, field, label, unit, div in metrics:
        row = cfrow if metric in {"cfo", "cfi", "cff", "capex"} else src
        val = row.get(field)
        if val is None:
            continue
        add_fact(f"F-FY{y}-{metric.upper()}", metric, f"FY{y}", round(float(val) / div, 4), unit, label, field=field)

ratio_table = {
    "2021": (0.1988, 0.0888, 0.1035, 0.4315),
    "2022": (0.2161, 0.1062, 0.1502, 0.5580),
    "2023": (0.2290, 0.1091, 0.1661, 0.5510),
    "2024": (0.2080, 0.1129, 0.1656, 0.4784),
    "2025": (0.1943, 0.0941, 0.1237, 0.4507),
}
for y, values in ratio_table.items():
    for metric, label, field, value in zip(
        ["gross_margin", "net_margin", "roe", "debt_to_assets"],
        ["毛利率", "净利率", "加权ROE", "资产负债率"],
        ["XSMLL", "XSJLL", "ROEJQ", "ZCFZL"], values,
    ):
        add_fact(f"F-FY{y}-{metric.upper()}", metric, f"FY{y}", value, "ratio", label, field=field)

# Balance sheet and calculated capital efficiency.
for y in map(str, range(2021, 2026)):
    b = bal[y]
    for metric, field, label in [
        ("total_assets", "TOTAL_ASSETS", "总资产"), ("total_liabilities", "TOTAL_LIABILITIES", "总负债"),
        ("equity_parent", "TOTAL_PARENT_EQUITY", "归母权益"), ("cash", "MONETARYFUNDS", "货币资金"),
        ("accounts_receivable", "ACCOUNTS_RECE", "应收账款"), ("inventory", "INVENTORY", "存货"),
        ("fixed_assets", "FIXED_ASSET", "固定资产"), ("construction_in_progress", "CIP", "在建工程"),
        ("intangible_assets", "INTANGIBLE_ASSET", "无形资产"), ("goodwill", "GOODWILL", "商誉"),
        ("short_term_debt", "SHORT_LOAN", "短期借款"), ("current_portion_debt", "NONCURRENT_LIAB_1YEAR", "一年内到期非流动负债"),
        ("long_term_debt", "LONG_LOAN", "长期借款"), ("bond_payable", "BOND_PAYABLE", "应付债券"),
        ("lease_liability", "LEASE_LIAB", "租赁负债"), ("accounts_payable", "ACCOUNTS_PAYABLE", "应付账款"),
        ("contract_liability", "CONTRACT_LIAB", "合同负债"), ("prepayment", "PREPAYMENT", "预付款项"),
    ]:
        v = b.get(field)
        if v is not None:
            add_fact(f"F-FY{y}-{metric.upper()}", metric, f"FY{y}", round(v / 1e8, 4), label=label, field=field)

def debt_of(b):
    return sum(float(b.get(k) or 0) for k in ["SHORT_LOAN", "NONCURRENT_LIAB_1YEAR", "LONG_LOAN", "BOND_PAYABLE", "LEASE_LIAB"])

def ic_of(b):
    return float(b.get("TOTAL_EQUITY") or 0) + debt_of(b) - float(b.get("MONETARYFUNDS") or 0)

def nopat_of(y):
    i = inc[y]
    ebit = float(i.get("OPERATE_PROFIT") or 0) + float(i.get("FINANCE_EXPENSE") or 0)
    tax_rate = float(i.get("INCOME_TAX") or 0) / float(i.get("TOTAL_PROFIT") or 1)
    return ebit * (1 - tax_rate)

for y in map(str, range(2022, 2026)):
    avg_ic = (ic_of(bal[y]) + ic_of(bal[str(int(y)-1)])) / 2 / 1e8
    nopat = nopat_of(y) / 1e8
    add_fact(f"F-FY{y}-NOPAT", "nopat", f"FY{y}", round(nopat, 3), label="税后经营利润NOPAT", source=["S-EM-FIN", "S-ANNUAL-2025"], field="OPERATE_PROFIT,FINANCE_EXPENSE,INCOME_TAX,TOTAL_PROFIT", status="calculated", calculation={"formula": "(operating_profit+finance_expense)*(1-income_tax/total_profit)", "input_fact_ids": [f"F-FY{y}-NET_PROFIT_PARENT", f"F-FY{y}-REVENUE"]})
    add_fact(f"F-FY{y}-INVESTED_CAPITAL", "invested_capital", f"FY{y}", round(avg_ic, 3), label="平均投入资本", source=["S-EM-FIN", "S-ANNUAL-2025"], field="TOTAL_EQUITY,SHORT_LOAN,NONCURRENT_LIAB_1YEAR,LONG_LOAN,BOND_PAYABLE,LEASE_LIAB,MONETARYFUNDS", status="calculated", calculation={"formula": "average(total_equity+interest_bearing_debt-cash)", "input_fact_ids": [f"F-FY{y}-EQUITY_PARENT", f"F-FY{y}-CASH", f"F-FY{str(int(y)-1)}-EQUITY_PARENT", f"F-FY{str(int(y)-1)}-CASH"]})
    add_fact(f"F-FY{y}-ROIC", "roic", f"FY{y}", round(nopat / avg_ic, 4), unit="ratio", label="ROIC=NOPAT/平均投入资本", source=["S-EM-FIN", "S-ANNUAL-2025"], status="calculated", calculation={"formula": "NOPAT / average(equity+interest-bearing debt-cash)", "input_fact_ids": [f"F-FY{y}-NOPAT", f"F-FY{y}-INVESTED_CAPITAL"]})

incr_roic = (nopat_of("2025") - nopat_of("2021")) / (ic_of(bal["2025"]) - ic_of(bal["2021"]))
add_fact("F-INCR-ROIC-2125", "incremental_roic", "FY2021-FY2025", round(incr_roic, 4), unit="ratio", label="五年增量投入资本回报率", source=["S-EM-FIN", "S-ANNUAL-2025"], status="calculated", calculation={"formula": "(NOPAT_2025-NOPAT_2021)/(IC_2025-IC_2021)", "input_fact_ids": ["F-FY2025-NOPAT", "F-FY2021-NET_PROFIT_PARENT", "F-FY2025-EQUITY_PARENT", "F-FY2021-EQUITY_PARENT"]})

# Latest quarter and share count.
for metric, field, label in [("revenue", "TOTAL_OPERATE_INCOME", "前三季营收"), ("net_profit_parent", "PARENT_NETPROFIT", "前三季归母净利"), ("adjusted_net_profit", "DEDUCT_PARENT_NETPROFIT", "前三季扣非净利"), ("cfo", "NETCASH_OPERATE", "前三季经营现金流")]:
    row = q3c if metric == "cfo" else q3
    add_fact(f"F-2026Q3-{metric.upper()}", metric, "2026Q3", round(float(row[field]) / 1e8, 4), label=label, period_type="Q3", data_date=FIN_THROUGH, disclosed="2026-10-30")
add_fact("F-SHARES-2025", "shares_outstanding", "FY2025", 1737835580, unit="shares", label="2025年末总股本", source="S-ANNUAL-2025", field="普通股股份总数")
for fid, metric, field in [
    ("F-2026Q3-CASH", "cash", "MONETARYFUNDS"), ("F-2026Q3-SHORT-DEBT", "short_term_debt", "SHORT_LOAN"),
    ("F-2026Q3-CURRENT-DEBT", "current_portion_debt", "NONCURRENT_LIAB_1YEAR"), ("F-2026Q3-LONG-DEBT", "long_term_debt", "LONG_LOAN"),
    ("F-2026Q3-LEASE", "lease_liability", "LEASE_LIAB"),
]:
    add_fact(fid, metric, "2026Q3", round(float(q3b.get(field) or 0) / 1e8, 3), period_type="Q3", data_date=FIN_THROUGH, disclosed="2026-10-30", field=field)
add_fact("F-NET-DEBT-2026Q3", "net_debt", "2026Q3", round((debt_of(q3b) - float(q3b.get("MONETARYFUNDS") or 0)) / 1e8, 3), label="有息负债减货币资金（不含应付票据）", period_type="Q3", data_date=FIN_THROUGH, disclosed="2026-10-30", source=["S-EM-FIN", "S-Q3-2026"], status="calculated", calculation={"formula": "short_loan+current_portion+long_loan+lease_liability-cash", "input_fact_ids": ["F-2026Q3-SHORT-DEBT", "F-2026Q3-CURRENT-DEBT", "F-2026Q3-LONG-DEBT", "F-2026Q3-LEASE", "F-2026Q3-CASH"]})
add_fact("F-MINORITY-2026Q3", "minority_interest", "2026Q3", round(float(q3b.get("MINORITY_EQUITY") or 0) / 1e8, 3), label="少数股东权益", period_type="Q3", data_date=FIN_THROUGH, disclosed="2026-10-30", source=["S-EM-FIN", "S-Q3-2026"])

products = [
    {"id": "P-INTERIOR", "name": "内饰功能件", "type": "汽车零部件", "use": "座舱内饰、声学与轻量化功能件，随车型平台同步开发并供货", "charging_model": "按车型定点和供货量收取零部件货款，存在年度降价安排", "evidence_period": "FY2025", "status": "confirmed", "source_ids": ["S-ANNUAL-2025"], "revenue": 96.72, "gross_margin": 0.1688},
    {"id": "P-CHASSIS", "name": "底盘系统", "type": "汽车零部件", "use": "轻量化底盘、副车架、制动/转向相关系统等", "charging_model": "平台化定点供货，按出货量结算", "evidence_period": "FY2025", "status": "confirmed", "source_ids": ["S-ANNUAL-2025"], "revenue": 87.22, "gross_margin": 0.1914},
    {"id": "P-NVH", "name": "减震系统", "type": "汽车零部件", "use": "橡胶减震、NVH相关产品", "charging_model": "按车型项目和订单供货", "evidence_period": "FY2025", "status": "confirmed", "source_ids": ["S-ANNUAL-2025"], "revenue": 42.56, "gross_margin": 0.2027},
    {"id": "P-ELECTRIC", "name": "汽车电子与热管理", "type": "汽车零部件", "use": "热管理系统、汽车电子、泵阀及相关执行器", "charging_model": "项目定点后按量产销量收费", "evidence_period": "FY2025", "status": "confirmed", "source_ids": ["S-ANNUAL-2025"], "revenue": 48.60, "gross_margin": 0.164},
    {"id": "P-ROBOT", "name": "机器人执行器", "type": "期权型新业务", "use": "人形机器人电驱/执行器相关部件，已设立事业部并送样或小批量供货", "charging_model": "目前以样品、小批量订单为主，尚未形成规模利润", "evidence_period": "FY2025/H1 2026", "status": "confirmed", "source_ids": ["S-ANNUAL-2025"], "revenue": 0.14, "revenue_share": 0.00046, "gross_margin": 0.2825},
]
relationships = [
    {"id": "REL-OEM", "relation": "customer", "subject": "拓普集团", "counterparty": "赛力斯、小米、小鹏、比亚迪、奇瑞、宝马、Ford、GM、Stellantis、RIVIAN等年报列示品牌；前五名客户名称未披露", "evidence_period": "FY2025", "status": "confirmed", "source_ids": ["S-ANNUAL-2025"], "concentration": "前五名客户销售额194.615亿元，占65.79%"},
    {"id": "REL-SUPPLIER", "relation": "supplier", "subject": "拓普集团", "counterparty": "钢材、铝材、橡胶、电子元器件及加工服务供应商；前五名名称未披露", "evidence_period": "FY2025", "status": "confirmed", "source_ids": ["S-ANNUAL-2025"], "concentration": "前五名供应商采购额37.906亿元，占20.48%"},
    {"id": "REL-WUHU", "relation": "partner", "subject": "拓普集团", "counterparty": "芜湖长鹏汽车部件有限公司（现芜湖拓普）", "evidence_period": "2025-03至2025-05", "status": "confirmed", "source_ids": ["S-ACQ-WHUHU"], "amount": "授权收购价不超过3.3亿元；2025-05-12完成交割"},
]

insider = [
    {"id": "INS-HAO-2024Q1", "person": "邬好年", "role": "director", "action": "increase", "nature": "active", "status": "completed", "shares": 1367300, "executed_from": "2023-12-21", "executed_at": "2024-03-20", "disclosed_at": "2024-03-21", "source_ids": ["S-INS-HAO-2024", "S-EM-INS"], "amount_cny": 99976788, "note": "副董事长；成交金额9997.68万元。"},
    {"id": "INS-WU-PAISHE-2024H1", "person": "邬建树、宁波派舍置业有限公司", "role": "actual_controller", "action": "increase", "nature": "active", "status": "completed", "shares": 2508400, "executed_from": "2024-01-03", "executed_at": "2024-07-02", "disclosed_at": "2024-07-03", "source_ids": ["S-INS-WU-2024", "S-EM-INS"], "amount_cny": 168274100.72, "note": "邬建树增持106.33万股、均价65.91元；派舍置业增持144.51万股、均价67.95元。"},
    {"id": "INS-WU-2025Q3", "person": "邬建树", "role": "actual_controller", "action": "decrease", "nature": "active", "status": "completed", "shares": 2998262, "executed_from": "2025-09-01", "executed_at": "2025-09-10", "disclosed_at": "2025-09-18", "source_ids": ["S-INS-2025", "S-EM-INS"], "amount_cny": 215037000, "note": "价格区间62.81–73.03元，金额约2.150亿元；减持计划提前终止。"},
    {"id": "INS-HAO-2025Q3", "person": "邬好年", "role": "director", "action": "decrease", "nature": "active", "status": "completed", "shares": 495300, "executed_from": "2025-08-29", "executed_at": "2025-08-29", "disclosed_at": "2025-09-18", "source_ids": ["S-INS-2025", "S-EM-INS"], "amount_cny": 31118560.04, "note": "价格区间62.49–63.83元。"},
    {"id": "INS-CONCERT-2025Q3", "person": "宁波筑悦、宁波派舍等一致行动主体", "role": "acting_in_concert", "action": "decrease", "nature": "active", "status": "completed", "shares": 9936459, "executed_from": "2025-08-29", "executed_at": "2025-09-10", "disclosed_at": "2025-09-18", "source_ids": ["S-INS-2025", "S-EM-INS"], "note": "与邬建树、邬好年合计减持13430021股；该笔为合计数扣减两名自然人后的一致行动主体部分，明细以权益变动公告为准。"},
]

assumptions = [
    {"id": "A-RF-CN", "name": "中国10年期国债收益率约1.55%", "scenario": "all", "metric": "risk_free_rate_cn", "value": 0.0155, "basis": "2026-12-25中债曲线；用户机会成本可配置美元资产，不能仅用中国低利率。", "source_ids": ["S-CN10Y"]},
    {"id": "A-RF-US", "name": "美国10年期国债收益率约5.03%-5.04%", "scenario": "all", "metric": "risk_free_rate_us", "value": 0.0504, "basis": "取中美长期国债较高者作为无风险机会成本下限。", "source_ids": ["S-US10Y"]},
    {"id": "A-WACC-BEAR", "name": "悲观WACC 11.0%", "scenario": "bear", "metric": "wacc", "value": 0.11, "basis": "美债利率上限叠加业务周期、客户集中、年降和资本开支风险溢价。", "source_ids": ["S-US10Y", "S-INDUSTRY-MARGIN"]},
    {"id": "A-WACC-BASE", "name": "基准WACC 10.5%", "scenario": "base", "metric": "wacc", "value": 0.105, "basis": "较高无风险利率加约5.5pp股权与经营风险溢价。", "source_ids": ["S-US10Y", "S-INDUSTRY-MARGIN"]},
    {"id": "A-WACC-BULL", "name": "乐观WACC 10.0%", "scenario": "bull", "metric": "wacc", "value": 0.10, "basis": "客户平台化与现金流改善降低风险溢价，但仍不低于美元长期利率。", "source_ids": ["S-US10Y", "S-ANNUAL-2025"]},
    {"id": "A-G-BEAR", "name": "悲观永续增长2.0%", "scenario": "bear", "metric": "terminal_growth", "value": 0.02, "basis": "价格年降和总量波动下仅保留弱于名义GDP的永续增长。", "source_ids": ["S-MIIT-202611"]},
    {"id": "A-G-BASE", "name": "基准永续增长2.5%", "scenario": "base", "metric": "terminal_growth", "value": 0.025, "basis": "新能源渗透率继续提升但行业进入存量竞争。", "source_ids": ["S-MIIT-202611"]},
    {"id": "A-G-BULL", "name": "乐观永续增长3.0%", "scenario": "bull", "metric": "terminal_growth", "value": 0.03, "basis": "机器人、热管理和全球化平台贡献第二曲线，但不给予超过长期名义增长的永续假设。", "source_ids": ["S-ANNUAL-2025"]},
]

# FCFF in CNY yi. Explicit forecast is a conservative margin-recovery path, not company guidance.
scenarios = {
    "bear": {"probability": 0.30, "discount_rate": 0.11, "wacc": 0.11, "g": 0.02, "cash_flows": [12.0, 14.0, 17.0, 20.0, 23.0], "next_cash_flow": 23.0 * 1.02},
    "base": {"probability": 0.50, "discount_rate": 0.105, "wacc": 0.105, "g": 0.025, "cash_flows": [16.0, 20.9, 27.8, 34.5, 39.5], "next_cash_flow": 39.5 * 1.025},
    "bull": {"probability": 0.20, "discount_rate": 0.10, "wacc": 0.10, "g": 0.03, "cash_flows": [19.0, 26.0, 35.0, 44.0, 52.0], "next_cash_flow": 52.0 * 1.03},
}
for key, sc in scenarios.items():
    sc["cash_flows"] = [{"years": i + 1, "amount": v} for i, v in enumerate(sc["cash_flows"])]
    sc["terminal"] = {"type": "perpetuity", "growth_rate": sc["g"], "next_cash_flow": sc["next_cash_flow"]}
    sc["equity_adjustments"] = [
        {"name": "减：净债务及租赁负债口径", "kind": "debt", "amount": -12.752, "basis": "2026-09-30短期借款39.122亿元、一年内到期非流动负债7.077亿元、长期借款7.480亿元、租赁负债4.142亿元，减货币资金45.069亿元；应付票据作为经营负债未计入。"},
        {"name": "减：少数股东权益", "kind": "other_claim", "amount": -0.37, "basis": "2026-09-30少数股东权益约0.37亿元。"},
    ]

pack = {
    "schema_version": "1.0.0",
    "research": {
        "company_name": "宁波拓普集团股份有限公司", "name": "宁波拓普集团股份有限公司", "ticker": "601689", "exchange": "SSE", "security_class": "A_share",
        "as_of_date": AS_OF, "financials_through": FIN_THROUGH, "market_data_as_of": "2026-12-25T15:00:00+08:00",
        "listed_at": "2015-12-31", "delivery_mode": "complete", "currency": "CNY", "unit": "CNY_yi", "accounting_standard": "CAS",
        "financial_history_note": "使用2021-2025五个完整财年及2026年前三季；2025年可转债已完成转股/赎回，年末应付债券为0。",
    },
    "quote": {"ticker": "601689", "exchange": "SSE", "security_class": "A_share", "currency": "CNY", "price": 50.94, "market_cap": 88525000000.0, "pe_ttm": 35.7738, "pb": 3.5779, "as_of": "2026-12-25T15:00:00+08:00", "source_ids": ["S-QUOTE"]},
    "sources": sources,
    "facts": facts,
    "products": products,
    "relationships": relationships,
    "insider_transactions": insider,
    "insider_coverage": {
        "status": "complete", "start_date": "2023-12-21", "end_date": AS_OF,
        "source_ids": ["S-EM-INS", "S-INS-HAO-2024", "S-INS-WU-2024", "S-INS-2025"],
        "insider_directions": ["increase", "decrease"],
        "statement": "已核验2023-12-21至2026-12-28控制层及一致行动人主要主动交易；2021-12至2023-12中旬未用于绝对零交易结论。",
    },
    "assumptions": assumptions,
    "conflicts": [
        {"topic": "2025年末应付债券口径", "source_ids": ["S-EM-FIN", "S-ANNUAL-2025"], "resolution_status": "resolved", "resolution": "东财2025年末BOND_PAYABLE为空，年报显示拓普转债2025年3月完成赎回/转股、期末余额为0；25.135亿元为2024年末余额。"},
        {"topic": "匿名客户A与特斯拉关系", "source_ids": ["S-ANNUAL-2025"], "resolution_status": "resolved", "resolution": "年报未披露前五名客户名称，报告不把匿名A客户直接写成特斯拉，也不把匿名代号作为已核验客户关系。"},
    ],
    "moat": {"tier": "比较窄", "franchise": False, "direction": "收窄", "upgrade_conditions": "连续两年毛利率和ROIC回升、客户年降压力被高附加值产品抵消，且机器人/热管理形成可验证的规模收入与超额利润。", "downgrade_conditions": "毛利率继续下行、增量资本回报低于WACC、资本开支无法转化为订单和现金流，或主要客户份额流失。"},
    "valuation": {
        "ticker": "601689", "exchange": "SSE", "security_class": "A_share", "as_of_date": AS_OF,
        "currency": "CNY", "unit": "CNY_yi", "method": "fcff", "benchmark_scenario": "base",
        "required_discount": 0.25, "margin_basis": "客户年降、资本开支和新项目延期使远期FCF兑现不确定性高，且当前估值隐含较高机器人/成长预期；采用25%安全边际。",
        "market_cap": 885.25, "net_debt": 12.752, "minority_interest": 0.37, "shares": 17.3783558,
        "scenarios": scenarios,
        "probabilities": {"bear": 0.30, "base": 0.50, "bull": 0.20},
    },
    "price_assessment": {
        "verdict": "unattractive",
        "reason": "三情景概率加权权益价值约375.5亿元，低于2026-12-25总市值885.25亿元；基准情景25%安全边际对应的观察市值约295.0亿元。当前价格缺乏安全边际，机器人期权尚不足以按已兑现主业利润定价。",
    },
    "institution_forecasts": [],
    "forecast_gaps": {"status": "limited", "sample_count": 0, "note": "东财一致预测接口未取得有效同口径样本，不把单家券商点评作为一致预期。"},
}

out = BASE / "facts.json"
out.write_text(json.dumps(pack, ensure_ascii=False, indent=2) + "\n")
print(f"wrote {out} with {len(facts)} facts, {len(sources)} sources")
