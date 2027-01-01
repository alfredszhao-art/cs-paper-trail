"""PR policy. Read blobs as data only, never run files from the case tree."""
import json
import os
import re
import subprocess
from pathlib import PurePosixPath

import yaml

HIGH = {"author", "action", "finding"}


def git(*args):
    return subprocess.check_output(["git", *args]).decode()


def api(path):
    data = subprocess.check_output(["gh", "api", "--paginate", "--slurp",
                                    f"repos/{os.environ['GITHUB_REPOSITORY']}/{path}"])
    pages = json.loads(data)
    return [row for page in pages for row in page] if isinstance(pages[0], list) else pages[0]


def approvals(reviews, head, author):
    decisions = {}
    for review in reviews:
        user = review["user"]
        if user and user["type"] == "User" and user["login"] != author:
            if review["state"] in {"APPROVED", "CHANGES_REQUESTED", "DISMISSED"}:
                decisions[user["login"]] = review
    return {name for name, r in decisions.items()
            if r["state"] == "APPROVED" and r["commit_id"] == head}


def level(ref, folder):
    path = f"{ref}:{folder}/case.yaml"
    if subprocess.run(["git", "cat-file", "-e", path], stderr=subprocess.DEVNULL).returncode:
        return None
    row = yaml.safe_load(git("show", path))
    # This script is executed in isolation from the trusted base branch.
    # Inspect both revisions, including reversals and edits to cited sources.
    if row.get("resolution", "unconfirmed") != "unconfirmed":
        return "action"
    history = yaml.safe_load(git("show", f"{ref}:{folder}/timeline.yaml"))
    for event in history:
        if event["type"] not in {"added", "verification", "check"} or event.get("supersedes"):
            return "action"
    return row["evidence_level"]


def check(base, merged, pr):
    changed = git("diff", "--no-renames", "--name-only", "-z", base, merged).split("\0")[:-1]
    folders = {PurePosixPath(*p.parts[:3]) for name in changed
               if (p := PurePosixPath(name)).parts[0] == "cases"}
    if not folders:
        return
    if len(folders) != 1 or any(not name.startswith("cases/") for name in changed):
        raise ValueError("案例 PR 仅修改一个案例目录，框架改动请另开 PR。")
    folder = folders.pop()
    before, after = level(base, folder), level(merged, folder)
    task = None
    if before is None:
        match = re.fullmatch(r"PT-[0-9]{4}-I([1-9][0-9]*)", folder.name)
        if not match:
            raise ValueError("新案须使用主仓 Issue 编号，旧编号不得重用。")
        task = int(match[1])

    # A report PR must remain mergeable independently of edits to the case or other reports.
    reports = {parts[4] for name in changed if len(parts := PurePosixPath(name).parts) >= 6
               and parts[3] == "verifications"}
    if reports and after is not None:
        number = next(iter(reports))
        directory = f"{folder}/verifications/{number}"
        if any(not name.startswith(directory + "/") for name in changed):
            raise ValueError("一份复核单独开 PR，勿同时修改原案或其他复核。")
        if not git("ls-tree", base, "--", directory):
            if not re.fullmatch(r"[0-9]{4,}", number) or int(number) < 1 or number != f"{int(number):04d}":
                raise ValueError("新复核目录使用复核 Issue 号，至少补齐四位。")
            task = int(number)
    if task is not None and "pull_request" in api(f"issues/{task}"):
        raise ValueError(f"#{task} 是 PR，请使用主仓 Issue 号。")
    if HIGH.intersection({before, after}):
        reviewers = approvals(api(f"pulls/{pr['number']}/reviews?per_page=100"),
                              pr["head"]["sha"], pr["user"]["login"])
        if len(reviewers) < 2:
            raise ValueError(f"此变更涉及作者确认或正式处理，当前提交需要两位不同用户批准 ({len(reviewers)}/2)。")
        print("Approved by", ", ".join(sorted(reviewers)))


if __name__ == "__main__":
    with open(os.environ["GITHUB_EVENT_PATH"]) as event:
        pr = json.load(event)["pull_request"]
    check(pr["base"]["sha"], os.environ["GITHUB_SHA"], pr)
