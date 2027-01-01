# 投稿 · 39

[首页](../README.md) · [按会议查找](../INDEX.md) · [收录规则](../CONTRIBUTING.md)

只涉及公开投稿。以下记录均来自 ETH Zürich SRI 的逐案分析，未查到录用依据。状态以首篇投稿为准，关联稿件的结局可能不同。拒稿或撤回原因不能从处理结果倒推。

### C062

**ICLR · 2027 · 投稿 · 拒稿 · 疑似合成图表**

[Momentum for Reasoning: Dense Intrinsic Signals in Policy Optimization](https://openreview.net/forum?id=znMifjkjwr)

图 2c、4、6 的 10 条训练曲线共 2,163 个顶点可由一组固定种子的脚本重现，两条基线连峰值形状也按比例对应。

> 作者在答辩解释了熵的统计对象并修改坐标轴，SRI 对比后认为曲线未变。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-znMifjkjwr) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C062+)

---

### C063

**ICLR · 2027 · 投稿 · 拒稿 · 疑似合成图表**

[DSE-GRPO: Differential Semantic Entropy for Debiased Noisy-Rollout Policy Optimization](https://openreview.net/forum?id=9tCqG6qhEe)

图 4 用于比较策略熵衰减，两条线可由预设的衰减常数 20 和 24 加同一随机序列重建。图 3 奖励曲线也能重建。

> 关键在于熵下降速度是否来自训练日志。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-9tCqG6qhEe) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C063+)

---

### C064

**ICLR · 2027 · 投稿 · 拒稿 · 疑似合成图表**

[IBEC-MVC:INFORMATION BOTTLENECK EHANCED CONTRASTIVE MULTI-VIEW CLUSTERING VIA PROGRESSIVE MATRIX FACTORIZATION](https://openreview.net/forum?id=k3WJE02qjS)

图 3 的 10 条聚类收敛曲线可用指数衰减叠加噪声重建，所提方法的最低平台和最快下降由公式预先指定。

> 影响第 6.5 节对收敛优势成因的解释。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-k3WJE02qjS) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C064+)

---

### C065

**ICLR · 2027 · 投稿 · 拒稿 · 疑似合成图表**

[GENO: Diversity-Preserving Green Optimization for Multi-Objective AI Service Orchestration](https://openreview.net/forum?id=DYddkBo6u2)

图 3 的 10 条曲线可用种子 42 重建，标称来自 30 次运行的基线标准差带为常数。

> 该图用于支持超三倍加速的说法，其中一个平台值还与表 2 的任务列不符。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-DYddkBo6u2) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C065+)

---

### C066

**ICLR · 2027 · 投稿 · 直接拒稿 · 疑似合成图表**

[Semantic Replay Has a Coordinate System: Claim-Level Evaluation for Delayed-Feedback RL](https://openreview.net/forum?id=MIGbmge2uJ)

附录图 4 的 1,500 个顶点可由种子 123 与预设曲线重建，WebShop 达到最终成绩九成的时间与表 11 不符。

> 需核对 RQ4 的样本效率结论和多次运行日志。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-MIGbmge2uJ) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C066+)

---

### C067

**ICLR · 2027 · 投稿 · 拒稿 · 疑似合成图表**

[MMSec-R1: Test-Time Scaling for Fake Image Reasoning](https://openreview.net/forum?id=AktlF0PRUP)

图 3 两种规模模型的六条回复长度曲线可用种子 2026 重建，其中一个阶段的下降幅度由公式直接指定。

> 影响对不同训练阶段如何缩短输出的解释。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-AktlF0PRUP) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C067+)

---

### C068

**ICLR · 2027 · 投稿 · 撤回 · 疑似合成图表**

[ASCT: Agentic Search Critical Training](https://openreview.net/forum?id=7LfPeP4cXE)

图 3、5 的 15 条曲线可由种子 7 至 9 重建，方差带宽度呈线性变化，后期反超也能由预设趋势产生。

> 论文将曲线交叉作为分阶段训练有效的证据。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-7LfPeP4cXE) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C068+)

---

### C069

**ICLR · 2027 · 投稿 · 拒稿 · 疑似合成图表**

