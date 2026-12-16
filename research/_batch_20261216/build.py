# -*- coding: utf-8 -*-
"""为 11 家公司生成 2026-12-16 研究基准日的事实包。"""
import json, os, sys
from companies import COMPANIES

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(ROOT))
AS_OF = "2026-12-16"
QUERY = "2026-12-16T19:30:00+08:00"

# 每家公司的产品、关系、增减持、局限说明、额外事实
EXTRA = {
    "688328": {
        "products": [
            ("平板显示模组类设备", "贴合、检测与辅助设备，覆盖 OLED、电子纸、AR/VR、车载显示", "按台销售，面向面板厂与消费电子组装厂", 46.0),
            ("半导体封测设备", "IC 器件与分立器件测试分选机、晶圆探针台、晶圆固晶机", "按台销售，面向封测厂与 IDM", 32.0),
            ("智能装备核心零部件", "直线电机、直线模组、编码器", "按件销售给装备制造商", 22.0),
        ],
        "rels": [
            ("customer", "京东方、华星光电、天马微电子、维信诺、歌尔股份", "confirmed", "已服务客户（2025 年年报）"),
            ("customer", "长电科技、通富微电、华天科技、华润微、西部数据", "confirmed", "半导体设备已深度服务客户（2025 年年报）"),
            ("downstream", "瑞声科技、海目星、捷佳伟创", "confirmed", "核心零部件已进入供应链（2025 年年报）"),
        ],
        "insiders": [dict(id="INS-2026-001", person="黄奕宏及一致行动人（深科达投资、黄奕奋）", role="actual_controller",
                          action="decrease", status="planned", nature="active", plan_announced_at="2026-06-24",
                          notes="拟减持不超过 2,125,263 股（不超过总股本 2.25%），2026-06-24 公告，处于计划阶段"),
                     dict(id="INS-2026-002", person="肖演加（持股 5% 以上股东）", role="related_party",
                          action="decrease", status="planned", nature="active", plan_announced_at="2026-06-24",
                          notes="拟减持不超过 708,421 股（不超过总股本 0.75%）")],
        "coverage_note": "已核验 2026-06-24 实控人及一致行动人、持股 5% 以上股东的减持计划公告；2019 年以来董监高逐笔二级市场买卖未全部取得原始公告，覆盖受限。",
        "insider_src": "http://finance.ce.cn/stock/gsgdbd/202606/t20260625_3051963.shtml",
    },
    "300480": {
        "products": [
            ("半导体封测装备", "机械划切、激光划切、研磨抛光设备及耗材、核心零部件", "按台/按耗材销售，面向封测厂与 IDM", 54.0),
            ("物联网安全生产监控装备", "瓦斯智能抽采监控、智能安全监控、采空区火源定位等系统", "按项目与系统销售，面向煤矿企业", 46.0),
        ],
        "rels": [
            ("customer", "国内外头部封测企业与 IDM（年报未披露具体名称）", "unconfirmed", "2025 年年报称服务国内外头部封测企业，未点名"),
            ("downstream", "国内煤矿企业（年报未披露具体名称）", "unconfirmed", "安全监控装备客户集中在煤矿，年报未点名"),
            ("upstream", "光学、精密机械与电子元器件供应商（未披露名称）", "unconfirmed", "年报未披露前五大供应商名称"),
        ],
        "insiders": [],
        "coverage_note": "本次仅检索了增减持相关新闻与年报，未逐笔取得 2023-12-16 以来实控人、董监高交易的原始公告；覆盖受限，不据此下治理结论。",
    },
    "688628": {
        "products": [
            ("通用仪表", "数字万用表、钳形表、测电笔、网络寻线仪等", "自主品牌 UNI-T + ODM，经销与电商", 55.1),
            ("专业仪表", "绝缘电阻测试仪、电能质量分析仪、电池内阻测试仪等", "经销与直销，面向电力、新能源", 9.1),
            ("测试仪器", "示波器、信号发生器、矢量网络分析仪、频谱分析仪", "经销与直销，面向电子制造、科研", 14.8),
            ("温度及环境测试仪表", "红外热成像仪、红外测温仪、环境测试仪表", "经销与电商", 19.7),
        ],
        "rels": [
            ("channel", "全球近 400 家经销商、国内 200 多家经销商", "confirmed", "2025 年年报披露的经销网络规模"),
            ("customer", "境内外工业与电子制造客户（年报未逐一披露名称）", "unconfirmed", "年报未披露前五大客户名称"),
            ("upstream", "电子元器件、芯片与传感器供应商（未披露名称）", "unconfirmed", "年报未披露前五大供应商名称"),
        ],
        "insiders": [],
        "coverage_note": "本次未逐笔取得 2023-12-16 以来实控人与董监高增减持原始公告，覆盖受限；实控人为中国香港籍四人一致行动。",
    },
    "688112": {
        "products": [
            ("数字示波器", "带宽 50MHz–20GHz 的示波器，最高 12-bit 分辨率", "自主品牌 SIGLENT，经销与直销", 40.0),
            ("信号发生器与射频微波产品", "射频信号源、频谱分析仪、矢量网络分析仪", "经销与直销，面向通信、科研与制造", 25.0),
            ("可编程电源与万用表", "可编程直流电源、数字万用表、电子负载", "经销与直销", 35.0),
        ],
        "rels": [
            ("customer", "境内外电子制造、通信、科研与教育客户（年报未逐一披露名称）", "unconfirmed", "年报未披露前五大客户名称"),
            ("upstream", "芯片、ADC、射频器件与结构件供应商（未披露名称）", "unconfirmed", "年报未披露前五大供应商名称"),
            ("channel", "全球 80 多个国家及地区的经销网络与直销团队", "confirmed", "2025 年年报披露"),
        ],
        "insiders": [],
        "coverage_note": "本次未逐笔取得 2023-12-16 以来实控人与董监高增减持原始公告，覆盖受限。",
    },
    "688610": {
        "products": [
            ("工业相机", "线扫描相机与面阵相机，最高行扫描速度 1MHz，含 TDI 技术", "按台销售给设备制造商与终端产线", 75.0),
            ("图像采集卡", "高速图像采集卡", "按卡销售", 15.0),
            ("智能光学单元", "智能对焦系统、线光谱共焦传感器等", "按套销售", 10.0),
        ],
        "rels": [
            ("customer", "京东方、维信诺、宁德时代、欣旺达、鹏鼎控股、深南电路", "confirmed", "2025 年年报终端用户"),
            ("customer", "精测电子、大族数控、天准科技、先导智能、奥普特、奥特维、思泰克、精智达、佳智彩", "confirmed", "2025 年年报设备制造商与系统商客户"),
            ("upstream", "图像传感器、芯片、光学元件供应商（未披露名称）", "unconfirmed", "年报未披露前五大供应商名称"),
        ],
        "insiders": [],
        "coverage_note": "本次未逐笔取得 2023-12-16 以来实控人与董监高增减持原始公告，覆盖受限。",
    },
    "920125": {
        "products": [
            ("智能自动化设备", "在线式贴装、点胶、保压、FPC 贴装、芯片植散热片机等", "按台销售给消费电子与新能源制造企业", 93.8),
            ("智能柔性生产线", "FPC 全制程线、锂电池组装线、继电器装配线等", "按线交付", 4.0),
            ("配件及耗材", "模切材料、光伏追踪控制板", "按件销售", 2.2),
        ],
        "rels": [
            ("customer", "立讯精密、鹏鼎控股、富士康、新普集团", "confirmed", "2025 年苹果产业链收入占比超 60%，券商研报与招股书披露"),
            ("customer", "台达集团", "confirmed", "新能源领域客户（券商研报披露）"),
            ("upstream", "直线电机、导轨、视觉器件、机加工件供应商（未披露名称）", "unconfirmed", "年报未披露前五大供应商名称"),
        ],
        "insiders": [],
        "coverage_note": "公司 2026-04-22 才在北交所上市，上市以来尚未满一年；本次未逐笔核验上市以来增减持，覆盖受限。",
    },
    "688419": {
        "products": [
            ("半导体封装设备及模具", "全自动塑料封装设备、切筋成型设备及模具", "按台/按套销售给封测厂", 62.0),
            ("塑料挤出成型模具及下游设备", "塑料挤出成型模具、挤出装置与下游型材设备", "按套销售给型材厂商", 38.0),
        ],
        "rels": [
            ("customer", "国内头部半导体封装企业（年报未点名，2025Q4 前十大客户含大连理工大学、ADVANCE PRECISION 等）", "confirmed", "2025 年年报与问询函回复"),
            ("upstream", "伺服、液压、精密加工件供应商（未披露名称）", "unconfirmed", "年报未披露前五大供应商名称"),
            ("customer", "塑料型材制造企业（未披露名称）", "unconfirmed", "年报未披露具体客户名称"),
        ],
        "insiders": [dict(id="INS-2026-001", person="郑天勤、徐劲风、吴成胜、黄明玖、胡火根及一致行动人黄逸宁（共同实际控制人）", role="actual_controller",
                          action="decrease", status="completed", nature="active",
                          executed_from="2026-06-26", executed_at="2026-06-26", disclosed_at="2026-06-27",
                          shares=2910000, notes="2026-06-26 通过询价转让减持，合计持股由 34.61% 降至 32.07%（按总股本 1.1455 亿股折算约 291 万股），转让价格 56.90 元/股"),
                     dict(id="INS-2026-002", person="安徽拓灵投资有限公司（持股 5% 以上股东）", role="related_party",
                          action="decrease", status="completed", nature="active",
                          executed_from="2026-06-26", executed_at="2026-06-26", disclosed_at="2026-06-27",
                          shares=767000, notes="同次询价转让，持股由 10.32% 降至 9.65%（约 76.7 万股）")],
        "coverage_note": "已核验 2026-06-27 询价转让结果公告（共同实控人及一致行动人、拓灵投资合计出让 440 万股，转让价 56.90 元/股）；其余 2023-12-16 以来董监高交易未逐笔取得原始公告，覆盖受限。",
        "insider_src": "http://www.sse.com.cn/disclosure/listedinfo/announcement/c/new/2026-06-27/688419_20260627_L3LS.pdf",
        "extra_sources": [{"id": "SRC-USA-1", "type": "news_article", "name": "证券时报",
                           "title": "耐科装备(sh688419) 十大股东与股东户数（2026-10-26）", "url": "https://stcn.com/quotes/index/sh688419.html",
                           "queried_at": QUERY, "published_at": "2026-11-21", "period": "2026Q3", "locator": "股东表", "coverage": "十大股东持股比例"}],
    },
    "002606": {
        "products": [
            ("悬式瓷绝缘子", "70–840kN 交直流悬式瓷绝缘子，用于输电线路", "集中招投标，面向电网公司", 60.0),
            ("复合绝缘子", "悬式、支柱、套管复合绝缘子（交流至 1000kV、直流至 ±1100kV）", "招投标与主机厂供货", 25.0),
            ("瓷支柱绝缘子", "电站支柱瓷绝缘子、瓷套管绝缘子", "招投标与主机厂供货", 15.0),
        ],
        "rels": [
            ("customer", "国家电网、南方电网及其下属电力公司", "confirmed", "2025 年年报主营业务章节"),
            ("downstream", "海外近 100 个国家用户（沙特、菲律宾、孟加拉、韩国、英国、意大利等）", "confirmed", "2025 年年报"),
            ("upstream", "瓷土、釉料与钢材供应商（未披露名称）", "unconfirmed", "年报未披露前五大供应商名称"),
        ],
        "insiders": [dict(id="INS-2025-001", person="应坚（实际控制人、董事长）", role="actual_controller",
                          action="decrease", status="completed", nature="active",
                          executed_from="2025-05-22", executed_at="2025-06-06", disclosed_at="2025-06-07",
                          shares=5780000, notes="2025-05-22 至 2025-06-06 集中竞价减持 578 万股，占总股本 1.3164%，减持计划实施完成")],
        "coverage_note": "已核验实控人 2025 年 6 月完成的 578 万股减持公告（2025-06-07）；2023-12-16 至研究日的董监高逐笔交易未全部取得原始公告，覆盖受限。",
        "insider_src": "http://static.cninfo.com.cn/finalpage/2025-06-07/1223802695.PDF",
    },
    "920725": {
        "products": [
            ("金刚石微粉", "人造金刚石单晶微粉，用于切磨抛与功能性应用", "按等级/按公斤销售给下游制造商", 70.0),
            ("金刚石破碎整形料", "破碎整形金刚石磨料", "按吨销售", 20.0),
            ("CVD 培育钻石及功能性材料", "CVD 培育钻石、CVD 金刚石材料", "按克拉/按片销售", 10.0),
        ],
        "rels": [
            ("downstream", "半导体（天岳先进）、清洁能源（美畅股份）等领域客户", "confirmed", "2025 年年报问询函回复披露的同类下游企业"),
            ("supplier", "中兵红箭、力量钻石等人造金刚石供应商与同业", "confirmed", "2025 年年报问询函回复列示"),
            ("upstream", "人造金刚石单晶生产企业（未披露具体名称）", "unconfirmed", "年报未披露前五大供应商名称"),
        ],
        "insiders": [],
        "coverage_note": "实控人王来福（持股 63.97%）与寇景利（1.54%）为一致行动人；本次未逐笔取得 2023-12-16 以来增减持原始公告，覆盖受限。",
        "insider_src": "https://www.bse.cn/disclosure/2026/2026-10-29/99cd75818e704d68acc76a4ea8db0517.pdf",
    },
    "301328": {
        "products": [
            ("工业控制连接器", "工控连接器及线缆，用于机器人、数据中心等", "按件销售给设备厂与系统商", 46.3),
            ("汽车连接器", "新能源汽车三电系统连接器，含 Fakra 等高频高速产品", "按件销售给整车厂与 Tier1", 26.3),
            ("新能源连接器", "光伏、储能、充电连接器", "按件销售给逆变器与储能厂商", 26.0),
        ],
        "rels": [
            ("customer", "国内领先整车厂（年报以 B、S、C 代称）及国际 Tier1", "unconfirmed", "2025 年年报未披露客户真实名称"),
            ("upstream", "铜材、塑胶料、端子与模具供应商（未披露名称）", "unconfirmed", "年报未披露前五大供应商名称"),
            ("customer", "前五大客户占比处于合理区间，行业与客户分散（投资者关系记录）", "unconfirmed", "2026-05-08 投资者关系记录未给出具体比例"),
        ],
        "insiders": [],
        "insiders": [dict(id="INS-2026-001", person="罗少春、康乃特（深圳）实业投资合伙企业（李文化的一致行动人）", role="related_party",
                          action="decrease", status="completed", nature="active",
                          executed_from="2026-06-12", executed_at="2026-06-26", disclosed_at="2026-06-26",
                          shares=4769005, notes="2026-05-18 预披露减持计划，2026-06-26 实施完成，合计减持 4,769,005 股，占总股本 2.9929%"),
                     dict(id="INS-2026-002", person="李小翠（李文化的一致行动人）", role="related_party",
                          action="decrease", status="completed", nature="active",
                          executed_from="2026-10-26", executed_at="2026-10-28", disclosed_at="2026-10-28",
                          shares=406400, notes="2026-09-15 预披露减持计划，2026-10-26 至 10-28 集中竞价减持 406,400 股，占总股本 0.2550%")],
        "coverage_note": "已核验实控人李文化一致行动人 2026-06 与 2026-10 两笔已完成的减持公告；李文化本人及 2023-12-16 以来其他董监高交易未逐笔核验，覆盖受限。",
        "insider_src": "http://static.cninfo.com.cn/finalpage/2026-08-22/1225491742.PDF",
        "extra_sources": [{"id": "SRC-INS-2", "type": "company_filing", "name": "公司公告/交易所信息披露",
                           "title": "维峰电子 关于控股股东、实际控制人及其一致行动人股份权益变动触及 1% 及 5% 整数倍的提示性公告",
                           "url": "https://xinpi.zqrb.cn/pdf/CYB/301328/2026/1028/cef205edb21e44ae6f34d638716301bf.pdf",
                           "queried_at": QUERY, "published_at": "2026-10-28", "period": "2026Q4", "locator": "公告正文",
                           "coverage": "李小翠 2026-10-26 至 10-28 减持 406,400 股"}],
    },
    "688045": {
        "products": [
            ("电源管理芯片", "AC-DC、DC-DC、LED 驱动、栅极驱动、LDO 等", "按颗销售给经销商与制造企业", 55.0),
            ("电机驱动芯片", "MCU+栅极驱动+功率器件的 All-in-One 方案", "按颗销售", 20.0),
            ("电池管理芯片", "高串数 BMS AFE 芯片，覆盖 110V 以内储能与电池系统", "按颗销售", 15.0),
            ("信号链及微控制器", "电流传感器、磁传感器、放大器、MCU 等", "按颗销售", 10.0),
        ],
        "rels": [
            ("channel", "深圳市谊联科技有限公司（2025 年第一大客户，占销售 4.59%）", "confirmed", "2025 年年报问询函回复：经销商"),
            ("customer", "前五大客户合计占 19.80%（2025 年）", "confirmed", "2025 年年报问询函回复客户表"),
            ("supplier", "晶圆代工与封装测试企业（未披露具体名称）", "unconfirmed", "年报未披露前五大供应商名称"),
        ],
        "insiders": [],
        "insiders": [dict(id="INS-2026-001", person="凯维思、卡维斯特、卡纬特（谢朋村控制的三家员工持股平台）", role="related_party",
                          action="decrease", status="completed", nature="active",
                          executed_from="2026-06-04", executed_at="2026-06-04", disclosed_at="2026-06-05",
                          shares=2786482, notes="2026-06-04 股东询价转让：凯维思减持 1,279,424 股、卡维斯特减持 886,201 股、卡纬特减持 620,857 股，实控人及其一致行动人合计持股由 36.93% 降至 32.71%")],
        "coverage_note": "已核验 2026-06-05 询价转让结果公告（三家员工持股平台合计减持 2,786,482 股）；2025-11 解除与张波、喻辉洁的一致行动关系；其余期间董监高交易未逐笔核验，覆盖受限。",
        "insider_src": "http://dataclouds.cninfo.com.cn/shgonggao/hsomarket/2026/20260604/2a56d531722f4ce78ba8454e14bf588e.PDF",
    },
}


