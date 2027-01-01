# 可选的免登录报告入口

普通参与流程只使用 GitHub Issues。未启用本模块时，匿名模式只生成本地文本，网站不会加载 Turnstile，也不会公开提交。GitHub 发帖人可另选归档不署名，原帖账号仍对公众可见。

启用后，读者明确同意发布才把报告交给 Worker。它使用固定的项目代发账号创建**公开** Issue。无需个人 GitHub 登录，不提供保密通信、网络层匿名或隐藏文章内容中身份线索的保证。Cloudflare 会处理请求及反滥用信号。请先取得项目方对公开代发、平台及费用的授权，选择有能力处理滥用和删除请求的维护者。

## 启用

1. 主站先发布本分支，确保 [允许的论文编号](https://alfredszhao-art.github.io/cs-paper-trail/data/record-ids.txt) 可访问。为域名 `alfredszhao-art.github.io` 创建 [Turnstile](https://developers.cloudflare.com/turnstile/get-started/) 组件。使用单独的项目代发账号，凭据限此仓库 [Issues 读写](https://docs.github.com/en/rest/issues/issues#create-an-issue)，不要使用个人主账号、仓库内容写权限或管理员令牌。
2. 在本目录使用 Wrangler 4。将以下两个值存为 Worker secrets。不要将 secret 写进 Pages、工作流输入、Git 历史或公开日志。确认账号、命名空间与限流设置符合实际环境，再部署。

~~~sh
npx wrangler@4 secret put ISSUES_TOKEN
npx wrangler@4 secret put TURNSTILE_SECRET
npx wrangler@4 deploy
~~~

3. 在 [参与页](../website/participate.html) 的 `id="anonymous"` 容器填入公开的 `data-sitekey` 和完整 HTTPS 端点 `data-endpoint`，例如 `https://papertrail-anonymous.example.workers.dev/report`。只填写公开参数。重新发布 Pages。不同部署域名还须对应修改 Worker 的站点、仓库及 Turnstile 主机限制。
4. 先在自有测试仓库验证。检查署名、原帖链接、回复、拒绝无效编号和重复令牌的行为。停用时撤销令牌或关闭 Worker，并清空两个公开配置。仅隐藏网页按钮无法停用已公开的端点。

## 边界

仅代发与现有编号绑定的复核报告。不能指定目标仓库、标题、作者、标签、附件或回复身份。代发内容以纯文本代码块显示。Worker 验证来源、长度、明确同意、[Turnstile 服务端结果](https://developers.cloudflare.com/turnstile/get-started/server-side-validation/)、主机名、操作和编号。默认每个 Cloudflare 位置合计每分钟最多约 5 次有效请求，[限流并非全局精确配额](https://developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/)。不写入自建数据库，不记录正文，不向 GitHub 传递访客请求头。平台本身仍会处理网络元数据。

本地测试使用模拟的 Turnstile 与 GitHub 响应，不创建真实帖子。

~~~sh
node --test ../tools/anonymous.test.cjs
npx wrangler@4 deploy --dry-run
~~~
