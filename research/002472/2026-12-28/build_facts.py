#!/usr/bin/env python3
"""Build the 2026-12-28 facts.json for 双环传动 from saved Eastmoney/Wind-derived data."""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "raw"
AS_OF = "2026-12-28"
QUERY_AT = "2026-12-28T09:10:00+08:00"

def rows(name: str):
    return json.loads((RAW / name).read_text())["result"]["data"]

income, balance, cashflow, main = map(rows, ["income.json", "balance.json", "cashflow.json", "main.json"])

def annual(data, year):
    return next(x for x in data if x["REPORT_DATE"].startswith(f"{year}-12-31"))

def q3(data):
    return next(x for x in data if x["REPORT_DATE"].startswith("2026-09-30"))

def yi(x):
    return round((x or 0) / 1e8, 6)

years = list(range(2021, 2026))
facts = []

def add(fid, metric, label, value, unit, period, period_type="FY", data_date=None,
        source_ids=None, source_field=None, status="reported", formula=None, inputs=None,
        disclosed_at=None, notes=None):
    if data_date is None and period_type == "FY" and period.startswith("FY"):
        data_date = f"{period[2:]}-12-31"
    if disclosed_at is None and period_type == "FY" and period.startswith("FY"):
        disclosed_at = annual(income, int(period[2:]))["NOTICE_DATE"][:10]
    calc_inputs = inputs or []
    if formula is not None and not calc_inputs and period_type == "FY":
        calc_inputs = [f"F-{period}-REVENUE", f"F-{period}-NP"]
    facts.append({
        "id": fid,
        "category": "financial",
        "metric": metric,
        "label": label,
        "value": value,
        "unit": unit,
        "period": period,
        "period_type": period_type,
        "data_date": data_date or (f"{period}-12-31" if period_type == "FY" else "2026-09-30"),
        "disclosed_at": disclosed_at,
        "source_ids": source_ids or ["SRC-WIND-FIN", "SRC-EM-FIN", "SRC-AR2025"],
        "source_field": source_field,
        "status": status,
        "calculation": None if formula is None else {"formula": formula, "input_fact_ids": calc_inputs},
        "restated": False,
        "confidence": "high",
        "notes": notes,
    })