[Multi-turn RL with Structural and Performance Aware Rewards for CUDA Kernel Generation](https://openreview.net/forum?id=lfFCdrDhP6)

图 2、3 可用同一段种子 42 的噪声重建，图 4 的 60 个损失值也能匹配，末段为等距数列。

> 需对照三次训练的原始记录验证收敛过程。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-lfFCdrDhP6) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C069+)

---

### C070

**ICLR · 2027 · 投稿 · 直接拒稿 · 疑似合成图表**

[Overcoming Skill Credit Blindness: Skill-Conditioned Policy Optimization for LLM Reasoning](https://openreview.net/forum?id=1N4J7tr6aB)

图 3 的八条曲线可由种子 908 与固定端点重建，两个子图中的同名技能指标呈现不同轨迹。

> 影响第 5.6 节关于技能库如何演化的论证。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-1N4J7tr6aB) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C070+)

---

### C071

**ICLR · 2027 · 投稿 · 直接拒稿 · 疑似合成图表**

[IG-Search: Step-Level Information Gain Rewards for Search-Augmented Reasoning](https://openreview.net/forum?id=6LAmMM4UIV)

图 3、9、11 共 13 条训练轨迹被复核，图 11 中有六个迭代点违反正文所称始终成立的信息增益排序。

> SRI 对比答辩修改版，指出图形未改。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-6LAmMM4UIV) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C071+)

---

### C072

**ICLR · 2027 · 投稿 · 撤回 · 疑似合成图表**

[Recovering Silenced Gradients: Noise-Robust Prompt Tuning for Vision-Language Models](https://openreview.net/forum?id=pep79Uc1B8)

图 1 的八条梯度贡献曲线可用种子 0 的随机数重建，按图注做平滑反而使拟合变差。

> 正文将其描述为 Caltech101 上的实测跟踪。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-pep79Uc1B8) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C072+)

---

### C073

**ICLR · 2027 · 投稿 · 拒稿 · 疑似合成图表**

[Learning with a Single Rollout via Pass@k Policy Optimization](https://openreview.net/forum?id=uZy3BzTx20)

图 1a 在原版和修订版各有一组不同的散点，两版均可由固定种子生成。原版散点的中位数还与表中所报不符。

> 影响难题对应的梯度噪声更低这一经验依据。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-uZy3BzTx20) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C073+)

---

### C074

**ICLR · 2027 · 投稿 · 撤回 · 疑似合成图表**

[Physio-DPO: Aligning Protein Language Models with Local Energy Gaps to Mitigate Structural Hallucinations](https://openreview.net/forum?id=5QXqEF9niI)

图 4 的 6,000 个点可由种子 42 的预设分布重建，包括仅在对照组出现的高置信度、高能量点簇。

> 影响实验问题 Q2 中两组结构异常的比较。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-5QXqEF9niI) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C074+)

---

### C075

**ICLR · 2027 · 投稿 · 撤回 · 疑似合成图表**

[Plausibility Is Not Quality: Observability-Aware Optical Evidence for Surveillance Image Assessment](https://openreview.net/forum?id=YKHB1yEnWz)

图 9 中标为人工评分和模型预测的 1,440 个散点可用随机数重建，重算的四个相关系数与正文吻合。

> 需核对真实评分原始记录，相关系数用于支撑论文的核心区分。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-YKHB1yEnWz) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C075+)

---

### C076

**ICLR · 2027 · 投稿 · 拒稿 · 疑似合成图表**

[Controlling Functional Drift in Replay-Free Continual Open-Vocabulary Segmentation](https://openreview.net/forum?id=Hoj8bAyczQ)

图 6 左侧 450 个点中有 449 个可由随机公式定位，所谓精确变化量可由预测量加噪声得到。

> 修订稿表 17 的均值也与图中数值对应。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-Hoj8bAyczQ) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C076+)

---

### C077

**ICLR · 2027 · 投稿 · 直接拒稿 · 疑似合成图表**

[BranchFence: Closing Recoverable Query-Planning Hazards under Fixed Native Exposure](https://openreview.net/forum?id=PIGKDEmNPQ)

图 2 的 113 个查询加速比可由随机序列拟合。按图重算，超过两倍加速的占 11.5%，图注报 24.8%。

> 图中易溢出查询的中位加速约 3.46 倍，摘要报 3.8 倍。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-PIGKDEmNPQ) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C077+)

---

### C078

**ICLR · 2027 · 投稿 · 拒稿 · 疑似合成图表**

