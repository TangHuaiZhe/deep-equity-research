# 事实包规范

新研究采用[经营模型与预测复盘](operating-model.md)。逐期现金流、终值首期现金流和权益调整由经营模型生成。旧版手填结果只用于历史兼容。

仅在进行公司深研、更新历史研究、计算财务指标或校验报告时读取本文件。事实包是一次研究唯一的结构化数据底稿；报告不能绕过事实包直接使用未登记的核心数字。

## 1. 文件与时点

建议为每次研究单独保存：

```text
research/<证券代码>/<研究基准日>/facts.json
research/<证券代码>/<研究基准日>/report.md
```

`research.as_of_date` 是研究者在该时点可以使用的信息边界。`financials_through` 是财务数据覆盖期末，`market_data_as_of` 是行情时点。资料的 `published_at` 或 `disclosed_at` 晚于研究基准日时，不得用于该时点的历史研究；后续追溯调整应另行记录，不能悄悄覆盖旧版本。

## 2. 顶层结构

事实包固定包含以下字段：

| 字段 | 用途 |
|---|---|
| `schema_version` | 当前固定为 `1.0.0` |
| `research` | 公司主体、证券、研究日、财务截止日、币种、单位、会计准则 |
| `sources` | 金融 Skill、公告、年报、监管文件和行业材料 |
| `facts` | 披露值、计算值、缺失值和不适用项 |
| `products` | 具体产品或服务、用途、收费方式和证据 |
| `relationships` | 已核验的客户、供应商和上下游公司关系 |
| `insider_transactions` | 高管、实控人、控股股东及一致行动人的增减持明细 |
| `insider_coverage` | 增减持检索起止日、检索来源和未发现记录时的限制说明 |
| `assumptions` | 估值和预测假设；不得伪装成已披露事实 |
| `conflicts` | 来源冲突、处理状态和采用口径 |
| `institution_forecasts` | 机构预测、可核验汇总及预测缺口 |
| `quote`、`valuation`、`price_assessment` | 证券行情、逐期自由现金流折现及市值判断 |

可用 `python3 scripts/fact_pack.py init ...` 生成空白骨架。初始化文件故意不能通过完整校验，只有补齐真实来源和数据后才应通过。

## 3. 来源

每个来源至少包含：

```json
{
  "id": "SRC-FIN-001",
  "type": "financial_skill",
  "name": "financial-data",
  "title": "年度财务字段查询",
  "url": null,
  "queried_at": "2026-11-30T10:00:00+08:00",
  "published_at": null,
  "period": "FY2022-FY2024",
  "locator": "query-id 或原始文件页码",
  "coverage": ["revenue", "gross_profit", "net_profit_parent"],
  "notes": "证券代码、单位和返回口径"
}
```

`type` 建议使用：

- `financial_skill`：实际返回目标财务字段的金融数据 Skill；第三章必需趋势必须追溯到此类型。
- `market_data_skill`：行情或市场估值字段。
- `company_filing`：公司公告、年报、季报。
- `exchange`：交易所披露。
- `regulator`：监管文件。
- `industry`：行业协会、政府统计或可靠行业数据库。
- `media`：仅作背景或线索，不能替代核心数字与关系证据。

金融 Skill 来源必须记录查询时间和真实返回字段 `coverage`。工具已安装、查询成功或返回证券名称，不等于覆盖某个财务字段。

用于增减持筛选的来源可用 `insider_directions` 声明该来源能看到的交易方向：例如同花顺「高管及关联人持股」页、交易所董监高持股变动栏目等全量持股变动清单写 `["increase", "decrease"]`；只披露减持计划或减持结果的公告写 `["decrease"]`。只有覆盖来源里至少一条同时声明 `increase` 与 `decrease`（双向全量），才允许得出「控制层只有减持、零增持」的判断并触发治理否决；否则 `governance_screen` 返回 `undetermined`，事实包校验也会报错。

## 4. 事实

事实记录示例：