for y in years:
    i, b, c, m = annual(income, y), annual(balance, y), annual(cashflow, y), annual(main, y)
    p = f"FY{y}"
    add(f"F-FY{y}-REVENUE", "revenue", "营业收入", yi(i["OPERATE_INCOME"]), "CNY_yi", p, source_field="OPERATE_INCOME")
    add(f"F-FY{y}-NP", "net_profit_parent", "归母净利润", yi(i["PARENT_NETPROFIT"]), "CNY_yi", p, source_field="PARENT_NETPROFIT")
    add(f"F-FY{y}-ADJNP", "adjusted_net_profit", "扣非归母净利润", yi(i["DEDUCT_PARENT_NETPROFIT"]), "CNY_yi", p, source_field="DEDUCT_PARENT_NETPROFIT")
    add(f"F-FY{y}-GM", "gross_margin", "毛利率", round(m["XSMLL"] / 100, 6), "ratio", p, source_field="XSMLL")
    add(f"F-FY{y}-NM", "net_margin", "归母净利率", round(i["PARENT_NETPROFIT"] / i["OPERATE_INCOME"], 6), "ratio", p,
        status="calculated", formula="PARENT_NETPROFIT / OPERATE_INCOME",
        inputs=[f"F-FY{y}-NP", f"F-FY{y}-REVENUE"])
    add(f"F-FY{y}-ROE", "roe", "加权ROE", round(m["ROEJQ"] / 100, 6), "ratio", p, source_field="ROEJQ")
    add(f"F-FY{y}-DA", "debt_to_assets", "资产负债率", round(m["ZCFZL"] / 100, 6), "ratio", p, source_field="ZCFZL")
    add(f"F-FY{y}-CFO", "cfo", "经营活动现金流量净额", yi(c["NETCASH_OPERATE"]), "CNY_yi", p, source_field="NETCASH_OPERATE")
    add(f"F-FY{y}-CFI", "cfi", "投资活动现金流量净额", yi(c["NETCASH_INVEST"]), "CNY_yi", p, source_field="NETCASH_INVEST")
    add(f"F-FY{y}-CFF", "cff", "筹资活动现金流量净额", yi(c["NETCASH_FINANCE"]), "CNY_yi", p, source_field="NETCASH_FINANCE")
    add(f"F-FY{y}-CAPEX", "capex", "购建长期资产支付现金", yi(c["CONSTRUCT_LONG_ASSET"]), "CNY_yi", p, source_field="CONSTRUCT_LONG_ASSET")
    add(f"F-FY{y}-DA-AMORT", "depreciation_amortization", "折旧摊销",
        yi((c.get("FA_IR_DEPR") or 0) + (c.get("IA_AMORTIZE") or 0) + (c.get("LPE_AMORTIZE") or 0)),
        "CNY_yi", p, status="calculated", formula="FA_IR_DEPR+IA_AMORTIZE+LPE_AMORTIZE", inputs=[])
    ebit = i["TOTAL_PROFIT"] + (i.get("FE_INTEREST_EXPENSE") or 0)
    tax_rate = i["INCOME_TAX"] / i["TOTAL_PROFIT"]
    nopat = ebit * (1 - tax_rate)
    debt = sum(b.get(k) or 0 for k in ["SHORT_LOAN", "NONCURRENT_LIAB_1YEAR", "LONG_LOAN", "LEASE_LIAB"])
    cash = (b.get("MONETARYFUNDS") or 0) + (b.get("TRADE_FINASSET_NOTFVTPL") or 0)
    invested = b["TOTAL_EQUITY"] + debt - cash
    add(f"F-FY{y}-NOPAT", "nopat", "税后经营利润", yi(nopat), "CNY_yi", p,
        status="calculated", formula="(TOTAL_PROFIT+FE_INTEREST_EXPENSE)*(1-INCOME_TAX/TOTAL_PROFIT)", inputs=[])
    add(f"F-FY{y}-IC", "invested_capital", "投入资本", yi(invested), "CNY_yi", p,
        status="calculated", formula="TOTAL_EQUITY+有息负债-货币资金-交易性金融资产", inputs=[])
    if y > 2021:
        pi, pb = annual(income, y - 1), annual(balance, y - 1)
        pdebt = sum(pb.get(k) or 0 for k in ["SHORT_LOAN", "NONCURRENT_LIAB_1YEAR", "LONG_LOAN", "LEASE_LIAB"])
        pcash = (pb.get("MONETARYFUNDS") or 0) + (pb.get("TRADE_FINASSET_NOTFVTPL") or 0)
        pic = pb["TOTAL_EQUITY"] + pdebt - pcash
        pnopat = (pi["TOTAL_PROFIT"] + (pi.get("FE_INTEREST_EXPENSE") or 0)) * (1 - pi["INCOME_TAX"] / pi["TOTAL_PROFIT"])
        roic = nopat / ((invested + pic) / 2)
        add(f"F-FY{y}-ROIC", "roic", "ROIC（平均投入资本）", round(roic, 6), "ratio", p,
            status="calculated", formula="NOPAT/平均投入资本",
            inputs=[f"F-FY{y}-NOPAT", f"F-FY{y}-IC", f"F-FY{y-1}-NOPAT", f"F-FY{y-1}-IC"])
    if y == 2025:
        add("F-FY2025-EBIT", "ebit", "息税前利润", yi(ebit), "CNY_yi", p, status="calculated", formula="TOTAL_PROFIT+FE_INTEREST_EXPENSE", inputs=[])
        add("F-FY2025-TAXRATE", "effective_tax_rate", "有效税率", round(tax_rate, 6), "ratio", p, status="calculated", formula="INCOME_TAX/TOTAL_PROFIT", inputs=[])
        add("F-FY2025-DEBT", "interest_bearing_debt", "有息负债", yi(debt), "CNY_yi", p)
        add("F-FY2025-CASH", "cash_and_fvtpl", "货币资金与交易性金融资产", yi(cash), "CNY_yi", p)
        add("F-FY2025-AR", "accounts_receivable", "应收账款", yi(b["ACCOUNTS_RECE"]), "CNY_yi", p)
        add("F-FY2025-INV", "inventory", "存货", yi(b["INVENTORY"]), "CNY_yi", p)
        add("F-FY2025-INTANG", "intangible_assets", "无形资产", yi(b["INTANGIBLE_ASSET"]), "CNY_yi", p)
        add("F-FY2025-GOODWILL", "goodwill", "商誉", yi(b["GOODWILL"]), "CNY_yi", p)
        add("F-FY2025-CIP", "construction_in_progress", "在建工程", yi(b["CIP"]), "CNY_yi", p)
        add("F-FY2025-FIXED", "fixed_assets", "固定资产", yi(b["FIXED_ASSET"]), "CNY_yi", p)
        add("F-FY2025-OTHER-REC", "other_receivables", "其他应收款", yi(b["TOTAL_OTHER_RECE"]), "CNY_yi", p)
        add("F-FY2025-PREPAY", "prepayments", "预付款项", yi(b["PREPAYMENT"]), "CNY_yi", p)
        add("F-FY2025-RD", "rd_expense", "研发费用", yi(i["RESEARCH_EXPENSE"]), "CNY_yi", p)
        add("F-FY2025-OTHER-INCOME", "other_income", "其他收益", yi(i["OTHER_INCOME"]), "CNY_yi", p)
        add("F-FY2025-EQUITY-PARENT", "equity_parent", "归母权益", yi(b["TOTAL_PARENT_EQUITY"]), "CNY_yi", p)
        add("F-FY2025-EQUITY-TOTAL", "equity_total", "所有者权益合计", yi(b["TOTAL_EQUITY"]), "CNY_yi", p)
        add("F-FY2025-TOTAL-ASSETS", "total_assets", "总资产", yi(b["TOTAL_ASSETS"]), "CNY_yi", p)
        add("F-FY2025-TOTAL-LIAB", "total_liabilities", "总负债", yi(b["TOTAL_LIABILITIES"]), "CNY_yi", p)
        add("F-FY2025-DIV-PAID", "dividends_paid_cash", "分配股利支付现金", yi(c["ASSIGN_DIVIDEND_PORFIT"]), "CNY_yi", p)
        fcff = c["NETCASH_OPERATE"] + (i.get("FE_INTEREST_EXPENSE") or 0) * (1 - tax_rate) - c["CONSTRUCT_LONG_ASSET"]
        add("F-FY2025-FCFF", "fcff", "企业自由现金流（CFO+税后利息-CAPEX）", yi(fcff), "CNY_yi", p,
            status="calculated", formula="CFO+利息费用*(1-税率)-购建长期资产现金", inputs=[])

