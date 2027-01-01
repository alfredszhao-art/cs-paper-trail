# 待核论文

[搜索](https://alfredszhao-art.github.io/cs-paper-trail/?scope=leads) · [按会议浏览](https://alfredszhao-art.github.io/cs-paper-trail/leads.html) · [下载线索 JSON](https://alfredszhao-art.github.io/cs-paper-trail/data/leads.json)

用于找到一篇论文及其公开讨论。指向一份复现日志、代码检查表或社交帖子，只说明存在这份材料。**这些记录没有经过 PaperTrail 逐项核实，不用于判断论文对错、作者意图或会议质量。** 公开论文的初稿、修订稿、已发表版本及回应可能有实质差别。

## 直接收录

单篇在本目录新建一个独立的 `.yaml` 文件，参考 [OmniSpatial](omnispatial.yaml)。只需论文题名 `title`、论文或会议记录 `paper`、公开线索 `url`。链接用 HTTPS。无需先开 Issue、挑编号或填案例表。建议补上 `venue`、`year`、来源名 `source` 和带时区的记录时间 `recorded_at`。简短说明写明谁提出了什么疑问、还有哪些限制。没有原文支持的结论留空。

一份公开清单用一个文件，`defaults` 填通用信息，`papers` 下逐篇列最少字段。同一篇的补充材料可用 `links` 列出标注与链接，或另建来源文件。保留反例、更正和不同复现结果。不要转贴全文、私信或未公开材料。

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

同一论文按原文链接或规范化题名归并。新线索不分配 PT 编号。若已有详细档案，公开来源随原案展示，不重复列入待核名单。自动匹配有误可[提出更正](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml)。

`data/leads.json` 包含全部来源所涉及的论文。`case_id` 为空表示仍单列待核，非空表示已关联到事件。同一事件可关联多篇论文。线索的 `status` 固定为 `unverified`，即使已关联也不改变主档的证据状态。`data/cases.json`、周报和 RSS 保持原来的事件口径。
