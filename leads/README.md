# 论文线索

[搜索](https://alfredszhao-art.github.io/cs-paper-trail/?scope=leads) · [按会议浏览](https://alfredszhao-art.github.io/cs-paper-trail/leads.html) · [下载线索 JSON](https://alfredszhao-art.github.io/cs-paper-trail/data/leads.json)

这里收录公开质疑、讨论、工具标记及出版记录。[有人质疑](https://alfredszhao-art.github.io/cs-paper-trail/?scope=leads&lead_type=concern)只显示有明确来源和具体疑点的线索。指向一份复现日志、代码检查表或社交帖子，只说明存在这份材料。**这些记录没有经过 PaperTrail 逐项核实，不用于判断论文对错、作者意图或会议质量。** 公开论文的初稿、修订稿、已发表版本及回应可能有实质差别。

## 直接收录

单篇在本目录新建一个独立的 `.yaml` 文件，参考 [OmniSpatial](omnispatial.yaml)。只需论文题名 `title`、论文或会议记录 `paper`、公开线索 `url`。链接用 HTTPS。无需先开 Issue、挑编号或填案例表。建议补上 `venue`、`year`、来源名 `source` 和带时区的记录时间 `recorded_at`。简短说明写明谁提出了什么疑问、还有哪些限制。没有原文支持的结论留空。

一份公开清单用一个文件，`defaults` 填通用信息，`papers` 下逐篇列最少字段。同一篇的补充材料可用 `links` 列出标注与链接，或另建来源文件。保留反例、更正和不同复现结果。不要转贴全文、私信或未公开材料。

## 线索类型

`report_type` 描述一条来源。可在 `defaults` 统一填写，再逐条覆盖。

| 字段值 | 显示 | 收录方式 |
|---|---|---|
| `concern` | 有人质疑 | 写明 `source`、`topic` 和 `note`，引用具体质疑及其限制。回复和反证一并保留。 |
| `discussion` | 公开线索 | 默认。含普通讨论、复现求助、对照材料和未细分的历史记录。 |
| `tool` | 工具标记 | 自动扫描或自动评审结果，独立的人工质疑另列一条来源。 |
| `notice` | 出版记录 | 会议、期刊或作者的版本说明。带 `publication_status` 的来源默认归入此类。 |

检索时，未建档论文按上述来源合并成一个 `lead_type`。有明确质疑时优先显示质疑，其次为出版记录、普通线索。只有全部来源都为工具标记才归入工具类。撤稿等出版状态仍独立展示，已建档事件沿用档案证据。分类不改变复核分配。

[「有人质疑」选读](../website/questions.yaml)使用稳定编号和原始链接定位具体质疑，中英文同时概述问题和后续。普通线索无需写入选读。已转入档案或已有正式出版变动的论文自动退出选读。

## 会议撤稿

[会议撤稿](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&resolution=retracted) · [录用后撤回](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&resolution=withdrawn) · [原稿已替换](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&resolution=replaced) · [首批出处](proceedings-retractions.yaml) · [第二批出处](proceedings-updates-2027-01.yaml)

卷编辑或会议说明录用后已撤回时用 `publication_status: withdrawn`。论文集将旧稿换为另一份说明时用 `publication_status: replaced`，并分别链接原稿和替换稿。仅有历史书目或未明确撤稿的出版规范通知时保留出处，暂不填处理结果。

核对会议版原文与正式公告、论文集标注或出版方登记的撤稿题名后，才在对应来源上填写 `publication_status: retracted`，附会议、年份、出处、说明和记录时间。撤稿申请、预印本撤回和自动监控提示不能使用该字段。每篇论文只在“处理结果”筛选中显示一次。未建档的论文仍可在论文线索中检索，撤稿事实不证明质疑成立。已有档案的处理结果仍取自该档案时间线。

## AI Connection 1

[合著图谱](https://alfredszhao-art.github.io/cs-paper-trail/ai-connection.html) · [逐篇线索](survey-ai-connection.yaml) · [原报告](https://archive.org/details/ai-connection-1-265)

按原报告的条目号及 PDF 页码定位。仅选有会议录用记录的论文，保留预印本与会议版的区别。Flash-Unified 和 When LLM Routers Overpay 的录用依据为作者在 arXiv 的明确说明。报告转述 SRI 等材料时，不将同一来源的重复引用视为独立复核。摘要未经 PaperTrail 逐项复算。

图号和原图链接沿用报告，只展示本库收录的论文。每组按姓名字母顺序显示出现于多篇论文的署名。DRILL 的[预印本 v1](https://arxiv.org/abs/2610.30814v1)和[会议日程](https://neurips.cc/virtual/2026/poster/148289)署名不同，可在图 06 临时切换。站内作者筛选沿用会议日程。同名无法确认身份，图中关联不代表个人责任。

## 公开讨论与复现报告

[知乎](https://alfredszhao-art.github.io/cs-paper-trail/?q=%E7%9F%A5%E4%B9%8E) · [X](https://alfredszhao-art.github.io/cs-paper-trail/?q=X%E5%B8%96) · [GitHub 读者原帖](https://alfredszhao-art.github.io/cs-paper-trail/?q=%E8%AF%BB%E8%80%85%E5%8E%9F%E5%B8%96) · [复现差异](https://alfredszhao-art.github.io/cs-paper-trail/?q=%E8%AF%BB%E8%80%85%E5%8E%9F%E5%B8%96%20%E5%A4%8D%E7%8E%B0%E5%B7%AE%E5%BC%82) · [数据划分](https://alfredszhao-art.github.io/cs-paper-trail/?q=%E8%AF%BB%E8%80%85%E5%8E%9F%E5%B8%96%20%E6%95%B0%E6%8D%AE%E5%88%92%E5%88%86)

[社区讨论和题库勘误](https://alfredszhao-art.github.io/cs-paper-trail/?scope=leads&q=%E7%A4%BE%E5%8C%BA%E8%AE%A8%E8%AE%BA) · [独立复现报告](https://alfredszhao-art.github.io/cs-paper-trail/?scope=leads&q=%E5%A4%8D%E7%8E%B0%E6%8A%A5%E5%91%8A) · [评测方法讨论](https://alfredszhao-art.github.io/cs-paper-trail/?scope=leads&q=%E8%AF%84%E6%B5%8B%E8%AE%A8%E8%AE%BA) · [引文检查](https://alfredszhao-art.github.io/cs-paper-trail/?scope=leads&q=RefChecker)

一篇论文可能同时出现在多个来源中。论文链接优先使用正式论文集和会议日程。录用后撤回、会议材料只剩幻灯片等情况在条目中说明。Findings 按实际发表渠道单列。原帖、早期代码和终稿可能描述不同版本。

| 来源 | 记录了什么 | 如何解读 |
|---|---|---|
| [社区帖子与公开报道](community-2027-01.yaml) | GitHub Issues、Reddit、知乎、X、Hacker News、Medium 等平台的具体讨论。部分出处为转述，附上已找到的回应。 | [GEBD](https://github.com/StanLei52/GEBD/issues/2) 有维护者重算的结果。[M2EU](https://github.com/zhenchaowu/M2EU/issues/1) 的提问者后来撤回了部分质疑。 |
| [Benchmark Errata](https://huggingface.co/datasets/jonnynadeau/benchmark-errata) · [收录条目](benchmark-errata.yaml) | 取能对应会议论文的题库，逐项链接整理者报告给维护者的 Issue，附一道相关题目的编号。 | 数量来自 jonnynadeau 发布的 [CSV](https://huggingface.co/datasets/jonnynadeau/benchmark-errata/blob/main/benchmark_errata.csv) 汇总，可能与最初帖文不同。条目用中文概述，原数据按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 发布。 |
| [ML Reproducibility Challenge](https://github.com/ReScience/MLRC) · [收录条目](ml-reproduction-challenge.yaml) | 从复现报告中选取结果差异、设置缺失或适用范围存疑的部分，链接 OpenReview 和报告原稿。 | 复现团队也可能支持部分或大部分主张。扩展实验与原设置分开看。 |
| [评测讨论](benchmark-discussions.yaml) | 通过 [Benchmark Almanac](https://www.benchmarkalmanac.com/audits/) 查找原始研究、公开博客及更正，记录具体涉及的基准。 | 有些问题只涉及后来的数据版本、使用方式或外部打分服务，不能归到原论文作者身上。 |
| [RefChecker](https://github.com/markrussinovich/refchecker-iclr2026/tree/0d097918df6dce3d3a8ea4a534df23e0085217da/reports) · [扫描清单](refchecker-scan.yaml) · [复查记录](refchecker-review.yaml) | 收入各会议清单列出的至少三条引文被标记的论文。按会议、年份、题名或论文网址关联，合并重复扫描。另收录获奖论文复查表中被保留的引文疑问。 | 对[复查表](https://github.com/markrussinovich/refchecker-iclr2026/blob/0d097918df6dce3d3a8ea4a534df23e0085217da/_workspace/overview/awarded_paper_hallucination_review.md)覆盖的论文只采用复查后保留的疑问。其他扫描没有逐条复查，标记可能源于解析、译名或索引缺失。 |

## 如何分配复核

线索可选填 `focus`，只描述适合做哪种检查，不代表已确认问题。只有前两类进入[重点调查线索](https://alfredszhao-art.github.io/cs-paper-trail/?scope=checks)。标记前要能指出具体实测数据、主要比较或评测流程及其可能失效的原因。普通环境问题、未复现和引文告警不入选。分配程序在同一篇的所有线索中优先展示有复算依据的来源。同类任务随机分配，候选不足时不补普通任务。

- `reconstruction` 有明确生成规则或可复算序列，可检查实验数据来源。注明页表、公开方法和已知更正。
- `evaluation` 有具体依据追查可能使主要结果失效的实验记录、数据划分、计分或基线问题。
- `general` 默认。仅索引，不自动分配。未填时也在此组。
- `references` 仅有引文核对。可按编号指定，自动分配时跳过。

## 知乎与 X

[搜知乎讨论](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&q=%E7%9F%A5%E4%B9%8E) · [搜 X 帖](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&q=X%E5%B8%96) · [搜 GitHub 读者提问](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&q=%E8%AF%BB%E8%80%85%E5%8E%9F%E5%B8%96)

[知乎回答](zhihu-discussions-2027-01.yaml)、[X 帖](x-discussions-2027-01.yaml)、[此前的讨论](social-2027-01.yaml)和[早期帖子](community-2027-01.yaml)保留原帖链接。部分帖子只能通过截图、关联回答、转载或 [AINews](https://news.smol.ai/) 的摘录定位。署名沿用会议日程、论文集和下方列出的公开书目。

同一篇论文的新帖子可以单独提交，生成时按论文地址或题名归并。知乎同一个问题下有多条回答时，尽量保留各自的回答链接。明确是转述或回应时，可在 `locator` 里注明，例如 `社交线索 · 知乎 · 作者回应`。

同一份报告涉及多篇论文时，用 `defaults` 共用出处和回应，在 `papers` 里分列各篇涉及的问题。例如[智能体基准讨论](x-agent-benchmarks-2027-01.yaml)里，一条 X 帖转介了[一份研究报告](https://ddkang.substack.com/p/ai-agent-benchmarks-are-broken)，六篇论文都能搜到。

同一讨论可能提到其他论文作对照，也会收录对方法适用条件的提问、转述、答复和更正。帖子数和涉及的论文数都不能当作举报次数。

有现成署名时可在 `paper_info.authors` 按论文顺序填写名字。其他字段可以省略。已知的会议处理和预印本变动分别记在 `publication` 和 `preprint`，附上所据链接和观察日期 `as_of`。申请撤稿不等于正式撤稿。未查的项目留空。

部分作者名附有个人网站、机构或 [CSRankings](https://github.com/emeryberger/CSrankings/tree/61f0e54174591c01c9766ce6be25652b0b8302e2) 列出的 Google Scholar 入口。题名检索、个人主页是否公开、某篇论文是否列在主页是不同的问题。[Google Scholar 的说明](https://scholar.google.com/intl/en-us/scholar/citations.html)介绍了可见性和条目管理。访问受限、未搜到或未列出都不足以判断有人刻意隐藏论文。

## GitHub Issues

[复现差异](user-posts-repro-2027-01.yaml) · [论文与实现](user-posts-method-2027-01.yaml) · [数据划分](user-posts-split-2027-01.yaml) · [比较设置](user-posts-baseline-2027-01.yaml) · [其他公开讨论](user-posts-credit-2027-01.yaml)

这批线索取自读者在论文项目里提出的中英文问题。按公开帖的标题及正文关键词粗分，保留仓库、帖号、日期和链接。相同论文若有多个帖子，可从详情页分别打开。部分帖子可能已解决，可能只涉及特定版本或本地配置。未逐条阅读回复或检查撤稿状态，归类和论文匹配也可能有误。

按仓库地址关联公开书目中的代码链接，并按题名归并。使用 [Papers with Code 的官方实现标记](https://huggingface.co/datasets/pwc-archive/links-between-paper-and-code/tree/56cc5c1938678c33dedebf5f74fc4e62e2c35381)、[Paper Copilot 会议清单](https://github.com/papercopilot/paperlists/tree/c9e8ea38d659b1bac5afd31e1c21d8054ec6d4f9)和 [Hugging Face Paper Central](https://huggingface.co/datasets/huggingface/paper-central-data)。只保留能对应录用记录、仓库指向单篇论文的匹配。题名、署名和会议入口沿用公开书目。Papers with Code 的对应关系按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 署名及共享，经过筛选和合并。原帖权利归发帖人。

## 首次导入的来源

| 来源 | 收入范围与局限 |
|---|---|
| [X 帖子](https://x.com/juebulangfei/status/2138154154115940706/photo/1) · [ICLR 2026 论文集](https://proceedings.iclr.cc/paper_files/paper/2026/hash/3c01dea20ce7c2f526beaf05708030e5-Abstract-Conference.html) | 只据所见报告首页概述四类疑问，未复算或确认后续回应。 |
| [ICML 复现挑战](https://huggingface.co/blog/icml-2026-open-reproductions) · [自动评审数据](https://huggingface.co/datasets/ICML-2026-agent-repro/verdicts) | 按 OpenReview ID 关联会议记录，保留至少有一项自动判定为 `falsified` 的论文。日志数按包含对应标签的非空日志计，两类可能重叠。每篇给出示例日志，有支持判定时尽量同时指向另一份记录。自动评审和复现实验都可能出错。 |
| [ETH Zürich SRI](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities) · [公开检索表](https://www.sri.inf.ethz.ch/assets/blog/iclr2027-irregularities/iclr2027-submissions.json) | 保留表中状态为 Accepted 且有案例定位或报告条目的论文。按 OpenReview ID 检索附注。录用信息沿用该来源，未逐篇独立确认。 |
| [AuditOwl](https://github.com/PascalIversen/auditowl-neurips2025/blob/0d57853e320e6e8a752a0714e05f52dbe860054c/analysis/severe_findings.md) | 按标题前缀匹配 NeurIPS 2025 论文集，链接到清单具体行。包含代码或数据暂不可用的记录，仅用于后续追踪。 |
| [GPTZero](https://gptzero.me/news/neurips/) · [引文示例表](https://docs.google.com/spreadsheets/d/14hIuCK7HCnGhdCuxfwp1wIYbbHMn-K3FNvY9NgWGW0Y/edit) | 以表中原论文题名匹配 NeurIPS 2025 论文集，合并同篇多条引文，少数题名有拼写或排版差异。表格会更新，可按题名查找。 |
| [ReproCheck](https://reprocheck.com/) | 收入 WWW 2026 清单有 DOI 的 S、A、B、C 类对照记录，去掉别名。未把无可审材料的 D 类或未报告问题的 N 类算作质疑。源站分类不作为本库证据等级。 |

## 如何计数

同一论文按原文链接或规范化题名归并。新线索不分配 PT 编号。若已有详细档案，公开来源随原案展示，不在论文线索中重复列出。自动匹配有误可[提出更正](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml)。

`data/leads.json` 包含全部来源所涉及的论文。`case_id` 为空表示仍单列为线索，非空表示已关联到事件。同一事件可关联多篇论文。线索的 `status` 固定为 `unverified`，即使已关联也不改变主档的证据状态。`data/cases.json`、周报和 RSS 保持原来的事件口径。

### 外部调查存档

[独立的 ICLR 2027 图表清单](iclr-2027-irregular-numbers.yaml) · [Paper Broadside 会议条目](paper-broadside-2027-01.yaml) · [原始数据、署名与版本](../sources/archives/)。记录附有来源的保留意见和证据边界。主目录按论文或具体疑点组织，不能将报告数相加当作论文数。
