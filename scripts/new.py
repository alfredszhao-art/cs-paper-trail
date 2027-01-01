"""Create one local draft from a main-repository Issue. Never posts to GitHub."""
import argparse
import re
import shutil
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def create(root, issue, case_id=None, now=None):
    if not re.fullmatch(r"[1-9][0-9]*", str(issue)):
        raise ValueError("请填写主仓 Issue 的正整数编号，例如 42。")
    number = str(issue).zfill(4)
    cases = root / "cases"
    for pattern in (f"*/PT-*-I{issue}", f"*/PT-*/verifications/{number}"):
        existing = next(cases.glob(pattern), None)
        if existing:
            raise ValueError(f"Issue #{issue} 已使用，保留原目录 {existing.relative_to(root)}")
    now = now or datetime.now().astimezone()
    stamp = now.isoformat(timespec="seconds")
    if case_id is None:
        case_id = f"PT-{now.year}-I{issue}"
        dest = cases / str(now.year) / case_id
        template = "case"
    else:
        match = re.fullmatch(r"PT-([0-9]{4})-(?:[0-9]{4}|I[1-9][0-9]*)", case_id)
        if not match or not (cases / match[1] / case_id / "case.yaml").is_file():
            raise ValueError(f"找不到案例 {case_id}，请用原档的 PT 编号。")
        dest = cases / match[1] / case_id / "verifications" / number
        template = "verification"

    shutil.copytree(root / "templates" / template, dest)
    for path in dest.rglob("*"):
        if path.is_file() and path.suffix in {".yaml", ".md"}:
            text = path.read_text(encoding="utf-8")
            text = text.replace('id: ""', f'id: "{case_id}"')
            for key in ("added_at", "recorded_at"):
                text = text.replace(f'{key}: ""', f'{key}: "{stamp}"')
            path.write_text(text, encoding="utf-8")
    return dest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choices = parser.add_subparsers(required=True)
    case = choices.add_parser("case", help="按线索 Issue 号创建案例草稿")
    case.add_argument("issue", help="主仓线索 Issue 号")
    review = choices.add_parser("verify", help="在原案下创建独立复核草稿")
    review.add_argument("case_id", help="已有 PT 编号")
    review.add_argument("issue", help="本次复核的主仓 Issue 号")
    args = parser.parse_args()
    try:
        dest = create(ROOT, args.issue, getattr(args, "case_id", None))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"已创建 {dest.relative_to(ROOT)}/")
    print("请填写模板，提交前确认记录时间并运行 python scripts/build.py。")


if __name__ == "__main__":
    main()
