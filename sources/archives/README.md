# 外部调查与复现资料

按来源保存公开报告，方便在链接改变后找回相应版本。2027 年 1 月 2 日 UTC 采集。原始证据、第三方材料和转述各自保留出处与使用条件。主目录只把相应的会议材料列为待核实线索。来源之间可能重叠，机器筛查、读者提问、复现差异都不能单独证明不端。

## 直接检索

[浏览外部资料库](https://alfredszhao-art.github.io/cs-paper-trail/archives.html) · [下载全部 CSV](https://alfredszhao-art.github.io/cs-paper-trail/data/archives.csv) · [下载全部 JSON](https://alfredszhao-art.github.io/cs-paper-trail/data/archives.json) · [来源清单](catalog.json) · [原件地址及校验值](snapshots.csv) · [另存的 ETH SRI 报告](../eth-sri/)

每组资料的具体覆盖范围、计数单位和署名见下表。一个 PIR 对应一个案件，复现项目按日志计，勘误按题目或表格行计，Retraction Watch 按通知计，跨学科期刊撤稿按原论文 DOI 去重。论文、回应、对照结果可能反复出现。这里没有把学科筛选结果改写成全领域结论，也没有把自动标记转为独立复核。

## 资料与署名

- [Irregular Numbers in Accepted ICLR 2027 Papers](https://opencvopen.cv/zh/index.html) 的[原始清单](https://opencvopen.cv/downloads/papers.csv)包括 25 篇。PaperTrail [逐条转述](../../leads/iclr-2027-irregular-numbers.yaml)了位置、种子、比对范围和保留意见。录用依据为 [SRI 公共检索表](https://www.sri.inf.ethz.ch/assets/blog/iclr2027-irregularities/iclr2027-submissions.json) 的投稿号及 OpenReview ID。这 25 项在该表没有异常标记，具体质疑来自 opencvopen.cv。第 59656 和 2362 号的证据获原站较低评价。
- © 2026 Paper Broadside contributors · [原站](https://stlin256.github.io/paper-broadside/) · [版本](https://github.com/stlin256/paper-broadside/tree/567bf19d1e4bc216e4f14960f9bb5f47ac197f54) · [数据使用说明](https://github.com/stlin256/paper-broadside/blob/567bf19d1e4bc216e4f14960f9bb5f47ac197f54/DATA-LICENSE.md) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。[registry.json 原件](originals/paper-broadside.json)保留 250 个 PIR、280 条证据及 277 条事件，含原有 credit、source、rights、反证和限制。[会议线索](../../leads/paper-broadside-2027-01.yaml)摘编主张和适用边界，并将 PIR 与证据编号关联。第三方权利按原记录。
- Jonny Nadeau · [Benchmark Errata](https://huggingface.co/datasets/jonnynadeau/benchmark-errata/tree/771421f1b783900b46caccc68ec6a269a7f7448c) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。保留[数据说明](originals/benchmark-errata.md)和[原表](originals/benchmark-errata.csv)，含 24 个评测的 2,928 条逐题记录。表中保留报告者的答案、理由和关联讨论。是否影响计分见 affects_scoring。

## GitHub 原件

独立 fork 保留原项目的提交及许可。2027 年 1 月 2 日的标签固定在采集版本，后续回应和更正请同时查上游。

| 来源 | 快照 |
|---|---|
| [Paper Broadside](https://github.com/stlin256/paper-broadside) | [原件](https://github.com/alfredszhao-art/papertrail-broadside-archive/tree/papertrail-2027-01-02) |
| [AuditOwl](https://github.com/PascalIversen/auditowl-neurips2025) | [原件](https://github.com/alfredszhao-art/papertrail-auditowl-archive/tree/papertrail-2027-01-02) |
| [RefChecker](https://github.com/markrussinovich/refchecker-iclr2026) | [原件](https://github.com/alfredszhao-art/papertrail-refchecker-archive/tree/papertrail-2027-01-02) |
| [ReScience MLRC](https://github.com/ReScience/MLRC) | [原件](https://github.com/alfredszhao-art/papertrail-mlrc-archive/tree/papertrail-2027-01-02) |
| [Physics benchmark audit](https://github.com/nadeaujonny/physics-benchmark-audit) | [原件](https://github.com/alfredszhao-art/papertrail-physics-archive/tree/papertrail-2027-01-02) |
| [Gaurang Kumar 复现抽样](https://github.com/hapybeing/repro-audit-2026) | [原件](https://github.com/alfredszhao-art/papertrail-hapybeing-archive/tree/papertrail-2027-01-02) |

AuditOwl 数据由 Pascal Iversen、Ferdous Nasri、Bernhard Y Renard 和 Katharina Baum 发布，见 [TMLR 论文](https://openreview.net/forum?id=xjCJY8Xxcm) 和[授权说明](https://github.com/PascalIversen/auditowl-neurips2025/blob/0d57853e320e6e8a752a0714e05f52dbe860054c/README.md#license)。索引摘录各发现的标题、定位和裁定，对分级做中文转述。Jonny Nadeau 的[补充核对表](https://github.com/nadeaujonny/physics-benchmark-audit/blob/726d37035aa87ac994f9be13bfaf9006ec1a6afc/LICENSE)按行整理，保留题号与原字段。以上两组数据采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，第三方引文、图像及程序另按原有权利处理。

## 保存范围

- 公开主仓保存下表的逐项索引。中文转述、自动提取的检索词与分类由 PaperTrail 借助 AI 整理。即使原站链接失效，仍可在各组 JSONL 找到当时的记录。涉及不同意见时以原件与其更正为准。
- 有明确数据许可的原表见 [originals](originals/)。GitHub 原项目另有上表所列公开 fork，Git LFS 对象和 Issues 不随普通 Git 快照完整复制。其他资料公开保存定位、事实与版本指纹。采集时另存的网页、讨论正文、脚本、PDF 及其他第三方文件不随本索引统一再授权。
- 公开讨论保留原链接。AINews 为帖子汇编，有的知乎条目只取得转述或关联回答。不得据此假定已读到全部原帖。GitHub 回复采用采集时的普通讨论串，不含完整编辑历史、审查行内对话或外链附件。
- [原件清单](snapshots.csv)列出本次归档的公开研究项目核心文件、上游链接及 SHA-256 或 Git 提交。网页和动态链接可能更新，下载后的内容可能与快照不同。网站仅加载索引，不执行外部核查脚本。
- 仓库以 [catalog.json](catalog.json) 和 [records](records/) 为输入，按来源 ID 和条目 ID 定位。每个 JSONL 文件一行一条。用 `python scripts/build.py` 生成网页与导出文件，不需要重新访问外网。

## 分组目录

### 图表与数据

| 资料 | 快照 | 原始来源与署名 | 覆盖范围 |
|---|---|---|---|
| [ICLR 2027 独立数值调查](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=irregular) | [25 篇论文](records/irregular.jsonl) | [Irregular Numbers · opencvopen.cv](https://opencvopen.cv/zh/index.html) | 报告列出 15 篇固定种子匹配和 10 篇表格异常。ETH SRI 的录用检索表对这些投稿没有标记。两篇证据较弱，报告同时讨论了示意图、占位数据和计分口径等解释。 |
| [AI Connection 1](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=connection) | [265 个条目](records/connection.jsonl) | [《顶级AI人才的Connection（1）》](https://archive.org/details/ai-connection-1-265) | 保留 265 个报告页的题名、分类与图表位置，覆盖期刊、会议及未录用稿。包含本站较早收录的会议信息。合著关系不代表共同知情。 |
| [Blacklight](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=blacklight) | [500 篇论文](records/blacklight.jsonl) | [Blacklight · Papers report RNG data](https://blacklight.science/posts/papers-report-rng-data/) | 500 篇随机序列清单，保留全部 8 条附注，含作图解释与两条原报告更正。图表名、文件名和种子为自动提取的检索提示，同一摘要可能提到多个对照种子。 |
| [Metascience Observatory](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=mo) | [885 条发现](records/mo.jsonl) | [The Metascience Observatory · Scaling Forensic Metascience](https://metascienceobservatory.org/scaling-forensic-metascience/findings) | 按 8 个公开项目的 CSV 收录，一篇论文可有多条发现。保留 AI 与人工复核的区别、作者回应和处理标记。文件、种子与图表位置由材料自动提取，包含对照实验。 |

### 论文与代码

| 资料 | 快照 | 原始来源与署名 | 覆盖范围 |
|---|---|---|---|
| [Paper Broadside](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=broadside) | [250 个案件](records/broadside.jsonl) | [© 2026 Paper Broadside contributors · CC BY 4.0](https://stlin256.github.io/paper-broadside/) | 原表保留 250 个案件、280 条证据、277 条事件及各自的署名和限制。索引摘编主张、反证和局限。E 等级沿用原库，全部案件的评估字段为“未评估”。 |
| [AuditOwl](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=auditowl) | [607 条发现](records/auditowl.jsonl) | [Pascal Iversen、Ferdous Nasri、Bernhard Y Renard、Katharina Baum · CC BY 4.0](https://github.com/PascalIversen/auditowl-neurips2025) | 87 篇的 607 条逐项发现。保留来源的严重度、置信度及第二套模型的异议和裁定。模型间一致不等于人工确认。原库注明部分检查脚本对应错误，请优先看文件位置。 |
| [ReproCheck](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=reprocheck) | [906 份报告](records/reprocheck.jsonl) | [ReproCheck · WWW 2026](https://reprocheck.com/) | 全量批次 896 项与先行批次 10 项分别保留，存在重复论文。原分级描述静态检查结果，S 和 A 等标签不代表正式处理。未公开代码与未发现问题分开显示。 |
| [ICML Open Reproductions](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=icml-hf) | [6,885 份日志](records/icml-hf.jsonl) | [Hugging Face · ICML 2026 社区参赛团队及 logbook-judge](https://huggingface.co/datasets/ICML-2026-agent-repro/verdicts) | 从 verdicts.json 导入 6,885 份日志，涵盖 35,908 项自动判读，含 67 份未匹配题名的日志。括号是日志内主张序号。支持和反向结果可针对不同主张，均为模型判断。活动总结和数据文件口径不同。 |
| [ML Reproducibility Challenge](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=mlrc) | [115 份复现报告](records/mlrc.jsonl) | [ReScience C · MLRC 2020–2022 各报告作者](https://github.com/ReScience/MLRC) | 按三届已发表书目收集复现论文，去掉三篇编者按，附 DOI、评审和代码。收录不说明复现成败。部分 GitHub 文件采用 LFS，报告优先链接 Zenodo。 |
| [Harvard Dataverse 复现抽样](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=hapybeing) | [25 篇论文](records/hapybeing.jsonl) | [Gaurang Kumar · repro-audit-2026](https://github.com/hapybeing/repro-audit-2026) | 独立研究者抽取 25 项有 R 或 Python 材料的跨学科研究。两次运行使用同系列模型。保留主要分类和另一种可能读法，不能外推为整体复现率。 |

### 评测与计分

| 资料 | 快照 | 原始来源与署名 | 覆盖范围 |
|---|---|---|---|
| [Benchmark Errata](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=errata) | [2,928 条记录](records/errata.jsonl) | [Jonny Nadeau · CC BY 4.0](https://huggingface.co/datasets/jonnynadeau/benchmark-errata) | 24 个评测的 2,928 条逐题记录。展示原答案、建议、计算理由与是否影响计分的原始标注。原表与同作者 GitHub 汇总表逐字节相同，只索引一次。 |
| [Nadeau 评测核对表](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=physics) | [4,363 行](records/physics.jsonl) | [Jonny Nadeau · CC BY 4.0](https://github.com/nadeaujonny/physics-benchmark-audit) | 原库另有 109 份 CSV，包含原始核查、抽样、跨语言及版本对照。与 Benchmark Errata 有重合，已排除相同的汇总文件。对照行不一定有错误。字段按原名排版。 |
| [Benchmark Almanac](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=almanac) | [120 条发现](records/almanac.jsonl) | [Benchmark Almanac 与所列 77 份独立报告的作者](https://www.benchmarkalmanac.com/audits/) | 保留涉及 82 个评测的 120 条公开发现，区分原版修复、衍生版本修复、已替换及仍有争议等状态。评测自身的元数据完整度检查另计。 |

### 发表与引文

| 资料 | 快照 | 原始来源与署名 | 覆盖范围 |
|---|---|---|---|
| [跨学科期刊撤稿](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=journal-retractions) | [86 篇论文](records/journal-retractions.jsonl) | 各期刊、调查机构与公开复核作者，逐条附公告和原文 | 按撤稿公告上线日倒序，覆盖 2026-12-04 至 2027-01-02 期间已整理的论文。非全量统计。 |
| [Retraction Watch · 计算机科学](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=rw) | [10,102 条通知](records/rw.jsonl) | [Retraction Watch Database · Crossref 与 The Center for Scientific Integrity](https://gitlab.com/crossref/retraction-watch-data) | 按 2026-12-31 版 Subject 含 (B/T) Computer Science 筛选。按通知编号计数，含交叉学科，原始分类和原因沿用来源。可有更正、关注及恢复，不能把历史通知当成论文最新状态。 |
| [RefChecker](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=refchecker) | [408 条记录](records/refchecker.jsonl) | [Mark Russinovich · RefChecker](https://github.com/markrussinovich/refchecker-iclr2026) | 会议清单只列出报告中实际给出题名的条目。另收录获奖论文的 70 条引文复查，59 条误报、11 条保留。复查和初筛可能重叠，判断仅涉及引文。 |
| [GPTZero 引文清单](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=gptzero) | [100 行](records/gptzero.jsonl) | [GPTZero · NeurIPS 2025](https://gptzero.me/news/neurips/) | 按公开表格的 100 行保留题名、比对类型与示例位置。标记只涉及引文，未独立核实。 |

#### 跨学科期刊撤稿的分类

以期刊首次公开撤稿公告的日期为准。原论文发表年份、调查报告日期及数据库收录日期分开处理。每篇保留原论文链接、撤稿公告 DOI、证据位置以及已知的作者回应。与其他来源收录同篇论文时，保留各自的材料，例如 [随机序列复核](records/mo.jsonl) 和该论文的撤稿决定。

- **机构认定造假**要求调查报告指向本篇论文并认定个人责任。认定不延伸到其他署名者或其他论文。
- **论文层面已证实**记录可以复现、作者确认或期刊查实的具体事实，例如固定种子重现数据、占位数据进入发表图表、不同实验共用图片或虚构引文。单项事实不能确定个人意图。
- **重大疑点待解**保留能定位的异常和未解决的争议，未将怀疑写为定论。
- **其他撤稿原因**包括授权、署名、数据交易、方法或整理错误等。另有机构处理时保留其原有认定范围。

### 社区与其他材料

| 资料 | 快照 | 原始来源与署名 | 覆盖范围 |
|---|---|---|---|
| [GitHub 公开讨论](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=github) | [3,124 个讨论串](records/github.jsonl) | [各原帖及回复作者 · 逐条链接至项目](https://github.com/alfredszhao-art/cs-paper-trail/tree/main/leads) | 按公开链接合并 PaperTrail、评测勘误和 Paper Broadside 所引 Issue 与 PR。收录标题、状态、回复数及关联回复。关闭或合并不代表承认问题。仓库角色不等同论文作者身份。 |
| [知乎公开讨论](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=zhihu) | [417 条关联](records/zhihu.jsonl) | [知乎各原帖作者](https://github.com/alfredszhao-art/cs-paper-trail/tree/main/leads) | 含原回答和问题页。部分记录通过同一问题下的关联回答整理，证据位置和已有回应见各条链接。 按论文和引用链接成对计数，可能重复引用同一帖子。 |
| [X 与 AINews 线索](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=x) | [248 条关联](records/x.jsonl) | [X 各原帖作者与 smol.ai · AINews](https://github.com/alfredszhao-art/cs-paper-trail/tree/main/leads) | 可回查原帖及配套报道。部分内容据 AINews 汇编整理，汇编不是原帖全文。 按论文和引用链接成对计数，可能重复引用同一帖子。 |
| [出版记录与其他讨论](https://alfredszhao-art.github.io/cs-paper-trail/archives.html?source=other) | [145 条关联](records/other.jsonl) | [各会议、出版方及公开讨论作者](https://github.com/alfredszhao-art/cs-paper-trail/tree/main/leads) | 主目录其余出版说明、撤回记录及独立讨论。撤稿、撤回、替换和提问是不同性质的记录。 按论文和引用链接成对计数，可能重复引用同一帖子。 |
