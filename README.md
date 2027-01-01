# 上市公司深度研究

用 AI Agent 完成可追溯、可复算的上市公司研究：从原始披露和行情数据出发，形成生意判断、护城河评级、财务质量筛查、治理与内部人交易核验、三情景估值和证伪条件，最终交付中文离线 HTML 报告，并归档到 GitHub Pages 研究档案。

报告标题下先并排展示 PE(TTM)、PB、ROE、毛利率、资产负债率五项一眼指标；开篇「结论速览」直接给出当前总市值、三情景权益价值、安全边际市值、概率加权结果和「买入本质上是在赌什么」，再展开正文论证。网页目录与正文并排常驻，滚动时自动高亮当前章节，关键判断以荧光笔样式标出，完整表格和逐笔明细折叠收纳。

> 本项目仅用于研究方法沉淀与报告归档，不构成任何投资建议。

## 一份报告包含什么

- **结论先行**：研究日期、行情时点、财报期间和币种单位清晰标注；如最终控制方为国资委、地方政府或国有集团，在结论区和治理章节显式标记。概念归属按「实质受益／期权型／标签型」标明收入、订单或披露缺口，不把互动平台传闻直接当成业绩。
- **简洁九章结构**：结论速览 → 生意与行业 → 护城河与经济特征 → 财务质量与资本效率 → 管理层、治理与资本配置 → 增长与关键变量 → 估值与安全边际 → 巴菲特标准体检 → 思维模型审查 → 核心赌注、反方与跟踪，最后是来源附录。
- **未来五年 AI 影响**。所有行业都比较 AI 沿当前趋势发展和加速发展时的主业变化、增长机会与替代风险。追踪增量利润归属、自由现金流、估值中已计入的预期和能推翻判断的证据。
- **护城河四档**：只使用「没有、比较窄、中等、宽阔」，写明定价权、资本回报、增量投入回报、方向变化以及升档和降档条件；经营效率优势不自动等同于宽阔护城河。
- **财务质量排雷**：逐项检查研发资本化、商誉与无形资产、非经常性损益依赖、应收存货背离、现金流与利润背离、存贷双高、关联占款、折旧政策和审计监管信号；触发阈值时给出金额、占比和正常化利润影响。
- **治理与内部人核验**：穿透股权至最终实际控制人；增减持结论必须绑定明确时间窗口，覆盖增持、减持、权益变动、大宗交易和重要股东，并核对期初期末持股与逐笔台账。缺少双向全量来源时只写无法判断，不用减持公告链推出「零减持」。
- **可复算估值**：以 FCFF/FCFE 或股权自由现金流折现为主，owner earnings DCF 作为交叉验证；三情景、概率加权、隐含胜率、敏感性、反向 DCF 和权益桥接由统一模型生成。估值比较使用公司整体权益价值和总市值，保留原始币种与量级单位；折现率把中美长期国债机会成本纳入考量。现金流不足以支持数值估值时，保留有证据的研究部分并暂停估值。
- **反方与跟踪**：保留做空者论证、关键假设、证伪日历和跟踪指标。期望值用于表达概率分布，但不能推翻安全边际、证伪红线或悲观情景下的永久损失约束。
- **巴菲特体检与思维模型审查**：第七章给出四关摘要和五维评分，能力圈只评估客观可理解性，是否在能力圈内由读者判断；第八章用思维模型 quick-scan 检查最脆弱假设，并说明是否改变投资结论。

## 安装到 Codex