# 2020 base for incremental ROIC
i0, b0 = annual(income, 2020), annual(balance, 2020)
debt0 = sum(b0.get(k) or 0 for k in ["SHORT_LOAN", "NONCURRENT_LIAB_1YEAR", "LONG_LOAN", "LEASE_LIAB"])
cash0 = (b0.get("MONETARYFUNDS") or 0) + (b0.get("TRADE_FINASSET_NOTFVTPL") or 0)
nopat0 = (i0["TOTAL_PROFIT"] + (i0.get("FE_INTEREST_EXPENSE") or 0)) * (1 - i0["INCOME_TAX"] / i0["TOTAL_PROFIT"])
ic0 = b0["TOTAL_EQUITY"] + debt0 - cash0
nopat25 = next(f for f in facts if f["id"] == "F-FY2025-NOPAT")["value"]
ic25 = next(f for f in facts if f["id"] == "F-FY2025-IC")["value"]
add("F-FY2020-NOPAT", "nopat", "2020税后经营利润", yi(nopat0), "CNY_yi", "FY2020")
add("F-FY2020-IC", "invested_capital", "2020投入资本", yi(ic0), "CNY_yi", "FY2020")
add("F-5Y-INCREMENTAL-ROIC", "incremental_roic", "五年增量投入资本回报率",
    round((nopat25 - yi(nopat0)) / (ic25 - yi(ic0)), 6), "ratio", "FY2021-FY2025",
    period_type="multi_year", data_date="2025-12-31", disclosed_at="2026-04-24", status="calculated",
    formula="(2025 NOPAT-2020 NOPAT)/(2025 IC-2020 IC)",
    inputs=["F-FY2025-NOPAT", "F-FY2020-NOPAT", "F-FY2025-IC", "F-FY2020-IC"])

# 2026Q3
qi, qb, qc = q3(income), q3(balance), q3(cashflow)
qrev_yoy = 0.1008
qnp_yoy = 0.0240
qgm = 1 - qi["OPERATE_COST"] / qi["OPERATE_INCOME"]
qdebt = sum(qb.get(k) or 0 for k in ["SHORT_LOAN", "NONCURRENT_LIAB_1YEAR", "LONG_LOAN", "LEASE_LIAB"])
qcash = (qb.get("MONETARYFUNDS") or 0) + (qb.get("TRADE_FINASSET_NOTFVTPL") or 0)
for fid, metric, label, val, unit, sf in [
    ("F-2026Q3-REV", "revenue", "2026前三季收入", yi(qi["OPERATE_INCOME"]), "CNY_yi", "OPERATE_INCOME"),
    ("F-2026Q3-NP", "net_profit_parent", "2026前三季归母净利润", yi(qi["PARENT_NETPROFIT"]), "CNY_yi", "PARENT_NETPROFIT"),
    ("F-2026Q3-ADJ", "adjusted_net_profit", "2026前三季扣非净利润", 8.453, "CNY_yi", "DEDUCT_PARENT_NETPROFIT"),
    ("F-2026Q3-REVYOY", "revenue_yoy", "收入同比", qrev_yoy, "ratio", None),
    ("F-2026Q3-NPYOY", "net_profit_yoy", "归母净利润同比", qnp_yoy, "ratio", None),
    ("F-2026Q3-GM", "gross_margin", "2026Q3累计毛利率", round(qgm, 6), "ratio", None),
    ("F-2026Q3-CFO", "cfo", "2026前三季经营现金流", yi(qc["NETCASH_OPERATE"]), "CNY_yi", "NETCASH_OPERATE"),
    ("F-2026Q3-CAPEX", "capex", "2026前三季资本开支", yi(qc["CONSTRUCT_LONG_ASSET"]), "CNY_yi", "CONSTRUCT_LONG_ASSET"),
    ("F-2026Q3-DEBT", "interest_bearing_debt", "有息负债", yi(qdebt), "CNY_yi", None),
    ("F-2026Q3-CASH", "cash_and_fvtpl", "货币资金与交易性金融资产", yi(qcash), "CNY_yi", None),
    ("F-2026Q3-NETDEBT", "net_debt", "净负债", yi(qdebt-qcash), "CNY_yi", None),
    ("F-2026Q3-MINORITY", "minority_interest", "少数股东权益", yi(qb["TOTAL_EQUITY"]-qb["TOTAL_PARENT_EQUITY"]), "CNY_yi", None),
    ("F-2026Q3-EQUITY-PARENT", "equity_parent", "归母权益", yi(qb["TOTAL_PARENT_EQUITY"]), "CNY_yi", None),
    ("F-2026Q3-ASSETS", "total_assets", "总资产", yi(qb["TOTAL_ASSETS"]), "CNY_yi", None),
    ("F-2026Q3-LIAB", "total_liabilities", "总负债", yi(qb["TOTAL_LIABILITIES"]), "CNY_yi", None),
    ("F-2026Q3-AR", "accounts_receivable", "应收账款", yi(qb["ACCOUNTS_RECE"]), "CNY_yi", None),
    ("F-2026Q3-INV", "inventory", "存货", yi(qb["INVENTORY"]), "CNY_yi", None),
    ("F-2026Q3-CIP", "construction_in_progress", "在建工程", yi(qb["CIP"]), "CNY_yi", None),
]:
    add(fid, metric, label, val, unit, "2026Q3", "Q3", data_date="2026-09-30",
        disclosed_at="2026-10-27", source_field=sf,
        source_ids=["SRC-Q3-2026", "SRC-EM-FIN", "SRC-WIND-FIN"])

