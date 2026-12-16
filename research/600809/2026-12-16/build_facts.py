import json
from pathlib import Path

OUT = Path("/Users/tanghuaizhe/Dev/doubaoInvest/山西汾酒-600809/facts.json")

def src(id, type, name, title, url, published_at, period, locator, coverage, notes, queried_at=None):
    return {"id": id, "type": type, "name": name, "title": title, "url": url,
            "queried_at": queried_at, "published_at": published_at, "period": period,
            "locator": locator, "coverage": coverage, "notes": notes}

sources = [
 src("SRC-FIN-001","financial_skill","同花顺 iFinD","山西汾酒 2021-2025 年度利润表与现金流量表字段","https://www.51ifind.com/",None,"FY2021-FY2025","mcp__ifind__get_security_indicators；查询时间 2026-12-16 08:10 CST",
     ["revenue","net_profit_parent","adjusted_net_profit","gross_margin","roe","cfo","cfi","cff","capex","operating_profit","total_profit","income_tax","depreciation","amortization_intangibles","sales_expense","admin_expense","rd_expense","finance_expense"],
     "合并报表，金额亿元换算为百万元；比率按小数存储。", "2026-12-16T08:10:00+08:00"),
 src("SRC-FIN-002","financial_skill","同花顺 iFinD","山西汾酒 2021-2025 年度资产负债表字段","https://www.51ifind.com/",None,"FY2021-FY2025","mcp__ifind__get_security_indicators；查询时间 2026-12-16 08:12 CST",
     ["total_assets","total_liabilities","equity_parent","cash","inventory","contract_liabilities","receivables_financing","fixed_assets","construction_in_progress","intangible_assets","right_of_use_assets","lease_liability","current_portion_lease","minority_interest"],
     "合并报表，金额亿元换算为百万元。", "2026-12-16T08:12:00+08:00"),
 src("SRC-FIN-003","financial_skill","同花顺 iFinD","山西汾酒 2026Q1/H1/9M 财务与经营字段","https://www.51ifind.com/",None,"2026Q1-2026Q3","mcp__ifind__get_security_indicators；查询时间 2026-12-16 08:20 CST",
     ["revenue","net_profit_parent","adjusted_net_profit","gross_margin","net_margin","roe","debt_to_assets","cfo","capex","operating_profit","income_tax","sales_expense","admin_expense","rd_expense","tax_surcharge","eps_basic"],
     "合并报表；2026Q3 为前三季度累计，单季由累计差分。", "2026-12-16T08:20:00+08:00"),
 src("SRC-FIN-004","financial_skill","同花顺 iFinD","山西汾酒 2020-2025 年末资产负债表字段","https://www.51ifind.com/",None,"FY2020-FY2025","mcp__ifind__get_security_indicators；查询时间 2026-12-16 08:15 CST",
     ["total_assets","total_liabilities","equity_parent","cash","lease_liability","current_portion_lease"],
     "合并报表，金额亿元换算为百万元；用于五年平均权益回报计算。", "2026-12-16T08:15:00+08:00"),
 src("SRC-MKT-001","market_data_skill","同花顺 iFinD","山西汾酒 2026-12-15 收盘行情与估值","https://www.51ifind.com/",None,"2026-12-15","mcp__ifind__get_security_indicators；查询时间 2026-12-16 08:00 CST",
     ["price","market_cap","total_shares","pe_ttm","pb","ps_ttm","ev_ebitda","beta_60m","volatility_annual"],
     "收盘价 150.48 元，总市值 1,835.8022 亿元，总股本 12.1996 亿股。", "2026-12-16T08:00:00+08:00"),
 src("SRC-AR-2025","company_filing","巨潮资讯","山西杏花村汾酒厂股份有限公司 2025 年年度报告","https://static.cninfo.com.cn/finalpage/2026-04-23/1225156714.PDF","2026-04-23","FY2025","年报第三节、第十节财务报告；169 页",
     ["revenue","cost","operating_profit","total_profit","income_tax","net_profit","net_profit_parent","depreciation","amortization","sales_expense","admin_expense","rd_expense","tax_surcharge","consumption_tax","capex","cash","deposits","pledged_deposits","inventory","contract_liabilities","receivables_financing","fixed_assets","cip","intangibles","rou","lease_liability","minority","employees","production","sales_volume","capacity","product_mix","region_mix","channel_mix","top5_customers","top5_suppliers","project_2030"],
     "标准无保留审计意见；关键审计事项为主营业务收入确认。", None),
 src("SRC-AR-2024","company_filing","巨潮资讯","山西杏花村汾酒厂股份有限公司 2024 年年度报告","https://static.cninfo.com.cn/finalpage/2025-04-30/1223414537.PDF","2025-04-30","FY2024","年报第三节、第十节",
     ["revenue","net_profit_parent","gross_margin","roe","debt_to_assets","sales_volume","capacity","dividend"],
     "用于 2024 年销量、吨价、分红与同业对比。", None),
 src("SRC-Q1-2026","company_filing","巨潮资讯","山西汾酒 2026 年第一季度报告","https://static.cninfo.com.cn/finalpage/2026-04-30/1225254545.PDF","2026-04-30","2026Q1","合并利润表、资产负债表、现金流量表",
     ["revenue","net_profit_parent","cfo","contract_liabilities","cash","receivables_financing","inventory"],
     "未经审计。", None),
 src("SRC-H1-2026","company_filing","巨潮资讯","山西汾酒 2026 年半年度报告","https://static.cninfo.com.cn/finalpage/2026-08-31/1225535289.PDF","2026-08-31","2026H1","合并财务报表及经营讨论",
     ["revenue","net_profit_parent","gross_margin","sales_expense","tax_surcharge","contract_liabilities","cash","inventory"],
     "未经审计。", None),
 src("SRC-Q3-2026","company_filing","巨潮资讯","山西汾酒 2026 年第三季度报告","https://static.cninfo.com.cn/finalpage/2026-10-29/1225636805.PDF","2026-10-29","2026Q3","合并利润表、资产负债表、现金流量表",
     ["revenue","net_profit_parent","adjusted_net_profit","operating_profit","income_tax","cfo","capex","cash","deposits","inventory","contract_liabilities","receivables_financing","cip","rou","lease_liability","minority","total_assets","total_liabilities","equity_parent","eps_basic"],
     "未经审计；租赁负债与使用权资产在 Q3 突增，附注未解释。", None),
 src("SRC-OPS-2026Q1","company_filing","巨潮资讯","山西汾酒 2026 年第一季度经营数据公告","https://static.cninfo.com.cn/finalpage/2026-04-30/1225254384.PDF","2026-04-30","2026Q1","按产品、渠道、地区及经销商",
     ["revenue_fenjiu","revenue_other","revenue_agent","revenue_direct","revenue_province","revenue_outprov","dealers"],
     "未经审计。", None),
 src("SRC-OPS-2026Q3","company_filing","巨潮资讯","山西汾酒 2026 年前三季度经营数据公告","https://static.cninfo.com.cn/finalpage/2026-10-29/1225636798.PDF","2026-10-29","2026Q1-Q3","按产品、渠道、地区及经销商",
     ["revenue_fenjiu","revenue_other","revenue_agent","revenue_direct","revenue_province","revenue_outprov","dealers"],
     "未经审计。", None),
 src("SRC-DIV-2025","company_filing","巨潮资讯","山西汾酒 2025 年度利润分配预案公告","https://static.cninfo.com.cn/finalpage/2026-04-23/1225156722.PDF","2026-04-23","FY2025","分配预案",
     ["dps","dividend_total","payout_ratio"],
     "每 10 股派 65.60 元，合计 80.03 亿元，占归母净利 65.35%。", None),
 src("SRC-DIV-PLAN","company_filing","巨潮资讯","山西汾酒 2025-2027 年度股东分红回报规划","https://static.cninfo.com.cn/finalpage/2026-04-23/1225156711.PDF","2026-04-23","FY2025-FY2027","规划正文",
     ["payout_commitment"],
     "每年度现金分红总额不低于当年归母净利的 65%。", None),
 src("SRC-HOLD-2024","company_filing","巨潮资讯","关于控股股东增持公司股份结果的公告","https://static.cninfo.com.cn/finalpage/2024-09-11/1221191240.PDF","2024-09-11","2024-03-11 至 2024-09-10","增持结果",
     ["insider_increase"],
     "汾酒集团增持 96.79 万股，金额 1.91226 亿元，持股 56.57%→56.65%。", None),
 src("SRC-HOLD-2025A","company_filing","巨潮资讯","股东减持股份结果公告（2025-02-21）","https://static.cninfo.com.cn/finalpage/2025-02-21/1222593895.PDF","2025-02-21","2024-12-23 至 2025-02-19","减持结果",
     ["insider_decrease"],
     "华创鑫睿减持 630 万股，金额 11.395239 亿元，持股 11.02%→10.50%。", None),
 src("SRC-HOLD-2025B","company_filing","巨潮资讯","股东减持股份结果公告（2025-12-04）","https://static.cninfo.com.cn/finalpage/2025-12-04/1224847290.PDF","2025-12-04","2025-10-21 至 2025-12-01","减持结果",
     ["insider_decrease"],
     "华创鑫睿减持 1,620.0599 万股，金额 29.74350927 亿元，持股 10.50%→9.17%；联和基金清算退出。", None),
 src("SRC-CONTROL-2026","company_filing","巨潮资讯","关于控股股东与实际控制人之间产权层级减少事项完成工商变更登记的公告","https://static.cninfo.com.cn/finalpage/2026-06-05/1225352571.PDF","2026-06-05","2025-12 至 2026-06","产权层级变更",
     ["control_chain"],
     "山西国资运营公司所持汾酒集团 90% 股权划转至山西省国资委直接持有；实控人仍为山西省国资委。", None),
 src("SRC-REL-2026","company_filing","巨潮资讯","关于 2026 年度日常关联交易计划的公告","https://static.cninfo.com.cn/finalpage/2026-04-23/1225156723.PDF","2026-04-23","FY2026","关联交易计划",
     ["related_party_sales","related_party_purchases","related_party_rent"],
     "2026 年预计关联交易 2.4934 亿元，其中租赁费 0.4019 亿元；2025 年实际 1.4646 亿元。", None),
 src("SRC-IND-2025","industry","上海证券报","五粮液 2025 年度报告摘要：白酒行业产量、收入、利润","https://paper.cnstock.com/html/2026-05/06/content_2212529.htm","2026-05-06","FY2025","行业情况",
     ["industry_output","industry_revenue","industry_profit"],
     "国家统计局数据：2025 年产量 354.9 万千升（-12.1%）、销售收入 5,724 亿元（-7.5%）、利润总额 1,884 亿元（-13.3%）。", None),
 src("SRC-IND-2026","industry","新浪财经","259 万千升，白酒产量又降了","https://finance.sina.com.cn/jjxw/2026-11-19/doc-inizfunn4642404.shtml","2026-11-19","2026年1-10月","国家统计局产量数据",
     ["industry_output_2026"],
     "2026 年 1-10 月规上白酒产量 259.2 万千升（-4.3%），10 月单月 23.9 万千升（-8.1%）。", None),
 src("SRC-IND-2026Q3","industry","中华网财经","1300 万千升到 259 万千升：白酒产量数据的另一面","https://finance.china.com/wine/13004693/20261127/49914402.html","2026-11-27","2026Q1-Q3","行业与 19 家上市公司合计",
     ["industry_listed_revenue","industry_listed_profit"],
     "2026 前三季度 19 家 A 股白酒上市公司合计营收 2,655.08 亿元（-7.63%）、归母净利 973.68 亿元（-9.55%）。", None),
 src("SRC-KPMG-2026","industry","中国酒业协会/毕马威","2026 中国白酒市场中期研究报告","https://assets.kpmg.com/content/dam/kpmgsites/cn/pdf/zh/2026/06/2026-chinese-baijiu-market-mid-term-research-report.pdf","2026-06-01","2026H1","调研数据",
     ["industry_survey"],
     "86.7% 企业营业利润下降、56.6% 经销商价格倒挂加剧、74.1% 客单价下降、61.2% 客户数减少。", None),
 src("SRC-CHANNEL-2026","media","微博/新浪财经","渠道调研与酒价内参（2026-12）","https://m.weibo.cn/", "2026-12-13","2026-12","渠道批价与库存",
     ["channel_price","channel_inventory"],
     "弱证据：青花30/青花20/老白汾10/玻汾批价约 670/350-360/115/41 元；渠道库存 2-3 个月；回款 90%+。仅作线索，不作核心财务证据。", None),
 src("SRC-FC-001","financial_skill","东方财富研报接口","山西汾酒机构研报 EPS 预测汇总","https://reportapi.eastmoney.com/report/list?cb=&pageSize=50&industryCode=&rating=&ratingChange=&beginTime=2026-06-01&endTime=2026-12-16&pageNo=1&fields=&qType=0&orgCode=&code=600809&rcode=&p=1&pageNum=1","2026-12-16","2026-06-01 至 2026-12-16","11 篇研报，8 家独立机构",
     ["eps_2026","eps_2027","eps_2028"],
     "逐篇抓取，按机构去重；EPS 为归母口径。", "2026-12-16T08:30:00+08:00"),
 src("SRC-FC-002","financial_skill","同花顺 iFinD","山西汾酒一致预期","https://www.51ifind.com/",None,"2026E-2028E","mcp__ifind__get_security_indicators；查询时间 2026-12-16 08:35 CST",
     ["revenue_2026e","net_profit_2026e","eps_2026e","revenue_2027e","net_profit_2027e","eps_2027e","revenue_2028e","net_profit_2028e","eps_2028e"],
     "一致预期：2026E 营收 330.44 亿元、归母 93.32 亿元、EPS 7.65；2027E 348.24 亿元、101.44 亿元、8.31；2028E 373.70 亿元、111.65 亿元、9.15。", "2026-12-16T08:35:00+08:00"),
 src("SRC-HISTORY","financial_skill","同花顺 iFinD","山西汾酒 2012-2017 年收入与归母净利","https://www.51ifind.com/",None,"FY2012-FY2017","mcp__ifind__get_security_indicators；查询时间 2026-12-16 08:40 CST",
     ["revenue_history","net_profit_history"],
     "用于 2013-2015 调整期恢复基率；2012 营收 64.79 亿元、归母 13.27 亿元；2014 营收 39.16 亿元、归母 3.56 亿元；2017 营收 60.37 亿元、归母 9.44 亿元。", "2026-12-16T08:40:00+08:00"),
]

