# -*- coding: utf-8 -*-
"""许继电气（000400.SZ）2026-12-17 研究基准日事实包构建。"""
import importlib.util, json, os, sys

BATCH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "_batch_20261216")
sys.path.insert(0, BATCH)
spec = importlib.util.spec_from_file_location("batch_build", os.path.join(BATCH, "build.py"))
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)

b.AS_OF = "2026-12-17"
b.QUERY = "2026-12-17T07:10:00+08:00"

b.COMPANIES = {
    "000400": {
        "name": "许继电气", "full": "许继电气股份有限公司", "exchange": "SZSE",
        "fin": {
            2021: (119.9070, 20.58, 8.04, 42.51, 7.2437, 6.6820, 13.0436, -1.4869, -0.1447),
            2022: (149.1745, 19.04, 7.79, 42.47, 7.5922, 7.1294, 17.3151, -0.9441, -7.8432),
            2023: (170.6090, 18.00, 9.41, 46.61, 10.0538, 8.6907, 27.4816, -5.3937, -8.5854),
            2024: (170.8913, 20.77, 10.08, 50.99, 11.1693, 10.6189, 12.9891, -3.8574, -3.5600),
            2025: (149.9191, 23.36, 9.94, 49.03, 11.6721, 11.2179, 26.7038, -2.5028, -4.5086),
        },
        "q3": dict(rev=100.2990, rev_yoy=6.10, np=6.0077, adj=5.7684, gm=19.5106, da=47.6685),
        "quote": (26.40, 268.8994, 31.03, 2.17, 10.1856),
        "cash": (55.3168, 0.0, 0.0, 2.7530, 0.0),
        "model": dict(k=0.90,
                      bear=(8.50, [0.03, 0.03, 0.03, 0.03, 0.03], 0.115, 0.010, 0.25),
                      base=(9.50, [0.24, 0.18, 0.12, 0.08, 0.06], 0.100, 0.020, 0.50),
                      bull=(10.50, [0.35, 0.25, 0.18, 0.12, 0.10], 0.095, 0.025, 0.25)),
    },
}

b.MODEL2 = {
    "000400": (9.50, 0.90, {"bear": (8.50, [0.03, 0.03, 0.03, 0.03, 0.03], 0.115, 0.010, 0.25),
                             "base": (9.50, [0.24, 0.18, 0.12, 0.08, 0.06], 0.100, 0.020, 0.50),
                             "bull": (10.50, [0.35, 0.25, 0.18, 0.12, 0.10], 0.095, 0.025, 0.25)}),
}

b.EXTRA = {
    "000400": {
        "products": [
            ("智能变配电系统", "变电站自动化、继电保护、配网自动化等变配电成套设备与系统", "国网、南网集中招标，按工程与设备交付", 27.4),
            ("智能电表", "单相 / 三相智能电能表、用电信息采集终端与系统", "国网、南网集中招标，按只计价", 26.3),
            ("智能中压供用电设备", "中压开关柜、环网柜、箱式变电站等配电设备", "集中招标与工业行业项目", 21.0),
            ("新能源及系统集成", "新能源并网设备、储能与系统集成工程", "项目制交付", 9.5),
            ("充换电设备及其它制造服务", "直流充电桩、换电站设备与运维服务", "招标与运营", 9.0),
            ("直流输电系统", "换流阀、直流控制保护系统、直流测量装置", "特高压与柔直工程设备招标", 6.8),
        ],
        "rels": [
            ("customer", "国家电网、南方电网（年度集中招标）", "confirmed",
             "2025 年年报披露前两大客户为电网系统集招；2026 年国网特高压常规前四批及新增一批公司累计中标 26.6 亿元，其中换流阀 23.0 亿元、份额 26.4%（券商依据国网招标结果的统计，2026-11-03）"),
            ("downstream", "新能源发电、轨道交通与工业用户（未点名）", "unconfirmed", "新能源及系统集成、工业智能化业务客户未在年报逐一点名"),
            ("upstream", "电力电子器件、芯片、铜钢材与结构件供应商（未披露名称）", "unconfirmed", "2025 年年报未披露前五大供应商名称"),
        ],
        "insiders": [dict(id="INS-2025-001", person="董事兼常务副总经理谢广才、首席运营官杨锐志等董监高", role="executive",
                          action="decrease", status="planned", nature="active", plan_announced_at="2025-05-13",
                          shares=877094, notes="2025-05-13 预披露减持计划：合计不超过 877,094 股（占总股本 0.1203%），来源为股权激励授予股份，计划实施期为公告后 15 个交易日起三个月内；截至本次研究未取得执行结果公告")],
        "coverage_note": "覆盖期 2023-12-17 至 2026-12-17。已核验：2025-05-13 预披露的董监高减持计划（合计不超过 87.71 万股，占 0.1203%，执行结果公告未取得）；2022-12 控股股东由许继集团无偿划转至中国电气装备（同一控制下国有股权划转，非市场交易）；2026-07 因考核未达标回购注销 2022 年限制性股票 64,010 股。逐笔二级市场买卖未全部取得原始公告，覆盖受限。",
        "insider_src": "http://epaper.zqrb.cn/images/2025-05/13/D56/zqrb20250513D56.pdf",
        "extra_sources": [
            {"id": "SRC-AR-URL", "type": "annual_report", "name": "深圳证券交易所", "title": "许继电气 2025 年年度报告全文",
             "url": "https://disc.static.szse.cn/disc/disk03/finalpage/2026-04-11/3ffe5f89-4106-4c37-889e-63181d32aef6.PDF",
             "queried_at": "2026-12-17T07:10:00+08:00", "published_at": "2026-04-09", "period": "FY2025",
             "locator": "分产品收入、主要客户与关联方章节", "coverage": "分产品营业收入与毛利率、关联方、利润分配"},
            {"id": "SRC-Q3-URL", "type": "company_filing", "name": "深圳证券交易所", "title": "许继电气 2026 年第三季度报告",
             "url": "https://disc.static.szse.cn/download/disc/disk03/finalpage/2026-10-30/8ef6e33e-8ca9-4d12-9aff-946b82eaed65.PDF",
             "queried_at": "2026-12-17T07:10:00+08:00", "published_at": "2026-10-29", "period": "2026Q3",
             "locator": "合并利润表与主要会计数据", "coverage": "前三季营业收入、归母净利润、扣非净利润、毛利率、经营现金流"},
        ],
    },
}

pack, ev, rev26, np26, m26 = b.build("000400", b.COMPANIES["000400"], b.EXTRA["000400"])
out = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "000400", "2026-12-17")
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, "facts.json"), "w", encoding="utf-8") as fh:
    json.dump(pack, fh, ensure_ascii=False, indent=1)
print("rev26", rev26, "np26", np26, "m26", round(m26 * 100, 1), "EV", {k: round(v / 1e8, 1) for k, v in ev.items()},
      "cap", 268.8994, "verdict", pack["price_assessment"]["verdict"])
print(pack["price_assessment"]["reason"])