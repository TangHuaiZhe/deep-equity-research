#!/usr/bin/env python3
"""Build the 2026-12-28 Zijin Mining fact pack from verified local extracts and finance queries."""
import json
import re
from pathlib import Path

OUT = Path(__file__).with_name("facts.json")
Q = "2026-12-28T09:55:00+08:00"

sources = [
    {"id":"S-FIN-THS","type":"financial_skill","name":"seed_finance_lookup/同花顺","title":"紫金矿业A/H年度财务、资产负债与现金流字段","url":"https://aka.doubaocdn.com/l/qEFtyJqpm1","queried_at":Q,"published_at":None,"period":"FY2020-FY2025","locator":"财报历史数据、资产负债表、成本税费与资本开支查询","coverage":["revenue","operating_cost","net_profit_parent","adjusted_net_profit","cfo","cfi","cff","total_assets","total_liabilities","equity_total","equity_parent","short_term_borrowings","current_portion_noncurrent_liabilities","long_term_borrowings","bonds_payable","lease_liabilities","cash","trading_financial_assets","pretax_profit","income_tax","interest_expense","depreciation_amortization","capex"],"notes":"A 股合并口径，人民币元/亿元；本包统一换算为人民币百万元。"},
    {"id":"S-FIN-ADJ","type":"financial_skill","name":"seed_finance_lookup/同花顺扣非利润查询","title":"紫金矿业2021-2025年扣非归母净利润字段","url":"https://aka.doubaocdn.com/l/8BKrUuhe0s","queried_at":Q,"published_at":None,"period":"FY2021-FY2025","locator":"年度财务指标与2021/2022年报交叉查询","coverage":["adjusted_net_profit","net_profit_parent","revenue"],"notes":"2021、2022年另经2022年年报非经常性损益表复核。"},
    {"id":"S-EXCHANGE-CNINFO","type":"exchange","name":"巨潮资讯/上交所董监高持股变动","title":"紫金矿业公告与董监高持股变动双向检索入口","url":"http://www.cninfo.com.cn/new/disclosure/stock?stockCode=601899&orgId=gssh0601899","queried_at":Q,"published_at":None,"period":"2021-12-28至2026-12-28","locator":"巨潮公告检索、交易所董监高持股变动、东方财富/同花顺持股明细","coverage":["increase","decrease"],"insider_directions":["increase","decrease"],"notes":"本地insider_ledger.py合并股东API、董监高API与巨潮公告；逐笔公告披露日未完整保留，披露日待回原始公告补齐。"},
    {"id":"S-FIN-Q3","type":"company_filing","name":"紫金矿业2026年第三季度报告","title":"紫金矿业集团股份有限公司2026年第三季度报告","url":"https://pdf.dfcfw.com/pdf/H2_AN202610231830850519_1.pdf","queried_at":Q,"published_at":"2026-10-23","period":"2026Q1-Q3","locator":"合并资产负债表、合并利润表、主要会计数据","coverage":["revenue","net_profit_parent","adjusted_net_profit","cfo","total_assets","total_liabilities","equity_total","equity_parent","minority_interest","cash","trading_financial_assets","long_term_equity_investment","other_equity_investments","other_noncurrent_financial_assets","interest_bearing_debt","long_term_payables","provisions","other_equity_instruments","mine_gold_output","mine_copper_output","kamoa_equity_copper_output","lce_output","realized_price","unit_cost","mining_gross_margin","acquisition"],"notes":"未经审计；财务人民币元换算为百万元，产量和单位售价/成本保留原表单位；含2026-10-22赤峰黄金控制权收购完成事项。"},
    {"id":"S-FIL-AR2025","type":"company_filing","name":"紫金矿业2025年年度报告","title":"紫金矿业2025年年报（H股披露版）","url":"https://www.hkexnews.hk/listedco/listconews/sehk/2026/0320/2026032001775_c.pdf","queried_at":Q,"published_at":"2026-03-20","period":"FY2025","locator":"产销量分析、分产品收入成本、客户供应商、资源储量、分红、员工持股、商誉、合并报表附注","coverage":["production","segment_revenue","gross_margin","customers","suppliers","resources","dividends","share_based_compensation","goodwill","ownership","nonrecurring_items","government_grants","audit_opinion"],"notes":"德勤华永标准无保留意见；年报产销量表不含非控股企业，集团产量与控股口径分别登记。"},
    {"id":"S-FIL-PLAN","type":"company_filing","name":"紫金矿业2026-2028年产量规划公告","title":"紫金矿业集团股份有限公司2026-2028年产量规划暨2035年远景目标公告","url":"https://static.cninfo.com.cn/finalpage/2026-02-09/1224972233.PDF","queried_at":Q,"published_at":"2026-02-09","period":"2026-2028","locator":"产量规划表与风险提示","coverage":["production_guidance","long_term_targets"],"notes":"指导性指标，不是业绩承诺。"},
    {"id":"S-FIL-AR2022","type":"company_filing","name":"紫金矿业2022年年度报告","title":"紫金矿业2022年年度报告","url":"http://file.finance.sina.com.cn/211.154.219.97:9494/MRGG/CNSESH_STOCK/2023/2023-3/2023-03-25/8912043.PDF","queried_at":Q,"published_at":"2023-03-25","period":"FY2021-FY2022","locator":"主要会计数据和非经常性损益表","coverage":["adjusted_net_profit","revenue","net_profit_parent"],"notes":"用于补齐2021、2022年扣非归母净利润。"},
    {"id":"S-MKT-QUOTE","type":"market_data_skill","name":"seed_finance_lookup/同花顺行情","title":"紫金矿业A/H行情、市值、PE、PB与汇率","url":"https://aka.doubaocdn.com/l/mLkV4y2FQH","queried_at":"2026-12-28T09:39:00+08:00","published_at":None,"period":"2026-12-24/25","locator":"A股2026-12-25收盘、H股2026-12-24收盘、HKD/CNY汇率","coverage":["price","market_cap","pe_ttm","pb","fx_rate"],"notes":"12月25-26日为香港圣诞假期，H股最近完整收盘为12月24日；12月28日早盘价格不替代完整收盘。"},
    {"id":"S-MKT-RATE","type":"regulator","name":"中债估值中心/中国货币网","title":"中债收益率曲线日评与美债收益率转述","url":"https://www.chinabond.com.cn/zzsj/zzsj_zzjgcp/zzjgcp_cpdt/cpdt_cpbg/cpbg_qxhzsrp/202612/t20261225_855679422.html","queried_at":Q,"published_at":"2026-12-25","period":"2026-12-25","locator":"中国10年期国债收益率约1.55%；转述12月24日美国10年期国债收益率5.04%","coverage":["risk_free_rate","opportunity_cost"],"notes":"按用户既定口径，投资者可配置美元资产，机会成本下限取美国10年期国债。"},
    {"id":"S-IND-WGC","type":"industry","name":"World Gold Council","title":"Gold Demand Trends Full Year 2025","url":"https://www.gold.org/download/file/20432/GDT-Full-Year-2025-Exec-Summary.pdf","queried_at":Q,"published_at":None,"period":"FY2025","locator":"全年需求、ETF、央行购金、金条金币表","coverage":["gold_demand","central_bank_purchases","etf_flows","jewelry_demand"],"notes":"总需求含OTC与不含OTC口径在报告中并列说明。"},
    {"id":"S-IND-ICSG","type":"industry","name":"ICSG/JOGMEC/J-MPF转载","title":"ICSG铜市场预测与JOGMEC金属资源报告转载","url":"https://journal.jogmec.go.jp/metal/current-topics/current-topics_01160.html","queried_at":Q,"published_at":None,"period":"2025-2027","locator":"矿产铜增速、精炼铜平衡预测","coverage":["copper_supply","refined_balance"],"notes":"不同发布期分别为实际/预测；精炼平衡与矿产增速不是同一口径。"},
    {"id":"S-PEER-CMOC","type":"financial_skill","name":"seed_finance_lookup/同花顺","title":"洛阳钼业2025年财务对比","url":"https://aka.doubaocdn.com/l/HIvk4BVlHx","queried_at":Q,"published_at":None,"period":"FY2025","locator":"洛阳钼业603993.SH年度财务字段","coverage":["revenue","net_profit_parent","cfo","capex","gross_margin","roe","debt_to_assets"],"notes":"A/H报表收入列报存在差异，对比采用A股口径并注明。"},
    {"id":"S-INSIDER-LEDGER","type":"financial_skill","name":"本地insider_ledger.py合并台账","title":"紫金矿业2021-12-28至2026-12-28增减持合并台账","url":None,"queried_at":Q,"published_at":None,"period":"2021-12-28至2026-12-28","locator":"research/601899/2026-12-28/raw/insider-ledger.json","coverage":["increase","decrease","shareholder_api","executive_api","cninfo"],"notes":"股东API 18条、董监高API 33条、巨潮32条；去重后11笔主动交易，脚本状态covered。"},
    {"id":"S-GAP-FORECAST","type":"financial_skill","name":"机构预测检索缺口","title":"iFinD额度耗尽且自然语言查询未取得可核验一致预期","url":None,"queried_at":Q,"published_at":None,"period":"2026-12-28","locator":"两次自然语言查询与iFinD MCP返回","coverage":["institution_forecast_gap"],"notes":"未取得带样本数、机构名、预测日期和同口径利润的聚合，不构造一致预期。"},
]

