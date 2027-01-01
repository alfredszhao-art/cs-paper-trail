# 按署名与课题组查论文

在[检索首页](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh)输入作者姓名，选中一个署名后可以继续添加合著者。也可以搜索课题组的全名、简称或中文别名，再按会议和年份筛选。详情中点姓名或组名可重新检索，点出处可查看原始材料。

- 作者筛选按论文上的署名匹配，忽略大小写和多余空格。同名可能是不同人，同一个人也可能有多种署名。多个姓名必须出现在同一份署名表中。档案涉及多篇论文时，各篇分别匹配。
- 课题组关联分为两种。**论文目录**表示该组在公开目录中列出了论文。**项目页**表示该组的公开代码项目明确列出论文题名。仅凭共同作者、邮箱、单位、论文致谢或仓库名称不建立这种关联。
- 这些信息用于查论文。组内项目可能由多个团队合作。关联不说明个人隶属、个人贡献或责任。目录也收录技术问答、对照论文和已澄清事项，不能用搜索命中数推断个人或团队的违规次数。

例如 [OmniSpatial](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&case=L-c62816e9b9ca) 同时有[会议记录](https://proceedings.iclr.cc/paper_files/paper/2026/hash/3c01dea20ce7c2f526beaf05708030e5-Abstract-Conference.html)和[课题组论文目录](https://pku-epic.github.io/#publications)。[查看组名检索示例](https://alfredszhao-art.github.io/cs-paper-trail/?lang=zh&group=epic)。

## 补充数据

提交一条[待核线索](../leads/README.md)仍只需论文题名、论文或会议记录、公开出处。署名和组名均可留空。

[bylines](bylines/) 补充已收录论文的公开署名。按来源新建 YAML 列表，每项写 `paper` 和按原顺序排列的 `authors`。署名来自另一个页面时再写 `source`。已有的 `paper_info.authors` 优先保留。详细档案的署名和引用继续由档案维护。

[groups](groups/) 按组分文件。参考[仅列论文目录](groups/epic.yaml)和[同时列有项目](groups/princeton-nlp.yaml)的写法。文件名用稳定的英文短名，作为分享链接里的 `group` 参数。每篇都要有组内的 `publications` 目录或该篇的 `project` 链接。论文地址沿用库内的 `paper`。一篇论文可以出现在多个组的材料中。

## 公开来源与范围

署名来自 [ICML](https://icml.cc/)、[ICLR](https://proceedings.iclr.cc/)、[NeurIPS](https://proceedings.neurips.cc/)、[USENIX](https://www.usenix.org/)、[ACL Anthology](https://aclanthology.org/)、[Crossref](https://api.crossref.org/)、[arXiv](https://arxiv.org/) 和 [Paper Copilot](https://github.com/papercopilot/paperlists/tree/c9e8ea38d659b1bac5afd31e1c21d8054ec6d4f9) 等公开书目。首批按论文地址、会议届次和题名批量匹配，部分姓名可能有转写或版本差异。

组内目录按题名匹配。项目候选沿用[既有公开项目链接及来源说明](../leads/README.md#github-issues)，再查项目说明中的论文题名。各组来源记录在对应文件中。数据覆盖不全，可能漏收或误配。发现错误可[提供原始链接和更正](https://github.com/alfredszhao-art/cs-paper-trail/issues/new?template=correction.yml)。
