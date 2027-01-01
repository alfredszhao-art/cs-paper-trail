# PaperTrail 协作规则

开始前读 [ROADMAP.md](ROADMAP.md)、[收录标准](STANDARDS.md)、[贡献指南](CONTRIBUTING.md)，检查 `git status -sb` 与 `git log -5 --oneline`。延续已有工作，不覆盖他人改动。

- **框架阶段**只维护目录、模板、生成、协作流程和文档。未明确进入收集或复核任务时，不新增案例、不逐条查证、不运行复算。
- **收集阶段**只整理已公开发现。先确认计算机主要会议录用依据，再按标题、DOI、OpenReview ID 和相关论文查重。投稿、拒稿、单独预印本或演示不收。录用后撤回保留录用与处理记录。一事一档，旧编号永久保留。
- **复核阶段**写明来源、版本、方法、对照、局限和反证。只改分配给自己的复核目录。不要执行来历不明的附件。
- **陈述证据**。区分公开质疑、独立复核、作者确认和机构结论。仅陈述可定位的事实，写清作者解释、更正与不确定性。不推断意图、不猜匿名身份、不公开私信或未公开评审材料。
- **并行协作**。先看主仓 Issues，评论认领。新案用 `cases/YYYY/PT-YYYY-I<主仓 Issue 号>/`，新复核用单独 Issue 号补足四位。用 `python scripts/new.py case <线索号>` 或 `python scripts/new.py verify <PT编号> <复核号>`。一个案例 PR 限一个目录，复核单独开 PR，勿重复编辑原案时间线。作者确认、正式处理记录和正式调查认定需两位不同审核人批准。不得冒充他人审核。
- **交付**。运行 `python scripts/build.py` 和 `python scripts/build.py --check`，改框架再运行 `python -m unittest discover -s tools`。不要提交生成物或手改全局计数。仅在获授权后对外发布、开 Issue 或 PR。
