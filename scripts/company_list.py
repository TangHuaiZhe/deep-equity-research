#!/usr/bin/env python3
"""从档案卡片生成 site/companies.html：一页列全所有公司，带搜索与筛选，点名字进该公司的报告。

用法：
    python3 scripts/company_list.py                 # 生成 / 更新 site/companies.html
    python3 scripts/company_list.py --check         # 只比对，与档案不一致时退出码 1
    python3 scripts/company_list.py --index x.html --output y.html

页面按公司名拼音首字母分组（A–Z），每条前面是投资结论图标、名字、五维分数、证券代码，整行链到报告；
顶部一条轻量筛选：搜索（名字／代码／拼音全拼与首字母）、结论、行业、巴菲特体检分数段四组条件叠加，
深链写成 #q=&v=&i=&b=。公司名与行业来自 site/index.html 的卡片，体检分数从各报告的第七章
「五维 xx/100」读，拼音表读 site/pinyin.js，不额外依赖 pypinyin。
archive_card.py 插卡、dedupe_reports.py 去重后都会调用 refresh()。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from market_utils import MARKET_LABELS, MARKET_ORDER, market_value

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INDEX = ROOT / "site" / "index.html"
DEFAULT_OUTPUT = ROOT / "site" / "companies.html"
PINYIN = ROOT / "site" / "pinyin.js"

CARD = re.compile(r'<article class="report-row".*?</article>', re.S)
LINK = re.compile(r'<h3><a href="(reports/[^"]+)"[^>]*>(.*?)</a></h3>', re.S)
NAME = re.compile(r"^\s*([^（(]+?)\s*[（(]([^）)]+)[）)]")
VERDICT = re.compile(r'<span class="verdict verdict--(\w+)">([^<]+)</span>')
INDUSTRY = re.compile(r'data-industry="([a-z]+)"')
INDUSTRY_LABEL = re.compile(r'data-industry-filter="([a-z]+)"[^>]*>([^<]+)<span class="filter-count"')
MARKET_ATTR = re.compile(r'data-markets="([^"]+)"')
ROW_TAGS = re.compile(r'<p class="row-tags">(.*?)</p>', re.S)
TAG = re.compile(r"<[^>]+>")
SCORE = re.compile(r"五维\s*(\d{1,3})\s*/\s*100")

VERDICT_LABELS = {"worth": "值得研究", "watch": "观察中", "avoid": "不考虑", "unrated": "未评级"}
BUFFETT_ALL_HINT = "全部体检分数段（含还没有体检数据的）"
# 分数段沿用 buffett-evaluation 的分档：≥80 符合／70–79 符合（有瑕疵）／55–69 观察／<55 不符合。
# 分数只用于比较排序，闸门才是否决，所以 chip 上只写分数段，不写「符合」「不符合」当结论。
BUCKETS = [
    ("top", "≥80", 80, 101, "五维 80 分以上（四关都通过才算符合；高分也可能因价格关不过写成「好公司，等价格」）"),
    ("good", "70–79", 70, 80, "五维 70–79（四关通过算「符合，有瑕疵」）"),
    ("fair", "55–69", 55, 70, "五维 55–69（观察／一般）"),
    ("low", "<55", 0, 55, "五维 55 分以下（不符合）"),
    ("none", "无体检", None, None, "报告里没有第七章巴菲特标准体检，或分数抽不出来"),
]
BUCKET_LABELS = {key: label for key, label, _, _, _ in BUCKETS}


def bucket_of(score: int | None) -> str:
    if score is None:
        return "none"
    for key, _, low, high, _ in BUCKETS:
        if low is not None and low <= score < high:
            return key
    return "none"

HEAD = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="深度研究档案里的全部公司，按名称拼音排序，可按市场、结论、行业筛选，点名字进入该公司的研究报告。">
  <title>全部公司｜Deep Equity Research（深度股票研究）</title>
  <link rel="stylesheet" href="styles.css?v=20261222b">
<meta name="color-scheme" content="light dark"><meta name="theme-color" content="#f4f1e9" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#101412" media="(prefers-color-scheme: dark)"><link rel="stylesheet" href="index-dark.css?v=20261222a"></head>
<body>
  <header class="site-header">
    <a class="brand" href="./">Deep Equity Research · 深度股票研究</a>
    <nav class="header-links" aria-label="站点导航">
      <a class="home-link" href="./"><span aria-hidden="true">←</span> 研究报告清单</a>
      <a class="home-link" href="industry.html">行业分析</a>
      <a class="home-link" href="tenbagger.html">潜力 10 倍股</a>
      <a class="repo-link" href="https://github.com/TangHuaiZhe/deep-equity-research">GitHub 源码</a>
    </nav>
  </header>

  <main class="home-shell company-shell">
    <h1 class="company-title">全部公司</h1>
    <p class="company-intro">档案里共 %d 家公司，按名称拼音排序。可以按市场、结论、行业、巴菲特体检分数挑，也可以直接搜名字、代码或拼音；A+H 公司会同时出现在 A 股和港股筛选中。点名字进入该公司的深度研究，要看护城河与估值依据回<a href="./">研究报告清单</a>。</p>

    <div class="filter-bar company-filter" id="company-filter">
      <div class="filter-bar__row filter-bar__row--search">
        <div class="filter-search">
          <input type="search" id="company-search" class="filter-search__input" placeholder="搜公司名、代码或拼音：茅台 / 600519 / gzmt" autocomplete="off" autocapitalize="off" spellcheck="false" aria-labelledby="company-search-label">
          <label class="visually-hidden" id="company-search-label" for="company-search">搜索公司</label>
        </div>
        <button type="button" class="filter-clear" id="company-search-clear" hidden>清空搜索</button>
        <p class="filter-status" id="company-status" role="status" aria-live="polite"></p>
      </div>
      <div class="filter-bar__row">
        <p class="filter-bar__label" id="company-market-label">按市场筛选</p>
        <div class="filter-chips" role="group" aria-labelledby="company-market-label">
%s        </div>
      </div>
      <div class="filter-bar__row">
        <p class="filter-bar__label" id="company-verdict-label">按结论筛选</p>
        <div class="filter-chips" role="group" aria-labelledby="company-verdict-label">
%s        </div>
      </div>
      <div class="filter-bar__row">
        <p class="filter-bar__label" id="company-industry-label">按行业筛选</p>
        <div class="filter-chips" role="group" aria-labelledby="company-industry-label">
%s        </div>
      </div>
      <div class="filter-bar__row">
        <p class="filter-bar__label" id="company-buffett-label" title="五维总分 100 分制，分档沿用 buffett-evaluation">按巴菲特体检筛选</p>
        <div class="filter-chips" role="group" aria-labelledby="company-buffett-label">
%s        </div>
      </div>
    </div>
    <p class="filter-empty" id="company-empty" hidden>这个组合下没有公司：把市场、结论、行业或体检分数切回「全部」，或换个搜索词。</p>
"""

