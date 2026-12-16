#!/usr/bin/env python3
"""构建期结论补丁：治理否决的报告，把开篇结论块的主标签换成「投资结论：不考虑（治理否决）」。

skill 的 render_report.py 目前固定先输出「价格判断：具备吸引力」再把「投资结论：不考虑」
放在理由段之后，列表卡片（不考虑）与详情页首屏（价格判断：具备吸引力）因此看起来对不上。
保持 skill 原样，在部署前对 site/reports/*.html 做确定性重排，仅处理同时满足：
  1. `<p class="verdict"><strong>价格判断：X</strong></p>` 开头
  2. 后面紧跟 `<p><strong>投资结论：不考虑</strong></p>`
的页面，输出为：
  <p class="verdict verdict-governance"><strong>投资结论：不考虑（治理否决）</strong></p>
  <p><strong>价格条件（非投资结论）：X</strong></p><p>理由段</p>

幂等；--check 只检查不写入。在 validate_report.py --html（要求与渲染器输出逐字节一致）
之后运行，与 patch_report_dark.py 同属部署期注入。
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

PATTERN = re.compile(
    r'<p class="verdict"><strong>价格判断：(?P<verdict>[^<]+)</strong></p>'
    r'<p>(?P<reason>.*?)</p>'
    r'<p><strong>投资结论：不考虑</strong></p>',
    re.S,
)
MARK = "verdict-governance"


def patch_html(html: str) -> tuple[str, bool]:
    if MARK in html:
        return html, False
    m = PATTERN.search(html)
    if not m:
        return html, False
    new_block = (
        f'<p class="verdict {MARK}"><strong>投资结论：不考虑（治理否决）</strong></p>'
        f'<p><strong>价格条件（非投资结论）：{m.group("verdict")}</strong></p>'
        f'<p>{m.group("reason")}</p>'
    )
    return html[: m.start()] + new_block + html[m.end():], True


def iter_reports(target: Path):
    if target.is_file():
        yield target
    else:
        yield from sorted((target / "reports").glob("*.html"))


def main() -> int:
    ap = argparse.ArgumentParser(description="治理否决报告的结论标签重排（构建期补丁）")
    ap.add_argument("target", help="site 目录或单个报告 html")
    ap.add_argument("--check", action="store_true", help="只报告哪些文件需要补丁，不写盘")
    args = ap.parse_args()

    root = Path(args.target)
    changed, pending = [], []
    for path in iter_reports(root):
        html = path.read_text(encoding="utf-8")
        new_html, did = patch_html(html)
        if not did:
            continue
        if args.check:
            pending.append(path)
        else:
            path.write_text(new_html, encoding="utf-8")
            changed.append(path)

    if args.check:
        for p in pending:
            print(f"NEEDS PATCH: {p}")
        print(f"{len(pending)} 个文件待补丁")
        return 1 if pending else 0
    for p in changed:
        print(f"patched: {p}")
    print(f"完成：{len(changed)} 个文件已重排结论标签")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())