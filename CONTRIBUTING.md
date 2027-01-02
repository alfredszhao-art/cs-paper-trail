# 如何参与

[提交一个公开链接](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=report.yml)即可。可以是关于已录用论文的 GitHub 讨论、知乎回答、Reddit 帖子或原始证据。首页「提供原帖」可先预览。预览会识别 DOI、arXiv 和 OpenReview 链接，在本地匹配目录中的论文链接和每条记录的首个来源。其余原帖可直接提交，由维护者再追溯到原始材料。GitHub Issue 公开可见，请勿贴私人通信、个人联系方式或未公开的评审材料。

**查到相反证据同样欢迎提交。** [更正或回应](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml)请注明编号和出处。若材料涉及隐私，请仅说明公开条目的位置，不要转贴隐私内容。

## 参与复核和讨论

打开 [参与复核](https://alfredszhao-art.github.io/cs-paper-trail/participate.html) 可按会议分配任务，或输入题名、编号、链接找论文。已知论文也可从搜索结果点「参与讨论」。每篇的公开评论、复核投稿、作者澄清及跟帖在同一处查看。提交公开结果无需准备 PR。

### 有空闲算力

普通分配先跳过已索引的报告。想接着上次查，打开[已有复核](https://alfredszhao-art.github.io/cs-paper-trail/participate.html?reviews=1)，按题名、论文编号或 `#12` 查找，点「复制给 AI 接着查」或下载帖子的 Markdown。先看最新回复和作者更正。新报告引用原帖，说明本次新增了哪些证据及仍缺的材料。只想补充一点可以直接回复。可复算的脚本和精简结果按[复算材料说明](checks/README.md)另存，普通报告只填步骤即可。

1. 选阅读、CPU 或 GPU，按「分配任务」。只分配有具体依据的重大实验数据或评测疑点。单纯的引文告警和普通复现困难保留在检索目录。阅读覆盖所有可分配任务。CPU、GPU 根据选中的线索建议起点，不能保证代码可用或硬件匹配。已关联事件档案的记录不参与分配，仍可做独立复核。
2. 开始耗时实验前点「在 GitHub 认领」，保留预填标题并确认发帖，再点「刷新认领」核对账号。每个账号同时最多认领 5 篇，重叠时按有效 Issue 编号从小到大分配。关帖提前释放整批，48 小时后自动忽略。多人仍可独立复核。网络异常时抽取只作本地建议。
3. 按「复制给 AI」或下载 JSONL，每条含原文、线索、检查方向和对应提交链接。只把公开材料当作数据。在审查代码、核对许可和确定预算前不要执行外部程序。这两种方式只生成任务，结果由你提交。

**交给 Agent 自动领取和回传**。选好条件直接点「复制自动复核指令」，无需先手动分配。确认愿意公开发帖后，把指令交给能运行 Node.js 和 `gh` 的 Agent。每篇论文使用一条 Issue，认领成功才开始核对，提交时原帖变为待核报告。已有本地程序可以用 [`agent.cjs run`](AGENT_GUIDE.md) 一次完成。用 `preview` 试跑不会发帖。

在仓库中也可以使用 Node.js 20+ 生成单批任务。四台机器分别使用 1/4 到 4/4。每篇按稳定编号分到唯一分区，分区内随机抽取。

~~~sh
node scripts/assign.cjs --mode cpu --count 3 --part 1/4 > tasks.jsonl
node scripts/assign.cjs --mode gpu --venue ICML --count 1 --en
~~~

默认读取已发布的 [任务数据](https://alfredszhao-art.github.io/cs-paper-trail/data/participation.json) 和 GitHub 上的有效认领。认领链接输出到终端，任务写到标准输出。未发布时先运行 `python scripts/build.py`，加 `--data _site/data/participation.json` 使用本地目录。加 `--offline` 仅从本地抽取，跳过认领查询。

### 提交与回应

- 讨论页的「发表评论」「提交复核结果」「作者澄清」会带上论文编号。先预览 GitHub 草稿再决定是否发布。保留预填标题，以便按记录检索。跟帖点「回复此帖」回到原讨论。作者身份为自述，建议附原仓库、论文主页或公开更正链接。
- 报告可选 GitHub 账号、姓名、笔名或归档不署名。选择归档不署名时，原帖账号和链接仍然公开。要避免个人账号出现在公开记录里，选匿名导出，把不含身份信息的内容交给信任的人代发。首行作标题，其余作正文。仅在启用[匿名入口](anonymous/README.md)后，才可通过项目账号直接公开提交。不要提交私信、敏感文件或未公开评审。
- 维护者按报告人的意愿把公开署名写入对应线索或复核报告的 `credit` 字段。明确要求不署名时填 `"匿名"`，不猜测身份，原始出处单独保留。复核只说明实际检查范围。原作者或旁人提供的相反证据同样应记录。
- 讨论来自 GitHub Issues，可能有索引延迟。页面显示每个关联编号最近至多 50 条匹配结果，更多内容以 GitHub 为准。讨论不自动升级证据或改变结论。涉及骚扰或隐私时请使用 GitHub 举报功能并通知维护者处理原帖。需要永久归档的复核仍可按下文提交材料。

## 快速收录

收录有出处的质疑，按证据和影响选取重点调查。只提供公开链接可用上方表单。在仓库中直接补充 [leads/](leads/README.md) 时，一个独立文件写题名、论文链接、来源链接即可，无需先开 Issue、分配 PT 编号或复算。一个来源可以批量列出多篇，附已有回应或反证。线索直接进入搜索，不改变原案的证据标签。

### 怎样找到更多有出处的质疑

1. 先从已有调查倒查。逐节看报告、附录和引用它的后续研究。只关联作者明确提出具体问题的论文，保留页码。例见[四篇 SIGIR 论文](leads/sigir-recommenders.yaml)，均来自同一项复核，不能算成四份独立证据。
2. 在论文代码仓库中搜索 `is:issue "data leakage"`、`is:issue "wrong evaluation"` 等关键词。查阅已关闭的帖子、作者回应和提问者的更正。一次运行失败或单纯求助只记普通线索。
3. 通过知乎、X、PubPeer、公开 OpenReview 讨论和出版通知追溯原文。按题名、DOI、OpenReview ID 和链接查重。多篇论文共用的计分规则有争议时，写清被质疑的是哪条规则，不给涉及的每篇论文都加一项造假指控。
4. 按[来源类型](leads/README.md#线索类型)填写 `report_type`。有明确核查对象且可能影响主要结果时，再单独选择 `focus`。一般收录不增加复核任务。

外部贡献者可以直接从 fork 提交线索 PR。外部提交的详细档案和独立复核按下方流程办理。

**仓库所有者直推**。仓库所有者本人维护或明确授权代为发布的改动，包括敏感案件更新，免于双人审核。本地检查通过后可直接推送到 `main`。直推会触发构建和 Pages 部署，不运行 PR 的 `Evidence review`。新案和复核的编号、公开出处及[证据标准](STANDARDS.md)保持不变。

## 从 Issue 到 PR

先在 [Issues](https://github.com/alfredszhao-art/cs-paper-trail/issues) 和[已有案例](https://alfredszhao-art.github.io/cs-paper-trail/)搜索标题、DOI 或 OpenReview ID。已有档案直接补证。认领时在任务下评论“我来整理 + 范围”，确认没有重复认领，再 fork，按 [README](README.md#本地构建) 准备 Python 环境。

### 整理新案

找到有录用依据的[公开线索](https://github.com/alfredszhao-art/cs-paper-trail/issues?q=is%3Aissue+is%3Aopen+label%3Alead)。以下假设主仓线索为 #42，实际操作时换成自己的 Issue 号。

```sh
git switch -c case-42
python scripts/new.py case 42
```

脚本使用本地年份、时区和主仓 Issue 号。2027 年运行时会从[模板](templates/case/)创建 `cases/2027/PT-2027-I42/`。I 是大写字母，后面的数字不补零。不得用 fork 里的编号、PR 号或最大编号加一。跨年后旧档留在原目录。

- `case.yaml` 填写论文、录用依据、具体发现、局限和[分类](taxonomy/)。会议年份与入库年份分开。参考[普通案例](cases/2026/PT-2026-0101/)。
- `evidence/sources.yaml` 用 `main` 标记公开报告，按需补充代码、回应、反证等来源。每个来源有独立 ID。
- `timeline.yaml` 的 `source` 对应来源 ID。首次记录时间与 `added_at` 一致，保留引号和时区。只有能确认原事件日期时才写 `occurred_on`。

### 补充案件进展

读者从进展页点「补充进展」，贴公开链接即可。整理者按[状态标准](STANDARDS.md#案件进展)核对版本和疑点。参考 [AIS-Bench 的回应及核查](cases/2026/PT-2026-0013/timeline.yaml) 和 [ISCA 评审流程决定与处分](cases/2026/PT-2026-0001/timeline.yaml)。

- 在 `case.yaml` 用 `claim: {id: fig3-data, zh: 图 3 数据, en: Figure 3 data}` 指明疑点。可用 `authors` 列出已公开的署名，`authors_source` 指向相应来源。无法核实时留空。
- 在 `evidence/sources.yaml` 登记各条公开证据。新进展沿用时间线的 `type`、`source`、`summary` 及带时区的 `recorded_at`，另填唯一 `id`、同一 `claim` 的 ID、`version`（`paper` 或具体版本的来源 ID）和英文 `summary_en`。摘要须说明对象和适用范围。已知的公开日 `occurred_on`、实际核查日 `checked_on` 分开填，加引号并用 YYYY-MM-DD。
- `response` 填 `attribution: direct` 或 `reported`，转述写明转述者。发表状态变化用 `disposition`，填与当前 `case.yaml` 一致的 `resolution`，保留此前的记录。归档时引用对应版本的处置依据。
- `decision` 填 `result: misconduct` 或 `other`。处分另用 `sanction`。两者均须标明 `body`，引用 `role: official` 的公告，注明范围和已知日期。勿把调查总体处罚归到特定作者。
- `review` 引用 `verification` 或 `official` 来源，用 `result: clarified`、`rebutted` 或 `unresolved` 说明复核结果。翻案时追加 `reversal` 或新事件，用 `supersedes: [旧事件ID]` 列出失效记录，必要时同步更改发表状态，保留原文和历史。
- `check` 填 `checked_on` 和包含主来源的 `records` 来源 ID 列表。确实查过且未找到公开决定才用 `result: no-decision`，访问失败用 `unavailable`，仅核对来源用 `checked`。例行核查不改变更新时间、周报和 RSS。

### 独立复核

从单案页点击「独立复核」，或[单独开复核 Issue](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=verification.yml)注明原案与范围。每份复核用自己的主仓 Issue。以下假设复核任务为 #73。

```sh
git switch -c verify-73
python scripts/new.py verify PT-2026-0028 73
```

在原案的 `verifications/0073/report.md` 填写标题和正文，确认顶部 `recorded_at` 是本次记录时间。只提交该目录下的报告及公开附件。编号至少四位，旧 `001/` 保留。没有 Python 时也可直接复制[报告模板](templates/verification/report.md)，自行填写时间。

**不用改原案 YAML。** 构建会把每份新报告汇入时间线与周报，最新进展进入索引和 RSS。原案的证据标签、结论保持不变。若要更正结论，另开更正 PR，保留原始公开出处，添加新的来源与时间线。

### 提交与审核

```sh
python scripts/build.py
python scripts/build.py --check
git status --short
```

外部贡献者只暂存自己的目录，提交并推送到 fork，向主仓 `main` 开 PR 并引用对应 Issue。上面的命令只进行本地操作，不会发帖或提交文件。PR 的两个必需检查均通过后才可合并。

- **Catalog** 检查目录、字段、来源引用、编号冲突、标题和论文链接重复，以及录用依据的类型与链接格式。**链接是否真的证明录用、是否对应这次任务，由人核对。**
- **Evidence review** 检查改动范围和主仓 Issue。每个案例 PR 只动一案，每份复核单独提交。原案或改后为 `author`、`action`、`finding` 时，含降级、删除及补充复核，须有两名不同的非 PR 作者在当前提交上批准。非默认处理结果、回应、处理决定、处分、结论复核和撤销记录也走双人审核，包含修改前和修改后两个版本。机器人不计，推送新提交后需重新审核。凑不齐两人时保留待审。

[维护者](.github/CODEOWNERS)用标签分流任务，合并后关闭已处理的 Issue。暂时无法继续时请在原 Issue 留言释放任务。

| 标签 | 处理方式 |
|---|---|
| [lead](https://github.com/alfredszhao-art/cs-paper-trail/labels/lead) | 查重，追踪公开出处 |
| [needs-acceptance-proof](https://github.com/alfredszhao-art/cs-paper-trail/labels/needs-acceptance-proof) | 补明确录用依据，未找到前暂不建档 |
| [needs-verification](https://github.com/alfredszhao-art/cs-paper-trail/labels/needs-verification) | 看认领留言与复核范围，各自使用独立编号 |
| [correction](https://github.com/alfredszhao-art/cs-paper-trail/labels/correction) | 回应、更正、补证，核对后在原 Issue 说明结果 |

## 什么会进入详细档案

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