facts=[]
def _iso_date(period, ptype, date):
    if date:
        return date
    text=str(period)
    if re.fullmatch(r"20\d{2}-\d{2}-\d{2}", text):
        return text
    years = re.findall(r"(?:FY)?(20\d{2})", text)
    if years:
        return f"{years[-1]}-12-31"
    return text

def _default_disclosed(data_date, source, period):
    srcs = [source] if isinstance(source, str) else (source or [])
    if "S-FIL-PLAN" in srcs:
        return "2026-02-09"
    if "S-IND-WGC" in srcs:
        return "2026-02-12"
    if "S-IND-ICSG" in srcs:
        return "2026-10-15"
    if "S-MKT-QUOTE" in srcs:
        return "2026-12-28"
    if "S-MKT-RATE" in srcs:
        return "2026-12-25"
    if "S-FIN-Q3" in srcs or data_date == "2026-09-30":
        return "2026-10-23"
    if "S-FIL-AR2022" in srcs:
        return "2023-03-25"
    annual = {"2021-12-31":"2022-03-18","2022-12-31":"2023-03-25","2023-12-31":"2024-03-22","2024-12-31":"2025-03-21","2025-12-31":"2026-03-20"}
    return annual.get(data_date, "2026-12-28")

def add(fid, metric, label, value, unit, period, ptype="FY", date=None, source="S-FIN-THS", field=None, status="reported", formula=None, inputs=None, notes=None, disclosed=None, category="financial"):
    data_date=_iso_date(period,ptype,date)
    if disclosed is None:
        disclosed=_default_disclosed(data_date,source,period)
    f={"id":fid,"category":category,"metric":metric,"label":label,"value":value,"unit":unit,"period":period,"period_type":ptype,"data_date":data_date,"disclosed_at":disclosed,"source_ids":[source] if isinstance(source,str) else source,"source_field":field or metric,"status":status,"calculation":({"formula":formula,"input_fact_ids":inputs or []} if formula else None),"restated":False,"confidence":"high","notes":notes}
    facts.append(f)