facts=[]
def add(id, category, metric, label, value, unit, period, period_type, data_date, disclosed_at, source_ids, status="reported", source_field=None, calculation=None, restated=False, confidence="high", notes=None):
    fact={"id":id,"category":category,"metric":metric,"label":label,"value":value,"unit":unit,
          "period":period,"period_type":period_type,"data_date":data_date,"disclosed_at":disclosed_at,
          "source_ids":source_ids,"source_field":source_field,"status":status,"calculation":calculation,
          "restated":restated,"confidence":confidence,"notes":notes}
    facts.append(fact)

def calc(id, metric, label, value, unit, period, period_type, data_date, source_ids, formula, inputs, notes=None):
    add(id,"financial",metric,label,value,unit,period,period_type,data_date,None,source_ids,
        status="calculated",calculation={"formula":formula,"input_fact_ids":inputs},notes=notes)

# ---- five-year nine trends ----
years={
 2021:dict(rev=19971.0,gm=0.7491,nm=0.2661,roe=0.4204,da=0.4797,adj=5259.0,cfo=7645.0,cfi=-4837.0,cff=-183.0,np=5314.0,ta=29955.0,tl=14368.0,eq=15223.0),
 2022:dict(rev=26214.0,gm=0.7536,nm=0.3088,roe=0.4474,da=0.4073,adj=8087.0,cfo=10310.0,cfi=-2894.0,cff=-2208.0,np=8096.0,ta=36686.0,tl=14941.0,eq=21321.0),
 2023:dict(rev=31928.0,gm=0.7531,nm=0.3269,roe=0.4306,da=0.3588,adj=10445.0,cfo=7225.0,cfi=-10220.0,cff=-4432.0,np=10438.0,ta=44096.0,tl=15821.0,eq=27837.0),
 2024:dict(rev=36011.0,gm=0.7620,nm=0.3400,roe=0.3968,da=0.3419,adj=12246.0,cfo=12172.0,cfi=-3929.0,cff=-5734.0,np=12243.0,ta=53495.0,tl=18291.0,eq=34754.0),
 2025:dict(rev=38718.0,gm=0.7485,nm=0.3162,roe=0.3348,da=0.2874,adj=12253.0,cfo=9014.0,cfi=2201.0,cff=-7762.0,np=12246.0,ta=56323.0,tl=16189.0,eq=39633.0),
}
for y,d in years.items():
    p=f"FY{y}"; dt=f"{y}-12-31"; disc=f"{y+1}-04-30"
    add(f"F-{p}-REVENUE","financial","revenue","营业收入",d["rev"],"CNY_million",p,"FY",dt,disc,["SRC-FIN-001"],source_field="revenue")
    add(f"F-{p}-GROSS-MARGIN","financial","gross_margin","毛利率",d["gm"],"ratio",p,"FY",dt,disc,["SRC-FIN-001"],source_field="gross_margin")
    add(f"F-{p}-NET-PROFIT","financial","net_profit_parent","归母净利润",d["np"],"CNY_million",p,"FY",dt,disc,["SRC-FIN-001"],source_field="net_profit_parent")
    add(f"F-{p}-NET-MARGIN","financial","net_margin","净利率",d["nm"],"ratio",p,"FY",dt,disc,["SRC-FIN-001"],
        status="calculated",calculation={"formula":"net_profit_parent / revenue","input_fact_ids":[f"F-{p}-NET-PROFIT",f"F-{p}-REVENUE"]})
    add(f"F-{p}-ROE","financial","roe","净资产收益率",d["roe"],"ratio",p,"FY",dt,disc,["SRC-FIN-001"],source_field="roe")
    add(f"F-{p}-TOTAL-ASSETS","financial","total_assets","总资产",d["ta"],"CNY_million",p,"FY",dt,disc,["SRC-FIN-002"],source_field="total_assets")
    add(f"F-{p}-TOTAL-LIAB","financial","total_liabilities","总负债",d["tl"],"CNY_million",p,"FY",dt,disc,["SRC-FIN-002"],source_field="total_liabilities")
    add(f"F-{p}-DEBT-TO-ASSETS","financial","debt_to_assets","资产负债率",d["da"],"ratio",p,"FY",dt,disc,["SRC-FIN-002"],
        status="calculated",calculation={"formula":"total_liabilities / total_assets","input_fact_ids":[f"F-{p}-TOTAL-LIAB",f"F-{p}-TOTAL-ASSETS"]})
    add(f"F-{p}-ADJ-NET-PROFIT","financial","adjusted_net_profit","扣非归母净利润",d["adj"],"CNY_million",p,"FY",dt,disc,["SRC-FIN-001"],source_field="adjusted_net_profit")
    add(f"F-{p}-CFO","financial","cfo","经营活动现金流净额",d["cfo"],"CNY_million",p,"FY",dt,disc,["SRC-FIN-001"],source_field="cfo")
    add(f"F-{p}-CFI","financial","cfi","投资活动现金流净额",d["cfi"],"CNY_million",p,"FY",dt,disc,["SRC-FIN-001"],source_field="cfi")
    add(f"F-{p}-CFF","financial","cff","筹资活动现金流净额",d["cff"],"CNY_million",p,"FY",dt,disc,["SRC-FIN-001"],source_field="cff")
    add(f"F-{p}-EQUITY","financial","equity_parent","归母权益",d["eq"],"CNY_million",p,"FY",dt,disc,["SRC-FIN-002"],source_field="equity_parent")

