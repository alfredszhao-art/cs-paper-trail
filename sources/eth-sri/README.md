# ETH Zürich SRI · ICLR 公开报告存档

[查论文和图证](https://alfredszhao-art.github.io/cs-paper-trail/eth-sri.html) · [只看逐案分析](https://alfredszhao-art.github.io/cs-paper-trail/eth-sri.html?kind=detail) · [下载 CSV](https://alfredszhao-art.github.io/cs-paper-trail/data/eth-sri.csv) · [中文索引 JSON](index.json)

**原报告**　Niels Mündler、Jasper Dekoninck、Martin Vechev，ETH Zürich SRI Lab，2026 年 12 月 18 日，[Numerical Irregularities in ICLR 2027 Submissions](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities)。[上游仓库](https://github.com/eth-sri/eth-sri.github.io/tree/9fa406ec28820a6798747880d3a3d45f64f65ad6)与 [PaperTrail 备份](https://github.com/alfredszhao-art/papertrail-eth-sri-archive/tree/iclr-irregularities-2027-01-02)指向同一提交。

2027 年 1 月 2 日按 OpenReview ID 收录检索表里有 `case` 或 `finding` 的全部投稿。报告涵盖多个年份，统计时区分逐案说明和投稿。一项分析可以对应多篇稿件。保留未录用和后来撤回的记录，单独展示。原表的 Withdrawn* 表示 SRI 报告后撤回，不能单据这个标记推断撤回前的录用状态。主目录按会议、年份、OpenReview ID 另行关联。

中文由 PaperTrail 借助 AI 转述。逐案说明列出 SRI 描述的现象、局限、回应和图证。只有检索表标记时保留原定位，不补写未公布的证据。存档记录的是来源当时的说法，未逐项独立核实，不代表正式处理或认定。原始链接上的后续更正可能晚于本快照。[提交更正](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml)

## 恢复原件

[报告正文](https://github.com/alfredszhao-art/papertrail-eth-sri-archive/blob/9fa406ec28820a6798747880d3a3d45f64f65ad6/_blogposts/iclr2027-irregularities.md) · [逐案原文及作者回应](https://github.com/alfredszhao-art/papertrail-eth-sri-archive/blob/9fa406ec28820a6798747880d3a3d45f64f65ad6/_data/iclr2027_irregularities.yml) · [原始检索数据](https://raw.githubusercontent.com/alfredszhao-art/papertrail-eth-sri-archive/9fa406ec28820a6798747880d3a3d45f64f65ad6/assets/blog/iclr2027-irregularities/iclr2027-submissions.json) · [图证和检索脚本](https://github.com/alfredszhao-art/papertrail-eth-sri-archive/tree/9fa406ec28820a6798747880d3a3d45f64f65ad6/assets/blog/iclr2027-irregularities)

在本目录执行下列命令，将需要的原件取到临时目录，并按 [SHA256SUMS](SHA256SUMS) 核对。清单包含正文、逐案资料、检索表、页面脚本和样式、趋势图及正文引用的全部逐案配图。上游仓库以外的论文、社交帖子和作者仓库只保留链接。

```sh
dest="$(mktemp -d)"
git clone --branch iclr-irregularities-2027-01-02 --depth 1 --filter=blob:none --sparse https://github.com/alfredszhao-art/papertrail-eth-sri-archive.git "$dest"
git -C "$dest" sparse-checkout set --no-cone '/_data/iclr2027_irregularities.yml' '/_blogposts/iclr2027-irregularities.md' '/assets/blog/iclr2027-irregularities/'
test "$(git -C "$dest" rev-parse HEAD)" = 9fa406ec28820a6798747880d3a3d45f64f65ad6
(cd "$dest" && shasum -a 256 -c -) < SHA256SUMS
```

这是来源快照。原报告和配图的署名与权利归原持有人。备份不表示 ETH Zürich 或原作者为 PaperTrail 背书。