```json
{
  "id": "F-FY2024-REVENUE",
  "category": "financial",
  "metric": "revenue",
  "label": "营业收入",
  "value": 12800.0,
  "unit": "CNY_million",
  "period": "FY2024",
  "period_type": "FY",
  "data_date": "2024-12-31",
  "disclosed_at": "2025-03-28",
  "source_ids": ["SRC-FIN-001"],
  "source_field": "revenue",
  "status": "reported",
  "calculation": null,
  "restated": false,
  "confidence": "high",
  "notes": "归属及合并范围说明"
}
```

规则：

- `status` 只能是 `reported`、`calculated`、`missing` 或 `not_applicable`。
- `reported` 必须有来源；`calculated` 必须有公式和 `input_fact_ids`。
- `missing` 与 `not_applicable` 的 `value` 必须为 `null`，并在 `notes` 说明原因。
- 比率统一用小数存储，例如 35% 存为 `0.35`；展示层再格式化为百分比。市盈率、市净率、倍数类指标使用 `unit="x"`（如 `70.08`），不得放进 `ratio`；`ratio` 数值绝对值超过 10（即超过 1000%）会被校验拒绝，防止倍数被渲染成百分比。
- 金额单位放在 `unit`，不得依靠上下文猜测万元、百万元或亿元。
- 量级复核：校验器会把金额类事实（营收、归母、扣非、总资产、归母权益、经营现金流、资本开支、有息负债、货币资金）归一为元后检查量级——绝对值不足 10 万元视为异常，累计期（Q1/H1/三季报）超过最近完整财年 5 倍也视为异常，两种情况都必须回到原始披露核对单位与期间，不得直接发布。
- 对自动复算的金额使用 `CNY`、`CNY_thousand`、`CNY_million` 等可归一格式，也支持 `wan`（万）、`yi`（亿）及 `100million`（亿）后缀。不同币种先按可核验汇率归一，并留存计算证据。相同财年、指标只登记一个用于报告的可比版本。若合并范围、会计准则或比较口径有差异，在事实中登记 `scope`、`accounting_standard`、`comparison_basis` 并先处理差异。
- 最近 3～5 个完整财年都要为九项必需趋势建立记录；即使缺失，也要建立 `missing` 记录，不能直接删除单元格。

九项必需趋势的机器字段为：

```text
revenue
gross_margin
net_margin
roe
debt_to_assets
adjusted_net_profit
cfo
cfi
cff
```

`adjusted_net_profit` 对 A 股指归属于母公司股东的扣除非经常性损益后净利润。其他市场没有可比口径时使用 `not_applicable`，不能拿其他调整后指标改名替代。

## 5. 计算值

脚本可以由金融 Skill 返回的原始字段确定性计算：

- `gross_margin = gross_profit / revenue`
- `net_margin = net_profit_parent / revenue`
- `debt_to_assets = total_liabilities / total_assets`
- `roe = net_profit_parent / 平均 equity_parent`
- `invested_capital = equity_total + interest_bearing_debt − cash_and_fvtpl`
- `ebit = pretax_profit + interest_expense`
- `nopat = ebit × (1 − effective_tax_rate)`
- `roic = nopat / 平均 invested_capital`
- `incremental_roic = (期末 nopat − 期初 nopat) / (期末 invested_capital − 期初 invested_capital)`，窗口默认五年
- 营收和扣非净利润同比增速

**护城河定档所需字段**：ROIC 与资本成本的比较至少有最近三个完整财年（建议五年）的 `interest_bearing_debt`、`equity_total`、`cash_and_fvtpl`、`pretax_profit`、`interest_expense`、`income_tax_expense`，并派生 `invested_capital`、`ebit`、`effective_tax_rate`、`nopat`、`roic`，以及 `incremental_roic`（需期初与期末两年的 NOPAT 与投入资本）；`assumptions` 须有一条写明资本成本或折现率及其区间。只登记 ROE、毛利率、经营现金流不足以定档。

