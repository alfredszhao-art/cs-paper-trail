# 独立复核 · 26

[首页](../README.md) · [按会议查找](../INDEX.md) · [收录规则](../CONTRIBUTING.md)

有研究者给出过逐项对照、复算或重测。评测工具的缺陷、数据污染和比较条件变化都不能直接归因于原作者。

### C019

**ICLR · 2027 · 录用后撤回 · 跨论文复用实验结果**

[GEAR: Generative Efficient Gap Amplification for Goal-Conditioned Reinforcement Learning](https://openreview.net/forum?id=RoZ1M00W0a)

SRI 指出图 3、7 的两组机器人实验与 TD-MPC2 的曲线相符，八项 DMC 任务仅需将原曲线乘约 0.931，部分演示视频也逐帧对应。

> 据 SRI 记录，第一作者在录用后撤回论文并发布实际结果。复核涉及三组基准中的两组。 SRI 所引外部声明访问受限。

[录用依据 · SRI 记录 · 录用后撤回](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-RoZ1M00W0a) · [ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-RoZ1M00W0a) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C019+)

---

### C020

**ICLR · 2027 · 获录用 · 合成实验图**

[Diagnosing Recoverability: Suppression-Like vs. Overwrite-Like Capability Loss in LLM Post-Training](https://openreview.net/forum?id=ifnqPJaf0e)

SRI 用同一随机数生成脚本重现图 3 的 2,604 个点，其中部分四分位区间与表 7 不符。图 3 用于说明两类能力损失的恢复差异。

> 作者将图 1 标作示意图，图 3 没有相同说明。SRI 明确指出摘要的主要指标仍可能正确。

[录用依据 · SRI 记录 · 获录用](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-ifnqPJaf0e) · [ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-ifnqPJaf0e) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C020+)

---

### C021

**ICLR · 2027 · 获录用 · 合成多次运行记录**

[ENGRAM: Associative Recall for Prolonged Test-Time Adaptation](https://openreview.net/forum?id=bkwlR0ND2g)

图 8 将细线标为五次不同种子的运行结果。SRI 从粗线均值加同一随机序列的连续片段重现 40 条细线共 800 点。

> 复核质疑各次运行与波动范围的证据，单凭这一结果不能判断均值是否源自实测。

[录用依据 · SRI 记录 · 获录用](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-bkwlR0ND2g) · [ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-bkwlR0ND2g) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C021+)

---

### C022

**ICLR · 2027 · 获录用 · 合成相关性数据**

[Not All Privilege Is Distillable: Calibrating Teacher Corrections for Few-Step Video Generation](https://openreview.net/forum?id=ZFCw6a3QKH)

SRI 用种子 2027 生成图 3(c) 的全部 184 个条件点，计算得到的 Spearman 相关系数为 −0.829，与论文报告的 −0.83 吻合。

> 论文称每个条件汇总了五次训练和四个生成种子，复核针对该关联及相关分组分析。

[录用依据 · SRI 记录 · 获录用](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-ZFCw6a3QKH) · [ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-ZFCw6a3QKH) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C022+)

---

### C023

**ICLR · 2027 · 获录用 · 合成实验图**

[Verifiable Paper-to-Video Generation](https://openreview.net/forum?id=wUmx9uhfE5)

SRI 用种子 42 的随机序列重现图 4 左侧五个系统、每个系统 40 篇论文的全部 400 个坐标。图中 EPM 中心值与表 1 不一致。

> SRI 提出可能是未替换的占位图。正文曾以该图解释系统性差距，表 1 的数值是否有误仍需独立核实。

[录用依据 · SRI 记录 · 获录用](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-wUmx9uhfE5) · [ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-wUmx9uhfE5) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C023+)

---

### C024

**ICLR · 2027 · 获录用 · 训练曲线异常**

[Uncertainty-Driven Trustworthy Multi-modal Information Bottleneck Clustering](https://openreview.net/forum?id=n9zG3wmMK9)

SRI 从图 3 的损失曲线去除趋势后，发现 Scene15 和 RGBD 的残差与种子 42 的随机序列相关系数分别为 0.99 和 0.91。

> SRI 未能恢复完整趋势公式，仅报告残差匹配。不能据此推断聚类分数失实。

[录用依据 · SRI 记录 · 获录用](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-n9zG3wmMK9) · [ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-n9zG3wmMK9) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C024+)

