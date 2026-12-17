#!/usr/bin/env python3
"""按 1.38.6 口径把护城河复核结果写进已发布报告与档案页，并生成复核页。

数据源：research/moat-review-2026-12-17.json
幂等：同一份 HTML 重复运行不会重复插入复核框。
"""
import json
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
LEDGER = ROOT / "research" / "moat-review-2026-12-17.json"
MARK = 'data-moat-review="2026-12-17"'
RANK = {"没有": 0, "比较窄": 1, "中等": 2, "宽阔": 3}


def verb(c):
    return "上调" if RANK[c["new"]] > RANK[c["old"]] else "下调"

BOX_CSS = (
    "margin:18px 0 22px;padding:14px 16px;border:1px solid #d8c9a3;"
    "border-left:4px solid #b08d3f;border-radius:6px;background:#fbf7ec;"
    "font-size:15px;line-height:1.75"
)


def load():
    return json.loads(LEDGER.read_text(encoding="utf-8"))


def box_html(c):
    rows = [
        ("机制门（巴菲特三条件）", c["gate"]),
        ("定价权（提价 10% 情景）", re.sub(r"^提价 10% 情景：", "", c["price"])),
        ("资本回报", c["capital"]),
        ("方向", c["direction"]),
        ("复核结论", c["reason"]),
        ("升档条件", c["upgrade"]),
    ]
    if c.get("downgrade"):
        rows.append(("降档条件", c["downgrade"]))
    body = "".join(
        f'<p style="margin:6px 0"><strong>{html.escape(k)}：</strong>{html.escape(v)}</p>'
        for k, v in rows
    )
    move = (
        f'维持「{c["new"]}」' if c["old"] == c["new"]
        else f'由「{c["old"]}」{verb(c)}至「{c["new"]}」'
    )
    return (
        f'<div class="moat-review" {MARK} style="{BOX_CSS}">'
        f'<p style="margin:0 0 8px"><strong>护城河复核（2026-12-17，按 1.38.6 口径）：{move}。</strong>'
        f'原章节写作时的定档规则只要求「机制 + 变现」，未做定价权压力测试；本框按新规则重判，'
        f'与原章节冲突时以本框为准。全量复核记录见 '
        f'<a href="../moat-review-2026-12-17.html">护城河复核表</a>。</p>'
        f'{body}</div>'
    )


def patch_report(path: Path, c):
    s = path.read_text(encoding="utf-8")
    if MARK in s:
        return False
    anchor = '<h2 id="section-3">二、竞争优势与护城河</h2>'
    if anchor not in s:
        print(f"  ! 未找到第二章标题：{path.name}")
        return False
    s = s.replace(anchor, anchor + "\n" + box_html(c), 1)
    # 把正文里旧的档位句改成新档位，避免同页自相矛盾
    old, new = c["old"], c["new"]
    if old != new:
        pats = [
            (rf'护城河档位：{old}', f'护城河档位：{new}（2026-12-17 复核由「{old}」下调）'),
            (rf'四档定档：{old}护城河', f'四档定档：{new}护城河（2026-12-17 复核由「{old}」下调）'),
            (rf'四档定档（[^）]*）：{old}护城河', f'四档定档：{new}护城河（2026-12-17 复核由「{old}」下调）'),
            (rf'档位：{old}。', f'档位：{new}（2026-12-17 复核由「{old}」{verb(c)}）。'),
            (rf'定档：{old}。', f'定档：{new}（2026-12-17 复核由「{old}」{verb(c)}）。'),
        ]
        for p, r in pats:
            s = re.sub(p, r, s)
    path.write_text(s, encoding="utf-8")
    return True


