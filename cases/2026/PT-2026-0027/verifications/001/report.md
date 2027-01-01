# Time-LLM Fig.8 and TimeMixer Fig.18

PaperTrail · AI-assisted · [公开线索与论文](../../evidence/sources.yaml) · [此前记录的结果摘要](results.csv)

对两篇论文只取未来 18 个点，比较相同位置的预测与交换位置的对照。

在本目录运行 [verify.py](verify.py)。它调用[共用提取脚本](../../../../../checks/iclr_figures.py)，从会议论文集下载对应 PDF 并核对摘要，不执行论文代码。

~~~sh
uv run --with numpy==2.6.0 --with pymupdf==2.3 verify.py
~~~

CSV 沿用[早期复算记录](../../../../../checks/README.md)的近似值或下界，脚本打印细项和对照。相关性只用于描述曲线，不能推断作者意图。两篇为同一对照事件。共同基线 TimesNet 和 Autoformer 的预测也重合。无法由此判断复用方向、原因或总体误差。
