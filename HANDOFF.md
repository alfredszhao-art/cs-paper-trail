# PaperTrail 交接

**交接快照 · 2026-12-31（太平洋时间） · 68 个事件 · 13 个会议 · 距首批 100 个还差 32 个。**

[GitHub 首页](README.md) · [全部案例](INDEX.md) · [最新进展](index/latest.md) · [跨论文关联](index/links.md) · [收录标准](STANDARDS.md)

## 目标与当前阶段

PaperTrail 是一个持续更新、允许独立复核的学术诚信案例库。把分散在调查报告、论文、代码、GitHub、知乎、Reddit 和作者回应中的证据，按事件归到一起。长期面向全球研究者，当前聚焦 AI 和计算机顶会。

**当前先搭框架、扩大已录用论文的覆盖面。** 优先汇总别人已经公开发现的问题。每条能找到原文、公开报告、具体疑点、已有回应和局限即可。没有把握的部分标明未核实，后续再选重点深挖。收录不等于认定造假。

## 已完成

- 初版 100 条中移除了 39 条没有录用依据的投稿和 1 条演示，保留 60 个事件。随后新增 8 个，涉及 ICML 4 个、WWW 1 个、SIGIR 3 个。**当前总数为 68，不按最大编号 0108 计数。**
- 证据标签分布为公开报告待核 17、独立复核 32、作者确认 10、正式处理记录 8、正式调查认定 1。独立复核包括外部研究者的工作。本库有 4 个事件附复算文件，见 [0027](cases/2026/PT-2026-0027/) 至 [0030](cases/2026/PT-2026-0030/)。
- 已生成 GitHub 首页、单案报告、九个分类维度、最新更新、周报、跨论文关联、JSON 与 RSS。可从 [ICLR](index/by-venue/ICLR.md)、[NeurIPS](index/by-venue/NeurIPS.md)、[ICML](index/by-venue/ICML.md) 开始。
- 静态搜索页已在本地试过组合筛选、详情和移动端查询。**尚未启用 GitHub Pages。** 来源清单、拟检查间隔和状态页已落盘，尚未接通采集、去重队列、定时更新或自动发布。周报与 RSS 在运行生成脚本时更新。

## 目录与编辑入口

| 路径 | 用途 |
|---|---|
| [cases/2026/](cases/2026/) | 按首次入库年归档，每个事件一个目录。普通样例见 [0101](cases/2026/PT-2026-0101/)，含复算的样例见 [0028](cases/2026/PT-2026-0028/)。 |
| `case.yaml` | 论文与录用依据、摘要、局限、多标签、关联特征和署名。 |
| `evidence/sources.yaml`、`timeline.yaml` | 原始证据链接、来源 ID、回应与更正时间线。复核材料可放在 `verifications/001/`。 |
| [taxonomy/](taxonomy/) | 学科、研究方向、会议、问题、检测方法、证据、处理结果与影响范围。 |
| [scripts/catalog.py](scripts/catalog.py)、[scripts/build.py](scripts/build.py) | 读取规范数据，生成所有展示与导出文件。[tools/build.py](tools/build.py) 保留旧命令入口。 |
| [index/](index/)、[data/](data/)、[feed.xml](feed.xml) | 派生目录和导出。不要直接编辑这些文件、根目录首页或单案 README。 |
| [website/](website/) | 静态检索界面，读取 `data/cases.json` 和 `data/taxonomy.json`。根目录 `index.html` 由脚本生成。 |
| [sources/](sources/) | 来源登记和实际检查状态。配置中的频率是目标，空白不代表已查。 |
| [checks/](checks/) | 已有的 ICLR 图形复算和撤稿记录核对工具。常规整理无需运行。 |

## 已定规则

1. **只收已录用的计算机顶会论文。** 先找论文集、录用名单、会议日程或明确的公开录用记录。没有录用依据就跳过，不继续搜拒稿、未决投稿、单独预印本和演示。已录用后撤回的保留，注明处理结果。部分 ICLR 2027 条目依据 ETH SRI 的逐案记录，未从 OpenReview 逐篇独立确认。
2. **一事一档。** 同一论文的多条线索补进原档。跨两篇论文的同一对照只计一个事件。先用标题、DOI、OpenReview ID 和现有链接查重，不把转载当新增。
3. **编号永久保留。** 旧 C009 和 C062–C100 退役，不回填。旧 C 编号、锚点和对应 PT 编号保留，不重新排序。新档使用 `cases/YYYY/PT-YYYY-NNNN/`，年份取首次收录年，会议年份独立填写。同一归档年继续添加时，2026 年下一号是 `PT-2026-0109`。跨年新建相应年份目录，旧档不搬家。
4. **问题和方法分开。** `issues` 写疑点，`methods` 写检测办法。证据状态、处理结果和影响范围也分别记录。相同种子、生成器或数据划分只能作为关联线索。
5. **材料和判断分开。** 保留可定位的公开出处、版本、作者解释、更正和反证。来源不清就留空或标未核实。`recorded_at` 是数据库记录时间，事件发生日有依据才写 `occurred_on`。

## 接下来做什么

1. 从 **68 继续补 32 个事件**。先按 ICLR、NeurIPS／NIPS、ICML 等会议查已发表论文，结合 [ETH SRI](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities)、[ICML 公开复核汇总](https://huggingface.co/blog/icml-2026-open-reproductions)、[Benchmark Almanac](https://github.com/brianlzhou/benchmark-almanac) 及引用的原始报告。只整理已有公开发现。材料不足跳过，不为凑数降低录用门槛。
2. 新增时参照现有案例填写三份 YAML，用新 ID、真实入库时间和对应来源，清掉样例遗留的旧编号、关联和复核附件。更新旧案时沿用 ID，追加来源与时间线。
3. 在仓库根目录使用 Python 3.10+ 运行下列命令。最后一步仅比对生成文件，不核验论文结论。

~~~sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/build.py
python scripts/build.py --check
~~~

4. 查看首页计数、会议目录和新增单案，数据与派生文件一起提交。随后再考虑静态站部署和来源追踪。部署确认可访问后再填 [scripts/catalog.py](scripts/catalog.py) 的 `SITE` 并重新生成。自动发现先入待核队列，人工决定是否写进正式库。

## 当前明确不做

- 先不做贡献者体系、招募、投稿流程扩展或社区运营，保留原有入口即可。
- 不开发 `detectors/`、`campaigns/`、`tasks/`、Token 贡献系统或大规模自动审稿。
- 搜集阶段不逐篇复算、不额外加自动校验、不为一条疑点长期停工。也不把传言、自动判定或复现失败写成不端认定。
- 不把计划中的检查频率、24 小时更新目标、未部署的网站或尚未完成的 100 个事件写成已实现。
