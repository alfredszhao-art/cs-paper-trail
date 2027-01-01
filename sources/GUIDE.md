# 追踪说明 / Source tracking

[来源清单](registry.yaml)列出建议频率。[状态表](https://alfredszhao-art.github.io/cs-paper-trail/sources/)只展示实际记录。目前仅登记来源，未接入自动采集、待核队列或定时任务。

[已导入的公开线索](../leads/README.md)来自人工选取的公开批次，已进入搜索。计划中的自动采集只关注已公开报告、录用论文的明确依据及后续更正。新线索进入待核队列，按论文和来源去重，保留出处和变动时间。回应、反例、撤回和新发现沿用相同流程。公开前人工确认是否需要更新已有档案。仅提交来源元数据与可以公开的摘要，待核内容与事件档案分开统计。

按记录日期自动归入[周报](https://alfredszhao-art.github.io/cs-paper-trail/index/weekly/)。[RSS](https://alfredszhao-art.github.io/cs-paper-trail/feed.xml)按案例汇总最近更新。没有确切的事件时间就不计算延迟。

## Paper Broadside

[Paper Broadside](https://github.com/stlin256/paper-broadside) 作为线索来源。读者只需[贴一个链接](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=report.yml)。整理者按[示例](../leads/paper-broadside.yaml)保留 PIR 编号、公开署名、原始材料和具体疑点。不要导入对方的结论、证据标签或处分状态。

同题名和相同论文标识均不足以建立关联。含 `claim` 的线索默认单列。审核人确认主论文标识和 `claim.id` 同时匹配后才可填写 `case_id`。补充结论另走案例审核。例如 [PIR-2026-000057](https://stlin256.github.io/paper-broadside/cases/PIR-2026-000057/) 涉及 MMLU 跨分组重复，[PT-2026-0040](../cases/2026/PT-2026-0040/) 涉及剔除争议题后的排名，不能合并。
