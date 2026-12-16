#!/usr/bin/env python3
"""构建期补丁：给站点接入深色模式（跟随系统设置，无手动开关）。

报告页与清单页都采用「浅色底稿 + 独立深色覆盖层」的做法，所以已发布的 HTML
不必逐个改，构建时统一注入即可。全部操作幂等（重复运行不会重复插入）：

1. site/reports/*.html：内联样式里的 `color-scheme: light` 改为 `light dark`，
   补 color-scheme meta，并在 </head> 前引入 ../report-dark.css；
2. site/index.html：补 color-scheme meta 与 light/dark 两条 theme-color，
   在 </head> 前引入 index-dark.css。

注意顺序：报告网页必须先过 `validate_report.py --html`（要求与渲染器输出逐字节
一致）再进 site/，深色由本脚本在构建时加，不要提前写进底稿。

用法：
    python3 scripts/patch_report_dark.py                  # 默认处理 site/
    python3 scripts/patch_report_dark.py path/to/site     # 指定站点根目录
    python3 scripts/patch_report_dark.py site/reports/x.html site/index.html
    python3 scripts/patch_report_dark.py site --check     # 只检查，缺项时退出码 1
"""
from __future__ import annotations

import sys
from pathlib import Path

META = '<meta name="color-scheme" content="light dark">'
THEME = (
    '<meta name="theme-color" content="#f4f1e9" media="(prefers-color-scheme: light)">'
    '<meta name="theme-color" content="#101412" media="(prefers-color-scheme: dark)">'
)
REPORT_LINK = '<link rel="stylesheet" href="../report-dark.css">'
INDEX_LINK = '<link rel="stylesheet" href="index-dark.css">'


def add_head(html: str, items: list[tuple[str, str]]) -> tuple[str, bool]:
    """按顺序把 (检测标记, 片段) 插入 </head> 之前，已存在则跳过。"""
    before = html
    for marker, snippet in items:
        if marker not in html and "</head>" in html:
            html = html.replace("</head>", snippet + "</head>", 1)
    return html, html != before


def patch_report(html: str) -> tuple[str, bool]:
    before = html
    html = html.replace("color-scheme: light;", "color-scheme: light dark;")
    html, head_changed = add_head(html, [('name="color-scheme"', META), ("report-dark.css", REPORT_LINK)])
    return html, head_changed or html != before


def patch_index(html: str) -> tuple[str, bool]:
    return add_head(html, [('name="color-scheme"', META + THEME), ("index-dark.css", INDEX_LINK)])


def report_is_patched(html: str) -> bool:
    return "report-dark.css" in html and 'name="color-scheme"' in html and "color-scheme: light dark" in html


def index_is_patched(html: str) -> bool:
    return "index-dark.css" in html and 'name="color-scheme"' in html


def collect(roots: list[str]) -> tuple[list[Path], Path | None]:
    """把命令行参数展开成报告页列表与清单页。"""
    reports: list[Path] = []
    index: Path | None = None
    for raw in roots:
        p = Path(raw).expanduser()
        if p.is_dir():
            site = p
            if (site / "report-dark.css").is_file():
                reports += sorted((site / "reports").glob("*.html"))
            else:
                print(f"缺少 {site / 'report-dark.css'}，跳过报告注入", file=sys.stderr)
            if (site / "index.html").is_file():
                index = site / "index.html"
        elif p.suffix == ".html" and p.name == "index.html":
            index = p
        elif p.suffix == ".html":
            reports.append(p)
        else:
            print(f"跳过无法识别的路径：{p}", file=sys.stderr)
    return reports, index


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check = "--check" in sys.argv[1:]
    roots = args or ["site"]

    reports, index = collect(roots)
    if not reports and index is None:
        print("没有可处理的文件", file=sys.stderr)
        return 1

    if check:
        missing = []
        for path in reports:
            if not report_is_patched(path.read_text(encoding="utf-8")):
                missing.append(path)
        if index is not None and not index_is_patched(index.read_text(encoding="utf-8")):
            missing.append(index)
        for path in missing:
            print(f"未接入深色模式：{path}")
        print(f"深色模式检查：报告 {len(reports)} 份，清单 {0 if index is None else 1} 份，缺项 {len(missing)} 个")
        return 1 if missing else 0

    changed = 0
    for path in reports:
        html = path.read_text(encoding="utf-8")
        new, ok = patch_report(html)
        if ok:
            path.write_text(new, encoding="utf-8")
            changed += 1
    if index is not None:
        html = index.read_text(encoding="utf-8")
        new, ok = patch_index(html)
        if ok:
            path = index
            path.write_text(new, encoding="utf-8")
            changed += 1

    print(f"深色模式补丁：处理报告 {len(reports)} 份，改动文件 {changed} 个")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