在装有 Node.js 22.20 或更高版本的终端运行，安装后可在各项目使用。[安装工具说明](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#skills-add)

```bash
npx skills add TangHuaiZhe/deep-equity-research -g -a codex
```

在新的 Codex 会话中输入「用 `$deep-equity-research` 深度研究贵州茅台」。完整研究规则见 [SKILL.md](SKILL.md)，网页生成与校验见[网页交付规范](references/report-delivery.md)。

## 经营预测和业绩复盘

[经营模型与预测复盘指南](references/operating-model.md) · [合成模型示例](assets/operating-model-example.json)

从原始收入、利润与资产负债表项目重建三情景。重要判断各自重算经营现金流与权益价值，保留财年、阈值和下一次核验动作。受限研究没有估值时只冻结跟踪事项。更新时对照真实财报并输出中文偏差表。2027-01-02 起新报告需要同时提交四份底稿，历史预测不回填。

## 本地生成与校验

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-report.txt

# 有数值估值时由经营输入生成事实包
python scripts/forecast.py build inputs.json --output facts.json

# 事实包、表格、HTML 与站点门禁
python scripts/fact_pack.py validate facts.json
python scripts/table_lint.py check --report report.md --fix
python scripts/render_report.py --facts facts.json --report report.md --output report.html
python scripts/validate_report.py --facts facts.json --report report.md --html report.html
python scripts/forecast.py freeze facts.json

# 发布前的全量回归与站点审计
PYTHONPATH=tests:scripts python3 -m unittest discover -s tests -q
python scripts/site_audit.py site
```

发布到线上后，再对具体报告执行冒烟检查：

```bash
python scripts/post_deploy_smoke.py <报告文件名>.html
```

`site_audit.py` 会检查估值单位换算、图表与正文一致性、反向 DCF、权益桥接、概率加权和最高观察市值等问题；GitHub Actions 在 Pages 部署前也会运行单元测试和站点审计。

## GitHub Pages 档案站

[上市公司深度研究档案](https://tanghuaizhe.github.io/deep-equity-research/)是所有报告的统一入口。默认在同一次研究任务中发布；明确要求不公开时，只保留本地底稿。

1. 报告 HTML 放入 `site/reports/`，用 `scripts/archive_card.py` 写入 `site/index.html`。同一公司重做时加 `--replace`，历史重复用 `scripts/dedupe_reports.py` 收敛，档案中一家公司只保留最新一份。
2. 卡片写入投资结论、行业、护城河、判定规则和四项依据。档案页支持中文名、证券代码、拼音全拼和首字母搜索，以及行业、护城河、巴菲特分数和投资结论筛选；筛选条件可通过地址栏深链分享。
3. [全部公司名单](https://tanghuaizhe.github.io/deep-equity-research/companies.html)由 `scripts/company_list.py` 从卡片和报告第七章自动生成，按拼音分组并显示结论图标与五维分数，不手工维护。
4. 档案页采用「一行一家公司 + 折叠依据」结构；完整估值口径、证伪条件和逐笔明细收在折叠区，历史结构可用 `scripts/compact_archive.py` 迁移。
5. 每份报告页可记录「未看／已看／已复盘」、200 字内点评和个人结论（重点观察、值得观察、看不懂没想法、垃圾股）。数据保存在 `site/data/reviews.json`；浏览器写回使用仅授权本仓库 Contents 读写的 fine-grained token，令牌只存本机 localStorage。
6. GitHub Pages 从 `main` 分支的 `site/` 发布。推送后等待 Actions 完成，再检查档案页、报告链接、来源链接和发布后冒烟结果；未上线或校验失败的链接不算发布完成。

## 目录说明

- `SKILL.md`：Agent 执行规则、章节结构和发布要求。
- `references/`：研究方法、事实包、估值、治理、行业、思维模型和发布细则。
- `scripts/`：报告渲染、事实包校验、估值生成、档案插卡、站点审计和发布后检查脚本。
- `tests/`：估值单位、档案生成、复盘数据和站点审计等回归测试。
- `site/`：GitHub Pages 静态档案站。
- `research/`：公司底稿、事实包、模型和原始材料。

[技能与研究方法](SKILL.md) · [事实包与校验](references/fact-pack-schema.md) · [概率与期望值](references/expected-value-thinking.md) · [发布流程](references/publish.md) · [研究档案](https://tanghuaizhe.github.io/deep-equity-research/) · [许可证](LICENSE)
