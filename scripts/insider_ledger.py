#!/usr/bin/env python3
"""内部人增减持台账采集器：合并东方财富「重要股东」与「董监高」两张表，
并用巨潮公告检索核对减持计划、不减持承诺与权益变动事件。

背景：东方财富把两类数据拆成不同 reportName——
- RPT_SHARE_HOLDER_INCREASE：5% 以上股东、控股股东、实控人、一致行动平台，
  含大宗交易/协议转让（控股股东大宗减持只进这张表）；
- RPT_EXECUTIVE_HOLD_DETAILS：董监高本人及关联人逐笔竞价交易。
任何一张表都不能单独覆盖「高管 + 主要股东」，必须合并去重，再用公告兜底。

只依赖标准库。网络失败不抛异常，写入 coverage 状态，由调用方判断是否 partial。

CLI:
    python3 scripts/insider_ledger.py 300726 \
        --start 2021-12-27 --end 2026-12-27 [--json] [--no-cninfo]
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from typing import Any

EASTMONEY_API = "https://datacenter-web.eastmoney.com/api/data/v1/get"
CNINFO_QUERY = "https://www.cninfo.com.cn/new/hisAnnouncement/query"
CNINFO_SEARCH = "https://www.cninfo.com.cn/new/information/topSearch/query"

# 巨潮公告标题/全文检索关键词：双向 + 承诺 + 权益变动。
CNINFO_KEYWORDS = ("减持", "增持", "权益变动", "不减持", "回购")

HTTP_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
}


@dataclass
class InsiderTrade:
    trade_date: str
    holder: str
    identity: str
    direction: str  # 增持 / 减持
    shares_wan: float  # 万股，取绝对值
    avg_price: float | None  # 元/股
    amount_wan: float | None  # 万元，取绝对值
    method: str  # 大宗交易 / 竞价交易 / 协议转让 ...
    after_shares_wan: float | None
    after_ratio_pct: float | None  # 占总股本比例 %
    notice_date: str | None
    sources: list[str] = field(default_factory=list)

    def dedup_key(self) -> tuple[str, str, str, float, float | None]:
        return (
            self.trade_date,
            _normalize_holder(self.holder),
            self.direction,
            round(self.shares_wan, 4),
            round(self.avg_price, 2) if self.avg_price is not None else None,
        )


def _normalize_holder(name: str) -> str:
    return "".join((name or "").split()).strip("()（）")


def _date_only(value: Any) -> str:
    if not value:
        return ""
    text = str(value)
    return text[:10] if len(text) >= 10 else text


def _to_float(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _http_get_json(url: str, timeout: int = 20) -> dict:
    req = urllib.request.Request(url, headers={**HTTP_HEADERS, "Referer": "https://data.eastmoney.com/"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 (固定 https 主机)
        return json.loads(resp.read().decode("utf-8"))


def _http_post_form_json(
    url: str, data: dict[str, str], referer: str, timeout: int = 20
) -> dict:
    body = urllib.parse.urlencode(data).encode("utf-8")
    headers = {**HTTP_HEADERS, "Referer": referer, "Content-Type": "application/x-www-form-urlencoded"}
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
        return json.loads(resp.read().decode("utf-8"))


def fetch_eastmoney_report(
    report_name: str,
    code: str,
    *,
    page_size: int = 200,
    sort_column: str = "END_DATE",
) -> list[dict]:
    """分页拉取东财 datacenter 报表，返回原始行。"""
    rows: list[dict] = []
    page = 1
    while True:
        params = {
            "reportName": report_name,
            "columns": "ALL",
            "filter": f'(SECURITY_CODE="{code}")',
            "pageNumber": str(page),
            "pageSize": str(page_size),
            "sortColumns": sort_column,
            "sortTypes": "1",
            "source": "WEB",
            "client": "WEB",
        }
        payload = _http_get_json(f"{EASTMONEY_API}?{urllib.parse.urlencode(params)}")
        result = payload.get("result") or {}
        page_rows = result.get("data") or []
        rows.extend(page_rows)
        pages = int(result.get("pages") or 1)
        if page >= pages or not page_rows:
            break
        page += 1
    return rows


def normalize_shareholder_row(raw: dict) -> InsiderTrade | None:
    """RPT_SHARE_HOLDER_INCREASE：股数单位万股，金额需用股数×均价估算。"""
    shares = _to_float(raw.get("CHANGE_NUM"))
    if shares is None:
        return None
    signed = _to_float(raw.get("CHANGE_NUM_SYMBOL"))
    direction = (raw.get("DIRECTION") or "").strip()
    if not direction:
        direction = "减持" if (signed if signed is not None else shares) < 0 else "增持"
    shares_wan = abs(shares)
    price = _to_float(raw.get("TRADE_AVERAGE_PRICE")) or _to_float(raw.get("REAL_PRICE"))
    amount_wan = shares_wan * price if price is not None else None
    return InsiderTrade(
        trade_date=_date_only(raw.get("TRADE_DATE") or raw.get("END_DATE")),
        holder=(raw.get("HOLDER_NAME") or "").strip(),
        identity="重要股东（5%以上股东/控股股东/实控人/一致行动平台，身份以公告为准）",
        direction=direction,
        shares_wan=shares_wan,
        avg_price=price,
        amount_wan=amount_wan,
        method=(raw.get("MARKET") or "").strip() or "未披露",
        after_shares_wan=_to_float(raw.get("AFTER_HOLDER_NUM")),
        after_ratio_pct=_to_float(raw.get("HOLD_RATIO")),
        notice_date=_date_only(raw.get("NOTICE_DATE")),
        sources=["eastmoney:RPT_SHARE_HOLDER_INCREASE"],
    )


def normalize_executive_row(raw: dict) -> InsiderTrade | None:
    """RPT_EXECUTIVE_HOLD_DETAILS：股数/金额单位为股、元，需换算成万股、万元。"""
    shares = _to_float(raw.get("CHANGE_SHARES"))
    if shares is None:
        return None
    direction = "减持" if shares < 0 else "增持"
    shares_wan = abs(shares) / 1e4
    price = _to_float(raw.get("AVERAGE_PRICE"))
    amount_yuan = _to_float(raw.get("CHANGE_AMOUNT"))
    amount_wan = abs(amount_yuan) / 1e4 if amount_yuan is not None else (
        shares_wan * price if price is not None else None
    )
    position = (raw.get("POSITION_NAME") or "").strip()
    relation = (raw.get("PERSON_DSE_RELATION") or "").strip()
    identity = "董监高" + (f"/{position}" if position else "") + (
        f"/{relation}" if relation and relation != "本人" else ""
    )
    after_shares = _to_float(raw.get("END_HOLD_NUM"))
    return InsiderTrade(
        trade_date=_date_only(raw.get("CHANGE_DATE")),
        holder=(raw.get("PERSON_NAME") or raw.get("DSE_PERSON_NAME") or "").strip(),
        identity=identity,
        direction=direction,
        shares_wan=shares_wan,
        avg_price=price,
        amount_wan=amount_wan,
        method=(raw.get("CHANGE_REASON") or "").strip() or "未披露",
        after_shares_wan=after_shares / 1e4 if after_shares is not None else None,
        after_ratio_pct=None,
        notice_date=None,
        sources=["eastmoney:RPT_EXECUTIVE_HOLD_DETAILS"],
    )


def merge_trades(*groups: list[InsiderTrade]) -> list[InsiderTrade]:
    """按 日期+主体+方向+股数+均价 去重；同源重复与跨表重叠都合并，来源取并集。"""
    merged: dict[tuple, InsiderTrade] = {}
    for group in groups:
        for trade in group:
            if not trade.trade_date or not trade.holder:
                continue
            key = trade.dedup_key()
            if key not in merged:
                merged[key] = trade
                continue
            existing = merged[key]
            for source in trade.sources:
                if source not in existing.sources:
                    existing.sources.append(source)
            # 互补字段：后到记录补齐空缺。
            for attr in ("identity", "avg_price", "amount_wan", "method",
                         "after_shares_wan", "after_ratio_pct", "notice_date"):
                old = getattr(existing, attr)
                new = getattr(trade, attr)
                if old in (None, "", "未披露") and new not in (None, "", "未披露"):
                    setattr(existing, attr, new)
    return sorted(merged.values(), key=lambda t: (t.trade_date, t.holder))


def filter_window(
    trades: list[InsiderTrade], start: str | None, end: str | None
) -> list[InsiderTrade]:
    return [
        t
        for t in trades
        if (not start or t.trade_date >= start) and (not end or t.trade_date <= end)
    ]


def summarize(trades: list[InsiderTrade]) -> dict[str, float]:
    result = {
        "reduce_shares_wan": 0.0,
        "reduce_amount_wan": 0.0,
        "increase_shares_wan": 0.0,
        "increase_amount_wan": 0.0,
        "count": float(len(trades)),
    }
    for t in trades:
        if t.direction == "减持":
            result["reduce_shares_wan"] += t.shares_wan
            if t.amount_wan is not None:
                result["reduce_amount_wan"] += t.amount_wan
        elif t.direction == "增持":
            result["increase_shares_wan"] += t.shares_wan
            if t.amount_wan is not None:
                result["increase_amount_wan"] += t.amount_wan
    return {k: round(v, 4) for k, v in result.items()}


def resolve_cninfo_org_id(code: str) -> str | None:
    try:
        payload = _http_post_form_json(
            CNINFO_SEARCH,
            {"keyWord": code, "maxNum": "10"},
            referer="https://www.cninfo.com.cn/",
        )
    except Exception:  # noqa: BLE001 - 网络/解析失败由 coverage 体现
        return None
    for item in payload if isinstance(payload, list) else payload.get("data") or []:
        if str(item.get("code")) == code:
            return str(item.get("orgId"))
    return None


def search_cninfo_announcements(
    code: str,
    org_id: str,
    keyword: str,
    start: str,
    end: str,
    *,
    page_size: int = 30,
) -> list[dict]:
    column = "sse" if code.startswith("6") else "szse"
    events: list[dict] = []
    page = 1
    while True:
        data = {
            "pageNum": str(page),
            "pageSize": str(page_size),
            "column": column,
            "tabName": "fulltext",
            "plate": "",
            "stock": f"{code},{org_id}",
            "searchkey": keyword,
            "secid": "",
            "category": "",
            "trade": "",
            "seDate": f"{start}~{end}",
            "sortName": "",
            "sortType": "",
            "isHLtitle": "true",
        }
        payload = _http_post_form_json(
            CNINFO_QUERY, data, referer="https://www.cninfo.com.cn/new/commonUrl/pageOfSearch"
        )
        announcements = payload.get("announcements") or []
        for item in announcements:
            events.append(
                {
                    "date": _date_only(item.get("announcementTime") and
                                       datetime.fromtimestamp(item["announcementTime"] / 1000).date().isoformat()),
                    "title": re_strip_tags(item.get("announcementTitle") or ""),
                    "url": (
                        "https://static.cninfo.com.cn/" + item["adjunctUrl"]
                        if item.get("adjunctUrl")
                        else ""
                    ),
                    "keyword": keyword,
                }
            )
        total_pages = int(payload.get("totalpages") or 1)
        if page >= total_pages or not announcements:
            break
        page += 1
    return events


def re_strip_tags(text: str) -> str:
    import re

    return re.sub(r"<[^>]+>", "", text).strip()


def build_ledger(
    code: str,
    start: str,
    end: str,
    *,
    include_cninfo: bool = True,
) -> dict[str, Any]:
    """三源采集。任一网络源失败都记录在 coverage，不抛异常。"""
    coverage: dict[str, Any] = {
        "window": {"start": start, "end": end},
        "shareholder_api": "pending",
        "executive_api": "pending",
        "cninfo": "skipped",
    }
    shareholder_trades: list[InsiderTrade] = []
    executive_trades: list[InsiderTrade] = []

    try:
        rows = fetch_eastmoney_report("RPT_SHARE_HOLDER_INCREASE", code, sort_column="END_DATE")
        shareholder_trades = [
            t for raw in rows if (t := normalize_shareholder_row(raw)) is not None
        ]
        coverage["shareholder_api"] = f"ok:{len(rows)}"
    except Exception as exc:  # noqa: BLE001
        coverage["shareholder_api"] = f"error:{type(exc).__name__}:{exc}"

    try:
        rows = fetch_eastmoney_report(
            "RPT_EXECUTIVE_HOLD_DETAILS", code, sort_column="CHANGE_DATE"
        )
        executive_trades = [
            t for raw in rows if (t := normalize_executive_row(raw)) is not None
        ]
        coverage["executive_api"] = f"ok:{len(rows)}"
    except Exception as exc:  # noqa: BLE001
        coverage["executive_api"] = f"error:{type(exc).__name__}:{exc}"

    trades = filter_window(
        merge_trades(shareholder_trades, executive_trades), start, end
    )

    announcements: list[dict] = []
    if include_cninfo:
        org_id = resolve_cninfo_org_id(code)
        if not org_id:
            coverage["cninfo"] = "error:orgId unresolved"
        else:
            seen: set[tuple[str, str]] = set()
            errors: list[str] = []
            for keyword in CNINFO_KEYWORDS:
                try:
                    for event in search_cninfo_announcements(
                        code, org_id, keyword, start, end
                    ):
                        key = (event["date"], event["title"])
                        if key not in seen:
                            seen.add(key)
                            announcements.append(event)
                except Exception as exc:  # noqa: BLE001
                    errors.append(f"{keyword}:{type(exc).__name__}")
            announcements.sort(key=lambda e: (e["date"], e["title"]))
            coverage["cninfo"] = (
                f"ok:{len(announcements)}" if not errors
                else f"partial:{len(announcements)};{','.join(errors)}"
            )

    eastmoney_ok = (
        coverage["shareholder_api"].startswith("ok")
        and coverage["executive_api"].startswith("ok")
    )
    coverage["status"] = "covered" if eastmoney_ok else "partial"
    coverage["caveat"] = (
        "仅覆盖须披露主体：5%以上股东/董监高/控股股东及一致行动人；"
        "持股低于5%且非董监高的股东零星交易无法定逐笔披露义务，不在台账内。"
        "董监高与其持股平台（如监事本人及其任执行事务合伙人的合伙企业）可能就同一笔交易"
        "在两张表分别列示，合计股数需按公告主体合并，不得直接相加当作多笔独立减持。"
    )

    return {
        "code": code,
        "window": {"start": start, "end": end},
        "coverage": coverage,
        "totals": summarize(trades),
        "trades": [asdict(t) for t in trades],
        "announcements": announcements,
    }


def render_markdown(ledger: dict[str, Any]) -> str:
    window = ledger["window"]
    lines = [
        f"## {ledger['code']} 内部人增减持台账（{window['start']} 至 {window['end']}）",
        "",
        f"覆盖状态：{ledger['coverage']['status']}；"
        f"重要股东接口 {ledger['coverage']['shareholder_api']}，"
        f"董监高接口 {ledger['coverage']['executive_api']}，"
        f"巨潮公告 {ledger['coverage']['cninfo']}。",
        "",
    ]
    trades = ledger["trades"]
    if not trades:
        lines.append("窗口内两张东财表均无成交记录（仍需结合巨潮公告核对计划与承诺状态）。")
    else:
        lines.append(
            "| 日期 | 主体 | 身份 | 方向 | 股数(万股) | 均价(元) | "
            "金额(万元) | 方式 | 变动后持股(万股) | 变动后比例(%) | 来源 |"
        )
        lines.append("|---|---|---|---|---:|---:|---:|---|---:|---:|---|")
        for t in trades:
            lines.append(
                "| {date} | {holder} | {identity} | {direction} | {shares:.4f} | "
                "{price} | {amount} | {method} | {after} | {ratio} | {sources} |".format(
                    date=t["trade_date"],
                    holder=t["holder"],
                    identity=t["identity"],
                    direction=t["direction"],
                    shares=t["shares_wan"],
                    price=f"{t['avg_price']:.2f}" if t["avg_price"] is not None else "—",
                    amount=f"{t['amount_wan']:.2f}" if t["amount_wan"] is not None else "—",
                    method=t["method"],
                    after=(
                        f"{t['after_shares_wan']:.4f}"
                        if t["after_shares_wan"] is not None else "—"
                    ),
                    ratio=(
                        f"{t['after_ratio_pct']:.4f}"
                        if t["after_ratio_pct"] is not None else "—"
                    ),
                    sources="；".join(s.split(":")[0] for s in t["sources"]),
                )
            )
        totals = ledger["totals"]
        lines += [
            "",
            f"合计：主动减持 {totals['reduce_shares_wan']:.4f} 万股、"
            f"约 {totals['reduce_amount_wan']:.2f} 万元；"
            f"主动增持 {totals['increase_shares_wan']:.4f} 万股、"
            f"约 {totals['increase_amount_wan']:.2f} 万元；共 {int(totals['count'])} 笔。",
        ]

    announcements = ledger.get("announcements") or []
    if announcements:
        lines += ["", "### 巨潮公告事件（计划/实施/权益变动/承诺/回购）", ""]
        for event in announcements:
            url = f" ({event['url']})" if event["url"] else ""
            lines.append(f"- {event['date']} [{event['keyword']}] {event['title']}{url}")

    lines += ["", f"> 口径限制：{ledger['coverage']['caveat']}"]
    return "\n".join(lines)


def _default_window(years: int = 5) -> tuple[str, str]:
    end = date.today()
    try:
        start = end.replace(year=end.year - years)
    except ValueError:  # 2 月 29 日
        start = end.replace(year=end.year - years, day=28)
    return start.isoformat(), end.isoformat()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="合并重要股东与董监高增减持台账")
    parser.add_argument("code", help="6 位证券代码，如 300726")
    parser.add_argument("--start", help="起始日 YYYY-MM-DD，默认五年前")
    parser.add_argument("--end", help="截止日 YYYY-MM-DD，默认今天")
    parser.add_argument("--json", action="store_true", help="输出 JSON 而非 Markdown")
    parser.add_argument("--no-cninfo", action="store_true", help="跳过巨潮公告检索")
    args = parser.parse_args(argv)

    default_start, default_end = _default_window()
    ledger = build_ledger(
        args.code,
        args.start or default_start,
        args.end or default_end,
        include_cninfo=not args.no_cninfo,
    )
    if args.json:
        print(json.dumps(ledger, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(ledger))
    return 0 if ledger["coverage"]["status"] == "covered" else 2


if __name__ == "__main__":
    sys.exit(main())