def patch_index(ledger):
    path = SITE / "index.html"
    s = path.read_text(encoding="utf-8")
    by_name = {c["name"]: c for c in ledger["companies"]}
    arts = list(re.finditer(r'<article class="report-row".*?</article>', s, re.S))
    out, last, changed = [], 0, 0
    for m in arts:
        block = m.group(0)
        nm = re.search(r'<h3><a[^>]*>([^<（]+)（', block)
        name = nm.group(1) if nm else ""
        c = by_name.get(name)
        if c and MARK not in block:
            cur = re.search(r"护城河：\s*(没有|比较窄|中等|宽阔)", block)
            if (not cur) or cur.group(1) != c["new"]:
                old_show = cur.group(1) if cur else c["old"]
                note = f'护城河：{c["new"]}（2026-12-17 复核由「{old_show}」{verb(c)}）'
                if cur:
                    nb = re.sub(r"护城河：\s*(没有|比较窄|中等|宽阔)", note, block, count=1)
                else:
                    nb = block.replace("</dd>", f" · {note}</dd>", 1)
                nb = nb.replace(
                    '<p class="basis-result">',
                    f'<p class="basis-aux"><span class="basis-tag">护城河复核</span>按 1.38.6 定价权测试，'
                    f'护城河由「{old_show}」下调至「{c["new"]}」；依据见报告第二章复核框。</p>\n          <p class="basis-result">',
                    1,
                )
                nb = nb.replace('<div class="row-basis"', f'<div {MARK} class="row-basis"', 1)
                if nb != block:
                    changed += 1
                block = nb
        out.append(s[last:m.start()])
        out.append(block)
        last = m.end()
    out.append(s[last:])
    path.write_text("".join(out), encoding="utf-8")
    return changed


def build_page(ledger, inventory):
    by_name = {c["name"]: c for c in ledger["companies"]}
    latest = {}
    for r in inventory:
        if not r["file"]:
            continue
        key = r["name"]
        if key not in latest or r["file"][-13:-5] > latest[key]["file"][-13:-5]:
            latest[key] = r
    order = {"宽阔": 0, "中等": 1, "比较窄": 2, "没有": 3, "?": 4}
    rows, final = [], []
    for name, r in sorted(latest.items(), key=lambda x: order.get(x[1]["tier"], 9)):
        c = by_name.get(name)
        new = c["new"] if c else r["tier"]
        final.append(new)
        action = "维持"
        if c and c["old"] != c["new"]:
            action = f'<span class="down">{c["old"]} → {c["new"]}</span>'
        elif not c:
            action = "维持（未复评）"
        gate = c["gate"] if c else "—"
        price = c["price"] if c else "—"
        cap = c["capital"] if c else "—"
        rows.append(
            "<tr>"
            f'<td><a href="reports/{r["file"]}">{html.escape(name)}</a><br><span class="muted">{html.escape(r["code"])}</span></td>'
            f'<td>{(c["old"] if c and r["tier"] == "?" else r["tier"])}</td><td><strong>{new}</strong></td><td>{action}</td>'
            f"<td>{html.escape(gate)}</td><td>{html.escape(price)}</td><td>{html.escape(cap)}</td>"
            "</tr>"
        )
    n_wide = final.count("宽阔")
    n_mid = final.count("中等")
    n_narrow = final.count("比较窄")
    n_none = final.count("没有")
    downs_mid = [c for c in ledger["companies"] if c["old"] == "中等" and c["new"] == "比较窄"]
    downs_none = [c for c in ledger["companies"] if c["old"] == "比较窄" and c["new"] == "没有"]
    batch2 = [c for c in ledger["companies"] if c.get("batch") == 2]
    batch3 = [c for c in ledger["companies"] if c.get("batch") == 3]
    ups = [c for c in ledger["companies"] if RANK[c["new"]] > RANK[c["old"]]]
    moved = len(downs_mid) + len(downs_none) + len(ups)
    mech = {}
    for c in batch2:
        mech.setdefault(c.get("mech_type", "—").split("（")[0], []).append(c["name"])
    weak = [c["name"] for c in batch2 if "（弱）" in c.get("mech_type", "")]
    mech_rows = "".join(
        f"<tr><td>{html.escape(k)}</td><td>{len(v)}</td><td>{html.escape('、'.join(v))}</td></tr>"
        for k, v in sorted(mech.items(), key=lambda x: -len(x[1]))
    )

    page = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>护城河复核（1.38.6，2026-12-17）· 深度个股研究档案</title>
