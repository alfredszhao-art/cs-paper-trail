# 收录与证据 / Scope and evidence

**PaperTrail collects public reports about accepted CS conference papers. Inclusion does not establish misconduct.** Source attribution, acceptance, evidence, impact and outcome are independent fields. The catalog does not rank authors or infer intent.

## 两种记录

[待核论文](leads/README.md)先收题名、原文和公开线索，会议录用信息可沿用来源清单。自动评测、材料缺失、统计疑问或社交帖子都可以作为后续核对的入口。线索直接进入搜索，不能当作本库已经核实的结论。示例见 [OmniSpatial](leads/omnispatial.yaml)。

**事件档案**再补充录用依据、问题定位、适用范围和回应等材料，采用下方证据标签。已有档案也可处于待复核状态。下方统计口径仅指事件。

## 重点复核

[重点复核清单](https://alfredszhao-art.github.io/cs-paper-trail/?scope=checks)只选有明确核查对象、可能动摇主要实验或结论的线索。可查的对象包括疑似合成或复用的实测值、严重数据错误、测试信息进入训练以及改变主要比较的计分错误。单纯的引文标注、孤立笔误和普通复现困难留在历史检索中。清单不用于统计不端事件或评价个人。

报告须区分可观察的现象、作者解释与实际影响。用完整分母、对照和更正后的结果说明哪些比较失效、哪些结论仍成立。仅有数值异常不能认定主观故意。若没有实质问题，不把边角差异作为发现。能推翻重大质疑的反证同样值得记录。

## 范围

- 主目录只收有录用依据的计算机主要会议论文。论文集、日程、录用名单或公开的明确录用记录可作依据。没有录用证据的投稿、拒稿、仅有预印本和演示不收。录用后撤回仍保留并标记。年份指会议届次。
- [期刊与预印本索引](sources/cs-surveys.md)单独收集公开筛查清单中的计算机相关研究，按 DOI 合并。来源的复核状态、作者回应和更正标记只代表原站记录。它们不计入主目录的会议录用数、待核论文数或事件数。
- ICLR 2027 的部分条目引用 [ETH Zürich SRI 的逐案录用记录](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities)。这些条目未逐篇从 OpenReview 独立确认。预印本撤回不等同于会议撤稿。
- 统计单位为事件。一篇论文的多条线索合并，同一组图的跨论文比较也只计一次。多篇论文各自有独立结果时分别建档。数据库覆盖不完整，不能用条目数推断不端率。
- 首阶段整理已有公开报告。研究者复测、代码审阅、评测集缺陷与正式调查分开呈现。摘要由 AI 辅助整理，未逐篇复算。存疑之处保留来源、局限及相反证据，不推断作者动机。
- 只保留公开材料的链接、定位信息、必要摘要与可再分发的复核产物。社交平台内容只保留公开出处和可定位的疑点。私人通信和未公开评审材料不入库。

## 证据状态 / Evidence

| 标签 | 表达的事实 |
|---|---|
| 公开报告待核 / Unverified report | 有可定位的公开质疑，实际影响仍未核实。 |
| 独立复核 / Independent check | 有外部复测、对照或可复算的公开分析。可以只覆盖一张图、一组任务或一个版本。 |
| 作者确认 / Author confirmation | 作者确认某项具体差异。调查方转述的回应在摘要中注明。 |
| 正式处理记录 / Formal action | 会议、出版社或平台采取了行动。处理可能只针对预印本或评审过程。 |
| 正式调查认定 / Formal finding | 调查机构公开认定了具体事实，仅限公告范围。 |

证据标签互不排序。处理结果另记，未查到处置不等于调查中。复核推翻原质疑、作者澄清或更正时保留两方原始材料及日期。

## 案件进展

每份 PT 档案占一行。可同时命中多个状态，选中多项时显示符合任一项的档案，并与会议、年份、文字检索等条件取交集。证据类型、发表状态、正式认定和处分分别记录。

| 筛选 | 证据要求 |
|---|---|
| 🔴 正式不端认定 / Formal misconduct finding | 公开决定明确认定不端，标出机构和适用范围。评审过程中的认定不外推到实验或全体作者。 |
| 🟠 已撤稿或撤回 / Retracted or withdrawn | 正式出版物撤稿或录用后已撤回。仅撤回预印本、宣布或申请撤回不计。 |
| 🟡 作者已回应，处理结果待确认 / Author responded, outcome pending | 有直接声明或注明出处的转述，仍待确认结果。 |
| ⚪ 尚未查到公开处理结果 / No public decision found | 记录查询日及所查公开记录。未核查和访问失败单列，不能据此推断没有处分。 |
| 🟢 已澄清或质疑被推翻 / Clarified or rebutted | 复核材料或官方结论已解决具体疑点。作者否认、更正或原有的澄清字段本身均不足以标绿。 |

[SRI 主报告](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities)的初始录用组按[固定的 OpenReview ID](sources/cohorts.yaml)匹配。只看撤回标记无法确定之前是否录用。补充检索表中的其他论文仍可在会议筛选中查询。覆盖统计针对整组，核查日期指所列来源的实际查看日期。核对 SRI 条目不等于检索过会议处分公告。

## 数据结构 / Data model

新档按首次入库年归档到 `cases/YYYY/PT-YYYY-I<主仓 Issue 号>/`。历史档案保留原序号，旧锚点见 Pages 分类页，已退役的 C009、C062 至 C100 不复用。

| 文件 | 内容 |
|---|---|
| `case.yaml` | 论文与录用依据、摘要与限制、[分类](taxonomy/)、署名、可关联特征和跨论文关系 |
| `evidence/sources.yaml` | 带稳定来源 ID 的公开报告、回应、原文、代码与上下文链接 |
| `timeline.yaml` | `recorded_at` 为数据库记录时间，`occurred_on` 为可确认的公开事件日期，两者分开 |
| `verifications/复核编号/` | 每次复核一份 [report.md](templates/verification/report.md)，可附公开脚本和结果 |
| `_site/cases/…/index.html` | 生成的单案阅读页，不提交 |

`issues` 表示问题类型，`methods` 表示检测方法。`features` 记录有出处的种子、生成器、变换、数据划分或有明确标签的其他特征。`links` 保存相关论文、对照关系及证据来源。共同特征只用于检索。`credits` 区分首次披露、报告来源、整理、复核、反驳，不清楚的署名留空。

### 署名与公开讨论

线索和复核报告均可填可选的单行 `credit`，记录贡献者选择的署名、笔名或“匿名”。论文作者、公开来源与提交者各自独立。GitHub 发帖与提交历史可能显示账号。公开讨论、认领和作者身份自述不改变收录层级。整理进档案时保留可核对的原始出处、不同意见与局限。

### 复核与导出

新复核目录使用主仓复核 Issue 号，至少补足四位。`report.md` 顶部 YAML 里的 `recorded_at` 使用带时区的 ISO 8601 字符串，下面是一级标题和正文。生成时，报告在导出的 `sources` 中取得 `verification-<目录名>` 来源 ID，时间线自动增加 `verification` 事件。原始 YAML 不重复登记该事件，证据标签不随之升级。周报列出当周每份报告，RSS 按案例显示最近一次进展。

[早期复核](cases/2026/PT-2026-0028/verifications/001/)保留 `001/` 格式。缺少独立记录时间时只展示附件，不推测日期。

## 本地生成 / Build

按 [README](README.md#本地构建) 生成索引、单案页、周报、JSON、RSS 和静态搜索页。仅发布 `_site/`。构建不访问第三方证据站点，也不执行案例中的代码。`tools/build.py` 兼容旧命令。见[来源追踪](sources/GUIDE.md)。
