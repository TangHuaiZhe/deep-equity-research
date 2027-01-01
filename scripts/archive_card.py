#!/usr/bin/env python3
"""把一份研究报告的卡片插入公开档案 site/index.html 顶部。

用法：
    python3 scripts/archive_card.py --index site/index.html --card card.json
    python3 scripts/archive_card.py --index site/index.html --card card.json --dry-run

卡片字段见 references/publish.md。同一 href 已登记时报错退出，不改动文件。
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

from market_utils import market_value

# ---- 金额注入：卡片里的「亿元」只从所链报告的图表取，不在 JSON 里手打 ----
# 中国移动 2026-12-23 一次事故：卡片把「百万→亿」按除以 1000 折算（应除以 100），
# A 股市值写成 2,294.0 亿元，报告里却是 22,940 亿元。数字只要经手写就有第二次机会出错，
# 所以卡片 JSON 允许写 {{mcap}} {{base}} {{bear}} {{bull}} {{weighted}} {{ceiling}}，
# 插入时按报告图表注入；--check 则反过来核对卡片里已经写死的数字。
AMOUNT_TOKENS = {
    "mcap": "当前总市值",
    "base": "基准权益价值",
    "bear": "悲观权益价值",
    "bull": "乐观权益价值",
    "weighted": "概率加权权益价值",
    "ceiling": "最高观察市值",
}
TOKEN_RE = re.compile(r"\{\{\s*([a-z_]+)\s*\}\}")
CARD_AMOUNT_RE = re.compile(r"([\d,]+(?:\.\d+)?)\s*亿元")

VERDICTS = {
    "worth": "值得研究",
    "watch": "观察中",
    "avoid": "不考虑",
    "unrated": "未评级",
}
# 行业分档：卡片写键，首页筛选条写值，顺序即筛选条顺序（硬科技 → 消费 → 周期 → 服务），新键追加在末尾。
# 加新行业要三处同步：本表、site/index.html 里的行业筛选条、tests/test_archive_card.py 的一致性检查。
INDUSTRIES = {
    "semiconductor": "半导体",
    "electronics": "电子与通信",
    "consumer": "消费",
    "auto": "汽车与零部件",
    "manufacturing": "高端制造与自动化",
    "power": "电力与公用事业",
    "materials": "能源与材料",
    "healthcare": "医药与医疗",
    "internet": "互联网与软件",
    "packaging": "包装与轻工",
    "newenergy": "新能源与电池",
    "logistics": "物流与运输",
    "insurance": "金融与保险",
    "construction": "建筑与工程",
}
# 护城河四档：不从卡片另开字段，直接从 facts 里的「护城河：档位」取，避免同一事实写两遍后对不上。
MOATS = {
    "wide": "宽阔",
    "medium": "中等",
    "narrow": "比较窄",
    "none": "没有",
}
MOAT_PATTERN = re.compile(r"护城河[：:]\s*(宽阔|中等|比较窄|没有)")
# 价格一侧的标签只取这几类；治理否决时另在结论行写明，不用价格标签冒充原因
RULE_LABEL = {
    "price-pass": "价格通过",
    "price-gap": "折价不足",
    "price-premium": "价格溢价",
    "no-valuation": "无法估值",
}
ALLOWED_RULES = {
    "worth": {"price-pass"},
    "watch": {"price-gap"},
    "avoid": {"price-premium", "governance", "no-valuation"},
    "unrated": {"price-premium", "governance", "no-valuation"},
}
PRICE_TAGS = {"价格通过", "折价不足", "价格溢价", "无法估值"}
BASIS_FIELDS = ("price", "quality", "governance", "conclusion")
REQUIRED = (
    "href",
    "title",
    "tags",
    "verdict",
    "industry",
    "date_line",
    "facts",
    "judgment",
    "valuation",
)


def parse_moat(text: str) -> str | None:
    """从卡片文字里取护城河档位键，取不到返回 None。"""
    match = MOAT_PATTERN.search(text or "")
    if not match:
        return None
    label = match.group(1)
    for key, value in MOATS.items():
        if value == label:
            return key
    return None


def esc(value) -> str:
    return html.escape(str(value).strip(), quote=True)


def format_amount(value: float) -> str:
    """图表数值 → 卡片展示：千亿以上取整，小额保留两位小数并去掉尾零。"""
    if abs(value) >= 1000:
        return f"{value:,.0f}"
    return f"{value:,.2f}".rstrip("0").rstrip(".")


def load_amounts_text(report_html: str) -> dict[str, str]:
    """从报告 HTML 的「公司市值与内在价值」图表取金额，供卡片 {{token}} 注入。"""
    from site_audit import extract_chart

    chart = extract_chart(report_html) or {}
    amounts = {}
    for token, label in AMOUNT_TOKENS.items():
        value = chart.get(label)
        if value is not None:
            amounts[token] = format_amount(value)
    return amounts


def load_amounts(report_path: Path) -> dict[str, str]:
    return load_amounts_text(report_path.read_text(encoding="utf-8"))


def used_tokens(card: dict) -> set[str]:
    found: set[str] = set()

    def walk(value) -> None:
        if isinstance(value, str):
            found.update(TOKEN_RE.findall(value))
        elif isinstance(value, list):
            for item in value:
                walk(item)
        elif isinstance(value, dict):
            for item in value.values():
                walk(item)

    walk(card)
    return found


def fill_amounts(value, amounts: dict[str, str]):
    """把卡片里的 {{mcap}} 之类换成报告里的实际金额，递归处理列表与字典。"""
    if isinstance(value, str):
        return TOKEN_RE.sub(lambda m: amounts[m.group(1)], value)
    if isinstance(value, list):
        return [fill_amounts(item, amounts) for item in value]
    if isinstance(value, dict):
        return {key: fill_amounts(item, amounts) for key, item in value.items()}
    return value


# 只核对这些「有明确对照物」的标签：卡片里的数必须与所链报告图表同一量级。
# 其他「亿元」是别的事实（分红、净现金、单季利润…），报告未必重复，不能当错。
ANCHOR_CHECKS = {
    "当前总市值": ("总市值", "A 股"),
    "基准权益价值": ("基准权益价值", "基准情景权益价值"),
    "悲观权益价值": ("悲观权益价值",),
    "乐观权益价值": ("乐观权益价值",),
    "概率加权权益价值": ("概率加权权益价值",),
    "最高观察市值": ("最高观察市值",),
}


def check_card_amounts(card: dict, report_html: str) -> list[str]:
    """卡片里手写的「亿元」若挂在这些标签上，必须与报告图表同一量级（容差 5%）。"""
    from site_audit import extract_chart

    chart = extract_chart(report_html) or {}
    problems: list[str] = []
    for field, value in walk_strings(card):
        if TOKEN_RE.search(value):
            continue
        for label, anchors in ANCHOR_CHECKS.items():
            reference = chart.get(label)
            if not reference:
                continue
            for anchor in anchors:
                pattern = re.escape(anchor) + r"([^0-9。；]{0,12})([\d,]+(?:\.\d+)?)\s*亿元"
                for gap, raw in re.findall(pattern, value):
                    if "上限" in gap or "以上" in gap:
                        continue
                    amount = float(raw.replace(",", ""))
                    ratio = amount / reference if reference else 0
                    if 0.95 <= ratio <= 1.05:
                        continue
                    jump = 0.095 <= ratio <= 0.105 or 9.5 <= ratio <= 10.5
                    tag = "[量级] " if jump else "[同量级] "
                    problems.append(
                        tag
                        + f"{field}：「{anchor} {raw} 亿元」与报告图表「{label} {reference:g} 亿元」"
                        f"相差 {ratio:.3g} 倍"
                    )
    return problems


def walk_strings(card: dict):
    """遍历卡片里的所有字符串，带上字段路径，便于报错定位。"""

    def walk(value, path):
        if isinstance(value, str):
            yield path, value
        elif isinstance(value, list):
            for index, item in enumerate(value):
                yield from walk(item, f"{path}[{index}]")
        elif isinstance(value, dict):
            for key, item in value.items():
                yield from walk(item, f"{path}.{key}" if path else key)

    yield from walk(card, "")


def basis_tag(card: dict) -> str:
    rule = card["verdict_rule"]
    return card["basis"].get("price_tag") if rule == "governance" else RULE_LABEL[rule]


def detail_block(card: dict) -> list[str]:
    """折叠区里的完整依据：价格三段、生意质量与治理、历史行情、判断、估值与校验。"""
    rule = card["verdict_rule"]
    basis = card["basis"]
    lines = [
        f'          <div class="row-basis" data-rule="{rule}">',
        f'            <p class="basis-price">{esc(basis["price"])}</p>',
        '            <p class="basis-aux">'
        f'<span class="basis-tag">生意质量</span>{esc(basis["quality"])}'
        f'<span class="basis-tag">治理筛选</span>{esc(basis["governance"])}</p>',
        '          </div>',
        '',
        '          <dl class="row-facts">',
        '            <div>',
        '              <dt>历史行情坐标</dt>',
        f'              <dd>{esc(card["facts"])}</dd>',
        '            </div>',
        '          </dl>',
        '',
        f'          <p class="row-judgment"><strong>判断：</strong>{esc(card["judgment"])}</p>',
        '',
        '          <div class="row-assumption">',
        f'            <p><strong>{esc(card.get("valuation_label") or "估值口径")}：</strong>{esc(card["valuation"])}</p>',
    ]

    scenarios = [s for s in (card.get("scenarios") or []) if str(s).strip()]
    if scenarios:
        lines.append('            <ul class="scenarios">')
        lines.extend(f'              <li>{esc(item)}</li>' for item in scenarios)
        lines.append('            </ul>')

    if card.get("footnote"):
        lines.append(f'            <p class="footnote">{esc(card["footnote"])}</p>')

    lines.append('          </div>')

    if card.get("falsify") or card.get("unverified"):
        lines.append('')
        lines.append('          <div class="row-checks">')
        if card.get("falsify"):
            lines.append(f'            <p><strong>证伪条件（摘）：</strong>{esc(card["falsify"])}</p>')
        if card.get("unverified"):
            lines.append(f'            <p><strong>未核验项（摘）：</strong>{esc(card["unverified"])}</p>')
        lines.append('          </div>')

    if card.get("link_text"):
        lines.append('')
        lines.append(
            f'          <a class="row-link" href="{esc(card["href"])}">'
            f'{esc(card["link_text"])} <span aria-hidden="true">→</span></a>'
        )
    return lines


def tag_span(tag: str) -> str:
    """结论前的标签；没标签时什么都不加，不留空 span。"""
    return f'<span class="basis-tag">{esc(tag)}</span>' if tag else ""


def row_shell(
    attrs: str,
    tags: str,
    href: str,
    title: str,
    meta: str,
    tag: str,
    conclusion: str,
    verdict: str,
    body: list[str],
) -> str:
    """一条清单行的统一骨架：标题、元信息、一行结论 + 折叠起来的完整依据。"""
    lines = [
        f"      <article class=\"report-row\"{attrs}>",
        '        <div class="row-main">',
        f'          <p class="row-tags">{tags}</p>',
        f'          <h3><a href="{href}">{title}</a></h3>',
        f'          <p class="row-meta">{meta}</p>',
        '          <p class="row-summary basis-result">'
        f'{tag_span(tag)}{conclusion}</p>',
        "        </div>",
        '        <div class="row-side">',
        f'          <span class="verdict verdict--{verdict}">{VERDICTS[verdict]}</span>',
        f'          <a class="row-link" href="{href}">报告全文 <span aria-hidden="true">→</span></a>',
        "        </div>",
        '        <details class="row-detail">',
        "          <summary>结论依据与关键数据</summary>",
        *body,
        "        </details>",
        "      </article>",
    ]
    return "\n".join(lines)


def build_card(card: dict) -> str:
    verdict = card["verdict"]
    moat = parse_moat(card["facts"])
    markets = market_value(card.get("title", ""), card.get("tags", ""))
    attrs = (
        f' data-verdict="{verdict}" data-rule="{card["verdict_rule"]}"'
        f' data-industry="{card["industry"]}" data-moat="{moat}"'
        f' data-markets="{markets}"'
    )
    meta = f'护城河 {MOATS[moat]} · {esc(card["date_line"])}'
    return row_shell(
        attrs=attrs,
        tags=esc(card["tags"]),
        href=esc(card["href"]),
        title=esc(card["title"]),
        meta=meta,
        tag=basis_tag(card),
        conclusion=esc(card["basis"]["conclusion"]),
        verdict=verdict,
        body=detail_block(card),
    )


def check_card(card: dict) -> None:
    missing = [key for key in REQUIRED if not str(card.get(key, "")).strip()]
    if missing:
        raise SystemExit(f"卡片缺少字段：{', '.join(missing)}")
    if card["verdict"] not in VERDICTS:
        raise SystemExit(f"verdict 只能是 {', '.join(VERDICTS)}，收到 {card['verdict']!r}")
    if parse_moat(card["facts"]) is None:
        raise SystemExit(
            "facts 须写明护城河档位，形如「护城河：中等（2026-12-13 查询，非实时）」，"
            f"可取值 {'、'.join(MOATS.values())}"
        )
    if card["industry"] not in INDUSTRIES:
        raise SystemExit(
            "industry 只能是 "
            + "、".join(f"{key}（{label}）" for key, label in INDUSTRIES.items())
            + f"，收到 {card['industry']!r}"
        )
    if not re.fullmatch(r"reports/[A-Za-z0-9._-]+\.html", card["href"]):
        raise SystemExit(f"href 必须形如 reports/company-000000-20260101.html，收到 {card['href']!r}")
    date_line = card["date_line"]
    if not re.search(r"\d{4}-\d{2}-\d{2}", date_line):
        raise SystemExit("date_line 须写出研究日，如「研究日 2026-12-13 · 财报截至 …」")

    rule = card.get("verdict_rule")
    if rule not in RULE_LABEL and rule != "governance":
        raise SystemExit(
            f"verdict_rule 只能是 {'、'.join(list(RULE_LABEL) + ['governance'])}，收到 {rule!r}"
        )
    if rule not in ALLOWED_RULES[card["verdict"]]:
        raise SystemExit(
            f"verdict={card['verdict']} 与 verdict_rule={rule} 冲突："
            "值得研究只对应 price-pass，观察中只对应 price-gap，不考虑对应 price-premium／governance／no-valuation"
        )

    basis = card.get("basis")
    if not isinstance(basis, dict):
        raise SystemExit("缺少 basis：须写出 price、quality、governance、conclusion 四条依据")
    missing_basis = [f for f in BASIS_FIELDS if not str(basis.get(f, "")).strip()]
    if missing_basis:
        raise SystemExit(f"basis 缺少字段：{', '.join(missing_basis)}")
    label = VERDICTS[card["verdict"]]
    if label not in basis["conclusion"]:
        raise SystemExit(f"basis.conclusion 必须写出结论标签「{label}」，收到 {basis['conclusion']!r}")
    if rule == "governance" and basis.get("price_tag") not in PRICE_TAGS:
        raise SystemExit("verdict_rule=governance 时须在 basis.price_tag 写出价格一侧的结论：" + "、".join(PRICE_TAGS))
    if rule != "governance" and basis.get("price_tag"):
        raise SystemExit("basis.price_tag 只在 verdict_rule=governance 时填写")
    if "安全边际" not in basis["price"] and rule != "no-valuation":
        raise SystemExit("basis.price 须写出安全边际门槛与最高观察市值，与正文第七章一致")
    if rule == "no-valuation" and "暂无法" not in basis["price"] and "无法估值" not in basis["price"]:
        raise SystemExit("basis.price 在无可折现现金流时须说明无法估值的具体原因")


def refresh_company_list(index_path: Path) -> None:
    """名单页跟着档案走：插卡或替换后重建同目录的 companies.html。"""
    try:
        import company_list
    except ImportError:  # 单独拷走本脚本时不强求
        return
    if company_list.refresh(index_path):
        print("已同步重建 companies.html 公司名单")


def enrich_buffett_attrs(index_text: str, index_path: Path) -> str:
    """给卡片补 data-buffett 分数段属性；分数读报告第七章，缺报告时归「无体检」。"""
    try:
        import company_list
    except ImportError:  # 单独拷走本脚本时不强求
        return index_text
    updated, changed = company_list.enrich_index_text(
        index_text, index_path.parent / "reports"
    )
    if changed:
        print(f"已同步 {changed} 张卡片的巴菲特体检属性")
    return updated


def insert_card(index_text: str, card_html: str, href: str) -> str:
    if f'href="{esc(href)}"' in index_text:
        raise SystemExit(f"档案里已有 {href}，未改动文件；内容有更新请直接改写原卡片")
    if 'id="reports-title"' not in index_text:
        raise SystemExit("index.html 缺少 reports-title 标题，结构可能已变化")
    match = re.search(r"\n(?=[ \t]*<article class=\"report-row\")", index_text)
    if not match:
        raise SystemExit("index.html 里找不到任何报告卡片，无法定位插入点")
    head, tail = index_text[: match.start()], index_text[match.start() :]
    return f"{head}\n{card_html}\n{tail}"


CODE_PATTERN = re.compile(r"reports/[A-Za-z0-9._-]*?-(\d{6}|[0-9A-Za-z]{1,5})-\d{8}\.html$")


def company_code(href: str) -> str | None:
    match = CODE_PATTERN.search(href)
    return match.group(1) if match else None


def cards_for_code(index_text: str, code: str) -> int:
    count = 0
    for match in re.finditer(r'<article class="report-row".*?</article>', index_text, re.S):
        href = re.search(r'href="(reports/[^"]+)"', match.group(0))
        if href and company_code(href.group(1)) == code:
            count += 1
    return count


def replace_company(index_text: str, code: str) -> tuple[str, int]:
    """删掉同一证券代码的旧卡片，返回 (新文本, 删除张数)。"""
    import dedupe_reports

    drop = set()
    for match in re.finditer(r'<article class="report-row".*?</article>', index_text, re.S):
        href = re.search(r'href="(reports/[^"]+)"', match.group(0))
        if href and company_code(href.group(1)) == code:
            drop.add(href.group(1))
    if not drop:
        return index_text, 0
    return dedupe_reports.apply(index_text, drop), len(drop)



def main() -> int:
    parser = argparse.ArgumentParser(description="把研究报告卡片插入公开档案")
    parser.add_argument("--index", default="site/index.html", help="档案页路径")
    parser.add_argument("--card", help="卡片 JSON 路径")
    parser.add_argument("--dry-run", action="store_true", help="只打印卡片，不改文件")
    parser.add_argument(
        "--check",
        action="store_true",
        help="只比对：核对卡片里手写的「亿元」是否与所链报告同一量级，不写文件",
    )
    parser.add_argument(
        "--replace",
        action="store_true",
        help="同一证券代码已有旧卡片时先删掉旧卡片，只保留这一份",
    )
    parser.add_argument(
        "--list-industries",
        action="store_true",
        help="列出卡片 industry 字段可选的分档键与中文名，不写文件",
    )
    parser.add_argument(
        "--list-moats",
        action="store_true",
        help="列出 facts 里护城河档位可选的中文名与筛选键，不写文件",
    )
    args = parser.parse_args()

    if args.list_industries:
        for key, label in INDUSTRIES.items():
            print(f"{key}\t{label}")
        return 0
    if args.list_moats:
        for key, label in MOATS.items():
            print(f"{key}\t{label}")
        return 0
    if not args.card:
        parser.error("缺少 --card（或用 --list-industries、--list-moats 查看可选值）")

    card = json.loads(Path(args.card).read_text(encoding="utf-8"))
    index_path = Path(args.index)
    report_path = index_path.parent / str(card.get("href") or "")

    if args.check:
        if not report_path.is_file():
            raise SystemExit(f"找不到 {report_path}，--check 需要对着一张已发布的报告核对")
        problems = check_card_amounts(card, report_path.read_text(encoding="utf-8"))
        blocking = [item for item in problems if item.startswith("[量级]")]
        if problems:
            print(f"{args.card}：{len(problems)} 处金额与报告对不上（{len(blocking)} 处属量级差）")
            for item in problems:
                print(f"  - {item}")
            print("说明：[量级] 是必改的单位错；[同量级] 多为同一指标不同口径（安全边际、行情日），核对后统一写进卡片。")
            return 1 if blocking else 0
        print(f"{args.card}：卡片金额与 {report_path.name} 一致")
        return 0

    tokens = used_tokens(card)
    if tokens:
        if not report_path.is_file():
            raise SystemExit(f"卡片用了 {{{{...}}}} 金额占位符，但找不到报告 {report_path}")
        amounts = load_amounts(report_path)
        missing = sorted(tokens - set(amounts))
        if missing:
            raise SystemExit(
                "报告图表里没有这些金额占位符对应的数："
                + "、".join("{{%s}}" % token for token in missing)
                + "；可用的是 "
                + "、".join("{{%s}}" % token for token in AMOUNT_TOKENS if token in amounts)
            )
        card = fill_amounts(card, amounts)

    check_card(card)
    card_html = build_card(card)

    if args.dry_run:
        print(card_html)
        return 0

    index_text = index_path.read_text(encoding="utf-8")
    before = index_text.count('<article class="report-row"')
    code = company_code(card["href"])
    removed = 0
    if args.replace and code:
        index_text, removed = replace_company(index_text, code)
    updated = insert_card(index_text, card_html, card["href"])
    after = updated.count('<article class="report-row"')
    if after != before - removed + 1:
        raise SystemExit(f"插入后卡片数异常：{before} → {after}（替换 {removed} 张），未写入文件")
    if code and cards_for_code(updated, code) != 1:
        raise SystemExit(f"{code} 在档案里仍有 {cards_for_code(updated, code)} 张卡片，未写入文件")

    updated = enrich_buffett_attrs(updated, index_path)
    index_path.write_text(updated, encoding="utf-8")
    refresh_company_list(index_path)
    suffix = f"，替换旧卡片 {removed} 张" if removed else ""
    print(f"已插入卡片 {card['href']}{suffix}，档案现有 {after} 篇报告")
    return 0


if __name__ == "__main__":
    sys.exit(main())