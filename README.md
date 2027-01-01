# 计算机顶会论文核查索引

**[按会议查论文](INDEX.md) · [贴一个链接提交线索](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=report.yml) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml)**

只收有明确录用依据的计算机顶会论文。把散落在 GitHub、知乎、Reddit、OpenReview 和学术调查里的证据放回同一个事件。可以查谁提出了问题、证据在哪一页、作者怎么回应、哪些问题仍没有答案。

<!-- counts -->
**60 个事件**均涉及已录用论文，覆盖 **11 个会议**。

| 证据与范围 | 事件数 |
| --- | ---: |
| [正式处理](cases/decisions.md) | 9 |
| [作者确认具体问题](cases/responses.md) | 8 |
| [独立复核](cases/studies.md) | 26 |
| [公开代码待复核](cases/code.md) | 17 |
<!-- /counts -->

**统计单位是事件。** 同一论文的多条质疑合并，关联论文涉及同一事件也只计一次。已录用后撤回的论文保留并标明后续情况。拒稿、未证实录用的投稿和现场演示不收。录用状态与问题是否成立分别核对，收录不代表认定造假。

## 从这几条开始

- [CVPR 2022 · E2V-SDE](cases/decisions.md#c010) 汇总了 Reddit、知乎、GitHub、逐段比对视频及 arXiv 管理员的撤回说明。
- [ECCV 2026 · Stream3D-VLM](cases/responses.md#c011) 改变视频时间区间后，288 对问题中答对的从 283 降到 32。作者随后确认训练数据混入了测试子集。
- [ICLR 2027 · Agent-Reflex](cases/responses.md#c012) 调查团队用同一随机序列重建图 4(b) 的 24 条曲线。条目附撤回声明及更正材料。
- [ICLR 2024 · Time-LLM 与 TimeMixer](cases/studies.md#c027) 对照两篇论文中标为不同模型的预测曲线。可以[自己复算](checks/README.md)。
- [NeurIPS 2025 · dfPO](cases/code.md#c045) 公开笔记本对重新抽样的数值做显著性检验。还需确认论文实际使用了哪些统计输入。

## 一起查

1. 在 [ICLR](INDEX.md#iclr)、[NeurIPS / NIPS](INDEX.md#neurips)、[WWW](INDEX.md#www) 或[完整索引](INDEX.md)里搜论文名。已有条目可以直接点末尾的「补证或纠错」。
2. 找不到就[贴原帖链接](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=report.yml)。需要 GitHub 账号，无需写代码或提交 PR。标题已预填。
3. 新线索先进入 [Issues](https://github.com/alfredszhao-art/cs-paper-trail/issues)。核对人把同一问题的转载、反证、作者回应和处置合并到同一编号。

部分案例来自 [ETH Zürich SRI 的 ICLR 专项调查](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities)，不同会议的数量反映来源覆盖范围，不能用来比较不端发生率。使用 AI 辅助检索、翻译、整理和复算，未逐篇重跑原实验。

[收录标准与来源](CONTRIBUTING.md) · [结构化数据](data/cases.json) · [图表复算](checks/README.md)
