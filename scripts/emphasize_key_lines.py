#!/usr/bin/env python3
"""给已有报告底稿的结论点位加 `==关键句==` 高亮（幂等，可反复运行）。

只处理三处固定点位，不替作者挑句：
1. 「结论速览」里的 `- **买入本质上是在赌：** …` 第一句；
2. 核心赌注段（`**核心赌注：** …` 或 `核心赌注一句话：…`）的第一句；
3. 护城河定档段（`**护城河档位：X。** …`）紧跟档位之后的那句判断。

句子过长时按分号、再按逗号截到 90/110 字以内的判断片段，不硬塞整段。
其余关键句由作者按 SKILL 规则自行用 == 包住。已含 == 的行跳过。

用法：
    python3 scripts/emphasize_key_lines.py            # 打印将要加高的行
    python3 scripts/emphasize_key_lines.py --write    # 落盘
    python3 scripts/emphasize_key_lines.py --check    # 缺高亮时退出码 1
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

BET_LABEL = re.compile(
    r"^((?:>[ \t]*|-[ \t]*)?)"
    r"(\*\*买入本质上是在赌(?:什么)?：\*\*|\*\*核心赌注：\*\*|核心赌注一句话：)([ \t]*)(.+)$")
BOLD_BET = re.compile(r"^((?:>[ \t]*|-[ \t]*)?)\*\*核心赌注：([^*]+)\*\*(.*)$")
MOAT_LABEL = re.compile(r"^(\*\*护城河档位：.+?。\*\*)(.*)$")
SENTENCE = re.compile(r"[^。！？]*[。！？]")
MIN_LEN = 18


def _accumulate(sentence: str, cap: int, separator: str) -> str:
    """按分隔符逐段累积，取不超过 cap 的最长前缀。"""
    parts = sentence.split(separator)
    if len(parts) == 1:
        return ""
    taken = parts[0]
    for part in parts[1:]:
        candidate = taken + separator + part
        if len(candidate) > cap:
            break
        taken = candidate
    return taken


def _mark_sentence(text: str, cap: int) -> str | None:
    """把 text 开头那句判断包进 == ==，超长则退到分句；不合适返回 None。"""
    lead_match = re.match(r"\s*", text)
    lead = lead_match.group(0) if lead_match else ""
    body = text[len(lead):]
    match = SENTENCE.match(body)
    if not match:
        return None
    sentence = match.group(0)
    tail = body[len(sentence):]
    if "**" in sentence or "|" in sentence:
        return None
    fragment = sentence
    if len(sentence) > cap:
        fragment = _accumulate(sentence.rstrip("。！？"), cap, "；") or _accumulate(
            sentence.rstrip("。！？"), cap, "，")
        if not fragment:
            return None
    if len(fragment) < MIN_LEN:
        return None
    return f"{lead}=={fragment}=={body[len(fragment):]}"


def emphasise_line(line: str) -> str | None:
    if "==" in line:
        return None
    match = BET_LABEL.match(line)
    if match:
        lead, label, space, rest = match.groups()
        marked = _mark_sentence(space + rest, 110)
        return f"{lead}{label}{marked}" if marked else None
    # 「**核心赌注：整句判断**」整体加粗的写法：高亮放在加粗里面
    match = BOLD_BET.match(line)
    if match:
        lead, inner, tail = match.groups()
        marked = _mark_sentence(inner, 110)
        return f"{lead}**核心赌注：{marked}**{tail}" if marked else None
    match = MOAT_LABEL.match(line)
    if match:
        label, rest = match.group(1), match.group(2)
        marked = _mark_sentence(rest, 90)
        return f"{label}{marked}" if marked else None
    return None


def process(path: Path, write: bool) -> list[tuple[int, str]]:
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    changes: list[tuple[int, str]] = []
    for index, line in enumerate(lines):
        body = line.rstrip("\n")
        updated = emphasise_line(body)
        if updated and updated != body:
            changes.append((index + 1, updated))
            lines[index] = updated + "\n"
    if changes and write:
        path.write_text("".join(lines), encoding="utf-8")
    return changes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", nargs="*", type=Path, help="默认 research/*/*/report.md")
    parser.add_argument("--write", action="store_true", help="写入底稿")
    parser.add_argument("--check", action="store_true", help="只检查，缺高亮则退出码 1")
    args = parser.parse_args()
    paths = args.reports or sorted(ROOT.glob("research/*/2*/report.md"))
    pending = 0
    for path in paths:
        changes = process(path, args.write)
        if changes:
            pending += len(changes)
            label = path.relative_to(ROOT)
            for line_no, text in changes[:4]:
                print(f"{label}:{line_no}  {text[:120]}")
    action = "已写入" if args.write else "待写入"
    print(f"{action} {pending} 处高亮，覆盖 {len(paths)} 份底稿")
    return 1 if (args.check and pending) else 0


if __name__ == "__main__":
    raise SystemExit(main())