---

### C025

**ICLR · 2027 · 录用后撤回 · 可视化数据异常**

[Beyond Retrieval: Progressive Latent Memory Evolution for Streaming Video Understanding](https://openreview.net/forum?id=hoVTOkIhvt)

SRI 报告图 5(c) 中标作 t-SNE 的 45 个文本点有 40 个与种子 42 的随机序列经变换后的距离小于 3 个排版点。该图用于论证表征分离。

> 仅部分匹配，图像点和潜变量点没有相同证据。SRI 标注论文在录用后撤回，未注明撤回原因。

[录用依据 · SRI 记录 · 录用后撤回](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-hoVTOkIhvt) · [ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-hoVTOkIhvt) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C025+)

---

### C026

**ICLR · 2027 · 获录用 · 基线成绩差异**

[Towards Hierarchical Invariant Semantics for Inductive Knowledge Graph Reasoning](https://openreview.net/forum?id=6vvzb6nMSe)

SRI 比对表 1 与三篇原文的 108 个基线数值，25 项不同，其中 13 项使基线跌至 HiKGR 以下。KnowFormer 在同一划分的三个指标均低了 0.100。

> 附录 C.1 称使用官方实现重评基线。是否由重跑造成差异仍需原始运行记录，不据此判断意图。

[录用依据 · SRI 记录 · 获录用](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-6vvzb6nMSe) · [ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-6vvzb6nMSe) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C026+)

---

### C027

**ICLR · 2024 · 跨论文预测曲线高度相关**