TAIL = """  </main>
  <script src="pinyin.js"></script>
  <script>
(function () {
  var bar = document.getElementById('company-filter');
  if (!bar) return;
  var items = [].slice.call(document.querySelectorAll('.company-list > li'));
  var sections = [].slice.call(document.querySelectorAll('.company-group'));
  var status = document.getElementById('company-status');
  var empty = document.getElementById('company-empty');
  var input = document.getElementById('company-search');
  var clearButton = document.getElementById('company-search-clear');
  // pinyin.js 提供汉字 → 读音表；没加载成功时搜索只剩名字与代码，不报错
  var PY = window.DER_PINYIN || null;
  var groups = [
    { key: 'market', attr: 'data-markets', chipAttr: 'data-market-filter', multi: true },
    { key: 'verdict', attr: 'data-verdict', chipAttr: 'data-verdict-filter' },
    { key: 'industry', attr: 'data-industry', chipAttr: 'data-industry-filter' },
    { key: 'buffett', attr: 'data-buffett', chipAttr: 'data-buffett-filter' }
  ];
  // 深链里的短键：q=搜索 m=市场 v=结论 i=行业 b=体检分数段
  var KEYS = { market: 'm', verdict: 'v', industry: 'i', buffett: 'b' };
  var state = { market: 'all', verdict: 'all', industry: 'all', buffett: 'all', q: '', query: '' };
  var chips = [];

  groups.forEach(function (group) {
    group.chips = [].slice.call(bar.querySelectorAll('[' + group.chipAttr + ']'));
    group.totals = {};
    items.forEach(function (item) {
      var raw = item.getAttribute(group.attr) || 'unknown';
      var values = group.multi ? raw.split(',') : [raw];
      values.forEach(function (value) {
        group.totals[value] = (group.totals[value] || 0) + 1;
      });
    });
    group.chips.forEach(function (el) {
      chips.push({ group: group, el: el, value: el.getAttribute(group.chipAttr) });
    });
  });

  function norm(text) {
    return (text || '').toLowerCase().replace(/[^0-9a-z\\u4e00-\\u9fff]/g, '');
  }

  // 多音字把候选读音都算进来：厦门钨业既能按 xmwy 搜到，也能按 smwy
  function pinyinForms(name) {
    var chars = [].slice.call(name || '');
    var combos = [{ py: '', pyi: '' }];
    for (var i = 0; i < chars.length; i += 1) {
      var list = (PY && PY[chars[i]]) || [''];
      var next = [];
      for (var k = 0; k < combos.length; k += 1) {
        for (var r = 0; r < list.length; r += 1) {
          var syllable = list[r];
          next.push({ py: combos[k].py + syllable, pyi: combos[k].pyi + syllable.charAt(0) });
          if (next.length >= 8) break;
        }
        if (next.length >= 8) break;
      }
      combos = next.length ? next : [{ py: '', pyi: '' }];
    }
    var py = [];
    var pyi = [];
    combos.forEach(function (combo) {
      if (combo.py && py.indexOf(combo.py) === -1) py.push(combo.py);
      if (combo.pyi && pyi.indexOf(combo.pyi) === -1) pyi.push(combo.pyi);
    });
    return { py: py, pyi: pyi };
  }

  items.forEach(function (item) {
    var link = item.querySelector('a');
    var nameEl = item.querySelector('.company-name');
    var codeEl = item.querySelector('.company-code');
    var name = nameEl ? nameEl.textContent : (link ? link.textContent : '');
    var code = codeEl ? codeEl.textContent.replace(/\\.[A-Za-z]{1,3}$/, '') : '';
    var forms = pinyinForms(name);
    item.__search = { name: norm(name), code: norm(code), py: forms.py, pyi: forms.pyi };
  });

  function hit(item, query) {
    if (!query) return true;
    var data = item.__search;
    if (!data) return true;
    if (data.name.indexOf(query) !== -1) return true;
    if (data.code.indexOf(query) !== -1) return true;
    var i;
    for (i = 0; i < data.py.length; i += 1) {
      if (data.py[i].indexOf(query) !== -1) return true;
    }
    for (i = 0; i < data.pyi.length; i += 1) {
      if (data.pyi[i].indexOf(query) !== -1) return true;
    }
    return false;
  }

  function matches(item, overrides) {
    for (var i = 0; i < groups.length; i += 1) {
      var group = groups[i];
      var want = overrides && overrides[group.key] !== undefined ? overrides[group.key] : state[group.key];
      if (want !== 'all') {
        var rawValue = item.getAttribute(group.attr) || 'unknown';
        var values = group.multi ? rawValue.split(',') : [rawValue];
        if (values.indexOf(want) === -1) return false;
      }
    }
    return hit(item, state.q);
  }

  function countFor(group, value) {
    var overrides = {};
    overrides[group.key] = value;
    var total = 0;
    items.forEach(function (item) {
      if (matches(item, overrides)) total += 1;
    });
    return total;
  }

  function scopeText() {
    var parts = [];
    groups.forEach(function (group) {
      if (state[group.key] === 'all') return;
      var label = '';
      for (var i = 0; i < group.chips.length; i += 1) {
        var el = group.chips[i];
        if (el.getAttribute(group.chipAttr) === state[group.key]) {
          var copy = el.cloneNode(true);
          var count = copy.querySelector('.filter-count');
          if (count && count.parentNode) count.parentNode.removeChild(count);
          label = (copy.textContent || '').trim();
          break;
        }
      }
      if (label) parts.push(label);
    });
    if (state.query) parts.push('搜索「' + state.query + '」');
    return parts.length ? '（' + parts.join(' · ') + '）' : '';
  }

  function writeHash() {
    var parts = [];
    if (state.query) parts.push('q=' + encodeURIComponent(state.query));
    groups.forEach(function (group) {
      if (state[group.key] !== 'all') parts.push(KEYS[group.key] + '=' + state[group.key]);
    });
    try {
      history.replaceState(null, '', parts.length ? '#' + parts.join('&') : location.pathname);
    } catch (error) {}
  }

  function apply(remember) {
    var visible = 0;
    items.forEach(function (item) {
      var keep = matches(item);
      item.hidden = !keep;
      if (keep) visible += 1;
    });
    sections.forEach(function (section) {
      section.hidden = !section.querySelector('li:not([hidden])');
    });
    chips.forEach(function (chip) {
      var count = countFor(chip.group, chip.value);
      var slot = chip.el.querySelector('.filter-count');
      if (slot) slot.textContent = count;
      var on = state[chip.group.key] === chip.value;
      chip.el.classList.toggle('is-active', on);
      chip.el.setAttribute('aria-pressed', on ? 'true' : 'false');
      var overall = chip.group.totals[chip.value] || 0;
      chip.el.hidden = chip.value !== 'all' && overall === 0;
      chip.el.classList.toggle('is-empty', !on && count === 0 && overall > 0);
    });
    status.textContent = '当前显示 ' + visible + ' 家' + scopeText();
    empty.hidden = visible !== 0;
    if (clearButton) clearButton.hidden = !state.q;
    if (remember) writeHash();
  }

  // 地址栏是唯一真源：首次进入与之后改 hash（手输、前进后退）都走这里
  function applyHash(raw) {
    var hash = (raw || '').replace('#', '');
    var query = '';
    var picked = {};
    if (hash.indexOf('=') !== -1) {
      hash.split('&').forEach(function (pair) {
        var bits = pair.split('=');
        var key = decodeURIComponent(bits[0] || '');
        var value = decodeURIComponent(bits.slice(1).join('=') || '');
        if (key === 'q') {
          query = value;
          return;
        }
        groups.forEach(function (group) {
          if (KEYS[group.key] === key) picked[group.key] = value;
        });
      });
    }
    state.query = query;
    state.q = norm(query);
    groups.forEach(function (group) {
      // 深链里的档位在档案里不存在时退回「全部」，免得一进来就是空清单
      var want = picked[group.key] === undefined ? 'all' : picked[group.key];
      state[group.key] = group.totals[want] ? want : 'all';
    });
  }

  function setQuery(value, remember) {
    state.query = value;
    state.q = norm(value);
    apply(remember);
  }

  applyHash(location.hash);
  if (input && state.query) input.value = state.query;
  apply(false);

  chips.forEach(function (chip) {
    chip.el.addEventListener('click', function () {
      state[chip.group.key] = chip.value;
      apply(true);
    });
  });

  if (input) {
    var composing = false;
    var typingTimer = null;
    input.addEventListener('compositionstart', function () { composing = true; });
    input.addEventListener('compositionend', function () {
      composing = false;
      window.clearTimeout(typingTimer);
      setQuery(input.value, true);
    });
    input.addEventListener('input', function () {
      if (composing) return;
      window.clearTimeout(typingTimer);
      typingTimer = window.setTimeout(function () { setQuery(input.value, true); }, 120);
    });
    input.addEventListener('search', function () {
      if (!composing) setQuery(input.value, true);
    });
  }
  if (clearButton) {
    clearButton.addEventListener('click', function () {
      if (input) {
        input.value = '';
        input.focus();
      }
      setQuery('', true);
    });
  }

  // 页面已经打开后再改 hash 也要重新筛，回退到无条件时回到全量
  window.addEventListener('hashchange', function () {
    applyHash(location.hash);
    if (input) input.value = state.query;
    apply(false);
  });
})();
  </script>
</body>
</html>
"""


