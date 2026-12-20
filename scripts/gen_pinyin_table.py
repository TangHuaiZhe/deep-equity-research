#!/usr/bin/env python3
"""生成档案页用的拼音表 site/pinyin.js。

用法：
    python3 scripts/gen_pinyin_table.py            # 写入 site/pinyin.js
    python3 scripts/gen_pinyin_table.py --check    # 只比对，不写文件（测试用）

档案页 site/index.html 用这张表把公司名转成
拼音首字母（gzmt → 贵州茅台）与全拼（guizhoumaotai），支撑模糊搜索和 A–Z 首字母筛选。
表只覆盖 GB2312 一级/二级汉字（公司名用字基本都在里面），多音字把其余读音放进 extra，
前端在搜索时把它们当作候选读音，避免「厦门钨业」只能按 sha 搜到。

数据源是 pypinyin；改表内容（换数据源、扩字符集）后重跑本脚本，site/pinyin.js 跟着更新。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "site" / "pinyin.js"
HEADER = """/* 档案页拼音表：由 scripts/gen_pinyin_table.py 生成，勿手改。
   数据源 pypinyin，覆盖 GB2312 汉字。用途是 site/index.html 的模糊搜索
   （公司名 → 拼音全拼/首字母）与 A–Z 首字母筛选，纯前端使用。
   grouped：主读音 → 汉字串；extra：主读音之外的读音，逗号分隔。 */
window.DER_PINYIN = (function () {
  var grouped = %s;
  var extra = %s;
  var map = {};
  var syllable, chars, i, ch;
  for (syllable in grouped) {
    if (!Object.prototype.hasOwnProperty.call(grouped, syllable)) continue;
    chars = grouped[syllable];
    for (i = 0; i < chars.length; i += 1) map[chars.charAt(i)] = [syllable];
  }
  for (ch in extra) {
    if (!Object.prototype.hasOwnProperty.call(extra, ch)) continue;
    if (!map[ch]) map[ch] = [];
    map[ch] = map[ch].concat(extra[ch].split(","));
  }
  return map;
})();
"""


def gb2312_chars() -> list[str]:
    chars: list[str] = []
    for code in range(0x4E00, 0xA000):
        ch = chr(code)
        try:
            ch.encode("gb2312")
        except UnicodeEncodeError:
            continue
        chars.append(ch)
    return chars


def build() -> str:
    from pypinyin import Style, pinyin

    grouped: dict[str, list[str]] = {}
    extra: dict[str, list[str]] = {}
    for ch in gb2312_chars():
        readings = [r for item in pinyin(ch, style=Style.NORMAL, heteronym=True) for r in item if r]
        readings = [r for r in readings if r.isascii() and r.isalpha()]
        if not readings:
            continue
        # 去重保序：第一条作主读音，其余进 extra
        seen: list[str] = []
        for reading in readings:
            if reading not in seen:
                seen.append(reading)
        primary, rest = seen[0], seen[1:]
        grouped.setdefault(primary, []).append(ch)
        if rest:
            extra[ch] = ",".join(rest)

    import json

    grouped_json = json.dumps(
        {syllable: "".join(chars) for syllable, chars in grouped.items()},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    extra_json = json.dumps(extra, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return HEADER % (grouped_json, extra_json)


def main() -> int:
    parser = argparse.ArgumentParser(description="生成档案页拼音表")
    parser.add_argument("--check", action="store_true", help="只比对现有文件，不写入")
    args = parser.parse_args()

    content = build()
    if args.check:
        current = OUTPUT.read_text(encoding="utf-8") if OUTPUT.is_file() else ""
        if current != content:
            print(f"{OUTPUT.relative_to(ROOT)} 与生成结果不一致，请重跑 scripts/gen_pinyin_table.py", file=sys.stderr)
            return 1
        print(f"{OUTPUT.relative_to(ROOT)} 已是最新")
        return 0

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(content, encoding="utf-8")
    print(f"已写入 {OUTPUT.relative_to(ROOT)}（{len(content.encode('utf-8')) / 1024:.1f} KB）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
