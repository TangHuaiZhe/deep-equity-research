#!/usr/bin/env python3
"""构建 Robinhood Markets（HOOD.O）事实包。金额单位为百万美元。"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw"
OUT = HERE / "facts.json"

AS_OF = "2027-01-02"
K10 = "SRC-10K-FY25"
K23 = "SRC-10K-FY23"
Q3 = "SRC-10Q-Q3-26"
A26 = "SRC-DEF14A-26"
PRQ4 = "SRC-PR-Q4-25"
PRQ1 = "SRC-PR-Q1-26"
PRQ2 = "SRC-PR-Q2-26"
PRQ3 = "SRC-PR-Q3-26"
F4 = "SRC-FORM4"
WIND = "SRC-WIND"
PRICE = "SRC-WIND-PRICE"
VAL = "SRC-WIND-VAL"
EST = "SRC-WIND-EST"
FRED = "SRC-FRED"
OCC = "SRC-OCC"
PM = "SRC-DEFIRATE"
K8C = "SRC-8K-CONV"
K8P = "SRC-8K-PSU"
K8S = "SRC-8K-SUMMIT"

disclosed = {
    2022: "2024-02-27",
    2023: "2024-02-27",
    2024: "2025-02-18",
    2025: "2026-02-18",
}

facts: list[dict] = []


def rep(id_, metric, label, value, unit, period, period_type, data_date, sources, field=None,
        notes=None, category="financial", confidence="high"):
    facts.append(dict(id=id_, category=category, metric=metric, label=label, value=value,
                      unit=unit, period=period, period_type=period_type, data_date=data_date,
                      disclosed_at=(disclosed.get(int(period[2:]), "2026-02-18")
                                    if period.startswith("FY") and period[2:].isdigit() else "2026-10-28"),
                      source_ids=sources, source_field=field, status="reported",
                      calculation=None, restated=False, confidence=confidence, notes=notes))


def calc(id_, metric, label, value, unit, period, period_type, data_date, disclosed_at, formula, inputs,
         notes=None, category="financial"):
    facts.append(dict(id=id_, category=category, metric=metric, label=label, value=value, unit=unit,
                      period=period, period_type=period_type, data_date=data_date,
                      disclosed_at=disclosed_at, source_ids=[WIND], source_field=None,
                      status="calculated", restated=False, confidence="high",
                      calculation=dict(formula=formula, input_fact_ids=inputs), notes=notes))


def na(id_, metric, label, period, data_date, reason, sources):
    facts.append(dict(id=id_, category="financial", metric=metric, label=label, value=None,
                      unit="USD_million", period=period, period_type="FY", data_date=data_date,
                      disclosed_at=disclosed.get(int(period[2:]), "2026-02-18"), source_ids=sources,
                      source_field=None, status="not_applicable", calculation=None, restated=False,
                      confidence="high", notes=reason))


ANNUAL = {
    2022: dict(rev=1358, ni=-1028, opex=2369, pretax=-1027, tax=1, sbc=654, cfo=-852, cfi=-60,
               cff=0, capex=57, eq=6956, assets=23337, liab=16381),
    2023: dict(rev=1865, ni=-541, opex=2401, pretax=-533, tax=8, sbc=871, cfo=1181, cfi=-582,
               cff=-610, capex=21, eq=6696, assets=32332, liab=25636),
    2024: dict(rev=2951, ni=1411, opex=1897, pretax=1064, tax=-347, sbc=304, cfo=-157, cfi=-148,
               cff=-345, capex=50, eq=7972, assets=26187, liab=18215),
    2025: dict(rev=4473, ni=1883, opex=2379, pretax=2108, tax=225, sbc=305, cfo=1638, cfi=141,
               cff=-590, capex=54, eq=9151, assets=38137, liab=28986),
}

for y, d in ANNUAL.items():
    p, dd = f"FY{y}", f"{y}-12-31"
    src = [K10, WIND] if y >= 2024 else [K23, WIND]
    rep(f"F-FY{y}-REVENUE", "revenue", f"FY{y} 总净收入", d["rev"], "USD_million", p, "FY", dd, src,
        "revenue", "10-K 合并口径：交易类收入＋净利息收入＋其他收入；与 Wind「总营业收入」有差异，见冲突记录")
    rep(f"F-FY{y}-NI", "net_profit", f"FY{y} 净利润", d["ni"], "USD_million", p, "FY", dd, src, "net_profit")
    rep(f"F-FY{y}-OPEX", "operating_expenses", f"FY{y} 营业费用合计", d["opex"], "USD_million", p, "FY", dd, src,
        "operating_profit", "含经纪与交易、技术与开发、市场营销、运营、客户服务、G&A、信贷损失等")
    rep(f"F-FY{y}-PRETAX", "pretax_income", f"FY{y} 税前利润", d["pretax"], "USD_million", p, "FY", dd, src,
        "operating_profit")
    rep(f"F-FY{y}-TAX", "income_tax", f"FY{y} 所得税费用", d["tax"], "USD_million", p, "FY", dd, src, "net_profit",
        "FY2024 为 −347 的一次性税收收益（递延税资产确认），使当年有效税率为 −32.6%")
    rep(f"F-FY{y}-SBC", "sbc", f"FY{y} 股权激励费用", d["sbc"], "USD_million", p, "FY", dd, src, "net_profit",
        "计入营业费用；2021 年为 15.70 亿美元的上市相关加速归属")
    rep(f"F-FY{y}-CFO", "cfo", f"FY{y} 经营活动现金流", d["cfo"], "USD_million", p, "FY", dd, src, "cfo")
    rep(f"F-FY{y}-CFI", "cfi", f"FY{y} 投资活动现金流", d["cfi"], "USD_million", p, "FY", dd, src, "cfi")
    rep(f"F-FY{y}-CFF", "cff", f"FY{y} 筹资活动现金流", d["cff"], "USD_million", p, "FY", dd, src, "cff")
    rep(f"F-FY{y}-CAPEX", "capex", f"FY{y} 资本开支", d["capex"], "USD_million", p, "FY", dd, src, "capex",
        "软件开发支出＋购置其他生产性资产；不含内部开发资本化之外的投入")
    rep(f"F-FY{y}-EQUITY", "equity_parent", f"FY{y} 末股东权益", d["eq"], "USD_million", p, "FY", dd, src, "equity")
    rep(f"F-FY{y}-ASSETS", "total_assets", f"FY{y} 末总资产", d["assets"], "USD_million", p, "FY", dd, src,
        "total_assets")
    rep(f"F-FY{y}-LIAB", "total_liabilities", f"FY{y} 末总负债", d["liab"], "USD_million", p, "FY", dd, src,
        "total_liabilities")
    nm = round(d["ni"] / d["rev"], 4)
    calc(f"F-FY{y}-NET-MARGIN", "net_margin", f"FY{y} 净利率", nm, "ratio", p, "FY", dd,
         disclosed[y], "净利润 ÷ 总净收入", [f"F-FY{y}-NI", f"F-FY{y}-REVENUE"])
    roe = round(d["ni"] / d["eq"], 4)
    calc(f"F-FY{y}-ROE", "roe", f"FY{y} ROE", roe, "ratio", p, "FY", dd, disclosed[y],
         "净利润 ÷ 期末股东权益", [f"F-FY{y}-NI", f"F-FY{y}-EQUITY"],
         "用期末权益而非平均权益，与 Wind 的 ROE(摊薄) 口径一致")
    dta = round(d["liab"] / d["assets"], 4)
    calc(f"F-FY{y}-DEBT-ASSETS", "debt_to_assets", f"FY{y} 资产负债率", dta, "ratio", p, "FY", dd, disclosed[y],
         "总负债 ÷ 总资产", [f"F-FY{y}-LIAB", f"F-FY{y}-ASSETS"],
         "券商资产负债表以客户应付账款与隔离现金为主，该比率不代表有息杠杆")
    na(f"F-FY{y}-GROSS-MARGIN", "gross_margin", f"FY{y} 毛利率", p, dd,
       "券商无营业成本与毛利口径，收入减费用即经营利润，毛利率不适用", [K10])
    na(f"F-FY{y}-ADJ-NI", "adjusted_net_profit", f"FY{y} 调整后净利润", p, dd,
       "公司自 2026Q3 起才披露 Adjusted Net Income，历史年度无同口径非 GAAP 净利润；以 GAAP 净利润替代趋势口径",
       [PRQ3])

# ROIC（券商简化口径）：税后经营利润 ÷ 股东权益
for y, d in ANNUAL.items():
    nopat = round(d["pretax"] * 0.79, 1)
    roic = round(nopat / d["eq"], 4)
    calc(f"F-FY{y}-ROIC", "roic", f"FY{y} ROIC（券商简化口径）", roic, "ratio", f"FY{y}", "FY",
         f"{y}-12-31", disclosed[y], "税前利润 ×(1−21%) ÷ 期末股东权益", [f"F-FY{y}-PRETAX", f"F-FY{y}-EQUITY"],
         "券商有息债务在 2026 年之前为零，权益即投入资本；2026 年新增 20 亿美元零息可转债，对权益口径影响有限")

# 模型锚点：归母净利润
rep("F-FY2025-NI-PARENT", "net_profit_parent", "FY2025 归母净利润", 1883, "USD_million", "FY2025", "FY",
    "2025-12-31", [K10, WIND], "net_profit", "当年无少数股东损益，与净利润一致")

# FY2025 收入结构
rev_parts = [
    ("OPTIONS", "options_revenue", "期权交易收入", 1123, "合约量创新高，单张净收入提升"),
    ("CRYPTO", "crypto_revenue", "加密货币交易收入", 901, "2025 年加密行情高位"),
    ("EQUITIES", "equities_revenue", "股票交易收入", 302, "含股票与 ETF"),
    ("OTHER-TRADE", "other_trade_revenue", "其他交易收入", 302, "含事件合约、期货等"),
    ("NET-INTEREST", "net_interest_revenue", "净利息收入", 1514, "保证金、隔离现金、现金清扫与证券借贷"),
    ("OTHER", "other_revenue", "其他收入", 331, "Gold 订阅、代理投票、API 等"),
]
for tag, metric, label, value, note in rev_parts:
    rep(f"F-FY2025-REV-{tag}", metric, f"FY2025 {label}", value, "USD_million", "FY2025", "FY", "2025-12-31",
        [K10], "revenue", note)

ni_parts = [("MARGIN", "margin_interest", "保证金利息收入", 573), ("SEG", "segregated_interest", "隔离现金及证券利息", 319),
            ("CORP", "corporate_interest", "公司自有现金利息", 167), ("SWEEP", "cash_sweep", "现金清扫计划收入", 229),
            ("LEND", "securities_lending", "证券借贷收入", 190), ("CARD", "credit_card", "信用卡利息", 64),
            ("COST", "interest_expense", "利息费用", -32)]
for tag, metric, label, value in ni_parts:
    rep(f"F-FY2025-NI-{tag}", metric, f"FY2025 {label}", value, "USD_million", "FY2025", "FY", "2025-12-31",
        [K10], "revenue")

# 2026 年前三季度
Q9 = "2026Q1-Q3"
rep("F-2026Q3-REVENUE", "revenue", "2026 前三季度总净收入", 3799, "USD_million", Q9, "9M", "2026-09-30",
    [Q3, WIND], "revenue", "同比 +19%（2025 同期 3,193）")
rep("F-2026Q3-NI", "net_profit", "2026 前三季度净利润", 1395, "USD_million", Q9, "9M", "2026-09-30", [Q3, WIND],
    "net_profit")
rep("F-2026Q3-NI-PARENT", "net_profit_parent", "2026 前三季度归母净利润", 1379, "USD_million", Q9, "9M",
    "2026-09-30", [Q3, WIND], "net_profit", "少数股东损益 16（TradePMR 与 RVI 相关）")
rep("F-2026Q3-CFO", "cfo", "2026 前三季度经营现金流", 1480, "USD_million", Q9, "9M", "2026-09-30", [Q3], None,
    "客户相关资产与应付账款变动主导，季内波动大")
rep("F-2026Q3-EQUITY", "equity_total", "2026-09-30 股东权益合计", 10078, "USD_million", Q9, "9M", "2026-09-30",
    [Q3, WIND], "equity")
rep("F-2026Q3-ASSETS", "total_assets", "2026-09-30 总资产", 58271, "USD_million", Q9, "9M", "2026-09-30",
    [Q3, WIND], "total_assets")
rep("F-2026Q3-LIAB", "total_liabilities", "2026-09-30 总负债", 48193, "USD_million", Q9, "9M", "2026-09-30",
    [Q3, WIND], "total_liabilities")
rep("F-2026Q3-CASH", "cash", "2026-09-30 公司自有现金及等价物", 5829, "USD_million", Q9, "9M", "2026-09-30",
    [Q3], "cash")
rep("F-2026Q3-SEGREGATED", "segregated_cash", "2026-09-30 隔离现金及证券", 13443, "USD_million", Q9, "9M",
    "2026-09-30", [Q3], None, "客户资产，不属于公司可用资金")
rep("F-2026Q3-CUST-REC", "customer_receivables", "2026-09-30 客户应收（含保证金贷款）", 23598, "USD_million",
    Q9, "9M", "2026-09-30", [Q3], None, "主要为对客户的保证金贷款与清算应收")
rep("F-2026Q3-CONV", "interest_bearing_debt", "2026-09-30 可转换优先票据", 2000, "USD_million", Q9, "9M",
    "2026-09-30", [K8C], None, "2029 年到期、票面 0%，2026-06 私募发行，净额约 19.75 亿美元")
rep("F-2026Q3-SHARES", "total_shares", "2026-09-30 总股本（A＋B 类）", 901, "million_shares", Q9, "9M",
    "2026-09-30", [Q3], None, "A 类 793 百万股＋B 类 108 百万股，均按 10-Q 封面四舍五入")
rep("F-2026Q3-SHARES-A", "class_a_shares", "2026-09-30 A 类普通股", 793, "million_shares", Q9, "9M", "2026-09-30",
    [Q3], None)
rep("F-2026Q3-SHARES-B", "class_b_shares", "2026-09-30 B 类普通股", 108, "million_shares", Q9, "9M", "2026-09-30",
    [Q3], None, "B 类每股 10 票，全部由两位创始人持有")

# 经营指标
ops = [
    ("FUNDED", "funded_customers", "资金客户数", 28.7, "million_accounts", 28.7),
    ("ACCOUNTS", "investment_accounts", "投资账户数", 30.4, "million_accounts", 30.4),
    ("PLATFORM", "platform_assets", "平台资产", 395.9, "USD_billion", 395.9),
    ("GOLD", "gold_subscribers", "Gold 订阅用户", 5.18, "million_accounts", 5.18),
    ("ARPU", "arpu", "年化每客户收入", 200, "USD", 200),
    ("NETDEP", "net_deposits_ttm", "过去十二个月净入金", 71.0, "USD_billion", 71.0),
    ("MARGIN", "margin_book", "保证金贷款余额", 22.1, "USD_billion", 22.1),
    ("SWEEP", "cash_sweep", "现金清扫余额", 32.3, "USD_billion", 32.3),
    ("EQUITY-NOTIONAL", "equity_notional", "股票名义成交额（Q3）", 992, "USD_billion", 992),
    ("OPTION-CONTRACTS", "option_contracts", "期权合约量（Q3，百万张）", 905, "million_contracts", 905),
    ("CRYPTO-NOTIONAL", "crypto_notional", "加密名义成交额（Q3）", 50, "USD_billion", 50),
    ("EVENT-CONTRACTS", "event_contracts", "事件合约成交量（Q3，十亿张）", 16.4, "billion_contracts", 16.4),
    ("RETIREMENT", "retirement_auc", "退休资产", 36.6, "USD_billion", 36.6),
    ("GOLDCARD", "gold_card_accounts", "Gold 信用卡账户", 1.3, "million_accounts", 1.3),
    ("BANKING", "banking_deposits", "银行子公司存款", 4.9, "USD_billion", 4.9),
    ("STRATEGIES", "strategies_aum", "Strategies 资产管理规模", 2.0, "USD_billion", 2.0),
]
for tag, metric, label, value, unit, v in ops:
    rep(f"F-2026Q3-OP-{tag}", metric, f"2026Q3 {label}", value, unit, "2026Q3", "Q", "2026-09-30", [PRQ3], None,
        "公司季度业绩稿披露的经营指标")

rep("F-2026Q3-REV-EVENT", "event_revenue", "2026 前三季度事件合约收入", 433, "USD_million", Q9, "9M",
    "2026-09-30", [PRQ3], "revenue", "同比增长 7 倍以上，Rothera 首个完整季度")
rep("F-2026Q3-REV-CRYPTO", "crypto_revenue", "2026 前三季度加密交易收入", 354, "USD_million", Q9, "9M",
    "2026-09-30", [PRQ3], "revenue", "同比 −48%，加密现货成交量下行")
rep("F-2026Q3-REV-OPTIONS", "options_revenue", "2026 前三季度期权交易收入", 1001, "USD_million", Q9, "9M",
    "2026-09-30", [PRQ3], "revenue")
rep("F-2026Q3-REV-EQUITIES", "equities_revenue", "2026 前三季度股票交易收入", 332, "USD_million", Q9, "9M",
    "2026-09-30", [PRQ3], "revenue")
rep("F-2026Q3-REV-NI", "net_interest_revenue", "2026 前三季度净利息收入", 1163, "USD_million", Q9, "9M",
    "2026-09-30", [PRQ3], "revenue", "保证金利息 652、信用卡 122、隔离现金 173、现金清扫 131")
rep("F-2026Q3-REV-OTHER", "other_revenue", "2026 前三季度其他收入", 370, "USD_million", Q9, "9M", "2026-09-30",
    [PRQ3], "revenue", "Gold 订阅 166、代理投票 57、其他 147")

# 监管资本与资本配置
rep("F-FY2025-NETCAP", "net_capital", "Robinhood Securities 净资本（2025-12-31）", 3532, "USD_million", "FY2025",
    "FY", "2025-12-31", [K10], None)
rep("F-FY2025-NETCAP-REQ", "net_capital_required", "Robinhood Securities 最低净资本要求", 373, "USD_million",
    "FY2025", "FY", "2025-12-31", [K10], None, "SEC Rule 15c3-1 计算，超额净资本 3,159")
rep("F-FY2025-BUYBACK-CUM", "buyback_cumulative", "2024Q3 以来累计回购金额", 1300, "USD_million", "FY2025", "FY",
    "2026-09-30", [PRQ3], None, "约 2,700 万股、均价约 48 美元；2026Q3 单季仅 25 百万美元")
rep("F-2026Q3-BUYBACK", "buyback_quarter", "2026Q3 回购金额", 25, "USD_million", "2026Q3", "Q", "2026-09-30",
    [PRQ3], None, "约 20 万股、均价约 105 美元")
rep("F-GUID-2026-OPEX", "adjusted_opex_guide", "2026 年 Adjusted OpEx＋SBC 指引上限", 2750, "USD_million",
    "FY2026", "FY", "2026-10-27", [PRQ3], None, "指引区间 2,675-2,750，Q3 时把上限从 2,775 下调")

# 股权与治理
rep("F-GOV-TENEV-B", "class_b_tenev", "Tenev 持有 B 类股", 49.2, "million_shares", "FY2025", "FY", "2026-04-22",
    [A26], None)
rep("F-GOV-BHATT-B", "class_b_bhatt", "Bhatt 持有 B 类股", 61.1, "million_shares", "FY2025", "FY", "2026-04-22",
    [A26], None)
rep("F-GOV-TENEV-VOTE", "voting_power_tenev", "Tenev 投票权占比", 0.261, "ratio", "FY2025", "FY", "2026-04-22",
    [A26], None)
rep("F-GOV-BHATT-VOTE", "voting_power_bhatt", "Bhatt 投票权占比", 0.320, "ratio", "FY2025", "FY", "2026-04-22",
    [A26], None)
rep("F-GOV-INSIDER-VOTE", "voting_power_insiders", "董事与高管合计投票权", 0.586, "ratio", "FY2025", "FY",
    "2026-04-22", [A26], None, "由 B 类 100% 持股与 A 类少量持股合计；B 类每股 10 票")
rep("F-GOV-BLACKROCK", "blackrock_class_a", "BlackRock A 类持股", 55.8, "million_shares", "FY2025", "FY",
    "2026-04-22", [A26], None, "7.0% 的 A 类，投票权约 3.0%")
rep("F-GOV-MALKA", "malka_class_a", "Malka 持股", 10.2, "million_shares", "FY2025", "FY", "2026-04-22", [A26],
    None, "1.3%，创始董事")
rep("F-GOV-CEO-COMP", "ceo_compensation", "Tenev 2025 年高管薪酬合计（摘要补偿表）", 3.005, "USD_million",
    "FY2025", "FY", "2026-04-22", [A26], None, "基本薪金＋股票奖励＋其他")
rep("F-GOV-CEO-CAP", "ceo_comp_actually_paid", "Tenev 2025 年实际支付薪酬", 1020.8, "USD_million", "FY2025", "FY",
    "2026-04-22", [A26], None, "按 2025 年授予的超级股权奖励公允价值重估，非现金")
rep("F-GOV-PSU", "psu_award", "Tenev 特别 PSU 奖励（2026-12）", 20.75, "million_shares", "FY2026", "FY",
    "2026-12-17", [K8P], None, "五档业绩条件，2026-12-17 授予")
rep("F-GOV-PSU-T1", "psu_tranche1_price", "PSU 第一档股价目标", 278, "USD", "FY2026", "FY", "2026-12-17", [K8P],
    None, "第一档 275 万股，需同时满足 EPS 6.00 美元、收入 120 亿美元、平台资产 1.15 万亿美元中的两项")
rep("F-GOV-PSU-T5", "psu_tranche5_price", "PSU 第五档股价目标", 834, "USD", "FY2026", "FY", "2026-12-17", [K8P],
    None, "第五档 600 万股，需 EPS 11.50 美元、收入 380 亿美元、平台资产 3.40 万亿美元中的两项")

# 行情与估值倍数
rep("F-MKT-PRICE", "price", "HOOD 收盘价（2026-12-31）", 69.96, "USD", "2026Q4", "Q", "2026-12-31", [PRICE],
    "latest_price", "前收 70.28；近 250 个交易日 −39.3%、近 60 个交易日 −37.5%", category="market")
rep("F-MKT-CAP", "market_cap", "总市值（2026-12-31）", 62998, "USD_million", "2026Q4", "Q", "2026-12-31", [PRICE],
    "market_cap", "62,998 百万美元；对应 901 百万股", category="market")
rep("F-MKT-PE", "pe_ttm", "PE（TTM）", 31.75, "x", "2026Q4", "Q", "2026-12-31", [VAL], "pe_ttm",
    "3 年分位 21.5%、5 年分位 52.9%", category="market")
rep("F-MKT-PB", "pb", "PB（LF）", 6.30, "x", "2026Q4", "Q", "2026-12-31", [VAL], "pb", "3 年分位 45.7%",
    category="market")
rep("F-MKT-PS", "ps", "PS（TTM）", 12.90, "x", "2026Q4", "Q", "2026-12-31", [VAL], "ps", "3 年分位 34.0%",
    category="market")
rep("F-MKT-PCF", "pcf", "PCF（TTM）", 18.08, "x", "2026Q4", "Q", "2026-12-31", [VAL], "pe_ttm",
    "3 年分位 9.5%", category="market")
rep("F-MKT-10Y", "risk_free_rate", "美国 10 年期国债收益率（2026-12-31）", 0.0521, "ratio", "2026Q4", "Q",
    "2026-12-31", [FRED], None, "美国财政部 H.15 日度序列；12-30 为 5.06%", category="market")
rep("F-EST-TARGET", "target_price", "机构一致目标价", 141.81, "USD", "FY2026", "FY", "2027-01-02", [EST],
    "target_price", "7 家机构一致评级「增持+」，对现价空间 102.7%", category="market")
rep("F-EST-COUNT", "analyst_count", "覆盖机构家数", 7, "count", "FY2026", "FY", "2027-01-02", [EST], None,
    "一致预期样本 7 家；给出 2026 年收入预测的 5 家", category="market")

# 同业
peers = [("SCHW", 23921, 8852, "嘉信理财", 20725, 8185, 0.3699),
         ("IBKR", 6205, 984, "盈透证券", 5479, 893, 0.1578),
         ("COIN", 7181, 1260, "Coinbase", 3849, -35, -0.1757)]
for tk, rev, ni, name, rev9, ni9, _ in peers:
    rep(f"F-PEER-{tk}-REV", "peer_revenue_%s" % tk, f"{name} FY2025 营业收入", rev, "USD_million", "FY2025", "FY",
        "2025-12-31", [WIND], "revenue")
    rep(f"F-PEER-{tk}-NI", "peer_net_profit_%s" % tk, f"{name} FY2025 净利润", ni, "USD_million", "FY2025", "FY",
        "2025-12-31", [WIND], "net_profit")
    rep(f"F-PEER-{tk}-REV9", "peer_revenue_%s" % tk, f"{name} 2026 前三季度营业收入", rev9, "USD_million", "2026Q1-Q3",
        "9M", "2026-09-30", [WIND], "revenue")
    rep(f"F-PEER-{tk}-NI9", "peer_net_profit_%s" % tk, f"{name} 2026 前三季度净利润", ni9, "USD_million", "2026Q1-Q3",
        "9M", "2026-09-30", [WIND], "net_profit")

# 行业
rep("F-IND-OCC-ADV", "options_adv", "美国期权日均成交量（2026 年前 11 个月）", 71.5, "million_contracts", "2026YTD",
    "9M", "2026-11-30", [OCC], None, "同比 +17.7%；2025 年全年 152 亿张、连续第六年创纪录", category="industry")
rep("F-IND-OCC-2025", "options_annual", "美国期权年成交量（2025）", 15.2, "billion_contracts", "FY2025", "FY",
    "2025-12-31", [OCC], None, "约 61 百万张/日，同比 +26%", category="industry")
rep("F-IND-0DTE", "zero_dte_share", "0DTE 期权占全部期权成交比重（2026Q3）", 0.36, "ratio", "2026Q3", "Q",
    "2026-09-30", [OCC], None, "日均 2,420 万张", category="industry")
rep("F-IND-RETAIL-SHARE", "retail_share", "散户占日期权成交比重", 0.45, "ratio", "2026YTD", "9M", "2026-11-30",
    [OCC], None, "区间 43%-48%，来源为 Cboe/行业统计的估算区间中值", category="industry")
rep("F-IND-PM-2026", "prediction_market_volume", "预测市场 2026 年名义成交额（截至 12-28）", 792.0,
    "USD_billion", "2026YTD", "9M", "2026-12-28", [PM], None, "11 月单月 1,664 亿美元创新高；按合约面值 1 美元计",
    category="industry")
rep("F-IND-PM-KALSHI", "kalshi_share", "Kalshi 预测市场份额", 0.72, "ratio", "2026YTD", "9M", "2026-12-26", [PM],
    None, "按名义成交额 72%-78%，Rothera 约 1%-2%", category="industry")

# Form 4 台账
rows = json.loads((RAW / "f4_rows.json").read_text())
trades = []
for i, r in enumerate(rows):
    code = r["code"]
    if code not in {"S", "P"}:
        continue
    shares = int(round(r["shares"]))
    price = float(r["price"])
    if shares <= 0:
        continue
    role = "director" if str(r["isdir"]).lower() == "true" else "executive"
    amount = shares * price
    trades.append(dict(id=f"INS-{r['date'].replace('-', '')}-{code}-{i}", person=r["name"], role=role,
                       action="decrease" if code == "S" else "increase", status="executed", nature="active",
                       shares=shares, price=price, executed_at=r["date"], disclosed_at=r["date"],
                       source_ids=[F4],
                       notes=f"{r['name']}（{r['title'] or ('董事' if role == 'director' else '高管')}）"
                             f"以 {code} 码{'卖出' if code == 'S' else '买入'} {shares:,} 股，成交价 {price:.2f} 美元、"
                             f"约 {amount / 1e6:.1f} 百万美元，交易后持股 {int(r['post']):,} 股；申报日为成交日"
                             f"（Form 4 法定两日内申报）"))
trades.sort(key=lambda t: -t["shares"] * t["price"])
keep = [t for t in trades if t["action"] == "increase"] + trades[:32]
seen, picked = set(), []
for t in keep:
    if t["id"] in seen:
        continue
    seen.add(t["id"])
    picked.append(t)
sales = [t for t in trades if t["action"] == "decrease"]
buys = [t for t in trades if t["action"] == "increase"]
sale_usd = sum(t["shares"] * t["price"] for t in sales)
buy_usd = sum(t["shares"] * t["price"] for t in buys)
founder_sales = {p: [t for t in sales if t["person"] == p] for p in ("Vladimir Tenev", "Baiju Bhatt")}

# 汇总字段
total_shares = 901_000_000
price = 69.96
market_cap = 62_998_000_000


def score(sc, rev_growth, margins, retention):
    rows_out = []
    for i, (g, m, rt) in enumerate(zip(rev_growth, margins, retention)):
        e = f"{2027 + i}-12-31"
        p = 0.02
        v = (1 + g) / (1 + p) - 1
        rows_out.append({"period_end": e, "years": float(i + 1),
                         "drivers": {"volume_growth": round(v, 4), "price_growth": p,
                                     "margin_change": round(m, 4), "retention_rate": rt}})
    return rows_out


def path_margins(targets, start):
    out, prev = [], start
    for t in targets:
        out.append(round(t - prev, 4))
        prev = t
    return out


BASE_M = [0.370, 0.372, 0.372, 0.372, 0.370, 0.370]
BASE_G = [0.16, 0.13, 0.11, 0.09, 0.07, 0.05]
BEAR_M = [0.330, 0.320, 0.310, 0.300, 0.300, 0.300]
BEAR_G = [0.08, 0.05, 0.03, 0.02, 0.02, 0.02]
BULL_M = [0.380, 0.390, 0.400, 0.410, 0.420, 0.420]
BULL_G = [0.25, 0.22, 0.19, 0.16, 0.13, 0.10]
M2026 = 0.368

scen = {
    "bear": dict(basis="加密与事件合约热度回落、期权成交增速降到个位数：2027-2032 年收入增速 8%→2%，净利率从 33% 降到 30%；必要留存率 40%→25%；股权成本 14.5%、永续 2.5%、稳态增量回报 12%",
                 discount_rate=0.145, growth=0.025, roi=0.12, prob=0.3,
                 rows=score("bear", BEAR_G, path_margins(BEAR_M, M2026), [0.40, 0.38, 0.35, 0.32, 0.28, 0.25])),
    "base": dict(basis="期权与美国零售交易量维持高个位数增长、事件合约部分对冲加密下滑：2027-2032 年收入增速 16%→5%，净利率稳在 37% 附近；必要留存率 35%→20%；股权成本 13.0%、永续 3.0%、稳态增量回报 15%",
                 discount_rate=0.13, growth=0.03, roi=0.15, prob=0.45,
                 rows=score("base", BASE_G, path_margins(BASE_M, M2026), [0.35, 0.35, 0.32, 0.28, 0.24, 0.20])),
    "bull": dict(basis="24/7 交易、Trump Accounts、代币化与预测市场把客户数与平台资产推上新台阶：2027-2032 年收入增速 25%→10%，净利率从 38% 升到 42%；必要留存率 35%→23%；股权成本 11.5%、永续 3.5%、稳态增量回报 15%",
                 discount_rate=0.115, growth=0.035, roi=0.15, prob=0.25,
                 rows=score("bull", BULL_G, path_margins(BULL_M, M2026), [0.35, 0.35, 0.30, 0.28, 0.26, 0.233])),
}

scenarios = {}
for k, v in scen.items():
    scenarios[k] = dict(basis=v["basis"], discount_rate=v["discount_rate"],
                        terminal=dict(type="perpetuity", growth_rate=v["growth"],
                                      incremental_return=v["roi"],
                                      basis=f"永续增速 {v['growth']:.1%}、稳态增量回报 {v['roi']:.0%}，终值首期现金流按末期税后利润×(1+g)×(1−g/ROI) 计算",
                                      next_cash_flow=0.0),
                        roll_forward=dict(period_end="2026-12-31", revenue_growth=0.1906,
                                          margin_change=round(M2026 - 0.4210, 4),
                                          basis="2026 年收入 5,325（前三季度 3,799＋Q4 一致预期约 1,526，同比 +19.1%）、净利率 36.8%（前三季度 36.3%，Q4 略高）"),
                        probability=v["prob"], forecast=v["rows"])

judgments = [
    dict(id="J1", claim="若加密交易收入不能从 −48% 的同比跌幅中恢复，2027 年收入增速会落到 10% 以下，基准情景的 2027-2028 年收入路径要下修",
         basis="2026 前三季度加密收入 3.54 亿美元（−48%），FY2025 为 9.01 亿、占收入 20%；同期 Coinbase 收入 38.49 亿（−41%），行业性收缩而非份额丢失",
         fact_ids=["F-2026Q3-REV-CRYPTO", "F-FY2025-REV-CRYPTO", "F-PEER-COIN-REV9"],
         changes={"volume_growth": [0.078, 0.049, 0.029, 0.019, 0.019, 0.019]},
         period_end="2027-12-31", watch="revenue", breach="below", threshold=5850, review_on="2028-02-20",
         action="把收入增速与必要留存率下调，重估观察上限"),
    dict(id="J2", claim="若 Adjusted OpEx＋SBC 每年仍增 12%，净利率会从 2026 年的 36.8% 掉到 32%，现金流的分子变小",
         basis="2026 年费用指引 26.75-27.50 亿美元，Q3 时已下调上限；但 2027 年要推 24/7 交易、链上与国际化，费用刚性可能重新抬头",
         fact_ids=["F-GUID-2026-OPEX", "F-FY2025-OPEX", "F-2026Q3-REVENUE"],
         changes={"margin_change": [-0.012, -0.012, -0.010, -0.008, -0.006, -0.004]},
         period_end="2028-12-31", watch="margin", breach="below", threshold=0.34, review_on="2029-02-20",
         action="下调利润率路径，同步下调必要留存后的自由现金流"),
    dict(id="J3", claim="若平台资产与净入金保持 20% 以上增速、事件合约继续放量，客户资产会替公司承担保证金与留存压力，自由现金流转化率上升",
         basis="2026Q3 平台资产 3,959 亿美元（+19%）、过去十二个月净入金 710 亿（+21%）、事件合约单季 164 亿张；客户资产越大，现金清扫与证券借贷的收入越厚，而公司自有资本需求增长有限",
         fact_ids=["F-2026Q3-OP-PLATFORM", "F-2026Q3-OP-NETDEP", "F-2026Q3-OP-EVENT-CONTRACTS"],
         changes={"retention_rate": [0.30, 0.28, 0.24, 0.20, 0.18, 0.16]},
         period_end="2030-12-31", watch="cash_flow", breach="above", threshold=2800, review_on="2031-02-20",
         action="上调自由现金流转化率，检验安全边际上限"),
]

PREFIX_DATE = [("F-GOV-PSU", "2026-12-23"), ("F-GOV-", "2026-04-22"), ("F-MKT-", "2026-12-31"),
               ("F-EST-", "2027-01-02"), ("F-IND-OCC-ADV", "2026-12-02"), ("F-IND-PM", "2026-12-29"),
               ("F-IND-", "2026-11-30"), ("F-PEER-", "2027-01-02"), ("F-2026Q3-", "2026-10-28"),
               ("F-GUID-", "2026-10-27"), ("F-FY2025-NETCAP", "2026-02-18")]
for f in facts:
    for pre, date in PREFIX_DATE:
        if f["id"].startswith(pre):
            f["disclosed_at"] = date
            break

pack = {
    "schema_version": "1.0.0",
    "research": {
        "company_name": "Robinhood Markets, Inc.",
        "company": "罗宾汉",
        "ticker": "HOOD",
        "exchange": "NYSE",
        "security_class": "Class A Common Stock, par value $0.0001",
        "as_of_date": AS_OF,
        "as_of_time": "2027-01-02T09:30:00+08:00",
        "financials_through": "2026-09-30",
        "market_data_as_of": "2026-12-31T16:00:00-05:00",
        "currency": "USD",
        "unit": "USD_million",
        "accounting_standard": "US GAAP",
        "delivery_mode": "complete",
        "listed_at": "2021-07-29",
        "market_data_note": None,
        "financial_history_note": "SEC 10-K 覆盖 FY2021-FY2025；事实包趋势取 FY2022-FY2025 四个完整财年（FY2021 在 10-K FY2023 比较期披露，作为正文背景引用）。FY2026 年报未披露（预计 2027-02），按过渡年度滚到 2026-12-31。",
    },
    "sources": [
        dict(id=WIND, type="financial_skill", name="Wind 金融数据（securities_get_financials）",
             title="Robinhood HOOD.N 年度与三季报财务字段", url=None,
             queried_at="2027-01-02T09:30:00+08:00", published_at=None,
             period="FY2022-FY2025、2026Q3", locator="windCode=HOOD.O，返回 20221231-20260930 报告期",
             coverage=["revenue", "net_profit", "operating_profit", "cfo", "cfi", "cff", "capex", "total_assets",
                       "total_liabilities", "equity", "net_margin", "roe", "debt_to_assets"],
             notes="单位百万美元。总营业收入 FY2024 为 2,875、FY2025 为 4,359，低于 10-K 的 2,951/4,473，差 76/114，疑为剔除其他收入；正文与模型以 10-K 为准。"),
        dict(id=PRICE, type="market_data_skill", name="Wind 行情（securities_get_price）",
             title="HOOD.O 2026-12-31 收盘与区间涨跌", url=None, queried_at="2027-01-02T09:30:00+08:00",
             published_at=None, period="2026-12-31", locator="windCode=HOOD.O",
             coverage=["latest_price", "prev_close", "returns_60d", "returns_250d", "market_cap"], notes="美元。"),
        dict(id=VAL, type="market_data_skill", name="Wind 估值（stock_get_company_valuation）",
             title="HOOD.O 估值与分位、可比公司列表", url=None, queried_at="2027-01-02T09:30:00+08:00",
             published_at=None, period="2026-12-31", locator="windCode=HOOD.O",
             coverage=["pe_ttm", "pb", "ps", "pcf"], notes="PE 为 TTM、PB 为 LF、PS 为 TTM。"),
        dict(id=EST, type="financial_skill", name="Wind 盈利预测（stock_get_company_earnings_estimate）",
             title="HOOD.O 一致预期与机构评级明细", url=None, queried_at="2027-01-02T09:30:00+08:00",
             published_at=None, period="FY2026-FY2028", locator="windCode=HOOD.O",
             coverage=["revenue_estimate", "net_profit_estimate", "eps_estimate", "target_price"], notes="美元。"),
        dict(id=FRED, type="regulator", name="FRED / 美国财政部 H.15",
             title="美国 10 年期国债收益率日度序列（G0000891）", url="https://fred.stlouisfed.org/series/DGS10",
             queried_at="2027-01-02T09:30:00+08:00", published_at="2026-12-31", period="2026-12-31",
             locator="指标 G0000891，取 2026-12-31 的 5.21%", coverage=None, notes="12-30 为 5.06%。"),
        dict(id=K10, type="company_filing", name="SEC EDGAR 10-K FY2025",
             title="Robinhood Markets 2025 年报（accession 0001783879-26-000023）",
             url="https://www.sec.gov/Archives/edgar/data/1783879/000178387926000023/hood-20251231.htm",
             queried_at=None, published_at="2026-02-18", period="FY2025",
             locator="hood-20251231.htm 合并利润表、合并资产负债表、附注", coverage=None, notes="2026-02-20 另报 10-K/A，属 Part III 类修订，无财务重述。"),
        dict(id=K23, type="company_filing", name="SEC EDGAR 10-K FY2023",
             title="Robinhood Markets 2023 年报（accession 0001783879-24-000054）",
             url="https://www.sec.gov/Archives/edgar/data/1783879/000178387924000054/hood-20231231.htm",
             queried_at=None, published_at="2024-02-27", period="FY2021-FY2023",
             locator="hood-20231231.htm 比较期数据", coverage=None, notes="含 FY2021、FY2022 比较期。"),
        dict(id=Q3, type="company_filing", name="SEC EDGAR 10-Q 2026Q3",
             title="Robinhood Markets 2026 年三季报（accession 0001783879-26-000167）",
             url="https://www.sec.gov/Archives/edgar/data/1783879/000178387926000167/hood-20260930.htm",
             queried_at=None, published_at="2026-10-28", period="2026Q1-Q3",
             locator="hood-20260930.htm 利润表、资产负债表、净资本附注、股本封面", coverage=None, notes=None),
        dict(id=A26, type="company_filing", name="SEC EDGAR DEF 14A 2026",
             title="Robinhood Markets 2026 年股东年会委托书（accession 0001783879-26-000053）",
             url="https://www.sec.gov/Archives/edgar/data/1783879/000178387926000053/hood-20260422.htm",
             queried_at=None, published_at="2026-04-22", period="FY2025",
             locator="受益所有权表、Summary Compensation Table、Pay Versus Performance", coverage=None,
             notes="B 类每股 10 票。"),
        dict(id=PRQ3, type="company_filing", name="SEC EDGAR 8-K Ex-99.1 2026Q3 业绩稿",
             title="Robinhood Q3 2026 业绩发布稿（accession 0001783879-26-000164）",
             url="https://www.sec.gov/Archives/edgar/data/1783879/000178387926000164/", queried_at=None,
             published_at="2026-10-27", period="2026Q3", locator="EX-99.1 业绩稿", coverage=None,
             notes="经营指标、收入拆分、费用指引与非 GAAP 口径均取自此稿。"),
        dict(id=PRQ4, type="company_filing", name="SEC EDGAR 8-K Ex-99.1 2025Q4 业绩稿",
             title="Robinhood Q4 2025 业绩发布稿", url="https://www.sec.gov/Archives/edgar/data/1783879/",
             queried_at=None, published_at="2026-02-10", period="2025Q4", locator="EX-99.1", coverage=None,
             notes=None),
        dict(id=K8C, type="company_filing", name="SEC EDGAR 8-K 2026-06-23",
             title="20 亿美元 2029 年到期可转换优先票据私募发行（accession 0001783879-26-000074）",
             url="https://www.sec.gov/Archives/edgar/data/1783879/000178387926000074/hood-20260622.htm",
             queried_at=None, published_at="2026-06-23", period="2026-06", locator="8-K 正文与 EX-99.1",
             coverage=None, notes="票面 0%，含约 3 亿美元回购与 capped call。"),
        dict(id=K8P, type="company_filing", name="SEC EDGAR 8-K 2026-12-23",
             title="Tenev 20,750,000 股 PSU 特别奖励（accession 0001783879-26-000181）",
             url="https://www.sec.gov/Archives/edgar/data/1783879/000178387926000181/hood-20261217.htm",
             queried_at=None, published_at="2026-12-23", period="2026-12", locator="EX-10.1 PSU 协议附件 A",
             coverage=None, notes="五档股价目标 278/417/556/695/834 美元。"),
        dict(id=F4, type="exchange", name="SEC EDGAR Form 4 全量索引",
             title="HOOD 内部人持股变动申报（2023-01 至 2027-01）",
             url="https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001783879&type=4",
             queried_at="2027-01-02T09:30:00+08:00", published_at=None, period="2023-01-02 至 2027-01-02",
             locator="submissions API 合并历史索引 776 份 Form 4，解析非衍生品交易 794 行",
             coverage=None, insider_directions=["increase", "decrease"],
             notes="按 issuerCik=1783879 过滤，剔除发行人 Robinhood Ventures Fund I 的份额交易。"),
        dict(id=OCC, type="regulator", name="OCC / Cboe 期权成交量",
             title="OCC 2026 年 11 月月度成交量报告与 Cboe Q3 行业回顾",
             url="https://www.theocc.com/newsroom/views/2026/12-02-november-2026-volume-data",
             queried_at="2027-01-02T09:30:00+08:00", published_at="2026-12-02", period="2025-2026",
             locator="OCC 月报 ADV 表、Cboe State of the Options Industry Q3 2026", coverage=None, notes=None),
        dict(id=PM, type="media", name="DeFi Rate / Coinaconda 预测市场成交量追踪",
             title="Prediction Market Volume Tracker（2026-12-28）与高盛周报转述",
             url="https://defirate.com/prediction-markets/volume/", queried_at="2027-01-02T09:30:00+08:00",
             published_at="2026-12-29", period="2026YTD", locator="名义成交额与份额表", coverage=None,
             notes="第三方统计，非交易所原始披露；按 1 美元面值计名义额。"),
    ],
    "facts": facts,
    "products": [
        dict(id="P-BROKERAGE", name="自营清算的股票、期权与加密交易", type="retail_brokerage",
             use="手机端零佣金下单，股票与 ETF 支持碎股与 24 小时交易，期权与加密在同一账户内交易",
             charging_model="交易免费；收入来自订单流付费（PFOF）、期权合约费与加密点差",
             revenue_contribution="FY2025 交易类收入 26.28 亿美元、占 58.8%（期权 11.23 亿、加密 9.01 亿、股票 3.02 亿、其他 3.02 亿）",
             evidence_period="FY2025", status="confirmed", source_ids=[K10],
             notes="2026 前三季度交易类 22.66 亿美元，占比降到 59.6% 但结构转向期权与事件合约"),
        dict(id="P-NET-INTEREST", name="净利息收入（保证金、隔离现金与现金清扫）",
             type="net_interest", use="向保证金客户放款、把客户闲置现金扫入合作银行并收取费用、隔离客户资金的利息",
             charging_model="保证金贷款利率、隔离现金利息分成、现金清扫计划费、证券借贷费",
             revenue_contribution="FY2025 净利息收入 15.14 亿美元、占 33.9%；2026 前三季度 11.63 亿、占 30.6%",
             evidence_period="FY2025", status="confirmed", source_ids=[K10, PRQ3],
             notes="利率敏感：联邦基金利率下行会直接压缩隔离现金与清扫收入"),
        dict(id="P-GOLD", name="Gold 订阅", type="subscription",
             use="月费会员：更高现金清扫收益、保证金利率折扣、Level II 数据、Gold 信用卡与退休账户优惠",
             charging_model="月订阅费（5 美元/月，年付 50 美元）",
             revenue_contribution="归入其他收入：FY2025 其他收入 3.31 亿、2026 前三季度 3.70 亿（其中 Gold 1.66 亿）",
             evidence_period="2026Q3", status="confirmed", source_ids=[K10, PRQ3],
             notes="5.18 百万订阅用户、渗透率约 18%，新开账户中约 40% 选 Gold"),
        dict(id="P-EVENT", name="事件合约与预测市场（Rothera）", type="prediction_market",
             use="对体育、经济、政治等二元事件下注，2026 年通过收购 Rothera 进入美国合规预测市场",
             charging_model="每张合约手续费与做市价差",
             revenue_contribution="2026 前三季度事件合约收入 4.33 亿美元（同比增 7 倍以上），Q3 单季成交 164 亿张",
             evidence_period="2026Q3", status="confirmed", source_ids=[PRQ3],
             notes="行业 2026 年名义成交 7,920 亿美元，Kalshi 占 72%-78%，Rothera 约 1%-2%，份额仍小"),
    ],
    "relationships": [
        dict(id="REL-DOWNSTREAM-RETAIL", subject="Robinhood Markets, Inc.",
             counterparty="约 2,870 万资金客户（零售为主，未点名单一客户）", relation="customer",
             status="unconfirmed", evidence_period="2026Q3", source_ids=[PRQ3],
             notes="客户高度分散，10-K 未披露客户集中度；ARPU 200 美元/年"),
        dict(id="REL-DOWNSTREAM-MARKETMAKERS", subject="Robinhood Markets, Inc.",
             counterparty="订单流买方（批发做市商，10-Q 未逐家披露金额）", relation="channel",
             status="unconfirmed", evidence_period="FY2025", source_ids=[K10],
             notes="交易类收入主要来自 PFOF，属 B2B2C 的批发渠道；10-K 只说明集中于少数做市商，未点名"),
        dict(id="REL-UPSTREAM-CLEARING", subject="Robinhood Markets, Inc.",
             counterparty="DTCC／OCC 等清算机构与往来券商", relation="supplier",
             status="confirmed", evidence_period="2026Q3", source_ids=[Q3],
             notes="自营清算，仍需通过 DTCC 结算；客户应付与隔离资金是资产负债表主体"),
    ],
    "insider_transactions": picked,
    "insider_summary": dict(
        window="2023-01-02 至 2027-01-02",
        open_market_sales_count=len(sales),
        open_market_sales_usd_million=round(sale_usd / 1e6, 2),
        open_market_purchases_count=len(buys),
        open_market_purchases_usd_million=round(buy_usd / 1e6, 2),
        conclusion=("四年窗口逐份解析 776 份 Form 4：S 码主动卖出 %d 笔、合计 %.1f 百万美元、%d 股；P 码主动买入 %d 笔、"
                    "合计 %.1f 百万美元。卖出的绝大多数来自两位创始人（Tenev %d 笔／%.1f 百万美元、Bhatt %d 笔／%.1f 百万美元）"
                    "与高管 Gallagher、Warnick、Pinner；买入仅来自董事 Malka（6 笔、%.1f 百万美元）与 Payne（1 笔、%.1f 百万美元）。"
                    "创始人窗口内没有一笔主动买入，方向与公司回购（累计 13 亿美元、均价约 48 美元）不一致。")
        % (len(sales), sale_usd / 1e6, sum(t["shares"] for t in sales), len(buys), buy_usd / 1e6,
           len(founder_sales["Vladimir Tenev"]),
           sum(t["shares"] * t["price"] for t in founder_sales["Vladimir Tenev"]) / 1e6,
           len(founder_sales["Baiju Bhatt"]),
           sum(t["shares"] * t["price"] for t in founder_sales["Baiju Bhatt"]) / 1e6,
           sum(t["shares"] * t["price"] for t in buys if t["person"] == "Malka Meyer") / 1e6,
           sum(t["shares"] * t["price"] for t in buys if "Payne" in t["person"]) / 1e6),
    ),
    "insider_coverage": dict(
        status="complete", start_date="2023-01-02", end_date="2027-01-02", source_ids=[F4],
        no_records_statement=None,
        limitation="仅覆盖 SEC Form 4 登记的交易。10b5-1 计划的存在与修订、质押、赠与（G 码）与期权行权（M 码）单独计数但不计为主动交易。",
        notes="以 EDGAR submissions 索引合并 2019-2026 全部 Form 4（776 份）为入口，逐份解析 XML 得 794 行非衍生品交易；C 码 72 行为 B 类转 A 类、非交易。",
    ),
    "assumptions": [
        dict(id="A-COE", name="折现率 13.0%（股权成本，基准）／14.5%（悲观）／11.5%（乐观）",
             scenario="base",
             statement="无风险利率 5.21%（2026-12-31 美国 10 年期国债）＋股权风险溢价 4.3%×β 1.80＝12.95%，取 13.0%",
             basis="按用户口径以美国 10 年期国债为机会成本下限；β 未取得 Wind 实测值（返回空），按 2026 年股价 250 日 −39.3%、60 日 −37.5% 的高波动与零售交易量的强周期性假设 1.80，属缺口，敏感区间 11.5%-14.5%",
             source_ids=[FRED, PRICE]),
        dict(id="A-TERMINAL", name="永续增速 3.0%、稳态增量回报 15%",
             scenario="base",
             statement="永续增速 3.0%（美国名义 GDP 长期中枢下沿）、稳态增量资本回报 15%，对应终值再投资率 20%",
             basis="ROE 2025 年 20.6%、2026 年前三季度年化约 20%，随着竞争与利率回落，稳态取 15%；永续增速不超过长期名义 GDP，避免把交易量的周期高点当常态",
             source_ids=[K10, Q3]),
        dict(id="A-PROB", name="三情景概率 30%／45%／25%、安全边际 30%",
             scenario="base",
             statement="悲观 30%、基准 45%、乐观 25%；以基准情景权益价值为锚，要求 30% 折价",
             basis="30% 折价覆盖三项不确定：加密收入何时止跌、费用刚性是否重新抬头、创始人持续减持带来的估值折价",
             source_ids=[PRQ3]),
    ],
    "conflicts": [
        dict(topic="Wind「总营业收入」低于 10-K 的 Total net revenues",
             source_ids=[WIND, K10], resolution_status="resolved",
             detail="FY2024 Wind 2,875 vs 10-K 2,951（差 76）；FY2025 Wind 4,359 vs 10-K 4,473（差 114）；2026 前三季度一致（3,799）",
             resolution="Wind 疑为剔除「其他收入」等科目；趋势与模型一律用 10-K/10-Q 原始披露，Wind 仅作第二来源与增速核对",
             adopted_source=K10),
        dict(topic="PSU 股价目标与当前股价的量级差",
             source_ids=[K8P, PRICE], resolution_status="resolved",
             detail="2026-12 授予的 2,075 万股 PSU 五档股价目标为 278-834 美元，现价 69.96 美元，第一档即为现价的 3.97 倍",
             resolution="不影响事实认定；在激励台账中按「目标—现状」并列，用来判断激励条款是长期期权而非近期现金",
             adopted_source=K8P),
    ],
    "institution_forecasts": [
        dict(id="FC-2027-REV-GT", kind="estimate", institution="国投证券", source_ids=[EST],
             published_at="2026-12-03", estimate_as_of="2026-12-03", locator="2027年预测营业收入",
             period="FY2027", period_type="FY", metric="revenue", value=6865.0, currency="USD",
             unit="USD_million", sample_count=1, calculation=None, notes="评级买入、目标价 91.9 美元"),
        dict(id="FC-2027-REV-CSC", kind="estimate", institution="中信建投", source_ids=[EST],
             published_at="2026-11-02", estimate_as_of="2026-11-02", locator="2027年预测营业收入",
             period="FY2027", period_type="FY", metric="revenue", value=6660.0, currency="USD",
             unit="USD_million", sample_count=1, calculation=None, notes="评级买入、目标价 152 美元"),
        dict(id="FC-2027-REV-HTI", kind="estimate", institution="海通国际", source_ids=[EST],
             published_at="2026-09-22", estimate_as_of="2026-09-22", locator="2027年预测营业收入",
             period="FY2027", period_type="FY", metric="revenue", value=7082.0, currency="USD",
             unit="USD_million", sample_count=1, calculation=None, notes="评级优于大市、目标价 151 美元"),
        dict(id="FC-2027-REV-ZS", kind="estimate", institution="浙商证券", source_ids=[EST],
             published_at="2026-08-30", estimate_as_of="2026-08-30", locator="2027年预测营业收入",
             period="FY2027", period_type="FY", metric="revenue", value=8788.0, currency="USD",
             unit="USD_million", sample_count=1, calculation=None, notes="评级买入、目标价 170.16 美元"),
        dict(id="FC-2027-REV-HX", kind="estimate", institution="华兴证券(香港)", source_ids=[EST],
             published_at="2026-08-13", estimate_as_of="2026-08-13", locator="2027年预测营业收入",
             period="FY2027", period_type="FY", metric="revenue", value=6657.0, currency="USD",
             unit="USD_million", sample_count=1, calculation=None, notes="评级买入、目标价 163.6 美元"),
        dict(id="FC-2027-NI-AGG", kind="estimate", institution="Wind 一致预期（7 家）", source_ids=[EST],
             published_at="2027-01-02", estimate_as_of="2026-12-31", locator="2027年预测归母净利润",
             period="FY2027", period_type="FY", metric="net_profit", value=2717.94, currency="USD",
             unit="USD_million", sample_count=7, calculation=None, notes="同源给出 2027 年 EPS 2.99、一致目标价 141.81 美元"),
    ],
    "quote": dict(ticker="HOOD", exchange="NYSE",
                  security_class="Class A Common Stock, par value $0.0001", currency="USD", price=price,
                  market_cap=market_cap, as_of="2026-12-31T16:00:00-05:00", source_ids=[PRICE],
                  share_count_fact_id="F-2026Q3-SHARES",
                  notes="901 百万股（A 793＋B 108，2026-09-30 封面）×69.96 美元≈630 亿美元；Wind 总市值 629.98 亿美元一致"),
    "valuation": dict(ticker="HOOD", exchange="NYSE",
                      security_class="Class A Common Stock, par value $0.0001", currency="USD",
                      unit="USD_million", as_of_date=AS_OF, method="fcfe", benchmark_scenario="base",
                      required_discount=0.30,
                      margin_basis="以基准情景权益价值为锚，要求 30% 折价覆盖三项不确定：加密交易收入能否止跌、费用刚性是否随新产品重新抬头、创始人四年 18 亿美元减持带来的分配与稀释风险",
                      scenarios=scenarios),
    "operating_model": dict(
        version=1, regulated=True, revenue_id="F-FY2025-REVENUE", profit_id="F-FY2025-NI-PARENT",
        timing_basis="FY2025 已于 2025-12-31 结束并披露；FY2026 已结束但年报未出（预计 2027-02），按过渡年度把收入滚到 2026-12-31 的 5,325、净利率滚到 36.8%，不折现其现金流；FY2027 起按 12-31 折现，折现年数 1.0-6.0。",
        bridge_basis="股权自由现金流口径，净利润已扣利息与税，权益价值不再扣债，也不加回公司自有现金 58.29 亿美元（其中大部分需留在券商子公司满足净资本与清算要求，按经营性现金处理）。少数股东权益 0.77 亿美元不单列扣减，因金额低于权益价值的 0.2%。",
        bridge=[],
        judgments=judgments),
    "price_assessment": dict(
        verdict="unattractive",
        reason="31.75 倍 TTM 市盈率、12.9 倍 PS、6.3 倍 PB 给一家 2026 年前三季度加密收入同比 −48%、股价一年跌 39% 的零售券商定价；按 13% 的股权成本与 3% 永续增速折现，基准权益价值只有当前总市值的三分之一左右，乐观情景仍低于现价。生意本身在变好：客户 2,870 万、平台资产 3,959 亿美元（+19%）、净入金 710 亿（+21%）、事件合约收入增 7 倍、保证金簿 221 亿（+59%）。问题在价格与治理：现价已把 2028-2032 年的成功提前付掉，而两位创始人四年卖出 18 亿美元、没有一笔买入。"),
}

OUT.write_text(json.dumps(pack, ensure_ascii=False, indent=2) + "\n")
print("facts", len(facts), "sources", len(pack["sources"]), "insiders", len(picked),
      "sales", len(sales), round(sale_usd / 1e6, 1), "buys", len(buys), round(buy_usd / 1e6, 1))
