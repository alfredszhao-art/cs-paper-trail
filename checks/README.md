# 复算与原始来源

## 让下一位接着查

[SHINE #12](L-5cecc1b82ab3/0012/) 提供逐题索引和两种复算方法。可[下载 ZIP](https://alfredszhao-art.github.io/cs-paper-trail/checks/L-5cecc1b82ab3/0012.zip)解压后在该目录执行 `python3 replay.py` 离线重计。核对原始数据需要另行下载约 650 MB，步骤见目录里的 README。

[FLAME #14](L-0e3913571184/0014/) 提供表 2 的 28 项分数、8 个均值及四版复算脚本。[下载 ZIP](https://alfredszhao-art.github.io/cs-paper-trail/checks/L-0e3913571184/0014.zip) 后解压，在该目录运行 `uv run replay.py --download`，首次需下载约 18 MB。

一般复核把输入版本、步骤、预期、实际、反证、局限及下一步写进[报告](../AGENT_GUIDE.md)就够了。已有公开代码也可直接给出固定版本链接。若需要随库保留脚本或逐项结果，使用 `checks/<论文编号>/<复核 Issue 号，至少四位>/`。每次贡献只增加自己的目录，引用前人的报告和可确认的署名，不修改前人的材料。已有 PT 档案的正式复核仍按[贡献流程](../CONTRIBUTING.md)归档。

- 放一份 `README.md` 说明要验证什么、原始报告与论文位置、如何重算、需要多少资源、对照结果和下一项待查问题。标明机器辅助和未核实的范围。
- `bundle.txt` 每行列出一个本目录内允许公开打包的文件名，包含 `README.md`。可包含文本、Markdown、CSV、JSON、Python、JavaScript 或 R 脚本。构建只读取清单中的文件，不执行其中的程序。请先审阅再本地运行。
- **提交到 Git 的所有文件都会公开**，清单只控制 ZIP 内容。原始下载、缓存、私密日志、凭据、论文副本和不允许再分发的数据留在仓库之外或被忽略的 `.cache/` 目录。不要提交 ZIP 本身。
- 合入后，静态站点会把资料与对应论文和报告关联。首次复核不需要准备附件或提交代码。

## ETH 已标记的八篇 ICLR 论文

[逐篇复核](https://alfredszhao-art.github.io/cs-paper-trail/checks/iclr-rng/)列出 ETH 的原始定位、PaperTrail 的复算结果、对照和作者更正。[逐点查看](https://alfredszhao-art.github.io/cs-paper-trail/checks/iclr-rng/points.html)可比较三个例子的原始读数与换种子对照。[下载同一组复算脚本和结果](https://alfredszhao-art.github.io/cs-paper-trail/checks/iclr-rng.zip)，解压后运行 `uv run replay.py --download`。首次需要约 49 MB 的公开输入。只核查图中数字，未重跑训练。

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
