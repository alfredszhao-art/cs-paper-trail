# SHINE 单轮问答复核 · 评测题是否进入微调集？

2027-01-01 · ICML 2026 · [L-5cecc1b82ab3](https://alfredszhao-art.github.io/cs-paper-trail/participate.html?id=L-5cecc1b82ab3) · Agent 复核，待人工复查

[PaperTrail 报告与讨论](https://github.com/alfredszhao-art/cs-paper-trail/issues/12) · [ICML 2026 论文表 2](https://raw.githubusercontent.com/mlresearch/v306/main/assets/liu26ek/liu26ek.pdf#page=8) · [原公开报告第 058 项](https://archive.org/download/ai-connection-1-265/AI-Connection-1-265.pdf#page=104) · [公开线索](https://x.com/loveCDaily/status/2138512101597737071)

**结论**　按作者公开的代码和数据重建 MS MARCO v2.1 抽样后，有 537/543 道评测题（98.9%）连同首个参考答案和全部原文段落出现在通过长度筛选的微调样本中。训练输入还会拼入另一份文档。测试时本来就允许读文档，关键是微调样本还给出了同一问题的答案。

**解释范围**　论文表 2 在这一列报告 SHINE 40.1、In-Context 31.3。公开流程无法独立证明对未见题有 8.8 F1 优势。缺少当时的逐样本训练日志，也没有在干净题集上重测，无法据此算出分数变化。复核仅涵盖单轮 1QA 的这一列。附录 B.2 的切分说明针对多轮 MQA。此复核来自已有线索，不判断动机。

## 接着查什么

先查看 [#12 的新回复](https://github.com/alfredszhao-art/cs-paper-trail/issues/12)和更正。最有用的增量是找到论文实际训练时的切分清单或逐样本日志，按题号与[逐题索引](checks.csv)连接。若实际训练排除了这些题，就要把结论收窄到公开配方。若确有重合，仍需在独立题集上重测才能估计影响。请在新记录里引用 #12，保留原始比对和不同解释。

## 如何复算

[下载复算包](https://alfredszhao-art.github.io/cs-paper-trail/checks/L-5cecc1b82ab3/0012.zip)后解压，或进入仓库的 `checks/L-5cecc1b82ab3/0012/`。先审阅脚本。复算包只含代码、依赖清单、汇总和逐题索引。

**离线重计**　`python3 replay.py` 只用标准库，直接核对逐题索引和长度条件，预期得到 537/543、严格匹配 532。此步没有访问原始数据。

**核对公开原始数据**　从本目录运行下面的命令。首次需要下载约 650 MB 公开数据和 Python 依赖，需支持 HTTP Range。无需模型、GPU、GitHub 登录或执行论文仓库的代码。中断后可以重试。原始输入和本次生成的文件留在本地 `.cache/`。

```sh
uv run --no-project --isolated --python 3.12 --with-requirements requirements.txt replay.py --full
```

也可在 Python 3.12 虚拟环境里执行 `python -m pip install -r requirements.txt` 和 `python replay.py --full`。不要使用 `-O`。两种方法复算后会逐行比对 `checks.csv` 和两份汇总，任何差别都会停止并保留输出。

1. `fetch.py` 校验[验证集](https://huggingface.co/datasets/microsoft/ms_marco/tree/a47ee7aae8d7d466ba15f9f0bfac3b3681087b3a/v2.1)和[训练文件](https://huggingface.co/datasets/Yewei-Liu/ift_1qa_collection/tree/dc6ebecb72c90378db1fd3fd6b989cb7016acc27)的指定区间。使用整个验证集及训练文件的字节区间 [4,240,000,000, 4,680,000,000)。后者的 SHA-256 由本次下载计算，固定在脚本中。没有遍历约 9 GB 的训练文件全本。
2. `compare.py` 按[评测抽样](https://github.com/MuLabPKU/SHINE/blob/fd606798c5d0e0f7d2c82df1204a83f8a1104036/test.py#L670-L679)对 101,093 条记录按 seed 42 打乱并取前 1,000 条。按[评测筛选](https://github.com/MuLabPKU/SHINE/blob/fd606798c5d0e0f7d2c82df1204a83f8a1104036/utils/mydataset.py#L385-L405)保留有选中段落且有答案的题。用原顺序核对验证集和训练文件中的连续记录，生成与 [counts.json](counts.json) 和 [checks.csv](checks.csv) 对照的本地副本。
3. `crosscheck.py` 直接在 Parquet 文件上调用 datasets 的 shuffle 和 select，再按问题全文连接训练记录，不依赖其排列顺序。逐题核对两种结果，并按 CSV 字节偏移回读每条 JSON 记录，校验问题、首个参考答案和原文段落的 SHA-256。生成与 [crosscheck.json](crosscheck.json) 对照的本地副本。

## 数据与对照

[构建笔记本](https://github.com/MuLabPKU/SHINE/blob/fd606798c5d0e0f7d2c82df1204a83f8a1104036/generate_data/ift_data_c1qa.ipynb) 的 v2.1 部分合并 train 和 validation。按实际预处理去掉问题和答案首尾空白，答案首字母大写，所有原文段落按原顺序以双换行相连。要求同一个训练对象的用户问题、助手答案和完整原文段落同时匹配。13 道多答案题也只核对训练使用的第一条参考答案。

[Qwen3-8B 脚本](https://github.com/MuLabPKU/SHINE/blob/fd606798c5d0e0f7d2c82df1204a83f8a1104036/scripts/Qwen3-8B/meta_train_parallel_ift_c1qa_4layer_8lora_128metalora.sh#L17-L25)经[训练入口](https://github.com/MuLabPKU/SHINE/blob/fd606798c5d0e0f7d2c82df1204a83f8a1104036/meta_train_parallel.py#L671-L675)使用[加载器](https://github.com/MuLabPKU/SHINE/blob/fd606798c5d0e0f7d2c82df1204a83f8a1104036/utils/mydataset.py#L442-L459)读取文件中存储的长度。保留 contextlen ≤ 2380 且 conversationlen ≤ 100 的记录。3 条文档过长，3 条对话过长。未对输入重新分词。

| 同一记录的匹配条件 | 训练长度筛选前 | 筛选后 |
|---|---:|---:|
| 问题、原文段落及仅去首尾空白的首个答案 | 538 | 532 |
| 问题、原文段落及按笔记本处理的首个答案 | 543 | 537 |
| 验证集全体符合评测条件的记录，按笔记本处理 | 55,578 | 54,674 |

训练文件内的连续匹配区间为 [4,271,511,916, 4,654,953,108)。以上数量只统计在该验证集对应区间检出的匹配。区间外是否还有可用的副本未知。在同一验证集换随机种子仍不能保证样本独立。

## 逐题清单

所有下标和字节偏移从 0 开始，右端点不含。比如可用 `train_byte_start` 和 `train_byte_stop_exclusive` 直接定位原始训练文件中的 JSON 对象。对本地截取的文件，两个偏移都需减 4,240,000,000。

- `sample_index` 是打乱后、过滤前的序号，`source_index` 是验证集原始行号，`query_id` 是公开题号，`filtered_index` 是按源顺序去掉无效题后的行号。
- `first_answer_stripped` 仅去首尾空白，`first_answer_as_prepared` 再执行首字母大写。`all_passages_exact` 要求原文全部段落连续出现。`training_length_ok` 使用训练配置中的两项长度上限。`joint` 是问题、按笔记本处理的首个答案、全部原文段落及训练长度条件全部通过的标记。
- 三个 SHA-256 均为 UTF-8 文本摘要，分别对应问题、按笔记本处理的首个答案和全部原文段落。清单没有附带数据集原文。
