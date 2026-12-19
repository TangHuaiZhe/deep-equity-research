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
   脚本把卡片插到清单顶部，遇到同 `href` 已存在会直接报错退出，不重复登记；`verdict_rule` 与 `basis` 四项缺任一、或 `conclusion` 里没有对应标签，同样直接报错。
   **同一家公司重做研究时加 `--replace`**：脚本先删掉这家公司的旧卡片再插入新卡，档案里一家公司只保留一份。旧网页不要顺手留着，档案会重新多个入口。
   ```bash
   python3 scripts/archive_card.py --index site/index.html --card card.json --replace
   ```
   历史遗留的重复（同一证券代码多张卡片、多个网页）用 `scripts/dedupe_reports.py` 收敛：默认保留研究日最新一份，可用 `--keep 600887=20261216` 指定保留哪一版，先跑 `--dry-run` 看计划。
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
| `industry` | 行业分档键，档案页行业筛选条按它归档：`semiconductor`（半导体）、`electronics`（电子与通信）、`consumer`（消费）、`auto`（汽车与零部件）、`manufacturing`（高端制造与自动化）、`power`（电力与公用事业）、`materials`（能源与材料）、`healthcare`（医药与医疗）、`internet`（互联网与软件）、`packaging`（包装与轻工）、`newenergy`（新能源与电池）、`logistics`（物流与运输）。`--list-industries` 列出当前可选的键与中文名 |
| `verdict` | `worth`（值得研究）、`watch`（观察中）、`avoid`（不考虑）、`unrated`（未评级），须与正文投资结论一致 |
| `verdict_rule` | 结论由哪条规则得出：`price-pass`（现价低于最高观察市值）、`price-gap`（低于基准价值但未达安全边际门槛）、`price-premium`（高于基准价值）、`governance`（已核实主动交易只有减持等治理否决）、`no-valuation`（现金流不可折现）。与 `verdict` 一一对应，见下节映射表 |
| `basis.price` | 价格一侧的判定原文：基准情景权益价值、总市值、安全边际门槛与最高观察市值、现价比上限高或低多少 |
| `basis.quality` | 生意质量初筛三条线（五年 ROIC 对资本成本、五年累计自由现金流率、净现比与一美元检验）的结果，写通过几条、红旗在哪，带数字 |
| `basis.governance` | 治理筛选结果：覆盖期与已执行的内部人主动交易、覆盖是否足够、是否触发否决 |
| `basis.conclusion` | 一句话结论，必须含「值得研究」「观察中」「不考虑」三者之一，说明是三条里的哪一条起决定作用 |
| `basis.price_tag` | 可选，只在 `verdict_rule=governance` 时必填：价格一侧的标签（价格通过／折价不足／价格溢价／无法估值），避免用治理否决掩盖价格结论 |
| `date_line` | 「研究日 2026-12-13 · 财报截至 2026-09-30 · 币种人民币」 |
| `facts` | 「收盘价 X 元 · 总市值 Y 亿元 · 护城河：没有／比较窄／中等／宽阔（2026-12-13 查询，非实时）」；有 PE、PB 或国有控股标记时补进去。护城河档位是必填项，卡片 `data-moat` 由它解析，`--list-moats` 列出四档键与中文名 |
| `judgment` | 摘要，2–3 个最有解释力的数字 + 价格判断，与「结论速览」同向 |
| `valuation` | 估值口径与三情景结果，含安全边际要求 |
| `valuation_label` | 可选，默认「估值口径」，用情景列表时写「估值假设」 |
| `scenarios` | 可选，四条左右的字符串数组，渲染为 `ul.scenarios` |
| `footnote` | 可选，情景表下的脚注 |
| `falsify` | 可选，证伪条件摘要 |
| `unverified` | 可选，未核验项摘要 |
| `link_text` | 可选，默认「阅读全文：来源附录、逐期折现与权益桥接、跟踪清单」 |

## 结论依据怎么写

卡片上的「值得研究／观察中／不考虑」是三个可复算的结论，不是一个形容词。`basis` 四项按固定顺序写：生意质量初筛 → 价格 → 治理筛选 → 一句话结论。读者只看卡片就要能回答「为什么是这三个标签里的这一个」。

| 判定路径 | 条件 | 卡片标签 |
|---|---|---|
| `price-pass` | 现价不高于基准价值 ×（1 − 安全边际要求），即低于最高观察市值 | 值得研究 |
| `price-gap` | 现价低于基准价值，但高于最高观察市值 | 观察中（等待更好价格） |
| `price-premium` | 现价高于基准价值，连基准都不到 | 不考虑（缺乏吸引力） |
| `governance` | 覆盖足以判断，且实控人、控股股东及其一致行动人或已核实的内部人主动交易只有减持、无增持 | 不考虑（治理否决，与价格无关） |
| `no-valuation` | 自由现金流为负或缺少可复算输入，暂不折现 | 按生意质量与治理定性给出，并在结论里写明无法估值 |

