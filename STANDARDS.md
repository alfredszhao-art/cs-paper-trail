# 收录与证据 / Scope and evidence

**PaperTrail collects public reports about accepted CS conference papers. Inclusion does not establish misconduct.** Source attribution, acceptance, evidence, impact and outcome are independent fields. The catalog does not rank authors or infer intent.

## 范围

- 当前只收有录用依据的计算机主要会议论文。论文集、日程、录用名单或公开的明确录用记录可作依据。没有录用证据的投稿、拒稿、仅有预印本和演示不收。录用后撤回仍保留并标记。年份指会议届次。
- ICLR 2027 的部分条目引用 [ETH Zürich SRI 的逐案录用记录](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities)。这些条目未逐篇从 OpenReview 独立确认。预印本撤回不等同于会议撤稿。
- 统计单位为事件。一篇论文的多条线索合并，同一组图的跨论文比较也只计一次。多篇论文各自有独立结果时分别建档。数据库覆盖不完整，不能用条目数推断不端率。
- 首阶段整理已有公开报告。研究者复测、代码审阅、评测集缺陷与正式调查分开呈现。摘要由 AI 辅助整理，未逐篇复算。存疑之处保留来源、局限及相反证据，不推断作者动机。
- 只保留公开材料的链接、定位信息、必要摘要与可再分发的复核产物。社交平台上的单纯指控留作线索。私人通信和未公开评审材料不入库。

## 证据状态 / Evidence

| 标签 | 表达的事实 |
|---|---|
| 公开报告待核 / Unverified report | 有可定位的公开质疑，实际影响仍未核实。 |
| 独立复核 / Independent check | 有外部复测、对照或可复算的公开分析。可以只覆盖一张图、一组任务或一个版本。 |
| 作者确认 / Author confirmation | 作者确认某项具体差异。调查方转述的回应在摘要中注明。 |
| 正式处理记录 / Formal action | 会议、出版社或平台采取了行动。处理可能只针对预印本或评审过程。 |
| 正式调查认定 / Formal finding | 调查机构公开认定了具体事实，仅限公告范围。 |

证据标签互不排序。处理结果另记，未查到处置不等于调查中。复核推翻原质疑、作者澄清或更正时保留两方原始材料及日期。

## 数据结构 / Data model

`cases/YYYY/PT-YYYY-NNNN/` 按首次入库的本地年归档。迁移保留原序号和旧锚点，已退役的 C009、C062 至 C100 不复用。

| 文件 | 内容 |
|---|---|
| `case.yaml` | 论文与录用依据、摘要与限制、[分类](taxonomy/)、署名、可关联特征和跨论文关系 |
| `evidence/sources.yaml` | 带稳定来源 ID 的公开报告、回应、原文、代码与上下文链接 |
| `timeline.yaml` | `recorded_at` 为数据库记录时间，`occurred_on` 为可确认的公开事件日期，两者分开 |
| `verifications/NNN/` | 可选的独立复核报告、脚本和结果，见[实际样例](cases/2026/PT-2026-0028/verifications/001/) |
| `README.md` | 自动生成的单案阅读页 |

`issues` 表示问题类型，`methods` 表示检测方法。`features` 记录有出处的种子、生成器、变换、数据划分或有明确标签的其他特征。`links` 保存相关论文、对照关系及证据来源。共同特征只用于检索。`credits` 区分首次披露、报告来源、整理、复核、反驳，不清楚的署名留空。

## 本地生成 / Build

Python 3.10+，仓库根目录运行以下命令。

~~~sh
python3 -m pip install -r requirements.txt
python3 scripts/build.py
~~~

一次生成 GitHub 首页、单案页、各维度目录、周报、[JSON](data/cases.json)、网站首页和 [RSS](feed.xml)。`website/` 只使用静态文件，部署目录为仓库根目录。`tools/build.py` 兼容旧命令。生成过程不请求第三方站点，也不执行论文或投稿中的代码。见[来源覆盖](sources/)。