**财务美化与造假风险标注所需字段**：按实际披露登记为 `financial` 事实，报告引用时带 `[F:…]`；派生比率用 `calculated` 并写明 `formula` 与 `input_fact_ids`。常用原始字段：研发投入合计、资本化研发投入、开发支出、无形资产、商誉、长期待摊费用、受限货币资金、有息负债、利息收入、利息支出、其他应收款、预付款项、在建工程、固定资产、应收账款、应收票据、应收款项融资、存货、坏账准备、存货跌价准备、非经常性损益、政府补助。阈值与判定规则见[公司分析写作要点](company-analysis.md)的「财务美化与造假风险标注」。

运行：

```bash
python3 scripts/fact_pack.py derive input.json --output derived.json
```

脚本不会覆盖已有指标，也不会在输入缺失或分母为零时猜测。原地覆盖必须显式添加 `--in-place`。

每个原始财务输入的 `source_field` 须对应所引金融技能来源的 `coverage` 中实际返回的字段。计算值沿 `calculation.input_fact_ids` 逐项核对来源链。派生值附带某个工具来源时，其他计算输入也须各自具备合格来源。脚本对支持的标准公式按统一单位复算。

## 6. 产品、公司关系与增减持

每个事实包至少登记一项具体产品或服务。记录产品名称、产品或服务类型、用途、收费方式、收入贡献、证据期间、状态和来源。无法取得分产品收入时将 `revenue_contribution` 设为 `null` 并说明，不能因此省略产品本身；“数字化解决方案”“综合服务”等泛称不能替代公司实际销售的产品或服务名称。

公司关系记录的 `relation` 只能使用 `customer`、`supplier`、`upstream`、`downstream`、`channel`、`integrator` 或 `partner`。`confirmed` 关系必须有能够直接证明交易或业务关系的来源；同行关系、潜在客户、展会同场和行业推断不能登记为已确认关系。

`insider_coverage` 的 `status` 取 `complete` 或 `limited`。充分的检索期须覆盖到研究基准日，默认回溯五年，至少回溯三年，上市不足三年时覆盖上市以来。登记实际检索的交易所、公司公告或监管来源。充分检索后未发现记录时填写 `no_records_statement`，说明来源和覆盖期。覆盖受限或交易性质未核清时登记 `limitation`。

增减持检索必须以能同时看到增持和减持的全量清单为入口（如 `insider_directions` 为 `["increase", "decrease"]` 的高管持股变动页），再回查原始公告逐笔固定日期、价格和金额；减持公告只证明减持，不能单独作为「零增持／只有减持」的依据。协议转让、公益捐赠、股权激励授予、继承等内部划转按 `nature="other"` 单列，不得遗漏，也不计入主动交易。报告校验会检查「零增持」「从未增持」「只有减持」「全部为减持」等绝对表述：与已登记的主动增持记录矛盾，或覆盖来源没有声明双向覆盖时直接报错；被引号包裹的规则名或「并非」「未触发」等否定语境除外。

新版报告的每笔交易以 `role` 记录身份，用 `action`（`increase` 增持或 `decrease` 减持）、`status`（`planned` 计划、`executed` 已执行、`completed` 已完成、`cancelled` 取消）和 `nature`（`active` 主动、`other` 其他、`unknown` 未查明）保留区别。身份使用 `actual_controller`（实控人）、`controlling_shareholder`（控股股东）、`acting_in_concert`（一致行动人）、`director`（董事）、`independent_director`（独董）、`supervisor`（监事）、`executive`（高管）或 `related_party`（相关主体）。已执行主动交易必须有 `executed_at`（实际成交日期）、`disclosed_at`（披露日期）、正数整数 `shares`（股数）及原始披露。去重后的累计成交仍按实际可核验区间计算，只在完整检索覆盖内判定。

## 机构盈利预测的可选结构化字段

在已取得可核验预测时，可用顶层 `institution_forecasts` 保存记录。旧事实包可以省略此字段。逐条保存证据，以下字段按实际可得填写。

