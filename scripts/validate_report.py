#!/usr/bin/env python3
"""Validate an equity-research report draft and its final offline HTML."""

from __future__ import annotations

import argparse
from pathlib import Path

from research_core import format_result, load_json, validate_report
from render_report import render_html


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--facts", required=True, help="事实包 JSON 路径")
    parser.add_argument("--report", required=True, help="Markdown 报告路径")
    parser.add_argument("--html", help="生成后的 HTML 网页路径，新报告必须提供")
    args = parser.parse_args()

    try:
        pack = load_json(args.facts)
        report_text = Path(args.report).read_text(encoding="utf-8")
        result = validate_report(report_text, pack)
        if result.ok and pack["research"].get("delivery_mode", "archive") != "archive":
            if not args.html:
                result.errors.append("新版报告须同时校验最终 HTML 网页，请提供 --html")
            else:
                expected = render_html(report_text, pack)
                actual = Path(args.html).read_text(encoding="utf-8")
                if actual != expected:
                    result.errors.append("最终 HTML 网页与底稿及模型不一致，请重新生成并校验")

        # 表格格式体检：markdown 分隔行/列数错位、渲染后管道文本泄漏
        # 这类问题不会让上面的一致性校验失败（HTML 仍是同一份生成的），但读者看到的是乱码
        try:
            from table_lint import check_html, check_markdown

            _, md_issues, _ = check_markdown(report_text, 160, 9, False)
            table_issues = [i for i in md_issues if i.level == "E"]
            if args.html and Path(args.html).exists():
                table_issues += [i for i in check_html(Path(args.html).read_text(encoding="utf-8")) if i.level == "E"]
            for issue in table_issues:
                where = f"L{issue.line}" if issue.line else "HTML"
                result.errors.append(f"表格格式 {issue.code} {where}：{issue.message}（可运行 scripts/table_lint.py --fix 修复）")
        except ImportError:
            pass
    except (OSError, ValueError) as error:
        print(f"报告校验失败：{error}")
        return 1
    print(format_result(result))
    return 0 if result.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
