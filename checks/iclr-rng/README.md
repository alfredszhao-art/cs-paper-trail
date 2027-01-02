# 八篇 ICLR 论文的实验图表复核

2027 年 1 月 2 日发布 · PaperTrail 整理与复算（AI 辅助） · [ETH Zürich SRI 原报告](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities) · [检索数据](https://www.sri.inf.ethz.ch/assets/blog/iclr2027-irregularities/iclr2027-submissions.json)

**8 篇均来自 ETH 的既有标记。** ETH 把它们列入随机数生成曲线一类。前五篇标到页，后三篇标到图表并附作者后续。八篇在检索表里均无逐案正文链接。下文的公式、逐点计数和对照由 PaperTrail 复算。

CO₂、DEPO、AgentMath 的部分图上读数可以逐点重建。SRFT 和分层图像编码只匹配到局部波动。TokenCast、STEPS 和 Skill-α 已有修订或风险提示，应结合新版本判断。**这些核对没有验证主表分数，也不能判断作者意图。**

[逐点查看并换种子](https://alfredszhao-art.github.io/cs-paper-trail/checks/iclr-rng/points.html) · [方法、容差和反证](methods.md) · [下载复算包](https://alfredszhao-art.github.io/cs-paper-trail/checks/iclr-rng.zip) · [脚本与数据表](https://github.com/alfredszhao-art/cs-paper-trail/tree/main/checks/iclr-rng)

| 论文与复核 | ETH 原标记 | PaperTrail 核对范围 |
|---|---|---|
| [CO₂](#co2) | [2024 #2582](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&case=L-cb07ae600995) · 第 7、16 页 | 图 2 的 ViT 准确率差值 |
| [DEPO](#depo) | [2026 #1876](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&case=L-5951f6511110) · 第 7 页 | 图 3a–c 的折线和阴影 |
| [AgentMath](#agentmath) | [2026 #18148](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&case=L-1ae51c8e6286) · 第 9 页 | 图 3c、3f 的截断率 |
| [SRFT](#srft) | [2026 #1626](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&case=L-46713ee7ca1c) · 第 6、18 页 | 图 A2 的奖励曲线 |
| [分层图像编码](#spectral) | [2026 #10905](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&case=L-658595540c0e) · 第 8 页 | 图 8b 的两条失真曲线 |
| [TokenCast](#tokencast) | [2027 #22873](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&case=L-528a17644c35) · 第 9 页图 5b、5f，附修订说明 | 旧版图 5 的散点与修订 |
| [STEPS](#steps) | [2027 #1539](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&case=L-c24625c7b516) · 第 7 页图 4、表 2，附重跑数据 | 图 4d 的合成补点与重跑 |
| [Skill-α](#skill-α) | [2027 #1431](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&case=L-9d61662e53e0) · 第 8 页图 2(a)，附勘误 | 图 2a 的勘误和更正数据 |

检索表沿用 ETH 的稿本、编号和录用记录。前五篇读取 ICLR 正式论文集，后三篇核对有版本号的 arXiv 公开稿，页码可能不同。点击表中编号可查看原始线索和后续来源。

## CO2

[CO2: Efficient Distributed Training with Full Communication-Computation Overlap](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&case=L-cb07ae600995) · ETH 检索表 #2582 · 第 7、16 页

ICLR 2024 · [论文图 2、表 1](https://proceedings.iclr.cc/paper_files/paper/2024/file/a98846e9d9cc01cfb87eb694d946ce6b-Paper-Conference.pdf#page=7) · [正文对比较的解释](https://proceedings.iclr.cc/paper_files/paper/2024/file/a98846e9d9cc01cfb87eb694d946ce6b-Paper-Conference.pdf#page=8) · [附录图 5](https://proceedings.iclr.cc/paper_files/paper/2024/file/a98846e9d9cc01cfb87eb694d946ce6b-Paper-Conference.pdf#page=16)

论文用图 2 支持 CO₂ 在 ViT 和 VVT 上持续优于 SlowMo 等方法。把 ViT 图中同一轮的两条线相减，**264 个能在原图找到成对顶点的位置，262 个与下面的公式吻合**。仅最开始的两个位置例外。

    CO₂ 准确率 − SlowMo 准确率（百分点）
    = 0.70 + 0.60 × U₃(t) − 0.30 × U₂(t)

U₃ 和 U₂ 分别是 Python random.Random(3) 和 random.Random(2) 连续调用 random() 的输出，t 从 0 开始。每个值都在 0 到 1 之间，因此公式本身就保证领先至少 0.40 个百分点。换掉种子 3、改用 4，其余参数不动，吻合数变为 0。直接读原始 PDF 指令，262 个匹配点的最大误差小于 0.00000032 个百分点。

在 ViT、VVT 上分别检查三种方法相对 AdamW 的差值，涵盖验证准确率和训练损失共 12 组。横轴 5 到 299 之间可以直接配对的 2,918 个差值全部能重建。更早的点也保留在结果里。VVT 上 CO₂ 与 SlowMo 的公式不同，后段 272 个可比位置有 26 个是 CO₂ 更低。

表 1 中与这两幅图对应的八个均值，七个和曲线最后一个点四舍五入到两位小数后相同。唯一例外是 ViT 的 CO₂，表中为 80.95，图上约 80.75。主图和放大图的终点一致。论文说每个实验用了五个不同种子。可能先有真实汇总分数，再据此制作曲线。现有材料无法确定生成顺序，也无法核实五次训练的均值和波动。**仅凭这条轨迹无法验证真实训练中的逐轮领先。**

[全部对照](co2.csv) · [表 1 对照](co2_table1.csv) · [作者项目](https://github.com/OpenNLPLab/CO2/tree/57b1471cb2ccea75f91f77f94cd14d0718a5243e) · [换种子对照](https://alfredszhao-art.github.io/cs-paper-trail/checks/iclr-rng/points.html#co2)

## DEPO

[Towards High Data Efficiency in Reinforcement Learning with Verifiable Reward](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&case=L-5951f6511110) · ETH 检索表 #1876 · 第 7 页

ICLR 2026 · [图 3](https://proceedings.iclr.cc/paper_files/paper/2026/file/374050dc3f211267bd6bf0ea24eae184-Paper-Conference.pdf#page=7) · [第 4.2 节](https://proceedings.iclr.cc/paper_files/paper/2026/file/374050dc3f211267bd6bf0ea24eae184-Paper-Conference.pdf#page=8) · [arXiv v1](https://arxiv.org/pdf/2509.01321v1#page=8)

论文用图 3a–c 说明，DEPO 选出的样本熵更高、奖励增长更快、回复更长。把阴影上下沿取中点，能得到只有少数转折点的分段直线。每种方法的三个指标重复使用同一列 NumPy 随机数。根据这些趋势、分段振幅和五步平均，可以在不读训练日志的情况下得到以下结果。

| 指标 | 图中可读折线顶点 | 吻合数 | 吻合的阴影边界值 |
|---|---:|---:|---:|
| 熵 | 1,768 | 1,768 | 4,000 |
| 奖励 | 1,767 | 1,767 | 4,000 |
| 回复长度 | 1,785 | 1,785 | 4,000 |
| 合计 | 5,320 | 5,320 | 12,000 |

核对的是 PDF 实际保留的顶点。绘图时省略的 680 个折线顶点没有作为观测值计数。保留趋势和振幅，换用另外 999 个种子，任何单条折线最多只有 2 个位置命中。论文集版和 arXiv 版显示同一结果。

图中的逐步波动和阴影可以由确定的绘图规则完整解释。即使趋势取自真实实验，也无法据图还原实验中的实际波动，或证明样本选择机制的逐步表现。图注没有定义阴影的统计含义。本次结果没有检验图 3d 的采样数量、表 2 的测试成绩或训练耗时。

[误差与换种子对照](dataeff.csv) · [作者代码](https://github.com/RUCAIBox/DEPO/tree/d5f172ff3f15b65f7e1cd3beaadc1dc11b4a72e9) · [换种子对照](https://alfredszhao-art.github.io/cs-paper-trail/checks/iclr-rng/points.html#depo)

## AgentMath

[AgentMath: Empowering Mathematical Reasoning for Large Language Models via Tool-Augmented Agent](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&case=L-1ae51c8e6286) · ETH 检索表 #18148 · 第 9 页

ICLR 2026 · [图 3 和第 3.5 节](https://proceedings.iclr.cc/paper_files/paper/2026/file/5c38f580f7040711b2ccf773e137b539-Paper-Conference.pdf#page=9) · [arXiv v3](https://arxiv.org/pdf/2512.20745v3#page=9)

作者说，回答长度或工具调用的截断率超过 10% 时，会自动提高对应上限。图 3c 有 230/375 个点、图 3f 有 311/379 个点可由种子 42 和三段线性趋势重建。**合计 541/754 个点**，其余 213 个点保留为未匹配。两张图各自重置随机数生成器，所用分布不同。

论文所称的两次工具限额提升发生在第 140 和 320 步。图 3f 在这两步分别约为 11.79611% 和 11.36858%，两者都能在读图容差内重建。全图 48 个明显超过 10% 的工具截断率中，有 39 个命中。长度上限变更的第 120、280 步没有命中。

图中记录不足以证明限额调整是由这些实测信号触发的。要确认真实运行情况，需要逐步截断计数、分母、触发窗口和调整日志。论文讨论的合成训练样本是另一件事。这组检查不能判断 AIME 等测试成绩。

[汇总](agentmath.csv) · [换种子对照](https://alfredszhao-art.github.io/cs-paper-trail/checks/iclr-rng/points.html#agentmath)

## SRFT

[SRFT: A Single-Stage Method with Supervised and Reinforcement Fine-Tuning for Reasoning](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&case=L-46713ee7ca1c) · ETH 检索表 #1626 · 第 6、18 页

[论文集图 A2](https://proceedings.iclr.cc/paper_files/paper/2026/file/a79699db176ed0efc04a9da171e52112-Paper-Conference.pdf#page=18) 用奖励曲线讨论顺序训练过早收敛。第 5–236 步的 224 个可读值全部落在相同的离散网格上。第 237 步起的 252 个值都偏离该网格。另两条奖励线的后段仍都落在网格上。

顺序训练基线末段 85 个二阶差分与经五步平均的种子 42 序列相关系数为 0.994。只核对到波动成分，未重建完整趋势。ETH 也标了第 6 页，本次在[正文图 5](https://proceedings.iclr.cc/paper_files/paper/2026/file/a79699db176ed0efc04a9da171e52112-Paper-Conference.pdf#page=6) 未得到可靠匹配。[分段和对照](srft.csv)

## Spectral

[Taming Hierarchical Image Coding Optimization: A Spectral Regularization Perspective](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&case=L-658595540c0e) · ETH 检索表 #10905 · 第 8 页

[论文集图 8b](https://proceedings.iclr.cc/paper_files/paper/2026/file/e5c558991e2b7ba5ed0bf0a5ba74626c-Paper-Conference.pdf#page=8) 中，朴素训练在第三、四尺度上的失真曲线末段，分别有 57 和 54 个有效二阶差分。它们与种子 42 的两段滤波序列相关系数为 0.864 和 0.880。固定参数换用其他 999 个种子，最高绝对相关系数分别为 0.467 和 0.541。

第 4.3 节用这些波动说明深层训练不稳定。作者提到固定种子，未找到逐步记录来解释具体对应。相关性不足以确定数值来源。图 7 没得到同类匹配，无法据此否定 2.3 倍加速。[分段和对照](spectral.csv)

## TokenCast

[TokenCast: Forecasting Token Consumption During LLM Agent Execution](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&case=L-528a17644c35) · ETH 检索表 #22873 · 第 9 页图 5b、5f，附修订说明

[v2 图 5](https://arxiv.org/pdf/2609.35760v2#page=10) 中，ETH 点名的 5b 与 5f 分别有 950 和 1,050 个横坐标。两组数都能由种子 2026 的连续 NumPy 随机流重建。此前复算还覆盖同一图的其他六个散点面板，合计吻合 8,100/8,100 个横坐标。

在各面板后半段共 4,050 个点上，加入对应随机数后，纵坐标预测的平方误差比仅用横坐标减少了 97.93% 至接近 100%。纵坐标没有逐点精确复原。这样的散点不足以说明真实样本的特征贡献分布。[v3 删除了散点](https://arxiv.org/pdf/2609.35760v3#page=10)。[作者团队于 2026 年 12 月 23 日发布警告](https://github.com/DEFENSE-SEU/TokenCast/blob/6e6e3dbbc0d1ad7abffc189fb66b5e52970b135e/README.md#L1-L10)，建议审计结束并发布声明前暂勿使用代码或依赖结果。该声明没有具体说明散点如何生成。[数据](tokencast.csv)

## STEPS

[STEPS: Selective On-Policy Self-Distillation for Reasoning](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&case=L-c24625c7b516) · ETH 检索表 #1539 · 第 7 页图 4、表 2，附重跑数据

[v2 图 4d](https://arxiv.org/pdf/2605.10194v2#page=8) 的四条 1.7B 奖励曲线在第 232–300 步都能对应到种子 11，二阶差分相关系数为 0.939–0.947。[v3 更正](https://arxiv.org/pdf/2605.10194v3#page=8) 和 [附录 E.4](https://arxiv.org/pdf/2605.10194v3#page=27) 说明旧日志不全，绘图时填入了未标注的合成点。作者称合成点只用于画图，原始日志现已无法访问。

PaperTrail 核对了[公开重跑数据](https://github.com/wyy-1112/STEPS-reruns/tree/ae7ac2d3facfa4f556266efa1a3edaaecfd24354)。新版 1.7B 的两个 STEPS 版本在第 40 步后的 52 个验证时点上的数值均高于 GRPO、RLSD。8B 的 FKL 在 42 个时点中有 33 个高于 GRPO。重跑支持部分趋势，但更换了 1.7B 标注模型，且反复使用同一批验证题。原主表的 2.76 个百分点提升仍未独立验证。[旧图](steps_rng.csv) · [重跑](steps_reruns.csv)

## Skill-α

[Progressive Agent Skill Generation via Reinforcement Learning](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&case=L-9d61662e53e0) · ETH 检索表 #1431 · 第 8 页图 2(a)，附勘误

[v3 图 2a](https://arxiv.org/pdf/2608.01678v3#page=8) 三条消融曲线分别对应种子 11、12、13。在后段加入对应随机流后，对曲线逐步变化的预测误差平方和减少 96.88%–98.06%。[作者勘误](https://arxiv.org/abs/2608.01678v5) 称文件标注不清导致用错数据，未交代旧数据如何产生。

用[作者公开的 CSV](https://github.com/ejhshen/skill-alpha/blob/82a283045870b355172eacfa229f75b758ebf6e9/assets/ablation_reward_dynamics.csv) 做 20 步移动平均，可以复原 [v5 图 2a](https://arxiv.org/pdf/2608.01678v5#page=9) 四条线的全部 1,024 个点。最后 64 步的原始平均奖励，完整模型为 0.190，最好的消融为 0.152。新数据仍支持这一排序。v5 也删去了早期版本的多种子结果，不能把一个公开序列当成多次重复的证明。[数据](progressive.csv)

## 复算范围

这些结果来自对公开图的事后拟合。分段、变换和种子均经过选择。换种子只检验指定对照，无法给出误报率或造假概率。不同解析器读取同一 PDF，不能替代独立训练。

可能先有真实汇总值，随后用模拟曲线作展示。现有材料无法确定生成顺序。确认原始实验需要逐步日志、作图脚本与汇总记录。部分 OpenReview 讨论受访问限制，无法由此判断作者是否回应。

## 复算步骤

下载[复算包](https://alfredszhao-art.github.io/cs-paper-trail/checks/iclr-rng.zip)并解压，在该目录审阅脚本后运行下列命令。需要 uv、Python 3.13 和 CPU。首次约下载 49 MB 的论文和作者公开数据，另需安装固定版本依赖。脚本按 [输入清单](sources.json) 逐项核对 SHA-256，不运行作者代码。

    uv run replay.py --download

复算结果在 `.cache/results/`，包括三篇的逐点 CSV、对照读数与汇总。包内的同名汇总表供比对。输入和依赖缓存齐备后可用 `uv run --offline replay.py`。加 `--candidates` 可重放原复核中的候选选择。各指标容差和未命中点的处理见[方法与限制](methods.md)。