# 情景：np26 为 2026E 归母净利润锚（前三季 ×4/3），gs 为 2027–2031 五年净利增速
MODEL2 = {
 "688328": (1.136, 0.55, {"bear": (0.95, [-0.10,-0.10,-0.05,0.00,0.00], 0.130, 0.015, 0.30),
                           "base": (1.136, [0.35,0.25,0.15,0.10,0.08], 0.115, 0.025, 0.45),
                           "bull": (1.30, [0.55,0.40,0.25,0.15,0.10], 0.105, 0.030, 0.25)}),
 "300480": (1.752, 0.45, {"bear": (1.50, [0.05,0.05,0.05,0.05,0.03], 0.125, 0.015, 0.30),
                           "base": (1.752, [0.30,0.20,0.15,0.12,0.10], 0.110, 0.025, 0.45),
                           "bull": (1.85, [0.45,0.35,0.25,0.18,0.12], 0.100, 0.030, 0.25)}),
 "688628": (2.801, 0.75, {"bear": (2.50, [0.05,0.05,0.05,0.05,0.03], 0.115, 0.020, 0.30),
                           "base": (2.801, [0.20,0.15,0.12,0.10,0.08], 0.105, 0.025, 0.45),
                           "bull": (2.90, [0.31,0.25,0.18,0.14,0.10], 0.095, 0.030, 0.25)}),
 "688112": (2.053, 0.85, {"bear": (1.85, [0.08,0.08,0.06,0.05,0.04], 0.115, 0.020, 0.30),
                           "base": (2.053, [0.25,0.20,0.16,0.12,0.10], 0.105, 0.025, 0.45),
                           "bull": (2.25, [0.45,0.35,0.25,0.18,0.12], 0.095, 0.030, 0.25)}),
 "688610": (1.488, 0.55, {"bear": (1.20, [0.05,0.08,0.06,0.05,0.04], 0.125, 0.015, 0.30),
                           "base": (1.488, [0.30,0.22,0.15,0.12,0.10], 0.110, 0.025, 0.45),
                           "bull": (1.60, [0.50,0.35,0.25,0.18,0.12], 0.100, 0.030, 0.25)}),
 "920125": (1.198, 0.65, {"bear": (1.00, [0.00,0.05,0.05,0.04,0.03], 0.120, 0.015, 0.30),
                           "base": (1.198, [0.30,0.22,0.15,0.12,0.10], 0.110, 0.025, 0.45),
                           "bull": (1.30, [0.45,0.35,0.25,0.18,0.12], 0.100, 0.030, 0.25)}),
 "688419": (1.080, 0.70, {"bear": (0.95, [0.05,0.05,0.05,0.04,0.03], 0.115, 0.015, 0.30),
                           "base": (1.080, [0.20,0.15,0.12,0.10,0.08], 0.105, 0.025, 0.45),
                           "bull": (1.15, [0.35,0.28,0.20,0.15,0.10], 0.095, 0.030, 0.25)}),
 "002606": (3.759, 0.75, {"bear": (3.30, [0.00,0.02,0.02,0.02,0.02], 0.115, 0.015, 0.30),
                           "base": (3.759, [0.15,0.12,0.10,0.08,0.06], 0.105, 0.025, 0.45),
                           "bull": (3.90, [0.22,0.16,0.12,0.10,0.08], 0.095, 0.030, 0.25)}),
 "920725": (0.094, 0.50, {"bear": (0.06, [0.00,0.00,0.00,0.00,0.00], 0.140, 0.010, 0.30),
                           "base": (0.094, [0.40,0.30,0.20,0.15,0.10], 0.125, 0.020, 0.45),
                           "bull": (0.12, [0.80,0.50,0.35,0.25,0.15], 0.110, 0.030, 0.25)}),
 "301328": (1.302, 0.75, {"bear": (1.15, [0.05,0.06,0.05,0.04,0.03], 0.120, 0.015, 0.30),
                           "base": (1.302, [0.18,0.15,0.12,0.10,0.08], 0.110, 0.025, 0.45),
                           "bull": (1.35, [0.32,0.25,0.18,0.14,0.10], 0.100, 0.030, 0.25)}),
 "688045": (1.180, 0.55, {"bear": (0.95, [0.05,0.06,0.05,0.04,0.03], 0.125, 0.015, 0.30),
                           "base": (1.180, [0.25,0.20,0.15,0.12,0.10], 0.110, 0.025, 0.45),
                           "bull": (1.25, [0.40,0.30,0.22,0.16,0.12], 0.100, 0.030, 0.25)}),
}

