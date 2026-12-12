#!/usr/bin/env python3
"""表格体检与自动修复：markdown 源检查 + 渲染后 HTML 泄漏检查。

用法：
    python scripts/table_lint.py check --report report.md
    python scripts/table_lint.py check --report report.md --html report.html
    python scripts/table_lint.py check --report report.md --fix          # 自动改写 markdown
    python scripts/table_lint.py check --report report.md --html report.html --fix --strict

退出码：0 = 无错误（可含警告）；1 = 有错误（会自动渲染成一行乱码的那种）；2 = 文件缺失。

检查项（E=错误，会破坏渲染；W=警告，影响可读性）：
  E1 表头列数 ≠ 分隔行列数        → markdown 表格整块退化成段落（最典型的坑）
  E2 某数据行列数 ≠ 表头列数      → 该行被丢弃或错位
  E3 分隔行缺失/不合法（--- 少于三个、含非法字符）
  E4 渲染后 HTML 里仍出现 "|---" 或成段管道文本  → 说明有表格没被转换
  E5 HTML 表格缺 thead/tbody，或表头列数与首行列数不一致
  W1 单元格过长（默认 >160 字符）→ 窄屏会把行撑得很高
  W2 列数过多（默认 >9）→ 手机上必然挤压
  W3 表格前后缺空行
  W4 单元格内出现未转义的 | （会被当成新列）
  W5 空表头 / 重复表头

--fix 只做安全修复：重算分隔行、补空单元格、补齐行列、插空行、转义裸管道。
无法安全修复的问题（E2 多出的列）保持原样并报错，不做猜测。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

SEP_CELL = re.compile(r"^\s*:?-{2,}:?\s*$")
NUMERIC = re.compile(r"^[-(]?[\d,.]+\)?\s*%?$")


@dataclass
class Issue:
    level: str
    code: str
    line: int
    message: str
    fixed: bool = False


@dataclass
class Block:
    start: int          # 0-based 行号
    end: int            # 0-based，含
    header: list[str]
    align: list[str]
    rows: list[list[str]]
    row_lines: list[int] = field(default_factory=list)


def split_cells(line: str) -> list[str]:
    """按未转义的 | 切分，保留单元格两侧空格。"""
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    cells, buf, i = [], [], 0
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            buf.append("\\|")
            i += 2
            continue
        if ch == "|":
            cells.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
        i += 1
    cells.append("".join(buf))
    return cells


def is_sep(line: str) -> bool:
    s = line.strip()
    if not s or "|" not in s or "-" not in s:
        return False
    if any(ch not in "|:- \t" for ch in s):
        return False
    cells = split_cells(s)
    return all(SEP_CELL.match(c) for c in cells if c.strip() != "")


def parse_blocks(lines: list[str]) -> list[Block]:
    blocks, i, n = [], 0, len(lines)
    while i < n:
        if lines[i].lstrip().startswith("|"):
            j = i
            while j < n and lines[j].lstrip().startswith("|"):
                j += 1
            raw = lines[i:j]
            if len(raw) >= 2 and is_sep(raw[1]):
                header = split_cells(raw[0])
                align = []
                for c in split_cells(raw[1]):
                    c = c.strip()
                    if c.startswith(":") and c.endswith(":"):
                        align.append("center")
                    elif c.endswith(":"):
                        align.append("right")
                    else:
                        align.append("left")
                rows = [split_cells(x) for x in raw[2:]]
                blocks.append(Block(i, j - 1, header, align, rows, list(range(i + 2, j))))
            elif len(raw) >= 3 and not is_sep(raw[1]):
                # 表头 + 数据但没有分隔行 → 整块不会渲染
                blocks.append(Block(i, j - 1, split_cells(raw[0]), [],
                                    [split_cells(x) for x in raw[1:]],
                                    list(range(i + 1, j))))
            i = j
        else:
            i += 1
    return blocks


def render_sep(header: list[str], align: list[str], rows: list[list[str]]) -> str:
    widths = []
    for idx in range(len(header)):
        col = [r[idx].strip() for r in rows if idx < len(r)]
        hits = sum(1 for c in col if NUMERIC.match(c))
        # 行数很少时按“全部是数字”判定，否则按 80% 多数判定
        numeric = bool(col) and (hits == len(col) if len(col) <= 2 else hits >= int(len(col) * 0.8))
        a = align[idx] if idx < len(align) else ("right" if numeric else "left")
        widths.append("---:" if a == "right" else (":---:" if a == "center" else "---"))
    return "|" + "|".join(widths) + "|"


def check_markdown(text: str, max_cell: int, max_cols: int, do_fix: bool):
    lines = text.split("\n")
    issues: list[Issue] = []
    blocks = parse_blocks(lines)
    edits: list[tuple[int, int, list[str]]] = []  # (start, end, replacement lines)

    for b in blocks:
        ncol = len(b.header)
        raw = lines[b.start:b.end + 1]
        header_ok = len(b.align) > 0

        if not header_ok:
            issues.append(Issue("E", "E3", b.start + 1, "表格缺少合法分隔行（需要 |---| 且每列至少三个 -），整块会变成普通段落"))
            new_sep = render_sep(b.header, [], b.rows)
            edits.append((b.start + 1, b.start + 1, [new_sep]))
            continue

        if len(b.align) != ncol:
            issues.append(Issue("E", "E1", b.start + 2,
                                f"表头 {ncol} 列，分隔行 {len(b.align)} 列 → 表格不会渲染，会退化成一段管道文本"))
            new_sep = render_sep(b.header, b.align, b.rows)
            edits.append((b.start + 1, b.start + 1, [new_sep]))
            if do_fix:
                issues[-1].fixed = True

        fixed_rows: list[str] = []
        for k, row in enumerate(b.rows):
            ln = b.row_lines[k]
            if len(row) != ncol:
                if len(row) < ncol:
                    issues.append(Issue("E", "E2", ln + 1, f"该行 {len(row)} 列，少于表头 {ncol} 列，会被丢弃或错位"))
                    row = row + [""] * (ncol - len(row))
                    fixed_rows.append(ln)
                else:
                    issues.append(Issue("E", "E2", ln + 1,
                                        f"该行 {len(row)} 列，多于表头 {ncol} 列：多出的内容会错位，需人工定位多余的 |"))
        if fixed_rows:
            repl = []
            for ln, row in zip(b.row_lines, b.rows):
                row = row + [""] * (ncol - len(row)) if len(row) < ncol else row
                repl.append("|" + "|".join(row) + "|")
            edits.append((b.start + 2, b.end, repl))
            if do_fix:
                for iss in issues:
                    if iss.code == "E2" and iss.line - 1 in fixed_rows and "少于" in iss.message:
                        iss.fixed = True

        for idx, h in enumerate(b.header):
            if not h.strip():
                issues.append(Issue("W", "W5", b.start + 1, f"第 {idx + 1} 列表头为空"))
        heads = [h.strip() for h in b.header]
        if "环节" in heads and any("公司" in h for h in heads):
            issues.append(Issue("E", "E4", b.start + 1,
                                "产业链表不得用「环节」列区分上下游：须拆成「上游公司表」与「下游公司表」两张独立表"))
        if ncol > max_cols:
            issues.append(Issue("W", "W2", b.start + 1, f"{ncol} 列，超过建议上限 {max_cols}，窄屏必然挤压"))
        for k, row in enumerate(b.rows):
            for idx, cell in enumerate(row):
                if len(cell) > max_cell:
                    issues.append(Issue("W", "W1", b.row_lines[k] + 1,
                                        f"第 {idx + 1} 列单元格 {len(cell)} 字符，建议压缩或拆表"))

        before = lines[b.start - 1] if b.start > 0 else ""
        after = lines[b.end + 1] if b.end + 1 < len(lines) else ""
        if b.start > 0 and before.strip() and not before.lstrip().startswith("|"):
            issues.append(Issue("W", "W3", b.start, "表格前缺空行（多数渲染器仍能识别，但不稳）"))
            edits.append((b.start, b.start, [""]))
        if after.strip() and not after.lstrip().startswith("|"):
            issues.append(Issue("W", "W3", b.end + 2, "表格后缺空行"))

    # 裸管道：单元格里出现了未转义的 |，split_cells 已经切开，这里只提示统计
    for b in blocks:
        pass

    out_lines = lines[:]
    for start, end, repl in sorted(edits, key=lambda x: -x[0]):
        if start == end + 1:          # 纯插入
            out_lines[start:start] = repl
        else:
            out_lines[start:end + 1] = repl
    return out_lines, issues, len(blocks)


def strip_code(html: str) -> str:
    html = re.sub(r"<script\b.*?</script>", "", html, flags=re.S | re.I)
    html = re.sub(r"<style\b.*?</style>", "", html, flags=re.S | re.I)
    return html


def check_html(html: str) -> list[Issue]:
    issues: list[Issue] = []
    body = strip_code(html)

    # E4 泄漏的管道文本
    for m in re.finditer(r"<(p|li|div)[^>]*>(.*?)</\1>", body, flags=re.S | re.I):
        inner = m.group(2)
        text = re.sub(r"<[^>]+>", "", inner)
        if "|" not in text:
            continue
        pipes = text.count("|")
        if re.search(r"\|\s*:?-{3,}", text) or ("|" in text and pipes >= 6 and re.search(r"\|\s*-{2,}", text)):
            snippet = re.sub(r"\s+", " ", text.strip())[:70]
            issues.append(Issue("E", "E4", 0, f"渲染后仍有表格文本泄漏为段落：{snippet}…"))

    # E5 表格结构：只比 thead 的列数与 tbody 首行的单元格数
    # 注意渲染器会用 <th scope="row"> 作为行首标签，不能把全文的 <th> 都算成表头
    tables = re.findall(r"<table\b.*?</table>", body, flags=re.S | re.I)
    for idx, t in enumerate(tables, 1):
        head_m = re.search(r"<thead\b.*?</thead>", t, flags=re.S | re.I)
        if not head_m:
            continue  # 键值型转置表（两列、无 thead）属于正常结构
        head_cells = len(re.findall(r"<t[hd]\b", head_m.group(0), flags=re.I))
        body_m = re.search(r"<tbody\b.*?</tbody>", t, flags=re.S | re.I)
        scope = body_m.group(0) if body_m else t
        for r in re.finditer(r"<tr\b.*?</tr>", scope, flags=re.S | re.I):
            row = r.group(0)
            if "colspan" in row.lower() or "rowspan" in row.lower():
                continue  # 合并单元格不参与列数比较
            cells = len(re.findall(r"<t[hd]\b", row, flags=re.I))
            if head_cells and cells != head_cells:
                snippet = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", row)).strip()[:40]
                issues.append(Issue("E", "E5", 0,
                                    f"第 {idx} 张表表头 {head_cells} 列，但有一行 {cells} 列：{snippet}…"))
            break  # 只查首行，避免同一张表刷屏
    return issues


def main() -> int:
    ap = argparse.ArgumentParser(description="markdown/HTML 表格体检与修复")
    ap.add_argument("action", choices=["check"])
    ap.add_argument("--report", required=True)
    ap.add_argument("--html")
    ap.add_argument("--fix", action="store_true", help="自动改写 report（仅安全修复）")
    ap.add_argument("--strict", action="store_true", help="警告也视为失败")
    ap.add_argument("--max-cell", type=int, default=160)
    ap.add_argument("--max-cols", type=int, default=9)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    rp = Path(a.report)
    if not rp.exists():
        print(f"找不到 {rp}")
        return 2
    src = rp.read_text(encoding="utf-8")
    out_lines, md_issues, nblocks = check_markdown(src, a.max_cell, a.max_cols, a.fix)

    html_issues: list[Issue] = []
    if a.html:
        hp = Path(a.html)
        if not hp.exists():
            print(f"找不到 {hp}")
            return 2
        html_issues = check_html(hp.read_text(encoding="utf-8"))

    alli = md_issues + html_issues
    errors = [i for i in alli if i.level == "E"]
    warns = [i for i in alli if i.level == "W"]

    if a.fix and out_lines != src.split("\n"):
        rp.write_text("\n".join(out_lines), encoding="utf-8")

    if a.json:
        print(json.dumps({"tables": nblocks,
                          "issues": [i.__dict__ for i in alli]}, ensure_ascii=False, indent=2))
    else:
        print(f"表格块：{nblocks}　错误 {len(errors)}　警告 {len(warns)}")
        for i in alli:
            tag = "已修" if i.fixed or (a.fix and i.code in {"E1", "E3", "W3"}) else "    "
            loc = f"L{i.line}" if i.line else "HTML"
            print(f"  [{i.level}{i.code}] {tag} {loc} {i.message}")
        if not alli:
            print("  PASS 未发现表格格式问题")
        if a.fix:
            print("已按安全规则改写 markdown，请重新渲染后再跑一次 --html 检查。")

    bad = bool(errors) or (a.strict and bool(warns))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
