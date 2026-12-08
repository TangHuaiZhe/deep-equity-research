#!/usr/bin/env python3
"""Initialize, derive, and validate deep-equity-research fact packs."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from research_core import (
    SCHEMA_VERSION,
    derive_financial_metrics,
    dump_json,
    format_result,
    load_json,
    validate_fact_pack,
)


def build_template(args: argparse.Namespace) -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "research": {
            "company_name": args.company_name,
            "ticker": args.ticker,
            "exchange": args.exchange,
            "as_of_date": args.as_of_date,
            "financials_through": args.financials_through,
            "delivery_mode": args.delivery_mode,
            "limitations": [],
            "security_class": args.security_class,
            "listed_at": args.listed_at,
            "market_data_as_of": None,
            "currency": args.currency,
            "unit": args.unit,
            "accounting_standard": args.accounting_standard,
        },
        "sources": [],
        "facts": [],
        "products": [],
        "relationships": [],
        "insider_transactions": [],
        "insider_coverage": {
            "status": "limited",
            "start_date": None,
            "end_date": args.as_of_date,
            "source_ids": [],
            "no_records_statement": None,
            "limitation": None,
        },
        "assumptions": [],
        "conflicts": [],
        "institution_forecasts": [],
        "quote": None,
        "valuation": None,
        "price_assessment": {"verdict": None, "reason": None},
    }


def command_init(args: argparse.Namespace) -> int:
    output = Path(args.output)
    if output.exists() and not args.force:
        print(f"拒绝覆盖已有文件：{output}；如确认覆盖请加 --force", file=sys.stderr)
        return 2
    dump_json(build_template(args), output)
    print(f"已创建事实包：{output}")
    return 0


def command_derive(args: argparse.Namespace) -> int:
    pack = load_json(args.input)
    derived, changes = derive_financial_metrics(pack)
    output = Path(args.output)
    if output.resolve() == Path(args.input).resolve() and not args.in_place:
        print("原地覆盖必须显式使用 --in-place", file=sys.stderr)
        return 2
    if output.exists() and output.resolve() != Path(args.input).resolve() and not args.force:
        print(f"拒绝覆盖已有文件：{output}；如确认覆盖请加 --force", file=sys.stderr)
        return 2
    dump_json(derived, output)
    print(json.dumps({"output": str(output), "derived": changes}, ensure_ascii=False, indent=2))
    return 0


def command_validate(args: argparse.Namespace) -> int:
    result = validate_fact_pack(load_json(args.input))
    print(format_result(result))
    return 0 if result.ok else 1


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    subparsers = root.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init", help="创建空白事实包")
    init_parser.add_argument("--company-name", required=True)
    init_parser.add_argument("--ticker", required=True)
    init_parser.add_argument("--exchange", required=True)
    init_parser.add_argument("--as-of-date", required=True)
    init_parser.add_argument("--financials-through")
    init_parser.add_argument("--delivery-mode", choices=("complete", "limited", "archive"), default="complete")
    init_parser.add_argument("--security-class")
    init_parser.add_argument("--listed-at")
    init_parser.add_argument("--currency", required=True)
    init_parser.add_argument("--unit", default="million")
    init_parser.add_argument("--accounting-standard", required=True)
    init_parser.add_argument("--output", required=True)
    init_parser.add_argument("--force", action="store_true")
    init_parser.set_defaults(func=command_init)

    derive_parser = subparsers.add_parser("derive", help="确定性计算常用财务比率和增速")
    derive_parser.add_argument("input")
    derive_parser.add_argument("--output", required=True)
    derive_parser.add_argument("--in-place", action="store_true")
    derive_parser.add_argument("--force", action="store_true")
    derive_parser.set_defaults(func=command_derive)

    validate_parser = subparsers.add_parser("validate", help="校验事实包")
    validate_parser.add_argument("input")
    validate_parser.set_defaults(func=command_validate)
    return root


def main() -> int:
    args = parser().parse_args()
    try:
        return args.func(args)
    except (OSError, ValueError) as error:
        print(f"事实包处理失败：{error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