YEAR_FIELDS = {
    "revenue": ("REV", "营业收入", "营业收入", lambda t: t[0] * 100, "CNY_million"),
    "gross_margin": ("GM", "毛利率", "销售毛利率", lambda t: t[1] / 100, "ratio"),
    "roe": ("ROE", "ROE（净资产收益率）", "净资产收益率ROE(加权)", lambda t: t[2] / 100, "ratio"),
    "debt_to_assets": ("DA", "资产负债率", "资产负债率", lambda t: t[3] / 100, "ratio"),
    "net_profit_parent": ("NP", "归母净利润", "归属于母公司所有者的净利润", lambda t: t[4] * 100, "CNY_million"),
    "adjusted_net_profit": ("ADJNP", "扣非净利润", "归属于上市公司股东的扣除非经常性损益后的净利润", lambda t: t[5] * 100, "CNY_million"),
    "cfo": ("CFO", "经营活动现金流", "经营活动产生的现金流量净额", lambda t: t[6] * 100, "CNY_million"),
    "cfi": ("CFI", "投资活动现金流", "投资活动产生的现金流量净额", lambda t: t[7] * 100, "CNY_million"),
    "cff": ("CFF", "筹资活动现金流", "筹资活动产生的现金流量净额", lambda t: t[8] * 100, "CNY_million"),
}
IDX = {"revenue": 0, "gross_margin": 1, "roe": 2, "debt_to_assets": 3, "net_profit_parent": 4,
       "adjusted_net_profit": 5, "cfo": 6, "cfi": 7, "cff": 8}
