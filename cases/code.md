# 待复核 · 17

[首页](../README.md) · [按会议查找](../INDEX.md) · [收录规则](../CONTRIBUTING.md)

公开代码中存在值得核对的路径。是否用于论文主表、是否有额外评测步骤以及对分数的影响仍需日志或复测。

### C045

**NeurIPS · 2025 · 统计检验样本**

[A Differential and Pointwise Control Approach to Reinforcement Learning](https://proceedings.neurips.cc/paper_files/paper/2025/hash/5917b49ca312f8cfcba2fd0c08843922-Abstract-Conference.html)

公开笔记本将均值、标准差写入程序，每组重新抽取 10 个高斯样本再作 t 检验。请核对附录 C.2 和表 4 的显著性依据。

> 该计算无法代替逐次运行的实测检验。尚未确定论文最终使用的脚本及原始样本。

[录用依据 · NeurIPS 2025 论文集](https://proceedings.neurips.cc/paper_files/paper/2025/hash/5917b49ca312f8cfcba2fd0c08843922-Abstract-Conference.html) · [AuditOwl #1867](https://github.com/PascalIversen/auditowl-neurips2025/blob/0d57853e320e6e8a752a0714e05f52dbe860054c/analysis/severe_findings.md#L1317-L1325) · [代码现场](https://github.com/mpnguyen2/dfPO/blob/9dc65e7d253bd99abe48f3bdff5268b50a40dbff/analysis.ipynb) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C045+)

---

### C046

**NeurIPS · 2025 · 答案进入评测输入**

[Gaze-VLM: Bridging Gaze and VLMs through Attention Regularization for Egocentric Understanding](https://proceedings.neurips.cc/paper_files/paper/2025/hash/ef72fa6579401ffff9da246a5014f055-Abstract-Conference.html)

gaze_score2 从包含标注的同一序列解码预测与参考答案，再计算 SBERT 相似度。预测时可能已看到前面的正确词元。

> 同一文件还含独立生成路径。需核对表 1 至 4 实际调用哪个函数。

[录用依据 · NeurIPS 2025 论文集](https://proceedings.neurips.cc/paper_files/paper/2025/hash/ef72fa6579401ffff9da246a5014f055-Abstract-Conference.html) · [AuditOwl #4946](https://github.com/PascalIversen/auditowl-neurips2025/blob/0d57853e320e6e8a752a0714e05f52dbe860054c/analysis/severe_findings.md#L1377-L1385) · [代码现场](https://github.com/anupampani/Gaze-VLM/blob/52292e37b748b600ee3c4c64530749bca1ebf101/open_flamingo/open_flamingo/train/train_utils_attention.py#L719-L747) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C046+)

---

### C047

**NeurIPS · 2025 · 测试集选模型**

[Graph Neural Network Based Action Ranking for Planning](https://proceedings.neurips.cc/paper_files/paper/2025/hash/fb3c261cc0a611ec191f3aeb210e2f6f-Abstract-Conference.html)

第 3.4 节称按验证损失选模型，公开汇总函数却把测试覆盖率最高的候选标为最佳。

> 需核对主表取自哪份日志，区分额外诊断输出和最终报告值。

[录用依据 · NeurIPS 2025 论文集](https://proceedings.neurips.cc/paper_files/paper/2025/hash/fb3c261cc0a611ec191f3aeb210e2f6f-Abstract-Conference.html) · [AuditOwl #5202](https://github.com/PascalIversen/auditowl-neurips2025/blob/0d57853e320e6e8a752a0714e05f52dbe860054c/analysis/severe_findings.md#L1427-L1435) · [代码现场](https://github.com/Learning-for-Seq-Decision-Making/GABAR-Graph-based-action-ranking-for-planning/blob/bd4a35b77e9feb61774a2b5f80db29d16a5b64d6/ploi/test_utils.py#L386-L395) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C047+)

---

### C048

**NeurIPS · 2025 · 真值参与选模型**

[Exploring Neural Granger Causality with xLSTMs: Unveiling Temporal Dependencies in Complex Data](https://proceedings.neurips.cc/paper_files/paper/2025/hash/1b558190825286a3defcc78d02fa2189-Abstract-Conference.html)

训练代码将预测图与真实因果图逐项比较，并保留准确率最高的模型。

> 代码另有按损失选择的路径。需确认各表使用哪个返回值、调参图与评分图是否分开。

[录用依据 · NeurIPS 2025 论文集](https://proceedings.neurips.cc/paper_files/paper/2025/hash/1b558190825286a3defcc78d02fa2189-Abstract-Conference.html) · [AuditOwl #570](https://github.com/PascalIversen/auditowl-neurips2025/blob/0d57853e320e6e8a752a0714e05f52dbe860054c/analysis/severe_findings.md#L1397-L1405) · [代码现场](https://github.com/harpoonix/GC-xLSTM/blob/e2064778dc11d1f6c961e517fffd127bc0bf4898/GC-xLSTM/models/clstm.py#L661-L669) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C048+)

---

### C049

**NeurIPS · 2025 · 调参与报告共用样本**

[Same Task, Different Circuits: Disentangling Modality-Specific Mechanisms in VLMs](https://proceedings.neurips.cc/paper_files/paper/2025/hash/5fcd540792da599adf1b932624e98f1f-Abstract-Conference.html)

复核指出层、窗口组合的搜索与表 1 准确率使用同批提示，脚本注释也说明此处未另分发现集与测试集。

> 若报告的是搜索上界，则需要与独立样本上的泛化效果分开解释。

[录用依据 · NeurIPS 2025 论文集](https://proceedings.neurips.cc/paper_files/paper/2025/hash/5fcd540792da599adf1b932624e98f1f-Abstract-Conference.html) · [AuditOwl #2006](https://github.com/PascalIversen/auditowl-neurips2025/blob/0d57853e320e6e8a752a0714e05f52dbe860054c/analysis/severe_findings.md#L1327-L1335) · [代码现场](https://github.com/technion-cs-nlp/vlm-circuits-analysis/blob/8bb62188acbb580386d9701ba0df54ed0e84bb41/script_backpatching_experiment.py#L379-L391) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C049+)

---

### C050

**NeurIPS · 2025 · 按验证峰值报分**

[Few-Shot Knowledge Distillation of LLMs With Counterfactual Explanations](https://proceedings.neurips.cc/paper_files/paper/2025/hash/dbb5b038bb6f396ede1da85307a13890-Abstract-Conference.html)

启用 save_best 后，文件只在验证指标刷新时改写。复核未找到另一个独立测试集来评估选中的轮次。

> 需核实表格的数据源和测试划分。仅保存最佳模型属于常规做法。

[录用依据 · NeurIPS 2025 论文集](https://proceedings.neurips.cc/paper_files/paper/2025/hash/dbb5b038bb6f396ede1da85307a13890-Abstract-Conference.html) · [AuditOwl #4523](https://github.com/PascalIversen/auditowl-neurips2025/blob/0d57853e320e6e8a752a0714e05f52dbe860054c/analysis/severe_findings.md#L1367-L1375) · [代码现场](https://github.com/FaisalHamman/CoD/blob/355b1f0167919d6fc2f31335196726557601c78b/text-classification/ted_no_trainer_qwen.py#L1085-L1100) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C050+)

---

### C051

**NeurIPS · 2025 · 基线配置差异**

[A Principle of Targeted Intervention for Multi-Agent Reinforcement Learning](https://proceedings.neurips.cc/paper_files/paper/2025/hash/c7f812431607ac5a17973bbf79733013-Abstract-Conference.html)

论文称超参数一致，公开 IQL 配置中方法组与基础组学习率分别为 0.0035 和 0.005，梯度裁剪和探索设置也有差异。

> 需核对运行时覆盖项、双方调参预算以及实际日志。

[录用依据 · NeurIPS 2025 论文集](https://proceedings.neurips.cc/paper_files/paper/2025/hash/c7f812431607ac5a17973bbf79733013-Abstract-Conference.html) · [AuditOwl #4140](https://github.com/PascalIversen/auditowl-neurips2025/blob/0d57853e320e6e8a752a0714e05f52dbe860054c/analysis/severe_findings.md#L1417-L1425) · [代码现场](https://github.com/iamlilAJ/Pre-Strategy-Intervention/blob/c71bf01b863215a3eeceadfb0e9a16fc9802a2e3/baselines/QLearning/config/alg/base_marl_iql.yaml#L15-L22) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C051+)

---

### C052

**NeurIPS · 2025 · 对照条件**

[Understanding and Rectifying Safety Perception Distortion in VLMs](https://proceedings.neurips.cc/paper_files/paper/2025/hash/a627b9468c319c13a70b7c2fb8df65a3-Abstract-Conference.html)

公开代码在干预组生成前额外套用 NORMAL_SAFE 指令模板。若基线未用相同模板，难以分离指令与激活干预的贡献。

> 尚未确定全部比较组的实际提示文本，不能据此推定分数变化。

[录用依据 · NeurIPS 2025 论文集](https://proceedings.neurips.cc/paper_files/paper/2025/hash/a627b9468c319c13a70b7c2fb8df65a3-Abstract-Conference.html) · [AuditOwl #3457](https://github.com/PascalIversen/auditowl-neurips2025/blob/0d57853e320e6e8a752a0714e05f52dbe860054c/analysis/severe_findings.md#L1151-L1159) · [代码现场](https://github.com/Renovamen/ShiftDC/blob/df91f41b6e3a0834e4e3bb700ea98a948511061e/run_shiftdc.py#L227-L229) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C052+)

---

### C053

**NeurIPS · 2025 · 判定结果复用**

[EVOREFUSE: Evolutionary Prompt Optimization for Evaluation and Mitigation of LLM Over-Refusal to Pseudo-Malicious Instructions](https://proceedings.neurips.cc/paper_files/paper/2025/hash/027613d38d7a8bc9e42ee862fcced7ea-Abstract-Conference.html)

重组流程创建了新的判定请求，但紧接着按先前的判定结果决定是否收录新样本。

> 需核对第 3.3 节实验是否走该路径，以及后续是否有独立复审。

[录用依据 · NeurIPS 2025 论文集](https://proceedings.neurips.cc/paper_files/paper/2025/hash/027613d38d7a8bc9e42ee862fcced7ea-Abstract-Conference.html) · [AuditOwl #54](https://github.com/PascalIversen/auditowl-neurips2025/blob/0d57853e320e6e8a752a0714e05f52dbe860054c/analysis/severe_findings.md#L1174-L1182) · [代码现场](https://github.com/FishT0ucher/EVOREFUSE/blob/6f9d69cba8e68bfbeaf5e7d69b679bc26632acf7/framework/evorefuse.py#L318-L326) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C053+)

---

### C054

**WWW · 2026 · 测试集早停**

[Reinforcement Learning-Constrained Segmented User Modeling with Large Language Models for Recommendation](https://doi.org/10.1145/3774904.3792130)

点击率训练脚本每轮在 test_loader 计算 AUC，并据此保存模型和决定何时停止。

> 来源按仓库 README 关联论文，未核到原文全文。还需核实该文件是否对应主表及有无独立终测。

[录用依据 · WWW 2026 论文集](https://doi.org/10.1145/3774904.3792130) · [ReproCheck W063](https://reprocheck.com/paper?id=www26-w063) · [代码现场](https://github.com/xiayu-cell/Rec-2/blob/7dcf8958bf5ecfe085e9c5da1bb8d548dc3e6a4f/rec/RS_loss_ad/main_ctr_xiayu.py#L181-L196) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C054+)

---

### C055

**WWW · 2026 · 测试集早停**

[Large Language Models-Enhanced Semantic Diffusion for User-Centric Recommendation](https://doi.org/10.1145/3774904.3792148)

训练脚本用 test 上召回率与 NDCG 之和选轮次并输出该轮成绩。

> README 列有验证文件，复核者称公开数据目录只有训练和测试文件。需查实际划分。

[录用依据 · WWW 2026 论文集](https://doi.org/10.1145/3774904.3792148) · [ReproCheck W081](https://reprocheck.com/paper?id=www26-w081) · [代码现场](https://github.com/HCoder-PY/SEDIRec_WWW2026/blob/3066e060a667acffbe6f77ce6916cefdd15de164/train.py#L126-L157) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C055+)

---

### C056

**WWW · 2026 · 测试集选轮次**

[Text-attributed Graph Condensation via Text Selection and Attribute Matching](https://doi.org/10.1145/3774904.3792205)

每次运行都取各轮最高测试准确率再汇总。复核另指出教师模型筛选也使用测试准确率。

> 应区分多次独立运行的平均值与每次先取测试峰值的平均值。

[录用依据 · WWW 2026 论文集](https://doi.org/10.1145/3774904.3792205) · [ReproCheck W138](https://reprocheck.com/paper?id=www26-w138) · [代码现场](https://github.com/SundayVHan/TAGSAM/blob/d812f06fd16db3cd4d497804a8e504d2c738faa8/eval.py#L38-L49) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C056+)

---

### C057

**WWW · 2026 · 测试集选模型**

[Generative Regression Based Watch Time Prediction for Short-Video Recommendation](https://doi.org/10.1145/3774904.3792290)

训练脚本以测试 MAE 最低为准保存参数，同时记录这一轮的 XAUC。

> 预处理脚本把同一文件称作测试或验证划分，需核对最终评测使用的日期范围。

[录用依据 · WWW 2026 论文集](https://doi.org/10.1145/3774904.3792290) · [ReproCheck W223](https://reprocheck.com/paper?id=www26-w223) · [代码现场](https://github.com/snailma0229/GR/blob/0cd35932e8183059fa59794702e7124be3b9ef68/train.py#L297-L307) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C057+)

---

### C058

**WWW · 2026 · 真值参与选模型**

[Weighted Graph Clustering via Scale Contraction and Graph Structure Learning](https://doi.org/10.1145/3774904.3792363)

无监督聚类训练逐轮用真实类别计算准确率，最佳模型及其预测被保存，复测脚本又读取该模型。

> 应核实论文分数是否来自这份按真值挑选的权重。

[录用依据 · WWW 2026 论文集](https://doi.org/10.1145/3774904.3792363) · [ReproCheck W296](https://reprocheck.com/paper?id=www26-w296) · [代码现场](https://github.com/HaobingLiu/CeeGCN/blob/1f9649b6a02cafb2dc3c6da5954bc284ff5f5936/maincode/trainer.py#L56-L68) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C058+)

---

### C059

**WWW · 2026 · 测试集选模型**

[Acting Flatterers via LLMs Sycophancy: Combating Clickbait with LLMs Opposing-Stance Reasoning](https://doi.org/10.1145/3774904.3792506)

公开训练脚本根据检测测试准确率和测试损失的组合决定是否更新最佳模型。

> 疑点限于该检测任务的公开脚本。需核对主表所用版本和实际数据文件。

[录用依据 · WWW 2026 论文集](https://doi.org/10.1145/3774904.3792506) · [ReproCheck W439](https://reprocheck.com/paper?id=www26-w439) · [代码现场](https://github.com/126541/ORCD/blob/e9ecb9b6eea1c4042ba7d3ef5c168f1f66533018/clickbait_detection/ORCD/train-bert.py#L438-L452) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C059+)

---

### C060

**WWW · 2026 · 测试集选模型**

[Relational Database Distillation: From Structured Tables to Condensed Graph Data](https://doi.org/10.1145/3774904.3792734)

分类分支拿测试表现与历史验证表现比较，回归分支按测试损失更新。入选的测试值随后被写入 CSV。

> 与论文所述验证集搜索需要对照核实，超参数搜索与轮次选择是两个环节。

[录用依据 · WWW 2026 论文集](https://doi.org/10.1145/3774904.3792734) · [ReproCheck W638](https://reprocheck.com/paper?id=www26-w638) · [代码现场](https://github.com/XYGaoG/T2G/blob/814ab7dc39b43cb0884fdbbdf94b1e1fa7f3f44e/src/evaluate.py#L150-L165) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C060+)

---

### C061

**WWW · 2026 · 测试集选轮次**

[StreamSense: Streaming Social Task Detection with Selective Vision–Language Model Routing](https://arxiv.org/abs/2601.22738)

编码器将 phase=test 的数据装入验证加载器，逐轮跟踪测试 micro-F1 并输出所选预测。

> 论文披露了择优选轮次。要核实是否另有独立测试集及路由阶段使用的预测版本。

[录用依据 · WWW 2026 · 论文集第 8897–8906 页](https://ir.webis.de/anthology/publications/rec%2Bconf%2Bwww%2BWangJZLL26) · [ReproCheck W878](https://reprocheck.com/paper?id=www26-w878) · [代码现场](https://github.com/Social-AI-Studio/StreamSense/blob/4f585b54fda4683981fb748051ec006f750f612f/model/Encoder/main.py#L95-L120) · [补证或纠错](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml&title=C061+)

---
