# 从原始财务数据到预测复盘

新研究使用本页。先选定披露口径和经营假设，再由程序计算三情景。只在研究日期早于 2027-01-02 且未采用新模型的历史报告保留旧校验。历史假设无法还原时标为不可复算，禁止用后来的业绩补写过去的预测。示例只含合成数据，见[模型示例](../assets/operating-model-example.json)和[完整可运行测试](../tests/test_forecast.py)。

## 1. 保存可核验的输入

在同一研究目录准备 inputs.json，沿用[事实包](fact-pack-schema.md)的研究元数据、事实、来源、行情、定价依据和交付模式。示例中的 valuation 和 operating_model 是增量字段。数值模型要保留三情景的依据、折现率、概率（可不给）、安全边际及其选取依据。预测和原始披露分开登记。

- operating_model.version 填 1。revenue_id 和 profit_id 指向同一完整财年、同一财年末的原始收入 revenue 和利润。企业自由现金流用 operating_profit（经营利润），股权自由现金流用 net_profit_parent（归母净利润）。须先核对披露的经营利润与所需经营口径，含非经营项目又无法还原时说明缺口，暂停数值估值。
- 原始金额须为 reported（已披露），须有披露日、期末、证据编号和可定位的原件或覆盖该字段的金融工具。财务章保留金融工具逐字段取数要求，原件核验。三表、行情、估值使用一致的报告币种；在进入模型前处理并记录有证据的汇率换算。数量级按 valuation.unit 归一，金额比例均填小数。行情总市值和冻结的权益总价值使用币种基本单位。
- bridge 是权益桥接数组。逐项给 fact_id、name、kind、basis（原始事实、名称、类别、原因）。金额取非负原值，非经营资产 non_operating 加回，债务 debt 和其他优先索取权 other_claim 扣减。一个事实只能使用一次，股权现金流不得重复扣债。bridge_basis 说明保留的经营现金及调整范围，无调整也要说明。禁止把现金余额默认全部加回。
- timing_basis 解释首期剩余现金流、季节性和年中或年末折现。财年已结束但尚未披露时，可在每个情景填 roll_forward（过渡年度），给出 period_end、revenue_growth、margin_change、basis。仅把收入与利润率推到该年末，不把已过去的现金流计入现值。
- 同一原始科目仅部分可计入非经营性资产时，可用 fraction 登记计入比例，范围为 0 到 1。basis 写明留存或折价依据。底稿保留原始金额，程序乘以比例后加回。比例缺省时仍全额计入，债务和其他优先索取权沿用原始口径。

## 2. 由经营预测生成现金流

每个情景的 forecast 按完整财年逐期列出 period_end（期末）、years（相对估值日的折现年数）、drivers（经营变量）。首期跨年内已实现部分时填写 remaining（剩余现金流占比），不得把本财年全部现金流重复计入。期间和折现时点三情景一致。每个情景的 basis 须逐项说明基期、变化机制、来源及不确定性，不能仅写乐观或悲观。

| 经营变量 | 计算口径 |
| --- | --- |
| volume_growth、price_growth | 销量或客户增长、单价增长。收入＝上年收入 × (1＋量增速) × (1＋价增速)。能核对客户数、产能、订单和单价时须附原始依据 |
| margin_change | 利润率逐年变化。填 0.01 代表上升 1 个百分点。首年基于原始利润 ÷ 原始收入 |
| tax_rate | 企业口径经营税率。税后经营利润＝经营利润 × (1－经营税率)。亏损不可抵扣时税率按零并解释 |
| da_rate、capex_rate、wc_rate | 前两项分别乘当年收入计算折旧摊销、资本开支。后一项乘收入增量计算营运资本增加，释放为负。若收入不变而营运资本显著变化，当前简化模型不适用 |
| borrowing_rate | 普通股权现金流的净借款 ÷ 收入，净偿债为负 |
| retention_rate | 监管资本约束企业使用股权口径，设 regulated 为真，按必要留存占归母利润比例计算，提供资本约束依据 |

企业自由现金流＝税后经营利润＋折旧摊销－资本开支－营运资本增加。普通股权自由现金流＝归母净利润＋折旧摊销－资本开支－营运资本增加＋净借款。监管资本口径＝归母净利润－必要留存。企业口径按加权平均资本成本折现，股权口径按股权成本折现。