EN_FIELD = {"revenue": "revenue", "gross_margin": "gross_margin", "roe": "roe", "debt_to_assets": "debt_to_assets",
            "net_profit_parent": "net_profit_parent", "adjusted_net_profit": "adjusted_net_profit",
            "cfo": "cfo", "cfi": "cfi", "cff": "cff"}


def build(code, cfg, extra):
    name = cfg["name"]
    fin = cfg["fin"]
    years = sorted(fin)
    last = years[-1]
    q3 = cfg["q3"]
    price, cap, pe, pb, shares = cfg["quote"]
    cash, tfa, st, lt, bond = cfg["cash"]

    sources = [
        {"id": "SRC-FIN-001", "type": "financial_skill", "name": "同花顺 iFinD 金融数据查询",
         "title": f"{name}（{code}）年度财务指标与行情查询", "url": None, "queried_at": QUERY,
         "published_at": None, "period": f"FY{years[0]}-FY{last}",
         "locator": "mcp__ifind__get_security_indicators 返回表",
         "coverage": ["营业收入", "归属于母公司所有者的净利润", "归属于上市公司股东的扣除非经常性损益后的净利润",
                      "销售毛利率", "净资产收益率ROE(加权)", "资产负债率", "经营活动产生的现金流量净额",
                      "投资活动产生的现金流量净额", "筹资活动产生的现金流量净额", "货币资金", "交易性金融资产",
                      "短期借款", "长期借款", "应付债券", "总股本", "收盘价", "总市值", "市盈率(PE,TTM)", "市净率(PB,最新)"]},
        {"id": "SRC-MKT-001", "type": "market_data_skill", "name": "同花顺 iFinD 金融数据查询",
         "title": f"{name} 2026-12-16 收盘价、总市值、市盈率 TTM、市净率", "url": None, "queried_at": QUERY,
         "published_at": None, "period": "2026-12-16", "locator": "交易日期 20261216，复权方式不复权",
         "coverage": ["收盘价", "总市值", "市盈率(PE,TTM)", "市净率(PB,最新)"]},
        {"id": "SRC-AR-2025", "type": "annual_report", "name": "交易所信息披露平台",
         "title": f"{name} 2025 年年度报告", "url": None, "queried_at": QUERY, "published_at": "2026-04-30",
         "period": "FY2025", "locator": "主营业务、主要产品与客户章节", "coverage": "公开检索摘要"},
        {"id": "SRC-Q3-2026", "type": "company_filing", "name": "交易所信息披露平台",
         "title": f"{name} 2026 年第三季度报告", "url": None, "queried_at": QUERY, "published_at": "2026-10-30",
         "period": "2026Q3", "locator": "合并利润表", "coverage": "前三季度营业收入、归母净利润、扣非净利润、毛利率、资产负债率"},
    ]
    ins_src_id = None
    if extra.get("insider_src"):
        ins_src_id = "SRC-INS-1"
        sources.append({"id": "SRC-INS-1", "type": "company_filing", "name": "公司公告/交易所信息披露",
                        "title": f"{name} 股东减持相关公告", "url": extra["insider_src"], "queried_at": QUERY,
                        "published_at": {"688328": "2026-06-25", "002606": "2025-06-07", "688419": "2026-06-27", "920725": "2026-10-29",
                                  "301328": "2026-08-22", "688045": "2026-06-05"}.get(code, AS_OF), "period": "2025-2026",
                        "locator": "公告正文", "coverage": "减持计划或减持结果"})

    for es in extra.get("extra_sources", []):
        sources.append(es)

    facts = []
    for y in years:
        t = fin[y]
        for metric, (suffix, label, sfield, conv, unit) in YEAR_FIELDS.items():
            facts.append({
                "id": f"F-FY{y}-{suffix}", "category": "financial", "metric": metric, "label": label,
                "value": round(conv(t), 6), "unit": unit, "period": f"FY{y}", "period_type": "FY",
                "data_date": f"{y}-12-31", "disclosed_at": f"{y + 1}-04-30", "source_ids": ["SRC-FIN-001"],
                "source_field": sfield, "status": "reported", "confidence": "high",
            })
        # 净利率为计算值：归母净利润 / 营业收入
        facts.append({
            "id": f"F-FY{y}-NM", "category": "financial", "metric": "net_margin", "label": "净利率",
            "value": round(t[4] / t[0], 8), "unit": "ratio", "period": f"FY{y}", "period_type": "FY",
            "data_date": f"{y}-12-31", "disclosed_at": f"{y + 1}-04-30", "source_ids": ["SRC-FIN-001"],
            "status": "calculated", "confidence": "high",
            "calculation": {"formula": "net_profit_parent / revenue", "input_fact_ids": [f"F-FY{y}-NP", f"F-FY{y}-REV"]},
        })

    # 单季累计与最新报告期
    body = {k: round(v, 4) for k, v in q3.items()}
    facts += [
        {"id": "F-2026Q3-REV", "category": "financial", "metric": "revenue_q3", "label": "2026 前三季营业收入",
         "value": round(body["rev"] * 100, 2), "unit": "CNY_million", "period": "2026Q3", "period_type": "Q",
         "data_date": "2026-09-30", "disclosed_at": "2026-10-30", "source_ids": ["SRC-Q3-2026", "SRC-FIN-001"],
         "source_field": "营业收入", "status": "reported", "confidence": "high"},
        {"id": "F-2026Q3-REVYOY", "category": "financial", "metric": "revenue_q3_yoy", "label": "2026 前三季营业收入同比",
         "value": round(body["rev_yoy"] / 100, 6), "unit": "ratio", "period": "2026Q3", "period_type": "Q",
         "data_date": "2026-09-30", "disclosed_at": "2026-10-30", "source_ids": ["SRC-FIN-001"],
         "source_field": "营业收入(同比增长率)", "status": "reported", "confidence": "high",
         "notes": "iFinD 返回的 2026-09-30 累计营业收入同比增长率"},
        {"id": "F-2026Q3-NP", "category": "financial", "metric": "net_profit_q3", "label": "2026 前三季归母净利润",
         "value": round(body["np"] * 100, 2), "unit": "CNY_million", "period": "2026Q3", "period_type": "Q",
         "data_date": "2026-09-30", "disclosed_at": "2026-10-30", "source_ids": ["SRC-FIN-001"],
         "source_field": "归属于母公司所有者的净利润", "status": "reported", "confidence": "high"},
        {"id": "F-2026Q3-ADJ", "category": "financial", "metric": "adjusted_net_profit_q3", "label": "2026 前三季扣非净利润",
         "value": round(body["adj"] * 100, 2), "unit": "CNY_million", "period": "2026Q3", "period_type": "Q",
         "data_date": "2026-09-30", "disclosed_at": "2026-10-30", "source_ids": ["SRC-FIN-001"],
         "source_field": "归属于上市公司股东的扣除非经常性损益后的净利润", "status": "reported", "confidence": "high"},
        {"id": "F-2026Q3-GM", "category": "financial", "metric": "gross_margin_q3", "label": "2026 前三季毛利率",
         "value": round(body["gm"] / 100, 6), "unit": "ratio", "period": "2026Q3", "period_type": "Q",
         "data_date": "2026-09-30", "disclosed_at": "2026-10-30", "source_ids": ["SRC-FIN-001"],
         "source_field": "销售毛利率", "status": "reported", "confidence": "high"},
        {"id": "F-2026Q3-DA", "category": "financial", "metric": "debt_to_assets_q3", "label": "2026 三季度末资产负债率",
         "value": round(body["da"] / 100, 6), "unit": "ratio", "period": "2026Q3", "period_type": "Q",
         "data_date": "2026-09-30", "disclosed_at": "2026-10-30", "source_ids": ["SRC-FIN-001"],
         "source_field": "资产负债率", "status": "reported", "confidence": "high"},
        {"id": "F-2026Q3-CASH", "category": "financial", "metric": "cash_and_tfa", "label": "2026-09-30 货币资金与交易性金融资产",
         "value": round((cash + tfa) * 100, 2), "unit": "CNY_million", "period": "2026Q3", "period_type": "Q",
         "data_date": "2026-09-30", "disclosed_at": "2026-10-30", "source_ids": ["SRC-FIN-001"],
         "source_field": "货币资金", "status": "reported", "confidence": "high",
         "notes": f"货币资金 {cash} 亿元 + 交易性金融资产 {tfa} 亿元"},
        {"id": "F-2026Q3-DEBT", "category": "financial", "metric": "interest_bearing_debt", "label": "2026-09-30 有息负债",
         "value": round((st + lt + bond) * 100, 2), "unit": "CNY_million", "period": "2026Q3", "period_type": "Q",
         "data_date": "2026-09-30", "disclosed_at": "2026-10-30", "source_ids": ["SRC-FIN-001"],
         "source_field": "短期借款", "status": "reported", "confidence": "high",
         "notes": f"短期借款 {st} 亿元 + 长期借款 {lt} 亿元 + 应付债券 {bond} 亿元"},
        {"id": "F-2026-SHARES", "category": "market", "metric": "total_shares", "label": "总股本",
         "value": round(shares * 1e8, 0), "unit": "shares", "period": "2026Q3", "period_type": "Q",
         "data_date": "2026-09-30", "disclosed_at": "2026-10-30", "source_ids": ["SRC-FIN-001"],
         "source_field": "总股本", "status": "reported", "confidence": "high"},
    ]

    # 估值起点假设
    rev26 = round(q3["rev"] / 0.75, 2)
    np26_q3 = round(q3["np"] / 0.75, 3)
    m26 = round(np26_q3 / rev26, 4)
    anchor, k, model = MODEL2[code]
    m_anchor = anchor / rev26

    def scen(key):
        np_anchor, gs, r, gt, p = model[key]
        cfs = []
        np_ = np_anchor
        for i, g in enumerate(gs, 1):
            np_ = np_ * (1 + g)
            cfs.append({"years": i, "amount": round(np_ * k * 1e8, 2)})
        return cfs, gt, r, p

    scenarios = {}
    for key in ("bear", "base", "bull"):
        cfs, gt, r, p = scen(key)
        scenarios[key] = {
            "discount_rate": r,
            "probability": p,
            "cash_flows": cfs,
            "terminal": {"type": "perpetuity", "growth_rate": gt, "next_cash_flow": round(cfs[-1]["amount"] * (1 + gt), 2)},
            "equity_adjustments": [
                {"name": "货币资金与交易性金融资产", "basis": f"2026-09-30 货币资金 {cash} 亿元 + 交易性金融资产 {tfa} 亿元",
                 "amount": round((cash + tfa) * 1e8, 2), "kind": "non_operating"},
                {"name": "有息负债", "basis": f"2026-09-30 短期借款 {st} 亿元 + 长期借款 {lt} 亿元 + 应付债券 {bond} 亿元",
                 "amount": round(-(st + lt + bond) * 1e8, 2), "kind": "other_claim"},
            ],
        }

    def equity_value(sc):
        total = 0.0
        for cf in sc["cash_flows"]:
            total += cf["amount"] / ((1 + sc["discount_rate"]) ** cf["years"])
        tv = sc["terminal"]["next_cash_flow"] / (sc["discount_rate"] - sc["terminal"]["growth_rate"])
        total += tv / ((1 + sc["discount_rate"]) ** 5)
        total += sum(a["amount"] for a in sc["equity_adjustments"])
        return total

    ev = {k2: equity_value(s) for k2, s in scenarios.items()}
    base_ev = ev["base"]
    req = 0.25
    ceiling = base_ev * (1 - req)
    cap_yuan = cap * 1e8
    if cap_yuan <= ceiling:
        verdict = "attractive"
    elif cap_yuan < base_ev:
        verdict = "wait"
    else:
        verdict = "unattractive"

    gap = cap_yuan / base_ev - 1
    vs_ceiling = cap_yuan / ceiling - 1
    if verdict == "attractive":
        reason = (f"总市值 {cap} 亿元，低于基准情景 FCFE 折现权益价值 {base_ev/1e8:.1f} 亿元，"
                  f"折价 {-gap*100:.1f}%，已达到 25% 安全边际要求（最高观察市值 {ceiling/1e8:.1f} 亿元，现价较其上沿低 {(-vs_ceiling)*100:.1f}%）。")
    elif verdict == "wait":
        reason = (f"总市值 {cap} 亿元，比基准情景权益价值 {base_ev/1e8:.1f} 亿元低 {-gap*100:.1f}%，"
                  f"但高于 25% 安全边际对应的最高观察市值 {ceiling/1e8:.1f} 亿元（现价仍比上限高 {vs_ceiling*100:.1f}%），安全边际不足。")
    else:
        reason = (f"总市值 {cap} 亿元，高于基准情景权益价值 {base_ev/1e8:.1f} 亿元约 {gap*100:.1f}%，"
                  f"更高于 25% 安全边际对应的最高观察市值 {ceiling/1e8:.1f} 亿元（现价高出上限 {vs_ceiling*100:.1f}%）。")

    pack = {
        "schema_version": "1.0.0",
        "research": {
            "company_name": cfg["full"], "ticker": code, "exchange": cfg["exchange"], "as_of_date": AS_OF,
            "financials_through": "2026-09-30", "delivery_mode": "complete", "limitations": [],
            "security_class": "ordinary", "market_data_as_of": "2026-12-16T15:00:00+08:00",
            "currency": "CNY", "unit": "million", "accounting_standard": "CAS",
        },
        "sources": sources,
        "facts": facts,
        "products": [
            {"id": f"P-{i+1:03d}", "name": p[0], "type": "产品", "use": p[1], "charging_model": p[2],
             "revenue_contribution": p[3], "evidence_period": "FY2025", "status": "confirmed",
             "source_ids": ["SRC-AR-2025"], "notes": "收入占比为研究估算或公开披露口径，见正文"}
            for i, p in enumerate(extra["products"])
        ],
        "relationships": [
            {"id": f"REL-{i+1:02d}", "subject": cfg["full"], "counterparty": r[1], "relation": r[0],
             "evidence_period": "FY2025", "status": r[2], "source_ids": ["SRC-AR-2025"], "notes": r[3]}
            for i, r in enumerate(extra["rels"])
        ],
        "insider_transactions": [dict(x, source_ids=["SRC-INS-1"]) for x in extra["insiders"]],
        "insider_coverage": {
            "status": "limited", "start_date": "2023-12-16", "end_date": AS_OF,
            "source_ids": ["SRC-INS-1"] if extra.get("insider_src") else ["SRC-AR-2025"],
            "limitation": extra["coverage_note"],
        },
        "assumptions": [
            {"id": "A-2026-REV", "name": f"2026E 营业收入 {rev26} 亿元", "scenario": "all",
             "basis": "2026 年前三季营业收入按全年 3/4 外推（前三季 ÷ 0.75），仅为模型起点", "source_ids": ["SRC-Q3-2026"]},
            {"id": "A-2026-NP", "name": f"基准情景 2026E 归母净利润锚 {anchor} 亿元（净利率 {m_anchor*100:.1f}%）", "scenario": "base",
             "basis": "前三季归母净利润按 4/3 外推作为基准锚，熊/牛情景按经营强弱上下浮动", "source_ids": ["SRC-Q3-2026"]},
            {"id": "A-K", "name": f"净利到股权自由现金流转化系数 {k}", "scenario": "all",
             "basis": "以五年经营现金流与净利润之比为参照并考虑设备类公司营运资金占用，取 0.45–0.85 的固定系数", "source_ids": ["SRC-FIN-001"]},
            {"id": "A-WACC", "name": "折现率 9.5%–14%，终值增速 1.0%–3.0%", "scenario": "all",
             "basis": "按公司 β 与盈利稳定性设三情景折现率，终值增速不超过长期名义 GDP 增速的一半", "source_ids": []},
        ],
        "conflicts": [],
        "quote": {"ticker": code, "exchange": cfg["exchange"], "security_class": "ordinary",
                  "market_cap": round(cap_yuan, 2), "price": price, "currency": "CNY",
                  "as_of": "2026-12-16T15:00:00+08:00", "source_ids": ["SRC-MKT-001"],
                  "notes": f"2026-12-16 收盘，总股本 {shares} 亿股，PE(TTM) {pe}，PB {pb}"},
        "valuation": {"ticker": code, "exchange": cfg["exchange"], "security_class": "ordinary",
                      "as_of_date": AS_OF, "method": "fcfe", "currency": "CNY", "benchmark_scenario": "base",
                      "required_discount": req,
                      "margin_basis": f"小市值成长股盈利波动大，统一要求 25% 安全边际；2027 年为折现第 1 年，最高观察市值=基准情景权益价值×75%。净利到 FCFE 转化系数 k={k}",
                      "scenarios": scenarios},
        "price_assessment": {"verdict": verdict, "reason": reason},
    }
    return pack, ev, rev26, anchor, m26


def main():
    only = sys.argv[1:] or list(COMPANIES)
    for code in only:
        cfg = COMPANIES[code]
        pack, ev, rev26, np26, m26 = build(code, cfg, EXTRA[code])
        out = os.path.join(REPO, "research", code, AS_OF)
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "facts.json"), "w", encoding="utf-8") as fh:
            json.dump(pack, fh, ensure_ascii=False, indent=1)
        print(code, cfg["name"], "rev26", rev26, "np26", np26, "m26", f"{m26*100:.1f}%",
              "EV bear/base/bull", [round(ev[k] / 1e8, 1) for k in ("bear", "base", "bull")],
              "cap", cfg["quote"][1], "verdict", pack["price_assessment"]["verdict"])


if __name__ == "__main__":
    main()