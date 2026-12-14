#!/usr/bin/env python3
"""构建期补丁：给站点接入深色模式（跟随系统设置，无手动开关）。

报告页与清单页都采用「浅色底稿 + 独立深色覆盖层」的做法，所以已发布的 HTML
不必逐个改，构建时统一注入即可。全部操作幂等（重复运行不会重复插入）：

1. site/reports/*.html：内联样式里的 `color-scheme: light` 改为 `light dark`，
   补 color-scheme meta，并在 </head> 前引入 ../report-dark.css；
2. site/index.html：补 color-scheme meta 与 light/dark 两条 theme-color，
   在 </head> 前引入 index-dark.css。

用法：python3 scripts/patch_report_dark.py [站点根目录，默认 site]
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


def add_head(path: Path, items: list[tuple[str, str]]) -> bool:
    """按顺序把 (检测标记, 片段) 插入 </head> 之前，已存在则跳过。"""
    html = path.read_text(encoding="utf-8")
    before = html
    for marker, snippet in items:
        if marker not in html and "</head>" in html:
            html = html.replace("</head>", snippet + "</head>", 1)
    if html != before:
        path.write_text(html, encoding="utf-8")
        return True
    return False


def patch_report(path: Path) -> bool:
    html = path.read_text(encoding="utf-8")
    before = html
    html = html.replace("color-scheme: light;", "color-scheme: light dark;")
    if html != before:
        path.write_text(html, encoding="utf-8")
    return add_head(path, [('name="color-scheme"', META), ("report-dark.css", REPORT_LINK)]) or html != before


def patch_index(path: Path) -> bool:
    return add_head(
        path,
        [
            ('name="color-scheme"', META + THEME),
            ("index-dark.css", INDEX_LINK),
        ],
    )


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "site")
    if not root.is_dir():
        print(f"站点目录不存在：{root}", file=sys.stderr)
        return 1

    reports: list[Path] = []
    if (root / "report-dark.css").is_file():
        reports = sorted((root / "reports").glob("*.html"))
    else:
        print("缺少 site/report-dark.css，跳过报告注入", file=sys.stderr)

    changed = sum(patch_report(item) for item in reports)

    index = root / "index.html"
    if index.is_file():
        changed += patch_index(index)

    print(f"深色模式补丁：处理报告 {len(reports)} 份，改动文件 {changed} 个")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