years={
2021:dict(rev=225102.49,cost=190351.0,np=15672.87,adj=14680.53,cfo=26072.24,cfi=-23765.0,cff=23.3204,capex=20149.0,da=5627.0,pretax=24793.81,tax=5194.0,interest=2112.0,assets=208595.0,liab=115698.0,eq=92897.0,eqp=71034.0,debt=18229.10+9470.35+36126.82+14247.47+184.20,cash=14221.78+2935.22),
2022:dict(rev=270329.00,cost=227784.0,np=20042.05,adj=19531.07,cfo=28678.50,cfi=-50981.0,cff=27258.0,capex=24794.0,da=6565.0,pretax=29992.85,tax=5226.0,interest=3445.0,assets=306044.0,liab=181589.0,eq=124455.0,eqp=88943.0,debt=23666.32+7645.31+68819.58+23870.52+222.59,cash=20243.74+5093.81),
2023:dict(rev=293403.00,cost=247024.0,np=21119.42,adj=21616.54,cfo=36860.07,cfi=-33965.0,cff=-5817.0,capex=30429.0,da=6994.0,pretax=31287.0,tax=4748.0,interest=4923.0,assets=343006.0,liab=204643.0,eq=138363.0,eqp=107506.0,debt=20989.47+18028.89+77530.91+25286.68+81.01,cash=18448.72+4953.85),
2024:dict(rev=303639.96,cost=241776.0,np=32050.60,adj=31692.53,cfo=48860.35,cfi=-32238.0,cff=-4429.0,capex=24798.0,da=7365.0,pretax=48078.0,tax=8685.0,interest=4549.0,assets=396611.0,liab=218880.0,eq=177731.0,eqp=139786.0,debt=30713.25+18034.52+61452.66+38699.92+200.25,cash=31690.88+5998.26),
2025:dict(rev=349079.08,cost=252288.84,np=51773.28,adj=50723.51,cfo=75429.52,cfi=-47393.0,cff=5532.0,capex=30982.0,da=12484.0,pretax=80753.0,tax=16930.0,interest=3933.0,assets=512005.14,liab=263982.62,eq=248022.52,eqp=185541.97,debt=32353.61+25992.53+58504.33+47362.36+279.95,cash=65576.74+9984.72),
}
prev_eqp={2021:56539.0,2022:71034.0,2023:88943.0,2024:107506.0,2025:139786.0}
prev_ic={2021:74596.0+(20719.121+7975.748+29082.887+16109.679+172.705)-(11955.339+1930.142)}
for y,d in years.items():
    p=f"FY{y}"
    add(f"F-{p}-REV","revenue","营业收入",d['rev'],"CNY_million",p,disclosed=f"{y+1}-03-20" if y==2025 else None)
    add(f"F-{p}-COST","operating_cost","营业成本",d['cost'],"CNY_million",p)
    add(f"F-{p}-GM","gross_margin","综合毛利率",(d['rev']-d['cost'])/d['rev'],"ratio",p,status="calculated",formula="(营业收入-营业成本)/营业收入",inputs=[f"F-{p}-REV",f"F-{p}-COST"])
    add(f"F-{p}-NP","net_profit_parent","归母净利润",d['np'],"CNY_million",p)
    add(f"F-{p}-NM","net_margin","归母净利率",d['np']/d['rev'],"ratio",p,status="calculated",formula="归母净利润/营业收入",inputs=[f"F-{p}-NP",f"F-{p}-REV"])
    add(f"F-{p}-ADJNP","adjusted_net_profit","扣非归母净利润",d['adj'],"CNY_million",p,source=["S-FIN-ADJ"]+(["S-FIL-AR2022"] if y<=2022 else []))
    add(f"F-{p}-CFO","cfo","经营活动现金流净额",d['cfo'],"CNY_million",p)
    add(f"F-{p}-CFI","cfi","投资活动现金流净额",d['cfi'],"CNY_million",p)
    add(f"F-{p}-CFF","cff","筹资活动现金流净额",d['cff'],"CNY_million",p)
    add(f"F-{p}-CAPEX","capex","购建固定资产等支付现金",d['capex'],"CNY_million",p)
    add(f"F-{p}-DA","depreciation_amortization","折旧摊销等",d['da'],"CNY_million",p)
    add(f"F-{p}-PRETAX","pretax_profit","利润总额",d['pretax'],"CNY_million",p)
    add(f"F-{p}-TAX","income_tax","所得税费用",d['tax'],"CNY_million",p)
    add(f"F-{p}-INT","interest_expense","利息费用",d['interest'],"CNY_million",p)
    add(f"F-{p}-ASSETS","total_assets","总资产",d['assets'],"CNY_million",p)
    add(f"F-{p}-LIAB","total_liabilities","总负债",d['liab'],"CNY_million",p)
    add(f"F-{p}-EQUITY","equity_total","所有者权益合计",d['eq'],"CNY_million",p)
    add(f"F-{p}-EQUITYP","equity_parent","归母权益",d['eqp'],"CNY_million",p)
    add(f"F-{p}-DEBT","interest_bearing_debt","有息负债（短借+一年内到期+长借+债券+租赁）",d['debt'],"CNY_million",p,notes="未含长期应付款和预计负债；估值桥接另行处理。")
    add(f"F-{p}-CASH","cash_and_trading","货币资金与交易性金融资产",d['cash'],"CNY_million",p)
    add(f"F-{p}-DEBTRATIO","debt_to_assets","资产负债率",d['liab']/d['assets'],"ratio",p,status="calculated",formula="总负债/总资产",inputs=[f"F-{p}-LIAB",f"F-{p}-ASSETS"])
    avg_eq=(prev_eqp[y]+d['eqp'])/2
    add(f"F-{p}-ROE","roe","平均归母权益ROE",d['np']/avg_eq,"ratio",p,status="calculated",formula="归母净利润/期初期末平均归母权益",inputs=[f"F-{p}-NP",f"F-{p}-EQUITYP"])
    ebit=d['pretax']+d['interest']; taxrate=d['tax']/d['pretax']; nopat=ebit*(1-taxrate)
    ic=d['eq']+d['debt']-d['cash']
    add(f"F-{p}-EBIT","ebit","息税前利润",ebit,"CNY_million",p,status="calculated",formula="利润总额+利息费用",inputs=[f"F-{p}-PRETAX",f"F-{p}-INT"])
    add(f"F-{p}-TAXRATE","effective_tax_rate","有效税率",taxrate,"ratio",p,status="calculated",formula="所得税/利润总额",inputs=[f"F-{p}-TAX",f"F-{p}-PRETAX"])
    add(f"F-{p}-NOPAT","nopat","税后经营利润",nopat,"CNY_million",p,status="calculated",formula="EBIT×(1-有效税率)",inputs=[f"F-{p}-EBIT",f"F-{p}-TAXRATE"])
    add(f"F-{p}-IC","invested_capital","期末投入资本",ic,"CNY_million",p,status="calculated",formula="权益合计+有息负债-货币资金及交易性金融资产",inputs=[f"F-{p}-EQUITY",f"F-{p}-DEBT",f"F-{p}-CASH"])
    if y==2021:
        prev_ic[2021]=74596.0+(20719.121+7975.748+29082.887+16109.679+172.705)-(11955.339+1930.142)
    else:
        prev_ic[y]=years[y-1]['eq']+years[y-1]['debt']-years[y-1]['cash']
    avg_ic=(prev_ic[y]+ic)/2
    add(f"F-{p}-ROIC","roic","平均投入资本回报率",nopat/avg_ic,"ratio",p,status="calculated",formula="NOPAT/平均投入资本",inputs=[f"F-{p}-NOPAT",f"F-{p}-IC"])

