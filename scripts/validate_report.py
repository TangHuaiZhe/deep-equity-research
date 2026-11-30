#!/usr/bin/env python3
"""Validate a Markdown equity-research report against its fact pack."""

from __future__ import annotations

import argparse
from pathlib import Path

from research_core import format_result, load_json, validate_report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--facts", required=True, help="事实包 JSON 路径")
    parser.add_argument("--report", required=True, help="Markdown 报告路径")
    args = parser.parse_args()

    pack = load_json(args.facts)
    report_text = Path(args.report).read_text(encoding="utf-8")
    result = validate_report(report_text, pack)
    print(format_result(result))
    return 0 if result.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
