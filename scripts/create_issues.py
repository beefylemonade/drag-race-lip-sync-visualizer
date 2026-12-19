#!/usr/bin/env python3
"""Create GitHub issues from user-stories.md.

Usage:
    python create_issues.py user-stories.md              # dry run (default)
    python create_issues.py user-stories.md --create     # actually create issues
    python create_issues.py user-stories.md --repo OWNER/REPO

Each "## US-NN: Title" section becomes one issue. The epic it sits under
decides the milestone (e.g. "# Epic 3: Extraction" -> "E3 Extraction").

Stories whose ID (e.g. US-08) already starts an existing issue title are
skipped, so the script is safe to rerun after a failure.

Requires the GitHub CLI (gh), logged in with the `repo` scope.
"""
import argparse
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

EPIC_RE = re.compile(r"^# Epic (\d+): (.+?)\s*$")
STORY_RE = re.compile(r"^## (US-(\d+): .+?)\s*$")
TITLE_ID_RE = re.compile(r"^\s*US-(\d+)\b", re.IGNORECASE)

# Area labels per story. These must exist in the repo before running.
LABELS = {
    1: ["devops"],
    2: ["backend"],
    3: ["devops"],
    4: ["documentation"],
    5: ["decision"],
    6: ["backend", "data"],
    7: ["data", "documentation"],
    8: ["backend", "data"],
    9: ["backend", "data"],
    10: ["backend", "data"],
    11: ["backend"],
    12: ["backend", "data"],
    13: ["backend", "data"],
    14: ["devops", "data"],
    15: ["backend", "data"],
    16: ["backend", "data"],
    17: ["backend"],
    18: ["data"],
    19: ["backend"],
    20: ["backend"],
    21: ["backend"],
    22: ["frontend"],
    23: ["frontend"],
    24: ["frontend"],
    25: ["frontend", "enhancement"],
    26: ["frontend"],
    27: ["devops"],
    28: ["devops"],
    29: ["devops", "data"],
    30: ["devops"],
    31: ["backend", "data", "enhancement"],
    32: ["documentation"],
    33: ["frontend"],
    34: ["frontend"],
    35: ["backend", "data"],
    36: ["frontend", "data", "enhancement"],
    37: ["devops", "enhancement"],
}


def run(cmd, input_text=None):
    """Run a command and return stdout, or exit with a readable error."""
    result = subprocess.run(
        cmd, input=input_text, capture_output=True, text=True, encoding="utf-8"
    )
    if result.returncode != 0:
        sys.exit(f"Command failed: {' '.join(cmd)}\n{result.stderr.strip()}")
    return result.stdout.strip()


def parse_stories(text):
    """Return a list of stories: id, title, epic (number, name), body."""
    stories = []
    epic = None
    current = None

    def close():
        nonlocal current
        if current is not None:
            current["body"] = "\n".join(current.pop("lines")).strip()
            stories.append(current)
            current = None

    for line in text.splitlines():
        if line.startswith("# ") or line.startswith("## ") or line.strip() == "---":
            close()
            m = EPIC_RE.match(line)
            if m:
                epic = (int(m.group(1)), m.group(2))
                continue
            m = STORY_RE.match(line)
            if m:
                if epic is None:
                    sys.exit(f"Story found before any epic heading: {line}")
                current = {
                    "title": m.group(1),
                    "id": int(m.group(2)),
                    "epic": epic,
                    "lines": [],
                }
            continue
        if current is not None:
            current["lines"].append(line)
    close()
    return sorted(stories, key=lambda s: s["id"])


def milestone_name(epic):
    return f"E{epic[0]} {epic[1]}"


def existing_story_ids(repo):
    cmd = ["gh", "issue", "list", "--state", "all", "--limit", "1000",
           "--json", "title", "--jq", ".[].title"]
    if repo:
        cmd += ["-R", repo]
    ids = set()
    for title in run(cmd).splitlines():
        m = TITLE_ID_RE.match(title)
        if m:
            ids.add(int(m.group(1)))
    return ids


def existing_labels(repo):
    cmd = ["gh", "label", "list", "--limit", "200",
           "--json", "name", "--jq", ".[].name"]
    if repo:
        cmd += ["-R", repo]
    return set(run(cmd).splitlines())


def existing_milestones(repo):
    base = f"repos/{repo}" if repo else "repos/{owner}/{repo}"
    cmd = ["gh", "api", f"{base}/milestones?state=all&per_page=100",
           "--paginate", "--jq", ".[].title"]
    return set(run(cmd).splitlines())


def create_issue(story, repo):
    cmd = ["gh", "issue", "create", "--title", story["title"],
           "--body-file", "-", "--milestone", milestone_name(story["epic"])]
    for label in LABELS.get(story["id"], []):
        cmd += ["--label", label]
    if repo:
        cmd += ["-R", repo]
    return run(cmd, input_text=story["body"])


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", nargs="?", default="user-stories.md")
    parser.add_argument("--repo", help="OWNER/REPO (default: repo of current folder)")
    parser.add_argument("--create", action="store_true",
                        help="create the issues (default is a dry run)")
    parser.add_argument("--delay", type=float, default=2.0,
                        help="seconds to wait between creations (default 2)")
    args = parser.parse_args()

    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass

    if shutil.which("gh") is None:
        sys.exit("GitHub CLI (gh) not found. Install it with: winget install --id GitHub.cli")

    path = Path(args.file)
    if not path.exists():
        sys.exit(f"File not found: {path}")

    stories = parse_stories(path.read_text(encoding="utf-8"))
    print(f"Found {len(stories)} stories in {path}")

    done_ids = existing_story_ids(args.repo)
    to_create = [s for s in stories if s["id"] not in done_ids]
    skipped = [s for s in stories if s["id"] in done_ids]

    # Make sure every label and milestone exists before creating anything.
    labels_present = existing_labels(args.repo)
    milestones_present = existing_milestones(args.repo)
    labels_needed = {l for s in to_create for l in LABELS.get(s["id"], [])}
    milestones_needed = {milestone_name(s["epic"]) for s in to_create}
    missing_labels = sorted(labels_needed - labels_present)
    missing_milestones = sorted(milestones_needed - milestones_present)
    if missing_labels or missing_milestones:
        if missing_labels:
            print("Missing labels:     " + ", ".join(missing_labels))
        if missing_milestones:
            print("Missing milestones: " + ", ".join(missing_milestones))
        sys.exit("Create the missing items first (names must match exactly), then rerun.")

    for s in skipped:
        print(f"SKIP   {s['title']}  (an issue with this ID already exists)")
    for s in to_create:
        labels = ", ".join(LABELS.get(s["id"], [])) or "-"
        print(f"{'CREATE' if args.create else 'WOULD '} {s['title']}"
              f"  [{milestone_name(s['epic'])}] [{labels}]")

    if not args.create:
        print(f"\nDry run: {len(to_create)} to create, {len(skipped)} skipped. "
              "Rerun with --create to create them.")
        return

    for i, s in enumerate(to_create, start=1):
        url = create_issue(s, args.repo)
        print(f"[{i}/{len(to_create)}] created {url}")
        if i < len(to_create):
            time.sleep(args.delay)  # avoid GitHub's content-creation rate limit
    print(f"\nDone: {len(to_create)} created, {len(skipped)} skipped.")


if __name__ == "__main__":
    main()