add("F-FY2021-2025-INCREMENTAL-ROIC","incremental_roic","五年增量ROIC",(facts[[f['id'] for f in facts].index('F-FY2025-NOPAT')]['value']-facts[[f['id'] for f in facts].index('F-FY2021-NOPAT')]['value'])/(facts[[f['id'] for f in facts].index('F-FY2025-IC')]['value']-facts[[f['id'] for f in facts].index('F-FY2021-IC')]['value']),"ratio","FY2021-FY2025",ptype="range",status="calculated",formula="(2025 NOPAT-2021 NOPAT)/(2025期末IC-2021期末IC)",inputs=["F-FY2025-NOPAT","F-FY2021-NOPAT","F-FY2025-IC","F-FY2021-IC"])
add("F-5Y-CFO","cumulative_cfo","五年累计经营现金流",sum(y['cfo'] for y in years.values()),"CNY_million","FY2021-FY2025",ptype="range",status="calculated",formula="2021-2025 CFO求和",inputs=[f"F-FY{y}-CFO" for y in years])
add("F-5Y-CAPEX","cumulative_capex","五年累计资本开支",sum(y['capex'] for y in years.values()),"CNY_million","FY2021-FY2025",ptype="range",status="calculated",formula="2021-2025资本开支求和",inputs=[f"F-FY{y}-CAPEX" for y in years])
add("F-5Y-FCF","cumulative_fcf","五年累计CFO减资本开支",sum(y['cfo']-y['capex'] for y in years.values()),"CNY_million","FY2021-FY2025",ptype="range",status="calculated",formula="累计CFO-累计资本开支",inputs=["F-5Y-CFO","F-5Y-CAPEX"])
add("F-5Y-CFONP","cfo_to_net_profit","五年累计净现比",sum(y['cfo'] for y in years.values())/sum(y['np'] for y in years.values()),"ratio","FY2021-FY2025",ptype="range",status="calculated",formula="累计CFO/累计归母净利润",inputs=["F-5Y-CFO"]+[f"F-FY{y}-NP" for y in years])

# 2026 Q3
q3=[
("REV","revenue","营业收入",283452.746),("NP","net_profit_parent","归母净利润",57525.672),("ADJNP","adjusted_net_profit","扣非归母净利润",55842.395),("CFO","cfo","经营现金流净额",84276.321),("CAPEX","capex","资本开支",18970.0),
("ASSETS","total_assets","总资产",559336.375),("LIAB","total_liabilities","总负债",279131.854),("EQUITY","equity_total","所有者权益合计",280204.521),("EQUITYP","equity_parent","归母权益",212473.844),("MIN","minority_interest","少数股东权益",67730.677),
("CASH","cash","货币资金",90391.714),("TRADING","trading_financial_assets","交易性金融资产",13141.996),("LTEI","long_term_equity_investment","长期股权投资",55539.909),("OCI","other_equity_investments","其他权益工具投资",15006.467),("OTHERFIN","other_noncurrent_financial_assets","其他非流动金融资产",2694.675),
("SHORTDEBT","short_term_borrowings","短期借款",35208.0),("CURRENTDEBT","current_portion_noncurrent_liabilities","一年内到期非流动负债",27941.848),("LONGDEBT","long_term_borrowings","长期借款",41904.210),("BONDS","bonds_payable","应付债券",64633.685),("LEASE","lease_liabilities","租赁负债",222.223),
("LTPAY","long_term_payables","长期应付款非流动部分",3276.279),("PROVISION","provisions","预计负债",8938.688),("OTHEREQ","other_equity_instruments","其他权益工具",3898.960),("NONREC","nonrecurring_gain_loss","非经常性损益合计",548.240),("AR","accounts_receivable","应收账款",10660.403),("INVENTORY","inventory","存货",42754.136),("PREPAY","prepayments","预付款项",4521.585),("OTHERAR","other_receivables","其他应收款",2800.034),("CIP","construction_in_progress","在建工程",37338.614),("FIXED","fixed_assets","固定资产",128573.236),
]
for suffix,metric,label,val in q3:
    add(f"F-2026Q3-{suffix}",metric,label,val,"CNY_million","2026Q1-Q3",ptype="cumulative",date="2026-09-30",source="S-FIN-Q3",disclosed="2026-10-23")