写法要求：

- 三条各自独立判断，不互相替代。治理否决时价格结论照样写出，用 `basis.price_tag` 标；价格溢价时治理结论照样写出，别用「治理也没问题」冲淡价格。
- 数字与正文第六章估值及第七章结论一致，安全边际门槛写清 20%／25%／30%／40%，最高观察市值与基准价值由同一模型算出，不用每股价格作比较口径。
- 多地上市的标的（A+H、A+D、美股）分别写两地结论；标签取最有利市场的结论，并在 `basis.price` 里写清另一地差多少。按报价合计只用于并购或整体收购视角。
- 历史卡片与现行规则冲突时（例如报告正文写「等待更好价格」而现价已高于基准价值），按规则改标签，同时把依据写进 `basis`，并在提交信息里说明改了哪几张、为什么。
- 档位与依据是两件事：护城河档位写在 `facts`，结论依据不重复它。

## 护城河档位怎么写

护城河只有一个字段，就是 `facts` 里的「护城河：没有／比较窄／中等／宽阔」，档案页据此生成卡片上的 `data-moat`（`none`、`narrow`、`medium`、`wide`），不另开 `moat` 字段，避免同一事实在卡片上写两遍、改档时漏改一处。档位口径按 [SKILL.md](../SKILL.md) 的定档四步（机制、定价权、资本回报、方向）：

- 四档只认这四个词，写成「较宽」「一般」「强」之类插卡会直接报错退出。历史卡片里带「（2026-12-17 复核由「中等」下调）」这类括注可以保留，解析取「护城河：」后的第一个档位词。
- 复核改档时同时改 `facts` 与正文第二章的档位句，卡片上的 `data-moat` 由脚本重新解析，不要手改属性。
- 新增或改档位名要同时改 `scripts/archive_card.py` 的 `MOATS`、`site/index.html` 护城河筛选条的按钮、`tests/test_archive_card.py` 的一致性检查三处，跑 `python3 -m unittest discover -s tests` 通过后再用。筛选条只显示档案里已有报告的档位。

## 行业归类怎么写

`industry` 决定档案页行业筛选条的归属，一个标的只进一档，按主营收入占比最高的业务归类，不分上市地：中芯国际的 A 股与 H 股、腾讯的港股都按生意归类，不按交易市场。两条边界要写清：

- 跨两档的标的按「卖什么」而不是「卖给谁」归类。三花智控的制冷部件大头卖给空调厂、热管理卖给车厂，归「汽车与零部件」是因为第二曲线与估值驱动在那儿；宁德时代的电池卖给车厂，但储能也是主业，归「新能源与电池」。
- 拿不准时选更宽的一档，先不新造键。要新增行业，同时改 `scripts/archive_card.py` 的 `INDUSTRIES`、`site/index.html` 行业筛选条的按钮、`tests/test_archive_card.py` 的一致性检查三处，跑 `python3 -m unittest discover -s tests` 通过后再用。筛选条只显示档案里已有报告的档位，新键可以先加、等第一篇报告落地后自动出现。

## 示例

```json
{
  "href": "reports/luzhou-laojiao-000568-20261211.html",
  "title": "泸州老窖（000568.SZ）深度研究",
  "tags": "A 股 · 浓香白酒 · 国窖 1573 · 渠道改革",
  "industry": "consumer",
  "verdict": "watch",
  "date_line": "研究日 2026-12-11 · 财报截至 2025-12-31 · 币种人民币",
  "facts": "收盘价 90.65 元 · 总市值 1,334.28 亿元 · 护城河：中等（2026-12-11 10:50 查询，非实时）",
  "judgment": "品牌与窖池资源；2021-2025 年 ROE 21.76%-32.00%，毛利率稳在 85% 以上，先款后货。但 2025 年收入 -17.52%，现价高于 20% 安全边际上限，隐含安全边际仅约 10.3%。价格判断：等待更好价格。",
  "valuation": "FCFF 折现，要求 20% 安全边际；以基准情景 FCFF 折现权益价值为安全边际基准",
  "verdict_rule": "price-gap",
  "basis": {
    "price": "基准权益价值 1,487.4 亿元，比总市值 1,334.3 亿元高 11.5%；要求 20% 安全边际，最高观察市值 1,189.9 亿元，现价仍比上限高 12.1%。",
    "quality": "2021-2025 年 ROE 21.76%-32.00%、毛利率稳在 85% 以上，但 2025 年收入 -17.52%。",
    "governance": "控股股东 0.5-1.0 亿元增持处于计划阶段，观察期无主动减持，未触发。",
    "conclusion": "→ 观察中：折价 11.5%、实际安全边际 10.3%，未达 20% 门槛。"
  },
  "falsify": "国窖 1573 批价连续两个报告期下穿出厂价且未回稳；或合同负债连续两期下降、CFO/归母净利润低于 0.7",
  "unverified": "渠道库存绝对水平、经销商数量净变化"
}
```
