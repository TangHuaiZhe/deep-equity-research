"""生成经营估值、锁定研究时点预测，并用后续实际披露逐项复盘。"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

from operating_model import IDENTITY, check_watchlist, compile_model, raw_amount, require
from research_core import governance_screen, load_json, validate_fact_pack
from valuation import amount_scale, assess_price


def digest(data):
    serialized = json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(serialized.encode()).hexdigest()


def snapshot(pack):
    result = validate_fact_pack(pack)
    require(result.ok, "；".join(result.errors))
    r = pack["research"]
    require(r["delivery_mode"] in {"complete", "limited"}, "仅能冻结完整或受限研究")
    pricing = assess_price(pack)
    data = dict(version=1, facts_digest=digest(pack), as_of_date=r["as_of_date"],
                security={key: r[key] for key in IDENTITY}, method=None, unit=r["currency"],
                market_cap=pricing.market_cap, equity_values=pricing.values,
                ceiling=pricing.ceiling, probabilities=pricing.probabilities,
                price_assessment=pack["price_assessment"], governance=governance_screen(pack)[0],
                paths={})
    if pack.get("valuation") is not None:
        v = pack["valuation"]
        _, projection = compile_model(pack)
        data.update(method=v["method"], unit=v["unit"], model=pack["operating_model"],
                    benchmark=v["benchmark_scenario"], required_discount=v["required_discount"],
                    scenarios=v["scenarios"], **projection)
    else:
        check_watchlist(pack)
        data["impacts"] = pack["watchlist"]
    # 跨系统数学库在末位可能不同。原事实包摘要仍逐位保留。
    return json.loads(json.dumps(data, allow_nan=False), parse_float=lambda n: float(f"{float(n):.14g}"))


def compare(frozen, actual):
    r = actual["research"]
    require(all(r.get(key) == value for key, value in frozen["security"].items()),
            "复盘证券、股份类别、会计准则或币种与原预测不一致")
    cutoff = date.fromisoformat(r["as_of_date"])
    require(cutoff > date.fromisoformat(frozen["as_of_date"]), "复盘日须晚于原研究日")
    sources = {s["id"]: s for s in actual["sources"]}
    require(len(sources) == len(actual["sources"]), "实际来源编号重复")
    require(len({f["id"] for f in actual["facts"]}) == len(actual["facts"]), "实际数据编号重复")
    unit_scale = amount_scale({"unit": frozen["unit"]}, r["currency"])
    mapping = {"revenue": "revenue", "profit": "operating_profit" if frozen["method"] == "fcff"
               else "net_profit_parent"}
    if frozen["method"]:
        if frozen["model"].get("regulated"):
            mapping["retention"] = "required_retention"
        else:
            mapping.update(da="depreciation_amortization", capex="capex",
                           working_capital_change="working_capital_change")
            if frozen["method"] == "fcff":
                mapping["tax"] = "operating_tax"
            else:
                mapping["net_borrowing"] = "net_borrowing"
    else:
        mapping = {item["metric"]: item["metric"] for item in frozen["impacts"]}
    planned = {p["period_end"]: p for p in frozen["paths"].get("base", [])}
    periods = sorted(set(planned) | {i["period_end"] for i in frozen["impacts"]})
    comparisons, verdicts = [], []
    for end in periods:
        expected = planned.get(end, {})
        realized, evidence = {}, {}
        for key, metric in mapping.items():
            matches = [f for f in actual["facts"] if f.get("metric") == metric and
                       f.get("data_date") == end and f.get("period_type") == "FY" and
                       f.get("status") not in ("missing", "not_applicable")]
            if not matches:
                continue
            require(len(matches) == 1, f"{end} {metric} 实际口径重复，请先选定可比版本")
            fact = matches[0]
            realized[key] = raw_amount(fact, sources, r["currency"], cutoff) / unit_scale
            evidence[key] = {"id": fact["id"], "disclosed_at": fact["disclosed_at"],
                             "source_ids": fact["source_ids"]}
        if frozen["method"] and realized.get("revenue") and "profit" in realized:
            realized["margin"] = realized["profit"] / realized["revenue"]
        if frozen["method"] and all(k in realized for k in mapping if k != "revenue"):
            realized["cash_flow"] = (realized["profit"] - realized.get("tax", 0)
                + realized.get("da", 0) - realized.get("capex", 0)
                - realized.get("working_capital_change", 0) + realized.get("net_borrowing", 0)
                - realized.get("retention", 0))
        for key in list(mapping) + (["margin", "cash_flow"] if frozen["method"] else []):
            forecast, value = expected.get(key), realized.get(key)
            if key == "tax" and expected:
                forecast = expected["profit"] - expected["after_tax"]
            delta = value - forecast if value is not None and forecast is not None else None
            comparisons.append(dict(period_end=end, metric=key, forecast=forecast, actual=value,
                                    delta=delta, relative_error=delta / abs(forecast)
                                    if delta is not None and forecast and key != "margin" else None,
                                    evidence=evidence.get(key)))
        for case in frozen["impacts"]:
            if case["period_end"] != end:
                continue
            value = realized.get(case.get("watch", case.get("metric")))
            if value is None:
                status = "到期待核" if case["review_on"] <= cutoff.isoformat() else "未到期"
            else:
                hit = (value < case["threshold"] if case["breach"] == "below"
                       else value > case["threshold"])
                status = "触发复核" if hit else "未触发"
            verdicts.append(dict(id=case["id"], claim=case["claim"], review_on=case["review_on"],
                                 period_end=end, metric=case.get("watch", case.get("metric")),
                                 actual=value, threshold=case["threshold"], breach=case["breach"],
                                 status=status, action=case["action"]))
    return dict(security=frozen["security"], original_date=frozen["as_of_date"],
                review_date=r["as_of_date"], original_digest=frozen["facts_digest"],
                actual_digest=digest(actual), unit=frozen["unit"], comparisons=comparisons,
                judgments=verdicts, sources=sorted({ref for row in comparisons
                    for ref in (row["evidence"] or {}).get("source_ids", [])}))


METRICS = {
    "revenue": "营业收入", "profit": "经营利润", "da": "折旧摊销", "capex": "资本开支",
    "net_borrowing": "净借款", "working_capital_change": "营运资本增加", "tax": "经营税额",
    "retention": "必要留存", "margin": "利润率", "cash_flow": "全年自由现金流",
}


def summary(frozen, report):
    from render_report import _unit_label, _number, _percent

    def clean(text):
        return str(text).replace("|", "／").replace("\n", " ").replace("<", "＜")

    unit = _unit_label(report["unit"])
    security = report["security"]
    lines = [f'# {clean(security["ticker"])} 经营预测复盘', "",
             f'原研究日 {report["original_date"]}　·　复盘日 {report["review_date"]}　·　金额单位为{unit}。',
             "", "## 经营结果", "",
             "偏差为实际值减基准预测。金额相对偏差以预测绝对值为分母，利润率偏差按百分点计。"
             "用全年结果核对全年预测，未取得同口径披露的项目留空。", "",
             "| 财年末 | 指标 | 预测 | 实际 | 偏差 | 相对偏差 |",
             "|---|---|---:|---:|---:|---:|"]
    for row in report["comparisons"]:
        key = row["metric"]
        label = METRICS.get(key, key) if frozen["method"] else key
        if key == "profit" and frozen["method"] == "fcfe":
            label = "归母净利润"
        fmt = _percent if key == "margin" and frozen["method"] else _number
        values = [fmt(row[k]) if row[k] is not None else "—" for k in ("forecast", "actual")]
        delta = row["delta"]
        change = "—" if delta is None else (
            _number(delta * 100) + " 个百分点" if key == "margin" else _number(delta))
        relative = _percent(row["relative_error"]) if row["relative_error"] is not None else "—"
        lines.append("| " + " | ".join([row["period_end"], clean(label), *values, change, relative]) + " |")
    lines += ["", "## 原判断与复核动作", ""]
    impacts = {i["id"]: i for i in frozen["impacts"]}
    for item in report["judgments"]:
        case = impacts[item["id"]]
        metric = case.get("watch", case.get("metric"))
        label = METRICS.get(metric, metric)
        if metric == "profit" and frozen["method"] == "fcfe":
            label = "归母净利润"
        fmt = _percent if metric == "margin" else _number
        relation = "低于" if item["breach"] == "below" else "高于"
        lines.append(f'- **{item["status"]}**　{clean(item["claim"])}。原定 {item["review_on"]} '
                     f'检查 {case["period_end"]} 的{clean(label)}是否{relation}{fmt(item["threshold"])}。'
                     f'触发后{clean(item["action"])}。')
        if "equity_delta" in case:
            scale = amount_scale({"unit": frozen["unit"]}, frozen["security"]["currency"])
            base = frozen["equity_values"]["base"] / scale
            deltas = "、".join(_number(n) for n in case["cash_deltas"])
            lines.append(f'  原压力测试中，估值所含各期现金流变化依次为 {deltas}，权益价值从 '
                         f'{_number(base)} 变为 {_number(case["stressed_value"])}，'
                         f'变化 {_number(case["equity_delta"])}。')
    lines += ["", "触发阈值只要求回查原因。替代情景的原始测算不能直接当作复盘日的新估值。",
              "", "## 实际数据依据", ""]
    for row in report["comparisons"]:
        source = row["evidence"]
        if source:
            lines.append(f'- {clean(source["id"])}　披露于 {source["disclosed_at"]}，'
                         f'来源编号 {clean("、".join(source["source_ids"]))}。')
    return "\n".join(lines) + "\n"


def save(path, data):
    payload = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    save_text(path, payload)


def save_text(path, payload):
    if path.exists() and path.read_text(encoding="utf-8") == payload:
        return
    with path.open("x", encoding="utf-8") as handle:
        handle.write(payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="op", required=True)
    due = sub.add_parser("due", help="列出研究目录内已到核验日的判断")
    due.add_argument("research", type=Path)
    due.add_argument("--as-of", required=True, type=date.fromisoformat)
    for op in ("build", "freeze", "review"):
        p = sub.add_parser(op)
        p.add_argument("facts", type=Path)
        if op == "review":
            p.add_argument("actuals", type=Path)
            p.add_argument("--summary", type=Path, help="另存中文复盘表")
        if op != "freeze":
            p.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.op == "due":
            require(args.research.is_dir(), "研究目录不存在")
            for lock in sorted(args.research.glob("*/*/forecast.json")):
                frozen = load_json(lock)
                for row in frozen["impacts"]:
                    if date.fromisoformat(row["review_on"]) <= args.as_of:
                        print(row["review_on"], frozen["security"]["ticker"], row["id"],
                              row["claim"], lock)
            return 0
        pack = load_json(args.facts)
        lock = args.facts.with_name("forecast.json")
        if args.op == "build":
            built, projection = compile_model(pack, refresh=True)
            result = validate_fact_pack(built)
            require(result.ok, "；".join(result.errors))
            save(args.output, built)
            print(f"已生成三情景现金流及权益桥接，商业判断 {len(projection['impacts'])} 项")
        elif args.op == "freeze":
            save(lock, snapshot(pack))
            print(f"已冻结预测 {lock}")
        else:
            frozen = load_json(lock)
            require(digest(snapshot(pack)) == digest(frozen), "原底稿与冻结预测不一致")
            report = compare(frozen, load_json(args.actuals))
            save(args.output, report)
            if args.summary:
                save_text(args.summary, summary(frozen, report))
            for row in report["comparisons"]:
                if row["actual"] is not None:
                    print(row["period_end"], METRICS.get(row["metric"], row["metric"]), "预测", row["forecast"],
                          "实际", row["actual"], "偏差", row["delta"])
            for row in report["judgments"]:
                print(row["id"], row["claim"], row["status"], row["action"])
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"预测与复盘失败：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