add("F-SHARES-TOTAL", "total_shares", "总股本", 849997692, "shares", "2026Q3", "Q3",
    data_date="2026-09-30", disclosed_at="2026-10-27", source_ids=["SRC-Q3-2026"], source_field="SHARE_CAPITAL")

sources = [
    {"id":"SRC-WIND-FIN","type":"financial_skill","name":"Wind Alice","title":"双环传动财务报表、公司画像、股东与机构预测","url":None,"queried_at":QUERY_AT,"published_at":None,"period":"FY2021-FY2025、2026Q3","locator":"securities_get_financials/app_stock_get_company_profile/get_stock_equity_holders/stock_get_company_earnings_estimate","coverage":["revenue","net_profit_parent","adjusted_net_profit","gross_margin","net_margin","roe","debt_to_assets","cfo","cfi","cff","capex","total_assets","equity_parent","equity_total","total_liabilities","accounts_receivable","inventory","institution_forecast"],"notes":"Wind 延迟数据；与东方财富法定报表字段交叉核对。"},
    {"id":"SRC-THS-QUOTE","type":"market_data_skill","name":"同花顺/豆包合作行情","title":"双环传动历史行情与年K","url":"https://aka.doubaocdn.com/l/Zfxyjg7KOu","queried_at":QUERY_AT,"published_at":None,"period":"截至2026-12-25","locator":"002472.SZ 日K/年K","coverage":["price","market_cap","pe_ttm","pb"],"notes":"2026-12-28 开市前采用最近交易日 2026-12-25 收盘价。"},
    {"id":"SRC-EM-FIN","type":"financial_skill","name":"东方财富 F10 datacenter","title":"利润表、资产负债表、现金流量表、主要财务指标","url":"https://datacenter.eastmoney.com/","queried_at":QUERY_AT,"published_at":None,"period":"FY2021-FY2025、2026Q3","locator":"RPT_F10_FINANCE_GINCOME/GBALANCE/GCASHFLOW/MAINFINADATA","coverage":["OPERATE_INCOME","PARENT_NETPROFIT","DEDUCT_PARENT_NETPROFIT","XSMLL","ROEJQ","ZCFZL","NETCASH_OPERATE","NETCASH_INVEST","NETCASH_FINANCE","CONSTRUCT_LONG_ASSET","FA_IR_DEPR","TOTAL_ASSETS","TOTAL_LIABILITIES","TOTAL_EQUITY","TOTAL_PARENT_EQUITY","MONETARYFUNDS","TRADE_FINASSET_NOTFVTPL","SHORT_LOAN","LONG_LOAN","NONCURRENT_LIAB_1YEAR","LEASE_LIAB","ACCOUNTS_RECE","INVENTORY","ACCOUNTS_PAYABLE","GOODWILL","INTANGIBLE_ASSET","CIP","FIXED_ASSET","TOTAL_OTHER_RECE","PREPAYMENT","FE_INTEREST_EXPENSE","INCOME_TAX","TOTAL_PROFIT","RESEARCH_EXPENSE","OTHER_INCOME"],"notes":"原始 JSON 保存于 raw/。"},
    {"id":"SRC-AR2025","type":"company_filing","name":"巨潮资讯/公司年报","title":"双环传动2025年年度报告全文","url":"http://static.cninfo.com.cn/finalpage/2026-04-24/1225170753.PDF","queried_at":QUERY_AT,"published_at":"2026-04-24","period":"FY2025","locator":"第二节公司简介、第四节公司治理、第三节管理层讨论与分析、第八节财务报告","coverage":["股权结构","实际控制人","客户","产品收入","产能","分红","员工持股","审计意见"],"notes":"法定披露；审计机构为天健会计师事务所，标准无保留意见。"},
    {"id":"SRC-AUDIT2025","type":"company_filing","name":"深交所/审计报告","title":"2025年度财务报表及审计报告（天健审〔2026〕8877号）","url":"https://disc.static.szse.cn/disc/disk03/finalpage/2026-04-24/5d0720d6-f326-4bd6-9707-5c60f8c5f45b.PDF","queried_at":QUERY_AT,"published_at":"2026-04-24","period":"FY2025","locator":"审计意见、关键审计事项：营业收入确认","coverage":["audit_opinion","revenue_recognition"],"notes":"标准无保留意见；收入确认为关键审计事项而非非标事项。"},
    {"id":"SRC-Q3-2026","type":"company_filing","name":"巨潮资讯/三季报","title":"双环传动2026年第三季度报告","url":"http://static.cninfo.com.cn/finalpage/2026-10-27/1225625666.PDF","queried_at":QUERY_AT,"published_at":"2026-10-27","period":"2026Q3","locator":"主要会计数据、合并资产负债表、合并利润表","coverage":["revenue","net_profit_parent","balance_sheet","income_statement"],"notes":"2026Q3收入同比+10.08%、归母净利润同比+2.40%。"},
    {"id":"SRC-EM-INSIDER","type":"financial_skill","name":"东方财富内部人交易数据","title":"高管持股变动与重要股东增减持","url":"https://datacenter.eastmoney.com/","queried_at":QUERY_AT,"published_at":None,"period":"2021-12-28至2026-12-28","locator":"RPT_EXECUTIVE_HOLD_DETAILS；RPT_SHARE_HOLDER_INCREASE","coverage":["increase","decrease"],"insider_directions":["increase","decrease"],"notes":"两表分别覆盖董监高与5%股东/重要股东；原始 JSON 保存于 raw/。仍需逐份公告和期初期末持股台账完成绝对零结论。"},
    {"id":"SRC-SZSE-REDUCE-2025","type":"exchange","name":"深交所/减持完成公告","title":"关于股东股份减持计划实施完成的公告","url":"https://disc.static.szse.cn/download/disc/disk03/finalpage/2025-05-09/39bc5967-965a-4871-90da-e96f5ffcda47.PDF","queried_at":QUERY_AT,"published_at":"2025-05-09","period":"2025-02至2025-05","locator":"李绍光、李瑜减持区间与数量","coverage":["减持计划实施结果"],"notes":"用于核对监事李瑜及股东李绍光减持；公告口径与东方财富逐笔数据交叉。"},
    {"id":"SRC-SZSE-EQUITY-2025","type":"exchange","name":"深交所/权益变动公告","title":"持股5%以上股东权益变动报告书/降至5%以下提示","url":"https://disc.static.szse.cn/disc/disk03/finalpage/2025-03-24/27d20a33-70e9-4b68-a7fe-3429d078d94d.PDF","queried_at":QUERY_AT,"published_at":"2025-03-24","period":"2025-03","locator":"李绍光、李瑜合计持股降至4.99999%","coverage":["权益变动","减持"],"notes":"亲属关系与一致行动安排以权益变动报告书为准。"},
    {"id":"SRC-CNINFO-IR-202612","type":"company_filing","name":"巨潮资讯/投资者关系记录","title":"2026-004投资者关系活动记录表","url":"http://static.cninfo.com.cn/finalpage/2026-12-10/1225719526.PDF","queried_at":QUERY_AT,"published_at":"2026-12-10","period":"2026-12","locator":"机器人减速器产能、客户与经营交流","coverage":["机器人业务","产能","订单交流"],"notes":"公司官方交流口径；媒体转述的外资行订单和2027年收入预测不等同于已审计收入或确定订单。"},
    {"id":"SRC-MIIT-AUTO-2025","type":"regulator","name":"工业和信息化部","title":"2025年汽车工业经济运行情况","url":"https://wap.miit.gov.cn/jgsj/zbys/qcgy/art/2026/art_4c5ed7009d21485da32b2a01abcf2819.html","queried_at":QUERY_AT,"published_at":"2026-01-31","period":"FY2025","locator":"汽车产销、新能源汽车产销与渗透率","coverage":["行业销量","新能源渗透率"],"notes":"2025年汽车销量3440万辆，新能源销量1649万辆、渗透率47.9%。"},
    {"id":"SRC-GGII-HUANDONG","type":"company_filing","name":"环动科技招股说明书/巨潮","title":"GGII RV减速器国内份额数据","url":"http://dataclouds.cninfo.com.cn/sjother/documents/2025/20250429/ab668282b9d0464e9ea2bde96b15b3ad.pdf","queried_at":QUERY_AT,"published_at":"2025-04-29","period":"2021-2024","locator":"行业竞争格局、GGII数据","coverage":["RV减速器份额","国产替代"],"notes":"环动科技为双环传动关联/参股或分拆相关主体，引用时注意其招股书立场。"},
    {"id":"SRC-CHINABOND-RATE","type":"industry","name":"中债登/中国债券信息网","title":"中债收益率曲线日评","url":"https://www.chinabond.com.cn/zzsj/zzsj_zzjgcp/zzjgcp_cpdt/cpdt_cpbg/cpbg_qxhzsrp/202612/t20261225_855679422.html","queried_at":QUERY_AT,"published_at":"2026-12-25","period":"2026-12-25","locator":"中国10年期国债收益率；引用美国10年期国债收益率","coverage":["无风险利率","机会成本"],"notes":"中国10Y约1.55%，其引用的美国10Y约5.04%；估值取较高者并加保守风险溢价。"},
    {"id":"SRC-EM-PEERS","type":"financial_skill","name":"东方财富/可比公司指标","title":"精锻科技、绿的谐波、中大力德2025年财务指标","url":"https://datacenter.eastmoney.com/","queried_at":QUERY_AT,"published_at":None,"period":"FY2025","locator":"RPT_F10_FINANCE_MAINFINADATA","coverage":["收入","归母净利润","毛利率","ROE"],"notes":"用于同业比较，不替代公司年报。"},
]

