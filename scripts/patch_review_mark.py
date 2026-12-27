#!/usr/bin/env python3
"""构建期补丁：给已发布的报告页接入「我的复盘标记」。

标记本身由 site/assets/review-report.js 在浏览器里渲染（未看／已看／已复盘 + 一句话点评），
页面只需在 </body> 前引入这个脚本。新渲染的报告由 scripts/render_report.py 直接带上，
历史报告由本脚本批量补上，可重复运行（幂等）。

用法：
    python3 scripts/patch_review_mark.py                 # 处理 site/reports/*.html
    python3 scripts/patch_review_mark.py site/reports    # 指定目录
    python3 scripts/patch_review_mark.py --check         # 只检查，缺项时退出码 1
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

TAG = '<script src="../assets/review-report.js?v=20261227b" defer></script>'
MARKER = 'review-report.js'


def patch(path: Path) -> str:
    html = path.read_text(encoding='utf-8')
    if TAG in html:
        return 'skip'
    if MARKER in html:
        # 旧版本号：就地换成当前 TAG，别留下两份引用
        html = re.sub(r'<script src="\.\./assets/review-report\.js\?v=[^"]*" defer></script>', TAG, html)
        path.write_text(html, encoding='utf-8')
        return 'upgraded'
    if html.count('</body>') != 1:
        return 'bad'
    path.write_text(html.replace('</body>', f'{TAG}</body>'), encoding='utf-8')
    return 'patched'


def main(argv: list[str]) -> int:
    check = '--check' in argv
    targets = [a for a in argv if not a.startswith('-')]
    root = Path(targets[0] if targets else 'site/reports')
    if not root.exists():
        print(f'目录不存在：{root}')
        return 1
    counts = {'patched': 0, 'upgraded': 0, 'skip': 0, 'bad': 0}
    missing: list[str] = []
    for path in sorted(root.glob('*.html')):
        if check:
            ok = TAG in path.read_text(encoding='utf-8')
            counts['skip' if ok else 'bad'] += 1
            if not ok:
                missing.append(path.name)
        else:
            counts[patch(path)] += 1
    if check:
        print(f'{root}：{counts["skip"]} 份已接入，{counts["bad"]} 份缺标记')
    else:
        print(
            f'{root}：本次写入 {counts["patched"]} 份，升级 {counts["upgraded"]} 份，已有 {counts["skip"]} 份，'
            f'结构异常 {counts["bad"]} 份'
        )
    if check and missing:
        print('缺标记：' + '、'.join(missing[:10]) + ('…' if len(missing) > 10 else ''))
        return 1
    return 1 if counts['bad'] else 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