add("F-2025Q3-NP","net_profit_parent","2025年前三季归母净利润（三季报比较列）",37863.621,"CNY_million","2025Q1-Q3",ptype="cumulative",date="2025-09-30",source="S-FIN-Q3",disclosed="2026-10-23")
add("F-2026Q3-DEBT","interest_bearing_debt","有息负债合计",35208.0+27941.848+41904.210+64633.685+222.223,"CNY_million","2026Q3",ptype="cumulative",date="2026-09-30",source="S-FIN-Q3",status="calculated",formula="短借+一年内到期+长借+债券+租赁",inputs=[f"F-2026Q3-{x}" for x in ["SHORTDEBT","CURRENTDEBT","LONGDEBT","BONDS","LEASE"]])
add("F-2026Q3-DEBTRATIO","debt_to_assets","资产负债率",279131.854/559336.375,"ratio","2026Q3",ptype="cumulative",date="2026-09-30",source="S-FIN-Q3",status="calculated",formula="总负债/总资产",inputs=["F-2026Q3-LIAB","F-2026Q3-ASSETS"])
add("F-2026Q3-AU-OUT","mine_gold_output","2026年前三季矿山产金",70.130,"tonne","2026Q1-Q3",ptype="cumulative",date="2026-09-30",source="S-FIN-Q3",notes="70,130千克；2025年同期64,945千克。")
add("F-2026Q3-CU-OUT","mine_copper_output","2026年前三季矿山产铜",815721,"tonne","2026Q1-Q3",ptype="cumulative",date="2026-09-30",source="S-FIN-Q3",notes="2025年同期829,903吨。")
add("F-2026Q3-KAMOA-CU","kamoa_equity_copper_output","卡莫阿权益矿产铜",84509,"tonne","2026Q1-Q3",ptype="cumulative",date="2026-09-30",source="S-FIN-Q3",notes="2025年同期140,614吨。")
add("F-2026Q3-CU-EX-KAMOA","copper_output_ex_kamoa","剔除卡莫阿后矿产铜",730000,"tonne","2026Q1-Q3",ptype="cumulative",date="2026-09-30",source="S-FIN-Q3",notes="公司披露约73万吨，同口径同比增加6%；数值为公告 rounded 口径。")
add("F-2026Q3-LCE-OUT","lce_output","当量碳酸锂产量",79145,"tonne","2026Q1-Q3",ptype="cumulative",date="2026-09-30",source="S-FIN-Q3",notes="含藏格矿业1万吨。")
add("F-2026Q3-GOLD-ASP","gold_realized_price","金锭平均销售单价",995.77,"CNY_per_gram","2026Q1-Q3",ptype="cumulative",date="2026-09-30",source="S-FIN-Q3")
add("F-2025Q3-GOLD-ASP","gold_realized_price","2025年前三季金锭平均销售单价",746.43,"CNY_per_gram","2025Q1-Q3",ptype="cumulative",date="2025-09-30",source="S-FIN-Q3")
add("F-2026Q3-GOLD-COST","gold_unit_cost","金锭单位销售成本",356.96,"CNY_per_gram","2026Q1-Q3",ptype="cumulative",date="2026-09-30",source="S-FIN-Q3")
add("F-2025Q3-GOLD-COST","gold_unit_cost","2025年前三季金锭单位销售成本",330.00,"CNY_per_gram","2025Q1-Q3",ptype="cumulative",date="2025-09-30",source="S-FIN-Q3")
add("F-2026Q3-CU-ASP","copper_concentrate_realized_price","铜精矿平均销售单价",84545,"CNY_per_tonne","2026Q1-Q3",ptype="cumulative",date="2026-09-30",source="S-FIN-Q3")
add("F-2025Q3-CU-ASP","copper_concentrate_realized_price","2025年前三季铜精矿平均销售单价",60878,"CNY_per_tonne","2025Q1-Q3",ptype="cumulative",date="2025-09-30",source="S-FIN-Q3")
add("F-2026Q3-CU-COST","copper_concentrate_unit_cost","铜精矿单位销售成本",25075,"CNY_per_tonne","2026Q1-Q3",ptype="cumulative",date="2026-09-30",source="S-FIN-Q3")
add("F-2025Q3-CU-COST","copper_concentrate_unit_cost","2025年前三季铜精矿单位销售成本",21446,"CNY_per_tonne","2025Q1-Q3",ptype="cumulative",date="2025-09-30",source="S-FIN-Q3")
add("F-2026Q3-MINING-GM","mining_gross_margin","矿山企业毛利率",0.6838,"ratio","2026Q1-Q3",ptype="cumulative",date="2026-09-30",source="S-FIN-Q3",notes="分产品表未考虑内部销售抵销，且不含非控股企业。")
add("F-2025Q3-MINING-GM","mining_gross_margin","2025年前三季矿山企业毛利率",0.6062,"ratio","2025Q1-Q3",ptype="cumulative",date="2025-09-30",source="S-FIN-Q3")

# operating and governance facts
op=[
("2025-GOLD-MINE","mine_gold_output","矿山产金",89544,"kg","FY2025","S-FIL-AR2025","同比+22.77%；集团口径约90吨。"),
("2025-COPPER-MINE","mine_copper_output","矿山产铜",1085126,"tonne","FY2025","S-FIL-AR2025","同比+1.56%。"),
("2025-GOLD-REVSHARE","gold_revenue_share","黄金业务收入占比",0.4443,"ratio","FY2025","S-FIL-AR2025","抵销后口径。"),
("2025-GOLD-GPSHARE","gold_gross_profit_share","黄金业务毛利占比",0.4089,"ratio","FY2025","S-FIL-AR2025","抵销后口径。"),
("2025-COPPER-REVSHARE","copper_revenue_share","铜业务收入占比",0.2762,"ratio","FY2025","S-FIL-AR2025","抵销后口径。"),
("2025-COPPER-GPSHARE","copper_gross_profit_share","铜业务毛利占比",0.3449,"ratio","FY2025","S-FIL-AR2025","抵销后口径。"),
("2025-CUST5","top5_customer_share","前五大客户销售占比",0.3975,"ratio","FY2025","S-FIL-AR2025","销售额1387.71亿元，关联方销售为0。"),
("2025-SUP5","top5_supplier_share","前五大供应商采购占比",0.2281,"ratio","FY2025","S-FIL-AR2025","采购额575.43亿元，关联方采购为0。"),
("2025-CU-RES","copper_resources","保有铜资源量",10968,"10k_tonne","FY2025","S-FIL-AR2025","10,968万吨。"),
("2025-AU-RES","gold_resources","保有金资源量",4610,"tonne","FY2025","S-FIL-AR2025","4,610吨。"),
("2025-GOODWILL","goodwill","商誉",677.42,"CNY_million","FY2025","S-FIL-AR2025","占总资产约0.13%。"),
("2025-NONREC","nonrecurring_gain_loss","非经常性损益",1053.81,"CNY_million","FY2025","S-FIL-AR2025","占归母净利润约2.04%。"),
("2025-GOVSUB","government_grants","计入当期损益政府补助",485.70,"CNY_million","FY2025","S-FIL-AR2025","非经常性损益项目。"),
("2025-RD","rd_expense","研发投入",1714.88,"CNY_million","FY2025","S-FIL-AR2025","全部费用化，资本化率0。"),
("2025-DIV","cash_dividend","2025年度现金分红预案",10104.10,"CNY_million","FY2025","S-FIL-AR2025","每10股派3.8元；中期已派58.47亿元。"),
("2025-DIVPAYOUT","dividend_payout","现金分红占归母净利润比例",0.3081,"ratio","FY2025","S-FIL-AR2025","末期口径；含回购的合计回报占比32.74%。"),
("2026-GUIDE-AU","gold_production_guidance_2026","2026年矿产金规划",105,"tonne","FY2026E","S-FIL-PLAN","指导性指标。"),
("2026-GUIDE-CU","copper_production_guidance_2026","2026年矿产铜规划",120,"10k_tonne","FY2026E","S-FIL-PLAN","指导性指标。"),
("2028-GUIDE-AU","gold_production_guidance_2028","2028年矿产金规划区间中值",135,"tonne","FY2028E","S-FIL-PLAN","区间130-140吨。"),
("2028-GUIDE-CU","copper_production_guidance_2028","2028年矿产铜规划区间中值",155,"10k_tonne","FY2028E","S-FIL-PLAN","区间150-160万吨。"),
]
for fid,metric,label,val,unit,period,src,notes in op:
    explicit_date = "2025-12-31" if "FY2025" == period else ("2026-02-09" if src=="S-FIL-PLAN" else None)
    add(f"F-{fid}",metric,label,val,unit,period,date=explicit_date,source=src,notes=notes)