永续终值填 type 为 perpetuity、growth_rate 为永续增速、incremental_return 为稳态增量资本回报、basis 为依据。稳态再投资率＝永续增速 ÷ 增量回报，终值首期现金流＝末期税后经营利润或归母净利润 × (1＋永续增速) × (1－再投资率)。解释末期利润可持续性，不能从尚未盈利直接跳入盈利永续期。有限寿命填 {"type":"finite"}，不得遗漏重大清算或复原成本。简化路径不适配时转为受限，说明需要补齐的业务模型和事实。禁止挪动参数去迎合原结论。

## 3. 每个重大判断做独立重算

对核心赌注、供需、定价、资本开支、人工智能、治理或其他足以改变结论的因素，逐条登记 judgments。用唯一 id 对应正文的判断，claim 写清机制，fact_ids 指向已核验事实，basis 写明替代假设依据。changes 中每个经营变量填逐年**替代值**数组，长度与预测期相同。程序每次从原基准情景单独重跑，包括稳态现金流，输出各期现金流变化和权益价值差额。共同发生的风险另建联合情景，避免简单加总。不能量化的因素列明缺口，对会使数值结论失去依据的缺口暂停估值。

每条登记 period_end、review_on、watch、breach、threshold、action，分别表示验证财年末、核验日、指标、方向、阈值与复核动作。指标可选 revenue、profit、margin、cash_flow（全年收入、利润、利润率、全年自由现金流）。方向 below 为严格低于，above 为严格高于，等于不触发。金额与 valuation.unit 一致，利润率填小数。校验器无法判断研究者是否遗漏重要因素，人工须将正文关键结论与台账逐条对照。

受限且无估值时 valuation 填 null，保留暂无法判断与缺口。顶层 watchlist 至少登记一项可复核的未来财年金额事实，使用上述日期、方向、阈值与动作，另填 id、claim、metric（实际披露字段，如 revenue），阈值按报告币种基本单位。无须编造情景或现金流。

## 4. 生成、冻结、复盘

从仓库根目录执行，示例路径替换为真实研究目录。

```bash
D=research/TEST/2027-01-02
python3 scripts/forecast.py build "$D/inputs.json" --output "$D/facts.json"
python3 scripts/fact_pack.py validate "$D/facts.json"
python3 scripts/render_report.py --facts "$D/facts.json" --report "$D/report.md" --output "$D/report.html"
python3 scripts/validate_report.py --facts "$D/facts.json" --report "$D/report.md" --html "$D/report.html"
python3 scripts/forecast.py freeze "$D/facts.json"
python3 scripts/forecast.py due research --as-of 2028-04-30
python3 scripts/forecast.py review "$D/facts.json" "$D/actuals-20280430.json" --output "$D/review-20280430.json" --summary "$D/review-20280430.md"
```

无估值时直接准备 facts.json，跳过 build。第六章保留独立段落 {{valuation_summary}}，不重复手抄经营结果。定稿再冻结。forecast.json 记录原始底稿摘要、研究日、三种路径、价值、概率、阈值、证伪动作及定价和治理判断。输出同内容可重复执行，不覆盖已有不同内容。公开前清除不应公开的敏感信息，原始凭据、受限原件不得提交。历史快照只读，重新研究另建日期目录，旧网页撤下时保留底稿及预测。

每日选题及更新研究时先执行 due，列出所有到期事项（包括已复核的历史事项），结合已有复盘文件查漏。到期后实际调取已披露财报并保存 actuals 文件。它是仅含 research、sources、facts 的事实包子集。研究日改为本次复盘日，证券代码、交易所、股份类别、币种和会计准则与原研究一致。只录入对应完整财年的同口径原始数据，逐项保留来源与披露日期，不能用更新的预测冒充实际值。

- 企业现金流核对 revenue、operating_profit、operating_tax（经营税额）、depreciation_amortization（折旧摊销）、capex（资本开支）、working_capital_change（营运资本增加）。
- 普通股权口径换为 net_profit_parent，去掉经营税额，增加 net_borrowing（净借款）。监管资本口径核对收入、归母利润、required_retention（必要留存）。
- 无法取得实际组成项时保留空缺，只对有依据的指标复盘。没有披露不计为预测正确。年度结果与全年预测比较，不与首期残余现金流比较。
- 保存偏差表和新证据，追查偏差来自数量、价格、成本、再投资还是统计口径。核对下一期预测和证伪阈值，说明是否改变原判断。触发阈值不直接等于商业命题已被推翻。严禁事后改写原假设或用股价涨跌代替经营检验。
