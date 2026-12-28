#!/usr/bin/env python3
"""Render the user-provided GPT discussion note as a standalone GitHub Pages page."""
from pathlib import Path
import re
import markdown

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SRC = HERE / "gpt-framework.md"
OUT = ROOT / "site" / "notes" / "zijin-gpt-framework-20261228.html"

text = SRC.read_text(encoding="utf-8")
title = "紫金矿业 GPT 讨论整理"
first_h1 = re.search(r"^#\s+(.+)$", text, re.M)
if first_h1:
    title = first_h1.group(1).strip()
    text = text[first_h1.end():].lstrip()

body = markdown.markdown(
    text,
    extensions=["tables", "sane_lists", "nl2br"],
    output_format="html5",
)
body = body.replace(
    '<a href="https://',
    '<a target="_blank" rel="noopener noreferrer" href="https://',
)

html = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="紫金矿业投资框架的外部 AI 讨论整理：Q×(P−C)、权益产量、经营杠杆与反事实检验。">
  <title>{title}</title>
  <style>
    :root {{
      color-scheme: light;
      --ink: #142a2c;
      --muted: #526764;
      --brand: #075a59;
      --line: #d8e1dc;
      --soft: #f3f7f4;
      --warn-bg: #fff8e8;
      --warn-border: #e7cf91;
      --page-bg: #f3f5f1;
    }}
    @media (prefers-color-scheme: dark) {{
      :root {{
        color-scheme: dark;
        --ink: #e8f1ed;
        --muted: #a9bcb6;
        --brand: #78d6c8;
        --line: #2c3b38;
        --soft: #172320;
        --warn-bg: #2e2818;
        --warn-border: #6b5a2e;
        --page-bg: #101412;
      }}
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      color: var(--ink);
      background: var(--page-bg);
      font: 16px/1.75 system-ui, -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif;
    }}
    .topbar {{
      max-width: 56rem;
      margin: 0 auto;
      padding: 1.1rem clamp(1rem, 4vw, 2rem) 0;
    }}
    .back {{
      display: inline-flex;
      gap: .35rem;
      color: var(--brand);
      text-decoration: none;
      font-size: .92rem;
    }}
    main {{
      max-width: 56rem;
      margin: 1rem auto 4rem;
      padding: clamp(1.25rem, 4vw, 3rem);
      background: #fff;
      border: 1px solid var(--line);
      border-radius: 1rem;
    }}
    @media (prefers-color-scheme: dark) {{
      main {{ background: #151d1b; }}
    }}
    h1 {{
      margin: .4rem 0 1.4rem;
      font-size: clamp(1.55rem, 4vw, 2.25rem);
      line-height: 1.3;
      letter-spacing: -.02em;
    }}
    h2 {{
      margin: 2.2rem 0 .9rem;
      padding-bottom: .45rem;
      border-bottom: 1px solid var(--line);
      font-size: 1.32rem;
    }}
    h3 {{ margin: 1.55rem 0 .55rem; font-size: 1.06rem; }}
    p {{ margin: .8rem 0; }}
    ul, ol {{ padding-left: 1.45rem; }}
    li {{ margin: .35rem 0; }}
    strong {{ font-weight: 750; }}
    a {{ color: var(--brand); text-underline-offset: .18em; }}
    blockquote {{
      margin: 1rem 0;
      padding: .85rem 1.1rem;
      border-left: .22rem solid var(--brand);
      background: var(--soft);
      border-radius: 0 .65rem .65rem 0;
    }}
    blockquote p:first-child {{ margin-top: 0; }}
    blockquote p:last-child {{ margin-bottom: 0; }}
    table {{
      width: 100%;
      border-collapse: collapse;
      margin: 1rem 0 1.4rem;
      font-size: .94rem;
      display: block;
      overflow-x: auto;
    }}
    th, td {{
      padding: .58rem .72rem;
      border-bottom: 1px solid var(--line);
      text-align: left;
      vertical-align: top;
    }}
    th {{ background: var(--soft); font-weight: 700; }}
    code {{
      padding: .12rem .32rem;
      border-radius: .3rem;
      background: var(--soft);
      font-size: .9em;
    }}
    .meta {{
      color: var(--muted);
      font-size: .9rem;
      margin-bottom: 1.2rem;
    }}
    .source-warning {{
      margin: 0 0 1.6rem;
      padding: .9rem 1.05rem;
      border: 1px solid var(--warn-border);
      background: var(--warn-bg);
      border-radius: .75rem;
      font-size: .94rem;
    }}
    .footer-nav {{
      margin-top: 2.4rem;
      padding-top: 1.2rem;
      border-top: 1px solid var(--line);
      display: flex;
      flex-wrap: wrap;
      gap: .8rem 1.4rem;
      font-size: .94rem;
    }}
  </style>
</head>
<body>
  <div class="topbar"><a class="back" href="../reports/zijin-mining-601899-20261228.html">← 返回紫金矿业深度研究</a></div>
  <main>
    <p class="meta">外部讨论整理 · 研究日 2026-12-28 · 不构成投资建议</p>
    {body}
    <nav class="footer-nav" aria-label="页脚导航">
      <a href="../reports/zijin-mining-601899-20261228.html">返回完整研究报告</a>
      <a href="https://chatgpt.com/s/t_6b32123a725481919f8bb5a02126dbe9" target="_blank" rel="noopener noreferrer">查看原始 GPT 分享对话</a>
      <a href="../">返回研究档案首页</a>
    </nav>
  </main>
</body>
</html>
"""

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(html, encoding="utf-8")
print(f"wrote {OUT} ({len(html)} chars)")
