# Deep Equity Research

一个面向上市公司基本面研究的 Agent Skill，默认使用中文输出。

它支持：

- 对指定上市公司进行深度研究。
- 每日筛选一家值得研究的上市公司。
- 分析商业模式、ROE/ROIC、杜邦驱动、客户粘性和定价权。
- 评估管理层、经济护城河、市场预期与安全边际。
- 对中国公司核查政策与监管对业务存续、增长和估值的影响。
- 类比其他公司的经济特征与护城河机制，说明相似点、关键差异和适用边界。
- 输出可复算的三情景自由现金流折现估值、敏感性分析、证伪红线与空头观点。内在价值与安全边际统一使用企业或股权自由现金流折现。缺少关键现金流输入时暂停数值估值。
- 用结构化事实包连接金融 Skill 数据、原始披露、客户及上下游关系、高管增减持和报告结论。
- 用零第三方依赖的 Python 脚本确定性计算常用财务指标，并自动校验财务趋势、来源链和报告证据标签。

## 报告阅读顺序

1. 公司如何赚钱：用必填表介绍具体产品、经证据确认的客户公司和上下游公司，再解释商业模式、竞争格局及重大政策敞口。
2. 竞争优势与护城河：客户粘性、定价权、价值创造与捕获。
3. 经济特征与护城河类比：用机制相似的公司帮助理解标的，同时说明关键差异和类比边界。
4. 财务质量与资本效率：盈利、现金改善的持续性、资本回报的计量口径与扩张成本。用股东盈余估算维持现有销量和竞争地位后的现金，并检验折现模型的再投资假设。
5. 管理层与资本配置：逐笔核验最近 3–5 年高管、实控人、控股股东及一致行动人的增减持，分析治理、激励、并购、分红与回购。
6. 未来增长与关键变量：区分企业能力、外部环境和暂时因素，判断新增投入是否创造每股价值，并将经营与政策证据连接到估值参数。
7. 市场预期、估值与安全边际：可核验机构季度与年度盈利预测、三情景现金流折现模型、重大政策及产能与资金约束、价值桥接、不扩张估值倍数的回报检验及折扣依据。
8. 核心投资命题与反方论证：核心赌注、成立条件与最强反证。
9. 结论与跟踪清单：完成原标的研究后，符合仅有主动减持规则时在结论首行标记 **不考虑**，并列出交易证据。区分新买、持有与退出判断，列证伪红线、下一验证时间；有历史记录时追踪假设变更，并分开复核决策过程与结果。
10. 理解检验：在结论与跟踪清单之后、来源附录和未核验项之前，提出五道针对标的和行业的开放题。读者通过解释经营机制、应用情景和识别证据，检验自己是否理解了这家公司。

“核心灵魂十问”作为内部研究检查，答案融入对应章节，不再重复成章。估值须提供输入、公式、中间计算及每股价值结果；证据不足时按实际可支持的范围交付。

## 安装、更新与验证

仓库根目录就是完整的 Skill（技能）目录，`SKILL.md` 是入口文件。本项目不需要发布到 npm。

### 推荐：使用 Git 安装到 Codex 用户目录

以下方式把仓库安装到 OpenAI 官方文档列出的 Codex 用户级技能目录 `~/.agents/skills/`，并保留 Git 更新能力：

```bash
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/TangHuaiZhe/deep-equity-research.git \
  "$HOME/.agents/skills/deep-equity-research"
```

更新到远端 `main` 分支的最新版本：

```bash
git -C "$HOME/.agents/skills/deep-equity-research" pull --ff-only
```

Codex 会发现技能文件的变更。如果技能没有出现在选择器中，请开始一个新的 Codex 会话或重启 Codex。

### 使用 Codex 内置安装器

也可以在 Codex 会话中粘贴以下提示词；这是对内置 `$skill-installer` 的调用，不是终端命令：

```text
$skill-installer install the deep-equity-research skill from
https://github.com/TangHuaiZhe/deep-equity-research and use the repository
root as the skill folder.
```