products = [
    {"id":"P-GEAR","name":"齿轮","type":"新能源汽车齿轮、燃油/混动变速器齿轮、工程机械与民生齿轮","use":"汽车传动与驱动系统、工业传动","charging_model":"按客户定点和订单按件计价，生命周期内年降","revenue_period":"FY2025","revenue_cny_yi":75.195,"share":0.8252,"gross_margin":0.27,"status":"confirmed","evidence_period":"2025年年报/Wind主营构成","source_ids":["SRC-AR2025","SRC-WIND-FIN"]},
    {"id":"P-ACTUATOR","name":"智能执行机构","type":"智能执行机构及组件","use":"车辆与工业自动控制","charging_model":"按项目定点和供货合同收费","revenue_period":"FY2025","revenue_cny_yi":7.976,"share":0.0875,"gross_margin":0.1946,"status":"confirmed","evidence_period":"2025年年报/Wind主营构成","source_ids":["SRC-AR2025","SRC-WIND-FIN"]},
    {"id":"P-REDUCER","name":"减速器及其他","type":"RV减速器、谐波减速器、精密减速器及其他","use":"工业机器人、人形机器人、自动化设备","charging_model":"按型号、订单和定点供货；机器人业务尚处放量早期","revenue_period":"FY2025","revenue_cny_yi":7.951,"share":0.0873,"gross_margin":0.3843,"status":"confirmed","evidence_period":"2025年年报/Wind主营构成；2026年12月投资者关系记录","source_ids":["SRC-AR2025","SRC-WIND-FIN","SRC-CNINFO-IR-202612"]},
]

