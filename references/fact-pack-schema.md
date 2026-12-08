# 事实包规范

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

- `financial_skill`：实际返回目标财务字段的金融数据 Skill；第四章必需趋势必须追溯到此类型。
- `market_data_skill`：行情或市场估值字段。
- `company_filing`：公司公告、年报、季报。
- `exchange`：交易所披露。
- `regulator`：监管文件。
- `industry`：行业协会、政府统计或可靠行业数据库。
- `media`：仅作背景或线索，不能替代核心数字与关系证据。

金融 Skill 来源必须记录查询时间和真实返回字段 `coverage`。工具已安装、查询成功或返回证券名称，不等于覆盖某个财务字段。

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
- 比率统一用小数存储，例如 35% 存为 `0.35`；展示层再格式化为百分比。
- 金额单位放在 `unit`，不得依靠上下文猜测万元、百万元或亿元。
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
- 营收和扣非净利润同比增速

运行：

```bash
python3 scripts/fact_pack.py derive input.json --output derived.json
```

脚本不会覆盖已有指标，也不会在输入缺失或分母为零时猜测。原地覆盖必须显式添加 `--in-place`。

## 6. 产品、公司关系与增减持

每个事实包至少登记一项具体产品或服务。记录产品名称、产品或服务类型、用途、收费方式、收入贡献、证据期间、状态和来源。无法取得分产品收入时将 `revenue_contribution` 设为 `null` 并说明，不能因此省略产品本身；“数字化解决方案”“综合服务”等泛称不能替代公司实际销售的产品或服务名称。

公司关系记录的 `relation` 只能使用 `customer`、`supplier`、`upstream`、`downstream`、`channel`、`integrator` 或 `partner`。`confirmed` 关系必须有能够直接证明交易或业务关系的来源；同行关系、潜在客户、展会同场和行业推断不能登记为已确认关系。

`insider_coverage` 必须至少覆盖研究基准日前 3 年，默认覆盖 5 年，并记录实际检索的交易所、公司公告或监管来源。没有交易记录时，填写 `no_records_statement`，说明检索范围和限制；不能写成“从未增持”或“从未减持”。

## 机构盈利预测的可选结构化字段

在已取得可核验预测时，可用顶层 `institution_forecasts` 保存记录。旧事实包可以省略此字段。逐条保存证据，以下字段按实际可得填写。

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
python3 scripts/validate_report.py --facts facts.json --report report.md
```

错误会返回非零退出码。警告表示事实包可以继续使用，但报告必须披露数据缺失、不适用项或关系证据缺口。未解决的重大冲突不能仅靠降低置信度通过；必须暂停受影响结论。

新版报告在结论和理解检验之间加入「十、巴菲特十二条准则速览」。校验器检查章节位置与 1–12 连续编号，每题最多三句话由交付前检查复核。归档报告仍可按原有的「十、理解检验：五个关键问题」结构校验。
