# 上市公司深度研究

用 Codex 研究指定上市公司，或筛选值得深研的标的。报告以中文 HTML 网页交付，标题下方先并排给出 PE(TTM)、PB、ROE、毛利率、资产负债率五项一眼指标，涵盖所在行业背景与发展情况、商业模式、竞争优势、财务质量（含股东盈余）、管理层和可复算的自由现金流折现估值。关键数据配图，开篇第一章即给出价格判断与「买入本质上是在赌什么」：用同一市值口径对照三情景权益价值、当前总市值及安全边际市值，明确当前市值是否具备吸引力，再展开论证。网页目录与正文并排常驻，滚动时自动高亮当前章节，阅读位置随时可见。

## 安装到 Codex

在装有 Node.js 22.20 或更高版本的终端运行，安装后可在各项目使用。 [安装工具说明](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#skills-add)

```bash
npx skills add TangHuaiZhe/deep-equity-research -g -a codex
```

在新的 Codex 会话中输入「用 `$deep-equity-research` 深度研究贵州茅台」。[网页生成及校验](references/report-delivery.md)列出离线图文交付的运行方式。

## GitHub Pages 发布与归档

[上市公司深度研究档案](https://tanghuaizhe.github.io/deep-equity-research/)是所有单家公司深度研究的统一入口，每份报告研究完成即发布，不需要用户另行要求。

1. 发布报告时，同一提交将 HTML 网页放到 `site/reports/`，并用 `scripts/archive_card.py` 在 `site/index.html` 顶部添加报告卡片（同一标的重做时加 `--replace`，只保留最新一份；历史重复用 `scripts/dedupe_reports.py` 收敛）。已在其他地址公开发布的报告，也在档案中登记原链接。逐步操作见[发布到 GitHub Pages](references/publish.md)。
2. [个人主页「投资与数据」](https://tanghuaizhe.github.io/#research)统一链接研究档案。单篇报告的入口在档案中维护。
3. 导航双向保留：单篇报告页顶部固定「← 返回研究报告清单」，档案页头部固定「← 返回个人主页」。前者由 `scripts/render_report.py` 生成，回填旧报告时同样补上。
4. 每张卡片写 `data-verdict`（`worth`、`watch`、`avoid`、`unrated`）并配同色结论徽标，档案页的筛选条据此归档：`worth` 对应价格具备吸引力，`watch` 对应观察等待或等待更好价格，`avoid` 对应缺乏吸引力、不参与或治理层面判为不考虑，`unrated` 用于正文发布在其他站点、本档案未给结论的报告。
5. 卡片写 `data-industry`（`semiconductor`、`electronics`、`consumer`、`auto`、`manufacturing`、`power`、`materials`、`healthcare`、`internet`、`packaging`、`newenergy`、`logistics`）；护城河档位不另开字段，由卡片 `facts` 里的「护城河：没有／比较窄／中等／宽阔」解析成 `data-moat`（`none`、`narrow`、`medium`、`wide`），`facts` 缺档位时插卡直接报错。档案页顶部另有搜索框与 A–Z 首字母条，与行业、护城河、结论三条筛选条五组条件一起叠加、计数实时变化：搜索支持中文名、证券代码（`600519`／`600519.SH`）、拼音全拼（`maotai`）与首字母（`gzmt`），索引由页面从前端解析卡片标题 `<公司名>（<代码>）` 得到，不新增卡片字段；首字母取公司名首字拼音，多音字读音都留。字母表 `site/pinyin.js` 由 `scripts/gen_pinyin_table.py` 生成。地址栏 `#q=<搜索词>&l=<首字母>&i=<行业>&m=<护城河>&v=<结论>` 可直接分享筛选结果。
6. 卡片同时写 `verdict_rule` 与「结论依据」四项，把标签还原成判定路径：价格一侧写基准权益价值、总市值、安全边际门槛与最高观察市值，再写生意质量初筛与治理筛选的结果，最后一句点明是哪条起决定作用。规则与写法见[发布到 GitHub Pages](references/publish.md)。
7. 档案页头部有「全部公司」入口，链到 `site/companies.html`：按名称拼音首字母分组的名单，一家一条链到报告，名字左边标投资结论（实心/半实心/空心 = 值得研究/观察中/不考虑），只想找人或发链接时用它。页顶可按结论、行业、巴菲特体检分数段筛选，也能搜名字、代码或拼音（深链 `#q=&v=&i=&b=`），每家名字后跟一个灰色五维分数；名单由 `scripts/company_list.py` 从卡片生成，`archive_card.py` 插卡、`dedupe_reports.py` 去重后自动重建，`--check` 只比对。
8. 档案里一家公司一行：行业标签、标题、护城河与日期、一行判定理由，右侧结论徽标与「报告全文 →」，完整依据（基准价值、估值口径、证伪条件等）收在每行的折叠区里。形如一行摘要加可展开明细，不再单独维护一份公司索引；历史整卡结构用 `scripts/compact_archive.py` 一次性迁移，幂等，`--check` 只比对。
9. GitHub Pages 从 `main` 分支上的 `site/` 发布。推送后等 Actions 部署完成，再检查档案页、报告链接和原文来源链接；未上线的链接不算发布完成。

[技能与研究方法](SKILL.md) · [事实包与校验](references/fact-pack-schema.md) · [概率与期望值的思考方式](references/expected-value-thinking.md) · [研究报告](https://tanghuaizhe.github.io/deep-equity-research/) · [许可证](LICENSE)

本项目仅供研究参考。