def load_pinyin(path: Path = PINYIN) -> dict[str, str]:
    """从 site/pinyin.js 取「汉字 → 主读音」，排序用，多音字只取第一条。"""
    if not path.is_file():
        return {}
    js = path.read_text(encoding="utf-8")
    match = re.search(r"var grouped = (\{.*?\});", js, re.S)
    if not match:
        return {}
    table: dict[str, str] = {}
    for syllable, chars in json.loads(match.group(1)).items():
        for ch in chars:
            table.setdefault(ch, syllable)
    return table


def sort_letter(name: str, table: dict[str, str]) -> tuple[str, str]:
    """返回（首字母, 排序键）。英文名按字母，汉字按拼音，认不出的归到 # 组。"""
    name = name.strip()
    if not name:
        return "#", ""
    parts: list[str] = []
    for ch in name:
        if ch.isascii() and ch.isalnum():
            parts.append(ch.lower())
            continue
        syllable = table.get(ch)
        if syllable:
            parts.append(syllable)
    key = "".join(parts)
    first = key[:1] if key[:1].isalpha() else "#"
    return (first.upper() if first != "#" else "#"), key


def read_score(report_path: Path) -> int | None:
    """从报告第七章取五维总分；旧报告没有这一章就返回 None。"""
    if not report_path.is_file():
        return None
    match = SCORE.search(report_path.read_text(encoding="utf-8"))
    if not match:
        return None
    return int(match.group(1))