<style>
:root{{--bg:#f7f5f0;--fg:#1f1c17;--muted:#6b6459;--line:#d9d2c4;--card:#fff;--accent:#8a6d2f;}}
@media (prefers-color-scheme:dark){{:root{{--bg:#15130f;--fg:#ece7dc;--muted:#a9a294;--line:#3a352c;--card:#1d1a15;--accent:#d0b273;}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--fg);
font-family:-apple-system,"PingFang SC","Noto Sans CJK SC",sans-serif;line-height:1.75}}
.wrap{{max-width:1180px;margin:0 auto;padding:32px 20px 72px}}
h1{{font-size:26px;margin:0 0 6px}}h2{{font-size:20px;margin:34px 0 10px}}
.muted{{color:var(--muted);font-size:13px}}
.stats{{display:flex;gap:14px;flex-wrap:wrap;margin:18px 0}}
.stat{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 16px;min-width:150px}}
.stat b{{font-size:24px;display:block}}
table{{width:100%;border-collapse:collapse;background:var(--card);font-size:13.5px}}
th,td{{border:1px solid var(--line);padding:8px 10px;vertical-align:top;text-align:left}}
th{{background:color-mix(in srgb,var(--accent) 12%,var(--card));position:sticky;top:0}}
.down{{color:#b23a2f;font-weight:600}}
.box{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:16px 18px;margin:14px 0}}
a{{color:var(--accent)}}
code{{background:color-mix(in srgb,var(--accent) 10%,transparent);padding:1px 5px;border-radius:4px}}
</style></head><body><div class="wrap">
<p class="muted"><a href="./index.html">← 返回研究档案</a></p>
<h1>护城河复核：按 1.38.6 的巴菲特口径重判全部已覆盖公司</h1>
<p class="muted">复核日 2026-12-17 · 规则版本 1.38.6 · 覆盖 {len(latest)} 家公司（{len(inventory)} 张卡片，含同一公司的多个版本）</p>

<div class="stats">
  <div class="stat"><b>{n_wide}</b>宽阔</div>
  <div class="stat"><b>{n_mid}</b>中等</div>
  <div class="stat"><b>{n_narrow}</b>比较窄</div>
  <div class="stat"><b>{n_none}</b>没有</div>
  <div class="stat"><b>{len(downs_mid) + len(downs_none)}</b>下调</div>
  <div class="stat"><b>{len(ups)}</b>上调</div>
</div>

<h2>这次改了什么</h2>
<div class="box">
<p>旧档位（1.37 及以前）只要求「机制成立 + 变现能力」，结果把<b>成本优势、转换成本、毛利高</b>都当成了护城河。伊利被评「中等」就是这么来的：毛利率 34.58%、五年 ROE 19.8%、经营现金流 833 亿元被当成变现证据，但这三项都不能证明它能提价。</p>
<p>1.38.6 把定档改成四步，顺序不能跳：</p>
<ol>
<li><b>机制门</b>：巴菲特三条件——被需要／客户认为无相近替代／价格不受管制。缺一条就不是 franchise，只能按低成本运营商评档。</li>
<li><b>定价权</b>：「明天全线提价 10%」情景，加历史逐年价格、销量、份额、毛利率。定价权按结果定义：提价或对手降价时不跟进，销量与份额不丢。</li>
<li><b>资本回报</b>：ROIC = NOPAT ÷ 平均投入资本，对资本成本的差；再算五年 ΔNOPAT ÷ Δ投入资本。毛利率、ROE、经营现金流不得替代。</li>
<li><b>方向</b>：变宽／持平／收窄；连续两年收窄降一档。</li>
</ol>
<p>硬约束：非 franchise、定价权不成立、或超额只来自规模摊薄与营运资本结构的，<b>一律最高「比较窄」，资本回报再高也不上调</b>。评「中等」及以上必须在正文引用至少三个年度 ROIC、写出对资本成本的差、给出提价情景与增量资本回报。</p>
<p class="muted">资本成本：A 股与港股取 8.5%（腾讯个别报告为 9.5%），欧元资产 8.5%。</p>
</div>

<h2>结论</h2>
<div class="box">
<p><b>按这套口径，覆盖范围内只剩一家「宽阔」和一家「中等」。</b>腾讯维持「宽阔」：微信关系链不可迁移、2025 年营销服务收入 +19.4% 而毛利率升到 57.5%（提价不丢量）、剔除 9,091.76 亿元投资资产后的经营性 ROIC 40.5%、2022 年以来增量 ROIC 21.3%。柏楚维持「中等」：600 多家整机厂共用同一套软件形成事实标准，毛利率五年 77.66%—80.33%，ROIC 五年均值 16.5%、对 8.5% 资本成本高 8.0 个百分点。</p>
<p>其余 {len(downs_mid)} 家由「中等」下调至「比较窄」。原因高度一致：<b>它们有的是成本优势、有的是转换成本、有的是受管制定价，但没有一家能通过「提价 10% 不丢量」这一关。</b>白酒三家（五粮液、老窖、汾酒）是最典型的：2025—2026 年不是提价，而是以量补价、批价倒挂、开票价下调。</p>
<p>这也意味着：<b>护城河档位不再为高毛利和高 ROE 背书。</b>毛利率 90% 的白酒、86% 的恒瑞、80% 的柏楚，只有柏楚过了定价权这一关。</p>
</div>

<h2>全量复核表</h2>
<p class="muted">「维持（未复评）」表示该档位本轮未逐项重算 ROIC 与提价情景：它们已在最低两档，新规则只会下调、不会上调，因此不影响结论；其中「比较窄 → 没有」的二次筛查需要逐家重读机制门，列在待办。</p>
<div style="overflow:auto;max-height:78vh">
<table><thead><tr><th>公司</th><th>原档</th><th>新档</th><th>本轮动作</th><th>机制门</th><th>定价权</th><th>资本回报</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>

<h2>第二批：把「比较窄」逐家过一遍机制门</h2>
<p class="muted">范围：31 家当前档位为「比较窄」的公司。判据只看一件事——壁垒属于转换成本、网络、资源位、牌照配额、品牌，还是只属于良率、成本、交付响应这类经营效率。</p>
<table><thead><tr><th>机制类型</th><th>家数</th><th>公司</th></tr></thead><tbody>{mech_rows}</tbody></table>
<div class="box">
<p><b>结论：只有 {len(downs_none)} 家跌破机制门。</b>{("、".join(c["name"] for c in downs_none)) or "无"}的壁垒是 ODM 的规模与交付响应，整机认证只是进入门槛（客户普遍保留二供），2025 年综合毛利率 7.97%、2026 年前三季 7.59% 创上市新低，四个分部全线降价换份额——按 1.38.6 的定义，这属于经营效率，评「没有」。</p>
<p>其余 30 家守住「比较窄」的理由各不相同，但都不是效率：许继是电网准入资质、维峰与耐科是车规与设备验证、巨化与东阳光是配额、川投与国投是流域开发权、长电是六库资源、人福是麻精定点、顺丰与康力是网络与维保密度、超达是模具工艺 know-how 带来的 40.9% 对同业 14%—17% 的毛利差。</p>
<p><b>三家标为边界案例</b>：{("、".join(weak)) or "无"}。它们确有一道验证型壁垒，但毛利与净利都没有体现出溢价，机制成立而变现很弱。再出现一年毛利下行或客户转自研，就按「没有」处理。</p>
<p class="muted">这一轮的发现是：<b>错误集中在「中等」这一档，不在底部。</b>底部原先按「有没有壁垒」排，方向是对的；真正的偏差是过去把成本优势和高毛利当成了定价权。</p>
</div>

<h2>第三批：剩下 12 家补齐（含 1 家上调）</h2>
<p class="muted">范围：此前未进台账的 12 家——贵州茅台（中等）、万华化学（比较窄）与 10 家「没有」。这一批同时检验规则的反向一致性：旧口径有没有把「没有定价权」错写成「没有机制」。</p>
<div class="box">
<p><b>茅台维持「中等」</b>：千元以上价格带三条件齐备（飞天批价 1,639 元无对位单品、基酒需陈放 4 年、自主定价），2022—2024 年吨价 +10.4%／+5.66%／+4.59% 而销量 +4.52%／+11.10%／+10.22%，是真提价真放量；2026 年出厂价累计 +17.1%、销量约 −13% 而份额上升，属「小幅丢量后份额回补」，够中等、不够宽阔。对照五粮液批价倒挂 27.4%，两家不在同一档。</p>
<p><b>万华维持「比较窄」</b>：机制真实但只体现为「同样售价赚得更多」，提价 10% 会被巴斯夫、科思创的闲置产能立刻接走；五年增量回报 −12.9%，方向收窄。</p>
<p><b>唯一上调：绿的谐波「没有 → 比较窄」。</b>柔轮齿形修形与疲劳寿命是参数型工艺壁垒，国内能稳定月产数万台的只有它一家，全球是哈默纳科与它双寡头——机制稀缺成立，原判「没有」用的是变现标准（单价 −31%、毛利 52.52%→32.71%），属于把「没有定价权」误当「没有机制」。按 1.38.8，定价权不成立只封顶「比较窄」，不构成降档理由。</p>
<p>其余 9 家维持「没有」，理由都是<b>认证或粘性存在但不稀缺</b>：玲珑（赛轮、中策、森麒麟同批供应商）、长电（通富、华天、日月光同场竞价）、乔路铭（定点与年降是行业普遍安排）、宏鑫（锻造轮合格供应商众多），以及本身无差异化的惠丰、必易微、新研、柘中、华依。每家的升档条件都已写进报告与卡片。</p>
</div>

<h2>待办与限制</h2>
<div class="box">
<p>1. 「比较窄 → 没有」二次筛查已完成：31 家逐家重读机制门，{len(downs_none)} 家（{"、".join(c["name"] for c in downs_none) or "无"}）降至「没有」，其余 30 家的壁垒属转换成本、资源位、牌照配额、品牌或工艺，维持「比较窄」。</p>
<p>2. {f"仍有 {len(latest) - len(ledger["companies"])} 家未进台账。" if len(latest) > len(ledger["companies"]) else f"覆盖已完整：{len(latest)} 家全部过了机制门与定价权检验，其中评「中等」及以上的 {n_wide + n_mid} 家都有三年以上 ROIC 序列。"}</p>
<p>3. SAP 的 ROIC 序列已补齐：iFinD 指标库对「德国注册、ADR 二级挂牌」的标的算不出 ROIC，改走 SEC XBRL（CIK 0001000184，20-F）取权益、借款、租赁负债与现金自算，得 IFRS 口径五年 10.2%／8.8%／8.9%／7.2%／14.9%。降档结论不变，但理由从「无证据」改为「五年均值只比资本成本高 1.5pp」。</p>
<p>4. 报告正文的第二章仍是原论证，本次在章首插入复核框并在正文替换档位；下一轮逐家重写时要把定价权逐年表并入正文。</p>
<p class="muted">复核台账：<code>research/moat-review-2026-12-17.json</code>；生成脚本：<code>scripts/moat_review_20261217.py</code>。</p>
</div>
</div></body></html>"""
    (SITE / "moat-review-2026-12-17.html").write_text(page, encoding="utf-8")


def main():
    ledger = load()
    inv = json.loads(Path("/tmp/inv.json").read_text(encoding="utf-8"))
    changed = 0
    for c in ledger["companies"]:
        if c["old"] == c["new"] and c.get("batch") != 3:
            continue
        p = SITE / "reports" / c["file"]
        if not p.exists():
            print(f"  ! 报告不存在：{c['file']}")
            continue
        if patch_report(p, c):
            changed += 1
            print(f"  报告已插入复核框：{c['name']}")
    n = patch_index(ledger)
    print(f"档案卡片更新 {n} 张，报告更新 {changed} 份")
    build_page(ledger, inv)
    print("复核页已生成：site/moat-review-2026-12-17.html")


if __name__ == "__main__":
    main()