[Beyond Modality Importance: Token Routing Attention for Multimodal LLM Quantization](https://openreview.net/forum?id=mJmUiHJyf9)

图 3 中 354 个词元的激活量和路由权重可用种子 7 重建，两者的相关性由生成公式直接引入。

> 第 4.4 节将其描述为一个具体多模态输入上的测量。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-mJmUiHJyf9) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C078+)

---

### C079

**ICLR · 2027 · 投稿 · 拒稿 · 疑似合成图表**

[GSPS: Global Style-guided Protection Synthesis for Ownership Verification and Leakage Tracing of Unlabeled Datasets in Semi-Supervised Learning](https://openreview.net/forum?id=yFskqfP4mX)

图 2 的八条子指标轨迹中有五条与固定随机序列匹配，这些子指标的均值又构成综合得分。

> 正文和答辩均使用该图说明搜索在 20 轮内收敛。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-yFskqfP4mX) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C079+)

---

### C080

**ICLR · 2027 · 投稿 · 撤回 · 疑似合成图表**

[OP-GRPO: Efficient Off-Policy GRPO for Flow-Matching Models](https://openreview.net/forum?id=w5JR2zPMQM)

图 3c 中第 498 至 1,500 步的 399 个顶点可由种子 7 重建，同一段轨迹也出现在图 6b。

> 作者声明用大模型编写绘图代码并核对过实验。需查对主要结论所依赖的后段训练日志。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-w5JR2zPMQM) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C080+)

---

### C081

**ICLR · 2027 · 投稿 · 拒稿 · 疑似合成图表**

[Economics-Informed and Coordination-Aware Multi-Agent RL for Multi-Government Economic Policy Design](https://openreview.net/forum?id=BcLTOzeLdx)

初稿图 3、4 中，标为五次运行平均值的九条曲线共 1,734 个点可用固定种子生成。

> 初稿有未完成章节。11 月 8 日修订已删去两图并更新实测结果，疑点限于初稿。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-BcLTOzeLdx) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C081+)

---

### C082

**ICLR · 2027 · 投稿 · 撤回 · 疑似合成图表**

[Task-Aligned Context Distillation: Set-Wise Selection with Structural and Geometric Priors](https://openreview.net/forum?id=50upNlZ0Z2)

附录图 3 的三条曲线及标准差带可由同一脚本生成，消融组更低的上限和更大的波动都由参数指定。

> 涉及稳定性解释，主结果表未在此项复核中被推翻。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-50upNlZ0Z2) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C082+)

---

### C083

**ICLR · 2027 · 投稿 · 直接拒稿 · 疑似合成图表**

[TempoRoute: Control-Relevance Routing over Temporal Skips and Recurrent Depth in World-Model Planning](https://openreview.net/forum?id=7hFGTe1Y1j)

附录图 5 的 620 个点可由脚本重建，概率峰值与接触时刻的对应关系在生成时就已确定。

> 该图支撑第 6 节的机制解释。SRI 明确限定范围，未涉及主实验表。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-7hFGTe1Y1j) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C083+)

---

### C084

**ICLR · 2027 · 投稿 · 拒稿 · 疑似合成图表**

[Breaking the Orchestration Monoculture: Training Generalizable LLM Agents via Multi-Orchestration Reinforcement Learning](https://openreview.net/forum?id=4kWaRylmcv)

图 6 两条训练轨迹可用同一底线加固定噪声生成，其中第 54 步的骤降由公式指定。

> 正文有示意性表述，附录却按具体训练过程解释骤降，需区分示意图与实测。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-4kWaRylmcv) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C084+)

---

### C085

**ICLR · 2027 · 投稿 · 拒稿 · 疑似合成图表**

[InfoAno: Information-Theoretic Face Anonymization](https://openreview.net/forum?id=tjPAfnz7Iv)

图 18a 的 1,000 个相似度点与两组预设分布的随机样本匹配，文中消融结论依赖两组差距。

> 修订稿仍保留该图，疑点限于所述模块的消融证据。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-tjPAfnz7Iv) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C085+)

---

### C086

**ICLR · 2027 · 投稿 · 直接拒稿 · 疑似合成图表**

