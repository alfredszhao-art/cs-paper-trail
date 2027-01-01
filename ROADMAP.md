# PaperTrail 进度与下一步

[首页](README.md) · [收录标准](STANDARDS.md) · [贡献流程](CONTRIBUTING.md) · [Agent 规则](AGENTS.md)

## 当前阶段 · 先收录，后核实

先扩大已录用计算机会议论文的可检索范围。公开帖子、代码对照、复现挑战和调查表格先放进 [leads/](leads/README.md)。线索可直接收录，无需开 Issue 或独立复算。搜索自动关联已有档案并分开统计。当前数量见[检索页](https://alfredszhao-art.github.io/cs-paper-trail/?view=search)。

首批导入覆盖 ICLR、ICML、NeurIPS 和 WWW。沿用来源的录用记录和论文匹配，尚未逐篇核实质疑或查齐回应。原有事件编号与历史数据保持不变。旧编号有空缺，不能用最大序号计数。

## 框架验收

- **一案一目录**。三份 YAML 和可选复核材料是案例源文件。Actions 检查 PR，main 生成单案页、九维索引、周报、关联、来源状态、JSON、RSS 和检索网站。产物不回写 Git。
- **编号**。新案使用主仓 Issue 号并加 I 前缀，保留原有 PT 和 C 编号。新复核有单独的 Issue 和目录。
- **三种贡献**。一个链接即可提交线索。[草稿脚本](scripts/new.py)按主仓 Issue 号创建案例或独立复核目录。单案页直达更正和复核表单。复核报告自动进入时间线和周报，无需改共享文件。
- **任务队列**。[Issues](https://github.com/alfredszhao-art/cs-paper-trail/issues) 用标签分流，评论认领，无外部任务系统。
- **审核与回应**。CODEOWNERS 指定维护者。仓库所有者直推案件更新（含明确授权的代推）免于双人审核。涉及敏感案件的外部 PR 仍须按[提交与审核](CONTRIBUTING.md#提交与审核)要求由两人批准。更正与反证走公开入口。
- **可接续**。新会话先读 [AGENTS.md](AGENTS.md)、本页和最近提交。有关脚本、编号和测试的操作见 [贡献指南](CONTRIBUTING.md)。

## 新的参与入口

[复核接力](AGENT_GUIDE.md)支持给自己的 AI 一份 [SKILL.md](.agents/skills/papertrail-review/SKILL.md)。站点构建时索引公开报告编号，默认分配跳过已有报告的论文。在[接续入口](https://alfredszhao-art.github.io/cs-paper-trail/participate.html?reviews=1)可查旧报告、下载 Markdown 或让 AI 从待解问题继续。首个附完整复算材料的示例见 [SHINE #12](checks/L-5cecc1b82ab3/0012/)。报告数量不代表已经核实的论文数量。

[外部 Agent](AGENT_GUIDE.md) 能用参与者自己的 GitHub 账号认领、提交或释放任务。检查在参与者自己的环境中运行，原认领帖更新为可回复的待核报告。结果不会自动写入档案。

[参与复核](https://alfredszhao-art.github.io/cs-paper-trail/participate.html) 从重点核查线索中分配任务。认领、评论、结果和作者澄清共用主仓 Issues，无需单独创建数据库。按编号查看讨论，已建档的旧线索继续关联。可按复核报告署名，归档不署名与隐藏发帖账号分开。免登录代发默认关闭，启用条件见[部署说明](anonymous/README.md)。

## 后续候选

1. 两个本地测试分支已验证可并行复核同一案例，合并后保留两份报告。下一步观察真实贡献的认领、双人审批和更正流程，当前尚无双人审批的真实合并样本。
2. 继续补充其他会议和公开来源，优先保留新更正、不同解释与反证。需要深入核实时再选重点整理成事件档案。
3. [来源清单](sources/registry.yaml)只登记建议间隔。自动发现、去重提醒和定时检查尚未接入。无检查记录不代表查过，也没有 24 小时更新承诺。