用 `kind` 区分 `estimate`（单家预测）、`aggregate`（汇总）和 `gap`（缺口）。缺口值为空，`notes` 写明未取得的证据。可用预测必须有来源及对应财期和利润口径。机构样本为零时保留为缺口。自行计算的汇总用 `calculation.input_forecast_ids` 引用至少三家独立同口径预测。可用 `institution_group` 标识同集团来源以便去重。注明 `aggregation`、`estimate_as_of` 和 `sample_window`，中位数或均值以及可选的最高值和最低值会复算核对。

| 字段 | 含义 |
|---|---|
| `id` | 稳定的预测记录 ID |
| `institution`、`source_ids`、`locator` | 机构或聚合数据方、来源 ID、页码或表名 |
| `published_at`、`estimate_as_of`、`basis_filing_date` | 研报日期、数据截止时点、预测基于的最近财报或预告 |
| `period`、`period_type` | 财期及单季、累计或完整财年口径 |
| `metric`、`value`、`currency`、`unit` | 原始指标名称、预测值及金额口径 |
| `sample_count`、`aggregation`、`sample_window` | 专用聚合数据的有效独立机构数、统计量和样本窗口 |
| `calculation` | 自行汇总或同机构累计差分时，记录公式与输入记录 ID |
| `notes` | 报告期调整、假设、修订原因及未核验项 |

报告通过原有 `[S:来源ID]` 标签和带稳定 ID 的预测表连接。机构预测单独标明，不能当作已经披露的公司实绩，也不能作为报告自身估值假设默默沿用。来源中机构数为零或不可核验时，应保存查询与缺口说明，不能作为可用机构预测值。

## 7. 报告证据标签

Markdown 报告用以下标签把结论连接到事实包：

```text
[F:F-FY2024-REVENUE]     财务或经营事实
[P:P-PRODUCT-001]         具体产品或服务
[REL:REL-CUSTOMER-001]   客户或上下游关系
[INS:INS-2024-001]       增减持记录
[S:SRC-FIN-001]          来源附录
```

标签可以放在表格单元格、句末或来源附录。报告校验器会拒绝不存在的标签，并要求九项财务趋势的每个年度事实全部被引用。

## 8. 校验命令

```bash
python3 scripts/fact_pack.py validate facts.json
python3 scripts/validate_report.py --facts facts.json --report report.md --html report.html
```

错误会返回非零退出码。警告表示事实包可以继续使用，但报告必须披露数据缺失、不适用项或关系证据缺口。未解决的重大冲突不能仅靠降低置信度通过；必须暂停受影响结论。

新版报告在开篇「结论速览」先给价格判断与核心赌注，再按简洁九章展开（一、生意与行业；二、护城河与经济特征；三、财务质量与资本效率；四、管理层、治理与资本配置；五、增长与关键变量；六、估值与安全边际；七、巴菲特标准体检；八、思维模型审查；九、核心赌注、反方与跟踪）。巴菲特十二条准则（1–12 连续编号或编号表格）折叠在第七章，理解检验（5 题）折叠在第九章末。校验器同时检查开篇结论位置与固定字段、章节顺序、折叠块配对、字数预算（正文 8,000–13,000 字，硬上限 13,500）、巴菲特标准体检（开篇标签与五维总分、第七章正文四关与五维分项、能力圈只评可理解性并注明由读者自判、owner earnings／反向 DCF／安全边际、总分与分项一致性）与第八章思维模型审查（章首固定行、基本面／行业／未来三节与关键未知小节、每节至少 2 个模型及相关性，全章至少 6 个模型、3 条证伪条件与 3 个证据编号）。旧版十一章结构与 2026-12-26 前的八章结构仍兼容校验。

## 9. 估值结论与交付模式

