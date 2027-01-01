# 如何参与

[提交一个公开链接](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=report.yml)即可。可以是关于已录用论文的 GitHub 讨论、知乎回答、Reddit 帖子或原始证据。只提供链接也可以，维护者再追溯到原始材料。GitHub Issue 公开可见，请勿贴私人通信、个人联系方式或未公开的评审材料。

**查到相反证据同样欢迎提交。** [更正或回应](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml)请注明编号和出处。若材料涉及隐私，请仅说明公开条目的位置，不要转贴隐私内容。

## 从 Issue 到 PR

1. 先搜主仓 [Issues](https://github.com/alfredszhao-art/cs-paper-trail/issues) 和[已有案例](https://alfredszhao-art.github.io/cs-paper-trail/)，按标题、DOI、OpenReview ID 查重。已有档案直接补证。新线索用表单，评论“我来整理 + 范围”，确认没有重复认领，再 fork 并创建分支。
2. 新案用**主仓线索 Issue 号**。例如主仓 #42 在 2027 年首次入库，目录为 `cases/2027/PT-2027-I42/`。I 是大写字母，不补零。不得用 fork 的 Issue 号、PR 号或最大编号加一。跨年不迁移旧档。
3. 从根目录复制模板，填写所有空值。时间戳带时区并保留引号。分类值见 [taxonomy](taxonomy/)，有疑问先在 Issue 中说明。参考[普通案例](cases/2026/PT-2026-0101/)。
4. 运行 [README 中的构建命令](README.md#本地构建)，只提交自己的目录，向主仓 main 发 PR，正文引用对应 Issue。合并后由维护者关闭已处理的任务。

```sh
# 仅示范路径，请用真实的归档年和主仓 Issue 号
year=2027
issue=42
dest="cases/$year/PT-$year-I$issue"
mkdir -p "cases/$year"
mkdir "$dest" && cp -R templates/case/. "$dest/"
```

### 只做独立复核

认领一个未被占用的复核 Issue，或为自己的复核[单独开一个 Issue](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=verification.yml)，注明原案与复核范围。每份复核用自己的 Issue 号，左侧补零到至少四位，旧 `001/` 保留。下例假设复核 Issue 为 #73。

```sh
dest=cases/2026/PT-2026-0028/verifications/0073
mkdir "$dest" && cp templates/verification/report.md "$dest/"
```

只添加自己的 `report.md` 和可公开的附件，无需改原案三份 YAML、相邻报告或汇总表。报告第一行写具体标题。生成器自动列出复核。若要修正原案结论，另开更正 PR，追加证据和时间线。

### 队列与审核

- `lead` 表示待分流，`needs-acceptance-proof` 表示缺录用依据，`needs-verification` 表示可独立复核，`correction` 表示回应或更正。维护者根据进展调整标签。暂时无法继续时在原 Issue 留言释放任务。
- CI 检查目录、字段、来源引用、去重与录用依据的类型及链接格式。新案与新复核还检查主仓 Issue 存在且不是 PR。**链接是否真的证明录用、是否对应这次任务，须由人核对。**
- [CODEOWNERS](.github/CODEOWNERS) 指定维护者。只要原案或改后证据标记为 `author`、`action`、`finding`，包括降级、删除和补充复核，当前提交须有两名不同的非提交者在 GitHub Review 中批准。机器人不计，推送新提交后重新审核。凑不齐两人时保留待审。
- 作者或读者可直接提交相反材料。维护者在原 Issue 记录核对结果，沿用编号更正摘要、状态与时间线，保留原始公开出处。涉及隐私时只标位置。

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

## 数据入口

案例已迁移到 [cases/](cases/)，[字段与生成说明](STANDARDS.md)以当前格式为准。JSON 和目录均为派生文件。