# 首页卡片 <article> 开标签上的派生属性，回填时先清旧值再写，保证幂等。
BUFFETT_ATTRS = re.compile(r'\s+data-buffett(?:-score)?="[^"]*"')
MARKET_ATTRS = re.compile(r'\s+data-markets="[^"]*"')
OPEN_TAG = re.compile(r'(<article class="report-row")([^>]*)>')


def buffett_for_href(href: str, reports_dir: Path | None) -> tuple[str, int | None]:
    """按报告文件名取（分档键, 总分）；取不到分数归 none，分数只用于比较不当结论。"""
    score = read_score(reports_dir / Path(href).name) if reports_dir else None
    return bucket_of(score), score


def enrich_index_text(index_text: str, reports_dir: Path | None = None) -> tuple[str, int]:
    """给档案首页每张卡片的开标签补 data-buffett／data-buffett-score。

    分数不进卡片 JSON，和名单页一样从报告第七章读；没有报告或抽不到分数就写
    data-buffett="none"，不写 data-buffett-score。返回（新文本, 发生变化的卡片数）。
    """
    changed = 0

    def repl(match: re.Match) -> str:
        nonlocal changed
        block = match.group(0)
        link = LINK.search(block)
        open_match = OPEN_TAG.match(block)
        if not link or not open_match:
            return block
        bucket, score = buffett_for_href(link.group(1), reports_dir)
        tags_match = ROW_TAGS.search(block)
        market = market_value(
            TAG.sub("", link.group(2)),
            tags_match.group(1) if tags_match else "",
        )
        prefix, old_attrs = open_match.group(1), open_match.group(2)
        attrs = MARKET_ATTRS.sub("", BUFFETT_ATTRS.sub("", old_attrs))
        score_attr = f' data-buffett-score="{score}"' if score is not None else ""
        new_open = (
            f'{prefix}{attrs} data-markets="{market}"'
            f' data-buffett="{bucket}"{score_attr}>'
        )
        if new_open != open_match.group(0):
            changed += 1
        return new_open + block[open_match.end():]

    return CARD.sub(repl, index_text), changed