[Time-LLM: Time Series Forecasting by Reprogramming Large Language Models / TimeMixer: Decomposable Multiscale Mixing for Time Series Forecasting](https://proceedings.iclr.cc/paper_files/paper/2024/hash/680b2a8135b9c71278a09cafb605869e-Abstract-Conference.html)

Time-LLM 图 8(a,b) 与 TimeMixer 图 18(a,b) 分别标作 Time-LLM、GPT4TS 和 TimeMixer、SCINet。排除共同输入，仅比较 M4 未来 18 步预测，两对曲线的相关系数均超过 0.999999。

> 两篇为同一对照事件。共同基线 TimesNet 和 Autoformer 的预测也重合。无法由此判断复用方向、原因或总体误差。

[录用依据 · ICLR 2024 论文集](https://proceedings.iclr.cc/paper_files/paper/2024/hash/680b2a8135b9c71278a09cafb605869e-Abstract-Conference.html) · [ETH Zürich SRI Lab 线索 · 本库复算 TimeMixer 图 18](https://proceedings.iclr.cc/paper_files/paper/2024/file/a7ac8a21e5a27e7ab31a5f42a0117bdb-Paper-Conference.pdf#page=27) · [关联原文 1](https://proceedings.iclr.cc/paper_files/paper/2024/hash/a7ac8a21e5a27e7ab31a5f42a0117bdb-Abstract-Conference.html) · [SRI 线索表](https://www.sri.inf.ethz.ch/assets/blog/iclr2027-irregularities/iclr2027-submissions.json) · [复算脚本](../checks/iclr_figures.py) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C027+)

---

### C028

**ICLR · 2025 · 训练曲线异常**

[Neural Exploratory Landscape Analysis for Meta-Black-Box-Optimization](https://proceedings.iclr.cc/paper_files/paper/2025/hash/27b89ae947228a7195861e3eb307d1a8-Abstract-Conference.html)

NeurELA 图 4 用六条曲线说明微调效率。各曲线纵坐标的二阶差分与 NumPy RandomState(42) 连续六段、每段 100 个标准正态数的二阶差分相关系数均超过 0.994。

> 正文第 9 页用该图支撑少量训练即可适应新任务。这里只核对曲线波动，不涉及图 3 的零样本结果。

[录用依据 · ICLR 2025 论文集](https://proceedings.iclr.cc/paper_files/paper/2025/hash/27b89ae947228a7195861e3eb307d1a8-Abstract-Conference.html) · [ETH Zürich SRI Lab 线索 · 本库复算 #5530](https://proceedings.iclr.cc/paper_files/paper/2025/file/27b89ae947228a7195861e3eb307d1a8-Paper-Conference.pdf#page=8) · [SRI 线索表](https://www.sri.inf.ethz.ch/assets/blog/iclr2027-irregularities/iclr2027-submissions.json) · [复算脚本](../checks/iclr_figures.py) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C028+)

---

### C029

**ICLR · 2026 · 学习曲线异常**

[Simplicial Embeddings Improve Sample Efficiency in Actor–Critic Agents](https://proceedings.iclr.cc/paper_files/paper/2026/hash/bffac03a2830d04dc69c6d26c15cd2e4-Abstract-Conference.html)

图 38 称汇总 18 款游戏各三次运行的结果。两条曲线的二阶差分与 NumPy default_rng(0) 连续两段、每段 120 个标准正态数的二阶差分相关系数均超过 0.9999。

> 未复核误差带和原始运行。仅核对图 38 中 PQN 与加入 SEM 后的学习曲线，不外推至其他任务。

[录用依据 · ICLR 2026 论文集](https://proceedings.iclr.cc/paper_files/paper/2026/hash/bffac03a2830d04dc69c6d26c15cd2e4-Abstract-Conference.html) · [ETH Zürich SRI Lab 线索 · 本库复算 #18504](https://proceedings.iclr.cc/paper_files/paper/2026/file/bffac03a2830d04dc69c6d26c15cd2e4-Paper-Conference.pdf#page=45) · [SRI 线索表](https://www.sri.inf.ethz.ch/assets/blog/iclr2027-irregularities/iclr2027-submissions.json) · [复算脚本](../checks/iclr_figures.py) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C029+)

---

### C030

**ICLR · 2026 · 训练曲线异常**

[Maximizing Incremental Information Entropy for Contrastive Learning](https://proceedings.iclr.cc/paper_files/paper/2026/hash/bc1d640f841f752c689aae20b31198c1-Abstract-Conference.html)

图 5 用增量熵与 InfoNCE 损失解释训练收敛。两条曲线的二阶差分与 NumPy RandomState(42) 连续两段、每段 100 个标准正态数的二阶差分相关系数分别为 0.974、0.980。

> 第 9 页正文将图 4、5 用作收敛加快的证据。此处仅检验图 5，不能据此判断图 4 的准确率。

[录用依据 · ICLR 2026 论文集](https://proceedings.iclr.cc/paper_files/paper/2026/hash/bc1d640f841f752c689aae20b31198c1-Abstract-Conference.html) · [ETH Zürich SRI Lab 线索 · 本库复算 #12571](https://proceedings.iclr.cc/paper_files/paper/2026/file/bc1d640f841f752c689aae20b31198c1-Paper-Conference.pdf#page=10) · [SRI 线索表](https://www.sri.inf.ethz.ch/assets/blog/iclr2027-irregularities/iclr2027-submissions.json) · [复算脚本](../checks/iclr_figures.py) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C030+)

---

### C031

**WWW · 2017 · 测试集选轮次**

[Neural Collaborative Filtering](https://doi.org/10.1145/3038912.3052569)

复核在原代码中发现训练轮数通过测试数据选择。重新调优基线后，所提方法未稳定超过非神经网络方法。

> 基线调优和选轮次都发生了变化，无法把差额单独归于某一项。

[录用依据 · WWW 2017 论文集](https://doi.org/10.1145/3038912.3052569) · [Ferrari Dacrema 等 §4.3](https://arxiv.org/pdf/1911.07698#page=12) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C031+)

---

### C032

**IJCAI · 2017 · 各指标分别取测试峰值**

[Deep Matrix Factorization Models for Recommender Systems](https://www.ijcai.org/proceedings/2017/447)

复核检查作者提供的实现，发现命中率和 NDCG 分别取各轮测试最优值，两个数可能不属于同一模型。

> 复核使用验证集早停并统一轮次。原实现由作者单独提供。

[录用依据 · IJCAI 2017 论文集](https://www.ijcai.org/proceedings/2017/447) · [Ferrari Dacrema 等 §4.4](https://arxiv.org/pdf/1911.07698#page=12) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C032+)

---

### C033

**IJCAI · 2018 · 各指标分别取测试峰值**

[NeuRec: On Nonlinear Transformation for Personalized Ranking](https://www.ijcai.org/proceedings/2018/510)

复核指出不同指标可从不同训练轮次取测试峰值。四个常用数据集上有三个被多种基线稳定超过。

> 研究者与原作者沟通过，原报告与复测差异仍未完全解释。

[录用依据 · IJCAI 2018 论文集](https://www.ijcai.org/proceedings/2018/510) · [Ferrari Dacrema 等 §4.6](https://arxiv.org/pdf/1911.07698#page=13) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C033+)

---

### C034

**IJCAI · 2018 · 数据划分与测试集选轮次**

[CoupledCF: Learning Explicit and Implicit User-item Couplings in Recommendation for Deep Collaborative Filtering](https://www.ijcai.org/proceedings/2018/509)

提供的数据划分与论文所述流程不一致，并用测试集选训练轮数。复核中两套数据各有传统方法占优。

> 部分对照使用默认超参数，也可能影响比较。

[录用依据 · IJCAI 2018 论文集](https://www.ijcai.org/proceedings/2018/509) · [Ferrari Dacrema 等 §4.7](https://arxiv.org/pdf/1911.07698#page=13) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C034+)

---

### C035

**IJCAI · 2018 · 测试峰值与冷启动**

[DELF: A Dual-Embedding based Deep Latent Factor Model for Recommendation](https://www.ijcai.org/proceedings/2018/462)

作者分享的实现选用测试过程最佳值。按纯协同过滤常用设置排除 Amazon Music 中的冷启动物品后，复测优势消失。

> 冷启动处理改变了评测对象，结论限于可比较的设置。

[录用依据 · IJCAI 2018 论文集](https://www.ijcai.org/proceedings/2018/462) · [Ferrari Dacrema 等 §4.8](https://arxiv.org/pdf/1911.07698#page=14) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C035+)

---

### C036

**IJCAI · 2018 · 测试集与基线设置**

[Outer Product-based Neural Collaborative Filtering](https://www.ijcai.org/proceedings/2018/308)

复核发现测试数据参与选轮次，基线嵌入维度统一固定为 64。重新评测后，近邻基线在两个数据集上几乎全面领先。

> 统一维度本身可以是设计选择，复核同时改变了调参方法。

[录用依据 · IJCAI 2018 论文集](https://www.ijcai.org/proceedings/2018/308) · [Ferrari Dacrema 等 §4.9](https://arxiv.org/pdf/1911.07698#page=14) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C036+)

---

### C037

**KDD · 2018 · 测试峰值与指标实现**

[Leveraging Meta-path based Context for Top-N Recommendation with A Neural Co-Attention Model](https://doi.org/10.1145/3219819.3219965)

不同轮次的测试峰值被组合报告，NDCG 计算也与常用定义有别。物品近邻方法在复测中各指标均领先。

> 实现固定了元路径，复核团队只在较小的 MovieLens 数据上可靠复现。

[录用依据 · KDD 2018 论文集](https://doi.org/10.1145/3219819.3219965) · [Ferrari Dacrema 等 §4.10](https://arxiv.org/pdf/1911.07698#page=14) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C037+)

---

### C038

**RecSys · 2018 · 测试物品分布偏移**

[Spectral Collaborative Filtering](https://doi.org/10.1145/3240323.3240343)

唯一表现有竞争力的数据集使用作者提供的划分。图 2b 显示测试物品热度分布异常，重新随机划分后落后于非个性化基线。

> 复核支持划分方式影响比较，无法据此判断产生原因。

[录用依据 · RecSys 2018 论文集](https://doi.org/10.1145/3240323.3240343) · [Ferrari Dacrema 等 §4.12](https://arxiv.org/pdf/1911.07698#page=15) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C038+)

---

### C039

**ICLR · 2024 · 题面泄露解法**

[SWE-bench: Can Language Models Resolve Real-World GitHub Issues?](https://arxiv.org/abs/2310.06770)

复核者逐项对照 SWE-Agent 与 GPT-4 通过的补丁及原始 PR，在 251 个成功样例中找到 82 个已有解法出现在问题或评论中的样例。

> 32.67% 的分母仅为该组合当时通过的样例。看得到解法也不能证明代理一定用了它。

[录用依据 · ICLR 2024 论文集](https://proceedings.iclr.cc/paper_files/paper/2024/hash/edac78c3e300629acfe6cbe9ca88fb84-Abstract-Conference.html) · [Aleithan 等 · SWE-Bench+](https://arxiv.org/pdf/2410.06992#page=4) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C039+)

---

### C040

**ICLR · 2021 · 错题影响排名**

[Measuring Massive Multitask Language Understanding](https://arxiv.org/abs/2009.03300)

对 Virology 抽查样本剔除错误题后，Llama 3.1 Instruct Turbo 405B 在该项复测中由第 16 升至第 1。

> 排名限于该研究的模型集合及子样本，不能推广为整个 MMLU 的排名变化。

[录用依据 · ICLR 2021 · 论文首页会议标识](https://openreview.net/pdf?id=d7KBjmI3GmQ#page=1) · [Gema 等 · MMLU-Redux](https://arxiv.org/pdf/2406.04127#page=5) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C040+)

---

### C041

**NeurIPS · 2023 · 数据集与基准 · 数值评分失真**

[LegalBench: A Collaboratively Built Benchmark for Measuring Legal Reasoning in Large Language Models](https://proceedings.neurips.cc/paper_files/paper/2023/hash/89e44582fd28ddfea1ea4dcb0ebbf4b0-Abstract-Datasets_and_Benchmarks.html)

在 SARA 的 96 道数值题上，保留模型输出与参考答案，只修正小数解析和零值处理后，不同模型的判对数从 8 至 9 升至 87 至 91。

> 只涉及该任务、该版本和所测输出，未重算完整榜单。

[录用依据 · NeurIPS 2023 论文集](https://proceedings.neurips.cc/paper_files/paper/2023/hash/89e44582fd28ddfea1ea4dcb0ebbf4b0-Abstract-Datasets_and_Benchmarks.html) · [Xiao 等 · 表 1 右侧](https://arxiv.org/pdf/2611.07042#page=6) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C041+)

---

### C042

**NeurIPS · 2021 · 数据集与基准 · 基准与语料重合**

[Measuring Coding Challenge Competence With APPS](https://arxiv.org/abs/2105.09938)

研究报告 APPS 样本重合率为 10.8%。在被标记为重合的题上，StarCoder-7B 的 Pass@1 是其余题的 4.9 倍。

> 重合组与非重合组难度可能不同，差距不能直接当作记忆带来的因果效应。

[录用依据 · NeurIPS 2021 · Datasets and Benchmarks](https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/hash/c24cd76e1ce41366a4bbe8a49b02a028-Abstract-round2.html) · [Zhou 等 · LessLeak-Bench](https://arxiv.org/pdf/2502.06215#page=3) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C042+)

---

### C043

**NeurIPS · 2023 · 数据集与基准 · 未来信息进入评测**

[Temporal Graph Benchmark for Machine Learning on Temporal Graphs](https://proceedings.neurips.cc/paper_files/paper/2023/hash/066b98e63313162f6562b35962671288-Abstract.html)

研究者按预测时点限制标签可见性后，使用标签的受测方法 NDCG@10 相对下降 3% 至 17%，只用边的方法基本不受这一改动影响。

> 仅限节点亲和力任务。边信息本身在部分数据集上的时间泄漏由研究另行分析。

[录用依据 · NeurIPS 2023 论文集](https://proceedings.neurips.cc/paper_files/paper/2023/hash/066b98e63313162f6562b35962671288-Abstract.html) · [Wang 等 · TGB 时间审计](https://arxiv.org/pdf/2611.30289#page=2) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C043+)

---

### C044

**ICLR · 2024 · 匹配规则误判**

[WebArena: A Realistic Web Environment for Building Autonomous Agents](https://arxiv.org/abs/2307.13854)

复核发现子串匹配会误收答案，并质疑模型裁判的一致性。研究在所测系统上报告了 1.4% 至 5.2% 的成绩高估。

> 范围限于研究中的版本和系统，不能用该区间统一修正后续榜单。

[录用依据 · ICLR 2024 论文集](https://proceedings.iclr.cc/paper_files/paper/2024/hash/4410c0711e9154a7a2d26f9b3816d1ef-Abstract-Conference.html) · [Zhu 等 · Agentic Benchmark Checklist](https://arxiv.org/pdf/2507.02825#page=8) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C044+)

---