relationships = [
    {"id":"REL-ZF","subject":"双环传动","counterparty":"采埃孚（ZF）","relation":"customer","evidence_period":"2025年年报公司简介/客户介绍","status":"confirmed","source_ids":["SRC-AR2025"],"notes":"全球汽车传动与底盘零部件客户。"},
    {"id":"REL-CUMMINS","subject":"双环传动","counterparty":"康明斯（Cummins）","relation":"customer","evidence_period":"2025年年报公司简介/客户介绍","status":"confirmed","source_ids":["SRC-AR2025"],"notes":"商用车与非道路动力链客户。"},
    {"id":"REL-CATERPILLAR","subject":"双环传动","counterparty":"卡特彼勒（Caterpillar）","relation":"customer","evidence_period":"2025年年报公司简介/客户介绍","status":"confirmed","source_ids":["SRC-AR2025"],"notes":"工程机械与非道路机械客户。"},
    {"id":"REL-SAIC-FAW","subject":"双环传动","counterparty":"上汽、一汽等国内整车厂","relation":"customer","evidence_period":"2025年年报公司简介/客户介绍","status":"confirmed","source_ids":["SRC-AR2025"],"notes":"国内乘用车与商用车客户；具体采购份额以年报和定点公告为准。"},
]

li_yu = [
("2025-02-14",30000,35.57),("2025-02-17",80000,36.19),("2025-02-18",600000,37.00),("2025-02-19",987400,38.39),
("2025-02-21",44800,40.35),("2025-02-25",25000,40.50),("2025-02-26",22900,41.40),("2025-03-05",16300,37.39),
("2025-03-06",13900,38.47),("2025-03-07",10800,38.24),("2025-03-10",10300,40.69),("2025-03-12",2400,38.44),
("2025-05-06",150000,35.01),
]
insider = []
for idx,(d,sh,price) in enumerate(li_yu,1):
    insider.append({
        "id":f"INS-LIYU-2025-{idx:02d}","person":"李瑜","role":"supervisor","action":"decrease","status":"completed",
        "nature":"active","executed_at":d,"disclosed_at":"2025-05-09","shares":sh,"price_cny":price,
        "source_ids":["SRC-EM-INSIDER","SRC-SZSE-REDUCE-2025"],
        "notes":"监事竞价交易；完成公告日为减持计划实施结果披露日。"
    })
insider.append({
    "id":"INS-LISG-2025-01","person":"李绍光","role":"related_party","action":"decrease","status":"completed",
    "nature":"active","executed_at":"2025-03-21","executed_from":"2025-02-20","disclosed_at":"2025-03-25",
    "shares":4696822,"price_cny":39.95,
    "source_ids":["SRC-EM-INSIDER","SRC-SZSE-EQUITY-2025","SRC-SZSE-REDUCE-2025"],
    "notes":"东方财富口径为469.6822万股，均价39.95元；权益变动后与李瑜合计持股降至4.99999%。"
})
insider.append({
    "id":"INS-ESOP-2025-01","person":"第一期员工持股计划","role":"related_party","action":"decrease","status":"completed",
    "nature":"other","executed_at":"2025-02-26","disclosed_at":"2025-02-27","shares":18630021,
    "source_ids":["SRC-EM-INSIDER","SRC-AR2025"],
    "notes":"员工持股计划账户处置/减持，不等同于在职高管主动看空；需以计划终止和分配公告复核。"
})

