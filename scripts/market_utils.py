"""上市地识别：A 股、港股、美股；A+H 等多地上市会同时返回多个键。"""

from __future__ import annotations

import re

MARKET_ORDER = ("a", "hk", "us")
MARKET_LABELS = {
    "a": "A 股",
    "hk": "港股",
    "us": "美股",
    "other": "其他市场",
}

_A_SUFFIXES = {"SH", "SZ", "BJ"}
_HK_SUFFIXES = {"HK"}
_US_SUFFIXES = {"N", "O", "US", "NYSE", "NASDAQ", "AMEX"}
_CODE_SUFFIX = re.compile(r"\.([A-Za-z]{1,5})(?![A-Za-z0-9])")
_A_TEXT = re.compile(r"A\s*股|创业板|科创板|北交所|沪深")
_HK_TEXT = re.compile(r"港\s*股|H\s*股|A\s*\+\s*H")
_US_TEXT = re.compile(r"美\s*股|纳斯达克|纽交所|NYSE|NASDAQ")


def market_keys(title: str = "", tags: str = "") -> list[str]:
    """从标题代码和首列标签判断上市地。

    代码后缀是主依据；没有可靠后缀时（如 DRS）再用标签里的「美股／H 股」等文案。
    德国 DAX 等不在本次三个筛选中的市场返回 ``other``，仍保留在「全部」里。
    """
    text = f"{title or ''}\n{tags or ''}"
    markets: set[str] = set()

    for suffix in _CODE_SUFFIX.findall(title or ""):
        key = suffix.upper()
        if key in _A_SUFFIXES:
            markets.add("a")
        elif key in _HK_SUFFIXES:
            markets.add("hk")
        elif key in _US_SUFFIXES:
            markets.add("us")

    # A+H 文案可能只写在标签里；代码齐全时这些正则也不会产生误判。
    if _A_TEXT.search(text):
        markets.add("a")
    if _HK_TEXT.search(text):
        markets.add("hk")
    if _US_TEXT.search(text):
        markets.add("us")

    if not markets:
        return ["other"]
    return [key for key in MARKET_ORDER if key in markets]


def market_value(title: str = "", tags: str = "") -> str:
    """返回写到 data-markets 上的逗号分隔值，例如 ``a,hk``。"""
    return ",".join(market_keys(title, tags))