# growth
for y,prev in [(2022,2021),(2023,2022),(2024,2023),(2025,2024)]:
    p=f"FY{y}"; pp=f"FY{prev}"
    add(f"F-{p}-REV-GROWTH","financial","revenue_growth","营业收入同比",None,"ratio",p,"FY",f"{y}-12-31",f"{y+1}-04-30",["SRC-FIN-001"],
        status="calculated",calculation={"formula":f"F-{p}-REVENUE / F-{pp}-REVENUE - 1","input_fact_ids":[f"F-{p}-REVENUE",f"F-{pp}-REVENUE"]})
    add(f"F-{p}-ADJ-GROWTH","financial","adjusted_net_profit_growth","扣非归母净利同比",None,"ratio",p,"FY",f"{y}-12-31",f"{y+1}-04-30",["SRC-FIN-001"],
        status="calculated",calculation={"formula":f"F-{p}-ADJ-NET-PROFIT / F-{pp}-ADJ-NET-PROFIT - 1","input_fact_ids":[f"F-{p}-ADJ-NET-PROFIT",f"F-{pp}-ADJ-NET-PROFIT"]})

# set known growth values (calculated; keep source)
growth={2022:0.3126,2023:0.2180,2024:0.1279,2025:0.0752}
adjg={2022:0.5378,2023:0.2916,2024:0.1724,2025:0.0006}
for f in facts:
    if f["metric"]=="revenue_growth": f["value"]=growth[int(f["period"][2:])]
    if f["metric"]=="adjusted_net_profit_growth": f["value"]=adjg[int(f["period"][2:])]

# 2020 equity for averages
add("F-FY2020-EQUITY","financial","equity_parent","归母权益",9777.0,"CNY_million","FY2020","FY","2020-12-31","2021-04-30",["SRC-FIN-004"],source_field="equity_parent")

# ---- 2025 detail ----
add("F-FY2025-COST","financial","cost","营业成本",9736.7,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="cost")
add("F-FY2025-OPERATING-PROFIT","financial","operating_profit","营业利润",16661.0,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="operating_profit")
add("F-FY2025-TOTAL-PROFIT","financial","total_profit","利润总额",16650.0,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="total_profit")
add("F-FY2025-INCOME-TAX","financial","income_tax","所得税费用",4355.0,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="income_tax")
add("F-FY2025-NET-PROFIT","financial","net_profit","净利润",12295.0,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="net_profit")
add("F-FY2025-EFFECTIVE-TAX","financial","effective_tax_rate","有效税率",0.2616,"ratio","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],
    status="calculated",calculation={"formula":"income_tax / total_profit","input_fact_ids":["F-FY2025-INCOME-TAX","F-FY2025-TOTAL-PROFIT"]})
add("F-FY2025-DEPRECIATION","financial","depreciation","折旧",229.5,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="depreciation")
add("F-FY2025-AMORT-INTANGIBLE","financial","amortization_intangibles","无形资产摊销",33.3,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="amortization")
add("F-FY2025-SALES-EXP","financial","sales_expense","销售费用",4101.6,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="sales_expense")
add("F-FY2025-ADMIN-EXP","financial","admin_expense","管理费用",1452.6,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="admin_expense")
add("F-FY2025-RD-EXP","financial","rd_expense","研发费用",174.3,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="rd_expense")
add("F-FY2025-FINANCE-EXP","financial","finance_expense","财务费用",-20.0,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="finance_expense")
add("F-FY2025-TAX-SURCHARGE","financial","tax_surcharge","税金及附加",6915.5,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="tax_surcharge")
add("F-FY2025-CONSUMPTION-TAX","financial","consumption_tax","消费税",5802.5,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="consumption_tax")
add("F-FY2025-CAPEX","financial","capex","购建长期资产支付的现金",1194.3,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="capex")
add("F-FY2025-FCF","financial","free_cash_flow","自由现金流（CFO-capex）",7820.0,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-FIN-001"],
    status="calculated",calculation={"formula":"cfo - capex","input_fact_ids":["F-FY2025-CFO","F-FY2025-CAPEX"]})
add("F-FY2025-NOPAT","financial","nopat","税后经营利润",12302.0,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-FIN-001"],
    status="calculated",calculation={"formula":"operating_profit * (1 - effective_tax_rate)","input_fact_ids":["F-FY2025-OPERATING-PROFIT","F-FY2025-EFFECTIVE-TAX"]})
add("F-FY2025-AVG-EQUITY","financial","average_equity","平均归母权益",37194.0,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-FIN-002"],
    status="calculated",calculation={"formula":"(equity_parent_2024 + equity_parent_2025) / 2","input_fact_ids":["F-FY2024-EQUITY","F-FY2025-EQUITY"]})
add("F-FY2025-ROIC","financial","roic","投入资本回报率（含全部现金）",0.329,"ratio","FY2025","FY","2025-12-31","2026-04-23",["SRC-FIN-001"],
    status="calculated",calculation={"formula":"nopat / (average_equity + interest_bearing_debt)","input_fact_ids":["F-FY2025-NOPAT","F-FY2025-AVG-EQUITY"]},notes="分母未扣现金，为保守口径；剔除净现金后 ROIC 超过 100%。")

add("F-FY2025-CASH","financial","cash","货币资金",9766.9,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="cash")
add("F-FY2025-DEPOSITS","financial","deposits","短期定期存款及利息",19400.4,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="deposits")
add("F-FY2025-PLEDGED-DEPOSITS","financial","pledged_deposits","已质押定期存款",3730.0,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="pledged_deposits")
add("F-FY2025-LEASE-DEBT","financial","lease_debt","租赁负债（含一年内）",196.9,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="lease_liability")
add("F-FY2025-NET-CASH","financial","net_cash","净现金",25240.4,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],
    status="calculated",calculation={"formula":"cash + deposits - pledged_deposits - lease_debt","input_fact_ids":["F-FY2025-CASH","F-FY2025-DEPOSITS","F-FY2025-PLEDGED-DEPOSITS","F-FY2025-LEASE-DEBT"]})
add("F-FY2025-INVENTORY","financial","inventory","存货",14391.5,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="inventory")
add("F-FY2025-CONTRACT-LIAB","financial","contract_liabilities","合同负债",7006.7,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="contract_liabilities")
add("F-FY2025-RECEIVABLES-FIN","financial","receivables_financing","应收款项融资",2060.3,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="receivables_financing")
add("F-FY2025-FIXED-ASSETS","financial","fixed_assets","固定资产",3250.4,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="fixed_assets")
add("F-FY2025-CIP","financial","construction_in_progress","在建工程",2879.4,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="cip")
add("F-FY2025-INTANGIBLES","financial","intangible_assets","无形资产",1202.2,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="intangibles")
add("F-FY2025-ROU","financial","right_of_use_assets","使用权资产",198.7,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="rou")
add("F-FY2025-GOODWILL","financial","goodwill","商誉",0.0,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="goodwill")
add("F-FY2025-MINORITY","financial","minority_interest","少数股东权益",501.3,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="minority")