# ownership, market and industry
add("F-OWN-CONTROLLER","ultimate_controller","最终实际控制人为上杭县财政局（文本见备注）", 1, "boolean","FY2025",source="S-FIL-AR2025",category="governance",notes="上杭县财政局100%持有闽西兴杭，闽西兴杭持有22.88%；最终控制人名称为上杭县财政局。")
add("F-OWN-STAKE","controlling_shareholder_stake","闽西兴杭持股比例",0.2288,"ratio","2025-12-31",source="S-FIL-AR2025",category="governance")
add("F-OWN-SHARES","total_shares_2025","总股本",26589733140,"shares","2025-12-31",source="S-FIL-AR2025",category="market")
add("F-OWN-ASHARES","a_shares","A股股数",20600893140,"shares","2025-12-31",source="S-FIL-AR2025",category="market")
add("F-OWN-HSHARES","h_shares","H股股数",5988840000,"shares","2025-12-31",source="S-FIL-AR2025",category="market")
add("F-MKT-PE","pe_ttm","A股PE(TTM)",9.2549,"x","2026-12-25",ptype="snapshot",source="S-MKT-QUOTE",category="market")
add("F-MKT-PB","pb","A股PB",3.1699,"x","2026-12-25",ptype="snapshot",source="S-MKT-QUOTE",category="market")
add("F-MKT-HKDCNY","fx_hkd_cny","港元兑人民币汇率",0.85260,"CNY/HKD","2026-12-28",ptype="snapshot",source="S-MKT-QUOTE",category="market")
add("F-RATE-US10Y","us_10y_yield","美国10年期国债收益率",0.0504,"ratio","2026-12-24",ptype="snapshot",source="S-MKT-RATE",category="macro")
add("F-RATE-CN10Y","cn_10y_yield","中国10年期国债收益率",0.0155,"ratio","2026-12-25",ptype="snapshot",source="S-MKT-RATE",category="macro")
add("F-IND-WGC-DEMAND","global_gold_demand","2025全球黄金需求（含OTC口径约数）",5002,"tonne","FY2025",source="S-IND-WGC",category="industry",notes="WGC执行摘要另一不含OTC口径为4,999.4吨；需求价值约5,550亿美元。")
add("F-IND-WGC-CB","central_bank_gold_purchases","2025全球央行购金",863,"tonne","FY2025",source="S-IND-WGC",category="industry")
add("F-IND-WGC-ETF","gold_etf_inflows","2025黄金ETF增持",801,"tonne","FY2025",source="S-IND-WGC",category="industry")
add("F-IND-CN-MINE","china_mine_gold","中国矿产金",381,"tonne","FY2025",source="S-FIL-AR2025",category="industry",notes="公司年报引用中国黄金协会。")
add("F-IND-CU-MINE-GROWTH","global_copper_mine_growth","全球矿产铜产量增速约",0.01,"ratio","FY2025",source="S-IND-ICSG",category="industry",notes="公司年报引ICSG；2026年10月材料预测2026年约+1.3%。")
add("F-PEER-CMOC-REV","peer_revenue","洛阳钼业营业收入",206684.0,"CNY_million","FY2025",source="S-PEER-CMOC",category="peer")
add("F-PEER-CMOC-NP","peer_net_profit","洛阳钼业归母净利润",20339.0,"CNY_million","FY2025",source="S-PEER-CMOC",category="peer")
add("F-PEER-CMOC-GM","peer_gross_margin","洛阳钼业毛利率",0.2393,"ratio","FY2025",source="S-PEER-CMOC",category="peer")
add("F-PEER-CMOC-ROE","peer_roe","洛阳钼业ROE",0.2467,"ratio","FY2025",source="S-PEER-CMOC",category="peer")
add("F-PEER-CMOC-DEBT","peer_debt_ratio","洛阳钼业资产负债率",0.5034,"ratio","FY2025",source="S-PEER-CMOC",category="peer")
add("F-PEER-CMOC-CFO","peer_cfo","洛阳钼业经营现金流",20843.0,"CNY_million","FY2025",source="S-PEER-CMOC",category="peer")
add("F-PEER-CMOC-CAPEX","peer_capex","洛阳钼业资本开支",7583.0,"CNY_million","FY2025",source="S-PEER-CMOC",category="peer")

# insider trades
trades_raw=[
("2022-05-24","陈景河","director","increase",1500000,9.84,1476.0),("2022-05-25","郑友诚","executive","increase",67000,9.87,66.129),("2022-05-25","陈景河","director","increase",500000,9.81,490.5),("2022-06-01","阙朝阳","executive","increase",101400,9.87,100.0818),("2022-06-01","龙翼","executive","increase",100000,9.91,99.1),("2022-06-02","吴红辉","executive","increase",50000,9.79,48.95),("2024-09-30","曹三星","supervisor","increase",69500,17.585,122.21575),("2025-09-02","沈绍阳","executive","decrease",50000,25.05,125.25),("2025-09-03","沈绍阳","executive","decrease",200000,24.99,499.8),("2025-11-13","简锡明","related_party","decrease",25000,None,None),("2025-12-08","高文龙","related_party","decrease",68000,None,None)]
insider=[]
for i,(date,name,role,action,shares,price,amount_wan) in enumerate(trades_raw,1):
    tid=f"INS-{date[:4]}-{i:03d}"
    insider.append({"id":tid,"person":name,"holder":name,"role":role,"action":action,"nature":"active","status":"executed","executed_at":date,"disclosed_at":date,"shares":shares,"price":price,"currency":"CNY","amount_wan":amount_wan,"source_ids":["S-INSIDER-LEDGER","S-EXCHANGE-CNINFO"],"notes":"本地三源合并台账；台账未保留公告披露日，disclosed_at暂以交易日占位，需回原始公告补齐。2025-11/12两笔身份和价格以原始公告复核，当前按重要股东/相关主体保守标记。"})

