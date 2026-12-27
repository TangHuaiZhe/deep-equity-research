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

1. 网页定稿并跑完 `scripts/validate_report.py`，有未修完的错误先修。网页放进 `site/reports/` 后再跑 `PYTHONPATH=tests:scripts python3 -m unittest discover -s tests -q` 和 `python3 scripts/site_audit.py site`：测试覆盖估值单位、概率加权、最高观察市值公式、结论/图表/证据索引一致、负悲观情景措辞与折现明细单位，有 error 先修；GitHub Actions 部署前也会强制执行同一门禁。
2. 文件名 `<公司拼音>-<证券代码>-<研究日 YYYYMMDD>.html`，与历史一致：`tencent-00700-20261210.html`、`sap-se-20261211.html`、`linglong-tire-601966-20261212.html`。代码保留市场前缀差异（A 股 6 位、港股 5 位）。
3. 同步仓库，避免推到旧版本：
   ```bash
   git -C <repo> fetch origin && git -C <repo> pull --ff-only
   ```
4. 复制网页到 `site/reports/`，再写卡片 JSON（字段见下），执行：
   ```bash
   python3 scripts/archive_card.py --index site/index.html --card card.json
   ```
   脚本把卡片插到清单顶部（紧凑行形态）；遇到同 `href` 已存在会直接报错退出，不重复登记；`verdict_rule` 与 `basis` 四项缺任一、或 `conclusion` 里没有对应标签，同样直接报错。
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
6. 等 Pages 部署完成后，对线上报告跑发布后冒烟检查（CDN 未刷新时可稍等后重试）：
   ```bash
   python3 scripts/post_deploy_smoke.py <报告文件名>.html
   ```
   冒烟脚本会抓取线上 HTML 并复用估值门禁，核对图表、结论、证据单位、敏感性量级和折现桥接；返回非零时不要把该链接当作已验证发布。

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

## 档案页的搜索与首字母

档案页 <https://tanghuaizhe.github.io/deep-equity-research/> 顶部有搜索框和 A–Z 首字母条，和行业、护城河、结论三条筛选条共用一套状态机，条件全部叠加，深链写成 `#q=&l=&i=&m=&v=`（`q` 搜索词、`l` 首字母 `a`–`z`、`i` 行业、`m` 护城河、`v` 结论）。

- 搜索口径：中文名、证券代码（`600519`、`600519.SH` 都能命中，`SH`／`SZ`／`HK` 这类市场后缀不参与匹配）、拼音全拼（`maotai`）、拼音首字母（`gzmt`，允许漏字如 `gzt`）、标题里的描述与行业名。命中多条时按「全名／首字母 > 代码 > 全拼 > 描述」排序，清空搜索立即回到按发布时间的原顺序。
- 索引来自卡片标题 `<公司名>（<代码>）`，在前端解析，卡片 JSON 不用为搜索加字段；`tests/test_archive_card.py` 会检查每张卡片标题都带「名字（代码）」，改标题格式前先想清楚搜索与首字母会一起断。
- 首字母取公司名第一个字的拼音首字母；多音字把候选读音一起保留，所以「厦门钨业」按 `xmwy` 与 `smwy` 都能搜到。没有公司的字母淡化且点不动，A–Z 位置固定，不留空档。
- 拼音表 `site/pinyin.js` 是生成物（覆盖 GB2312 汉字、约 48 KB），由 `scripts/gen_pinyin_table.py` 产出，数据源 `pypinyin`。要换数据源或扩字符集就改脚本再重跑，别手改这个文件；`tests/test_archive_card.py` 会比对生成结果，`pypinyin` 未安装时这条测试跳过。
- 档案页新增卡片后不需要动搜索：`archive_card.py` 插卡即可，下一次打开页面索引自动重算。

## 全部公司名单页

`site/companies.html` 是独立的一页，只干一件事：列出档案里所有公司，点名字进该公司的报告。按公司名拼音首字母分组（A–Z，认不出的放 `#`），组内按拼音排序，名字右边是证券代码，名字左边是投资结论图标（实心=值得研究、半实心=观察中、空心=不考虑，取卡片的 `data-verdict`，标题与顶部图例都带说明）。档案页头部「全部公司」按钮就是它的入口，名单页头部反过来链回研究报告清单。它和档案页不重复：档案页看结论与依据，这一页找人、发链接。

