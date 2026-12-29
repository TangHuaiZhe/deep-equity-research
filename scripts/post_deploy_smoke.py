#!/usr/bin/env python3
"""发布后冒烟检查：抓取线上报告（或读取本地 HTML）并运行估值门禁。

用法：
  python3 scripts/post_deploy_smoke.py cloudflare-net-20261227.html
  python3 scripts/post_deploy_smoke.py https://.../reports/example.html
  python3 scripts/post_deploy_smoke.py site/reports/example.html

只依赖标准库；警告默认不阻断，加 --strict-warnings 后与错误一样返回非零。
"""

from __future__ import annotations

import argparse
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from site_audit import Issue, audit_html  # noqa: E402

DEFAULT_REPORT_BASE = "https://tanghuaizhe.github.io/deep-equity-research/reports/"
LIMITED_DELIVERY_RE = re.compile(
    r'<aside[^>]*class="[^"]*\blimitations\b[^"]*"[^>]*>.*?受限交付',
    re.S,
)
NO_VALUATION_RE = re.compile(
    r"(?:未建立(?:可靠)?\s*FCFF|未执行\s*FCFF|缺少(?:可核验机构预测和)?可靠\s*FCFF"
    r"|无法可靠预测未来\s*FCFF|不(?:输出|给出)内在价值(?:和|与)目标价"
    r"|暂不输出伪精确目标价)",
    re.S,
)


def _read_target(target: str, timeout: float) -> tuple[str, str]:
    local_path = Path(target)
    if local_path.exists():
        return local_path.name, local_path.read_text(encoding="utf-8")

    if target.startswith(("http://", "https://")):
        url = target
        name = Path(urllib.parse.urlparse(url).path).name or "remote-report.html"
    else:
        name = target
        url = urllib.parse.urljoin(DEFAULT_REPORT_BASE, target)

    separator = "&" if urllib.parse.urlparse(url).query else "?"
    url = f"{url}{separator}_smoke={int(time.time())}"
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "deep-equity-research-post-deploy-smoke/1.0",
            "Cache-Control": "no-cache",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            if response.status != 200:
                raise RuntimeError(f"HTTP {response.status}")
            doc = response.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        raise RuntimeError(f"抓取失败：{url}: {error}") from error
    return name, doc


def smoke_target(target: str, timeout: float = 20.0) -> tuple[str, list[Issue]]:
    name, doc = _read_target(target, timeout)
    checked, issues = audit_html(name, doc)
    limited_without_valuation = bool(
        LIMITED_DELIVERY_RE.search(doc) and NO_VALUATION_RE.search(doc)
    )
    if not checked and not limited_without_valuation:
        issues.append(
            Issue(
                "error",
                "SMOKE_NO_VALUATION_CHART",
                "未找到可审计的“公司市值与内在价值”图表；新报告应检查渲染是否完整",
            )
        )
    elif not checked and limited_without_valuation:
        issues.append(
            Issue(
                "warning",
                "SMOKE_LIMITED_DELIVERY",
                "受限交付报告未生成估值图表；已确认页面显式披露无法可靠折现的原因",
            )
        )
    return name, issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("targets", nargs="+", help="报告文件名、本地路径或完整 URL")
    parser.add_argument("--timeout", type=float, default=20.0, help="单个 URL 超时秒数")
    parser.add_argument(
        "--strict-warnings", action="store_true", help="警告也视为冒烟失败"
    )
    args = parser.parse_args(argv)

    failed = False
    for target in args.targets:
        try:
            name, issues = smoke_target(target, args.timeout)
        except RuntimeError as error:
            failed = True
            print(f"FAIL {target}: {error}")
            continue

        errors = [issue for issue in issues if issue.severity == "error"]
        warnings = [issue for issue in issues if issue.severity == "warning"]
        for issue in errors:
            print(f"ERROR {name} [{issue.code}] {issue.message}")
        for issue in warnings:
            print(f"WARN  {name} [{issue.code}] {issue.message}")

        blocking = errors or (args.strict_warnings and warnings)
        if blocking:
            failed = True
            print(f"FAIL {name}: 错误 {len(errors)} 条，警告 {len(warnings)} 条")
        else:
            print(f"PASS {name}: 错误 0 条，警告 {len(warnings)} 条")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