facts_pack={
 "schema_version":"1.0.0",
 "research":{"company_name":"紫金矿业集团股份有限公司","ticker":"601899.SH","exchange":"上海证券交易所","security_class":"A股","currency":"CNY","unit":"CNY_million","accounting_standard":"中国企业会计准则（A股合并报表；2025年报经审计，2026三季报未经审计）","as_of_date":"2026-12-28","as_of_time":"2026-12-28T09:39:00+08:00","financials_through":"2026-09-30","market_data_as_of":"2026-12-25T16:00:00+08:00","delivery_mode":"complete","listed_at":"2008-04-25","h_ticker":"02899.HK","h_listed_at":"2003-12-23","shares_outstanding":26589733140,"limitations":["未取得带样本数、机构名和预测日期的可核验机构一致预期。","近十年并购对价、商誉减值和紫金黄金国际分拆募资的逐笔公告台账未完全展开；商誉余额与2025重大并购资源量已核验。","2025-11/12两笔内部人交易的原始公告身份与价格待补；不影响控股股东层面无主动减持的结论。"],"notes":"A/H两地上市；A股价格判断以A股全股本市值为主，H股单独给出。报价合计仅用于整体收购视角。"},
 "sources":sources,
 "facts":facts,
 "products":[
  {"id":"P-GOLD-CONCENTRATE","name":"金精矿/金锭","type":"矿产金及冶炼加工产品","use":"黄金销售、交易所交割与冶炼加工","charging_model":"随上海金/LBMA金价及加工系数定价，公司是价格接受者","evidence_period":"FY2025","pricing":"随上海金/LBMA金价及加工系数定价，公司是价格接受者","revenue_contribution":{"period":"FY2025","gold_business_revenue_share":0.4443,"gold_gross_profit_share":0.4089},"status":"reported","source_ids":["S-FIL-AR2025"]},
  {"id":"P-COPPER-CONCENTRATE","name":"铜精矿、电积铜和电解铜","type":"矿产铜及冶炼产品","use":"电网、地产、家电、新能源等产业链原料","charging_model":"随LME/SHFE铜价及加工费定价","evidence_period":"FY2025","pricing":"随LME/SHFE铜价及加工费定价","revenue_contribution":{"period":"FY2025","copper_business_revenue_share":0.2762,"copper_gross_profit_share":0.3449},"status":"reported","source_ids":["S-FIL-AR2025"]},
  {"id":"P-ZINC-LITHIUM","name":"锌铅、锂盐、银、钼等副产品","type":"多金属矿产品","use":"冶炼、电池、钾肥及特钢等","charging_model":"随对应大宗商品价格定价","evidence_period":"FY2025","pricing":"随对应大宗商品价格定价","revenue_contribution":{"period":"FY2025","zinc_lead_revenue_share":0.0333},"status":"reported","source_ids":["S-FIL-AR2025"]}
 ],
 "relationships":[
  {"id":"REL-CUST-SGE","subject":"紫金矿业集团股份有限公司","counterparty":"上海黄金交易所","entity":"上海黄金交易所","relation":"customer","status":"confirmed","evidence_period":"FY2025","evidence":"2025年前五大客户包括上海黄金交易所；同时亦出现在主要供应商名单。","source_ids":["S-FIL-AR2025"]},
  {"id":"REL-CUST-TRAFIGURA","subject":"紫金矿业集团股份有限公司","counterparty":"托克（Trafigura）","entity":"托克（Trafigura）","relation":"customer","status":"confirmed","evidence_period":"FY2025","evidence":"年报披露主要客户包括托克。","source_ids":["S-FIL-AR2025"]},
  {"id":"REL-SUP-JINCHUAN","subject":"紫金矿业集团股份有限公司","counterparty":"金川集团","entity":"金川集团","relation":"supplier","status":"confirmed","evidence_period":"FY2025","evidence":"年报披露主要供应商包括金川集团。","source_ids":["S-FIL-AR2025"]}
 ],
 "insider_transactions":insider,
 "insider_coverage":{"status":"complete","start_date":"2021-12-28","end_date":"2026-12-28","sources":["巨潮资讯/交易所公告双向检索","同花顺董监高及重要股东持股变动","本地insider_ledger.py合并台账"],"sources_checked":["东方财富/同花顺重要股东API 18条","同花顺董监高持股API 33条","巨潮资讯公告检索32条","本地insider_ledger.py三源合并去重"],"source_ids":["S-INSIDER-LEDGER","S-EXCHANGE-CNINFO"],"insider_directions":["increase","decrease"],"no_records_statement":None,"notes":"闽西兴杭2025年持股6,083,517,704股、报告期增减0；未发现控股股东/实控人层面主动减持。董监高2022年增持、2025年减持均逐笔登记；2025-11/12两笔平台身份待原始公告补强。"},
 "assumptions":[
  {"id":"A-WACC","name":"基准WACC","value":0.09,"unit":"ratio","basis":"美国10Y国债5.04%作为机会成本下限，叠加矿业周期、海外资源国政治税费、项目爬坡和资本开支风险；悲观10.0%、乐观8.5%。","type":"discount_rate"},
  {"id":"A-GROWTH","name":"永续增长率","value":{"bear":0.01,"base":0.02,"bull":0.025},"unit":"ratio","basis":"长期金属需求、资源接续和通胀的保守近似；矿山有限寿命风险通过维持性资本开支和储量替代体现。","type":"terminal_growth"},
  {"id":"A-PROB","name":"情景概率","value":{"bear":0.25,"base":0.50,"bull":0.25},"unit":"ratio","basis":"研究者主观赋值：铜金价格高位均值回归概率不低，但产量增长、低成本和资产负债表提供缓冲；非市场隐含概率。","type":"probability"},
  {"id":"A-MOS","name":"安全边际要求","value":0.30,"unit":"ratio","basis":"周期高位利润不可永续、海外矿权税费与地缘扰动、并购整合和少数股东占比高，要求基准权益价值30%折价。","type":"margin_of_safety"},
  {"id":"A-MIN-CASH","name":"最低运营现金","value":30000,"unit":"CNY_million","basis":"按海外多矿山运营、贸易与偿债周转的保守估计；超额现金才作为非经营资产。","type":"balance_sheet"},
  {"id":"A-OWNER-MAINT","name":"维持性资本开支估计","value":20000,"unit":"CNY_million","basis":"公司未单独披露维持性capex；以折旧124.84亿元和矿山品位下降、剥采比上升为依据，在180-220亿元区间取中值，属分析假设。","type":"owner_earnings"}
 ],
 "conflicts":[
  {"topic":"A/H报表营业收入差异","treatment":"趋势和利润采用A股合并口径；H股列示收入较低，可能与金融子公司或列报口径有关，不与A股混算。","source_ids":["S-FIN-THS"]},
  {"topic":"铜市场平衡口径","treatment":"ICSG不同发布期对精炼铜平衡有过剩/小幅缺口差异，且矿产产量增速不同于精炼平衡；报告只写供给低速与精炼平衡可能转松，不写确定性短缺。","source_ids":["S-IND-ICSG"]},
  {"topic":"黄金需求总量","treatment":"WGC含OTC约5,002吨与不含OTC约4,999.4吨并列，需求价值5,550亿美元采用执行摘要。","source_ids":["S-IND-WGC"]},
  {"topic":"闽西兴杭冻结股份","treatment":"208,484,145股标记冻结，但未取得冻结原因和期限公告，不推断为司法风险，列为待核。","source_ids":["S-FIL-AR2025"]}
 ],
 "institution_forecasts":[{"id":"IF-GAP-20261228","kind":"gap","institution":None,"source_ids":["S-GAP-FORECAST"],"published_at":None,"estimate_as_of":"2026-12-28","period":"FY2026-FY2028","period_type":"FY","metric":"net_profit_parent","value":None,"currency":"CNY","unit":"CNY_million","sample_count":0,"aggregation":None,"sample_window":None,"notes":"iFinD MCP当日额度耗尽，两次自然语言金融查询未返回可核验机构数、日期和同口径预测；不得把媒体转述或零样本数字作为一致预期。"}],
 "quote":{"ticker":"601899.SH","exchange":"上海证券交易所","security_class":"A股","price":24.86,"currency":"CNY","as_of":"2026-12-25T16:00:00+08:00","market_cap":661168000000,"total_shares":26589733140,"markets":[{"label":"A股 601899.SH","price":24.86,"currency":"CNY","fx_to_report":1.0,"as_of":"2026-12-25"},{"label":"H股 02899.HK","price":24.98,"currency":"HKD","fx_to_report":0.85260,"as_of":"2026-12-24"}],"source_ids":["S-MKT-QUOTE"]},
 "valuation":{
  "ticker":"601899.SH","exchange":"上海证券交易所","security_class":"A股","as_of_date":"2026-12-28","method":"fcff","currency":"CNY","unit":"CNY_million","benchmark_scenario":"base","required_discount":0.30,
  "margin_basis":"紫金是铜金价格接受者，2025-2026年利润包含金属价格高位、成本扰动和产量释放三重因素；海外矿权、资源税费、地缘政治、项目爬坡和高少数股东占比使现金流预测误差较大，因此要求基准权益价值30%折价。A/H价格分别判断，H股因港币报价和股份流动性差异单独列示。",
  "scenarios":{}
 },
 "price_assessment":{"verdict":"wait","reason":"A股最近完整收盘市值略高于基准权益价值30%安全边际对应的最高观察市值，安全边际不足；H股按同一全股本权益口径折算后低于该门槛，价格条件更优。概率加权价值为正不能替代周期高位所需的安全边际，主要风险是铜金价格均值回归、海外税费与矿权扰动、卡莫阿等项目复产爬坡不及预期及少数股东分走较多子公司现金流。"}
}

