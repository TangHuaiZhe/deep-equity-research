"""Rebuild the CATL fact pack for the 2026-12-16 update.

Base: 2026-12-12 pack (126 facts). This script rolls the pack to 2026-12-16,
adds the TTM bridge, 2025Q3 comparatives, the full forensic series, the 2026
buyback / ESOP records and the probability weights.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = Path("/Users/tanghuaizhe/Dev/doubaoInvest/research/300750/2026-12-09/facts.json")

AS_OF = "2026-12-16"
MARKET_TS = "2026-12-16T16:00:00+08:00"
A_PRICE = 206.16
H_PRICE = 297.60
HKD_CNY = 0.8569
SHARES = 4_627_250_000
A_SHARES = 4_408_949_700
H_SHARES = 218_300_300

pack = json.loads(OLD.read_text(encoding="utf-8"))
facts = {f["id"]: f for f in pack["facts"]}


def upsert(fid, **kw):
    if fid in facts:
        facts[fid].update(kw)
    else:
        raise KeyError(fid)


def fact(fid, metric, label, value, unit, period, ptype, data_date, disclosed,
         source_ids, source_field, status="reported", calc=None, notes="",
         confidence="high", category="forensic"):
    assert fid not in facts, fid
    item = {
        "id": fid, "category": category, "metric": metric, "label": label,
        "value": value, "unit": unit, "period": period, "period_type": ptype,
        "data_date": data_date, "disclosed_at": disclosed, "source_ids": source_ids,
        "source_field": source_field, "status": status, "calculation": calc,
        "restated": False, "confidence": confidence, "notes": notes,
    }
    facts[fid] = item
    pack["facts"].append(item)
    return item


# ---------------------------------------------------------------- 来源
sources = {s["id"]: s for s in pack["sources"]}


def src(sid, **kw):
    assert sid not in sources, sid
    sources[sid] = {"id": sid, **kw}
    pack["sources"].append(sources[sid])


src("S-MKT-003", type="market_data_skill",
    name="seed_finance_lookup（Wind万得、同花顺行情）",
    title="A股与H股2026-12-16收盘行情、市值与估值",
    url="https://aka.doubaocdn.com/l/FwRkQrjdbL",
    queried_at="2026-12-16T21:07:00+08:00", published_at=None,
    period="2026-12-16收盘",
    locator="Wind万得与同花顺实时行情（300750.SZ、3750.HK）",
    coverage=["price", "market_cap", "pe_ttm", "pb", "shares"],
    notes="A股206.16元、Wind总市值9,645.65亿元、PE(TTM)10.878；H股297.60港元、总市值1.13万亿港元、PE(TTM)13.479；港币兑人民币0.8569（新浪财经2026-12-16 20:47报价）。")
src("S-FIN-005", type="financial_skill",
    name="seed_finance_lookup（同花顺财报历史数据）",
    title="2025年三季报累计财务数据",
    url="https://aka.doubaocdn.com/l/QXJprCus8Z",
    queried_at="2026-12-16T21:07:00+08:00", published_at="2025-10-21",
    period="2025Q3", locator="同花顺财报历史数据接口（300750、03750）",
    coverage=["revenue", "net_profit_parent", "cfo"],
    notes="2025年前三季度营业收入2,830.72亿元、归母净利润490.34亿元、经营活动现金流量净额806.60亿元，用于TTM桥接。")
src("S-FIL-011", type="company_filing",
    name="宁德时代新能源科技股份有限公司",
    title="2026年A股员工持股计划（草案）、完成非交易过户公告（2026-048）及第二期员工持股计划（草案）、预留份额授予公告（2026-101）",
    url=None, queried_at="2026-12-16T21:03:00+08:00", published_at="2026-11-03",
    period="2026-02至2026-11", locator="公告正文",
    coverage=["esop", "share_incentive"],
    notes="第一期：4,956人（草案）→实际缴款4,974人，受让价183.64元调整为176.68元/股，过户3,663,262股（总股本0.08%），募资6.47亿元，2026-06-03过户；第二期：5,960人，受让价158.42元/股，上限808.1586万股（0.175%）；2026-11-03向376人授予预留29.8159万股。")
src("S-FIL-012", type="company_filing",
    name="宁德时代新能源科技股份有限公司",
    title="关于回购公司A股股份的方案公告暨回购股份报告书（2026-060）、首次回购公告（2026-081）、回购进展公告（2026-104）",
    url=None, queried_at="2026-12-16T21:03:00+08:00", published_at="2026-12-02",
    period="2026-07至2026-12", locator="公告正文",
    coverage=["buyback", "shareholder_return"],
    notes="2026-07-24董事会、2026-08-12股东会通过200-400亿元回购方案，价格上限573元/股，用于注销并减少注册资本；2026-09-11首次回购604,293股；截至2026-12-02累计回购26,159,295股（A股0.5933%）、68.10亿元，价格区间202.39-331.61元。")
src("S-FIL-013", type="company_filing",
    name="宁德时代新能源科技股份有限公司",
    title="关于A股股份回购结果暨股份变动的公告（2026-032）",
    url=None, queried_at="2026-12-16T21:03:00+08:00", published_at="2026-04-30",
    period="2025-04至2026-04", locator="公告正文",
    coverage=["buyback"],
    notes="2025年回购方案（40-80亿元、用于股权激励或员工持股）实施完毕：累计回购15,990,782股（A股0.3628%），成交总金额43.855亿元，均价约274.25元，最高317.63元、最低231.50元；回购专户累计持有31,982,306股。")
src("S-RES-014", type="rating",
    name="联合资信评估股份有限公司",
    title="宁德时代新能源科技股份有限公司2026年跟踪评级报告",
    url="https://www.lhratings.com/reports/B008555-P66046-2022-GZ2026.pdf",
    queried_at="2026-12-16T21:08:00+08:00", published_at="2026-04-28",
    period="FY2025", locator="经营分析、财务分析",
    coverage=["customer_concentration", "supplier_concentration", "turnover", "industry_context"],
    notes="前五大供应商采购占比10.38%（2024年16.33%）；前五大客户销售占比38.96%（2024年37.03%）；销售债权周转3.55次、存货周转4.05次，对比亿纬锂能3.41/7.27、中创新航3.80/5.95；2025年回收废旧电池及材料21.0万吨（+63.2%）、再生锂盐2.4万吨（+40.4%）。")
src("S-RES-015", type="industry",
    name="中国汽车动力电池产业创新联盟（CABIA）",
    title="2026年10月动力电池月度信息（经新浪财经、央广网转载）",
    url="https://cj.sina.com.cn/articles/view/5993531560/1653e08a802001qlds",
    queried_at="2026-12-16T21:08:00+08:00", published_at="2026-11-19",
    period="2026年1-10月", locator="产量、销量、装车量、出口量",
    coverage=["industry_output", "industry_sales", "industry_export", "install_share"],
    notes="1-10月产量2,078.1GWh（+60.8%）、销量1,912.1GWh（+55.1%）、出口349.0GWh（+53.0%，占销量18.3%）；动力电池销量1,245.6GWh（+36.8%）、储能电池销量666.4GWh（+106.5%）；国内动力电池装车675.6GWh（+16.9%），宁德时代装车293.28GWh、份额43.55%。")
src("S-RES-016", type="industry",
    name="SNE Research（经媒体转载）",
    title="2025年全球动力电池使用量与2026年1-10月全球市占率",
    url=None, queried_at="2026-12-16T21:08:00+08:00", published_at="2026-12-16",
    period="FY2025及2026年1-10月", locator="全球动力电池使用量统计",
    coverage=["industry_usage", "global_share"],
    notes="2025年全球动力电池使用量1,187GWh（+31.7%），宁德时代464.7GWh、份额39.2%；2026年1-10月全球1,142.4GWh（+21.4%），宁德时代438.7GWh（+23.3%）、份额38.4%；2026年1-8月份额39.4%。")
src("S-RES-017", type="company_filing",
    name="宁德时代新能源科技股份有限公司",
    title="2026年半年度报告（行业数据摘录：SMM、SNE、鑫椤资讯）",
    url="https://www.catl.com/uploads/1/file/public/202607/20260724221812_53isiu3vxl.pdf",
    queried_at="2026-12-16T21:08:00+08:00", published_at="2026-07-25",
    period="2026H1", locator="第三节管理层讨论与分析·行业格局",
    coverage=["industry_context", "ess_market"],
    notes="2026H1全球储能电芯出货量约486GWh、同比增长93%（SMM）；2026年1-5月公司动力电池使用量全球市占率40.2%；2026H1储能电池出货量全球第一（鑫椤资讯）。")
src("S-RES-018", type="industry",
    name="上海市企业出海综合服务平台（转载深圳商报）",
    title="中国电池“出海”跑出加速度，深市龙头发展向好",
    url="https://desk.sh.gov.cn/zxfw/xwzx/20261121/f47a8647edf6440fad897f8f3ef3ee10.html",
    queried_at="2026-12-16T21:08:00+08:00", published_at="2026-11-21",
    period="2026Q3", locator="正文",
    coverage=["company_volume", "competitor_volume"],
    notes="宁德时代2026年第三季度动力与储能电池合计销量超260GWh；亿纬锂能前三季度动力电池出货66.2GWh（+91.3%）、储能电池出货67.5GWh（+39.5%）。")
src("S-RES-019", type="media",
    name="界面新闻",
    title="湖南裕能：正被宁德时代“抛弃”？",
    url=None, queried_at="2026-12-16T21:08:00+08:00", published_at="2026-09-30",
    period="2026年9月", locator="正文",
    coverage=["supplier_relation", "reverse_reading"],
    notes="2026-06-26至2026-09-16宁德时代通过集中竞价与大宗交易合计减持湖南裕能1,746.20万股，持股由7.0963%降至4.99999%，不再是持股5%以上股东。")
src("S-RES-020", type="company_filing",
    name="湖南裕能新能源电池材料股份有限公司",
    title="2025年年度报告",
    url="https://stock.stockstar.com/notice/SN2026042300004499.shtml",
    queried_at="2026-12-16T21:08:00+08:00", published_at="2026-04-23",
    period="FY2025", locator="主要客户、应收账款与存货",
    coverage=["supplier_relation", "reverse_reading"],
    notes="2025年前五大客户销售占比71.38%，第一大客户（宁德时代）占比29.73%、销售额约103亿元；期末应收账款及应收票据合计约93亿元、同比增长54%。")

# ---------------------------------------------------------------- 行情与估值
total_mcap = SHARES / 1e6 * A_PRICE  # CNY
quote_mcap = A_SHARES * A_PRICE + H_SHARES * H_PRICE * HKD_CNY
mcap_a = SHARES * A_PRICE
mcap_h = SHARES * H_PRICE * HKD_CNY

upsert("F-QUOTE", value=A_PRICE, period="2026-12-16", data_date="2026-12-16",
       disclosed_at="2026-12-16", source_ids=["S-MKT-003"],
       notes="2026-12-16收盘，A股口径总市值9,539.54亿元（206.16元×46.2725亿股），PE(TTM)10.88倍，PB2.47倍。")
upsert("F-QUOTE-H", value=H_PRICE, period="2026-12-16", data_date="2026-12-16",
       disclosed_at="2026-12-16", source_ids=["S-MKT-003"],
       notes="2026-12-16收盘297.60港元，H口径总市值13,770.7亿港元（46.2725亿股×297.60），按0.8569折人民币11,800.1亿元；PE(TTM)13.46倍，PB3.05倍。")

fact("F-SHARES", "shares_outstanding", "总股本", SHARES, "shares",
     "2026-12-16", "POINT", "2026-12-16", "2026-12-16", ["S-MKT-003"], "total_shares",
     notes="总股本46.2725亿股（A股44.0895亿股、H股2.1830亿股）；2026年6月员工持股过户3,663,262股来自回购专户，不改变总股本；2026年注销式回购尚未办理注销登记。", category="market")
fact("F-FX-HKDCNY", "fx_rate", "港币兑人民币汇率", HKD_CNY, "CNY_per_HKD",
     "2026-12-16", "POINT", "2026-12-16", "2026-12-16", ["S-MKT-003"], "fx",
     notes="新浪财经2026-12-16 20:47中间报价。", category="market")
fact("F-MKTCAP-A", "market_cap", "A股口径总市值", round(mcap_a / 1e6, 2), "CNY_million",
     "2026-12-16", "POINT", "2026-12-16", "2026-12-16", ["S-MKT-003"], "market_cap",
     status="calculated",
     calc={"formula": "total_shares * A_price", "input_fact_ids": ["F-QUOTE", "F-SHARES"]},
     notes="以A股收盘价×总股本计，与Wind PE(TTM)10.878对应的市值口径一致。", category="market")
fact("F-MKTCAP-H", "market_cap", "H股口径总市值", round(mcap_h / 1e6, 2), "CNY_million",
     "2026-12-16", "POINT", "2026-12-16", "2026-12-16", ["S-MKT-003"], "market_cap",
     status="calculated",
     calc={"formula": "total_shares * H_price * fx", "input_fact_ids": ["F-QUOTE-H", "F-FX-HKDCNY", "F-SHARES"]},
     notes="H股收盘价×总股本，按0.8569折人民币；H股报297.60港元，较A股溢价约24%。", category="market")
fact("F-MKTCAP-Q", "market_cap", "按报价合计总市值", round(quote_mcap / 1e6, 2), "CNY_million",
     "2026-12-16", "POINT", "2026-12-16", "2026-12-16", ["S-MKT-003"], "market_cap",
     status="calculated",
     calc={"formula": "A_shares*A_price + H_shares*H_price*fx", "input_fact_ids": ["F-QUOTE", "F-QUOTE-H", "F-FX-HKDCNY", "F-SHARES"]},
     notes="A股44.0895亿股×206.16元 + H股2.1830亿股×297.60港元×0.8569；Wind同日总市值9,645.65亿元，差异来自股本尾数。", category="market")

# ---------------------------------------------------------------- TTM 桥接
fact("F-2025Q3-REV", "revenue", "营业收入（前三季度）", 283_072, "CNY_million",
     "2025Q3", "YTD", "2025-09-30", "2025-10-21", ["S-FIN-005"], "revenue",
     notes="2025年前三季度累计，用于TTM桥接。", category="financial")
fact("F-2025Q3-NPP", "net_profit_parent", "归母净利润（前三季度）", 49_034, "CNY_million",
     "2025Q3", "YTD", "2025-09-30", "2025-10-21", ["S-FIN-005"], "net_profit_parent",
     notes="2025年前三季度累计，用于TTM桥接。", category="financial")
fact("F-2025Q3-CFO", "cfo", "经营活动现金流量净额（前三季度）", 80_660, "CNY_million",
     "2025Q3", "YTD", "2025-09-30", "2025-10-21", ["S-FIN-005"], "cfo",
     notes="2025年前三季度累计，用于TTM桥接。", category="financial")
fact("F-2025Q3-COGS", "cogs", "营业成本（前三季度）", 211_427, "CNY_million",
     "2025Q3", "YTD", "2025-09-30", "2025-10-21", ["S-FIL-002"], "cogs",
     notes="2026年三季报利润表上年同期数；用于毛利率与成本增速对照。", category="financial")
fact("F-2025Q3-GM", "gross_margin", "毛利率（前三季度）", 0.2531, "ratio",
     "2025Q3", "YTD", "2025-09-30", "2025-10-21", ["S-FIL-002"], "gross_margin",
     status="calculated",
     calc={"formula": "(revenue-cogs)/revenue", "input_fact_ids": ["F-2025Q3-REV", "F-2025Q3-COGS"]},
     notes="按2025年三季报营业收入2,830.72亿元、营业成本2,114.27亿元计算。", category="financial")

fact("F-TTM-REV", "revenue_ttm", "滚动12个月营业收入", 582_767, "CNY_million",
     "TTM", "TTM", "2026-09-30", "2026-10-21", ["S-FIL-002", "S-FIN-005"], "revenue",
     status="calculated",
     calc={"formula": "FY2025 + 2026Q3 - 2025Q3", "input_fact_ids": ["F-FY2025-REV", "F-2026Q3-REV", "F-2025Q3-REV"]},
     notes="4,237.02 + 4,421.37 − 2,830.72。", category="financial")
fact("F-TTM-NPP", "net_profit_parent_ttm", "滚动12个月归母净利润", 87_697, "CNY_million",
     "TTM", "TTM", "2026-09-30", "2026-10-21", ["S-FIL-002", "S-FIN-005"], "net_profit_parent",
     status="calculated",
     calc={"formula": "FY2025 + 2026Q3 - 2025Q3", "input_fact_ids": ["F-FY2025-NPP", "F-2026Q3-NPP", "F-2025Q3-NPP"]},
     notes="722.01 + 645.30 − 490.34。", category="financial")
fact("F-TTM-CFO", "cfo_ttm", "滚动12个月经营活动现金流量净额", 114_185, "CNY_million",
     "TTM", "TTM", "2026-09-30", "2026-10-21", ["S-FIL-002", "S-FIN-005"], "cfo",
     status="calculated",
     calc={"formula": "FY2025 + 2026Q3 - 2025Q3", "input_fact_ids": ["F-FY2025-CFO", "F-2026Q3-CFO", "F-2025Q3-CFO"]},
     notes="1,332.20 + 616.25 − 806.60。", category="financial")
fact("F-TTM-NM", "net_margin_ttm", "滚动12个月归母净利率", 0.1505, "ratio",
     "TTM", "TTM", "2026-09-30", "2026-10-21", ["S-FIL-002", "S-FIN-005"], "net_margin",
     status="calculated",
     calc={"formula": "ttm_npp / ttm_revenue", "input_fact_ids": ["F-TTM-NPP", "F-TTM-REV"]},
     notes="876.97/5,827.67。", category="financial")
fact("F-TTM-PE", "pe_ttm", "市盈率（TTM）", 10.88, "multiple",
     "2026-12-16", "POINT", "2026-12-16", "2026-12-16", ["S-MKT-003"], "pe_ttm",
     status="calculated",
     calc={"formula": "mcap_a / ttm_npp", "input_fact_ids": ["F-MKTCAP-A", "F-TTM-NPP"]},
     notes="9,539.54/876.97=10.88；Wind披露10.878。", category="market")
fact("F-PB", "pb", "市净率（MRQ）", 2.47, "multiple",
     "2026-12-16", "POINT", "2026-12-16", "2026-12-16", ["S-MKT-003"], "pb",
     status="calculated",
     calc={"formula": "mcap_a / equity_parent", "input_fact_ids": ["F-MKTCAP-A", "F-2026Q3-EQ"]},
     notes="9,539.54/3,868.81=2.47；H口径3.05。", category="market")

# ---------------------------------------------------------------- 2026H1 / Q3 明细
fact("F-2026H1-REV", "revenue", "营业收入（2026H1）", 276_917, "CNY_million",
     "2026H1", "H1", "2026-06-30", "2026-07-25", ["S-FIL-003"], "revenue",
     notes="同比增长54.80%。", category="financial")
fact("F-2026H1-NPP", "net_profit_parent_h1", "归母净利润（2026H1）", 43_284, "CNY_million",
     "2026H1", "H1", "2026-06-30", "2026-07-25", ["S-FIL-003"], "net_profit_parent",
     notes="同比增长41.98%。", category="financial")
fact("F-2026H1-GM", "gross_margin_h1", "毛利率（2026H1）", 0.2393, "ratio",
     "2026H1", "H1", "2026-06-30", "2026-07-25", ["S-FIL-003"], "gross_margin",
     status="calculated",
     calc={"formula": "(revenue-cogs)/revenue", "input_fact_ids": ["F-2026H1-REV"]},
     notes="营业收入2,769.17亿元、营业成本2,106.55亿元；同比下降1.09个百分点。", category="financial")
fact("F-2026H1-RD", "rd_expense", "研发费用（2026H1）", 11_377, "CNY_million",
     "2026H1", "H1", "2026-06-30", "2026-07-25", ["S-FIL-003"], "rd_expense",
     notes="同比增长12.70%，低于收入增速54.80%。")
fact("F-2026H1-OVERSEAS", "overseas_revenue", "境外营业收入（2026H1）", 87_129, "CNY_million",
     "2026H1", "H1", "2026-06-30", "2026-07-25", ["S-FIL-003"], "overseas_revenue",
     notes="同比增长42.35%，占营业收入31.46%。", category="operating")

fact("F-2026Q3-COGS", "cogs", "营业成本（前三季度）", 341_695, "CNY_million",
     "2026Q3", "YTD", "2026-09-30", "2026-10-21", ["S-FIL-002"], "cogs",
     notes="同比增长61.61%，快于收入56.19%。", category="financial")
fact("F-2026Q3-GM", "gross_margin", "毛利率（前三季度）", 0.2272, "ratio",
     "2026Q3", "YTD", "2026-09-30", "2026-10-21", ["S-FIL-002"], "gross_margin",
     status="calculated",
     calc={"formula": "(revenue-cogs)/revenue", "input_fact_ids": ["F-2026Q3-REV", "F-2026Q3-COGS"]},
     notes="2,025年同期25.31%。", category="financial")
fact("F-2026Q3-RD", "rd_expense", "研发费用（前三季度）", 18_517, "CNY_million",
     "2026Q3", "YTD", "2026-09-30", "2026-10-21", ["S-FIL-002"], "rd_expense",
     notes="同比增长22.9%，占收入4.19%。")
fact("F-2026Q3-OP", "operating_profit", "营业利润（前三季度）", 80_933, "CNY_million",
     "2026Q3", "YTD", "2026-09-30", "2026-10-21", ["S-FIL-002"], "operating_profit",
     notes="利润总额810.28亿元，所得税费用115.30亿元；营业利润中含投资收益90.66亿元、公允价值变动24.90亿元、其他收益63.88亿元与财务净收益14.47亿元。", category="financial")
fact("F-2026Q3-OTHERINC", "other_income", "其他收益（前三季度）", 6_388, "CNY_million",
     "2026Q3", "YTD", "2026-09-30", "2026-10-21", ["S-FIL-002"], "other_income",
     notes="以政府补助与增值税返还为主，占归母净利润9.9%。")
fact("F-2026Q3-INVESTINC", "investment_income", "投资收益（前三季度）", 9_066, "CNY_million",
     "2026Q3", "YTD", "2026-09-30", "2026-10-21", ["S-FIL-002"], "investment_income",
     notes="同比+73.11%，主要为按持股比例享有的参股公司净利润（联营企业8,436百万元）。")
fact("F-2026Q3-NONREC", "non_recurring", "非经常性损益（前三季度）", 6_654, "CNY_million",
     "2026Q3", "YTD", "2026-09-30", "2026-10-21", ["S-FIL-002"], "non_recurring",
     status="calculated",
     calc={"formula": "net_profit_parent - adjusted_net_profit", "input_fact_ids": ["F-2026Q3-NPP", "F-2026Q3-ADJ"]},
     notes="645.30−578.76，占归母10.3%。")
fact("F-2026Q3-TAXSUR", "taxes_surcharges", "税金及附加（前三季度）", 3_539, "CNY_million",
     "2026Q3", "YTD", "2026-09-30", "2026-10-21", ["S-FIL-002"], "taxes_surcharges",
     notes="上年同期1,843百万元；2026年9月起电池消费税按2%征收，2027年9月起提至4%。")
fact("F-2026Q3-AR", "accounts_receivable", "应收账款", 112_912, "CNY_million",
     "2026Q3", "POINT", "2026-09-30", "2026-10-21", ["S-FIL-002"], "accounts_receivable",
     notes="较2025年末764.03亿元增长47.8%。")
fact("F-2026Q3-INV", "inventory", "存货", 144_770, "CNY_million",
     "2026Q3", "POINT", "2026-09-30", "2026-10-21", ["S-FIL-002"], "inventory",
     notes="较2025年末945.26亿元增长53.2%。")
fact("F-2026Q3-AP", "accounts_payable", "应付账款", 180_442, "CNY_million",
     "2026Q3", "POINT", "2026-09-30", "2026-10-21", ["S-FIL-002"], "accounts_payable",
     notes="较2025年末1,603.29亿元增长12.6%；同期应付票据1,529.30亿元、较年末1,032.77亿元增长48.1%。")
fact("F-2026Q3-PREPAY", "prepayments", "预付款项", 26_460, "CNY_million",
     "2026Q3", "POINT", "2026-09-30", "2026-10-21", ["S-FIL-002"], "prepayments",
     notes="较2025年末142.82亿元增长85.3%。")
fact("F-2026Q3-GW", "goodwill", "商誉", 819, "CNY_million",
     "2026Q3", "POINT", "2026-09-30", "2026-10-21", ["S-FIL-002"], "goodwill",
     notes="较2025年末8.37亿元略降。")
fact("F-2026Q3-CL", "contract_liabilities", "合同负债", 40_669, "CNY_million",
     "2026Q3", "POINT", "2026-09-30", "2026-10-21", ["S-FIL-002"], "contract_liabilities",
     notes="较2025年末492.33亿元下降17.4%。")
fact("F-2026Q3-NOTESPAY", "notes_payable", "应付票据", 152_930, "CNY_million",
     "2026Q3", "POINT", "2026-09-30", "2026-10-21", ["S-FIL-002"], "notes_payable",
     notes="较2025年末1,032.77亿元增长48.1%。")
fact("F-2026Q3-SINGLE-REV", "revenue", "第三季度营业收入", 165_221, "CNY_million",
     "2026Q3Q", "Q", "2026-09-30", "2026-10-21", ["S-FIL-002"], "revenue",
     status="calculated", calc={"formula": "9M - H1", "input_fact_ids": ["F-2026Q3-REV", "F-2026H1-REV"]},
     notes="同比增长58.58%。", category="financial")
fact("F-2026Q3-SINGLE-NPP", "net_profit_parent_q3", "第三季度归母净利润", 21_246, "CNY_million",
     "2026Q3Q", "Q", "2026-09-30", "2026-10-21", ["S-FIL-002"], "net_profit_parent",
     status="calculated", calc={"formula": "9M - H1", "input_fact_ids": ["F-2026Q3-NPP", "F-2026H1-NPP"]},
     notes="同比增长14.54%，与收入+58.58%背离。", category="financial")
fact("F-2026Q3-SINGLE-GM", "gross_margin_q3", "第三季度单季毛利率", 0.2069, "ratio",
     "2026Q3Q", "Q", "2026-09-30", "2026-10-21", ["S-FIL-002"], "gross_margin",
     status="calculated", calc={"formula": "(9M rev - 9M cogs - H1 rev + H1 cogs)/(9M rev - H1 rev)",
                               "input_fact_ids": ["F-2026Q3-REV", "F-2026Q3-COGS", "F-2026H1-REV"]},
     notes="单季收入1,652.21亿元、成本1,310.40亿元；2025Q3单季25.80%，同比下降5.11个百分点。", category="financial")
fact("F-2026Q3-SINGLE-NM", "net_margin_q3", "第三季度单季归母净利率", 0.1286, "ratio",
     "2026Q3Q", "Q", "2026-09-30", "2026-10-21", ["S-FIL-002"], "net_margin",
     status="calculated", calc={"formula": "q3_npp / q3_revenue", "input_fact_ids": ["F-2026Q3-SINGLE-NPP", "F-2026Q3-SINGLE-REV"]},
     notes="12.86%，2025Q3单季17.81%。", category="financial")
fact("F-2026Q3-VOLUME", "battery_sales_volume", "第三季度电池销量", 260, "GWh",
     "2026Q3Q", "Q", "2026-09-30", "2026-11-21", ["S-RES-018"], "battery_sales_volume",
     notes="公司口径“超260GWh”，取下限；对应单季单Wh收入约0.635元、单Wh归母净利约0.082元（2025年全年0.109元）。", category="operating")

# ---------------------------------------------------------------- 2021-2025 会计取证序列
AR = {2021: 23_754, 2022: 57_967, 2023: 64_021, 2024: 64_136, 2025: 76_403}
INV = {2021: 40_200, 2022: 76_669, 2023: 45_434, 2024: 59_836, 2025: 94_526}
AP = {2021: 48_784, 2022: 94_535, 2023: 117_039, 2024: 130_977, 2025: 160_329}
PREPAY = {2021: 6_466, 2022: 15_843, 2023: 6_963, 2024: 5_970, 2025: 14_282}
OTHER_REC = {2021: 3_115, 2022: 8_678, 2023: 3_013, 2024: 2_142, 2025: 2_120}
RD = {2021: 7_691, 2022: 15_510, 2023: 18_356, 2024: 18_607, 2025: 22_147}
GW = {2021: 528, 2022: 704, 2023: 708, 2024: 895, 2025: 837}
TA = {2021: 307_667, 2022: 600_952, 2023: 717_168, 2024: 786_658, 2025: 974_828}
CL = {2025: 49_233}
NOTES_PAY = {2025: 103_277}
DISC = {2021: "2022-04-22", 2022: "2023-03-10", 2023: "2024-03-15", 2024: "2025-03-14", 2025: "2026-03-10"}

for y in (2021, 2022, 2023, 2024, 2025):
    p = f"FY{y}"
    dd = f"{y}-12-31"
    d = DISC[y]
    for fid, metric, label, val, sfield in [
        (f"F-{p}-AR", "accounts_receivable", "应收账款", AR[y], "accounts_receivable"),
        (f"F-{p}-INV", "inventory", "存货", INV[y], "inventory"),
        (f"F-{p}-AP", "accounts_payable", "应付账款", AP[y], "accounts_payable"),
        (f"F-{p}-PREPAY", "prepayments", "预付款项", PREPAY[y], "prepayments"),
        (f"F-{p}-OR", "other_receivables", "其他应收款", OTHER_REC[y], "other_receivables"),
        (f"F-{p}-RD", "rd_expense", "研发费用", RD[y], "rd_expense"),
        (f"F-{p}-GW", "goodwill", "商誉", GW[y], "goodwill"),
        (f"F-{p}-TA", "total_assets", "资产总计", TA[y], "total_assets"),
    ]:
        note = "合并资产负债表。" if metric not in ("rd_expense",) else "利润表研发费用；开发支出余额为零，研发投入全额费用化。"
        if y == 2025 and metric == "other_receivables":
            note = "其他应收款2,042.4百万元加应收股利77.3百万元。"
        fact(fid, metric, label, val, "CNY_million", p, "FY", dd, d, ["S-FIL-001"], sfield, notes=note)

for y, val in {2024: 9_968, 2025: 10_600}.items():
    fact(f"F-FY{y}-OTHERINC", "other_income", "其他收益", val, "CNY_million", f"FY{y}", "FY",
         f"{y}-12-31", DISC[y], ["S-FIL-001"], "other_income",
         notes="以政府补助与增值税返还为主；2025年占归母净利润14.7%，2024年19.6%。")
for y, val in {2023: 4_029, 2024: 5_752, 2025: 7_693}.items():
    fact(f"F-FY{y}-NONREC", "non_recurring", "非经常性损益", val, "CNY_million", f"FY{y}", "FY",
         f"{y}-12-31", DISC[y], ["S-FIL-001", "S-FIN-002"], "non_recurring",
         notes="归母净利润减扣非归母净利润；2025年占归母10.7%。")
fact("F-FY2025-CL", "contract_liabilities", "合同负债", 49_233, "CNY_million", "FY2025", "POINT",
     "2025-12-31", "2026-03-10", ["S-FIL-001"], "contract_liabilities", notes="2024年末278.34亿元。")
fact("F-FY2025-NOTESPAY", "notes_payable", "应付票据", 103_277, "CNY_million", "FY2025", "POINT",
     "2025-12-31", "2026-03-10", ["S-FIL-001"], "notes_payable", notes="2024年末673.56亿元。")
fact("F-FY2025-RD-RATIO", "rd_ratio", "研发费用占营业收入比例", 0.0523, "ratio", "FY2025", "FY",
     "2025-12-31", "2026-03-10", ["S-FIL-001"], "rd_ratio",
     status="calculated", calc={"formula": "rd_expense / revenue", "input_fact_ids": ["F-FY2025-RD", "F-FY2025-REV"]},
     notes="2024年5.14%、2023年4.58%；研发全部费用化，资本化率0%。")
fact("F-FY2025-MATSHARE", "material_cost_share", "直接材料占营业成本比重", 0.7179, "ratio",
     "FY2025", "FY", "2025-12-31", "2026-03-10", ["S-FIL-001"], "material_cost_share",
     notes="主营业务口径；2024年76.48%。")
fact("F-2025-POWER-VOL", "battery_sales_volume", "动力电池系统销量", 540, "GWh", "FY2025", "FY",
     "2025-12-31", "2026-03-10", ["S-FIL-001"], "sales_volume", notes="锂电池销量661GWh减储能121GWh；动力电池系统收入3,165.06亿元。", category="operating")
fact("F-2025-ESS-VOL", "battery_sales_volume", "储能电池系统销量", 121, "GWh", "FY2025", "FY",
     "2025-12-31", "2026-03-10", ["S-FIL-001"], "sales_volume", notes="储能电池系统收入624.40亿元；同比增长29.13%。", category="operating")

# 单位经济（元/Wh）
fact("F-2025-UNIT-REV", "unit_revenue", "单位收入（每Wh）", 0.641, "CNY_per_Wh", "FY2025", "FY",
     "2025-12-31", "2026-03-10", ["S-FIL-001"], "unit_revenue", status="calculated",
     calc={"formula": "revenue / sales_volume", "input_fact_ids": ["F-FY2025-REV", "F-2025-VOLUME"]},
     notes="4,237.02亿元/661GWh；1亿元/GWh=0.1元/Wh。", category="quality")
fact("F-2025-UNIT-GP", "unit_gross_profit", "单位毛利（每Wh）", 0.168, "CNY_per_Wh", "FY2025", "FY",
     "2025-12-31", "2026-03-10", ["S-FIL-001"], "unit_gross_profit", status="calculated",
     calc={"formula": "unit_revenue * gross_margin", "input_fact_ids": ["F-2025-UNIT-REV", "F-FY2025-GM"]},
     notes="毛利率26.27%。", category="quality")
fact("F-2025-UNIT-NP", "unit_net_profit", "单位归母净利（每Wh）", 0.109, "CNY_per_Wh", "FY2025", "FY",
     "2025-12-31", "2026-03-10", ["S-FIL-001"], "unit_net_profit", status="calculated",
     calc={"formula": "net_profit_parent / sales_volume", "input_fact_ids": ["F-FY2025-NPP", "F-2025-VOLUME"]},
     notes="722.01亿元/661GWh。", category="quality")
fact("F-2025-UNIT-MAT", "unit_material_cost", "单位材料成本（每Wh）", 0.335, "CNY_per_Wh", "FY2025", "FY",
     "2025-12-31", "2026-03-10", ["S-FIL-001"], "unit_material_cost", status="calculated",
     calc={"formula": "direct_material / sales_volume", "input_fact_ids": ["F-FY2025-MATSHARE", "F-FY2025-GM", "F-2025-VOLUME"]},
     notes="直接材料2,211.53亿元/661GWh；非材料（人工、制造费用、折旧）约0.131元/Wh。", category="quality")
fact("F-2026Q3R-UNIT-REV", "unit_revenue", "第三季度单位收入（每Wh）", 0.635, "CNY_per_Wh", "2026Q3Q", "Q",
     "2026-09-30", "2026-11-21", ["S-FIL-002", "S-RES-018"], "unit_revenue", status="calculated",
     calc={"formula": "q3_revenue / q3_volume", "input_fact_ids": ["F-2026Q3-SINGLE-REV", "F-2026Q3-VOLUME"]},
     notes="1,652.21亿元/260GWh（销量取下限，单位收入偏高）。", category="quality")
fact("F-2026Q3R-UNIT-NP", "unit_net_profit", "第三季度单位归母净利（每Wh）", 0.082, "CNY_per_Wh", "2026Q3Q", "Q",
     "2026-09-30", "2026-11-21", ["S-FIL-002", "S-RES-018"], "unit_net_profit", status="calculated",
     calc={"formula": "q3_npp / q3_volume", "input_fact_ids": ["F-2026Q3-SINGLE-NPP", "F-2026Q3-VOLUME"]},
     notes="212.46亿元/260GWh（销量取下限，单位净利偏高）；较2025年全年0.109元下降约25%。", category="quality")

# 会计取证件：应计、天数
for y, rev, npp, cfo in [
    (2021, 130_356, 15_931, 42_908), (2022, 328_594, 30_729, 61_209),
    (2023, 400_917, 44_121, 92_826), (2024, 362_013, 50_745, 96_990),
    (2025, 423_702, 72_201, 133_220),
]:
    ratio = round((npp - cfo) / npp, 4)
    fact(f"F-FY{y}-ACCRUAL", "accrual_ratio", "应计利润占归母净利润比例", ratio, "ratio", f"FY{y}", "FY",
         f"{y}-12-31", DISC[y], ["S-FIL-001"], "accrual_ratio", status="calculated",
         calc={"formula": "(npp - cfo)/npp", "input_fact_ids": [f"F-FY{y}-NPP", f"F-FY{y}-CFO"]},
         notes="负值表示经营现金流高于归母净利润。")
    cogs = rev * (1 - {2021: 0.262845, 2022: 0.202496, 2023: 0.229061, 2024: 0.244366, 2025: 0.262706}[y])
    fact(f"F-FY{y}-INVDAYS", "inventory_days", "存货周转天数", round(INV[y] / cogs * 365), "days", f"FY{y}", "FY",
         f"{y}-12-31", DISC[y], ["S-FIL-001"], "inventory_days", status="calculated",
         calc={"formula": "inventory / cogs * 365", "input_fact_ids": [f"F-FY{y}-INV", f"F-FY{y}-REV", f"F-FY{y}-GM"]},
         notes="营业成本按营业收入×(1−毛利率)推算。")
    fact(f"F-FY{y}-ARDAYS", "receivable_days", "应收账款周转天数", round(AR[y] / rev * 365), "days", f"FY{y}", "FY",
         f"{y}-12-31", DISC[y], ["S-FIL-001"], "receivable_days", status="calculated",
         calc={"formula": "accounts_receivable / revenue * 365", "input_fact_ids": [f"F-FY{y}-AR", f"F-FY{y}-REV"]},
         notes="含应收款项融资的销售债权口径见评级报告：周转3.55次。")
    fact(f"F-FY{y}-APDAYS", "payable_days", "应付账款周转天数", round(AP[y] / cogs * 365), "days", f"FY{y}", "FY",
         f"{y}-12-31", DISC[y], ["S-FIL-001"], "payable_days", status="calculated",
         calc={"formula": "accounts_payable / cogs * 365", "input_fact_ids": [f"F-FY{y}-AP", f"F-FY{y}-REV", f"F-FY{y}-GM"]},
         notes="仅应付账款，未含应付票据。")
fact("F-2026Q3-INVDAYS", "inventory_days", "存货周转天数（2026Q3，年化）", 116, "days", "2026Q3", "POINT",
     "2026-09-30", "2026-10-21", ["S-FIL-002"], "inventory_days", status="calculated",
     calc={"formula": "inventory / (9M cogs*4/3) * 365", "input_fact_ids": ["F-2026Q3-INV", "F-2026Q3-COGS"]},
     notes="1,447.70/(3,416.95×4/3)×365。")
fact("F-2026Q3-ARDAYS", "receivable_days", "应收账款周转天数（2026Q3，年化）", 70, "days", "2026Q3", "POINT",
     "2026-09-30", "2026-10-21", ["S-FIL-002"], "receivable_days", status="calculated",
     calc={"formula": "ar / (9M revenue*4/3) * 365", "input_fact_ids": ["F-2026Q3-AR", "F-2026Q3-REV"]},
     notes="1,129.12/(4,421.37×4/3)×365。")
fact("F-2026Q3-APDAYS", "payable_days", "应付账款周转天数（2026Q3，年化）", 145, "days", "2026Q3", "POINT",
     "2026-09-30", "2026-10-21", ["S-FIL-002"], "payable_days", status="calculated",
     calc={"formula": "ap / (9M cogs*4/3) * 365", "input_fact_ids": ["F-2026Q3-AP", "F-2026Q3-COGS"]},
     notes="1,804.42/(3,416.95×4/3)×365；较2025年187天缩短约42天。")

# ---------------------------------------------------------------- 资本配置与激励
fact("F-2025-BUYBACK", "buyback_amount", "2025年回购金额", 4_386, "CNY_million", "FY2025", "POINT",
     "2026-04-30", "2026-04-30", ["S-FIL-013"], "buyback_amount",
     notes="回购15,990,782股（A股0.3628%），成交总金额43.855亿元，均价274.25元，区间231.50-317.63元；用于股权激励或员工持股，不注销。", category="governance")
fact("F-2024-BUYBACK", "buyback_amount", "2024年回购金额", 2_711, "CNY_million", "FY2024", "POINT",
     "2024-12-31", "2025-03-14", ["S-FIL-013"], "buyback_amount",
     notes="2023-10方案在2024年实施：15,991,524股、27.107亿元，均价约169.51元；同样用于激励，不注销。", category="governance")
fact("F-2025-REPOOL", "buyback_shares", "回购专户累计持股", 31_982, "thousand_shares", "2026-06-03", "POINT",
     "2026-06-03", "2026-06-04", ["S-FIL-011"], "buyback_shares",
     notes="2023-10与2025-04两期回购合计31,982,306股；按两次回购均价加权约221.9元。", category="governance")
fact("F-2025-CASH-DIV", "cash_dividend", "2025年度现金分红总额", 36_099, "CNY_million", "FY2025", "FY",
     "2025-12-31", "2026-03-10", ["S-FIL-001"], "cash_dividend",
     notes="2025年度利润分配（含中期）合计361.0亿元，占归母50%；2025年度权益分派每10股派69.57元。", category="governance")
fact("F-2026-INTERIM-DIV", "cash_dividend", "2026年中期现金分红", 6_529, "CNY_million", "2026H1", "H1",
     "2026-06-30", "2026-07-25", ["S-FIL-003"], "cash_dividend",
     notes="每10股派14.11元，按46.2725亿股计约65.29亿元（公司公告按分红股权登记日股本计64.93亿元）。", category="governance")
fact("F-2026-BUYBACK-PLAN", "buyback_plan", "2026年回购方案金额上限", 40_000, "CNY_million", "2026", "POINT",
     "2026-07-25", "2026-07-25", ["S-FIL-012"], "buyback_plan",
     notes="2026-07-24董事会、2026-08-12股东会通过，200-400亿元，价格上限573元/股，用于注销并减少注册资本；期限自股东会通过之日起12个月。", category="governance")
fact("F-2026-BUYBACK-DONE", "buyback_amount", "2026年注销式回购已实施金额", 6_810, "CNY_million", "2026-12-02", "POINT",
     "2026-12-02", "2026-12-02", ["S-FIL-012"], "buyback_amount",
     notes="截至2026-12-02累计回购26,159,295股（A股0.5933%）、68.10亿元，均价260.35元，价格区间202.39-331.61元；计划下限200亿元，完成度约34%（按下限）。", category="governance")
fact("F-2026-BUYBACK-SHARES", "buyback_shares", "2026年注销式回购累计股数", 26_159_295, "shares", "2026-12-02", "POINT",
     "2026-12-02", "2026-12-02", ["S-FIL-012"], "buyback_shares",
     notes="占A股总股本0.5933%。", category="governance")
fact("F-2026-ESOP1", "esop_shares", "2026年第一期员工持股计划过户股数", 3_663_262, "shares", "2026-06-03", "POINT",
     "2026-06-03", "2026-06-04", ["S-FIL-011"], "esop_shares",
     notes="实际缴款4,974人、资金6.47亿元、受让价176.68元/股（原183.64元经2025年度分红调整）；来源回购专户，占公司总股本0.08%；锁定36个月，分三期30%/30%/40%解锁。", category="governance")
fact("F-2026-ESOP2", "esop_shares", "2026年第二期员工持股计划上限", 8_081_586, "shares", "2026-09-30", "POINT",
     "2026-09-30", "2026-09-30", ["S-FIL-011"], "esop_shares",
     notes="5,960人，受让价158.42元/股，资金上限12.80亿元，占总股本0.175%，含预留170万股（21.04%）；2026-11-03向376人授予预留29.8159万股（3.69%）。", category="governance")
fact("F-2026-ESOP1-PRICE", "esop_price", "2026年第一期员工持股受让价", 176.68, "CNY", "2026-06-03", "POINT",
     "2026-06-03", "2026-06-04", ["S-FIL-011"], "esop_price",
     notes="较回购专户加权成本221.9元折价45.2元/股，对应3,663,262股的股东承担差额约1.66亿元（若按2025年回购均价274.25元计约3.57亿元）。", category="governance")
fact("F-2026-ESOP2-PRICE", "esop_price", "2026年第二期员工持股受让价", 158.42, "CNY", "2026-09-30", "POINT",
     "2026-09-30", "2026-09-30", ["S-FIL-011"], "esop_price",
     notes="2026-09-30收盘291.11元，折价约46%；若按上限8,081,586股全部授予，相对该日收盘价的潜在差额约10.7亿元；相对回购专户成本221.9元，差额约5.1亿元。", category="governance")

# ---------------------------------------------------------------- 交叉核验事实
fact("F-INDUSTRY-CN-2026", "industry_installation", "中国动力电池装车量（2026年1-10月）", 675.6, "GWh",
     "2026YTD", "YTD", "2026-10-31", "2026-11-19", ["S-RES-015"], "installation",
     notes="同比+16.9%；宁德时代293.28GWh、份额43.55%（+0.76个百分点），比亚迪127.58GWh、18.94%（−3.44个百分点）。", category="industry")
fact("F-INDUSTRY-CN-2026-CATL", "industry_installation", "宁德时代中国装车量（2026年1-10月）", 293.28, "GWh",
     "2026YTD", "YTD", "2026-10-31", "2026-11-19", ["S-RES-015"], "installation",
     notes="份额43.55%。", category="industry")
fact("F-INDUSTRY-GLOBAL-2025", "industry_usage", "全球动力电池使用量（2025年）", 1_187, "GWh",
     "FY2025", "FY", "2025-12-31", "2026-02-28", ["S-RES-016"], "usage",
     notes="同比+31.7%；宁德时代464.7GWh、份额39.2%（+1.2个百分点）。", category="industry")
fact("F-INDUSTRY-GLOBAL-2026", "industry_usage", "全球动力电池使用量（2026年1-10月）", 1_142.4, "GWh",
     "2026YTD", "YTD", "2026-10-31", "2026-12-16", ["S-RES-016"], "usage",
     notes="同比+21.4%；宁德时代438.7GWh（+23.3%）、份额38.4%；1-8月份额39.4%。", category="industry")
fact("F-ESS-GLOBAL-2026H1", "industry_shipment", "全球储能电芯出货量（2026H1）", 486, "GWh",
     "2026H1", "H1", "2026-06-30", "2026-07-25", ["S-RES-017"], "shipment",
     notes="同比+93%（SMM）；公司储能电芯出货量全球第一、市占率27.1%（鑫椤资讯，S-RES-018口径）。", category="industry")

fact("F-ROIC-5Y", "roic_5y_avg", "五年平均投入资本回报率", 0.14985, "ratio", "FY2021-FY2025", "FY",
     "2025-12-31", "2026-04-30", ["S-FIN-004"], "roic", status="calculated",
     calc={"formula": "mean(FY2021-ROIC..FY2025-ROIC)", "input_fact_ids": ["F-FY2021-ROIC","F-FY2022-ROIC","F-FY2023-ROIC","F-FY2024-ROIC","F-FY2025-ROIC"]},
     notes="2021-2025年ROIC 13.67%/15.15%/14.85%/14.19%/17.07%，简单平均14.99%。")
fact("F-5Y-FCF", "fcf_5y", "五年累计自由现金流", 228_020, "CNY_million", "FY2021-FY2025", "FY",
     "2025-12-31", "2026-04-30", ["S-FIN-004", "S-FIL-001"], "fcf", status="calculated",
     calc={"formula": "sum(cfo - capex) 2021-2025", "input_fact_ids": ["F-FY2021-CFO","F-FY2022-CFO","F-FY2023-CFO","F-FY2024-CFO","F-FY2025-CFO","F-FY2021-CAPEX","F-FY2022-CAPEX","F-FY2023-CAPEX","F-FY2024-CAPEX","F-FY2025-CAPEX"]},
     notes="CFO累计4,271.53亿元减资本开支累计1,991.33亿元；五年自由现金流率13.9%。")
fact("F-5Y-CFONP", "cfo_to_np_5y", "五年累计净现比", 2.00, "ratio", "FY2021-FY2025", "FY",
     "2025-12-31", "2026-04-30", ["S-FIL-001"], "cfo_to_np", status="calculated",
     calc={"formula": "sum(cfo)/sum(npp) 2021-2025", "input_fact_ids": ["F-FY2021-CFO","F-FY2022-CFO","F-FY2023-CFO","F-FY2024-CFO","F-FY2025-CFO","F-FY2021-NPP","F-FY2022-NPP","F-FY2023-NPP","F-FY2024-NPP","F-FY2025-NPP"]},
     notes="CFO累计4,271.53亿元/归母累计2,137.27亿元。")
# ---------------------------------------------------------------- 治理/关系更新
pack["research"]["as_of_date"] = AS_OF
pack["research"]["market_data_as_of"] = MARKET_TS
pack["research"]["financials_through"] = "2026-09-30"
pack["research"]["notes"] = ("A股代码300750.SZ，H股代码03750.HK；总股本46.2725亿股（A股44.0895亿股、H股2.1830亿股）。"
                             "本报告覆盖A股，价格判断以A股口径总市值为主，同时给出H股口径结论；按报价合计市值仅用于整体收购视角。"
                             "2026-12-16为基准日，财务数据截至2026-09-30（三季报）。")

pack["quote"].update({
    "price": A_PRICE,
    "as_of": MARKET_TS,
    "market_cap": round(quote_mcap, 2),
    "total_shares": SHARES,
    "markets": [
        {"label": "A股 300750.SZ", "price": A_PRICE, "currency": "CNY", "fx_to_report": 1.0},
        {"label": "H股 03750.HK", "price": H_PRICE, "currency": "HKD", "fx_to_report": HKD_CNY},
    ],
    "source_ids": ["S-MKT-003"],
})

for s in pack["sources"]:
    if s["id"] in ("S-MKT-001", "S-MKT-002"):
        s.setdefault("notes", "")
# keep old market sources but mark superseded in notes
sources["S-MKT-001"]["notes"] = "2026-12-11收盘行情，已被S-MKT-003（2026-12-16）取代；保留作历史记录。"
sources["S-MKT-002"]["notes"] = "2026-12-11收盘行情，已被S-MKT-003取代；保留作历史记录。"

valuation = pack["valuation"]
valuation["as_of_date"] = AS_OF
valuation["margin_basis"] = ("基准情景已较券商一致预期低约 15%，仍要求 30% 折价，用于覆盖 2027 年消费税升至 4%、整车厂去宁化、"
                             "固态电池技术替代与锂价二次上行四项难以量化的风险。三情景概率按 20%/55%/25% 加权，"
                             "加权权益价值与隐含胜率见第七章。")
for key, p in (("bear", 0.20), ("base", 0.55), ("bull", 0.25)):
    valuation["scenarios"][key]["probability"] = p

model = pack.get("_model", {})
base_yi = model.get("base", {}).get("eq", 15_066_000_000) / 1e8
bear_yi = model.get("bear", {}).get("eq", 8_622_000_000) / 1e8
bull_yi = model.get("bull", {}).get("eq", 20_593_000_000) / 1e8
expected_yi = 0.20 * bear_yi + 0.55 * base_yi + 0.25 * bull_yi
ceiling = base_yi * 0.70
quote_yi = quote_mcap / 1e8
pack["price_assessment"] = {
    "verdict": "attractive",
    "reason": (
        f"基准情景权益价值约 {base_yi:,.0f} 亿元，三情景概率加权 {expected_yi:,.0f} 亿元。"
        f"A 股口径总市值 {mcap_a/1e8:,.0f} 亿元（206.16 元 × 46.27 亿股），较基准折价 {(1-mcap_a/1e8/base_yi)*100:.0f}%，"
        f"低于按 30% 安全边际计算的最高观察市值 {ceiling:,.0f} 亿元约 {abs(1-mcap_a/1e8/ceiling)*100:.0f}%，具备吸引力；"
        f"H 股口径总市值 {mcap_h/1e8:,.0f} 亿元（297.60 港元 × 46.27 亿股，按 0.8569 折人民币），较基准折价 {(1-mcap_h/1e8/base_yi)*100:.0f}%，"
        f"高于同一门槛 {(mcap_h/1e8/ceiling-1)*100:.0f}%，不满足安全边际。按报价合计 {quote_yi:,.0f} 亿元仅用于整体收购视角，"
        f"对应概率加权期望回报 {(expected_yi/quote_yi-1)*100:.0f}%。两地是同一份现金流的两套定价，H 股比 A 股贵 24%，A 股这一边更便宜。"
        f"市场定价已低于“悲观 20% + 基准 80%”的组合价值 {0.2*bear_yi+0.8*base_yi:,.0f} 亿元，等价于把悲观情景概率定价到约 89%（基准:乐观维持 55:25），"
        "而研究判断为 20%；主要反方风险是 2027 年消费税升至 4% 后无法向客户传导、Q3 单季毛利率已降至 20.69% 的锂价挤压延续，以及整车厂自研导致份额加速流失。"
    ),
}
pack["insider_coverage"]["end_date"] = AS_OF
pack["insider_coverage"]["notes"] = ("逐笔核对公告链至2026-12-16；控制层与董监高在观察期内未发现主动增持或主动减持，仅有股份捐赠与股权激励小额增加。"
                                     "2026-12-11新增一笔控股股东无偿捐赠计划（150万股）；2026-12-02后无新增增减持公告。")

pack["_model"]["probability_weighted"] = {"value_yi": round(expected_yi, 1), "weights": {"bear": 0.20, "base": 0.55, "bull": 0.25}}
pack["_model"]["implied_bear_probability"] = 0.8877
pack["_model"]["as_of"] = AS_OF

orders = {s["id"]: s.get("type") for s in pack["sources"]}
pack["facts"] = list(facts.values())
_pmap = {"2026Q3": "9M2026", "2025Q3": "9M2025", "2026H1": "H12026", "2026Q3Q": "Q32026"}
_prio = {"FY": 1, "H1": 2, "Q": 2.5, "YTD": 3, "POINT": 3.5, "TTM": 0}
for f in pack["facts"]:
    if f["period_type"] in ("YTD", "H1", "Q") and f.get("period") in _pmap:
        f["period"] = _pmap[f["period"]]
pack["facts"].sort(key=lambda f: (str(f.get("data_date") or ""), _prio.get(f.get("period_type"), 0), f.get("period") or ""))
out = HERE / "facts.json"
out.write_text(json.dumps(pack, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("facts", len(pack["facts"]), "sources", len(pack["sources"]))
print("mcap A/H/Q", round(mcap_a / 1e8, 1), round(mcap_h / 1e8, 1), round(quote_mcap / 1e8, 1))
print("expected", round(expected_yi, 1), "ceiling", round(ceiling, 1))
print("written", out)