# ---- 2026 9M ----
add("F-2026Q3-REVENUE","financial","revenue","营业收入（前三季）",28381.9,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="revenue")
add("F-2026Q3-GROSS-MARGIN","financial","gross_margin","毛利率（前三季）",0.7401,"ratio","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-FIN-003"],source_field="gross_margin")
add("F-2026Q3-NET-PROFIT","financial","net_profit_parent","归母净利润（前三季）",8337.9,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="net_profit_parent")
add("F-2026Q3-NET-MARGIN","financial","net_margin","净利率（前三季）",0.2938,"ratio","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-FIN-003"],
    status="calculated",calculation={"formula":"net_profit_parent / revenue","input_fact_ids":["F-2026Q3-NET-PROFIT","F-2026Q3-REVENUE"]})
add("F-2026Q3-ROE","financial","roe","加权 ROE（前三季）",0.2026,"ratio","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-FIN-003"],source_field="roe")
add("F-2026Q3-ADJ-NET-PROFIT","financial","adjusted_net_profit","扣非归母净利润（前三季）",8337.1,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="adjusted_net_profit")
add("F-2026Q3-OPERATING-PROFIT","financial","operating_profit","营业利润（前三季）",11522.8,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="operating_profit")
add("F-2026Q3-INCOME-TAX","financial","income_tax","所得税费用（前三季）",3143.6,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="income_tax")
add("F-2026Q3-SALES-EXP","financial","sales_expense","销售费用（前三季）",3620.3,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="sales_expense")
add("F-2026Q3-ADMIN-EXP","financial","admin_expense","管理费用（前三季）",960.0,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-FIN-003"],source_field="admin_expense")
add("F-2026Q3-RD-EXP","financial","rd_expense","研发费用（前三季）",121.0,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-FIN-003"],source_field="rd_expense")
add("F-2026Q3-TAX-SURCHARGE","financial","tax_surcharge","税金及附加（前三季）",4902.0,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="tax_surcharge")
add("F-2026Q3-CFO","financial","cfo","经营活动现金流净额（前三季）",7934.3,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="cfo")
add("F-2026Q3-CAPEX","financial","capex","购建长期资产支付的现金（前三季）",623.1,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="capex")
add("F-2026Q3-EPS","financial","eps_basic","基本每股收益（前三季）",6.83,"CNY_per_share","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="eps_basic")

add("F-2026Q3-CASH","financial","cash","货币资金",6868.5,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="cash")
add("F-2026Q3-DEPOSITS","financial","deposits","其他流动资产（定期存款）",21292.2,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="deposits")
add("F-2026Q3-LEASE-DEBT","financial","lease_debt","租赁负债（含一年内）",2235.5,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="lease_liability")
add("F-2026Q3-NET-CASH","financial","net_cash","净现金",22195.0,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],
    status="calculated",calculation={"formula":"cash + deposits - pledged_deposits_2025 - lease_debt","input_fact_ids":["F-2026Q3-CASH","F-2026Q3-DEPOSITS","F-FY2025-PLEDGED-DEPOSITS","F-2026Q3-LEASE-DEBT"]},notes="质押存款沿用 2025 年报 37.30 亿元；2026Q3 未披露明细，属保守处理。")
add("F-2026Q3-INVENTORY","financial","inventory","存货",14361.9,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="inventory")
add("F-2026Q3-CONTRACT-LIAB","financial","contract_liabilities","合同负债",5612.7,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="contract_liabilities")
add("F-2026Q3-RECEIVABLES-FIN","financial","receivables_financing","应收款项融资",2269.0,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="receivables_financing")
add("F-2026Q3-CIP","financial","construction_in_progress","在建工程",3704.6,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="cip")
add("F-2026Q3-ROU","financial","right_of_use_assets","使用权资产",2443.8,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="rou")
add("F-2026Q3-TOTAL-ASSETS","financial","total_assets","总资产",58718.0,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="total_assets")
add("F-2026Q3-TOTAL-LIAB","financial","total_liabilities","总负债",18182.0,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="total_liabilities")
add("F-2026Q3-EQUITY","financial","equity_parent","归母权益",39994.0,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="equity_parent")
add("F-2026Q3-MINORITY","financial","minority_interest","少数股东权益",542.4,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],source_field="minority")
add("F-2026Q3-DEBT-TO-ASSETS","financial","debt_to_assets","资产负债率",0.3096,"ratio","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-Q3-2026"],
    status="calculated",calculation={"formula":"total_liabilities / total_assets","input_fact_ids":["F-2026Q3-TOTAL-LIAB","F-2026Q3-TOTAL-ASSETS"]})

# quarterly
add("F-2026Q1-REVENUE","financial","revenue","营业收入（Q1）",14923.2,"CNY_million","2026Q1","Q1","2026-03-31","2026-04-30",["SRC-Q1-2026"],source_field="revenue")
add("F-2026Q1-NET-PROFIT","financial","net_profit_parent","归母净利润（Q1）",5382.6,"CNY_million","2026Q1","Q1","2026-03-31","2026-04-30",["SRC-Q1-2026"],source_field="net_profit_parent")
add("F-2026Q1-CFO","financial","cfo","经营现金流（Q1）",8253.6,"CNY_million","2026Q1","Q1","2026-03-31","2026-04-30",["SRC-Q1-2026"],source_field="cfo")
add("F-2026Q1-CONTRACT-LIAB","financial","contract_liabilities","合同负债（Q1末）",7903.7,"CNY_million","2026Q1","Q1","2026-03-31","2026-04-30",["SRC-Q1-2026"],source_field="contract_liabilities")
add("F-2026H1-REVENUE","financial","revenue","营业收入（H1）",21044.4,"CNY_million","2026H1","H1","2026-06-30","2026-08-31",["SRC-H1-2026"],source_field="revenue")
add("F-2026H1-NET-PROFIT","financial","net_profit_parent","归母净利润（H1）",6439.3,"CNY_million","2026H1","H1","2026-06-30","2026-08-31",["SRC-H1-2026"],source_field="net_profit_parent")
add("F-2026H1-CONTRACT-LIAB","financial","contract_liabilities","合同负债（H1末）",6658.1,"CNY_million","2026H1","H1","2026-06-30","2026-08-31",["SRC-H1-2026"],source_field="contract_liabilities")
add("F-2026Q2-REVENUE","financial","revenue","营业收入（Q2，差分）",6121.2,"CNY_million","2026Q2","Q2","2026-06-30","2026-08-31",["SRC-Q1-2026","SRC-H1-2026"],
    status="calculated",calculation={"formula":"H1 revenue - Q1 revenue","input_fact_ids":["F-2026H1-REVENUE","F-2026Q1-REVENUE"]})
add("F-2026Q2-NET-PROFIT","financial","net_profit_parent","归母净利润（Q2，差分）",1056.7,"CNY_million","2026Q2","Q2","2026-06-30","2026-08-31",["SRC-Q1-2026","SRC-H1-2026"],
    status="calculated",calculation={"formula":"H1 net profit - Q1 net profit","input_fact_ids":["F-2026H1-NET-PROFIT","F-2026Q1-NET-PROFIT"]})
add("F-2026Q3-SINGLE-REVENUE","financial","revenue","营业收入（Q3，差分）",7337.5,"CNY_million","2026Q3","Q3","2026-09-30","2026-10-29",["SRC-H1-2026","SRC-Q3-2026"],
    status="calculated",calculation={"formula":"9M revenue - H1 revenue","input_fact_ids":["F-2026Q3-REVENUE","F-2026H1-REVENUE"]})
add("F-2026Q3-SINGLE-NET-PROFIT","financial","net_profit_parent","归母净利润（Q3，差分）",1898.6,"CNY_million","2026Q3","Q3","2026-09-30","2026-10-29",["SRC-H1-2026","SRC-Q3-2026"],
    status="calculated",calculation={"formula":"9M net profit - H1 net profit","input_fact_ids":["F-2026Q3-NET-PROFIT","F-2026H1-NET-PROFIT"]})

