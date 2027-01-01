# 如何参与

[提交一个公开链接](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=report.yml)即可。可以是关于已录用论文的 GitHub 讨论、知乎回答、Reddit 帖子或原始证据。只提供链接也可以，维护者再追溯到原始材料。GitHub Issue 公开可见，请勿贴私人通信、个人联系方式或未公开的评审材料。

**查到相反证据同样欢迎提交。** [更正或回应](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml)请注明编号和出处。若材料涉及隐私，请仅说明公开条目的位置，不要转贴隐私内容。

## 什么会进入索引

- 以计算机领域主要国际会议为范围，按会议届次记录。纳入影响实验有效性、核心论证、数据来源、同行评审或署名归属的具体问题，以及有可追溯记录的正式处理。普通排版错误、缺少仓库、单次没跑通和没有证据的指控不收。
- 先确认论文获录用。优先采用正式论文集、会议录用名单、日程或公开录用决定。会议记录暂不可用时，可引用明确记载该论文获录用的调查或会议书目，列明来源。预印本、投稿编号、拒稿与单纯撤回都不能作为录用依据。无法确认获录用就停止收集。再核对披露者、首发材料和涉及的版本，随后查作者解释、补充材料、限制说明、更正和相反证据。仅有转载或检测器分数的线索留在 Issues。公开代码要尽量固定版本和行号，区分实验主流程、示例、额外诊断及后续改版。
- 一次事件一个编号。同一篇论文多个帖子合并，跨论文的同一组重叠对照也合并。一次研究分别复核多篇论文时，每篇要有能单独查验的证据才单列。多篇一组时，表中显示首篇标题和状态，详情提供关联原文。
- 仅收已获录用的会议论文，含正式论文集收录的数据集赛道和短文。录用后撤回、撤稿的论文须保留录用依据和后续处理。未录用投稿、仅在审论文、现场演示和无录用依据的预印本一律排除。不得根据匿名材料猜测身份，不制作个人榜单。
- 若新证据推翻原说明，修正事实和分类，在原 Issue 里附更正依据。误关联或证据不再成立的条目退出统计，旧编号不重用。作者已披露的设计取舍要写清楚。

## 怎么读证据

1. **正式处理**记录具体机构、撤稿数据库或出版平台所作处理。撤稿可能缘于错误，预印本撤回也不等于会议撤稿。
2. **作者确认**限于作者承认的事实或公开说明的差异。部分回应由调查团队转述。
3. **独立复核**有外部逐项分析、实验对照或可复算证据。原论文与复核论文都可能有局限。
4. **待复核**指出公开代码中与实验结论相关的疑点。需要原始运行配置、日志或独立复测才能确认是否影响论文分数。

## 主要来源

- [ETH Zürich SRI 调查](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities)与[检索数据](https://www.sri.inf.ethz.ch/assets/blog/iclr2027-irregularities/iclr2027-submissions.json)。只采用明确标注录用、正式发表或正文明确写明曾录用的记录，包含录用后撤回。ICLR 2027 的录用状态目前按调查方的逐案记录核对，未逐条从 OpenReview 独立确认。补充检索表中的作者回复可在 `notes` 按 OpenReview ID 查找。
- [Retraction Watch 数据库 · Crossref 固定快照](https://gitlab.com/crossref/retraction-watch-data/-/blob/90b37afe6261ff32ef8d9b50558f9e6260f418f4/retraction_watch.csv)。C001 至 C008 可按 Record ID 核对原 DOI、撤稿 DOI、记录性质和原因。两种 DOI 有时相同。数据库的分类与正式调查有差别时，以可查的调查原文为准。[核对脚本](checks/README.md)
- [AuditOwl](https://github.com/PascalIversen/auditowl-neurips2025) 的 NeurIPS 代码审计与 [ReproCheck](https://reprocheck.com/) 的 WWW 分析用于发现线索。保留来源编号和原代码，两者的自动审计结果不等于学术裁决。
- [Ferrari Dacrema 等的推荐系统复核](https://arxiv.org/abs/1911.07698)和各项评测复核论文。部分评测文献通过 [Benchmark Almanac](https://github.com/brianlzhou/benchmark-almanac) 找到，具体数字以条目链接的论文及其研究范围为准。

首批资料核对截至 2026 年 12 月 31 日（太平洋时间）。公开网页会更新，部分出版商和 OpenReview 限制自动访问。请优先核对对应日期、版本和图表。

## 直接改数据

维护 [data/cases.json](data/cases.json)，使用未占用的新编号。已退出统计的 C009 和 C062–C100 保留空号，新增从 C101 起。每条必须提供 acceptance 对象，含 kind（论文集、会议日程、录用名单、会议书目或录用记录）、url 和 label（简短定位）。正文用中文概括，保留原论文英文名。将证据、影响范围和反证分别写入 `evidence`、`finding` 和 `limit`，可另附 `response`、`code`、`discussion` 和 `related`。不得上传整篇论文、截图合集、原仓库或个人资料。

在仓库根目录使用 Python 3.10 或更高版本。

```sh
python3 tools/build.py
python3 tools/build.py --check
```

脚本检查字段、重复记录、网址格式及生成页面的一致性。它不会判定学术问题，也不会对远程网站发起请求。