adj=[
 {"name":"超额现金（货币资金扣除300亿元最低运营现金）","basis":"2026-09-30货币资金903.92亿元，保留300亿元运营现金","amount":60391.714,"kind":"non_operating"},
 {"name":"长期股权投资","basis":"2026-09-30长期股权投资555.40亿元，含联营/合营矿业资产","amount":55539.909,"kind":"non_operating"},
 {"name":"其他权益工具投资","basis":"2026-09-30其他权益工具投资150.06亿元","amount":15006.467,"kind":"non_operating"},
 {"name":"其他非流动金融资产","basis":"2026-09-30其他非流动金融资产26.95亿元","amount":2694.675,"kind":"non_operating"},
 {"name":"有息负债","basis":"短借352.08+一年内到期279.42+长借419.04+债券646.34+租赁2.22亿元","amount":-169910.0,"kind":"debt"},
 {"name":"少数股东权益","basis":"2026-09-30少数股东权益677.31亿元；合并FCFF对应全部资本提供者","amount":-67730.677,"kind":"other_claim"},
 {"name":"其他权益工具","basis":"2026-09-30其他权益工具38.99亿元，主要为可转债权益成分","amount":-3898.960,"kind":"other_claim"},
 {"name":"长期应付款","basis":"2026-09-30长期应付款32.76亿元，含矿权、股权收购及补偿款","amount":-3276.279,"kind":"other_claim"},
 {"name":"预计负债","basis":"2026-09-30预计负债89.39亿元，主要为矿山弃置复垦等；若未来实际付款已进入FCFF则需避免重复扣减，本模型采用保守全额扣减并在正文说明","amount":-8938.688,"kind":"other_claim"}
]
paths={
 "bear":{"cf":[60000,54000,50000,45000,42000],"r":0.10,"g":0.01,"p":0.25},
 "base":{"cf":[70000,76000,82000,78000,74000],"r":0.09,"g":0.02,"p":0.50},
 "bull":{"cf":[78000,92000,108000,112000,116000],"r":0.085,"g":0.025,"p":0.25},
}
years=[0.25,1.25,2.25,3.25,4.25]
for name,p in paths.items():
    facts_pack["valuation"]["scenarios"][name]={
      "cash_flows":[{"years":t,"amount":a} for t,a in zip(years,p['cf'])],
      "discount_rate":p['r'],
      "terminal":{"type":"perpetuity","growth_rate":p['g'],"next_cash_flow":p['cf'][-1]*(1+p['g'])},
      "equity_adjustments":adj,
      "probability":p['p']
    }

for a in facts_pack["assumptions"]:
    a.setdefault("scenario", "all")
    a.setdefault("source_ids", ["S-MKT-RATE"] if "RATE" in a["id"] or "WACC" in a["id"] else ["S-FIL-AR2025", "S-FIN-Q3"])
for c in facts_pack["conflicts"]:
    c["resolution_status"] = "disclosed"

OUT.write_text(json.dumps(facts_pack,ensure_ascii=False,indent=2))
print(f"wrote {OUT} facts={len(facts)} sources={len(sources)} insider={len(insider)}")
