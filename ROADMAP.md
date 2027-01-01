# PaperTrail 进度与下一步

[首页](README.md) · [收录标准](STANDARDS.md) · [贡献流程](CONTRIBUTING.md) · [Agent 规则](AGENTS.md)

## 当前阶段 · 协作框架

本轮只做框架，不新增案例，不逐条核验或复算。迁移基线为 **68 个事件、13 个会议**。旧编号有空缺，不能用最大序号计数。[实时目录](https://alfredszhao-art.github.io/cs-paper-trail/catalog.html)由 main 自动构建。部分 ICLR 2027 录用信息来自 ETH SRI 的逐案记录，未逐篇从 OpenReview 确认。

## 框架验收

- **一案一目录**。三份 YAML 和可选复核材料是案例源文件。Actions 检查 PR，main 生成单案页、九维索引、周报、关联、来源状态、JSON、RSS 和检索网站。产物不回写 Git。
- **编号**。新案使用主仓 Issue 号并加 I 前缀，保留原有 PT 和 C 编号。新复核有单独的 Issue 和目录。
- **三种贡献**。一个链接即可提交线索。[草稿脚本](scripts/new.py)按主仓 Issue 号创建案例或独立复核目录。单案页直达更正和复核表单。复核报告自动进入时间线和周报，无需改共享文件。
- **任务队列**。[Issues](https://github.com/alfredszhao-art/cs-paper-trail/issues) 用标签分流，评论认领，无外部任务系统。
- **审核与回应**。CODEOWNERS 指定维护者。作者确认、正式处理记录、正式调查认定须经两人审核。更正与反证走公开入口。
- **可接续**。新会话先读 [AGENTS.md](AGENTS.md)、本页和最近提交。有关脚本、编号和测试的操作见 [贡献指南](CONTRIBUTING.md)。

## 后续候选

1. 两个本地测试分支已验证可并行复核同一案例，合并后保留两份报告。下一步观察真实贡献的认领、双人审批和更正流程，当前尚无双人审批的真实合并样本。
2. 明确启动收集阶段后，再扩大已录用论文的覆盖。保留首批 100 个事件的目标，缺录用依据的线索留在 Issue。
3. [来源清单](sources/registry.yaml)只登记建议间隔。自动发现、去重提醒和定时检查尚未接入。无检查记录不代表查过，也没有 24 小时更新承诺。