[Epistemic Variance Reduction Against Hallucinations in VLM Reinforcement Learning](https://openreview.net/forum?id=yThP9SXO5W)

图 5b 的 400 个点可由随机数重建。图中两个算法的优势值离散程度排序与正文相反。

> 图 10 另有 117 个点与固定种子生成值匹配。未查明直接拒稿的原因。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-yThP9SXO5W) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C086+)

---

### C087

**ICLR · 2027 · 投稿 · 拒稿 · 跨稿曲线重合**

[ReL-WM: Grounding World Model in Progress-Aware Scene Graphs](https://openreview.net/forum?id=VzgEv5RS75)

两篇世界模型论文中，不同机器人任务和方法的成功率曲线横坐标逐点相同，纵坐标按 13/11 缩放后重合。

> 仅一条所提方法曲线匹配。SRI 提及共享日志混用或归一化分母不同的解释。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-VzgEv5RS75) · [关联原文 1](https://openreview.net/forum?id=Ov5aermY35) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C087+)

---

### C088

**ICLR · 2027 · 投稿 · 撤回 · 跨稿曲线重合**

[Taming Preconditioner Drift: Unlocking the Potential of Second-Order Optimizers for Federated Learning on Non-IID Data](https://openreview.net/forum?id=VkZkJ9Pw3Z)

FedPAC 图 3a 与 FedLore 图 1c 分别指向不同优化器。前者四条漂移曲线除以 44.9 后与后者高度吻合。

> 两稿均撤回。需排查误用同一日志或图例错配。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-VkZkJ9Pw3Z) · [关联原文 1](https://openreview.net/forum?id=ubuVHANoTB) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C088+)

---

### C089

**ICLR · 2027 · 投稿 · 拒稿 · 基线与排名**

[HaLA: Householder-adapted Linear Attention for Vision Transformers](https://openreview.net/forum?id=D7Pc87gHKB)

对照 RAVLT 发表值，40 项有 25 项更低、15 项一致，12 项比较由持平或落后变为 HaLA 领先。

> 计算量也有差异，可能来自重新测量。SRI 未找到解释差值的重测说明。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-D7Pc87gHKB) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C089+)

---

### C090

**ICLR · 2027 · 投稿 · 撤回 · 基线与排名**

[SAPO: Skill-Augmented Policy Optimization](https://openreview.net/forum?id=JCbLToErpJ)

表 2 七项的算术均值为 44.7，表列 47.8。表 1 中 D2Skill 的 WebShop 数值与该基线的消融版本对应。

> 若按原基线完整版本比较，WebShop 的领先关系逆转。需核对实际采用的配置。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-JCbLToErpJ) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C090+)

---

### C091

**ICLR · 2027 · 投稿 · 拒稿 · 结果固定偏移**

[When Privacy Hurts Mergeability: Geometry-Aware Model Merging under Differential Privacy](https://openreview.net/forum?id=NUkP7guv48)

附表 12 中带隐私约束的一个基线，在八项任务及平均值上均比另一篇使用不同模型的无约束结果恰少 20.0。

> 作者答辩提到用未舍入数值计算均值。仍需核对逐任务的独立训练记录。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-NUkP7guv48) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C091+)

---

### C092

**ICLR · 2027 · 投稿 · 直接拒稿 · 跨稿结果重合**

