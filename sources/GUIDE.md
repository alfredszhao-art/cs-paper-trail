# 追踪说明 / Source tracking

[自动监控与每周变化清单](https://alfredszhao-art.github.io/cs-paper-trail/index/monitor/)列出来源、最近成功时间、检查量、失败状态和历史匹配。以北京时间周一为每周起点，按系统发现日期归档。此前的[档案周报](https://alfredszhao-art.github.io/cs-paper-trail/index/weekly/)仍按档案记录日期统计。[计划来源清单](registry.yaml)包含尚未自动采集的来源，实际运行情况以监控页为准。

## 自动检查

- [GitHub Actions](https://github.com/alfredszhao-art/cs-paper-trail/actions/workflows/catalog.yml) 计划每天北京时间 09:37 运行，实际开始时间受队列影响。读取 [Retraction Watch](https://www.crossref.org/documentation/retrieve-metadata/retraction-watch/) 的公开 CSV，按原论文 DOI 与站内记录对照。另按 [Crossref 索引日期](https://www.crossref.org/documentation/retrieve-metadata/rest-api/rest-api-filters/) 从上次成功检查前两天开始分页抓取变更通知，匹配指向原论文的记录。两者都可能漏收或延迟。
- 每周一或该周首次运行，分批核对 DOI 的 Crossref 题名和更新关系。题名带撤稿标记只作提醒。检查 [MO](https://metascienceobservatory.org/scaling-forensic-metascience/findings) 全部公开项目和 [Blacklight](https://blacklight.science/posts/papers-report-rng-data/) 清单的来源状态、摘要指纹和备注变化。库外新 DOI 单列待筛，可能属于其他学科，不自动收录。
- 每周比较主目录和期刊索引，检查本站 GitHub 带 correction 标签的公开投稿及档案已关联的 GitHub Issue。按档案可用地址检查 ETH SRI 案例段落和检索表备注。社交媒体和 PubPeer 没有全量监控。
- 会议主目录按论文原链接和[补充对照](../bibliography/channels.json)关联渠道。OpenReview 编号来自原文、会议日程、PMLR、DBLP 或 [Paper Copilot 公开书目](https://github.com/papercopilot/paperlists/tree/c9e8ea38d659b1bac5afd31e1c21d8054ec6d4f9)，按会议、年份和规范化题名唯一匹配。arXiv 优先取原链接，其余按题名和年份窗口匹配 DBLP 的 CoRR 记录或公开书目，再核对 arXiv 题名。题名相似可能误配，预印本与出版版本可能不同。
- 每周批量比较 arXiv 版本、更新时间和备注。按官网提供的链接检查会议目录条目、论文详情页题名和可用的书目信息，CVF 目录不可用时，按会议、年份和唯一题名比对可读取的 CVF 官方日程。只有演示文稿时检查文件头。对已移除或替换的 PMLR 原稿按官方仓库中的文件路径跟踪修订。目录变化不一定涉及正文，文件替换也可能未反映在目录中。网页改版可能触发提示。查不到、登录受限、临时下线都不作为撤稿证据。
- [OpenReview API](https://docs.openreview.net/getting-started/using-the-api/installing-and-instantiating-the-python-client) 需要授权。仅在主仓 main 的定时或手动监控步骤中使用 Actions Secrets 的 OPENREVIEW_USERNAME 和 OPENREVIEW_PASSWORD，或 OPENREVIEW_TOKEN。仅对公开论坛和公开回复的编号、修改时间、公开决定和会场状态生成指纹，不发布评审内容或账户信息。未配置凭据时显示待授权，授权失效或缺少公开记录时标为未完成。另按论坛编号、年份与题名核对 ETH SRI 公开检索表中的 ICLR 投稿状态，单独计数。首读建立基线，此后只报告变化，同周每天重试未读到的记录。
- 各来源首次成功读取时建立基线，单个来源失败保留旧记录，次日重试。周报记录自动提示，实际结论、更正范围和作者身份仍需人工核对。上游删除、重命名、暂时缺失，或预印本撤回均不能证明会议版撤稿。没有变化的周也会生成页面。
- [DOI 对照表](https://alfredszhao-art.github.io/cs-paper-trail/data/doi.csv)保留全部主目录记录及期刊索引。优先使用已有出版 DOI，补充 [DBLP](https://sparql.dblp.org/)、ACL Anthology、IJCAI 和 Crossref 的书目记录。NeurIPS 2022 至 2025 按 Crossref 出版卷、年份和规范化题名匹配，个别排版差异核对论文集的 citation_doi。轮到 NeurIPS 时也会从新记录引用的官方论文集页面提取同题名、同届次的出版 DOI。初始对照见 [dois.json](../bibliography/dois.json)。DBLP 匹配校验题名、会议、届次和唯一性，排除 Workshop 与 arXiv 标识，允许 ECCV 的次年出版卷。个别题名存在排版、前缀或拼写差异的书目经单独比对。每周优先补查新记录，轮查最多六个会议，未命中的记录间隔十二周再查。空白表示待补，不能推断原论文没有 DOI。
- 动态指纹、通知、增量书目和周报存放于单独的 [monitor-data 分支](https://github.com/alfredszhao-art/cs-paper-trail/tree/monitor-data)。日常主分支发布加载这份历史。手动运行工作流可勾选 weekly 重查周度来源。同周重跑只追加变化。网络或源站异常时检查 Actions 日志和监控页，离线构建无需访问网络。GitHub 可能暂停长期无活动仓库的定时工作流，见[定时运行说明](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)。

## Paper Broadside

[Paper Broadside](https://github.com/stlin256/paper-broadside) 作为线索来源。读者只需[贴一个链接](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=report.yml)。整理者按[示例](../leads/paper-broadside.yaml)保留 PIR 编号、公开署名、原始材料和具体疑点。不要导入对方的结论、证据标签或处分状态。

同题名和相同论文标识均不足以建立关联。含 `claim` 的线索默认单列。审核人确认主论文标识和 `claim.id` 同时匹配后才可填写 `case_id`。补充结论另走案例审核。例如 [PIR-2026-000057](https://stlin256.github.io/paper-broadside/cases/PIR-2026-000057/) 涉及 MMLU 跨分组重复，[PT-2026-0040](../cases/2026/PT-2026-0040/) 涉及剔除争议题后的排名，不能合并。