def sync_index_buffett(index_path: Path, reports_dir: Path | None = None) -> int:
    """回填首页卡片属性并落盘；返回变化卡片数，文件不存在时返回 -1。"""
    index_path = Path(index_path)
    if not index_path.is_file():
        return -1
    reports_dir = reports_dir or index_path.parent / "reports"
    text = index_path.read_text(encoding="utf-8")
    updated, changed = enrich_index_text(text, reports_dir)
    if changed:
        index_path.write_text(updated, encoding="utf-8")
    return changed


def read_cards(
    index_text: str, table: dict[str, str], reports_dir: Path | None = None
) -> list[dict[str, object]]:
    entries: list[dict[str, object]] = []
    seen: set[str] = set()
    for block in CARD.findall(index_text):
        link = LINK.search(block)
        if not link:
            continue
        href, raw_title = link.group(1), TAG.sub("", link.group(2)).strip()
        if href in seen:
            continue
        seen.add(href)
        match = NAME.match(raw_title)
        if match:
            name = match.group(1).strip()
            codes = [code.strip() for code in match.group(2).split("/") if code.strip()]
        else:
            name, codes = raw_title, []
        verdict = VERDICT.search(block)
        industry = INDUSTRY.search(block)
        tags_match = ROW_TAGS.search(block)
        market_match = MARKET_ATTR.search(block)
        if market_match:
            markets = [key for key in market_match.group(1).split(",") if key]
        else:
            markets = market_value(raw_title, tags_match.group(1) if tags_match else "")
        letter, key = sort_letter(name, table)
        score = read_score(reports_dir / Path(href).name) if reports_dir else None
        entries.append(
            {
                "href": href,
                "name": name,
                "code": codes[0] if codes else "",
                "verdict": verdict.group(2) if verdict else "",
                "verdict_key": verdict.group(1) if verdict else "",
                "industry": industry.group(1) if industry else "unknown",
                "markets": markets,
                "market": ",".join(markets),
                "score": score,
                "buffett": bucket_of(score),
                "letter": letter,
                "key": key,
            }
        )
    return entries