在 `research.delivery_mode` 声明 `complete`（完整）或 `limited`（受限）。受限模式使用非空的 `research.limitations` 文本数组，说明证据缺口和受影响判断。归档事实包可用 `archive`（归档），早期没有交付模式的事实包按归档处理，沿用底稿校验命令，可省略 `--html`。上市不足三年时使用 `research.listed_at` 和 `financial_history_note` 说明上市日及可得财年。

正式比较必须指向同一证券。行情和估值均登记 `ticker`、`exchange`、`security_class`（股份类别），股份类别须同时写入研究元数据。采用研究截止时可取得的最新可核验报价，非交易日写明最近交易时点。盘中或按指定时刻回看时，填写带时区的 `research.as_of_time`，避免用之后的成交价。比较采用同一报价币种，并与正文行情时点、模型基准日一致。股份使用实际股数；`quote.market_cap` 使用币种基本单位，`valuation` 内的现金流、终值和权益调整可使用 `valuation.unit` 声明的百万、亿等口径，但必须显式标注，渲染与审计统一换算，禁止在正文手工除以或乘以 100。汇率转换及来源留在事实包和正文。

| 区块 | 必需内容 |
|---|---|
| `quote` | `market_cap` 为正数总市值（公司整体口径，必须以**元**为单位，不得填百万元），是估值比较的基准；`price` 为可选的每股价格；`currency` 为三字母币种，`as_of` 为带时区的实际交易时点，`source_ids` 引用交易所或金融行情来源。缺行情设为 `null`。事实包登记了总股本（`label` 含「总股本」，单位支持 `shares`、`million_shares`、`10k_shares` 等）时，校验器要求 `market_cap / (price × 总股本)` 落在 0.5–1.5 倍之间，否则报量级不符，拦截元／百万元混填。 |
| `valuation` | `as_of_date` 为模型基准日，`method` 取 `fcff`（企业自由现金流）或 `fcfe`（股权自由现金流）。`currency` 为权益价值币种；完整/受限新报告必须提供 `unit`，取值为 `{CURRENCY}`、`{CURRENCY}_million`、`{CURRENCY}_yi` 等可归一单位（如 `USD_million`、`CNY_yi`）。`scenarios` 含 `bear`、`base`、`bull`。从三情景择一作为 `benchmark_scenario`，`required_discount` 用小数记录所需折价，`margin_basis` 说明基准及折价依据。估值受限设为 `null`。 |
| 各情景 | `cash_flows` 为递增的 `{ "years": 1, "amount": 11246.9 }` 序列。`years` 是由估值基准日计算的折现年数，支持年中及非整年。另列 `discount_rate` 和 `equity_adjustments`；金额单位跟随 `valuation.unit`，情景输出的是公司整体权益价值，不需要每股价值或股数。可选 `probability`（0–1 小数）记录该情景概率，三情景须同时给出且合计为 1，程序据此计算概率加权权益价值与期望回报；概率来源写在第七章，不省略依据。 |
| 终值 | `terminal.type` 为 `perpetuity`（永续）时提供 `growth_rate`（增长率）及 `next_cash_flow`（终值后首期自由现金流），折现率应高于增速。`finite`（有限寿命）时清算与复原现金流已经包含在预测现金流内。 |
| 权益调整 | 各调整记录 `name`、`basis`（可追溯依据）、`amount`（带符号金额）和 `kind`，取 `non_operating`（非经营资产）、`debt`（债务）或 `other_claim`（其他优先索取权）。债务和优先索取权为扣减项。涉及股权自由现金流时不再扣债。无调整时使用空数组。 |
| `price_assessment` | `verdict` 取 `attractive`（具备吸引力）、`wait`（等待更好价格）、`unattractive`（缺乏吸引力）或 `undetermined`（暂无法判断）。`reason` 写出研究依据和主要反方风险，或导致无法判断的缺口。当前总市值高于最高观察市值时不能选择具备吸引力。 |

完整模式须有可比行情和现金流折现模型。受限模式可缺其一或两项，并以「暂无法判断」交付。完整网页固定区块从这些数据生成，正文仍须解释估值的经营输入、来源及敏感性。
