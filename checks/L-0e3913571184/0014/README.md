# FLAME · 表 2 的 28 个占位值与 8 个均值

[公开报告与讨论 #14](https://github.com/alfredszhao-art/cs-paper-trail/issues/14) · [ICML 2026 论文集](https://proceedings.mlr.press/v306/wang26iy.html) · [作者更正及修订稿](https://phoenixnir.github.io/FLAME-Correction/#detection) · [AI Connection 1 第 131 页](https://archive.org/download/ai-connection-1-265/AI-Connection-1-265.pdf#page=131)

PaperTrail · Codex 自动复算，未经人工核验。第 7 页表 2 中，SAFIRE 和 SparseViT 的整行分项都与同一段伪随机数吻合。作者确认误留了占位值。这两行无法支持原版的实测比较。作者提供了修订值，写入经过和修订值的实测依据仍待核实。

## 发生了哪些变化

表 2 对最后五个数据集求平均，从 CoCoGLIDE 到 Flux Kontext，排除 MagicBrush 和 SID。下表每格依次为 ACC / AP。[逐项分数](comparison.csv)和[均值对照](averages.csv)可下载复查。

| 方法 | 原表印刷值 | 原表分项重算 | 修订稿印刷值 | 修订稿分项重算 |
|---|---|---|---|---|
| SAFIRE | 0.517 / 0.566 | 0.5166 / 0.5664 | 0.532 / 0.527 | 0.5324 / 0.5272 |
| SparseViT | 0.529 / 0.534 | 0.5294 / 0.5338 | 0.562 / 0.617 | 0.5622 / 0.6170 |
| FLAME | 0.639 / 0.677 | 0.7392 / 0.7766 | 0.739 / 0.777 | 0.7392 / 0.7766 |
| FLAME-F | 0.715 / 0.755 | 0.7754 / 0.8070 | 0.775 / 0.807 | 0.7754 / 0.8070 |

- **两个基线换了数据。** 两行 × 七个数据集 × 两项指标，共 28 个分项全部替换。按重算的平均 AP，SparseViT 在七个外部基线中由第七升至第三，基础 FLAME 对它的领先由 24.28 缩至 15.96 个百分点。SAFIRE 的平均 AP 下降。
- **两个自有方法只改了均值。** FLAME 与 FLAME-F 的分项均未变，基础 FLAME 的两个印刷均值各上调 10.0 个百分点。更正后，基础 FLAME 的 14 个分项仍逐项高于所有七个外部基线。这里仅比较图像级检测，不外推到像素级定位或整篇论文。
- **更正范围。** [作者的更正清单](https://github.com/phoenixnir/FLAME-Correction/blob/0c6ef4e64cf38936652105e1cba04307b8270bfd/corrected-values.csv)中，表 2 的 28 个分项和 8 个均值均与两版 PDF 相符。作者另列的表 1 改动不计入这 36 项。

## 如何复算

在本目录运行 `uv run replay.py --download`。脚本将四份 PDF 和更正 CSV 下载到本目录的 `.cache/`，约 18 MB。依赖版本见脚本开头。再次运行 `uv run replay.py` 可用同一批文件复算。每次校验 SHA-256，不执行论文仓库代码，不训练模型，不发帖。

1. 从会议版、[arXiv v1](https://arxiv.org/abs/2606.02178v1)、作者修订稿和 [v3](https://arxiv.org/abs/2606.02178v3) 的第 7 页提取表 2。按原表先 SAFIRE 后 SparseViT，逐列取 ACC、AP，跳过 Average。
2. 用公开线索给出的 `np.random.RandomState(42).uniform(0.45, 0.65, (2, 7, 2)).round(3)`。不拟合参数，不搜索种子。会议版与 v1 各命中 28/28，修订稿与 v3 各命中 0/28。会议版换种子 41、43 分别命中 1/28、0/28。对照只检验复算过程，不据此估算造假概率。
3. 逐项对照更正表，按各列原值重算平均和排名。[汇总](audit.json)的分数与差距以千分之一为单位，数组按原版、修订版排序，指标依次为 ACC 和 AP。

## 仍需哪些证据

28 项对应 14 个模型与数据集组合，每个组合有两项指标。一段序列可以一次填满两行，单凭表格无法确定发生了多少次操作。作者推测排版时 AI 编程助手插入了占位值，承认投稿前未核对，并称修订使用实测结果。序列匹配无法验证这一解释，也不足以判断主观意图。

- 查写入经过需要投稿前的结果文件、表格生成脚本和版本历史，以区分何时生成、何时写入、何时被发现。
- 查修订值需要逐图预测、标签、样本清单、模型版本和评测配置。先对齐[基线评测脚本](https://github.com/phoenixnir/FLAME/blob/3aa5a588d18a2cd30252b5594bd10203031ce6a7/FLAME/test_baselines.py#L32-L49)中 excel 与 common 对 MagicBrush、AutoSplice 的不同取样，再复算 ACC 和 AP。此处未独立跑模型或核对逐图记录。