def industry_labels(index_text: str) -> dict[str, str]:
    """行业键 → 中文名，直接取档案页筛选条上的标签，保证两页叫法一致。"""
    return {key: label.strip() for key, label in INDUSTRY_LABEL.findall(index_text)}


def market_chips() -> str:
    lines = [
        '          <button type="button" class="filter-chip is-active" data-market-filter="all"'
        ' aria-pressed="true">全部市场<span class="filter-count"></span></button>'
    ]
    for key in MARKET_ORDER:
        lines.append(
            f'          <button type="button" class="filter-chip" data-market-filter="{key}"'
            f' aria-pressed="false">{MARKET_LABELS[key]}<span class="filter-count"></span></button>'
        )
    return "\n".join(lines) + "\n"


def verdict_chips(entries: list[dict[str, object]]) -> str:
    lines = [
        '          <button type="button" class="filter-chip is-active" data-verdict-filter="all"'
        ' aria-pressed="true">全部结论<span class="filter-count"></span></button>'
    ]
    for key in ("worth", "watch", "avoid", "unrated"):
        if not any(entry["verdict_key"] == key for entry in entries):
            continue
        label = VERDICT_LABELS[key]
        lines.append(
            f'          <button type="button" class="filter-chip" data-verdict-filter="{key}"'
            f' aria-pressed="false"><span class="verdict-dot verdict-dot--{key}" aria-hidden="true">'
            f"</span>{label}<span class=\"filter-count\"></span></button>"
        )
    return "\n".join(lines) + "\n"


def buffett_chips(entries: list[dict[str, object]]) -> str:
    present = {str(entry["buffett"]) for entry in entries}
    lines = [
        f'          <button type="button" class="filter-chip is-active" data-buffett-filter="all"'
        f' aria-pressed="true" title="{BUFFETT_ALL_HINT}">全部体检分数<span class="filter-count"></span></button>'
    ]
    for key, label, _, _, hint in BUCKETS:
        if key not in present:
            continue
        lines.append(
            f'          <button type="button" class="filter-chip" data-buffett-filter="{key}"'
            f' aria-pressed="false" title="{hint}">{label}<span class="filter-count"></span></button>'
        )
    return "\n".join(lines) + "\n"


def industry_chips(entries: list[dict[str, object]], labels: dict[str, str]) -> str:
    present: list[str] = []
    for entry in entries:
        key = str(entry["industry"])
        if key not in present:
            present.append(key)
    order = [key for key in labels if key in present]
    order += [key for key in present if key not in labels]
    lines = [
        '          <button type="button" class="filter-chip is-active" data-industry-filter="all"'
        ' aria-pressed="true">全部行业<span class="filter-count"></span></button>'
    ]
    for key in order:
        label = labels.get(key, key)
        lines.append(
            f'          <button type="button" class="filter-chip" data-industry-filter="{key}"'
            f' aria-pressed="false">{label}<span class="filter-count"></span></button>'
        )
    return "\n".join(lines) + "\n"