# Forecast model, CNY yi.
def fcff_path(rev0, growths, margins, tax, da_rates, capex_rates, wc_rate):
    rev = rev0; prev = rev0; out=[]
    for i,g in enumerate(growths):
        rev *= 1+g
        nopat = rev*margins[i]*(1-tax)
        f = nopat + rev*da_rates[i] - rev*capex_rates[i] - (rev-prev)*wc_rate
        out.append(round(f, 4)); prev=rev
    return out

base_flows = fcff_path(99.8,[.095,.11,.10,.08,.06,.05,.04,.035,.03,.03],
    [.157,.160,.163,.165,.167,.168,.169,.170,.170,.170],.13,
    [.098,.097,.095,.094,.093,.092,.091,.090,.090,.090],
    [.135,.130,.120,.110,.100,.095,.090,.087,.085,.085],.12)
bear_flows = fcff_path(99.0,[.06,.06,.05,.04,.03,.025,.025,.02,.02,.02],
    [.150,.148,.147,.146,.145,.145,.145,.145,.145,.145],.14,
    [.100,.100,.098,.097,.096,.095,.095,.095,.095,.095],
    [.140,.135,.125,.115,.105,.100,.095,.090,.090,.090],.15)
bull_flows = fcff_path(100.5,[.12,.15,.14,.12,.09,.07,.055,.045,.04,.035],
    [.160,.165,.170,.175,.178,.180,.180,.180,.180,.180],.13,
    [.098,.097,.095,.094,.093,.092,.091,.090,.090,.090],
    [.135,.130,.120,.110,.100,.095,.090,.085,.085,.085],.11)

def scenario(flows, rate, g, prob):
    return {
        "cash_flows":[{"years":i+1,"amount":v} for i,v in enumerate(flows)],
        "discount_rate":rate,
        "terminal":{"type":"perpetuity","growth_rate":g,"next_cash_flow":round(flows[-1]*(1+g),4)},
        "equity_adjustments":[
            {"name":"净负债","kind":"debt","amount":-16.9246,"basis":"2026-09-30有息负债49.957亿元减货币资金及交易性金融资产33.033亿元"},
            {"name":"少数股东权益","kind":"other_claim","amount":-5.4585,"basis":"2026-09-30总权益与归母权益差额"},
        ],
        "probability":prob,
    }

