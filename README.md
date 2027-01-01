# PaperTrail

按事件整理已录用计算机会议论文的公开质疑、独立复核、作者回应和正式处理。每条都保留录用依据、原始出处与适用范围。**收录不代表认定不端。**

[搜索案例](https://alfredszhao-art.github.io/cs-paper-trail/) · [按会议与问题浏览](https://alfredszhao-art.github.io/cs-paper-trail/browse.html) · [最新进展](https://alfredszhao-art.github.io/cs-paper-trail/index/latest.html) · [周报](https://alfredszhao-art.github.io/cs-paper-trail/index/weekly/) · [跨论文关联](https://alfredszhao-art.github.io/cs-paper-trail/index/links.html) · [JSON](https://alfredszhao-art.github.io/cs-paper-trail/data/cases.json) · [RSS](https://alfredszhao-art.github.io/cs-paper-trail/feed.xml)

**PaperTrail tracks public reports about accepted CS conference papers. Inclusion is not a finding of misconduct.** [Search in English](https://alfredszhao-art.github.io/cs-paper-trail/?lang=en) · [Evidence policy](STANDARDS.md) · [Corrections](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml)

## 参与

| 想做什么 | 从哪里开始 | 需要提交 |
|---|---|---|
| 提供线索 | [贴一个公开链接](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=report.yml) | 无需建档或写代码 |
| 整理案例 | [认领 Issue](https://github.com/alfredszhao-art/cs-paper-trail/issues?q=is%3Aissue+is%3Aopen+label%3Alead)，fork 后用 `python scripts/new.py case 42` | 同一目录下的[三份 YAML](templates/case/) |
| 独立复核 | [领取复核编号](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=verification.yml)，使用[报告模板](templates/verification/report.md) | 只提交自己的复核目录 |

上表的 42 代表主仓线索 Issue 号。复核已有案例可运行 `python scripts/new.py verify PT-2026-0028 73`，将案例编号和复核 Issue 号换成自己的。[完整步骤](CONTRIBUTING.md#从-issue-到-pr)

作者及读者可随时[回应、补证或申请更正](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml)。请只贴公开材料，注明论文或编号。复核推翻原质疑也欢迎提交。

[贡献步骤与审核规则](CONTRIBUTING.md) · [收录标准](STANDARDS.md) · [案例源文件](cases/) · [含复核的样例](cases/2026/PT-2026-0028/) · [来源追踪](sources/GUIDE.md) · [当前进度](ROADMAP.md) · [AI 协作规则](AGENTS.md)

## 本地构建

在仓库根目录使用 Python 3.10+。

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/build.py
python scripts/build.py --check
python -m unittest discover -s tools
```

打开 `_site/browse.html` 可离线浏览。搜索页需通过 HTTP 加载 JSON，可在本地运行 `python -m http.server 8000 --bind 127.0.0.1 --directory _site` 后访问 <http://127.0.0.1:8000/>。

[GitHub Actions](https://github.com/alfredszhao-art/cs-paper-trail/actions/workflows/catalog.yml) 在 PR 中检查结构和录用依据字段，合入 main 后构建并部署 GitHub Pages。所有生成物都在专用的 `_site/` 下，重建时会清理旧产物。不要把原始材料放进去，也无需提交索引、JSON、RSS 或网页。