OpenAI 的 [Codex Skills 文档](https://developers.openai.com/codex/skills)支持从其他仓库安装技能。若需要持续拉取更新，优先使用上面的 Git 安装方式。

### 可选：使用第三方 skills CLI

以下命令临时运行 npm 上的第三方 `skills` CLI（命令行界面）。它不是 OpenAI 官方 Codex CLI，但可以同时管理多种 Agent（智能体）的技能。

安装到当前项目：

```bash
npx --yes skills add TangHuaiZhe/deep-equity-research \
  --agent codex --yes
```

安装到当前用户的全局技能目录：

```bash
npx --yes skills add TangHuaiZhe/deep-equity-research \
  --global --agent codex --yes
```

更新对应范围内的安装：

```bash
# 当前项目
npx --yes skills update --project --yes deep-equity-research

# 当前用户
npx --yes skills update --global --yes deep-equity-research
```

不要把上述命令改写成 `codex skills add` 或 `codex skills update`：Codex CLI 与第三方 `skills` CLI 是不同的工具。本仓库也尚未发布为 Codex plugin（插件），因此不使用 `codex plugin add` 安装。

### 验证安装

若使用推荐的用户级 Git 安装方式，运行：

```bash
skill_file="$HOME/.agents/skills/deep-equity-research/SKILL.md"
test -f "$skill_file" && \
  grep -q '^name: deep-equity-research$' "$skill_file" && \
  printf 'deep-equity-research installed\n'
```

若使用第三方 `skills` CLI 安装，运行：

```bash
# 验证当前项目安装
npx --yes skills list --project --agent codex

# 验证当前用户安装
npx --yes skills list --global --agent codex
```

最后开始一个新的 Codex 会话，运行 `/skills` 并确认列表中有 `deep-equity-research`；也可以输入 `$deep-equity-research` 显式调用它。

## 使用示例

```text
用 deep-equity-research 分析贵州茅台。
```

```text
今天推荐一家值得深度研究的上市公司。
```

## 事实包、计算与自动校验

完整深研、研究更新和数值估值会先建立本次研究独立的 `facts.json`。字段定义、证据标签和时点规则见 [`references/fact-pack-schema.md`](references/fact-pack-schema.md)，空白结构见 [`assets/fact-pack-template.json`](assets/fact-pack-template.json)。

创建事实包骨架：

```bash
python3 scripts/fact_pack.py init \
  --company-name "公司全称" \
  --ticker "证券代码" \
  --exchange "交易所" \
  --as-of-date "2026-11-30" \
  --financials-through "2025-12-31" \
  --currency CNY \
  --accounting-standard "中国企业会计准则" \
  --output facts.json
```

从金融 Skill 返回的原始字段确定性计算毛利率、净利率、净资产收益率、资产负债率，以及营收和扣非净利润同比增速：

```bash
python3 scripts/fact_pack.py derive facts.json --output facts-derived.json
```

校验事实包和 Markdown 报告：

```bash
python3 scripts/fact_pack.py validate facts-derived.json
python3 scripts/validate_report.py \
  --facts facts-derived.json \
  --report report.md
```

脚本不会联网取数，也不会生成或猜测缺失数据。它们只接受已经从金融 Skill 和可靠原始材料取得的输入，并检查来源链、口径、完整性与确定性计算。报告校验还检查理解检验章是否位于来源附录之前，以及是否有五个编号题目。

运行仓库测试：

```bash
python3 -m unittest discover -s tests -v
```

## 数据要求

本 Skill 优先通过平安资讯/证券 Skill 获取行情和结构化财务数据，不可用或不覆盖时尝试腾讯自选股，再使用其他专用金融工具。公司、交易所或监管机构的原始披露可以直接提供财务证据；数据冲突以适用期间的原始披露及更正公告为核验依据。网页搜索可定位材料，搜索摘要、媒体转述和模型记忆不得用于拼凑核心数字。

第一章必须分别列出具体产品/服务、客户公司和上下游公司。企业客户及上下游各默认列出 3–5 家有直接关系证据的代表性公司；公开资料只能确认更少对象时如实列出并说明，名称未披露时写“未披露”，不得用同行、潜在客户或产业链推测补齐。面向个人消费者的业务须说明客户为个人，并将渠道商或平台与终端客户分开。

财务分析章的财务数字必须通过实际覆盖目标字段的金融数据 Skill 取数，默认列出最近 5 个完整财年，客观受限时至少列出 3 年的营收、毛利率、净利率、ROE（净资产收益率）、资产负债率、扣非净利润或当地可比口径，以及经营、投资、筹资三类活动现金流量净额。若某字段未被实际调用的金融数据 Skill 返回，必须标记“数据缺失”，不得推测、插值或用近似指标代替。

管理层与资本配置章必须逐笔列出默认最近 5 年、客观受限时至少 3 年及截至研究日当年的高管、实控人、控股股东及一致行动人增减持，区分计划、进展、实际完成、终止、被动变动、股权激励和公司回购。每行须对应原始公告；未发现记录时披露检索来源和覆盖期，不得写成“从未增持”或“从未减持”。

使用平安资讯时，请按其 Skill 说明在本机配置 `PINGAN_SKILL_APIKEY`。平安和腾讯均不可用时，会继续尝试其他可靠来源；是否完成报告取决于证据充分性。缺少行情时可完成商业与财务研究，但不判断当前价格；缺少核心财务或估值输入时暂停相应数值结论，并列出缺口。请勿将 API Key（接口密钥）提交到仓库或粘贴到公开对话中。

## 免责声明

本项目仅用于研究和信息分析，不构成个性化投资建议，也不承诺任何投资收益。

## 研究报告站

本仓库同时保存按研究日期归档的上市公司研究报告。报告正文、事实来源、估值假设与后续复盘分开标注，避免把历史行情写成实时数据。

- [柏楚电子（688188.SH）研究报告](https://tanghuaizhe.github.io/deep-equity-research/reports/bochu-electronic-688188-20261121.html)
- [研究报告首页](https://tanghuaizhe.github.io/deep-equity-research/)

网页源码位于 `site/`，可审阅的 Markdown 原稿位于 `reports/`。GitHub Pages 由 `.github/workflows/pages.yml` 发布。

## 跨学科 Mental Models Audit

本 Skill 可与独立仓库 [TangHuaiZhe/mental-models-audit](https://github.com/TangHuaiZhe/mental-models-audit) 联用。

它提供：

- **quick-scan**：自动挑选约 10–20 个高相关模型做快速盲点扫描；
- **adversarial-audit**：专门攻击当前投资 thesis；
- **deep-audit**：100 个模型逐项判断 Material / Secondary / Not material。

推荐流程是：先由 `deep-equity-research` 建立事实、财务和估值底稿，再用 `mental-models-audit` 做跨学科机制审计，最后把真正改变结论的反证、未知数和触发器回填报告。
