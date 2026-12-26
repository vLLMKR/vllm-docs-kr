"""Reconcile one GitHub Actions issue per translation awaiting review."""

import argparse
import difflib
import json
import os
import re
import subprocess
from urllib.parse import quote


MARKER = re.compile(r"^<!-- vllm-kr-review: ([\w%./-]+) -->")


def issue_for(repo, review, old, new):
    path = quote(review.path.as_posix())
    root = f"https://github.com/{repo}/blob/main"
    title = f"[{review.priority}] Review Korean translation of {path}"
    lines = [
        f"<!-- vllm-kr-review: {path} -->",
        f"[Korean file]({root}/docs/{path}) | [Translation status]({root}/upstream/STATUS.md) | "
        f"[Review instructions]({root}/README.md#add-a-translation)",
        "", f"**{review.status}**. The publication mode is **{review.mode}**.", "",
    ]
    if review.current:
        lines += [
            f"Compare the translation with the [current English source]({root}/upstream/docs/{path}).",
            "Check the examples, links and includes. Update the source marker only after reviewing the full file.",
            "", f"`<!-- upstream-blob: {review.current} -->`",
        ]
        if old is not None:
            diff = "\n".join(difflib.unified_diff(old.splitlines(), new.splitlines(),
                                                  "reviewed", "current", n=1, lineterm=""))
            # Keep upstream text inside a code block, even for Markdown fence changes.
            fence = "`" * max(3, 1 + max(map(len, re.findall(r"`+", diff)), default=0))
            lines += ["", "### English changes since the last review", "", f"{fence}diff", diff[:6000], fence]
            if len(diff) > 6000:
                lines.append("Excerpt only. Check the complete source before updating the marker.")
            lines += ["", f"Run `git diff {review.reviewed} {review.current}` in a clone with mirror history for the full diff."]
    else:
        lines.append("Check for a rename or removal. Move the translation or retire the obsolete file after review.")
    lines += ["", "Run `python3 scripts/sync_upstream.py --status` and include the report with your changes.",
              "This issue is updated automatically. Please keep discussion in comments."]
    return {"title": title, "body": "\n".join(lines), "state": "open"}


def actions(wanted, existing):
    managed = {}
    for issue in existing:
        if "pull_request" in issue or issue["user"]["login"] != "github-actions[bot]":
            continue
        match = MARKER.match(issue["body"] or "")
        if match:
            managed[match[1]] = issue
    for path, data in wanted.items():
        issue = managed.get(path)
        if not issue:
            yield None, {"title": data["title"], "body": data["body"]}
        elif any(issue[key] != value for key, value in data.items()):
            yield issue["number"], data
    for path, issue in managed.items():
        if path not in wanted and issue["state"] == "open":
            yield issue["number"], {"state": "closed", "state_reason": "completed"}


def main():
    from sync_upstream import mirror_sources, reviews

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Write issues in the GitHub Actions repository")
    args = parser.parse_args()
    repo = os.environ["GITHUB_REPOSITORY"] if args.apply else "vLLMKR/vllm-docs-kr"
    sources = mirror_sources()
    wanted = {}
    for item in reviews(sources):
        if item.status == "Current":
            continue
        new = sources[item.path][1].decode() if item.current else None
        wanted[quote(item.path.as_posix())] = issue_for(repo, item, item.baseline, new)

    if not args.apply:
        for issue in wanted.values():
            print(issue["title"], issue["body"], sep="\n\n")
        return
    endpoint = f"repos/{repo}/issues"
    pages = json.loads(subprocess.check_output([
        "gh", "api", "--paginate", "--slurp",
        endpoint + "?state=all&per_page=100&creator=github-actions%5Bbot%5D",
    ]))
    for number, payload in actions(wanted, (issue for page in pages for issue in page)):
        method, url = ("PATCH", f"{endpoint}/{number}") if number else ("POST", endpoint)
        response = subprocess.check_output(["gh", "api", url, "-X", method, "--input", "-"],
                                           input=json.dumps(payload).encode())
        print(method, json.loads(response)["html_url"])


if __name__ == "__main__":
    main()