pack = {
 "schema_version":"1.0.0",
 "research":{
   "company_name":"浙江双环传动机械股份有限公司","company":"浙江双环传动机械股份有限公司","short_name":"双环传动","ticker":"002472.SZ","exchange":"SZSE","security_class":"common_stock",
   "as_of_date":AS_OF,"as_of_time":"2026-12-28T08:27:00+08:00","financials_through":"2026-09-30","market_data_as_of":"2026-12-25T15:00:00+08:00",
   "currency":"CNY","unit":"CNY_yi","accounting_standard":"CAS","delivery_mode":"complete",
   "limitations":["四名实控人及一致行动人的五年逐笔公告、期初期末持股台账尚未全部人工复核，因此不写控制层零增减持结论。","机器人业务2026年12月订单和2027年收入多为媒体/外资行转述，官方投资者关系记录只支持产能与经营趋势，不构成审计收入或确定订单。","未取得维护性与扩张性资本开支拆分，owner earnings 以全部资本开支后的保守自由现金流替代。"]
 },
 "sources":sources,
 "facts":facts,
 "products":products,
 "relationships":relationships,
 "insider_transactions":insider,
 "insider_coverage":{
   "status":"limited","start_date":"2021-12-28","end_date":AS_OF,
   "source_ids":["SRC-EM-INSIDER","SRC-SZSE-REDUCE-2025","SRC-SZSE-EQUITY-2025","SRC-AR2025"],
   "limitation":"已用东方财富董监高与重要股东双向变动表定位监事李瑜、亲属股东李绍光、员工持股计划及家族平台线索，并取得2025年减持完成/权益变动公告；但尚未逐份回查2021-2026全部权益变动、回购、员工持股、质押与分红公告，也未建立四名实控人期初期末持股台账，故覆盖状态为受限，不触发治理自动否决，也不写无增减持绝对结论。"
 },
 "assumptions":[
   {"id":"A-WACC","name":"基准折现率/WACC与机会成本","scenario":"三情景","basis":"中国10年期国债约1.55%、美国10年期国债约5.04%；按投资者可配置美元资产的机会成本下限取较高者，并对制造业周期、高资本开支和机器人兑现不确定性加风险溢价。基准10.0%，悲观11.0%，乐观9.5%。","source_ids":["SRC-CHINABOND-RATE"]},
   {"id":"A-GROWTH","name":"十年收入增速、利润率与资本开支假设","scenario":"三情景","basis":"以2026E收入约99-101亿元为起点；基准反映新能源齿轮减速、海外放量和减速器小批量贡献，悲观反映年降与产能利用率不足，乐观反映机器人减速器超预期。","source_ids":["SRC-AR2025","SRC-CNINFO-IR-202612","SRC-MIIT-AUTO-2025"]},
   {"id":"A-WC","name":"增量营运资本/收入增量","scenario":"三情景","basis":"按汽车零部件应收、存货和应付的营运资本特征，基准取12%，悲观15%，乐观11%。","source_ids":["SRC-EM-FIN"]}
 ],
 "conflicts":[
   {"id":"C-OLD-REPORT","topic":"2026-12-17旧稿收入、扣非、CFO和产品拆分口径错误","resolution_status":"resolved","resolution":"以东方财富法定报表字段、2025年报和2026三季报为准；产品结构采用2025年齿轮82.52%、智能执行机构8.75%、减速器及其他8.73%。","source_ids":["SRC-EM-FIN","SRC-AR2025"]}
 ],
 "institution_forecasts":[
   {"id":"IF-2026-REV","kind":"aggregate","institution":"Wind一致预测","source_ids":["SRC-WIND-FIN"],"published_at":QUERY_AT,"period":"FY2026","period_type":"FY","metric":"revenue","value":100.810,"currency":"CNY","unit":"CNY_yi","sample_count":18,"aggregation":"mean","estimate_as_of":AS_OF,"sample_window":"截至2026-12-28的18家机构","locator":"stock_get_company_earnings_estimate","notes":"机构预测为第三方汇总，不是公司指引。"},
   {"id":"IF-2026-NP","kind":"aggregate","institution":"Wind一致预测","source_ids":["SRC-WIND-FIN"],"published_at":QUERY_AT,"period":"FY2026","period_type":"FY","metric":"net_profit_parent","value":13.7025,"currency":"CNY","unit":"CNY_yi","sample_count":18,"aggregation":"mean","estimate_as_of":AS_OF,"sample_window":"截至2026-12-28的18家机构","locator":"stock_get_company_earnings_estimate","notes":"预测归母净利润。"},
   {"id":"IF-2027-NP","kind":"aggregate","institution":"Wind一致预测","source_ids":["SRC-WIND-FIN"],"published_at":QUERY_AT,"period":"FY2027","period_type":"FY","metric":"net_profit_parent","value":16.2477,"currency":"CNY","unit":"CNY_yi","sample_count":18,"aggregation":"mean","estimate_as_of":AS_OF,"sample_window":"截至2026-12-28的18家机构","locator":"stock_get_company_earnings_estimate","notes":"预测归母净利润。"},
   {"id":"IF-2028-NP","kind":"aggregate","institution":"Wind一致预测","source_ids":["SRC-WIND-FIN"],"published_at":QUERY_AT,"period":"FY2028","period_type":"FY","metric":"net_profit_parent","value":18.9723,"currency":"CNY","unit":"CNY_yi","sample_count":18,"aggregation":"mean","estimate_as_of":AS_OF,"sample_window":"截至2026-12-28的18家机构","locator":"stock_get_company_earnings_estimate","notes":"预测归母净利润。"},
   {"id":"IF-TARGET","kind":"aggregate","institution":"Wind一致目标价","source_ids":["SRC-WIND-FIN"],"published_at":QUERY_AT,"period":"2026-12-28","period_type":"snapshot","metric":"target_price","value":50.20,"currency":"CNY","unit":"CNY_per_share","sample_count":18,"aggregation":"mean","estimate_as_of":AS_OF,"sample_window":"截至2026-12-28","locator":"stock_get_company_earnings_estimate","notes":"一致评级为买入-；目标价低于2026-12-25收盘价。"}
 ],
 "quote":{
   "id":"Q-20261225","ticker":"002472.SZ","exchange":"SZSE","security_class":"common_stock",
   "price":56.50,"market_cap":48024869598,"currency":"CNY","as_of":"2026-12-25T15:00:00+08:00",
   "source_ids":["SRC-THS-QUOTE"],"notes":"2026-12-28开市前无新成交价；PE(TTM)约37.43倍、PB约4.50倍。"
 },
 "valuation":{
   "ticker":"002472.SZ","exchange":"SZSE","security_class":"common_stock",
   "as_of_date":AS_OF,"method":"fcff","currency":"CNY","unit":"CNY_yi","benchmark_scenario":"base",
   "required_discount":0.30,"margin_basis":"汽车零部件年降、高资本开支与机器人兑现不确定性要求30%安全边际；最高观察市值为基准权益价值的70%。",
   "scenarios":{
     "bear":scenario(bear_flows,.11,.02,.20),
     "base":scenario(base_flows,.10,.03,.50),
     "bull":scenario(bull_flows,.095,.035,.30)
   }
 },
 "price_assessment":{
   "verdict":"unattractive",
   "reason":"三情景FCFF权益价值均低于480.25亿元当前市值，基准价值约244.3亿元、最高观察市值约171.0亿元；即使乐观情景也不足以覆盖当前价格。机器人期权真实但收入占比仍小，当前价格隐含的长期FCFF显著高于基准模型，缺乏安全边际。"
 }
}

(ROOT / "facts.json").write_text(json.dumps(pack, ensure_ascii=False, indent=2))
print(f"wrote {ROOT/'facts.json'} with {len(facts)} facts, {len(insider)} insider records")
print("flows", {"bear":bear_flows,"base":base_flows,"bull":bull_flows})
