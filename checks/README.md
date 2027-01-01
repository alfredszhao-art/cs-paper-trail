# 复算与原始来源

## 直接从 ICLR 论文 PDF 提取曲线

线索来自 [ETH Zürich SRI](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities) 的[检索表](https://www.sri.inf.ethz.ch/assets/blog/iclr2027-irregularities/iclr2027-submissions.json)。在仓库根目录运行 [iclr_figures.py](iclr_figures.py)，脚本从会议论文集下载五篇 PDF，核对 SHA-256，读取指定页中的矢量折线。下载缓存可选，不执行论文代码。

```sh
uv run --with numpy==2.6.0 --with pymupdf==2.3 checks/iclr_figures.py --cache .cache/pdf
```

| 事件 | 对照 | 复算结果 |
| --- | --- | --- |
| [C027](../cases/2026/PT-2026-0027/) | Time-LLM 图 8 与 TimeMixer 图 18 | 排除 36 步输入，只比较后 18 步。两组标为不同模型的预测曲线相关系数均超过 0.999999，交换两组顺序后约 0.802。 |
| [C028](../cases/2026/PT-2026-0028/) | NeurELA 图 4 的六条曲线 | 种子 42 的六段序列与图中波动的相关系数最低约 0.9941。 |
| [C029](../cases/2026/PT-2026-0029/) | SEM 图 38 的两条曲线 | 种子 0 的对应相关系数均超过 0.9999。 |
| [C030](../cases/2026/PT-2026-0030/) | SAIB 图 5 的两条曲线 | 种子 42 的对应相关系数约 0.974 和 0.980。 |

C027 只比较走势。相关系数为 1 也允许线性平移和缩放，无法判断由谁先绘制。后三项计算图上纵坐标与对应随机序列的二阶差分，再逐条计算 Pearson 相关系数，以减弱平滑趋势的影响。生成器、种子和位置经过探索性搜索，脚本也打印相邻种子的结果供对照。该比较没有估计多次搜索后的显著性，不能替代原始实验日志或确定作者意图。

## 核对撤稿记录

先在根目录运行 `python scripts/build.py`。从 [Crossref 的 Retraction Watch 仓库](https://gitlab.com/crossref/retraction-watch-data) 下载指定快照后，运行 [retractions.py](retractions.py)。脚本检查文件摘要、编号、题名、原始 DOI 与处理类型，再打印撤稿 DOI 及原因分类，供逐条对照 [C001 至 C008](https://alfredszhao-art.github.io/cs-paper-trail/cases/decisions.html)。

```sh
mkdir -p .cache
curl --fail --location https://gitlab.com/crossref/retraction-watch-data/-/raw/90b37afe6261ff32ef8d9b50558f9e6260f418f4/retraction_watch.csv --output .cache/retraction_watch.csv
python3 checks/retractions.py .cache/retraction_watch.csv
```

撤稿记录是数据库元数据，判断调查是否认定不端还需读通知正文。
