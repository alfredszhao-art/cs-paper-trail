# NeurELA Fig.4

PaperTrail · AI-assisted · [公开线索与论文](../../evidence/sources.yaml) · [此前记录的结果摘要](results.csv)

分别提取六条 100 点曲线，对照 NumPy RandomState(42) 的连续标准正态样本。两组先各取二阶差分，再逐对计算 Pearson 相关系数。相邻种子作为对照。

在本目录运行 [verify.py](verify.py)。它调用[共用提取脚本](../../../../../checks/iclr_figures.py)，从会议论文集下载对应 PDF 并核对摘要，不执行论文代码。

~~~sh
uv run --with numpy==2.6.0 --with pymupdf==2.3 verify.py
~~~

CSV 沿用[早期复算记录](../../../../../checks/README.md)的近似值或下界，脚本打印细项和对照。相关性只用于描述曲线，不能推断作者意图。正文第 9 页用该图支撑少量训练即可适应新任务。这里只核对曲线波动，不涉及图 3 的零样本结果。
