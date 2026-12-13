# 发布到 GitHub Pages

每份定稿报告都要进公开档案，发布属于交付的一部分，不是可选项。档案仓库 `TangHuaiZhe/deep-equity-research`，Pages 从 `main` 分支的 `site/` 发布（`.github/workflows/pages.yml`）。档案页 <https://tanghuaizhe.github.io/deep-equity-research/>，单篇网址为 `…/reports/<文件名>`。

## 先确认推送条件

```bash
for d in ~/Dev/deep-equity-research ~/deep-equity-research; do
  [ -d "$d/.git" ] && echo "REPO $d" && git -C "$d" remote -v | head -2
done
gh auth status
```

有仓库且 `gh auth status` 显示已登录账号，就地发布。两者缺一，按「跨环境发布」处理，不要跳过发布，也不要用「文件已生成」交差。

## 一次提交两张改动

1. 网页定稿并跑完 `scripts/validate_report.py`，有未修完的错误先修。
2. 文件名 `<公司拼音>-<证券代码>-<研究日 YYYYMMDD>.html`，与历史一致：`tencent-00700-20261210.html`、`sap-se-20261211.html`、`linglong-tire-601966-20261212.html`。代码保留市场前缀差异（A 股 6 位、港股 5 位）。
3. 同步仓库，避免推到旧版本：
   ```bash
   git -C <repo> fetch origin && git -C <repo> pull --ff-only
   ```
4. 复制网页到 `site/reports/`，再写卡片 JSON（字段见下），执行：
   ```bash
   python3 scripts/archive_card.py --index site/index.html --card card.json
   ```
   脚本把卡片插到清单顶部，遇到同 `href` 已存在会直接报错退出，不重复登记。
5. 网页与卡片放进同一个提交，顺序不能颠倒，否则档案会短时间挂死链：
   ```bash
   git -C <repo> add site/reports/<文件名> site/index.html
   git -C <repo> commit -m "新增<公司>（<代码>）深度研究：网页与档案卡片"
   git -C <repo> push origin main
   ```

## 卡片字段

JSON 对象，除标注可选外都要写，数字与正文完全一致，卡片只做摘要，不改写结论。

| 字段 | 内容 |
|---|---|
| `href` | `reports/<文件名>`，必填且不可重复 |
| `title` | 如「泸州老窖（000568.SZ）深度研究」，多地上市写「福耀玻璃（600660.SH / 3606.HK）深度研究」 |
| `tags` | 3–5 个标签，` · ` 分隔，如「A 股 · 白酒 · 高端消费」 |
| `verdict` | `worth`（值得研究）、`watch`（观察中）、`avoid`（不考虑）、`unrated`（未评级），须与正文投资结论一致 |
| `date_line` | 「研究日 2026-12-13 · 财报截至 2026-09-30 · 币种人民币」 |
| `facts` | 「收盘价 X 元 · 总市值 Y 亿元 · 护城河：没有／比较窄／中等／宽阔（2026-12-13 查询，非实时）」；有 PE、PB 或国有控股标记时补进去 |
| `judgment` | 摘要，2–3 个最有解释力的数字 + 价格判断，与「结论速览」同向 |
| `valuation` | 估值口径与三情景结果，含安全边际要求 |
| `valuation_label` | 可选，默认「估值口径」，用情景列表时写「估值假设」 |
| `scenarios` | 可选，四条左右的字符串数组，渲染为 `ul.scenarios` |
| `footnote` | 可选，情景表下的脚注 |
| `falsify` | 可选，证伪条件摘要 |
| `unverified` | 可选，未核验项摘要 |
| `link_text` | 可选，默认「阅读全文：来源附录、逐期折现与权益桥接、跟踪清单」 |

示例：

```json
{
  "href": "reports/luzhou-laojiao-000568-20261213.html",
  "title": "泸州老窖（000568.SZ）深度研究",
  "tags": "A 股 · 白酒 · 高端消费 · 渠道库存",
  "verdict": "watch",
  "date_line": "研究日 2026-12-13 · 财报截至 2026-09-30 · 币种人民币",
  "facts": "收盘价 118.60 元 · 总市值 1,745.8 亿元 · PE(TTM) 18.4 倍 · 护城河：中等（2026-12-13 14:30+08:00 查询，非实时）",
  "judgment": "毛利率 87.1%、ROE 28.4%，但 2026 年前三季营收同比 −6.2%、合同负债连续两季下滑；基准价值高于现价 9%，未达 25% 折扣门槛。价格判断：观察等待。",
  "valuation": "FCFF 折现，要求 25% 安全边际；基准 1,918 亿元、悲观 1,205 亿元、乐观 2,640 亿元",
  "falsify": "2027 年一季度营收仍负增长且合同负债再降 15% 以上",
  "unverified": "分产品出厂价与终端价差、经销商库存周转"
}
```

## 部署核验

`site/**` 的推送会触发 Actions，通常 30–90 秒。轮询到 200 再交付：

```bash
curl -s -o /dev/null -w "%{http_code}\n" https://tanghuaizhe.github.io/deep-equity-research/reports/<文件名>
curl -s https://tanghuaizhe.github.io/deep-equity-research/ | grep -c "<公司名>"
```

第一条返回 200 且第二条计数 ≥1 才算发布完成。再打开档案页确认卡片排序、结论标签和链接可点。

## 跨环境发布

报告常在云主机生成、仓库和登录状态在本机。按下面走，不要用 GitHub 连接器的 `push_files` 传成品网页——单篇报告 300–600KB，工具参数放不下：

1. 在生成报告的环境用文件上传工具把 HTML 传出去，拿到下载链接。
2. 切换到有仓库和 `gh auth status` 通过的环境，`curl -L -o site/reports/<文件名> <下载链接>` 落地。
3. 继续写卡片、提交、推送、核验。

连接器 `push_files` 只在渲染结果小于约 150KB 时作为兜底，且网页与 `site/index.html` 必须同一次调用提交。

## 失败处理

- **推送被拒（non-fast-forward）**：`git pull --rebase` 后重推。`site/index.html` 冲突时保留对方新增的卡片，再把自己的卡片补到顶部，不要整段覆盖别人的条目。
- **Actions 失败**：看该次 workflow 日志，多为 `site/` 路径写错或 `index.html` 结构被破坏；修正后重新提交，必要时回滚这次提交。
- **超过五分钟仍是 404**：检查 Pages 环境与最近一次部署状态，不要用空提交反复触发。
- **卡片已存在**：说明这篇已登记，核对 `href` 与结论是否一致；内容有更新就重写卡片并单独提交，说明修订了什么。