# ---- operating 2025 ----
add("F-FY2025-SALES-VOLUME","operating","sales_volume","成品酒销量",269104.45,"kl","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="sales_volume",notes="同比 +21.99%。")
add("F-FY2024-SALES-VOLUME","operating","sales_volume","成品酒销量",220602.70,"kl","FY2024","FY","2024-12-31","2025-04-30",["SRC-AR-2024"],source_field="sales_volume")
add("F-FY2025-PRODUCTION","operating","production","成品酒产量",258364.29,"kl","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="production")
add("F-FY2025-CAPACITY","operating","capacity","成品酒设计产能",265000.0,"kl","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],source_field="capacity")
add("F-FY2025-UTILIZATION","operating","capacity_utilization","产能利用率",0.975,"ratio","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],
    status="calculated",calculation={"formula":"production / capacity","input_fact_ids":["F-FY2025-PRODUCTION","F-FY2025-CAPACITY"]})
add("F-FY2025-ASP","operating","asp","吨价（收入/销量）",143900.0,"CNY_per_kl","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],
    status="calculated",calculation={"formula":"revenue / sales_volume","input_fact_ids":["F-FY2025-REVENUE","F-FY2025-SALES-VOLUME"]},notes="14.39 万元/千升，同比约 -11.8%。")
add("F-FY2024-ASP","operating","asp","吨价（收入/销量）",163200.0,"CNY_per_kl","FY2024","FY","2024-12-31","2025-04-30",["SRC-AR-2024"],
    status="calculated",calculation={"formula":"revenue / sales_volume","input_fact_ids":["F-FY2024-REVENUE","F-FY2024-SALES-VOLUME"]})
add("F-FY2025-FINISHED-INV","operating","finished_inventory","成品酒库存",114942.11,"kl","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],notes="同比 -9.32%。")
add("F-FY2025-SEMI-INV","operating","semi_finished_inventory","半成品（含基础酒）",227285.68,"kl","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"])

add("F-FY2025-FENJIU-REV","operating","fenjiu_revenue","汾酒收入",37441.4,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],notes="同比 +7.72%，毛利率 75.67%。")
add("F-FY2025-FENJIU-GM","operating","fenjiu_gross_margin","汾酒毛利率",0.7567,"ratio","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"])
add("F-FY2025-OTHER-REV","operating","other_alcohol_revenue","其他酒类收入",1151.4,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],notes="同比 +3.09%，毛利率 51.62%。")
add("F-FY2025-OTHER-GM","operating","other_alcohol_gross_margin","其他酒类毛利率",0.5162,"ratio","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"])
add("F-FY2025-PROVINCE-REV","operating","province_revenue","省内收入",13390.5,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],notes="同比 -0.81%，毛利率 75.99%。")
add("F-FY2025-PROVINCE-GM","operating","province_gross_margin","省内毛利率",0.7599,"ratio","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"])
add("F-FY2025-OUTPROV-REV","operating","outprovince_revenue","省外收入",25202.2,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],notes="同比 +12.64%，毛利率 74.40%。")
add("F-FY2025-OUTPROV-GM","operating","outprovince_gross_margin","省外毛利率",0.7440,"ratio","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"])
add("F-FY2025-ONLINE-REV","operating","online_revenue","线上销售收入",2425.2,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],notes="同比 +15.21%。")
add("F-FY2025-TOP5-CUST","operating","top5_customer_revenue","前五名客户销售额",4658.5,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],notes="占年度销售总额 12.03%，无关联方。")
add("F-FY2025-TOP5-SUP","operating","top5_supplier_purchase","前五名供应商采购额",1827.4,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],notes="占年度采购总额 23.38%，无关联方。")
add("F-FY2025-EMPLOYEES","operating","employees","在职员工",14026,"person","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],notes="生产 8,947、销售 1,434、技术 536、财务 232、行政 258、管理辅助 2,619。")
add("F-FY2025-REV-PER-EMP","operating","revenue_per_employee","人均创收",276.0,"CNY_thousand_per_person","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],
    status="calculated",calculation={"formula":"revenue / employees","input_fact_ids":["F-FY2025-REVENUE","F-FY2025-EMPLOYEES"]})
add("F-FY2025-NP-PER-EMP","operating","net_profit_per_employee","人均净利",87.3,"CNY_thousand_per_person","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],
    status="calculated",calculation={"formula":"net_profit_parent / employees","input_fact_ids":["F-FY2025-NET-PROFIT","F-FY2025-EMPLOYEES"]})

# 2026 mix
add("F-2026Q3-FENJIU-REV","operating","fenjiu_revenue","汾酒收入（前三季）",27816.8,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-OPS-2026Q3"],notes="同比 -13.54%。")
add("F-2026Q3-OTHER-REV","operating","other_alcohol_revenue","其他酒类收入（前三季）",410.2,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-OPS-2026Q3"],notes="同比 -36.63%。")
add("F-2026Q3-AGENT-REV","operating","agent_revenue","代理渠道收入（前三季）",26142.6,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-OPS-2026Q3"],notes="同比 -15.06%。")
add("F-2026Q3-DIRECT-REV","operating","direct_revenue","直销/电商收入（前三季）",2084.5,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-OPS-2026Q3"],notes="同比 +2.06%。")
add("F-2026Q3-PROVINCE-REV","operating","province_revenue","省内收入（前三季）",10539.0,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-OPS-2026Q3"],notes="同比 -4.23%。")
add("F-2026Q3-OUTPROV-REV","operating","outprovince_revenue","省外收入（前三季）",17688.0,"CNY_million","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-OPS-2026Q3"],notes="同比 -18.91%。")
add("F-2026Q1-PROVINCE-REV","operating","province_revenue","省内收入（Q1）",6087.0,"CNY_million","2026Q1","Q1","2026-03-31","2026-04-30",["SRC-OPS-2026Q1"],notes="同比 +0.06%。")
add("F-2026Q1-OUTPROV-REV","operating","outprovince_revenue","省外收入（Q1）",8794.3,"CNY_million","2026Q1","Q1","2026-03-31","2026-04-30",["SRC-OPS-2026Q1"],notes="同比 -15.41%。")
add("F-2026Q3-DEALERS","operating","dealers","经销商数量",4321,"count","2026Q1-Q3","9M","2026-09-30","2026-10-29",["SRC-OPS-2026Q3"],notes="省内汾酒 553/其他 257，省外汾酒 2,898/其他 613；较 2025 年末 4,455 净减 134，省外净减 141。")
add("F-2026Q1-DEALERS","operating","dealers","经销商数量（Q1末）",4408,"count","2026Q1","Q1","2026-03-31","2026-04-30",["SRC-OPS-2026Q1"],notes="省内汾酒 564/其他 202，省外汾酒 2,978/其他 664。")
add("F-FY2025-DEALERS","operating","dealers","经销商数量（2025末）",4455,"count","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"])

# tax / expense ratios
for id,metric,label,value,period,dt,disc,srcid in [
 ("F-FY2025-SALES-EXP-RATIO","sales_expense_ratio","销售费用率",0.1059,"FY2025","2025-12-31","2026-04-23","SRC-AR-2025"),
 ("F-FY2025-ADMIN-EXP-RATIO","admin_expense_ratio","管理费用率",0.0375,"FY2025","2025-12-31","2026-04-23","SRC-AR-2025"),
 ("F-FY2025-RD-EXP-RATIO","rd_expense_ratio","研发费用率",0.0045,"FY2025","2025-12-31","2026-04-23","SRC-AR-2025"),
 ("F-FY2025-TAX-RATIO","tax_surcharge_ratio","税金及附加率",0.1786,"FY2025","2025-12-31","2026-04-23","SRC-AR-2025"),
 ("F-2026Q3-SALES-EXP-RATIO","sales_expense_ratio","销售费用率（前三季）",0.1276,"2026Q1-Q3","2026-09-30","2026-10-29","SRC-Q3-2026"),
 ("F-2026Q3-TAX-RATIO","tax_surcharge_ratio","税金及附加率（前三季）",0.1727,"2026Q1-Q3","2026-09-30","2026-10-29","SRC-Q3-2026"),
]:
    add(id,"financial",metric,label,value,"ratio",period,"9M" if "2026" in period else "FY",dt,disc,[srcid],status="calculated",
        calculation={"formula":f"{metric.split('_')[0]}_expense / revenue" if "expense" in metric else "tax_surcharge / revenue","input_fact_ids":[]},notes="比率由原始报表复算。")

# fix ratio calculation inputs
for f in facts:
    if f["id"]=="F-FY2025-SALES-EXP-RATIO": f["calculation"]={"formula":"sales_expense / revenue","input_fact_ids":["F-FY2025-SALES-EXP","F-FY2025-REVENUE"]}
    if f["id"]=="F-FY2025-ADMIN-EXP-RATIO": f["calculation"]={"formula":"admin_expense / revenue","input_fact_ids":["F-FY2025-ADMIN-EXP","F-FY2025-REVENUE"]}
    if f["id"]=="F-FY2025-RD-EXP-RATIO": f["calculation"]={"formula":"rd_expense / revenue","input_fact_ids":["F-FY2025-RD-EXP","F-FY2025-REVENUE"]}
    if f["id"]=="F-FY2025-TAX-RATIO": f["calculation"]={"formula":"tax_surcharge / revenue","input_fact_ids":["F-FY2025-TAX-SURCHARGE","F-FY2025-REVENUE"]}
    if f["id"]=="F-2026Q3-SALES-EXP-RATIO": f["calculation"]={"formula":"sales_expense / revenue","input_fact_ids":["F-2026Q3-SALES-EXP","F-2026Q3-REVENUE"]}
    if f["id"]=="F-2026Q3-TAX-RATIO": f["calculation"]={"formula":"tax_surcharge / revenue","input_fact_ids":["F-2026Q3-TAX-SURCHARGE","F-2026Q3-REVENUE"]}

# 2026 Q3 single gross margin (derived) and 2025 Q3 comparison
add("F-2026Q3-SINGLE-GM","financial","gross_margin","Q3 单季毛利率",0.7004,"ratio","2026Q3","Q3","2026-09-30","2026-10-29",["SRC-H1-2026","SRC-Q3-2026"],
    status="calculated",calculation={"formula":"(Q3 revenue - (9M cost - H1 cost)) / Q3 revenue","input_fact_ids":["F-2026Q3-SINGLE-REVENUE","F-2026Q3-REVENUE","F-2026H1-REVENUE"]},notes="Q3 营业成本 21.98 亿元，由 9M 营业成本 73.75 亿元减 H1 51.77 亿元得到；毛利率较 H1 的 75.40% 下降约 5.4pp。")
add("F-2025Q3-SINGLE-GM","financial","gross_margin","2025Q3 单季毛利率",0.7463,"ratio","2025Q3","Q3","2025-09-30","2025-10-31",["SRC-AR-2025"],status="calculated",calculation={"formula":"(Q3 revenue - Q3 cost) / Q3 revenue","input_fact_ids":[]},notes="用于同比对照，约 74.63%。")

# dividends
add("F-FY2025-DPS","governance","dps","每股现金分红",6.56,"CNY_per_share","FY2025","FY","2025-12-31","2026-04-23",["SRC-DIV-2025"],source_field="dps")
add("F-FY2025-DIVIDEND","governance","dividend_total","现金分红总额",8003.0,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-DIV-2025"],source_field="dividend_total")
add("F-FY2025-PAYOUT","governance","payout_ratio","现金分红/归母净利",0.6535,"ratio","FY2025","FY","2025-12-31","2026-04-23",["SRC-DIV-2025"],status="calculated",calculation={"formula":"dividend_total / net_profit_parent","input_fact_ids":["F-FY2025-DIVIDEND","F-FY2025-NET-PROFIT"]})
add("F-DIV-COMMIT","governance","payout_commitment","2025-2027 分红承诺",0.65,"ratio","FY2025-FY2027","FY","2026-04-23","2026-04-23",["SRC-DIV-PLAN"],notes="每年现金分红总额不低于当年归母净利的 65%。")
add("F-FY2024-DIVIDEND","governance","dividend_total","2024 年现金分红",7393.0,"CNY_million","FY2024","FY","2024-12-31","2025-04-30",["SRC-AR-2024"])
add("F-FY2023-DIVIDEND","governance","dividend_total","2023 年现金分红",5331.2,"CNY_million","FY2023","FY","2023-12-31","2024-04-26",["SRC-AR-2024"])
add("F-FY2022-DIVIDEND","governance","dividend_total","2022 年现金分红",4050.0,"CNY_million","FY2022","FY","2022-12-31","2023-04-28",["SRC-AR-2024"])
add("F-FY2021-DIVIDEND","governance","dividend_total","2021 年现金分红",2196.0,"CNY_million","FY2021","FY","2021-12-31","2022-04-28",["SRC-AR-2024"])

# equity / control
add("F-FY2025-FENJIU-GROUP-STAKE","governance","controlling_shareholder_stake","汾酒集团持股",0.5665,"ratio","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],notes="691,089,466 股，国有法人。")
add("F-FY2025-HUACHUANG-STAKE","governance","shareholder_stake","华创鑫睿持股",0.0917,"ratio","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],notes="111,913,697 股；华润创业持 87.36%，联和基金 12.64%（已清算退出）。")
add("F-FY2025-SXGZ-STAKE","governance","shareholder_stake","山西杏花村国际贸易持股",0.0068,"ratio","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],notes="汾酒集团全资子公司。")
add("F-2026-SASAC-STAKE","governance","actual_controller_stake","山西省国资委持有汾酒集团股权",0.90,"ratio","2026","point_in_time","2026-06-05","2026-06-05",["SRC-CONTROL-2026"],notes="山西国资运营公司另持 10%；实控人仍为山西省国资委。")

# insider
add("F-INS-2024-INCREASE","governance","insider_increase","汾酒集团增持",967900,"shares","2024-03-11 至 2024-09-10","point_in_time","2024-09-10","2024-09-11",["SRC-HOLD-2024"],notes="金额 1.91226 亿元，持股 56.57%→56.65%。")
add("F-INS-2025-DECREASE-A","governance","insider_decrease","华创鑫睿减持（第一期）",6300000,"shares","2024-12-23 至 2025-02-19","point_in_time","2025-02-19","2025-02-21",["SRC-HOLD-2025A"],notes="金额 11.395239 亿元，持股 11.02%→10.50%。")
add("F-INS-2025-DECREASE-B","governance","insider_decrease","华创鑫睿减持（第二期）",16200599,"shares","2025-10-21 至 2025-12-01","point_in_time","2025-12-01","2025-12-04",["SRC-HOLD-2025B"],notes="金额 29.74350927 亿元，持股 10.50%→9.17%；联和基金清算退出。")

# projects
add("F-PROJ-2030-BUDGET","project","project_budget","2030 技改原酒产储能项目预算",9101.8,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],notes="预算 91.01815 亿元；建成后 +5.1 万吨原酒、13.44 万吨储能。")
add("F-PROJ-2030-PROGRESS","project","project_progress","2030 项目工程进度",0.2776,"ratio","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"])
add("F-PROJ-2030-CAPACITY","project","project_capacity","2030 项目新增原酒产能",51000.0,"kl","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],notes="5.1 万吨/年。")
add("F-PROJ-2030-STORAGE","project","project_storage","2030 项目新增储能",134400.0,"kl","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],notes="13.44 万吨。")
add("F-PROJ-FENQING-BUDGET","project","project_budget","汾青 2 万吨原酒基地预算",1480.2,"CNY_million","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"],notes="14.8024 亿元，进度 14.35%。")
add("F-PROJ-FENQING-PROGRESS","project","project_progress","汾青项目工程进度",0.1435,"ratio","FY2025","FY","2025-12-31","2026-04-23",["SRC-AR-2025"])

# industry
add("F-IND-2025-OUTPUT","industry","industry_output","全国规上白酒产量",354.9,"10k_kl","FY2025","FY","2025-12-31","2026-05-06",["SRC-IND-2025"],notes="同比 -12.1%。")
add("F-IND-2025-REVENUE","industry","industry_revenue","白酒行业销售收入",5724.0,"CNY_100million","FY2025","FY","2025-12-31","2026-05-06",["SRC-IND-2025"],notes="同比 -7.5%。")
add("F-IND-2025-PROFIT","industry","industry_profit","白酒行业利润总额",1884.0,"CNY_100million","FY2025","FY","2025-12-31","2026-05-06",["SRC-IND-2025"],notes="同比 -13.3%。")
add("F-IND-2026-OUTPUT","industry","industry_output","全国规上白酒产量（1-10月）",259.2,"10k_kl","2026年1-10月","YTD","2026-10-31","2026-11-19",["SRC-IND-2026"],notes="同比 -4.3%；10 月单月 23.9 万千升，-8.1%。")
add("F-IND-2026-LISTED-REV","industry","industry_listed_revenue","19 家 A 股酒企营收（前三季）",2655.08,"CNY_100million","2026Q1-Q3","9M","2026-09-30","2026-11-27",["SRC-IND-2026Q3"],notes="同比 -7.63%。")
add("F-IND-2026-LISTED-PROFIT","industry","industry_listed_profit","19 家 A 股酒企归母净利（前三季）",973.68,"CNY_100million","2026Q1-Q3","9M","2026-09-30","2026-11-27",["SRC-IND-2026Q3"],notes="同比 -9.55%。")

# institution forecasts
add("F-FC-2026E-CONSENSUS","forecast","net_profit_forecast","2026E 归母净利一致预期",9332.0,"CNY_million","2026E","FY","2026-12-16","2026-12-16",["SRC-FC-002"],notes="iFinD 一致预期 93.32 亿元，营收 330.44 亿元，EPS 7.65。")
add("F-FC-2027E-CONSENSUS","forecast","net_profit_forecast","2027E 归母净利一致预期",10144.0,"CNY_million","2027E","FY","2026-12-16","2026-12-16",["SRC-FC-002"],notes="营收 348.24 亿元，EPS 8.31。")
add("F-FC-2028E-CONSENSUS","forecast","net_profit_forecast","2028E 归母净利一致预期",11165.0,"CNY_million","2028E","FY","2026-12-16","2026-12-16",["SRC-FC-002"],notes="营收 373.70 亿元，EPS 9.15。")

# quote facts
add("F-MKT-PRICE","market","price","收盘价",150.48,"CNY_per_share","2026-12-15","point_in_time","2026-12-15","2026-12-16",["SRC-MKT-001"],source_field="price")
add("F-MKT-CAP","market","market_cap","总市值",183580.22,"CNY_million","2026-12-15","point_in_time","2026-12-15","2026-12-16",["SRC-MKT-001"],source_field="market_cap")
add("F-MKT-SHARES","market","total_shares","总股本",1219.964222,"10k_shares","2026-12-15","point_in_time","2026-12-15","2026-12-16",["SRC-MKT-001"],source_field="total_shares",notes="12.19964222 亿股。")
add("F-MKT-PE","market","pe_ttm","PE(TTM)",19.9985,"x","2026-12-15","point_in_time","2026-12-15","2026-12-16",["SRC-MKT-001"],source_field="pe_ttm")
add("F-MKT-PB","market","pb","PB",4.5902,"x","2026-12-15","point_in_time","2026-12-15","2026-12-16",["SRC-MKT-001"],source_field="pb")
add("F-MKT-PS","market","ps_ttm","PS(TTM)",5.3717,"x","2026-12-15","point_in_time","2026-12-15","2026-12-16",["SRC-MKT-001"],source_field="ps_ttm")
add("F-MKT-EVEBITDA","market","ev_ebitda","EV/EBITDA",10.8044,"x","2026-12-15","point_in_time","2026-12-15","2026-12-16",["SRC-MKT-001"],source_field="ev_ebitda")
add("F-MKT-BETA","market","beta","Beta(60M)",1.0794,"x","2026-12-15","point_in_time","2026-12-15","2026-12-16",["SRC-MKT-001"],source_field="beta_60m")
add("F-MKT-VOL","market","volatility","年化波动率",0.319447,"ratio","2026-12-15","point_in_time","2026-12-15","2026-12-16",["SRC-MKT-001"],source_field="volatility_annual")

# products
products=[
 {"id":"P-QINGHUA20","name":"青花汾酒 20","type":"product","use":"次高端清香型白酒，商务宴请与礼赠","pricing":"按瓶/箱经销，建议零售价与成交价随区域和渠道浮动","revenue_contribution":None,"evidence_period":"FY2025","status":"confirmed","source_ids":["SRC-AR-2025"],"notes":"公司称青花 20 为百亿级产品，未披露单品收入；渠道批价约 350-360 元（弱证据）。"},
 {"id":"P-BOFEN","name":"玻汾","type":"product","use":"高线光瓶酒，日常自饮与大众聚饮","pricing":"按瓶/箱经销，定位 40-60 元价格带","revenue_contribution":None,"evidence_period":"FY2025","status":"confirmed","source_ids":["SRC-AR-2025"],"notes":"公司称玻汾为百亿级产品，未披露单品收入；渠道批价约 41 元（弱证据）。"},
 {"id":"P-LAOBAIFEN","name":"老白汾/巴拿马系列","type":"product","use":"100-300 元腰部价格带，宴席与日常消费","pricing":"按瓶/箱经销","revenue_contribution":None,"evidence_period":"FY2025","status":"confirmed","source_ids":["SRC-AR-2025"],"notes":"未披露单品收入；渠道批价约 115 元（老白汾 10，弱证据）。"},
 {"id":"P-ZHUYEQING","name":"竹叶青酒","type":"product","use":"保健养生酒，差异化细分市场","pricing":"按瓶/箱经销","revenue_contribution":1151.4,"revenue_contribution_unit":"CNY_million","evidence_period":"FY2025","status":"confirmed","source_ids":["SRC-AR-2025"],"notes":"其他酒类（含竹叶青、杏花村）合计 11.51 亿元，毛利率 51.62%；2026 前三季其他酒类 -36.63%。"}
]
# relationships
relationships=[
 {"id":"REL-SUP-001","counterparty":"山西杏花村汾酒集团有限责任公司及其下属公司","relation":"supplier","product":"商品酒、文化之旅、宣传、租赁、物业等服务","amount":24.934,"amount_unit":"CNY_100million","period":"FY2026E","status":"confirmed","source_ids":["SRC-REL-2026"],"notes":"2026 年预计关联交易 2.4934 亿元；2025 年实际 1.4646 亿元；定价按市场价或成本加成。","confirmed":True},
 {"id":"REL-SUP-002","counterparty":"前五名供应商（公司名未披露）","relation":"supplier","product":"原粮、包装材料、能源等","amount":1827.4,"amount_unit":"CNY_million","period":"FY2025","status":"limited","source_ids":["SRC-AR-2025"],"notes":"前五名供应商采购额 18.27 亿元，占 23.38%，无关联方；具体名称未披露。","confirmed":False},
 {"id":"REL-CUS-001","counterparty":"前五名客户（公司名未披露）","relation":"customer","product":"汾酒、竹叶青、杏花村酒","amount":4658.5,"amount_unit":"CNY_million","period":"FY2025","status":"limited","source_ids":["SRC-AR-2025"],"notes":"前五名客户销售额 46.58 亿元，占 12.03%，无关联方；具体名称未披露。","confirmed":False},
 {"id":"REL-CHN-001","counterparty":"经销商网络（4,321 户）","relation":"channel","product":"地区级、县级经销商，专卖店、直销、电商、新零售","amount":None,"amount_unit":None,"period":"2026Q3","status":"confirmed","source_ids":["SRC-OPS-2026Q3"],"notes":"2026Q3 末 4,321 户，较 2025 年末净减 134 户；省外净减 141 户。","confirmed":True},
 {"id":"REL-CHN-002","counterparty":"电商平台（公司未披露名称）","relation":"channel","product":"线上销售","amount":2425.2,"amount_unit":"CNY_million","period":"FY2025","status":"limited","source_ids":["SRC-AR-2025"],"notes":"线上销售 24.25 亿元，占 6.3%，同比 +15.21%；平台名称未披露。","confirmed":False}
]
# insider transactions
insider=[
 {"id":"INS-2024-001","role":"controlling_shareholder","actor":"山西杏花村汾酒集团有限责任公司","action":"increase","status":"executed","nature":"active","shares":967900,"executed_at":"2024-09-10","disclosed_at":"2024-09-11","price_range":None,"amount":191226000,"source_ids":["SRC-HOLD-2024"],"notes":"集中竞价增持，持股 56.57%→56.65%。"},
 {"id":"INS-2025-001","role":"related_party","actor":"华创鑫睿（香港）有限公司","action":"decrease","status":"executed","nature":"active","shares":6300000,"executed_at":"2025-02-19","disclosed_at":"2025-02-21","price_range":"180.00-183.33","amount":1139523900,"source_ids":["SRC-HOLD-2025A"],"notes":"大宗交易，持股 11.02%→10.50%；跨 2024-2025 年执行，2025 年内部分约 216.94 万股。"},
 {"id":"INS-2025-002","role":"related_party","actor":"华创鑫睿（香港）有限公司","action":"decrease","status":"executed","nature":"active","shares":16200599,"executed_at":"2025-12-01","disclosed_at":"2025-12-04","price_range":"180.00-188.94","amount":2974350927,"source_ids":["SRC-HOLD-2025B"],"notes":"大宗交易，持股 10.50%→9.17%；联和基金清算退出。"}
]
insider_coverage={"status":"complete","search_start":"2021-01-01","search_end":"2026-12-16","sources":["巨潮资讯公告库","公司 2021-2025 年报","2026 年临时公告"],"no_records_statement":None,"limitation":"未发现董监高二级市场增减持公告；董事、高管持股仅刘卫华 1,400 股、张永踊 42,000 股，未发现交易记录。","notes":"覆盖控股股东、实控人、持股 5% 以上股东及董监高；华创鑫睿为财务投资者，非控股股东。"}

# assumptions
assumptions=[
 {"id":"A-2027-REV","name":"2027 年收入恢复","value":"+5.4%","basis":"2026 年前三季收入 -13.8%，渠道库存降至 2-3 个月，省内仅 -4.2%，2027 年低基数；参考 2014-2017 年调整期，收入在触底后第二年恢复 +5% 左右。","risk":"省外收入 2026 前三季 -18.9%，经销商净减 141 户；若省外继续双位数下滑，2027 年收入可能零增长。"},
 {"id":"A-2027-MARGIN","name":"2027 年经营利润率","value":"41.0%","basis":"2026 年前三季经营利润率 40.6%；假设销售费用率从 12.8% 回落至 11.5%，毛利率维持 74.0-74.5%；2028-2030 年逐步升至 41.8%，不假设回到 2024 年 46% 的高点。","risk":"2026Q3 单季毛利率降至 70.0%，若价格战延续，毛利率可能停在 73% 以下，41% 的经营利润率难以实现。"},
 {"id":"A-CAPEX","name":"资本开支","value":"2027-2030 年 17-18 亿元/年，2031 年后 9 亿元/年","basis":"2030 项目预算 91.02 亿元、进度 27.76%；汾青 2 万吨项目预算 14.80 亿元、进度 14.35%；2025 年 capex 11.94 亿元，2026 前三季 6.23 亿元。","risk":"项目超支、投产延迟或需求不足导致产能利用率下降。"},
 {"id":"A-WACC","name":"折现率","value":"7.8%","basis":"Rf 1.8%、ERP 5.5%、Beta 1.08 → Ke 7.74%；D/E 10%、Kd 3.0%、税率 26% → WACC 约 7.24%；加 0.56pp 治理与会计透明度溢价。","risk":"无风险利率或风险溢价上行；治理折价可能不足。"},
 {"id":"A-TERMINAL","name":"永续增长","value":"2.5%","basis":"白酒产量长期下降，价格随名义 GDP 温和上行；2.5% 低于长期名义 GDP 增速，高于通胀。","risk":"人口与消费习惯变化导致长期量价齐跌。"},
 {"id":"A-NETCASH","name":"净现金","value":"225 亿元","basis":"2026Q3 货币资金 68.69 + 定期存款 212.92 - 质押存款 37.30 - 租赁负债 22.36 = 221.95 亿元；加 Q4 自由现金流约 5 亿元，取 225 亿元。","risk":"质押存款或受限资金高于假设；租赁负债对手方与性质未披露。"},
 {"id":"A-PROB","name":"三情景概率","value":"悲观 30% / 基准 50% / 乐观 20%","basis":"主观赋值：2026Q3 省外 -18.9%、Q3 毛利率 70.0%、经销商净减 134 户支持悲观；2014-2017 年恢复基率、省内韧性和清香扩容支持基准；清香份额提升与费用杠杆支持乐观。","risk":"概率赋值主观，±10pp 敏感性见第七章。"},
 {"id":"A-TAX","name":"税率","value":"26%","basis":"2025 年有效税率 26.16%，2026 前三季 27.3%；取 26% 正常化。","risk":"消费税最低计税价格核定或税率调整。"},
 {"id":"A-WC","name":"营运资本","value":"增量收入的 25%","basis":"合同负债、应收款项融资和存货合计约占收入 55%，但预收款和应付款对冲；取 25% 作为增量营运资本占用。","risk":"渠道回款恶化，合同负债进一步下降。"},
 {"id":"A-DA","name":"折旧摊销","value":"收入的 1.9%","basis":"2025 年折旧 2.30 亿元 + 无形摊销 0.33 亿元，占收入 0.68%；考虑在建工程转固后折旧上升，取 1.9%。","risk":"2030 项目转固后折旧超预期。"}
]
# conflicts
conflicts=[
 {"id":"C-001","topic":"2026 年白酒产量降幅口径","description":"此前部分摘要用 2025 年旧口径 290.2 万千升降幅 -10.7%；统计局已修订基数，2026 年 1-10 月官方同比为 -4.3%。","status":"resolved","resolution":"采用国家统计局口径 -4.3%，不再使用 -10.7%。","source_ids":["SRC-IND-2026"]},
 {"id":"C-002","topic":"五粮液 2025 年收入利润不可比","description":"五粮液 2025 年调整部分业务收入确认核算，营业收入 -54.55%、归母净利 -71.89%，与汾酒及同业不可直接比较。","status":"resolved","resolution":"同业利润率与 ROE 对比以 FY2024 为主，FY2025 仅列示并注明口径变化。","source_ids":["SRC-IND-2025"]},
 {"id":"C-003","topic":"2026Q3 租赁负债突增","description":"2026Q3 租赁负债从 2025 年末 0.078 亿元、2026H1 0.0042 亿元增至 20.37 亿元，使用权资产从 1.99 亿元增至 24.44 亿元；季报未解释，2026 年日常关联交易计划中的租赁费仅 0.4019 亿元，无法覆盖。","status":"open","resolution":"估值中已将租赁负债 22.36 亿元从净现金扣除；租赁对手方是否为汾酒集团/关联方待 2026 年报核实。","source_ids":["SRC-Q3-2026","SRC-REL-2026"]}
]
# institution forecasts
fc=[]
vals=[("群益证券","2026-12-07",7.58,8.54,9.47),("西南证券","2026-11-06",7.79,8.93,10.22),("开源证券","2026-11-05",7.59,8.12,8.73),("国信证券","2026-11-04",7.82,7.90,8.54),("国金证券","2026-10-29",7.462,8.216,9.343),("华鑫证券","2026-08-31",8.16,8.76,9.89),("东吴证券","2026-08-31",8.18,9.00,10.10),("国盛证券","2026-08-31",7.80,8.35,9.06)]
for i,(inst,dt,e26,e27,e28) in enumerate(vals,1):
    for per,val in [("2026E",e26),("2027E",e27),("2028E",e28)]:
        fc.append({"id":f"FC-{i:02d}-{per}","kind":"estimate","institution":inst,"source_ids":["SRC-FC-001"],"locator":"东方财富研报接口逐篇","published_at":dt,"estimate_as_of":"2026-12-16","basis_filing_date":"2026-09-30","period":per,"period_type":"FY","metric":"eps","value":val,"currency":"CNY","unit":"CNY_per_share","notes":"归母口径 EPS；按机构去重。"})
for per,val,ids in [("2026E",7.795,[f"FC-{i:02d}-2026E" for i in range(1,9)]),("2027E",8.445,[f"FC-{i:02d}-2027E" for i in range(1,9)]),("2028E",9.4065,[f"FC-{i:02d}-2028E" for i in range(1,9)])]:
    fc.append({"id":f"FC-AGG-{per}","kind":"aggregate","institution":"8 家独立机构","source_ids":["SRC-FC-001"],"locator":"自行汇总","published_at":"2026-12-16","estimate_as_of":"2026-12-16","basis_filing_date":"2026-09-30","period":per,"period_type":"FY","metric":"eps","value":val,"currency":"CNY","unit":"CNY_per_share","sample_count":8,"aggregation":"median","sample_window":"2026-08-31/2026-12-07","calculation":{"formula":"median of 8 independent EPS estimates","input_forecast_ids":ids},"notes":"8 家独立机构中位数；样本为东财研报接口 2026-06-01 至 2026-12-16 的 11 篇研报去重。"})

# valuation
def cf(amounts): return [{"years":i,"amount":round(a,2)} for i,a in enumerate(amounts,1)]
adj=[{"name":"净现金（扣除质押存款与租赁负债）","basis":"2026Q3 货币资金 68.69 + 定期存款 212.92 - 质押存款 37.30 - 租赁负债 22.36，加 Q4 自由现金流约 5，取 225 亿元","amount":22500.0,"kind":"non_operating"},
     {"name":"少数股东权益","basis":"2026Q3 少数股东权益 5.42 亿元","amount":-542.0,"kind":"other_claim"}]
val={"as_of_date":"2026-12-16","method":"fcff","currency":"CNY","benchmark_scenario":"base","required_discount":0.25,
 "margin_basis":"基准情景权益价值 2,207.7 亿元，要求 25% 折价，覆盖 2027 年恢复不及预期、省外份额继续流失、2026Q3 毛利率降至 70.0% 和租赁负债对手方不明等风险；对应最高观察市值 1,655.7 亿元（135.7 元/股）。",
 "scenarios":{
  "bear":{"cash_flows":cf([79.07,80.45,82.85,85.38,95.45,97.03,98.62,99.96,101.31,102.96]),"discount_rate":0.085,"terminal":{"type":"perpetuity","growth_rate":0.02,"next_cash_flow":105.02},"equity_adjustments":adj,"probability":0.30},
  "base":{"cash_flows":cf([90.81,96.89,103.20,107.75,119.62,122.56,125.72,128.44,131.22,134.05]),"discount_rate":0.078,"terminal":{"type":"perpetuity","growth_rate":0.025,"next_cash_flow":137.40},"equity_adjustments":adj,"probability":0.50},
  "bull":{"cash_flows":cf([99.92,111.02,121.16,130.53,144.27,149.38,153.53,157.27,161.46,165.76]),"discount_rate":0.072,"terminal":{"type":"perpetuity","growth_rate":0.03,"next_cash_flow":170.73},"equity_adjustments":adj,"probability":0.20}
 }}
quote={"ticker":"600809.SH","exchange":"SSE","security_class":"A_share","price":150.48,"currency":"CNY","market_cap":183580.22,"as_of":"2026-12-15T15:00:00+08:00","source_ids":["SRC-MKT-001"],"notes":"2026-12-15 收盘；总股本 12.19964222 亿股；PE(TTM) 20.0、PB 4.59。"}
price={"verdict":"wait","reason":"当前总市值 1,835.8 亿元，较基准权益价值 2,207.7 亿元折价 16.8%，未达到 25% 安全边际；最高观察市值 1,655.7 亿元（135.7 元/股），现价高约 10.9%。2026Q3 省外收入 -18.9%、单季毛利率 70.0%、租赁负债 20.4 亿元对手方未披露，是主要反方风险；若 2027Q1 收入转正或价格回到 136 元以下，再评估。"}

research={"company":"山西杏花村汾酒厂股份有限公司","ticker":"600809.SH","exchange":"SSE","security_class":"A_share","as_of_date":"2026-12-16","as_of_time":"2026-12-16T08:45:00+08:00","financials_through":"2026-09-30","market_data_as_of":"2026-12-15T15:00:00+08:00","currency":"CNY","unit":"CNY_million","accounting_standard":"CAS","delivery_mode":"complete","limitations":[],"listed_at":"1994-01-06"}

pack={"schema_version":"1.0.0","research":research,"sources":sources,"facts":facts,"products":products,"relationships":relationships,"insider_transactions":insider,"insider_coverage":insider_coverage,"assumptions":assumptions,"conflicts":conflicts,"institution_forecasts":fc,"quote":quote,"valuation":val,"price_assessment":price}
OUT.write_text(json.dumps(pack,ensure_ascii=False,indent=2))
print("wrote",OUT,"facts",len(facts),"sources",len(sources),"fc",len(fc))
