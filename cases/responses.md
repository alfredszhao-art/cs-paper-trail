# 作者确认 · 8

[首页](../README.md) · [按会议查找](../INDEX.md) · [收录规则](../CONTRIBUTING.md)

作者确认了具体问题或实现差异。部分回应由调查方转述，文中已标明。

### C011

**ECCV · 2026 · 宣布撤回 · 测试数据进入训练**

[Stream3D-VLM: Online 3D Spatial Understanding with Incremental Geometry Priors](https://arxiv.org/abs/2606.06891)

保持提问和片段时长不变，平移时间区间并重算答案后，报告者测得 288 对数值题的精确匹配从 283 降至 32。作者确认发布的 4B 模型在训练时误用了 Forward 测试子集。

> 作者表示将撤回 ECCV 论文。尚未据此确认会议已完成撤稿，也不外推至其他权重。

[录用依据 · ECCV 2026 录用名单 · Stream3D-VLM](https://eccv.ecva.net/Conferences/2026/AcceptedPapers) · [SGEthan · GitHub #11](https://github.com/hanxunyu/Stream3D-VLM/issues/11) · [回应或更正](https://github.com/hanxunyu/Stream3D-VLM/issues/11#issuecomment-8142784466) · [会议海报](https://eccv.ecva.net/virtual/2026/poster/3538) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C011+)

---

### C012

**ICLR · 2027 · 录用后撤回 · 合成训练曲线**

[Agent-Reflex: Teaching Language Agents to Act Reflectively](https://openreview.net/forum?id=pIJ0FMoWhq)

SRI 用同一随机序列重现图 4(b) 六种算法的 24 条训练曲线。该图是摘要所称训练稳定性的唯一直接依据。

> SRI 记录第一作者称图中误用了占位数据，并发布更正材料。录用后撤回，arXiv 撤回声明仅称计算问题有待核实。

[录用依据 · SRI 记录 · 录用后撤回](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-pIJ0FMoWhq) · [ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-pIJ0FMoWhq) · [回应或更正](https://arxiv.org/abs/2610.17953v2) · [更正材料](https://github.com/RUC-NLPIR/Agent-Reflex/blob/f494557d7d66adc333771b071a9721f5fc21c142/experiment_results_bundle.zip) · [后续讨论](https://github.com/RUC-NLPIR/Agent-Reflex/issues/9) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C012+)

---

### C013

**ICLR · 2027 · 录用后申请撤回 · 占位数据**

[AIS-Bench: An AI Scientist Benchmark for Autonomous Scientific Discovery](https://openreview.net/forum?id=RT78MFtfKQ)

图 3 用 300 次试验论证新颖性与结构对齐的关系。SRI 发现两套系统的 150 对横坐标完全一致，可由种子 42 的随机序列重现。

> 据 SRI 转述，第一作者承认误用了设计图表时的随机占位值，已向程序主席申请撤回。是否完成撤回尚未核实。

[录用依据 · SRI 记录 · 录用后申请撤回](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-RT78MFtfKQ) · [ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-RT78MFtfKQ) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C013+)

---

### C014

**ICLR · 2027 · 录用后撤回 · 占位数据**

[BRIDGE: Robustness as Dynamic Generalization without Parameter Updates](https://openreview.net/forum?id=t09qJcvW7h)

SRI 用平滑趋势叠加随机噪声重现图 4(c) 的四条在线适应曲线和图 4(d) 的两条曲线，涉及与基线的性能比较。

> 据 SRI 记录，作者解释为 AI 生成的占位数据，论文录用后已撤回。

[录用依据 · SRI 记录 · 录用后撤回](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-t09qJcvW7h) · [ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-t09qJcvW7h) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C014+)

---

### C015

**ICLR · 2027 · 录用后撤回 · 合成训练曲线**

[Learning Task-State Abstractions for Long-Horizon Database Agents](https://openreview.net/forum?id=CQhfkgeoPM)

SRI 用指数趋势叠加随机噪声重现图 2 中四条准确率曲线的 164 个点，图 9 左侧 123 个奖励分量点也可按随机数序列重现。

> 据 SRI 记录，作者称 AI 将实测结果替换成随机数据，论文录用后已撤回。该原因未经独立确认。

[录用依据 · SRI 记录 · 录用后撤回](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-CQhfkgeoPM) · [ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-CQhfkgeoPM) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C015+)

---

### C016

**ICLR · 2027 · 获录用 · 模拟重复实验**

[Beyond Validation Loss: Coverage and Reliability Dynamics in Robot Policy Pretraining](https://openreview.net/forum?id=XQ4fu2Go1z)

SRI 的检索表记录第 18 页图 8 的第二个随机种子曲线由第一个种子的结果模拟而来，不能作为第二次独立运行的证据。

> 据 SRI 转述，作者确认这是编程助手生成的模拟曲线。未见直接公开的作者声明。

[录用依据 · SRI 检索表 · #28544 标为 Accepted](https://www.sri.inf.ethz.ch/assets/blog/iclr2027-irregularities/iclr2027-submissions.json) · [ETH Zürich SRI Lab · 检索表 notes #28544（XQ4fu2Go1z）](https://www.sri.inf.ethz.ch/assets/blog/iclr2027-irregularities/iclr2027-submissions.json) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C016+)

---

### C017

**ICLR · 2026 · 已更正图表 · 占位数据**

[PRO-MOF: Policy Optimization with Universal Atomistic Models for Controllable MOF Generation](https://proceedings.iclr.cc/paper_files/paper/2026/hash/f7f47a73d631c0410cbc2748a8015241-Abstract-Conference.html)

SRI 记录第一作者确认第 8、9 页图 3、4 使用了占位图，原图无法直接支撑对应的实验走势。

> 作者已发布更正图、代码和日志。此处保留原版本记录，未复跑更正后的实验。

[录用依据 · ICLR 2026 论文集](https://proceedings.iclr.cc/paper_files/paper/2026/hash/f7f47a73d631c0410cbc2748a8015241-Abstract-Conference.html) · [ETH Zürich SRI Lab · 检索表 notes #10487（BIzrFlp0hv）](https://www.sri.inf.ethz.ch/assets/blog/iclr2027-irregularities/iclr2027-submissions.json) · [回应或更正](https://github.com/pone7/PRO-MOF/tree/ff3c83f3ff7954448cc6c8ac1bc268c138b26564) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C017+)

---

### C018

**WWW · 2026 · 短文 · 论文与实验路径不同**

[Breaking Semantic-Aware Watermarks via LLM-Guided Coherence-Preserving Semantic Injection](https://doi.org/10.1145/3774904.3792912)

作者在 README 说明，已发表实验使用默认实现，没有一次使用第 2.1 至 2.2 节完整描述的三道过滤组合。

> 仓库已主动披露两种模式，按论文公式实现的版本标为未验证。尚无两者差额。

[录用依据 · WWW 2026 论文集](https://doi.org/10.1145/3774904.3792912) · [ReproCheck W753](https://reprocheck.com/paper?id=www26-w753) · [回应或更正](https://github.com/ZhengGao-30/CSI-Attack/blob/8723e362835a6a61efd11b61f677b3321face3fa/README.md#L347-L351) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C018+)

---