def render(index_text: str, reports_dir: Path | None = None) -> str:
    table = load_pinyin()
    entries = read_cards(index_text, table, reports_dir)
    entries.sort(key=lambda item: (item["letter"] == "#", item["letter"], item["key"], item["name"]))
    labels = industry_labels(index_text)

    lines = [
        HEAD
        % (
            len(entries),
            market_chips(),
            verdict_chips(entries),
            industry_chips(entries, labels),
            buffett_chips(entries),
        )
    ]
    letter = None
    for entry in entries:
        if entry["letter"] != letter:
            if letter is not None:
                lines.append("      </ul>")
                lines.append("    </section>")
                lines.append("")
            letter = entry["letter"]
            lines.append(
                f'    <section class="company-group" data-letter="{letter}"'
                f' aria-labelledby="company-{str(letter).lower()}">'
            )
            lines.append(f'      <h2 class="company-letter" id="company-{str(letter).lower()}">{letter}</h2>')
            lines.append('      <ul class="company-list">')
        code = f'<span class="company-code">{entry["code"]}</span>' if entry["code"] else ""
        dot = ""
        if entry["verdict_key"] in VERDICT_LABELS:
            label = VERDICT_LABELS[entry["verdict_key"]]
            dot = (
                f'<span class="verdict-dot verdict-dot--{entry["verdict_key"]}"'
                f' role="img" aria-label="{label}" title="{label}"></span>'
            )
        score = ""
        if entry["score"] is not None:
            score = (
                f'<span class="company-score" title="巴菲特标准体检 五维 {entry["score"]}/100">'
                f'{entry["score"]}</span>'
            )
        lines.append(
            f'        <li data-verdict="{entry["verdict_key"] or "unknown"}"'
            f' data-industry="{entry["industry"]}" data-markets="{entry["market"]}"'
            f' data-buffett="{entry["buffett"]}">'
            f'<a href="{entry["href"]}">{dot}'
            f'<span class="company-name">{entry["name"]}</span>{score}{code}</a></li>'
        )
    if letter is not None:
        lines.append("      </ul>")
        lines.append("    </section>")
    lines.append(TAIL.rstrip("\n"))
    return "\n".join(lines) + "\n"


def refresh(index_path: Path = DEFAULT_INDEX, output_path: Path | None = None) -> bool:
    """档案有新卡片时重建名单页；返回是否改动。输出默认落在档案同目录的 companies.html。"""
    if not index_path.is_file():
        return False
    output_path = output_path or index_path.parent / "companies.html"
    text = render(index_path.read_text(encoding="utf-8"), index_path.parent / "reports")
    if output_path.is_file() and output_path.read_text(encoding="utf-8") == text:
        return False
    output_path.write_text(text, encoding="utf-8")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="从档案卡片生成全部公司名单页")
    parser.add_argument("--index", type=Path, default=DEFAULT_INDEX)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--check", action="store_true", help="只比对，不写文件")
    parser.add_argument(
        "--sync-index",
        action="store_true",
        help="只给档案首页 index.html 的卡片回填巴菲特 data-buffett 属性，不重建名单页",
    )
    args = parser.parse_args()

    if args.sync_index:
        changed = sync_index_buffett(args.index, args.index.parent / "reports")
        if changed < 0:
            raise SystemExit(f"找不到 {args.index}")
        print(f"已回填 {args.index} 的巴菲特属性（{changed} 张卡片变化）")
        return 0

    text = render(args.index.read_text(encoding="utf-8"), args.index.parent / "reports")
    if args.check:
        current = args.output.read_text(encoding="utf-8") if args.output.is_file() else ""
        if current != text:
            print(f"{args.output} 与档案不一致，跑 python3 scripts/company_list.py 重建")
            return 1
        print(f"{args.output} 与档案一致（{text.count('<li data-verdict')} 家公司）")
        return 0
    changed = refresh(args.index, args.output)
    print("已重建 " + str(args.output) if changed else f"{args.output} 无需更新")
    return 0


if __name__ == "__main__":
    sys.exit(main())
