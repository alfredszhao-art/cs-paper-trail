"""复核 SRI Lab 标出的五篇 ICLR 论文中的特定图形。

运行示例
    uv run --with numpy==2.6.0 --with pymupdf==2.3 checks/iclr_figures.py
    python checks/iclr_figures.py --cache pdf

默认从 ICLR 官方论文集读取原文。指定 --cache 可保存和复用 PDF。
只从 PDF 提取矢量折线，校验 SHA-256 和顶点数，不执行论文代码。

线索来源 https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities
这里检验特定序列是否相符。未从训练日志验证分数，也不推断作者意图。
"""

import argparse
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pymupdf


# OpenReview ID -> 会议年份、官方文件编号、原文 SHA-256
PAPERS = {
    "Unb5CVPtae": (2024, "680b2a8135b9c71278a09cafb605869e",
                   "610558551b786c34ce09abab08422dc1f0394930aa7ea4d29797b04d3afb7fda"),
    "7oLshfEIC2": (2024, "a7ac8a21e5a27e7ab31a5f42a0117bdb",
                   "fd2a9c6d4d589ee8ce35490252704f82522983cecff6dc314ad0d66d04c268b3"),
    "EEI5R89Cmv": (2025, "27b89ae947228a7195861e3eb307d1a8",
                   "5bdefeab1635bb10e8fb0599030cec3ba8eae2c4acc5b0075398ac8cc00c3e54"),
    "XL7ValpExh": (2026, "bc1d640f841f752c689aae20b31198c1",
                   "9c51082fd71a14aab778974abea1a23c8e59317b3a9d4575d136ee3c539eb81f"),
    "mCpq1GCKxA": (2026, "bffac03a2830d04dc69c6d26c15cd2e4",
                   "f2f60469a3e38a17c6e1c64cb3c5c5592792c2abcdc66456768d20205ecad5e0"),
}


def download(key, cache):
    year, name, digest = PAPERS[key]
    url = (f"https://proceedings.iclr.cc/paper_files/paper/{year}/file/"
           f"{name}-Paper-Conference.pdf")
    path = cache / f"{key}.pdf" if cache else None
    if path and path.exists():
        data = path.read_bytes()
    else:
        with urlopen(url, timeout=120) as response:
            data = response.read()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"{key} 的 PDF 与复核版本不符，请核查来源 {url}")
    if path and not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return data


def extract(data, page, indices, length):
    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        drawings = pdf[page - 1].get_drawings()
    series = []
    for idx in indices:
        lines = drawings[idx]["items"]
        if len(lines) != length - 1 or any(item[0] != "l" for item in lines):
            raise ValueError(f"第 {page} 页路径 {idx} 与预期不同，请检查 PyMuPDF 版本")
        points = np.array([lines[0][1], *(row[2] for row in lines)])
        if not np.all(np.diff(points[:, 0]) > 0):
            raise ValueError(f"第 {page} 页路径 {idx} 横坐标未递增")
        # PyMuPDF 的纵坐标朝下，转为向上。
        series.append(-points[:, 1])
    return np.stack(series)


def correlations(a, b):
    return np.array([np.corrcoef(x, y)[0, 1] for x, y in zip(a, b, strict=True)])


def check(pdfs, case=None):
    if case in (None, 27):
        # 只取最后 18 步，排除两篇文章共有的 36 步输入和真实标签。
        a = extract(pdfs["Unb5CVPtae"], 24, [503, 600, 697, 794], 54)[:, -18:]
        b = extract(pdfs["7oLshfEIC2"], 27, [1360, 1457, 1554, 1748], 54)[:, -18:]
        matches = correlations(a, b)
        print("Time-LLM 图 8(a,b,c,d) 对 TimeMixer 图 18(a,b,c,e)，18 步预测的 r", matches)
        print("交叉对照 (a,b) 对 (b,a) 的 r", correlations(a[:2], b[1::-1]))
        if not np.all(matches > 0.999999):
            raise ValueError("M4 对照数值与复核记录不一致")

    # 选用 SRI 检索表所列页面。用纵坐标二阶差分削弱平滑趋势。
    # 生成器、种子和位移由探索性搜索确定，所列的相邻种子仅为对照。
    # r 为描述统计量，无显著性结论，不能据此声称恢复了原始实验。
    for key, fig, page, paths, length, rng, seed, floor in [
        ("EEI5R89Cmv", "NeurELA 图 4", 8, [252, 253, 280, 281, 314, 315],
         100, np.random.RandomState, 42, 0.994),
        ("XL7ValpExh", "SAIB 图 5", 10, [52, 76],
         100, np.random.RandomState, 42, 0.973),
        ("mCpq1GCKxA", "SEM 图 38", 45, [24, 40],
         120, np.random.default_rng, 0, 0.9999),
    ]:
        if key not in pdfs:
            continue
        curves = extract(pdfs[key], page, paths, length)
        for s in (seed, seed + 1):
            random = rng(s).standard_normal(curves.shape)
            r = correlations(np.diff(curves, n=2), np.diff(random, n=2))
            print(fig, rng.__name__, s, "二阶差分 r", r)
            if s == seed and np.min(r) < floor:
                raise ValueError(f"{fig} 与复核记录不一致")


def main(case=None):
    keys = {27: ("Unb5CVPtae", "7oLshfEIC2"), 28: ("EEI5R89Cmv",),
            29: ("mCpq1GCKxA",), 30: ("XL7ValpExh",)}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="以 OpenReview ID 命名的 PDF 缓存目录")
    args = parser.parse_args()
    check({key: download(key, args.cache) for key in keys.get(case, PAPERS)}, case)


if __name__ == "__main__":
    main()