- 生成物，别手改：`python3 scripts/company_list.py`（`--check` 只比对，与档案不一致时退出码 1）。数据全部来自 `site/index.html` 的卡片标题「公司名（代码）」，排序用的拼音表读 `site/pinyin.js`，不额外依赖 `pypinyin`。
- `archive_card.py` 插卡／`--replace`、`dedupe_reports.py` 去重后会自动重建，日常不用单独跑；只改了卡片格式或手工动了档案页再跑一次。
- 档案首页 `index.html` 每张卡片的 `data-buffett`／`data-buffett-score` 用同一套取数与分档回填：`python3 scripts/company_list.py --sync-index` 全量幂等同步；`archive_card.py` 插卡／`--replace` 落盘前会自动给新卡补这两个属性，不用手改。首页筛选条与深链 `#b=` 读它们，元信息末尾的「巴菲特 xx/100」由前端按 `data-buffett-score` 追加，旧报告无体检时不显示。
- 顶部一条轻量筛选，只为「找人」服务：搜索框（名字、去市场后缀的代码、拼音全拼与首字母，复用 `site/pinyin.js`，多音字候选读音都算）+ 结论 chips（全部／值得研究／观察中／不考虑，圆点与档案页一致）+ 行业 chips（中文名直接取档案页筛选条上的标签，只列有公司的行业）+ 巴菲特体检分数段 chips，四组条件叠加，chips 上的数字按其它已选条件实时重算，当前组合下取不到数的 chip 淡化。深链 `#q=&v=&i=&b=`，页面已打开时改 hash 也会重筛，hash 清空回到全量；空结果给一句提示而不是空白页。
- 体检分数段的取数与分档：分数不是卡片字段，由生成器读每份报告第七章的「五维 xx/100」得到（`read_score`），抽不到就是「无体检」。分档沿用 `buffett-evaluation`：≥80／70–79／55–69／<55，另有「无体检」一档收旧报告。chip 上只写分数段，不写「符合／不符合」——闸门才是否决，价格关不过的高分也会写成「好公司，等价格」，把分档当结论会误导。只在有公司的档位上出 chip；全站没有 ≥80 时不显示这一档，深链带了不存在的档位就退回全量。名单里公司名后跟一个灰色分数（悬停显示 `五维 xx/100`），没有体检数据的公司不显示分数。
- 与档案页的分工：档案页是「看结论与依据」，筛选有搜索、首字母、行业、护城河、巴菲特体检分数段、结论六组，可叠加，卡片元信息末尾带具体五维分数；名单页是「找人、发链接」，保留搜索、结论、行业、体检分数段四组，不做护城河与首字母条（页面本身已按字母分组）。两页体检口径一致，分数都由 `company_list.py` 从报告第七章读，不在卡片 JSON 里另存。
- 同一份报告只出现一次；公司名与代码都从标题拆，标题格式别改。`li` 上的 `data-verdict`／`data-industry` 与分组上的 `data-letter` 由生成器写，前端筛选只读不改。

## 档案页的卡片形态：一行结论 + 折叠依据

档案里一家公司一行 `<article class="report-row">`，不再分成「索引区 + 整卡」两处重复列公司，也不再有大段默认展开的正文。一行的结构固定为：

- 左栏 `.row-main`：行业标签行（`.row-tags`）、标题 `h3>a`（链到该公司的报告）、一行元信息 `.row-meta`（护城河档位 · 研究日 · 财报截至 · 币种；有巴菲特五维分数时前端在末尾追加「巴菲特 xx/100」）、一行结论 `.row-summary`（结论标签 ＋ 判定理由）。
- 右栏 `.row-side`：结论徽标 ＋「报告全文 →」链接，窄屏折到下方成一行。
- 整行下方 `<details class="row-detail">`，摘要「结论依据与关键数据」，展开才是基准价值、估值折溢价、行情、判断、估值口径、证伪条件与未核验项。默认收起，一屏能扫到三到四家公司。

写卡片时照旧只给 `archive_card.py` 一份 JSON（字段见下），行的 HTML 由 `scripts/archive_card.py` 的 `build_card()` 生成，别手写卡片标签。`title` 里的「公司名（代码）」格式不要改，搜索与首字母都从这里拆。

历史整卡（`<header class="row-head">` 那一代结构）用 `scripts/compact_archive.py` 一次性收敛成同一骨架，幂等：

```bash
python3 scripts/compact_archive.py            # 就地改写 site/index.html
python3 scripts/compact_archive.py --check    # 只比对，有旧结构就非 0 退出
```

它把旧卡的标签、标题、日期、结论摘要提到行上，其余正文缩进后塞进 `<details>`，已经带 `row-main` 的卡片跳过。`tests/test_archive_card.py` 会检查档案里每张卡片都是新骨架（有 `row-main`、无 `row-head`、有折叠区），`tests/test_compact_archive.py` 覆盖迁移与幂等。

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