[MuLoRA: Spectrally Balanced Low-Rank Adaptation for Continual Learning](https://openreview.net/forum?id=nu3KHzX29K)

两文报告不同优化器与模块，表 3 两行消融的八项却全部相同。另一对消融的七项均值有别而八项标准差均相同。

> 共同基线不计为独立疑点，需查明两种模块是否使用同一对照。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-nu3KHzX29K) · [关联原文 1](https://openreview.net/forum?id=UVfHhKCfjj) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C092+)

---

### C093

**ICLR · 2027 · 投稿 · 拒稿 · 跨稿结果重合**

[Matryoshka Continual Learning: Nested Representations for Continual Learning](https://openreview.net/forum?id=fpY4neF0kD)

两稿表 1 的 246 项中有 216 项相同，触觉任务的部分指标相差固定的 3 或 4 个点。

> 改动方向降低了 MCL 的分数，其他两个数据集也存在差异。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-fpY4neF0kD) · [关联原文 1](https://openreview.net/forum?id=ye0ymxxEE0) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C093+)

---

### C094

**ICLR · 2027 · 投稿 · 直接拒稿 · 跨稿结果重合**

[Learning What to Trust: Reliability-Conditioned Masked Modeling for Physiological Time Series](https://openreview.net/forum?id=u5PBzl1YZJ)

QRAFT 与 RAMP 的主结果和多项消融数值重合，两张频谱图中十幅嵌入图片的文件内容相同。

> 共享对照可以解释部分相同数值。需核实不同方法名下的消融和图注。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-u5PBzl1YZJ) · [关联原文 1](https://openreview.net/forum?id=iPvVOfpJOk) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C094+)

---

### C095

**ICLR · 2027 · 投稿 · 拒稿 · 投稿重叠**

[Risk Concealment Across Modalities: Structural Obfuscation Attacks on Multimodal LLMs in Finance](https://openreview.net/forum?id=3pQM2t3RJi)

两稿中多处实测数值和段落重合，一稿中的无反馈消融在另一稿标作完整配置。

> 应对照原始配置和两个版本的表格，确认实验条件是否相同。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-3pQM2t3RJi) · [关联原文 1](https://openreview.net/forum?id=ncAvxPhboH) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C095+)

---

### C096

**ICLR · 2027 · 投稿 · 拒稿 · 投稿重叠**

[Beyond ASR: Evaluating Safety Alignment of Multimodal Large Language Models Across Modalities and Low-Resource Languages](https://openreview.net/forum?id=4fEnZd9kF4)

四篇多语种模型安全评测有重叠。其中两稿的九组表格共 187 个值中有 185 个一致，指标被重新命名。

> 合为一组。需区分共享评测数据与各篇独立贡献。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-4fEnZd9kF4) · [关联原文 1](https://openreview.net/forum?id=ybivpoFgL7) · [关联原文 2](https://openreview.net/forum?id=otilssOJMr) · [关联原文 3](https://openreview.net/forum?id=ZR4b5ajTQC) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C096+)

---

### C097

**ICLR · 2027 · 投稿 · 撤回 · 投稿重叠**

[Higher-order Inter-task Interference Modeling for Flexible Model Merging](https://openreview.net/forum?id=ZJyRsnodEd)

两篇模型合并论文的 78 个基线值相同，其中一稿的四个方法得分在另一稿成为第一阶段结果。

> 后者增加了第二阶段。问题集中于共同方法和实验范围的披露。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-ZJyRsnodEd) · [关联原文 1](https://openreview.net/forum?id=DP2OQ5uGGq) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C097+)

---

### C098

**ICLR · 2027 · 投稿 · 撤回 · 投稿重叠**

[RAFA: Reward-Aligned Flow Tuning for Antibody and Nanobody Design](https://openreview.net/forum?id=aRCnhTjvwp)

三篇投稿共享预训练模型，不同消融名称下的八项结果完全一致，且各自归因于不同组件。

> 作者向 SRI 道歉并撤回三篇投稿。共用底座本身合理，需辨明消融条件。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-aRCnhTjvwp) · [回应或更正](https://x.com/lidongting2022/status/2133465576693715019) · [关联原文 1](https://openreview.net/forum?id=A2g2PMJBk1) · [关联原文 2](https://openreview.net/forum?id=Ts4GQeHYvY) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C098+)

---

### C099

**ICLR · 2027 · 投稿 · 直接拒稿 · 投稿重叠**

[Knowing Without Saying: Code Models Represent the Bottleneck and Do Not Report It](https://openreview.net/forum?id=YkOvTOQ2l8)

两篇投稿均分析 1,200 个请求处理程序，表 2、4、5、6 的数值完全一致，附图 3 的 612 个顶点重合。

> 一稿增加模型实验。需核对两稿的独立贡献和相互披露。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-YkOvTOQ2l8) · [关联原文 1](https://openreview.net/forum?id=RwYMqkNeCg) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C099+)

---

### C100

**ICLR · 2027 · 投稿 · 拒稿 · 投稿重叠**

[Bounded Domains for Symplectic Groups and Applications to Representation Learning](https://openreview.net/forum?id=aqsOlxs5FH)

两稿在第 5.2 节都将同一图卷积网络列为贡献，理论推导也有大段重合，未互引。

> 两者处理的空间不同，各有独立任务。SRI 未指称数值被改动。

[ETH Zürich SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-aqsOlxs5FH) · [关联原文 1](https://openreview.net/forum?id=MA5s0xrkQr) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C100+)

---
